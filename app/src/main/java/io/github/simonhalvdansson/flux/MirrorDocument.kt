package io.github.simonhalvdansson.flux

import java.io.IOException
import java.time.Instant
import java.time.ZoneOffset
import java.util.HashSet
import java.util.function.BooleanSupplier
import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject

/** Translates each compact country response once, preserving the existing common price parser. */
class MirrorDocument {
    @JvmField val raw: String
    @JvmField val prices: JSONObject

    fun interface Loader {

        @Throws(IOException::class) fun fetch(directory: String): String
    }

    private constructor(raw: String, prices: JSONObject) {
        this.raw = raw
        this.prices = prices
    }

    /** Atlas keeps original wire bytes on disk; installations may already have legacy documents. */
    companion object {
        private const val COMPACT_DIR: String = "data-v2"
        private const val LEGACY_DIR: String = "data"

        @JvmStatic
        @Throws(IOException::class)
        fun load(country: String, loader: Loader, isCancelled: BooleanSupplier): MirrorDocument {
            if (isCancelled.getAsBoolean()) throw IOException("Price request cancelled")
            var compactFailure: Exception
            try {
                val raw: String = loader.fetch(COMPACT_DIR)
                return MirrorDocument(raw, expandCompact(JSONObject(raw), country))
            } catch (failure: Exception) {
                compactFailure = failure
            }

            // An aborted welcome preview must not start another call for its obsolete country.
            if (isCancelled.getAsBoolean())
                throw IOException("Price request cancelled", compactFailure)
            try {
                val raw: String = loader.fetch(LEGACY_DIR)
                return MirrorDocument(raw, JSONObject(raw))
            } catch (failure: Exception) {
                val unavailable =
                    IOException("No usable price mirror response for " + country, failure)
                unavailable.addSuppressed(compactFailure)
                throw unavailable
            }
        }

        @JvmStatic
        @Throws(JSONException::class)
        fun parseCached(raw: String, country: String): MirrorDocument {
            var document: JSONObject = JSONObject(raw)
            if (document.optInt("version", 0) == 2) document = expandCompact(document, country)
            return MirrorDocument(raw, document)
        }

        private @Throws(JSONException::class) fun expandCompact(
            root: JSONObject,
            country: String,
        ): JSONObject {
            if (
                wholeNumber(root.get("version")) != 2L || !country.equals(root.get("country_code"))
            ) {
                throw JSONException("Unsupported compact price feed or incorrect country")
            }
            val currency: String = nonEmptyString(root.get("currency"))
            if (!currency.matches(Regex("[A-Z]{3}")))
                throw JSONException("Invalid compact currency")
            val exchange = root.optJSONObject("exchange_rate")
            val publishedRate: Any? = (if (exchange == null) null else exchange.opt("rate"))
            val rate: Double =
                (if ("EUR".equals(currency)) 1.0
                else (if (publishedRate is Number) publishedRate.toDouble() else Double.NaN))

            val decoded: JSONObject =
                JSONObject()
                    .put("country_code", country)
                    .put("currency", currency)
                    .put("exchange_rate", root.opt("exchange_rate"))
                    .put("error", root.opt("error"))
            val areas: JSONArray = root.getJSONArray("areas")
            val decodedAreas = JSONArray()
            val areaCodes: MutableSet<String> = HashSet()
            for (a in 0 until areas.length()) {
                val area: JSONObject = areas.getJSONObject(a)
                val areaCode: String = nonEmptyString(area.get("area_code"))
                if (!areaCodes.add(areaCode)) {
                    throw JSONException("Duplicate compact area code")
                }
                val decodedPrices = JSONArray()
                val runs: JSONArray = area.getJSONArray("runs")
                var previousEnd: Long = Long.MIN_VALUE
                for (r in 0 until runs.length()) {
                    val run: JSONArray = runs.getJSONArray(r)
                    if (run.length() != 3 && run.length() != 4) {
                        throw JSONException("Invalid compact run")
                    }
                    var start: Long = wholeNumber(run.get(0))
                    val step: Long = wholeNumber(run.get(1))
                    val euros: JSONArray = run.getJSONArray(2)
                    val local: JSONArray? = (if (run.length() == 4) run.getJSONArray(3) else null)
                    if (
                        step <= 0 ||
                            start < previousEnd ||
                            euros.length() == 0 ||
                            (local != null && local.length() != euros.length()) ||
                            (local == null && (!rate.isFinite() || rate <= 0))
                    ) {
                        throw JSONException("Invalid compact intervals or exchange rate")
                    }

                    for (i in 0 until euros.length()) {
                        val priceEur: Double = finiteNumber(euros.get(i)) / 1000.0
                        val priceLocal: Double? =
                            (if (local == null) priceEur * rate else finiteNumber(local.get(i)))
                        try {
                            val end: Long = Math.addExact(start, step)
                            decodedPrices.put(
                                JSONObject()
                                    .put(
                                        "start_utc",
                                        Instant.ofEpochSecond(start)
                                            .atOffset(ZoneOffset.UTC)
                                            .toInstant()
                                            .toString(),
                                    )
                                    .put(
                                        "end_utc",
                                        Instant.ofEpochSecond(end)
                                            .atOffset(ZoneOffset.UTC)
                                            .toInstant()
                                            .toString(),
                                    )
                                    .put("price_per_kwh", priceLocal)
                                    .put("price_per_kwh_eur", priceEur)
                            )
                            start = end
                        } catch (failure: Exception) {
                            throw JSONException("Invalid compact interval timestamp")
                        }
                    }
                    previousEnd = start
                }
                decodedAreas.put(
                    JSONObject()
                        .put("area_code", areaCode)
                        .put("error", area.opt("error"))
                        .put("prices", decodedPrices)
                )
            }
            return decoded.put("areas", decodedAreas)
        }

        private @Throws(JSONException::class) fun nonEmptyString(value: Any): String {
            if (value !is String || value.isBlank()) {
                throw JSONException("Expected non-empty compact string")
            }
            return value
        }

        private @Throws(JSONException::class) fun finiteNumber(value: Any): Double {
            if (value !is Number || !value.toDouble().isFinite()) {
                throw JSONException("Expected finite compact price number")
            }
            return value.toDouble()
        }

        private @Throws(JSONException::class) fun wholeNumber(value: Any): Long {
            val number: Double = finiteNumber(value)
            if (
                number != Math.rint(number) ||
                    number < -9.223372036854776E18 ||
                    number >= 9.223372036854776E18
            ) {
                throw JSONException("Expected a compact integer")
            }
            return (value as Number).toLong()
        }
    }
}
