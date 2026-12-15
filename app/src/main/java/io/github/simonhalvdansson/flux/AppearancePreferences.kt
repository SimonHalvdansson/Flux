package io.github.simonhalvdansson.flux

import android.content.SharedPreferences

object AppearancePreferences {
    private const val KEY_SCENE = "dashboard_scene"
    const val FOLLOW_SUN = "follow_regional_sun"
    const val FIXED_TIME = "scene_minutes"

    enum class Scene(val folder: String, val title: Int) {
        ALPINE("", R.string.settings_aurora),
        CITY("city", R.string.scene_city),
        HYDRO("hydro", R.string.scene_hydro),
        BEACON("beacon", R.string.scene_beacon),
        WIND("wind", R.string.scene_wind),
    }

    fun scene(prefs: SharedPreferences): Scene {
        val folder = prefs.getString(KEY_SCENE, "")
        // Legacy flat backgrounds and unrecognised scenes fall back to Alpine.
        return Scene.entries.firstOrNull { it.folder == folder } ?: Scene.ALPINE
    }

    fun fixedMinutes(prefs: SharedPreferences): Int? =
        if (prefs.getBoolean(FOLLOW_SUN, true)) null
        else prefs.getInt(FIXED_TIME, 17 * 60 + 30).coerceIn(0, 1439)

    fun selectScene(prefs: SharedPreferences, scene: Scene) {
        prefs.edit().putString(KEY_SCENE, scene.folder).apply()
    }
}
