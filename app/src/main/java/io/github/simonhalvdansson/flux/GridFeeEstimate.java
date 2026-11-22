package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.util.Log;

import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

/** Offline household network benchmarks, in major currency units per kWh. */
record GridFeeEstimate(double perKwh, Source source, String scope, int operators) {
    enum Source {
        EUROSTAT(R.string.fee_source_eurostat, "https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_204_c/default/table?lang=en"),
        CZECH(R.string.fee_source_czech, "https://eru.gov.cz/eru-vydal-zmenovy-cenovy-vymer-kterym-upravuje-regulovane-ceny-na-rok-2026"),
        GERMAN(R.string.fee_source_german, "https://www.bdew.de/media/documents/BDEW_Strompreisanalyse_102026_1.pdf"),
        DANISH(R.string.fee_source_danish, "https://forsyningstilsynet.dk/analyser-og-tal/forbrugerpriser/elpriser"),
        NORWEGIAN(R.plurals.fee_source_norwegian, "https://api.nve.no/doc/nettleietariffer/"),
        SWEDISH(R.plurals.fee_source_swedish, "https://ei.se/om-oss/statistik-och-oppna-data/natavgifter---elnat"),
        SWISS(R.string.fee_source_swiss, "https://www.elcom.admin.ch/en/tariff-data-and-visualisations"),
        ITALIAN(R.string.fee_source_italian, "https://www.arera.it/comunicati-stampa/dettaglio/elettricita-maggior-tutela-373-nel-iv-trimestre-2026-per-i-clienti-vulnerabili"),
        DUTCH(R.string.fee_source_dutch, "https://www.cbs.nl/en-gb/figures/detail/85592ENG");

        final int caption;
        final String url;

        Source(int caption, String url) {
            this.caption = caption;
            this.url = url;
        }
    }

    private static JSONObject rates;

    String description(Context context) {
        if (source == Source.NORWEGIAN || source == Source.SWEDISH) {
            return context.getResources().getQuantityString(source.caption, operators, scope, operators);
        }
        return context.getString(source.caption, scope);
    }

    static synchronized GridFeeEstimate find(Context context, String country, String area) {
        RegionConfig.Country market = RegionConfig.getCountry(country);
        if (market == null || RegionConfig.getAreaLabel(country, area) == null) return null;
        try {
            if (rates == null) {
                try (InputStream stream = context.getResources().openRawResource(R.raw.grid_fee_estimates)) {
                    rates = new JSONObject(new String(stream.readAllBytes(), StandardCharsets.UTF_8));
                }
            }
            JSONObject rate = rates.optJSONObject(area);
            boolean zoneRate = rate != null && market.hasMultipleAreas();
            if (rate == null) rate = rates.optJSONObject(country);
            if (rate == null || !market.getCurrency().equals(rate.getString("currency"))) return null;
            double amount = rate.getDouble("perKwh");
            if (!Double.isFinite(amount) || amount < 0) return null;
            return new GridFeeEstimate(amount, Source.valueOf(rate.getString("source")),
                    zoneRate ? area : market.getDisplayName(), rate.optInt("operators"));
        } catch (IOException | JSONException | IllegalArgumentException ex) {
            Log.w("FluxGridFee", "Unable to read the grid fee estimate for " + area, ex);
            return null;
        }
    }
}
