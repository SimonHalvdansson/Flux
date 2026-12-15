package io.github.simonhalvdansson.flux

import java.time.Instant
import kotlin.math.*

internal enum class Exposure(val file: String, val darkness: Float = 0f) {
    NIGHT("night", 1f),
    DUSK("dusk", .32f),
    DAWN("dawn"),
    SUNSET("evening"),
    DAY("day"),
}

internal data class HillsideLight(
    val from: Exposure,
    val to: Exposure,
    val blend: Float,
    val elevation: Double,
    val west: Float,
) {
    val darkness = from.darkness + (to.darkness - from.darkness) * blend
    val darkSky
        get() = darkness >= DARK_SKY

    // Price contrast is lowest when the text switches between dark and light.
    // Fade the scrim out completely in daylight and at night.
    val twilight: Float
        get() =
            if (darkSky) ((.98f - darkness) / (.98f - DARK_SKY)).coerceIn(0f, 1f)
            else ((darkness - .12f) / (DARK_SKY - .12f)).coerceIn(0f, 1f)

    companion object {
        private const val DARK_SKY = .57f

        /** A fixed studio day mirrors the Blender exposure timeline even during polar night. */
        fun fixed(minutes: Int): HillsideLight {
            val stops =
                listOf(
                    300 to Exposure.NIGHT,
                    390 to Exposure.DAWN,
                    750 to Exposure.DAY,
                    1050 to Exposure.SUNSET,
                    1170 to Exposure.DUSK,
                    1260 to Exposure.NIGHT,
                )
            val t = minutes.coerceIn(stops.first().first, stops.last().first)
            val i = stops.indexOfFirst { it.first >= t }.coerceAtLeast(1)
            val (a, from) = stops[i - 1]
            val (b, to) = stops[i]
            val fraction = (t - a).toFloat() / (b - a)
            val hour = (minutes - 720) * PI / 720
            return HillsideLight(from, to, fraction, 45 * cos(hour), sin(hour).toFloat())
        }

        // NOAA solar calculator / Meeus. UTC instant + east-positive longitude, independent
        // of device time zone and DST. The upper limb appears at -0.833° geometric elevation.
        // https://gml.noaa.gov/grad/solcalc/calcdetails.html
        fun at(instant: Instant, latitude: Double, longitude: Double): HillsideLight {
            val days = instant.epochSecond / 86400.0 - 10957.5 // since J2000
            val t = days / 36525.0
            val mean = Math.toRadians((280.46646 + t * (36000.76983 + t * .0003032)) % 360)
            val anomaly = Math.toRadians(357.52911 + t * (35999.05029 - t * .0001537))
            val eccentricity = .016708634 - t * (.000042037 + t * .0000001267)
            val center =
                sin(anomaly) * (1.914602 - t * (.004817 + .000014 * t)) +
                    sin(2 * anomaly) * (.019993 - .000101 * t) +
                    sin(3 * anomaly) * .000289
            val omega = Math.toRadians(125.04 - 1934.136 * t)
            val lambda = mean + Math.toRadians(center - .00569 - .00478 * sin(omega))
            val obliquity = Math.toRadians(23.439291 - .0130042 * t + .00256 * cos(omega))
            val declination = asin(sin(obliquity) * sin(lambda))
            val y = tan(obliquity / 2).pow(2)
            val equation =
                y * sin(2 * mean) - 2 * eccentricity * sin(anomaly) +
                    4 * eccentricity * y * sin(anomaly) * cos(2 * mean) -
                    .5 * y * y * sin(4 * mean) -
                    1.25 * eccentricity.pow(2) * sin(2 * anomaly)
            val hour = (days % 1) * 2 * PI + Math.toRadians(longitude) + equation
            val lat = Math.toRadians(latitude)
            val altitude =
                Math.toDegrees(
                    asin(
                        (sin(lat) * sin(declination) + cos(lat) * cos(declination) * cos(hour))
                            .coerceIn(-1.0, 1.0)
                    )
                )
            val peak = 90 - abs(latitude - Math.toDegrees(declination))
            val low = abs(latitude + Math.toDegrees(declination)) - 90
            val daylight = (peak * .79).coerceIn(4.0, 12.0)
            // At high latitudes the sun can turn around during twilight. Use one
            // golden-hour exposure across that turn so there's no noon/midnight cut.
            val warm =
                if (sin(hour) < 0 && peak >= daylight && low < -4.0) Exposure.DAWN
                else Exposure.SUNSET
            fun between(a: Exposure, b: Exposure, start: Double, end: Double): HillsideLight {
                val x = ((altitude - start) / (end - start)).coerceIn(0.0, 1.0)
                val mix = (x * x * (3 - 2 * x)).toFloat()
                return HillsideLight(
                    if (mix == 1f) b else a,
                    if (mix == 0f) a else b,
                    if (mix == 1f) 0f else mix,
                    altitude,
                    sin(hour).toFloat(),
                )
            }
            return when {
                altitude < -4.0 -> between(Exposure.NIGHT, Exposure.DUSK, -9.0, -4.0)
                altitude < -.833 -> between(Exposure.DUSK, warm, -4.0, -.833)
                else -> between(warm, Exposure.DAY, -.833, daylight)
            }
        }
    }
}
