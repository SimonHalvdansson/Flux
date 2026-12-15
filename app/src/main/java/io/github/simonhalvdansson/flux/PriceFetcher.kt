package io.github.simonhalvdansson.flux

import android.util.Log
import java.io.IOException
import java.time.Duration
import java.time.LocalDate
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.DateTimeParseException
import java.time.temporal.ChronoUnit
import java.util.ArrayList
import java.util.HashMap
import java.util.LinkedHashMap
import java.util.concurrent.TimeUnit
import java.util.function.BooleanSupplier
import java.util.function.Consumer
import okhttp3.Call
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject

/** Helper class to fetch and parse prices from the ENTSOE-Mirror repository. */
object PriceFetcher {
    private fun JSONObject.textOrNull(key: String): String? = opt(key) as? String

    private const val TAG: String = "PriceFetcher"
    private val LOG_TIME_FORMATTER: DateTimeFormatter =
        DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm")
    const val VAT_RATE: Double = 1.25
    const val STROMSTOTTE_THRESHOLD: Double = 0.77
    const val STROMSTOTTE_PERCENT: Double = 0.9
    private val ISO_OFFSET_FORMATTER: DateTimeFormatter = DateTimeFormatter.ISO_OFFSET_DATE_TIME
    private const val MIRROR_BASE_URL: String =
        "https://raw.githubusercontent.com/SimonHalvdansson/ENTSOE-Mirror/refs/heads/main/"
    private val COUNTRY_CODE_TO_SLUG: MutableMap<String, String> = HashMap()

    init {
        COUNTRY_CODE_TO_SLUG.put("AT", "austria")
        COUNTRY_CODE_TO_SLUG.put("BE", "belgium")
        COUNTRY_CODE_TO_SLUG.put("BG", "bulgaria")
        COUNTRY_CODE_TO_SLUG.put("CH", "switzerland")
        COUNTRY_CODE_TO_SLUG.put("CZ", "czech-republic")
        COUNTRY_CODE_TO_SLUG.put("DE", "germany")
        COUNTRY_CODE_TO_SLUG.put("DK", "denmark")
        COUNTRY_CODE_TO_SLUG.put("EE", "estonia")
        COUNTRY_CODE_TO_SLUG.put("ES", "spain")
        COUNTRY_CODE_TO_SLUG.put("FI", "finland")
        COUNTRY_CODE_TO_SLUG.put("FR", "france")
        COUNTRY_CODE_TO_SLUG.put("GR", "greece")
        COUNTRY_CODE_TO_SLUG.put("HR", "croatia")
        COUNTRY_CODE_TO_SLUG.put("HU", "hungary")
        COUNTRY_CODE_TO_SLUG.put("IT", "italy")
        COUNTRY_CODE_TO_SLUG.put("LT", "lithuania")
        COUNTRY_CODE_TO_SLUG.put("LU", "luxembourg")
        COUNTRY_CODE_TO_SLUG.put("LV", "latvia")
        COUNTRY_CODE_TO_SLUG.put("NL", "netherlands")
        COUNTRY_CODE_TO_SLUG.put("NO", "norway")
        COUNTRY_CODE_TO_SLUG.put("PL", "poland")
        COUNTRY_CODE_TO_SLUG.put("PT", "portugal")
        COUNTRY_CODE_TO_SLUG.put("RO", "romania")
        COUNTRY_CODE_TO_SLUG.put("RS", "serbia")
        COUNTRY_CODE_TO_SLUG.put("SE", "sweden")
        COUNTRY_CODE_TO_SLUG.put("SI", "slovenia")
        COUNTRY_CODE_TO_SLUG.put("SK", "slovakia")
    }

    // Data container
    class PriceEntry {
        @JvmField var components: PriceDisplayUtils.Components? = null
        @JvmField var pricePerKwh: Double = 0.0
        @JvmField var pricePerKwhEur: Double = Double.NaN
        @JvmField var exchangeRatePerEur: Double = Double.NaN
        @JvmField var currency: String? = null
        @JvmField var startTime: OffsetDateTime = OffsetDateTime.MIN
        @JvmField var endTime: OffsetDateTime = OffsetDateTime.MIN
    }

    class PriceFetchResult {
        @JvmField val entries: List<PriceEntry>
        @JvmField val apiError: Boolean

        constructor(entries: List<PriceEntry>, apiError: Boolean) {
            this.entries = entries
            this.apiError = apiError
        }
    }

    class MirrorParseResult {
        @JvmField val entries: List<PriceEntry>
        @JvmField val apiError: Boolean

        constructor(entries: List<PriceEntry>, apiError: Boolean) {
            this.entries = entries
            this.apiError = apiError
        }
    }

    @JvmStatic
    fun getVatRate(country: String?): Double {
        return RegionConfig.getVatMultiplier(country)
    }

    /** Fetches prices for one local date, country and area from ENTSOE-Mirror. */
    @JvmStatic
    fun fetchPrices(
        year: Int,
        month: Int,
        day: Int,
        country: String,
        area: String,
    ): PriceFetchResult {
        val all: PriceFetchResult = fetchAvailablePrices(country, area)
        if (all.entries.isEmpty()) {
            return all
        }

        val targetDate: LocalDate = LocalDate.of(year, month, day)
        val list: MutableList<PriceEntry> = ArrayList()
        for (entry in all.entries) {
            if (targetDate.equals(entry.startTime.toLocalDate())) {
                list.add(entry)
            }
        }
        val apiError: Boolean = all.apiError || list.isEmpty()
        return PriceFetchResult(list, apiError)
    }

    /** Fetches all available prices for the selected country/area from ENTSOE-Mirror. */
    @JvmStatic
    fun fetchAvailablePrices(country: String, area: String): PriceFetchResult {
        val list: MutableList<PriceEntry> = ArrayList()
        var apiError: Boolean = false

        try {
            val document: JSONObject = fetchCountryDocument(country).prices
            val parsed: MirrorParseResult =
                parseMirrorResponse(document, RegionConfig.getZoneId(country), area, false)
            list.addAll(parsed.entries)
            apiError = parsed.apiError
        } catch (e: Exception) {
            Log.e(TAG, "Unable to fetch prices for " + country, e)
            apiError = true
        }

        if (list.isEmpty()) {
            apiError = true
        }

        return PriceFetchResult(list, apiError)
    }

    @JvmStatic
    @Throws(IOException::class)
    fun fetchCountryDocument(country: String): MirrorDocument {
        return fetchCountryDocument(country, { call -> }, { false })
    }

    @JvmStatic
    @Throws(IOException::class)
    fun fetchCountryDocument(
        country: String,
        onCall: Consumer<Call>,
        isCancelled: BooleanSupplier,
    ): MirrorDocument {
        val slug = COUNTRY_CODE_TO_SLUG.get(country)
        if (slug == null) throw IOException("Unknown price market: " + country)
        return MirrorDocument.load(
            country,
            { directory ->
                val request: Request =
                    Request.Builder()
                        .url(MIRROR_BASE_URL + directory + "/" + slug + ".json")
                        .header("User-Agent", "Flux-Android")
                        .build()
                val call: Call = HttpClientHolder.CLIENT.newCall(request)
                onCall.accept(call)
                if (isCancelled.getAsBoolean()) call.cancel()
                call.execute().use { response ->
                    if (!response.isSuccessful) {
                        throw IOException("Price mirror returned HTTP " + response.code)
                    }
                    response.body.string()
                }
            },
            isCancelled,
        )
    }

    @JvmStatic
    @Throws(IOException::class)
    fun fetchGeneration(): String {
        val request: Request = Request.Builder().url(MIRROR_BASE_URL + "generation.json").build()
        HttpClientHolder.CLIENT.newCall(request).execute().use { response ->
            if (!response.isSuccessful) {
                throw IOException("Generation mirror returned HTTP " + response.code)
            }
            return response.body.string()
        }
    }

    private object HttpClientHolder {
        val CLIENT: OkHttpClient =
            OkHttpClient.Builder()
                .connectTimeout(10, TimeUnit.SECONDS)
                .readTimeout(20, TimeUnit.SECONDS)
                .build()
    }

    @JvmStatic
    fun parseMirrorResponse(
        root: JSONObject,
        zoneId: ZoneId,
        areaCode: String?,
        allowEuroOnly: Boolean,
    ): MirrorParseResult {
        val entries: MutableList<PriceEntry> = ArrayList()
        var apiError: Boolean = false

        try {
            if (!root.isNull("error") && root.optString("error", "").length > 0) {
                apiError = true
            }

            val selectedArea = selectAreaObject(root, areaCode)
            if (selectedArea == null) {
                Log.w(TAG, "Area not found in mirror payload: " + areaCode)
                return MirrorParseResult(entries, true)
            }

            if (!selectedArea.isNull("error") && selectedArea.optString("error", "").length > 0) {
                apiError = true
            }

            val prices: JSONArray? = selectedArea.optJSONArray("prices")
            if (prices == null) {
                Log.w(TAG, "Missing prices array for area: " + areaCode)
                return MirrorParseResult(entries, true)
            }

            val payloadCurrency: String? =
                selectedArea.textOrNull("currency") ?: root.textOrNull("currency")
            val exchangeRateObject: JSONObject? = root.optJSONObject("exchange_rate")
            var exchangeRatePerEur: Double =
                resolveExchangeRatePerEur(
                    payloadCurrency,
                    exchangeRateObject,
                )

            for (i in 0 until prices.length()) {
                val obj: JSONObject? = prices.optJSONObject(i)
                if (obj == null) {
                    continue
                }

                var pricePerKwh: Double = obj.optDouble("price_per_kwh", Double.NaN)
                val pricePerMwhEur: Double = obj.optDouble("price_per_mwh_eur", Double.NaN)
                var pricePerKwhEur: Double =
                    resolveEuroPricePerKwh(
                        obj.optDouble("price_per_kwh_eur", Double.NaN),
                        pricePerMwhEur,
                    )
                val entryCurrency: String? = obj.textOrNull("currency") ?: payloadCurrency
                if ("EUR".equals(entryCurrency)) {
                    pricePerKwh = resolveEuroPricePerKwh(pricePerKwh, pricePerMwhEur)
                }
                if (!pricePerKwh.isFinite()) {
                    pricePerKwh = pricePerKwhEur * exchangeRatePerEur
                }
                if (!pricePerKwh.isFinite() && !(allowEuroOnly && pricePerKwhEur.isFinite())) {
                    continue
                }

                val start =
                    parseMirrorTime(
                        obj.textOrNull("start_local"),
                        obj.textOrNull("start_utc"),
                        zoneId,
                    )
                val end =
                    parseMirrorTime(
                        obj.textOrNull("end_local"),
                        obj.textOrNull("end_utc"),
                        zoneId,
                    )
                if (start == null || end == null || !end.isAfter(start)) {
                    continue
                }

                val entry = PriceEntry()
                entry.pricePerKwh = pricePerKwh
                entry.pricePerKwhEur = pricePerKwhEur
                entry.exchangeRatePerEur = exchangeRatePerEur
                entry.currency = entryCurrency
                entry.startTime = start
                entry.endTime = end
                normalizeLegacyCurrency(entry)
                entries.add(entry)
            }
        } catch (e: Exception) {
            Log.e(TAG, "Failed to parse mirror response", e)
            return MirrorParseResult(entries, true)
        }

        entries.sortBy { it.startTime }
        Log.d(TAG, describeEntriesForLog("parseMirrorResponse area=" + areaCode, entries))
        return MirrorParseResult(entries, apiError)
    }

    private fun selectAreaObject(root: JSONObject, areaCode: String?): JSONObject? {
        val areas: JSONArray? = root.optJSONArray("areas")
        if (areas != null) {
            for (i in 0 until areas.length()) {
                val area: JSONObject? = areas.optJSONObject(i)
                if (area == null) {
                    continue
                }
                if (areaCode != null && areaCode.equals(area.optString("area_code", ""))) {
                    return area
                }
            }
        }

        val rootAreaCode: String? = root.textOrNull("area_code")
        if (rootAreaCode != null && rootAreaCode.equals(areaCode)) {
            return root
        }

        // Older single-area payloads have an unlabelled prices array at the root.
        // When the mirror does supply area codes, never substitute a different market.
        return (if (areas == null && rootAreaCode == null) root else null)
    }

    private fun parseMirrorTime(
        localIso: String?,
        utcIso: String?,
        zoneId: ZoneId,
    ): OffsetDateTime? {
        try {
            if (localIso != null && localIso.length > 0) {
                return OffsetDateTime.parse(localIso, ISO_OFFSET_FORMATTER)
            }
            if (utcIso != null && utcIso.length > 0) {
                return OffsetDateTime.parse(utcIso, ISO_OFFSET_FORMATTER)
                    .atZoneSameInstant(zoneId)
                    .toOffsetDateTime()
            }
        } catch (ignore: Exception) {
            return null
        }
        return null
    }

    private fun resolveExchangeRatePerEur(
        payloadCurrency: String?,
        exchangeRateObject: JSONObject?,
    ): Double {
        if ("EUR".equals(payloadCurrency)) {
            return 1.0
        }
        if (exchangeRateObject == null) {
            return Double.NaN
        }

        val base: String = exchangeRateObject.optString("base", "")
        val quote: String = exchangeRateObject.optString("quote", "")
        val rate: Double = exchangeRateObject.optDouble("rate", Double.NaN)
        if (rate.isNaN() || rate <= 0.0) {
            return Double.NaN
        }
        if ("EUR".equals(base) && quote.equals(payloadCurrency)) {
            return rate
        }
        if (base.equals(payloadCurrency) && "EUR".equals(quote)) {
            return 1.0 / rate
        }
        return Double.NaN
    }

    /** Parses the stored JSON array string into PriceEntry objects. */
    @JvmStatic
    fun parseCombinedJson(combinedJson: String?): List<PriceEntry> {
        val list: MutableList<PriceEntry> = ArrayList()
        if (combinedJson == null || combinedJson.trim().length == 0) {
            return list
        }

        try {
            val arr = JSONArray(combinedJson)
            for (i in 0 until arr.length()) {
                val obj: JSONObject? = arr.optJSONObject(i)
                if (obj == null) {
                    continue
                }
                var pricePerKwh: Double = obj.optDouble("price_per_kWh", Double.NaN)
                if (pricePerKwh.isNaN()) {
                    pricePerKwh = obj.optDouble("price_per_kwh", Double.NaN)
                }
                if (!pricePerKwh.isFinite()) {
                    continue
                }

                val e = PriceEntry()
                e.pricePerKwh = pricePerKwh
                e.pricePerKwhEur = obj.optDouble("price_per_kwh_eur", Double.NaN)
                e.exchangeRatePerEur = obj.optDouble("exchange_rate_per_eur", Double.NaN)
                e.currency = obj.textOrNull("currency")
                try {
                    e.startTime =
                        OffsetDateTime.parse(obj.optString("time_start"), ISO_OFFSET_FORMATTER)
                    e.endTime =
                        OffsetDateTime.parse(obj.optString("time_end"), ISO_OFFSET_FORMATTER)
                    if (e.endTime.isAfter(e.startTime)) {
                        normalizeLegacyCurrency(e)
                        list.add(e)
                    }
                } catch (ignored: DateTimeParseException) {
                    // A damaged cached interval should not hide the remaining published prices.
                }
            }
        } catch (e: JSONException) {
            Log.e(TAG, "JSON parse error in parseCombinedJson()", e)
        }

        return list
    }

    @JvmStatic
    fun describeEntriesForLog(label: String, entries: List<PriceEntry>): String {
        val sb = StringBuilder(label)
        sb.append(" count=").append(entries.size)
        if (entries.isEmpty()) {
            return sb.toString()
        }

        val first: PriceEntry = entries.get(0)
        val last: PriceEntry = entries.get(entries.size - 1)
        sb.append(" range=")
            .append(formatLogTime(first.startTime))
            .append(" -> ")
            .append(formatLogTime(last.endTime))

        var anomalyCount: Int = 0
        var anomalies: StringBuilder = StringBuilder()
        for (i in 1 until entries.size) {
            val previous: PriceEntry = entries.get(i - 1)
            val current: PriceEntry = entries.get(i)
            val expectedMinutes: Long =
                Duration.between(previous.startTime, previous.endTime).toMinutes()
            val actualMinutes: Long =
                Duration.between(previous.startTime, current.startTime).toMinutes()
            if (expectedMinutes > 0 && actualMinutes != expectedMinutes) {
                anomalyCount++
                if (anomalyCount <= 4) {
                    if (anomalies.length == 0) {
                        anomalies.append(" anomalies=")
                    } else {
                        anomalies.append(", ")
                    }
                    anomalies
                        .append(formatLogTime(previous.startTime))
                        .append("->")
                        .append(formatLogTime(current.startTime))
                        .append(" actual=")
                        .append(actualMinutes)
                        .append("m expected=")
                        .append(expectedMinutes)
                        .append("m")
                }
            }
        }
        if (anomalyCount == 0) {
            sb.append(" anomalies=none")
        } else {
            sb.append(" anomalyCount=").append(anomalyCount).append(anomalies)
        }
        return sb.toString()
    }

    @JvmStatic
    fun describeEntryTimesForLog(entries: List<PriceEntry>): String {
        if (entries.isEmpty()) {
            return "[]"
        }

        val sb = StringBuilder("[")
        for (i in 0 until entries.size) {
            if (i > 0) {
                sb.append(", ")
            }
            val entry: PriceEntry = entries.get(i)
            sb.append(formatLogTime(entry.startTime))
                .append("=")
                .append(String.format(java.util.Locale.US, "%.4f", entry.pricePerKwh))
        }
        sb.append("]")
        return sb.toString()
    }

    private fun formatLogTime(time: OffsetDateTime): String {
        return time.atZoneSameInstant(ZoneId.systemDefault()).format(LOG_TIME_FORMATTER)
    }

    private fun normalizeLegacyCurrency(entry: PriceEntry) {
        if ("BGN".equals(entry.currency)) {
            entry.pricePerKwh =
                (if (entry.pricePerKwhEur.isFinite()) entry.pricePerKwhEur
                else entry.pricePerKwh / RegionConfig.BGN_PER_EUR)
            entry.pricePerKwhEur = entry.pricePerKwh
            entry.exchangeRatePerEur = 1.0
            entry.currency = "EUR"
        }
    }

    @JvmStatic
    fun resolveEuroPricePerKwh(perKwh: Double, perMwh: Double): Double {
        // Some older mirror entries copied the MWh field into both columns.
        if (perMwh.isFinite() && (!perKwh.isFinite() || perKwh == perMwh)) {
            return perMwh / 1000.0
        }
        return perKwh
    }

    @JvmStatic
    fun aggregateToHourly(entries: List<PriceEntry>): List<PriceEntry> {
        return aggregateToHourly(entries, WidgetPreferences.POOL_MODE_AVERAGE)
    }

    @JvmStatic
    fun aggregateToHourly(entries: List<PriceEntry>, poolMode: Int): List<PriceEntry> {
        return aggregateAligned(entries, 60, poolMode)
    }

    @JvmStatic
    fun aggregateConsecutive(
        entries: List<PriceEntry>,
        intervalMinutes: Int,
        poolMode: Int,
    ): List<PriceEntry> {
        val sorted = entries.sortedBy { it.startTime }

        if (intervalMinutes <= WidgetPreferences.INCREMENT_15_MINUTES) {
            return sorted
        }

        val aggregated: MutableList<PriceEntry> = ArrayList()
        var bucketStart: OffsetDateTime? = null
        var bucketEnd: OffsetDateTime? = null
        var lastEnd: OffsetDateTime? = null
        var weightedTotal: Double = 0.0
        var totalMinutes: Long = 0L
        var minPrice: Double = Double.POSITIVE_INFINITY
        var maxPrice: Double = Double.NEGATIVE_INFINITY

        for (entry in sorted) {
            val minutes: Long = Duration.between(entry.startTime, entry.endTime).toMinutes()
            if (minutes <= 0) {
                continue
            }

            if (bucketStart == null) {
                bucketStart = entry.startTime
                bucketEnd = bucketStart.plusMinutes(intervalMinutes.toLong())
            } else if (!entry.startTime.isBefore(bucketEnd)) {
                addAggregate(
                    aggregated,
                    bucketStart,
                    lastEnd,
                    weightedTotal,
                    totalMinutes,
                    minPrice,
                    maxPrice,
                    poolMode,
                )
                bucketStart = entry.startTime
                bucketEnd = bucketStart.plusMinutes(intervalMinutes.toLong())
                weightedTotal = 0.0
                totalMinutes = 0L
                minPrice = Double.POSITIVE_INFINITY
                maxPrice = Double.NEGATIVE_INFINITY
            }

            weightedTotal += entry.pricePerKwh * minutes
            totalMinutes += minutes
            minPrice = Math.min(minPrice, entry.pricePerKwh)
            maxPrice = Math.max(maxPrice, entry.pricePerKwh)
            lastEnd = entry.endTime
        }

        addAggregate(
            aggregated,
            bucketStart,
            lastEnd,
            weightedTotal,
            totalMinutes,
            minPrice,
            maxPrice,
            poolMode,
        )
        return aggregated
    }

    private fun aggregateAligned(
        entries: List<PriceEntry>,
        intervalMinutes: Int,
        poolMode: Int,
    ): List<PriceEntry> {
        val aggregates: MutableMap<OffsetDateTime, DoubleArray> = LinkedHashMap()
        for (entry in entries) {

            val minutes: Long = Duration.between(entry.startTime, entry.endTime).toMinutes()
            if (minutes <= 0) {
                continue
            }

            val bucketStart: OffsetDateTime =
                getAlignedBucketStart(entry.startTime, intervalMinutes)
            val agg: DoubleArray =
                aggregates.computeIfAbsent(
                    bucketStart,
                    { k ->
                        doubleArrayOf(0.0, 0.0, Double.POSITIVE_INFINITY, Double.NEGATIVE_INFINITY)
                    },
                )
            agg[0] += entry.pricePerKwh * minutes
            agg[1] += minutes
            agg[2] = Math.min(agg[2], entry.pricePerKwh)
            agg[3] = Math.max(agg[3], entry.pricePerKwh)
        }

        val aggregated: MutableList<PriceEntry> = ArrayList(aggregates.size)
        for (mapEntry in aggregates.entries) {
            val agg: DoubleArray = mapEntry.value
            if (agg[1] <= 0) {
                continue
            }

            val aggregatedEntry = PriceEntry()
            aggregatedEntry.startTime = mapEntry.key
            aggregatedEntry.endTime = mapEntry.key.plusMinutes(intervalMinutes.toLong())
            aggregatedEntry.pricePerKwh =
                resolveAggregatedPrice(agg[0], agg[1], agg[2], agg[3], poolMode)
            aggregated.add(aggregatedEntry)
        }

        aggregated.sortBy { it.startTime }
        return aggregated
    }

    private fun getAlignedBucketStart(
        startTime: OffsetDateTime,
        intervalMinutes: Int,
    ): OffsetDateTime {
        val minuteOfDay: Int = startTime.getHour() * 60 + startTime.getMinute()
        return startTime
            .truncatedTo(ChronoUnit.MINUTES)
            .minusMinutes((minuteOfDay % intervalMinutes).toLong())
    }

    private fun addAggregate(
        output: MutableList<PriceEntry>,
        start: OffsetDateTime?,
        end: OffsetDateTime?,
        weightedTotal: Double,
        totalMinutes: Long,
        minPrice: Double,
        maxPrice: Double,
        poolMode: Int,
    ) {
        if (start == null || end == null || totalMinutes <= 0) {
            return
        }

        val aggregate = PriceEntry()
        aggregate.startTime = start
        aggregate.endTime = end
        aggregate.pricePerKwh =
            resolveAggregatedPrice(
                weightedTotal,
                totalMinutes.toDouble(),
                minPrice,
                maxPrice,
                poolMode,
            )
        output.add(aggregate)
    }

    private fun resolveAggregatedPrice(
        weightedTotal: Double,
        totalMinutes: Double,
        minPrice: Double,
        maxPrice: Double,
        poolMode: Int,
    ): Double {
        if (poolMode == WidgetPreferences.POOL_MODE_MIN) {
            return minPrice
        }
        if (poolMode == WidgetPreferences.POOL_MODE_MAX) {
            return maxPrice
        }
        return weightedTotal / totalMinutes
    }
}
