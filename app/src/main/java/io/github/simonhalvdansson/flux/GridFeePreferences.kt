package io.github.simonhalvdansson.flux

import android.content.SharedPreferences
import java.util.Locale

object GridFeePreferences {
    const val KEY_GRID_FEE: String = "grid_fee"
    @JvmField val KEY_GRID_FEE_PREFIX: String = KEY_GRID_FEE + "_"

    @JvmStatic
    fun getPreferenceKey(countryCode: String): String {
        val country: String = sanitizeCountryCode(countryCode)
        return KEY_GRID_FEE_PREFIX + ((if ("BG".equals(country)) "BG_euro_cents" else country))
    }

    @JvmStatic
    fun getPreferenceKey(countryCode: String, area: String?): String {
        val market = RegionConfig.getCountry(countryCode)
        val key: String = getPreferenceKey(countryCode)
        if (
            market == null ||
                !market.hasMultipleAreas() ||
                RegionConfig.getAreaLabel(countryCode, area) == null
        ) {
            return key
        }
        return key + "_" + area
    }

    @Synchronized
    @JvmStatic
    fun getSavedGridFee(prefs: SharedPreferences, countryCode: String): String {
        val countryCode = sanitizeCountryCode(countryCode)
        val oldKey: String = KEY_GRID_FEE_PREFIX + countryCode
        val key: String = getPreferenceKey(countryCode)
        // Keep old country-wide settings as the fallback for zones without an override.
        val oldCurrency: Boolean = !key.equals(oldKey) && prefs.contains(oldKey)
        if (oldCurrency || prefs.contains(KEY_GRID_FEE)) {
            val edit = prefs.edit().remove(KEY_GRID_FEE)
            if (oldCurrency) edit.remove(oldKey)
            if (!prefs.contains(key)) {
                val old = prefs.getString((if (oldCurrency) oldKey else KEY_GRID_FEE), null)
                edit.putString(key, fromLegacy(old, countryCode))
            }
            edit.apply()
        }
        val selected: String? =
            (if (RegionConfig.getCountry(countryCode) == null) null
            else PriceRepository.getSelectedArea(prefs, countryCode))
        return preview(prefs, countryCode, selected, false)
    }

    @JvmStatic
    fun preview(
        prefs: SharedPreferences,
        countryCode: String,
        area: String?,
        ownsLegacyFee: Boolean,
    ): String {
        var saved = prefs.getString(getPreferenceKey(countryCode, area), null)
        if (saved == null) saved = prefs.getString(getPreferenceKey(countryCode), null)
        if (saved != null) return normalizeSavedValue(saved)
        var old = prefs.getString(KEY_GRID_FEE_PREFIX + sanitizeCountryCode(countryCode), null)
        if (old == null && ownsLegacyFee) old = prefs.getString(KEY_GRID_FEE, null)
        return fromLegacy(old, countryCode)
    }

    private fun fromLegacy(raw: String?, country: String): String {
        val value: String = normalizeSavedValue(raw)
        if (!"BG".equals(country) || value.equals("0")) return value
        val lev: Double = PriceDisplayUtils.parseGridFee(value)
        return PriceDisplayUtils.formatPrice(lev / RegionConfig.BGN_PER_EUR, "BG")
    }

    private fun normalizeSavedValue(value: String?): String {
        if (value == null || value.trim().isEmpty()) {
            return "0"
        }
        return value
    }

    private fun sanitizeCountryCode(countryCode: String): String {
        if (countryCode.isBlank()) {
            return "NO"
        }
        return countryCode.trim().uppercase(Locale.US)
    }
}
