package io.github.simonhalvdansson.flux

import java.time.Duration
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.util.ArrayList

object AveragePriceSummaryResolver {
    @JvmField val DAY_YESTERDAY: Int = -1
    const val DAY_TODAY: Int = 0
    const val DAY_TOMORROW: Int = 1

    @JvmStatic
    fun resolveSurroundingDays(
        entries: List<PriceFetcher.PriceEntry>,
        countryCode: String,
    ): List<DaySummary> {
        val summaries: MutableList<DaySummary> = ArrayList(3)
        summaries.add(resolveDay(entries, countryCode, DAY_YESTERDAY))
        summaries.add(resolveDay(entries, countryCode, DAY_TODAY))
        summaries.add(resolveDay(entries, countryCode, DAY_TOMORROW))
        return summaries
    }

    @JvmStatic
    fun resolveDay(
        entries: List<PriceFetcher.PriceEntry>,
        countryCode: String,
        dayOffset: Int,
    ): DaySummary {
        val zoneId = RegionConfig.getZoneId(countryCode)

        return resolveDay(
            entries,
            countryCode,
            dayOffset,
            LocalDate.now(zoneId).plusDays(dayOffset.toLong()),
            zoneId,
        )
    }

    @JvmStatic
    fun resolveDay(
        entries: List<PriceFetcher.PriceEntry>,
        countryCode: String,
        dayOffset: Int,
        date: LocalDate,
        zoneId: ZoneId,
    ): DaySummary {
        val dayEntries: List<PriceFetcher.PriceEntry> =
            getEntriesForLocalDate(entries, date, zoneId)
        return DaySummary(
            getTitleResId(dayOffset),
            date,
            zoneId,
            countryCode,
            dayEntries,
            summarize(dayEntries),
            coversEntireDay(dayEntries, date, zoneId),
            findExtremeEntry(dayEntries, true),
            findExtremeEntry(dayEntries, false),
        )
    }

    private fun getEntriesForLocalDate(
        entries: List<PriceFetcher.PriceEntry>,
        date: LocalDate,
        zoneId: ZoneId,
    ): List<PriceFetcher.PriceEntry> {
        val dayEntries: MutableList<PriceFetcher.PriceEntry> = ArrayList()
        for (entry in entries) {
            if (
                !entry.pricePerKwh.isFinite() ||
                    Duration.between(entry.startTime, entry.endTime).toMinutes() <= 0L
            ) {
                continue
            }
            val entryDate: LocalDate = entry.startTime.atZoneSameInstant(zoneId).toLocalDate()
            if (date.equals(entryDate)) {
                dayEntries.add(entry)
            }
        }
        return dayEntries
    }

    private fun coversEntireDay(
        entries: List<PriceFetcher.PriceEntry>,
        date: LocalDate,
        zoneId: ZoneId,
    ): Boolean {
        var coveredUntil: Instant = date.atStartOfDay(zoneId).toInstant()
        val dayEnd: Instant = date.plusDays(1).atStartOfDay(zoneId).toInstant()
        val sorted: MutableList<PriceFetcher.PriceEntry> = ArrayList(entries)
        sorted.sortBy { it.startTime.toInstant() }
        // Compare instants for both DST transitions; overlapping rows cannot fill a gap.
        for (entry in sorted) {
            val start: Instant = entry.startTime.toInstant()
            val end: Instant = entry.endTime.toInstant()
            if (start.isAfter(coveredUntil) || end.isAfter(dayEnd)) {
                return false
            }
            if (end.isAfter(coveredUntil)) {
                coveredUntil = end
            }
        }
        return coveredUntil.equals(dayEnd)
    }

    private fun summarize(entries: List<PriceFetcher.PriceEntry>): Summary {
        val summary = Summary()
        for (entry in entries) {
            val minutes: Long = Duration.between(entry.startTime, entry.endTime).toMinutes()
            if (minutes > 0L) {
                summary.add(entry.pricePerKwh, minutes)
            }
        }
        return summary
    }

    private fun findExtremeEntry(
        entries: List<PriceFetcher.PriceEntry>,
        findMinimum: Boolean,
    ): PriceFetcher.PriceEntry? {
        var extremeEntry: PriceFetcher.PriceEntry? = null
        for (entry in entries) {
            val minutes: Long = Duration.between(entry.startTime, entry.endTime).toMinutes()
            if (minutes <= 0L) {
                continue
            }
            if (
                extremeEntry == null ||
                    (findMinimum && entry.pricePerKwh < extremeEntry.pricePerKwh) ||
                    (!findMinimum && entry.pricePerKwh > extremeEntry.pricePerKwh)
            ) {
                extremeEntry = entry
            }
        }
        return extremeEntry
    }

    private fun getTitleResId(dayOffset: Int): Int {
        if (dayOffset == DAY_YESTERDAY) {
            return R.string.average_yesterday_label
        }
        if (dayOffset == DAY_TOMORROW) {
            return R.string.average_tomorrow_label
        }
        return R.string.average_today_label
    }

    class Summary {
        private var weightedTotal: Double = 0.0
        private var totalMinutes: Long = 0L
        private var minPrice: Double = Double.POSITIVE_INFINITY
        private var maxPrice: Double = Double.NEGATIVE_INFINITY

        fun add(price: Double, minutes: Long) {
            weightedTotal += price * minutes
            totalMinutes += minutes
            minPrice = Math.min(minPrice, price)
            maxPrice = Math.max(maxPrice, price)
        }

        fun hasData(): Boolean {
            return totalMinutes > 0L
        }

        fun average(): Double {
            return weightedTotal / totalMinutes
        }

        fun minPrice(): Double {
            return minPrice
        }

        fun maxPrice(): Double {
            return maxPrice
        }
    }

    class DaySummary {
        @JvmField val titleResId: Int
        @JvmField val date: LocalDate
        @JvmField val zoneId: ZoneId
        @JvmField val countryCode: String
        @JvmField val entries: List<PriceFetcher.PriceEntry>
        @JvmField val summary: Summary
        @JvmField val complete: Boolean
        @JvmField val minEntry: PriceFetcher.PriceEntry?
        @JvmField val maxEntry: PriceFetcher.PriceEntry?

        constructor(
            titleResId: Int,
            date: LocalDate,
            zoneId: ZoneId,
            countryCode: String,
            entries: List<PriceFetcher.PriceEntry>,
            summary: Summary,
            complete: Boolean,
            minEntry: PriceFetcher.PriceEntry?,
            maxEntry: PriceFetcher.PriceEntry?,
        ) {
            this.titleResId = titleResId
            this.date = date
            this.zoneId = zoneId
            this.countryCode = countryCode
            this.entries = entries
            this.summary = summary
            this.complete = complete
            this.minEntry = minEntry
            this.maxEntry = maxEntry
        }
    }
}
