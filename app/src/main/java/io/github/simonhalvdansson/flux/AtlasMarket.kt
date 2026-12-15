package io.github.simonhalvdansson.flux

import java.util.ArrayList
import java.util.Arrays
import org.json.JSONException
import org.json.JSONObject

/** Holds the published intervals in a common wholesale unit, independently from household fees. */
class AtlasMarket {
    class Rate {
        @JvmField val start: Long
        @JvmField val end: Long
        @JvmField val eurosPerMwh: Double

        constructor(start: Long, end: Long, eurosPerMwh: Double) {
            this.start = start
            this.end = end
            this.eurosPerMwh = eurosPerMwh
        }
    }

    class Quote {
        @JvmField val zones: DoubleArray
        @JvmField val published: Int
        @JvmField val mean: Double

        constructor(zones: DoubleArray) {
            this.zones = zones
            var sum: Double = 0.0
            var count: Int = 0
            for (value in zones) {
                if (java.lang.Double.isFinite(value)) {
                    sum += value
                    count++
                }
            }
            published = count
            mean = (if (count == 0) Double.NaN else sum / count)
        }
    }

    private val zones: List<List<Rate>>
    @JvmField val first: Long
    @JvmField val end: Long

    constructor(zones: List<List<Rate>>) {
        this.zones = zones
        var earliest: Long = Long.MAX_VALUE
        var latest: Long = Long.MIN_VALUE
        for (rates in zones) {
            if (!rates.isEmpty()) {
                earliest = Math.min(earliest, rates.get(0).start)
                latest = Math.max(latest, rates.get(rates.size - 1).end)
            }
        }
        first = earliest
        end = latest
    }

    fun at(epochSecond: Long): Quote {
        val values: DoubleArray = DoubleArray(zones.size)
        Arrays.fill(values, Double.NaN)
        for (i in 0 until zones.size) {
            for (rate in zones.get(i)) {
                if (rate.start > epochSecond) break
                if (epochSecond < rate.end) {
                    values[i] = rate.eurosPerMwh
                    break
                }
            }
        }
        return Quote(values)
    }

    companion object {

        @JvmStatic
        @Throws(JSONException::class)
        fun parse(payload: String, market: RegionConfig.Country): AtlasMarket {
            return parse(MirrorDocument.parseCached(payload, market.getCode()), market)
        }

        @JvmStatic
        @Throws(JSONException::class)
        fun parse(payload: MirrorDocument, market: RegionConfig.Country): AtlasMarket {
            val document: JSONObject = payload.prices
            val code: String = document.optString("country_code", market.getCode())
            if (!market.getCode().equals(code)) throw JSONException("Unexpected market " + code)
            if (
                market.hasMultipleAreas() &&
                    document.optJSONArray("areas") == null &&
                    document.isNull("area_code")
            ) {
                throw JSONException("Missing bidding zone for " + code)
            }
            val zones: MutableList<List<Rate>> = ArrayList()
            for (area in market.getAreas()) {
                val rates: MutableList<Rate> = ArrayList()
                val result: PriceFetcher.MirrorParseResult =
                    PriceFetcher.parseMirrorResponse(
                        document,
                        market.getZoneId(),
                        area.getCode(),
                        true,
                    )
                for (entry in result.entries) {
                    var euros: Double = entry.pricePerKwhEur
                    if (!java.lang.Double.isFinite(euros)) {
                        if ("EUR".equals(entry.currency)) euros = entry.pricePerKwh
                        else if (entry.exchangeRatePerEur > 0)
                            euros = entry.pricePerKwh / entry.exchangeRatePerEur
                    }
                    if (java.lang.Double.isFinite(euros)) {
                        rates.add(
                            Rate(
                                entry.startTime.toEpochSecond(),
                                entry.endTime.toEpochSecond(),
                                euros * 1000,
                            )
                        )
                    }
                }
                zones.add(rates)
            }
            return AtlasMarket(zones)
        }
    }
}
