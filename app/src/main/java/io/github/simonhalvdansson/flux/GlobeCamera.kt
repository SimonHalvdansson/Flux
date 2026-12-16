package io.github.simonhalvdansson.flux

/**
 * The inverse used for touch picking and the forward transform for geographic labels share a
 * camera.
 */
class GlobeCamera {
    @JvmField var longitude: Double = -28.0
    @JvmField var latitude: Double = 28.0
    @JvmField var zoom: Float = WORLD_ZOOM
    @JvmField var radius: Float = 0f
    @JvmField var centerX: Float = 0f
    @JvmField var centerY: Float = 0f
    @JvmField var longitudeRad: Double = 0.0
    @JvmField var sinLatitude: Double = 0.0
    @JvmField var cosLatitude: Double = 0.0

    fun update(width: Int, height: Int, welcome: Boolean) {
        // Look almost straight down when inspecting the bidding zones.
        var tilt = Math.toRadians(14.0) * ((10.0 - zoom) / 6.0).coerceIn(0.0, 1.0)
        if (welcome) {
            // Move the upper horizon in one direction as the globe grows in the frame.
            val fraction: Double =
                ((zoom - WORLD_ZOOM) / (WELCOME_ZOOM - WORLD_ZOOM)).toDouble().coerceIn(0.0, 1.0)
            val horizon: Double = WORLD_ZOOM + (WELCOME_HORIZON - WORLD_ZOOM) * fraction
            tilt = Math.asin(Math.max(-1.0, Math.min(1.0, 1 - horizon / zoom)))
        }
        val eyeLatitude: Double = Math.max(-88.0, latitude - Math.toDegrees(tilt))
        longitudeRad = Math.toRadians(longitude)
        sinLatitude = Math.sin(Math.toRadians(eyeLatitude))
        cosLatitude = Math.cos(Math.toRadians(eyeLatitude))
        radius = Math.min(width, height) * 0.46f * zoom
        centerX = width * 0.5f
        centerY =
            height * 0.50f + radius * (Math.sin(Math.toRadians(latitude - eyeLatitude))).toFloat()
    }

    fun panEurope(dx: Float, dy: Float) {
        if (radius <= 0f) return
        val scale = Math.cos(Math.toRadians(latitude)).coerceAtLeast(.32)
        longitude = (longitude + Math.toDegrees(dx / radius.toDouble()) / scale).coerceIn(-12.0, 34.0)
        latitude = (latitude - Math.toDegrees(dy / radius.toDouble())).coerceIn(35.0, 68.0)
    }

    fun project(country: GlobeAtlas.Location, xy: FloatArray): Boolean {
        val delta: Double = Math.toRadians(country.longitude) - longitudeRad
        val x: Double = country.cosLatitude * Math.sin(delta)
        val towards: Double = country.cosLatitude * Math.cos(delta)
        val depth: Double = sinLatitude * country.sinLatitude + cosLatitude * towards
        if (depth < 0.14) return false
        xy[0] = centerX + ((radius * x)).toFloat()
        xy[1] =
            centerY -
                ((radius * (cosLatitude * country.sinLatitude - sinLatitude * towards))).toFloat()
        return true
    }

    fun pick(atlas: GlobeAtlas, px: Float, py: Float): GlobeAtlas.Country? {
        if (radius <= 0) return null
        val x: Double = (px - centerX) / radius.toDouble()
        val y: Double = (centerY - py) / radius.toDouble()
        val z2: Double = 1 - x * x - y * y
        if (z2 < 0) return null
        val z: Double = Math.sqrt(z2)
        val lat: Double =
            Math.asin(Math.max(-1.0, Math.min(1.0, sinLatitude * z + cosLatitude * y)))
        val lon: Double = longitudeRad + Math.atan2(x, cosLatitude * z - sinLatitude * y)
        return atlas.countryAt(wrap(Math.toDegrees(lon)), Math.toDegrees(lat))
    }

    companion object {
        const val WORLD_ZOOM: Float = 0.90f
        const val WELCOME_ZOOM: Float = 2.55f
        private val MAX_TILT: Double = Math.toRadians(42.0)
        private val WELCOME_HORIZON: Double = WELCOME_ZOOM * (1 - Math.sin(MAX_TILT))

        @JvmStatic
        fun wrap(longitude: Double): Double {
            return longitude - 360 * Math.floor((longitude + 180) / 360)
        }
    }
}
