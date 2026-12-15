package io.github.simonhalvdansson.flux

import org.json.JSONException
import org.json.JSONObject
import java.time.Instant

/** Reported generation for one complete delivery hour, independent of the spot interval. */
internal data class GenerationMix(val start: Instant, val shares: Map<Source, Double>) {
    enum class Source {
        HYDRO, WIND, SOLAR, NUCLEAR, FOSSIL, BIOMASS, OTHER;

        companion object {
            fun from(code: String) = when (code) {
                "B10", "B11", "B12" -> HYDRO
                "B18", "B19" -> WIND
                "B16" -> SOLAR
                "B14" -> NUCLEAR
                "B02", "B03", "B04", "B05", "B06", "B07", "B08" -> FOSSIL
                "B01" -> BIOMASS
                else -> OTHER
            }
        }
    }

    companion object {
        fun read(json: String, area: String, now: Instant): GenerationMix? {
            try {
                val feed = JSONObject(json)
                if (feed.optInt("version") != 1) return null
                val row = feed.getJSONObject("areas").getJSONObject(area)
                val start = row.getLong("start")
                // The mirror can lag overnight. Show at most a day of history, always
                // labelled with the observation interval rather than the current price slot.
                if (start % 3600L != 0L || start !in now.epochSecond - 86_400..now.epochSecond - 3600)
                    return null
                val generation = row.getJSONObject("mw")
                val amounts = mutableMapOf<Source, Double>()
                for (code in generation.keys()) {
                    val mw = generation.getDouble(code)
                    if (!mw.isFinite() || mw < 0) return null
                    if (mw == 0.0) continue
                    val source = Source.from(code)
                    amounts[source] = (amounts[source] ?: 0.0) + mw
                }
                val total = amounts.values.sum()
                if (!total.isFinite() || total <= 0) return null
                val shares = amounts.entries.sortedByDescending { it.value }.associate { it.key to it.value / total }
                return GenerationMix(Instant.ofEpochSecond(start), shares)
            } catch (_: JSONException) {
                return null
            }
        }
    }
}
