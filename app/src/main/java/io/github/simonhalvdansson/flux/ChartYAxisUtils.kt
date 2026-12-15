package io.github.simonhalvdansson.flux

import java.text.NumberFormat

object ChartYAxisUtils {
    @JvmField val TICK_FRACTIONS: FloatArray = floatArrayOf(0.8f, 0.6f, 0.4f, 0.2f)

    @JvmStatic
    fun resolveRoundedScaleMax(maxPricePerKwh: Double): Double {
        if (maxPricePerKwh <= 0.0) {
            return 1.0
        }

        val minimumTickStep: Double = maxPricePerKwh / (TICK_FRACTIONS.size + 1.0)
        val roundedTickStep: Double = resolveNiceTickStep(minimumTickStep)
        return roundedTickStep * (TICK_FRACTIONS.size + 1.0)
    }

    @JvmStatic
    fun normalizeTickValue(value: Double): Double {
        return (if (Math.abs(value) < 0.0000001) 0.0 else value)
    }

    @JvmStatic
    fun formatAxisValue(pricePerKwh: Double, countryCode: String): String {
        val displayValue: Double = pricePerKwh * getDisplayMultiplier(countryCode)
        val fractionDigits: Int = resolveFractionDigits(displayValue)
        val numberFormat: NumberFormat =
            NumberFormat.getNumberInstance(RegionConfig.getNumberLocale(countryCode))
        numberFormat.setGroupingUsed(false)
        numberFormat.setMinimumFractionDigits(fractionDigits)
        numberFormat.setMaximumFractionDigits(fractionDigits)
        val formattedValue: String = numberFormat.format(displayValue)
        val negativeZero: String = numberFormat.format(-0.0)
        if (formattedValue.equals(negativeZero)) {
            return numberFormat.format(0.0)
        }
        return formattedValue
    }

    private fun resolveNiceTickStep(minimumStep: Double): Double {
        if (minimumStep <= 0.0) {
            return 1.0
        }

        val exponent: Double = Math.floor(Math.log10(minimumStep))
        val scale: Double = Math.pow(10.0, exponent)
        val multipliers: DoubleArray = doubleArrayOf(1.0, 2.0, 2.5, 4.0, 5.0, 6.0, 8.0, 10.0)
        for (multiplier in multipliers) {
            val candidate: Double = multiplier * scale
            if (candidate + 0.0000001 >= minimumStep) {
                return candidate
            }
        }
        return scale * 10.0
    }

    private fun resolveFractionDigits(displayValue: Double): Int {
        val absoluteValue: Double = Math.abs(displayValue)
        var integerDigits: Int
        if (absoluteValue >= 100.0) {
            integerDigits = 3
        } else if (absoluteValue >= 10.0) {
            integerDigits = 2
        } else {
            integerDigits = 1
        }
        return Math.max(0, 3 - integerDigits)
    }

    private fun getDisplayMultiplier(countryCode: String): Double {
        return (if ("CH".equals(countryCode)) 100.0
        else RegionConfig.getPriceDisplayMultiplier(countryCode))
    }
}
