package io.github.simonhalvdansson.flux;

import static org.junit.Assert.*;

import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.widget.EditText;

import androidx.appcompat.app.AlertDialog;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import org.json.JSONArray;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;

@RunWith(AndroidJUnit4.class)
public class GridFeeEstimateTest {
    private final Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();

    @Test public void everySupportedZoneHasAnEstimateInItsDisplayCurrency() {
        for (RegionConfig.Country country : RegionConfig.getCountries()) {
            for (RegionConfig.Area area : country.getAreas()) {
                String code = country.getCode();
                GridFeeEstimate estimate = GridFeeEstimate.find(context, code, area.getCode());
                assertNotNull(area.getCode(), estimate);
                String amount = PriceDisplayUtils.formatPrice(estimate.perKwh(), code);
                assertEquals(area.getCode(), estimate.perKwh(), PriceDisplayUtils.parseGridFee(amount, code, null),
                        .00501 / country.getPriceDisplayMultiplier());
            }
        }
        assertEquals(0.70114, GridFeeEstimate.find(context, "DK", "DK1").perKwh(), .00001);
        assertEquals(0.86828, GridFeeEstimate.find(context, "DK", "DK2").perKwh(), .00001);
        assertEquals("0,84", PriceDisplayUtils.formatPrice(GridFeeEstimate.find(context, "NO", "NO3").perKwh(), "NO"));
        assertEquals("NO4", GridFeeEstimate.find(context, "NO", "NO4").scope());
        assertNotEquals(GridFeeEstimate.find(context, "SE", "SE1").perKwh(),
                GridFeeEstimate.find(context, "SE", "SE4").perKwh(), .001);
        assertEquals(.02379, GridFeeEstimate.find(context, "NL", "NL").perKwh(), .00001);
        assertEquals(1.65567, GridFeeEstimate.find(context, "SE", "SE3").perKwh(), .00001);
        assertNotEquals(GridFeeEstimate.find(context, "DE", "DE-LU").perKwh(),
                GridFeeEstimate.find(context, "LU", "LU").perKwh(), .001);
        assertEquals("EUR", RegionConfig.getCurrency("BG"));
        assertNull(GridFeeEstimate.find(context, "NO", "DK1"));
    }

    @Test public void legacyFeesAndBulgarianCacheKeepTheirMonetaryValue() throws Exception {
        SharedPreferences p = InstrumentationRegistry.getInstrumentation().getContext()
                .getSharedPreferences("fee-migration-test", Context.MODE_PRIVATE);
        p.edit().clear().putString("grid_fee_NO", "0,37")
                .putString(PriceUpdateJobService.KEY_SELECTED_AREA, "NO2").apply();
        String key = GridFeePreferences.getPreferenceKey("NO", "NO2");
        p.edit().putString(key, "0,31").apply();
        assertEquals("0,31", GridFeePreferences.getSavedGridFee(p, "NO"));
        assertEquals("0,37", GridFeePreferences.preview(p, "NO", "NO1", false));
        p.edit().putString("grid_fee_BG", "0,195583").apply();
        assertEquals(.10, PriceDisplayUtils.parseGridFee(GridFeePreferences.preview(p, "BG", "BG", false), "BG", p), 1e-8);
        for (int i = 0; i < 2; i++) {
            assertEquals(.10, PriceDisplayUtils.parseGridFee(GridFeePreferences.getSavedGridFee(p, "BG"), "BG", p), 1e-8);
        }
        assertFalse(p.contains("grid_fee_BG"));
        JSONObject oldPrice = new JSONObject().put("price_per_kWh", .195583).put("currency", "BGN")
                .put("time_start", "2025-12-31T00:00:00Z").put("time_end", "2025-12-31T00:15:00Z");
        var price = PriceFetcher.parseCombinedJson(new JSONArray().put(oldPrice).toString()).get(0);
        assertEquals("EUR", price.currency);
        assertEquals(.10, price.pricePerKwh, 1e-8);
        assertEquals(1, price.exchangeRatePerEur, 0);
    }

    @Test public void estimateStaysEditableAndOnlySaveAppliesIt() {
        SharedPreferences prefs = PriceRepository.getPreferences(context);
        String country = PriceRepository.getSelectedCountryCode(context, prefs);
        String area = PriceRepository.getSelectedArea(prefs, country);
        String key = GridFeePreferences.getPreferenceKey(country, area);
        GridFeePreferences.getSavedGridFee(prefs, country);
        String original = prefs.getString(key, null);
        try (ActivityScenario<SettingsActivity> scenario = ActivityScenario.launch(
                new Intent(context, SettingsActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))) {
            scenario.onActivity(screen -> SettingsActivity.SettingsDialog.show(screen, R.string.grid_fee_label));
            InstrumentationRegistry.getInstrumentation().waitForIdleSync();
            scenario.onActivity(screen -> {
                String amount = PriceDisplayUtils.formatPrice(GridFeeEstimate.find(context, country, area).perKwh(), country, prefs);
                AlertDialog first = feeDialog(screen);
                first.findViewById(R.id.fee_estimate).performClick();
                EditText field = first.findViewById(R.id.settings_fee_field);
                assertEquals(amount, field.getText().toString());
                assertEquals(original, prefs.getString(key, null));
                first.getButton(DialogInterface.BUTTON_NEGATIVE).performClick();
            });
            scenario.onActivity(screen -> {
                assertEquals(original, prefs.getString(key, null));
                SettingsActivity.SettingsDialog.show(screen, R.string.grid_fee_label);
            });
            InstrumentationRegistry.getInstrumentation().waitForIdleSync();
            scenario.onActivity(screen -> {
                AlertDialog second = feeDialog(screen);
                second.findViewById(R.id.fee_estimate).performClick();
                EditText field = second.findViewById(R.id.settings_fee_field);
                field.setText("0,42");
                assertEquals("0,42", field.getText().toString());
                second.getButton(DialogInterface.BUTTON_POSITIVE).performClick();
                assertEquals("0,42", prefs.getString(key, null));
            });
        } finally {
            prefs.edit().putString(key, original).apply();
            WidgetPresenceUtils.runUpdateAsync(context, WidgetPresenceUtils::updateAllWidgets);
        }
    }

    private static AlertDialog feeDialog(SettingsActivity screen) {
        var fragments = screen.getSupportFragmentManager();
        var fragment = (SettingsActivity.SettingsDialog) fragments.findFragmentByTag("settings_choice");
        return (AlertDialog) fragment.requireDialog();
    }
}
