package io.github.simonhalvdansson.flux

import android.content.Context
import android.util.Log
import java.nio.charset.StandardCharsets
import org.json.JSONObject

/** Offline household network benchmarks, in major currency units per kWh. */
@JvmRecord
data class GridFeeEstimate(
    val perKwh: Double,
    val source: Source,
    val scope: String,
    val operators: Int,
) {
    enum class Source {
        EUROSTAT(
            R.string.fee_source_eurostat,
            "https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_204_c/default/table?lang=en",
        ),
        CZECH(
            R.string.fee_source_czech,
            "https://eru.gov.cz/eru-vydal-zmenovy-cenovy-vymer-kterym-upravuje-regulovane-ceny-na-rok-2026",
        ),
        GERMAN(
            R.string.fee_source_german,
            "https://www.bdew.de/media/documents/BDEW_Strompreisanalyse_102026_1.pdf",
        ),
        DANISH(
            R.string.fee_source_danish,
            "https://forsyningstilsynet.dk/analyser-og-tal/forbrugerpriser/elpriser",
        ),
        NORWEGIAN(R.plurals.fee_source_norwegian, "https://api.nve.no/doc/nettleietariffer/"),
        SWEDISH(
            R.plurals.fee_source_swedish,
            "https://ei.se/om-oss/statistik-och-oppna-data/natavgifter---elnat",
        ),
        SWISS(
            R.string.fee_source_swiss,
            "https://www.elcom.admin.ch/en/tariff-data-and-visualisations",
        ),
        ITALIAN(
            R.string.fee_source_italian,
            "https://www.arera.it/comunicati-stampa/dettaglio/elettricita-maggior-tutela-373-nel-iv-trimestre-2026-per-i-clienti-vulnerabili",
        ),
        DUTCH(R.string.fee_source_dutch, "https://www.cbs.nl/en-gb/figures/detail/85592ENG");

        @JvmField val caption: Int
        @JvmField val url: String

        constructor(caption: Int, url: String) {
            this.caption = caption
            this.url = url
        }
    }

    fun description(context: Context): String {
        if (source == Source.NORWEGIAN || source == Source.SWEDISH) {
            return context
                .getResources()
                .getQuantityString(source.caption, operators, scope, operators)
        }
        return context.getString(source.caption, scope)
    }

    companion object {
        private var rates: JSONObject? = null

        @Synchronized
        @JvmStatic
        fun find(context: Context, country: String, area: String): GridFeeEstimate? {
            val market = RegionConfig.getCountry(country)
            if (market == null || RegionConfig.getAreaLabel(country, area) == null) return null
            try {
                if (rates == null) {
                    context.getResources().openRawResource(R.raw.grid_fee_estimates).use { stream ->
                        rates = JSONObject(String(stream.readAllBytes(), StandardCharsets.UTF_8))
                    }
                }
                var rate = checkNotNull(rates).optJSONObject(area)
                val zoneRate: Boolean = rate != null && market.hasMultipleAreas()
                if (rate == null) rate = checkNotNull(rates).optJSONObject(country)
                if (rate == null || !market.getCurrency().equals(rate.getString("currency")))
                    return null
                val amount: Double = rate.getDouble("perKwh")
                if (!java.lang.Double.isFinite(amount) || amount < 0) return null
                return GridFeeEstimate(
                    amount,
                    Source.valueOf(rate.getString("source")),
                    (if (zoneRate) area else market.getDisplayName()),
                    rate.optInt("operators"),
                )
            } catch (ex: Exception) {
                Log.w("FluxGridFee", "Unable to read the grid fee estimate for " + area, ex)
                return null
            }
        }
    }
}
