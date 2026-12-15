package io.github.simonhalvdansson.flux

import java.time.ZoneId
import java.time.ZonedDateTime
import java.util.ArrayList

object BarChartUtils {

    @JvmStatic
    fun resolveScaleMax(entries: List<PriceFetcher.PriceEntry>): Double {
        var scaleMax: Double = 0.0
        for (entry in entries) {
            scaleMax = Math.max(scaleMax, Math.abs(entry.pricePerKwh))
        }
        return (if (scaleMax > 0.0) scaleMax else 1.0)
    }

    @JvmStatic
    fun applyCurrentPriceToDisplayedBars(
        entries: List<PriceFetcher.PriceEntry>,
        currentEntry: PriceFetcher.PriceEntry,
    ): List<PriceFetcher.PriceEntry> {
        if (entries.isEmpty()) {
            return entries
        }

        val adjustedEntries: MutableList<PriceFetcher.PriceEntry> = ArrayList(entries.size)
        var replaced: Boolean = false
        for (entry in entries) {
            if (!replaced && overlaps(entry, currentEntry)) {
                adjustedEntries.add(copyEntryWithPrice(entry, currentEntry))
                replaced = true
            } else {
                adjustedEntries.add(entry)
            }
        }
        return adjustedEntries
    }

    private fun overlaps(left: PriceFetcher.PriceEntry, right: PriceFetcher.PriceEntry): Boolean {
        return left.endTime.isAfter(right.startTime) && left.startTime.isBefore(right.endTime)
    }

    private fun copyEntryWithPrice(
        timeSource: PriceFetcher.PriceEntry,
        priceSource: PriceFetcher.PriceEntry,
    ): PriceFetcher.PriceEntry {
        val copiedEntry = PriceFetcher.PriceEntry()
        copiedEntry.startTime = timeSource.startTime
        copiedEntry.endTime = timeSource.endTime
        copiedEntry.pricePerKwh = priceSource.pricePerKwh
        copiedEntry.pricePerKwhEur = priceSource.pricePerKwhEur
        copiedEntry.exchangeRatePerEur = priceSource.exchangeRatePerEur
        copiedEntry.currency = priceSource.currency
        return copiedEntry
    }

    @JvmStatic
    fun resolveBarBackgroundRes(entry: PriceFetcher.PriceEntry, now: ZonedDateTime): Int {
        return resolveBarBackgroundRes(entry, now, false)
    }

    @JvmStatic
    fun resolveBarBackgroundRes(
        entry: PriceFetcher.PriceEntry,
        now: ZonedDateTime,
        isSelected: Boolean,
    ): Int {
        val start: ZonedDateTime = entry.startTime.atZoneSameInstant(ZoneId.systemDefault())
        val end: ZonedDateTime = entry.endTime.atZoneSameInstant(ZoneId.systemDefault())
        val isNegative: Boolean = entry.pricePerKwh < 0
        if ((now.isEqual(start) || now.isAfter(start)) && now.isBefore(end)) {
            return (if (isNegative)
                ((if (isSelected) R.drawable.bar_rounded_negative_current_selected
                else R.drawable.bar_rounded_negative_current))
            else
                ((if (isSelected) R.drawable.bar_rounded_current_selected
                else R.drawable.bar_rounded_current)))
        }
        if (now.isAfter(end)) {
            return (if (isNegative)
                ((if (isSelected) R.drawable.bar_rounded_negative_old_selected
                else R.drawable.bar_rounded_negative_old))
            else
                ((if (isSelected) R.drawable.bar_rounded_old_selected
                else R.drawable.bar_rounded_old)))
        }
        return (if (isNegative)
            ((if (isSelected) R.drawable.bar_rounded_negative_selected
            else R.drawable.bar_rounded_negative))
        else ((if (isSelected) R.drawable.bar_rounded_selected else R.drawable.bar_rounded)))
    }
}
