package io.github.simonhalvdansson.flux

import android.content.SharedPreferences
import java.text.NumberFormat

/** Helper methods for formatting price values for display. */
object PriceDisplayUtils {
    const val DISPLAY_STYLE_SWISS_RAPPEN: String = "swiss_rappen"
    const val DISPLAY_STYLE_SWISS_CENTIMES: String = "swiss_centimes"

    @JvmStatic
    fun getUnitText(country: String?): String {
        return getUnitText(country, null)
    }

    @JvmStatic
    fun getUnitText(country: String?, prefs: SharedPreferences?): String {
        if ("CH".equals(country)) {
            return (if (DISPLAY_STYLE_SWISS_CENTIMES.equals(getSwissDisplayStyle(prefs))) "ct/kWh"
            else "Rp./kWh")
        }
        return RegionConfig.getUnitLabel(country)
    }

    @JvmStatic
    fun parseGridFee(rawValue: String?): Double {
        return parseGridFee(rawValue, null, null)
    }

    @JvmStatic
    fun parseGridFee(rawValue: String?, country: String?, prefs: SharedPreferences?): Double {
        if (rawValue == null) {
            return 0.0
        }
        try {
            val parsedValue: Double = rawValue.replace(',', '.').toDouble()
            val displayMultiplier: Double = getPriceDisplayMultiplier(country, prefs)
            if (displayMultiplier <= 0.0) {
                return parsedValue
            }
            return parsedValue / displayMultiplier
        } catch (e: NumberFormatException) {
            return 0.0
        }
    }

    @JvmStatic
    fun formatPrice(pricePerKwh: Double, country: String?): String {
        return formatPrice(pricePerKwh, country, null)
    }

    @JvmStatic
    fun formatPrice(pricePerKwh: Double, country: String?, prefs: SharedPreferences?): String {
        val numberFormat: NumberFormat =
            NumberFormat.getNumberInstance(RegionConfig.getNumberLocale(country))
        val value: Double = pricePerKwh * getPriceDisplayMultiplier(country, prefs)
        numberFormat.setGroupingUsed(false)
        numberFormat.setMinimumFractionDigits(2)
        numberFormat.setMaximumFractionDigits(2)
        val formattedValue: String = numberFormat.format(value)
        val negativeZero: String = numberFormat.format(-0.0)
        if (formattedValue.equals(negativeZero)) {
            return numberFormat.format(0.0)
        }
        return formattedValue
    }

    @JvmStatic
    fun supportsDisplayStyleSelection(country: String?): Boolean {
        return "CH".equals(country)
    }

    @JvmStatic
    fun getSwissDisplayStyle(prefs: SharedPreferences?): String {
        if (prefs == null) {
            return DISPLAY_STYLE_SWISS_RAPPEN
        }
        val style =
            prefs.getString(
                PriceUpdateJobService.KEY_PRICE_DISPLAY_STYLE,
                DISPLAY_STYLE_SWISS_RAPPEN,
            )
        return (if (DISPLAY_STYLE_SWISS_CENTIMES.equals(style)) DISPLAY_STYLE_SWISS_CENTIMES
        else DISPLAY_STYLE_SWISS_RAPPEN)
    }

    private fun getPriceDisplayMultiplier(country: String?, prefs: SharedPreferences?): Double {
        if ("CH".equals(country)) {
            return 100.0
        }
        return RegionConfig.getPriceDisplayMultiplier(country)
    }

    @JvmStatic
    fun applyPriceAdjustments(
        pricePerKwh: Double,
        country: String?,
        applyVat: Boolean,
        applyStromstotte: Boolean,
        gridFee: Double,
    ): Double {
        return splitPrice(pricePerKwh, country, applyVat, applyStromstotte, gridFee).total()
    }

    @JvmRecord
    data class Components(
        val power: Double,
        val grid: Double,
        val vat: Double,
        val supported: Boolean,
    ) {

        fun total(): Double {
            return power + vat + grid
        }
    }

    @JvmStatic
    fun splitPrice(
        pricePerKwh: Double,
        country: String?,
        applyVat: Boolean,
        applyStromstotte: Boolean,
        gridFee: Double,
    ): Components {
        var adjustedPrice: Double = pricePerKwh
        if (applyStromstotte && adjustedPrice > PriceFetcher.STROMSTOTTE_THRESHOLD) {
            adjustedPrice -=
                (adjustedPrice - PriceFetcher.STROMSTOTTE_THRESHOLD) *
                    PriceFetcher.STROMSTOTTE_PERCENT
        }
        // A user-entered grid fee is already the final fee, separate from spot VAT.
        val vat: Double =
            (if (applyVat) adjustedPrice * PriceFetcher.getVatRate(country) - adjustedPrice
            else 0.0)
        return Components(adjustedPrice, gridFee, vat, adjustedPrice != pricePerKwh)
    }
}
