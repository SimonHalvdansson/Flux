package io.github.simonhalvdansson.flux;

import android.content.SharedPreferences;

import java.util.Locale;

public final class GridFeePreferences {

    public static final String KEY_GRID_FEE = "grid_fee";
    public static final String KEY_GRID_FEE_PREFIX = KEY_GRID_FEE + "_";

    private GridFeePreferences() {
    }

    public static String getPreferenceKey(String countryCode) {
        String country = sanitizeCountryCode(countryCode);
        return KEY_GRID_FEE_PREFIX + ("BG".equals(country) ? "BG_euro_cents" : country);
    }

    static String getPreferenceKey(String countryCode, String area) {
        RegionConfig.Country market = RegionConfig.getCountry(countryCode);
        String key = getPreferenceKey(countryCode);
        if (market == null || !market.hasMultipleAreas() || RegionConfig.getAreaLabel(countryCode, area) == null) {
            return key;
        }
        return key + "_" + area;
    }

    public static synchronized String getSavedGridFee(SharedPreferences prefs, String countryCode) {
        countryCode = sanitizeCountryCode(countryCode);
        String oldKey = KEY_GRID_FEE_PREFIX + countryCode;
        String key = getPreferenceKey(countryCode);
        // Keep old country-wide settings as the fallback for zones without an override.
        boolean oldCurrency = !key.equals(oldKey) && prefs.contains(oldKey);
        if (oldCurrency || prefs.contains(KEY_GRID_FEE)) {
            var edit = prefs.edit().remove(KEY_GRID_FEE);
            if (oldCurrency) edit.remove(oldKey);
            if (!prefs.contains(key)) {
                String old = prefs.getString(oldCurrency ? oldKey : KEY_GRID_FEE, null);
                edit.putString(key, fromLegacy(old, countryCode));
            }
            edit.apply();
        }
        String selected = RegionConfig.getCountry(countryCode) == null ? null : PriceRepository.getSelectedArea(prefs, countryCode);
        return preview(prefs, countryCode, selected, false);
    }

    static String preview(SharedPreferences prefs, String countryCode, String area, boolean ownsLegacyFee) {
        String saved = prefs.getString(getPreferenceKey(countryCode, area), null);
        if (saved == null) saved = prefs.getString(getPreferenceKey(countryCode), null);
        if (saved != null) return normalizeSavedValue(saved);
        String old = prefs.getString(KEY_GRID_FEE_PREFIX + sanitizeCountryCode(countryCode), null);
        if (old == null && ownsLegacyFee) old = prefs.getString(KEY_GRID_FEE, null);
        return fromLegacy(old, countryCode);
    }

    private static String fromLegacy(String raw, String country) {
        String value = normalizeSavedValue(raw);
        if (!"BG".equals(country) || value.equals("0")) return value;
        double lev = PriceDisplayUtils.parseGridFee(value);
        return PriceDisplayUtils.formatPrice(lev / RegionConfig.BGN_PER_EUR, "BG");
    }

    private static String normalizeSavedValue(String value) {
        if (value == null || value.trim().isEmpty()) {
            return "0";
        }
        return value;
    }

    private static String sanitizeCountryCode(String countryCode) {
        if (countryCode == null || countryCode.trim().isEmpty()) {
            return "NO";
        }
        return countryCode.trim().toUpperCase(Locale.US);
    }
}
