package io.github.simonhalvdansson.flux

import android.content.Context
import android.content.SharedPreferences
import java.time.Duration
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.ZonedDateTime
import java.time.temporal.ChronoUnit
import java.util.ArrayList
import java.util.Collections

object MainWidgetRenderDataResolver {
    class RenderData {
        @JvmField val hasData: Boolean
        @JvmField val apiError: Boolean
        @JvmField val country: String
        @JvmField val unitText: String
        @JvmField val currentPriceText: String
        @JvmField val currentTimeText: String
        @JvmField val maxText: String
        @JvmField val minText: String
        @JvmField val barDisplayEntries: List<PriceFetcher.PriceEntry>
        @JvmField val graphDisplayEntries: List<PriceFetcher.PriceEntry>
        @JvmField val barScaleMax: Double
        @JvmField val graphScaleMax: Double

        constructor(
            hasData: Boolean,
            apiError: Boolean,
            country: String,
            unitText: String,
            currentPriceText: String,
            currentTimeText: String,
            maxText: String,
            minText: String,
            barDisplayEntries: List<PriceFetcher.PriceEntry>,
            graphDisplayEntries: List<PriceFetcher.PriceEntry>,
            barScaleMax: Double,
            graphScaleMax: Double,
        ) {
            this.hasData = hasData
            this.apiError = apiError
            this.country = country
            this.unitText = unitText
            this.currentPriceText = currentPriceText
            this.currentTimeText = currentTimeText
            this.maxText = maxText
            this.minText = minText
            this.barDisplayEntries = barDisplayEntries
            this.graphDisplayEntries = graphDisplayEntries
            this.barScaleMax = barScaleMax
            this.graphScaleMax = graphScaleMax
        }
    }

    @JvmStatic
    fun resolve(
        context: Context,
        prefs: SharedPreferences,
        barPoolMode: Int,
        fallbackToSampleData: Boolean,
    ): RenderData {
        val country: String = PriceRepository.getSelectedCountryCode(context, prefs)
        val unitText: String = PriceDisplayUtils.getUnitText(country, prefs)
        val apiError: Boolean = prefs.getBoolean(PriceUpdateJobService.KEY_API_ERROR, false)
        val combinedJson = prefs.getString(PriceRepository.KEY_JSON_DATA, null)

        if (combinedJson != null && !combinedJson.trim().isEmpty()) {
            val renderData =
                buildRenderData(
                    prefs,
                    country,
                    unitText,
                    false,
                    CurrentPriceResolver.getAdjustedEntries(context, prefs),
                    barPoolMode,
                )
            if (renderData != null) {
                return renderData
            }
        }

        if (fallbackToSampleData) {
            return checkNotNull(
                buildRenderData(
                    prefs,
                    country,
                    unitText,
                    false,
                    buildSampleEntries(RegionConfig.getZoneId(country)),
                    barPoolMode,
                )
            )
        }

        return RenderData(
            false,
            apiError,
            country,
            unitText,
            "",
            "",
            "",
            "",
            Collections.emptyList(),
            Collections.emptyList(),
            1.0,
            1.0,
        )
    }

    private fun buildRenderData(
        prefs: SharedPreferences,
        country: String,
        unitText: String,
        apiError: Boolean,
        allData: List<PriceFetcher.PriceEntry>,
        barPoolMode: Int,
    ): RenderData? {
        if (allData.isEmpty()) {
            return null
        }

        val hourlyData: List<PriceFetcher.PriceEntry> =
            PriceFetcher.aggregateToHourly(allData, barPoolMode)
        if (hourlyData.isEmpty()) {
            return null
        }

        val currentIndex: Int = CurrentPriceResolver.findCurrentIndex(allData)
        if (currentIndex < 0 || currentIndex >= allData.size) {
            return null
        }

        val currentEntry: PriceFetcher.PriceEntry = allData.get(currentIndex)
        val currentHourStart: OffsetDateTime = currentEntry.startTime.truncatedTo(ChronoUnit.HOURS)
        val currentHourIndex: Int = findClosestHourIndex(hourlyData, currentHourStart)
        var barDisplayEntries: List<PriceFetcher.PriceEntry> =
            selectBarWindow(hourlyData, currentHourIndex, 24)
        if (barDisplayEntries.isEmpty()) {
            return null
        }
        barDisplayEntries =
            BarChartUtils.applyCurrentPriceToDisplayedBars(barDisplayEntries, currentEntry)

        var graphDisplayEntries: List<PriceFetcher.PriceEntry> =
            getEntriesInRange(
                allData,
                barDisplayEntries.get(0).startTime,
                barDisplayEntries.get(barDisplayEntries.size - 1).endTime,
            )
        if (graphDisplayEntries.isEmpty()) {
            graphDisplayEntries = ArrayList()
            graphDisplayEntries.add(currentEntry)
        }

        val barScaleMax: Double = BarChartUtils.resolveScaleMax(barDisplayEntries)

        val graphMaxPrice: Double = BarChartUtils.resolveScaleMax(graphDisplayEntries)
        var maxEntry: PriceFetcher.PriceEntry? = null
        var minEntry: PriceFetcher.PriceEntry? = null
        for (entry in graphDisplayEntries) {
            if (maxEntry == null || entry.pricePerKwh > maxEntry.pricePerKwh) {
                maxEntry = entry
            }
            if (minEntry == null || entry.pricePerKwh < minEntry.pricePerKwh) {
                minEntry = entry
            }
        }

        val marketZone: ZoneId = RegionConfig.getZoneId(country)
        var maxText: String = "\u2191"
        if (maxEntry != null) {
            val start: ZonedDateTime = maxEntry.startTime.atZoneSameInstant(marketZone)
            val end: ZonedDateTime = maxEntry.endTime.atZoneSameInstant(marketZone)
            maxText =
                String.format(
                    "\u2191 %s %s",
                    PriceDisplayUtils.formatPrice(maxEntry.pricePerKwh, country, prefs),
                    formatTimeRange(start, end),
                )
        }

        var minText: String = "\u2193"
        if (minEntry != null) {
            val start: ZonedDateTime = minEntry.startTime.atZoneSameInstant(marketZone)
            val end: ZonedDateTime = minEntry.endTime.atZoneSameInstant(marketZone)
            minText =
                String.format(
                    "\u2193 %s %s",
                    PriceDisplayUtils.formatPrice(minEntry.pricePerKwh, country, prefs),
                    formatTimeRange(start, end),
                )
        }

        val currentStart: ZonedDateTime = currentEntry.startTime.atZoneSameInstant(marketZone)
        val currentEnd: ZonedDateTime = currentEntry.endTime.atZoneSameInstant(marketZone)
        val currentTimeText: String =
            String.format(
                "%02d:%02d-%02d:%02d:",
                currentStart.getHour(),
                currentStart.getMinute(),
                currentEnd.getHour(),
                currentEnd.getMinute(),
            )

        return RenderData(
            true,
            apiError,
            country,
            unitText,
            PriceDisplayUtils.formatPrice(currentEntry.pricePerKwh, country, prefs),
            currentTimeText,
            maxText,
            minText,
            ArrayList(barDisplayEntries),
            ArrayList(graphDisplayEntries),
            barScaleMax,
            graphMaxPrice,
        )
    }

    @JvmStatic
    fun formatTimeRange(start: ZonedDateTime, end: ZonedDateTime): String {
        val minutes: Long = Duration.between(start, end).toMinutes()
        if (minutes == 15L) {
            return String.format("%02d:%02d", start.getHour(), start.getMinute())
        }
        return String.format(
            "%02d:%02d-%02d:%02d",
            start.getHour(),
            start.getMinute(),
            end.getHour(),
            end.getMinute(),
        )
    }

    private fun findClosestHourIndex(
        hourlyData: List<PriceFetcher.PriceEntry>,
        targetHourStart: OffsetDateTime,
    ): Int {
        var currentHourIndex: Int = 0
        var bestDiff: Long = Long.MAX_VALUE
        for (i in 0 until hourlyData.size) {
            val diff: Long =
                Math.abs(Duration.between(targetHourStart, hourlyData.get(i).startTime).toMinutes())
            if (diff < bestDiff) {
                bestDiff = diff
                currentHourIndex = i
            }
        }
        return currentHourIndex
    }

    private fun selectBarWindow(
        hourlyData: List<PriceFetcher.PriceEntry>,
        currentHourIndex: Int,
        desiredCount: Int,
    ): List<PriceFetcher.PriceEntry> {
        if (hourlyData.isEmpty()) {
            return Collections.emptyList()
        }

        val safeDesiredCount: Int = Math.min(desiredCount, hourlyData.size)
        var firstHourIndex: Int = Math.max(0, currentHourIndex - 3)
        var lastHourIndex: Int =
            Math.min(hourlyData.size - 1, firstHourIndex + safeDesiredCount - 1)
        val actualCount: Int = lastHourIndex - firstHourIndex + 1
        if (actualCount < safeDesiredCount) {
            firstHourIndex =
                Math.max(0, Math.min(firstHourIndex, hourlyData.size - safeDesiredCount))
            lastHourIndex = Math.min(hourlyData.size - 1, firstHourIndex + safeDesiredCount - 1)
        }

        return ArrayList(hourlyData.subList(firstHourIndex, lastHourIndex + 1))
    }

    private fun getEntriesInRange(
        allEntries: List<PriceFetcher.PriceEntry>,
        start: OffsetDateTime,
        end: OffsetDateTime,
    ): List<PriceFetcher.PriceEntry> {
        val entriesInRange: MutableList<PriceFetcher.PriceEntry> = ArrayList()
        for (entry in allEntries) {
            if (entry.endTime.isAfter(start) && entry.startTime.isBefore(end)) {
                entriesInRange.add(entry)
            } else if (entry.startTime.isAfter(end)) {
                break
            }
        }
        return entriesInRange
    }

    internal fun buildSampleEntries(marketZone: ZoneId): List<PriceFetcher.PriceEntry> {
        val entries: MutableList<PriceFetcher.PriceEntry> = ArrayList()
        val now: ZonedDateTime = ZonedDateTime.now(marketZone).truncatedTo(ChronoUnit.MINUTES)
        val alignedMinute: Int = (now.getMinute() / 15) * 15
        val start: ZonedDateTime =
            now.withMinute(alignedMinute).withSecond(0).withNano(0).minusHours(6)

        for (i in 0 until 96) {
            val wave: Double = 0.34 * Math.sin(((i - 8) / 96.0) * Math.PI * 4.0)
            val ripple: Double = 0.17 * Math.cos((i / 96.0) * Math.PI * 14.0)
            val trend: Double = (i / 95.0) * 0.22

            val entry = PriceFetcher.PriceEntry()
            entry.startTime = start.plusMinutes((i).toLong() * 15L).toOffsetDateTime()
            entry.endTime = entry.startTime.plusMinutes(15)
            entry.pricePerKwh = Math.max(0.48, 1.08 + wave + ripple + trend)
            entries.add(entry)
        }

        return entries
    }
}
