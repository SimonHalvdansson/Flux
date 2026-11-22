package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.time.OffsetDateTime;
import java.util.List;

import static org.junit.Assert.assertEquals;

@RunWith(AndroidJUnit4.class)
public class AdjustedPricesTest {
    @Test public void repeatedReadsIsolateCallersAndHonorNewPricesAndSettings() throws Exception {
        Context context = InstrumentationRegistry.getInstrumentation().getContext();
        SharedPreferences prefs = context.getSharedPreferences("price-reader-test", Context.MODE_PRIVATE);
        OffsetDateTime end = OffsetDateTime.parse("2026-03-30T00:00:00+02:00");
        JSONArray prices = new JSONArray();
        for (int i = 0; i < 4; i++) {
            OffsetDateTime start = end.minusMinutes(15);
            prices.put(new JSONObject().put("price_per_kWh", .4).put("time_start", start)
                    .put("time_end", end).put("currency", "NOK").put("price_per_kwh_eur", .04)
                    .put("exchange_rate_per_eur", 10));
            end = start;
        }
        prefs.edit().clear().putString(PriceRepository.KEY_JSON_DATA, prices.toString())
                .putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "NO")
                .putBoolean(PriceUpdateJobService.KEY_APPLY_VAT, false).apply();
        List<PriceFetcher.PriceEntry> first = CurrentPriceResolver.getAdjustedEntries(context, prefs);
        assertEquals(end, first.get(0).startTime);
        first.get(0).pricePerKwh = -30;
        first.clear();
        List<PriceFetcher.PriceEntry> next = CurrentPriceResolver.getAdjustedEntries(context, prefs);
        assertEquals(4, next.size());
        assertEquals(.4, next.get(0).pricePerKwh, 1e-9);
        prefs.edit().putBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true).apply();
        PriceFetcher.PriceEntry taxed = CurrentPriceResolver.getAdjustedEntries(context, prefs).get(0);
        assertEquals(.5, taxed.pricePerKwh, 1e-9);
        assertEquals(.05, taxed.pricePerKwhEur, 1e-9);
        prefs.edit().putString(PriceRepository.KEY_JSON_DATA, "[]").apply();
        assertEquals(0, CurrentPriceResolver.getAdjustedEntries(context, prefs).size());
    }
}
