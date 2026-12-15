package io.github.simonhalvdansson.flux

import java.time.Instant

/** Finds a continuous run starting on a quarter hour in the published, adjusted prices. */
object CheapestWindowResolver {
    private val QUARTER_SECONDS: Long = 15 * 60

    class Window {
        @JvmField val start: Instant
        @JvmField val end: Instant
        @JvmField val averagePrice: Double

        constructor(start: Long, end: Long, averagePrice: Double) {
            this.start = Instant.ofEpochSecond(start)
            this.end = Instant.ofEpochSecond(end)
            this.averagePrice = averagePrice
        }
    }

    /** Entries are ordered by start time, as returned by CurrentPriceResolver. */
    @JvmStatic
    fun find(entries: List<PriceFetcher.PriceEntry>, now: Instant, hours: Int): Window? {
        if (hours <= 0 || entries.isEmpty()) return null
        val seconds: Long = hours * 3600L
        val earliestStart: Long = now.getEpochSecond() + ((if (now.getNano() == 0) 0 else 1))
        var best: Window? = null
        for (i in 0 until entries.size) {
            val entry: PriceFetcher.PriceEntry = entries.get(i)
            if (!isUsable(entry)) continue
            val entryEnd: Long = entry.endTime.toEpochSecond()
            var first: Long = Math.max(earliestStart, entry.startTime.toEpochSecond())
            first += Math.floorMod(-first, QUARTER_SECONDS)
            // Hourly source data still permits an appliance to start on a quarter hour.
            for (start in first until entryEnd step QUARTER_SECONDS) {
                val average: Double = averageOver(entries, i, start, start + seconds)
                // A numerical tie should leave the earlier recommendation in place.
                if (average.isFinite() && (best == null || average < best.averagePrice - 1e-10)) {
                    best = Window(start, start + seconds, average)
                }
            }
        }
        return best
    }

    private fun averageOver(
        entries: List<PriceFetcher.PriceEntry>,
        firstIndex: Int,
        start: Long,
        end: Long,
    ): Double {
        var coveredUntil: Long = start
        var weightedPrice: Double = 0.0
        for (i in firstIndex until entries.size) {
            val entry: PriceFetcher.PriceEntry = entries.get(i)
            if (
                !isUsable(entry) ||
                    (i > firstIndex && entry.startTime.toEpochSecond() != coveredUntil)
            ) {
                break
            }
            val next: Long = Math.min(end, entry.endTime.toEpochSecond())
            weightedPrice += entry.pricePerKwh * (next - coveredUntil)
            if (next == end) return weightedPrice / (end - start)
            coveredUntil = next
        }
        return Double.NaN
    }

    @JvmStatic
    fun isUsable(entry: PriceFetcher.PriceEntry): Boolean {
        return entry.endTime.isAfter(entry.startTime) && entry.pricePerKwh.isFinite()
    }
}
