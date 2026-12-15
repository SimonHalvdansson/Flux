package io.github.simonhalvdansson.flux

import android.content.Context
import android.content.SharedPreferences
import java.time.Instant
import java.util.ArrayList

object CurrentPriceResolver {
    // Dashboard, previews and widgets read the same document. Publish its key and
    // sorted source rows together; each caller still owns its adjusted entries.
    private data class ParsedPrices(val json: String, val rows: List<PriceFetcher.PriceEntry>) {}

    @Volatile private var lastDocument: ParsedPrices? = null

    /** The picker can decode the next document off the UI thread before notifying observers. */
    internal fun sourceRows(json: String): List<PriceFetcher.PriceEntry> {
        lastDocument
            ?.takeIf { it.json == json }
            ?.let {
                return it.rows
            }
        val rows = PriceFetcher.parseCombinedJson(json).sortedBy { it.startTime }
        lastDocument = ParsedPrices(json, rows)
        return rows
    }

    @JvmStatic
    fun getAdjustedEntries(
        context: Context,
        prefs: SharedPreferences,
    ): List<PriceFetcher.PriceEntry> {
        val combinedJson = prefs.getString(PriceRepository.KEY_JSON_DATA, null)
        if (combinedJson == null || combinedJson.isEmpty()) {
            return ArrayList()
        }

        val country: String = PriceRepository.getSelectedCountryCode(context, prefs)
        val applyVat: Boolean = prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true)
        val applyStromstotte: Boolean =
            "NO".equals(country) &&
                prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false)
        val gridFee: Double =
            PriceDisplayUtils.parseGridFee(
                GridFeePreferences.getSavedGridFee(prefs, country),
                country,
                prefs,
            )

        val rows = sourceRows(combinedJson)
        val entries: MutableList<PriceFetcher.PriceEntry> = ArrayList(rows.size)
        for (source in rows) {
            val entry = PriceFetcher.PriceEntry()
            entry.startTime = source.startTime
            entry.endTime = source.endTime
            entry.currency = source.currency
            entry.exchangeRatePerEur = source.exchangeRatePerEur
            entry.pricePerKwhEur = source.pricePerKwhEur
            val rawLocalPrice: Double = source.pricePerKwh
            entry.components =
                PriceDisplayUtils.splitPrice(
                    rawLocalPrice,
                    country,
                    applyVat,
                    applyStromstotte,
                    gridFee,
                )
            val adjustedLocalPrice: Double = requireNotNull(entry.components).total()
            entry.pricePerKwh = adjustedLocalPrice
            if (!entry.pricePerKwhEur.isNaN()) {
                if (!entry.exchangeRatePerEur.isNaN() && entry.exchangeRatePerEur > 0.0) {
                    entry.pricePerKwhEur = adjustedLocalPrice / entry.exchangeRatePerEur
                } else if (Math.abs(rawLocalPrice) > 1e-9) {
                    entry.pricePerKwhEur =
                        entry.pricePerKwhEur * (adjustedLocalPrice / rawLocalPrice)
                }
            }
            entries.add(entry)
        }
        return entries
    }

    @JvmStatic
    fun findCurrentEntry(entries: List<PriceFetcher.PriceEntry>): PriceFetcher.PriceEntry? {
        val currentIndex: Int = findCurrentIndex(entries)
        if (currentIndex < 0) {
            return null
        }
        return entries.get(currentIndex)
    }

    @JvmStatic
    fun findCurrentIndex(entries: List<PriceFetcher.PriceEntry>): Int {
        return findCurrentIndex(entries, Instant.now())
    }

    @JvmStatic
    fun findCurrentIndex(entries: List<PriceFetcher.PriceEntry>, now: Instant): Int {
        if (entries.isEmpty()) {
            return -1
        }
        for (i in 0 until entries.size) {
            val entry: PriceFetcher.PriceEntry = entries.get(i)
            if (
                !now.isBefore(entry.startTime.toInstant()) &&
                    now.isBefore(entry.endTime.toInstant())
            ) {
                return i
            }
        }
        return -1
    }
}
