package io.github.simonhalvdansson.flux

import android.content.SharedPreferences
import androidx.core.content.edit

object AppearancePreferences {
    private const val KEY_SCENE = "dashboard_scene"
    const val FOLLOW_SUN = "follow_regional_sun"
    const val FIXED_TIME = "scene_minutes"

    enum class Scene(
        val folder: String,
        val title: Int,
        val hasWater: Boolean = false,
        val isCity: Boolean = false,
        // Positive values give tall structures extra headroom in landscape.
        val landscapeBias: Float = .045f,
        val portraitBias: Float = -.78f,
    ) {
        ALPINE("", R.string.settings_aurora, landscapeBias = .12f, portraitBias = -.4f),
        CITY("city", R.string.scene_city, portraitBias = -.35f),
        HYDRO("hydro", R.string.scene_hydro, hasWater = true, landscapeBias = .156f),
        BEACON("beacon", R.string.scene_beacon, hasWater = true, portraitBias = -.24f),
        WIND("wind", R.string.scene_wind, hasWater = true, landscapeBias = .28f, portraitBias = .25f),
        OIL("oil", R.string.scene_oil, hasWater = true, landscapeBias = .16f, portraitBias = -.12f),
        OFFSHORE("offshore", R.string.scene_offshore, hasWater = true, landscapeBias = .07f, portraitBias = -.17f),
        NUCLEAR("nuclear", R.string.scene_nuclear, hasWater = true, landscapeBias = .12f, portraitBias = -.31f),
        SOLAR("solar", R.string.scene_solar, landscapeBias = .1f),
        COAL("coal", R.string.scene_coal, hasWater = true, landscapeBias = .35f, portraitBias = .03f),
        GAS("gas", R.string.scene_gas, hasWater = true, landscapeBias = .225f, portraitBias = 0f),
        GEOTHERMAL("geothermal", R.string.scene_geothermal, landscapeBias = .32f, portraitBias = .24f),
        CSP("csp", R.string.scene_csp, landscapeBias = .14f, portraitBias = 0f),
        BIOGAS("biogas", R.string.scene_biogas, landscapeBias = -.085f, portraitBias = -.73f),
        STOCKHOLM(
            "stockholm", R.string.scene_stockholm, hasWater = true, isCity = true,
            landscapeBias = .07f, portraitBias = -.08f,
        ),
        OSLO(
            "oslo", R.string.scene_oslo, hasWater = true, isCity = true,
            landscapeBias = -.17f, portraitBias = -.32f,
        ),
        COPENHAGEN(
            "copenhagen", R.string.scene_copenhagen, hasWater = true, isCity = true,
            landscapeBias = .15f, portraitBias = -.42f,
        ),
        AMSTERDAM("amsterdam", R.string.scene_amsterdam, hasWater = true, isCity = true, portraitBias = .14f),
        PARIS(
            "paris", R.string.scene_paris, hasWater = true, isCity = true,
            landscapeBias = .055f, portraitBias = -.04f,
        ),
        LONDON(
            "london", R.string.scene_london, hasWater = true, isCity = true,
            landscapeBias = -.045f, portraitBias = 0f,
        ),
        BERLIN(
            "berlin", R.string.scene_berlin, hasWater = true, isCity = true,
            landscapeBias = .13f, portraitBias = 0f,
        ),
        PRAGUE("prague", R.string.scene_prague, hasWater = true, isCity = true, portraitBias = -.43f),
        ROME("rome", R.string.scene_rome, isCity = true, portraitBias = -.18f),
        LISBON(
            "lisbon", R.string.scene_lisbon, hasWater = true, isCity = true,
            landscapeBias = -.045f, portraitBias = .06f,
        ),
        ZURICH("zurich", R.string.scene_zurich, hasWater = true, isCity = true, portraitBias = .49f, landscapeBias = .12f),
        EDINBURGH("edinburgh", R.string.scene_edinburgh, isCity = true, landscapeBias = .1f, portraitBias = .06f);

        val hasTurbines get() = this == ALPINE || this == WIND || this == OFFSHORE
        val hasVehicle get() = this == LONDON || this == BERLIN || this == OFFSHORE
        val motionChannels
            get() = when {
                isCity && (hasVehicle || this == PARIS) -> 3 // water, foliage, bridge occlusion or tower lights
                isCity || this == HYDRO -> 2
                else -> 1
            }
        val motionMask
            get() = when {
                isCity -> "motion.mask"
                hasWater -> "water.mask"
                else -> null
            }
        val hasForeground get() = this != OFFSHORE && !isCity
    }

    fun scene(prefs: SharedPreferences): Scene {
        val folder = prefs.getString(KEY_SCENE, "")
        // Legacy flat backgrounds and unrecognised scenes fall back to Alpine.
        return Scene.entries.firstOrNull { it.folder == folder } ?: Scene.ALPINE
    }

    fun fixedMinutes(prefs: SharedPreferences): Int? =
        if (prefs.getBoolean(FOLLOW_SUN, true)) null
        else savedMinutes(prefs)

    fun savedMinutes(prefs: SharedPreferences) =
        prefs.getInt(FIXED_TIME, 17 * 60 + 30).coerceIn(0, 1439)

    private fun frameKey(scene: Scene) = "scene_frame_${scene.folder.ifEmpty { "alpine" }}"

    internal fun framing(prefs: SharedPreferences, scene: Scene) =
        SceneFraming.decode(prefs.getString(frameKey(scene), null))

    internal fun selectScene(prefs: SharedPreferences, scene: Scene, frame: SceneFraming) {
        prefs.edit {
            putString(KEY_SCENE, scene.folder)
            if (frame == SceneFraming.Standard) remove(frameKey(scene))
            else putString(frameKey(scene), frame.encode())
        }
    }
}
