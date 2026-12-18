package io.github.simonhalvdansson.flux

import android.content.SharedPreferences
import androidx.core.content.edit

object AppearancePreferences {
    private const val KEY_SCENE = "dashboard_scene"
    const val FOLLOW_SUN = "follow_regional_sun"
    const val FIXED_TIME = "scene_minutes"
    const val SCENES_3D = "real_time_3d"

    // Respect a choice already made in the Copenhagen preview.
    internal fun usesModel(prefs: SharedPreferences) =
        prefs.getBoolean(SCENES_3D, prefs.getBoolean("copenhagen_real_time_3d", true))

    enum class Scene(
        val folder: String,
        val title: Int,
        val hasWater: Boolean = false,
        val isCity: Boolean = false,
        // Positive values give tall structures extra headroom in landscape.
        val landscapeBias: Float = .045f,
        val portraitBias: Float = -.78f,
        // Fraction of the screen width. Place the subject in the space
        // between the price and the right-hand card in landscape.
        val landscapeShift: Float = -.04f,
    ) {
        ALPINE("", R.string.settings_aurora, landscapeBias = .12f, portraitBias = -.29f),
        CITY("city", R.string.scene_city, portraitBias = -.35f, landscapeShift = -.055f),
        HYDRO("hydro", R.string.scene_hydro, hasWater = true, landscapeBias = .12f, portraitBias = -.34f),
        BEACON("beacon", R.string.scene_beacon, hasWater = true, portraitBias = -.52f, landscapeBias = .058f),
        VINEYARD(
            "vineyard", R.string.scene_vineyard,
            landscapeBias = .11f, portraitBias = -.09f, landscapeShift = -.052f,
        ),
        POLDER(
            "polder", R.string.scene_polder, hasWater = true,
            landscapeBias = .08f, portraitBias = -.27f, landscapeShift = -.055f,
        ),
        TUSCANY("tuscany", R.string.scene_tuscany, landscapeBias = .13f, portraitBias = -.212f, landscapeShift = -.06f),
        LOCH(
            "loch", R.string.scene_loch, hasWater = true,
            landscapeBias = .09f, portraitBias = -.24f, landscapeShift = -.06f,
        ),
        AZULEJO(
            "azulejo", R.string.scene_azulejo, hasWater = true,
            landscapeBias = .13f, portraitBias = -.14f, landscapeShift = -.052f,
        ),
        WIND(
            "wind", R.string.scene_wind, hasWater = true,
            landscapeBias = .28f, portraitBias = .13f, landscapeShift = 0f,
        ),
        OIL(
            "oil", R.string.scene_oil, hasWater = true,
            landscapeBias = .135f, portraitBias = -.25f, landscapeShift = -.05f,
        ),
        OFFSHORE(
            "offshore", R.string.scene_offshore, hasWater = true,
            landscapeBias = .12f, portraitBias = -.17f, landscapeShift = -.015f,
        ),
        NUCLEAR("nuclear", R.string.scene_nuclear, hasWater = true, landscapeBias = .08f, portraitBias = -.21f),
        SOLAR("solar", R.string.scene_solar, landscapeBias = .1f, portraitBias = -.45f, landscapeShift = -.025f),
        COAL(
            "coal", R.string.scene_coal, hasWater = true,
            landscapeBias = .2f, portraitBias = .03f, landscapeShift = -.055f,
        ),
        GAS(
            "gas", R.string.scene_gas, hasWater = true,
            landscapeBias = .112f, portraitBias = -.03f, landscapeShift = -.055f,
        ),
        GEOTHERMAL(
            "geothermal", R.string.scene_geothermal,
            landscapeBias = .32f, portraitBias = .17f, landscapeShift = -.055f,
        ),
        CSP("csp", R.string.scene_csp, landscapeBias = .14f, portraitBias = 0f),
        BIOGAS(
            "biogas", R.string.scene_biogas,
            landscapeBias = -.085f, portraitBias = -.6f, landscapeShift = -.015f,
        ),
        HYDROGEN(
            "hydrogen", R.string.scene_hydrogen, hasWater = true,
            portraitBias = -.22f, landscapeShift = -.06f,
        ),
        WAVE(
            "wave", R.string.scene_wave, hasWater = true,
            landscapeBias = .25f, portraitBias = -.205f, landscapeShift = -.056f,
        ),
        STOCKHOLM(
            "stockholm", R.string.scene_stockholm, hasWater = true, isCity = true,
            landscapeBias = .07f, portraitBias = -.195f, landscapeShift = -.03f,
        ),
        OSLO(
            "oslo", R.string.scene_oslo, hasWater = true, isCity = true,
            landscapeBias = .09f, portraitBias = -.43f, landscapeShift = -.05f,
        ),
        COPENHAGEN(
            "copenhagen", R.string.scene_copenhagen, hasWater = true, isCity = true,
            landscapeBias = .139f, portraitBias = -.06f, landscapeShift = .028f,
        ),
        AMSTERDAM(
            "amsterdam", R.string.scene_amsterdam, hasWater = true, isCity = true,
            landscapeBias = -.06f, portraitBias = -.585f, landscapeShift = -.04f,
        ),
        PARIS(
            "paris", R.string.scene_paris, hasWater = true, isCity = true,
            landscapeBias = .055f, portraitBias = -.14f, landscapeShift = -.025f,
        ),
        LONDON(
            "london", R.string.scene_london, hasWater = true, isCity = true,
            landscapeBias = -.045f, portraitBias = -.375f,
        ),
        BERLIN(
            "berlin", R.string.scene_berlin, hasWater = true, isCity = true,
            landscapeBias = .064f, portraitBias = -.4f,
        ),
        PRAGUE(
            "prague", R.string.scene_prague, hasWater = true, isCity = true,
            portraitBias = -.375f, landscapeShift = -.06f,
        ),
        ROME("rome", R.string.scene_rome, isCity = true, portraitBias = -.28f, landscapeBias = 0f),
        LISBON(
            "lisbon", R.string.scene_lisbon, hasWater = true, isCity = true,
            landscapeBias = .21f, portraitBias = -.08f, landscapeShift = -.02f,
        ),
        ZURICH(
            "zurich", R.string.scene_zurich, hasWater = true, isCity = true,
            portraitBias = -.32f, landscapeShift = -.032f, landscapeBias = .11f,
        ),
        EDINBURGH("edinburgh", R.string.scene_edinburgh, isCity = true, landscapeBias = .1f, portraitBias = .17f),
        TRONDHEIM(
            "trondheim", R.string.scene_trondheim, hasWater = true, isCity = true,
            landscapeBias = 0.12f, portraitBias = -0.17f, landscapeShift = -0.03f,
        ),
        LUND(
            "lund", R.string.scene_lund, isCity = true,
            landscapeBias = 0.12f, portraitBias = -0.14f, landscapeShift = -0.03f,
        ),
        MADRID(
            "madrid", R.string.scene_madrid, isCity = true,
            landscapeBias = 0.11f, portraitBias = -0.12f, landscapeShift = -0.025f,
        ),
        VIENNA(
            "vienna", R.string.scene_vienna, hasWater = true, isCity = true,
            landscapeBias = 0.147f, portraitBias = -0.354f, landscapeShift = -0.03f,
        ),
        HAMBURG(
            "hamburg", R.string.scene_hamburg, hasWater = true, isCity = true,
            landscapeBias = 0.1f, portraitBias = -0.19f, landscapeShift = -0.052f,
        ),
        WARSAW(
            "warsaw", R.string.scene_warsaw, isCity = true,
            landscapeBias = 0.09f, portraitBias = -0.24f, landscapeShift = -0.033f,
        ),
        BARCELONA(
            "barcelona", R.string.scene_barcelona, isCity = true,
            landscapeBias = 0.065f, portraitBias = -0.12f, landscapeShift = -0.035f,
        ),
        BUCHAREST(
            "bucharest", R.string.scene_bucharest, isCity = true,
            landscapeBias = 0.108f, portraitBias = -0.15f, landscapeShift = -0.042f,
        ),
        BELGRADE(
            "belgrade", R.string.scene_belgrade, hasWater = true, isCity = true,
            landscapeBias = 0.13f, portraitBias = -0.23f, landscapeShift = -0.034f,
        ),
        BUDAPEST(
            "budapest", R.string.scene_budapest, hasWater = true, isCity = true,
            landscapeBias = 0.085f, portraitBias = -0.215f, landscapeShift = -0.036f,
        ),
        MUNICH(
            "munich", R.string.scene_munich, isCity = true,
            landscapeBias = 0.1f, portraitBias = -0.156f, landscapeShift = -0.026f,
        ),
        MILAN(
            "milan", R.string.scene_milan, isCity = true,
            landscapeBias = 0.11f, portraitBias = -0.17f, landscapeShift = -0.039f,
        ),
        SOFIA(
            "sofia", R.string.scene_sofia, isCity = true,
            landscapeBias = 0.12f, portraitBias = -0.157f, landscapeShift = -0.039f,
        ),
        COLOGNE(
            "cologne", R.string.scene_cologne, hasWater = true, isCity = true,
            landscapeBias = 0.116f, portraitBias = -0.15f, landscapeShift = -0.032f,
        ),
        NAPLES(
            "naples", R.string.scene_naples, hasWater = true, isCity = true,
            landscapeBias = 0.13f, portraitBias = -0.184f, landscapeShift = -0.033f,
        ),
        MARSEILLE(
            "marseille", R.string.scene_marseille, hasWater = true, isCity = true,
            landscapeBias = 0.094f, portraitBias = -0.235f, landscapeShift = -0.034f,
        ),
        TURIN(
            "turin", R.string.scene_turin, isCity = true,
            landscapeBias = 0.086f, portraitBias = -0.18f, landscapeShift = -0.028f,
        ),
        VALENCIA(
            "valencia", R.string.scene_valencia, hasWater = true, isCity = true,
            landscapeBias = 0.14f, portraitBias = -0.215f, landscapeShift = -0.037f,
        ),
        KRAKOW(
            "krakow", R.string.scene_krakow, isCity = true,
            landscapeBias = 0.116f, portraitBias = -0.145f, landscapeShift = -0.028f,
        ),
        ZAGREB(
            "zagreb", R.string.scene_zagreb, isCity = true,
            landscapeBias = 0.106f, portraitBias = -0.175f, landscapeShift = -0.038f,
        ),
        FRANKFURT(
            "frankfurt", R.string.scene_frankfurt, hasWater = true, isCity = true,
            landscapeBias = 0.12f, portraitBias = -0.16f, landscapeShift = -0.034f,
        ),
        ZARAGOZA(
            "zaragoza", R.string.scene_zaragoza, hasWater = true, isCity = true,
            landscapeBias = 0.113f, portraitBias = -0.201f, landscapeShift = -0.042f,
        ),
        SEVILLE(
            "seville", R.string.scene_seville, hasWater = true, isCity = true,
            landscapeBias = 0.124f, portraitBias = -0.14f, landscapeShift = -0.024f,
        ),
        HELSINKI(
            "helsinki", R.string.scene_helsinki, hasWater = true, isCity = true,
            landscapeBias = 0.115f, portraitBias = -0.172f, landscapeShift = -0.038f,
        ),
        ROTTERDAM(
            "rotterdam", R.string.scene_rotterdam, hasWater = true, isCity = true,
            landscapeBias = 0.128f, portraitBias = -0.19f, landscapeShift = -0.039f,
        ),
        WROCLAW(
            "wroclaw", R.string.scene_wroclaw, isCity = true,
            landscapeBias = 0.139f, portraitBias = -0.16f, landscapeShift = -0.031f,
        ),
        ATHENS(
            "athens", R.string.scene_athens, isCity = true,
            landscapeBias = 0.125f, portraitBias = -0.139f, landscapeShift = -0.03f,
        ),
        LODZ(
            "lodz", R.string.scene_lodz, isCity = true,
            landscapeBias = 0.112f, portraitBias = -0.145f, landscapeShift = -0.027f,
        ),
        PALERMO(
            "palermo", R.string.scene_palermo, isCity = true,
            landscapeBias = 0.104f, portraitBias = -0.147f, landscapeShift = -0.033f,
        ),
        DUSSELDORF(
            "dusseldorf", R.string.scene_dusseldorf, hasWater = true, isCity = true,
            landscapeBias = 0.137f, portraitBias = -0.223f, landscapeShift = -0.036f,
        ),
        VILNIUS(
            "vilnius", R.string.scene_vilnius, isCity = true,
            landscapeBias = 0.101f, portraitBias = -0.158f, landscapeShift = -0.032f,
        ),
        GOTHENBURG(
            "gothenburg", R.string.scene_gothenburg, hasWater = true, isCity = true,
            landscapeBias = 0.191f, portraitBias = -0.17f, landscapeShift = -0.06f,
        ),
        STUTTGART(
            "stuttgart", R.string.scene_stuttgart, isCity = true,
            landscapeBias = 0.112f, portraitBias = -0.167f, landscapeShift = -0.034f,
        ),
        LEIPZIG(
            "leipzig", R.string.scene_leipzig, isCity = true,
            landscapeBias = 0.104f, portraitBias = -0.178f, landscapeShift = -0.038f,
        ),
        MALAGA(
            "malaga", R.string.scene_malaga, hasWater = true, isCity = true,
            landscapeBias = 0.137f, portraitBias = -0.208f, landscapeShift = -0.056f,
        ),
        DORTMUND(
            "dortmund", R.string.scene_dortmund, isCity = true,
            landscapeBias = 0.108f, portraitBias = -0.09f, landscapeShift = -0.059f,
        ),
        RIGA(
            "riga", R.string.scene_riga, isCity = true,
            landscapeBias = 0.115f, portraitBias = -0.193f, landscapeShift = -0.059f,
        ),
        BREMEN(
            "bremen", R.string.scene_bremen, isCity = true,
            landscapeBias = 0.105f, portraitBias = -0.169f, landscapeShift = -0.035f,
        ),
        ESSEN(
            "essen", R.string.scene_essen, isCity = true,
            landscapeBias = 0.107f, portraitBias = -0.171f, landscapeShift = -0.036f,
        ),
        ANTWERP(
            "antwerp", R.string.scene_antwerp, isCity = true,
            landscapeBias = 0.114f, portraitBias = -0.187f, landscapeShift = -0.041f,
        ),
        HAGUE(
            "hague", R.string.scene_hague, hasWater = true, isCity = true,
            landscapeBias = 0.119f, portraitBias = -0.202f, landscapeShift = -0.048f,
        ),
        GENOA(
            "genoa", R.string.scene_genoa, hasWater = true, isCity = true,
            landscapeBias = 0.127f, portraitBias = -0.189f, landscapeShift = -0.034f,
        ),
        DRESDEN(
            "dresden", R.string.scene_dresden, hasWater = true, isCity = true,
            landscapeBias = 0.112f, portraitBias = -0.186f, landscapeShift = -0.032f,
        ),
        POZNAN(
            "poznan", R.string.scene_poznan, isCity = true,
            landscapeBias = 0.108f, portraitBias = -0.174f, landscapeShift = -0.035f,
        ),
        NUREMBERG(
            "nuremberg", R.string.scene_nuremberg, hasWater = true, isCity = true,
            landscapeBias = 0.117f, portraitBias = -0.172f, landscapeShift = -0.059f,
        ),
        LYON(
            "lyon", R.string.scene_lyon, hasWater = true, isCity = true,
            landscapeBias = 0.128f, portraitBias = -0.199f, landscapeShift = -0.034f,
        ),
        TOULOUSE(
            "toulouse", R.string.scene_toulouse, hasWater = true, isCity = true,
            landscapeBias = 0.124f, portraitBias = -0.201f, landscapeShift = -0.042f,
        ),
        HANOVER(
            "hanover", R.string.scene_hanover, hasWater = true, isCity = true,
            landscapeBias = 0.117f, portraitBias = -0.193f, landscapeShift = -0.036f,
        ),
        DUISBURG(
            "duisburg", R.string.scene_duisburg, hasWater = true, isCity = true,
            landscapeBias = 0.121f, portraitBias = -0.162f, landscapeShift = -0.043f,
        ),
        GDANSK(
            "gdansk", R.string.scene_gdansk, hasWater = true, isCity = true,
            landscapeBias = 0.113f, portraitBias = -0.172f, landscapeShift = -0.042f,
        ),
        MURCIA(
            "murcia", R.string.scene_murcia, isCity = true,
            landscapeBias = 0.125f, portraitBias = -0.169f, landscapeShift = -0.034f,
        ),
        BRATISLAVA(
            "bratislava", R.string.scene_bratislava, hasWater = true, isCity = true,
            landscapeBias = 0.125f, portraitBias = -0.18f, landscapeShift = -0.032f,
        ),
        TALLINN(
            "tallinn", R.string.scene_tallinn, hasWater = true, isCity = true,
            landscapeBias = 0.117f, portraitBias = -0.191f, landscapeShift = -0.046f,
        ),
        SINTRA(
            "sintra", R.string.scene_sintra, isCity = true,
            landscapeBias = 0.119f, portraitBias = -0.175f, landscapeShift = -0.043f,
        ),
        PALMA(
            "palma", R.string.scene_palma, hasWater = true, isCity = true,
            landscapeBias = 0.108f, portraitBias = -0.189f, landscapeShift = -0.041f,
        ),
        BRNO(
            "brno", R.string.scene_brno, isCity = true,
            landscapeBias = 0.126f, portraitBias = -0.204f, landscapeShift = -0.039f,
        ),
        BOLOGNA(
            "bologna", R.string.scene_bologna, isCity = true,
            landscapeBias = 0.108f, portraitBias = -0.17f, landscapeShift = -0.034f,
        ),
        SZCZECIN(
            "szczecin", R.string.scene_szczecin, hasWater = true, isCity = true,
            landscapeBias = 0.116f, portraitBias = -0.187f, landscapeShift = -0.039f,
        ),
        UTRECHT(
            "utrecht", R.string.scene_utrecht, hasWater = true, isCity = true,
            landscapeBias = 0.115f, portraitBias = -0.176f, landscapeShift = -0.039f,
        ),
        AARHUS(
            "aarhus", R.string.scene_aarhus, hasWater = true, isCity = true,
            landscapeBias = 0.119f, portraitBias = -0.192f, landscapeShift = -0.041f,
        ),
        ALICANTE(
            "alicante", R.string.scene_alicante, hasWater = true, isCity = true,
            landscapeBias = 0.114f, portraitBias = -0.189f, landscapeShift = -0.036f,
        ),
        MALMO(
            "malmo", R.string.scene_malmo, hasWater = true, isCity = true,
            landscapeBias = 0.12f, portraitBias = -0.179f, landscapeShift = -0.045f,
        ),
        FLORENCE(
            "florence", R.string.scene_florence, isCity = true,
            landscapeBias = 0.112f, portraitBias = -0.17f, landscapeShift = -0.034f,
        ),
        NOVISAD(
            "novisad", R.string.scene_novisad, hasWater = true, isCity = true,
            landscapeBias = 0.113f, portraitBias = -0.192f, landscapeShift = -0.039f,
        ),
        BOCHUM(
            "bochum", R.string.scene_bochum, isCity = true,
            landscapeBias = 0.12f, portraitBias = -0.16f, landscapeShift = -0.034f,
        ),
        NICE(
            "nice", R.string.scene_nice, hasWater = true, isCity = true,
            landscapeBias = 0.123f, portraitBias = -0.197f, landscapeShift = -0.043f,
        ),
        WUPPERTAL(
            "wuppertal", R.string.scene_wuppertal, hasWater = true, isCity = true,
            landscapeBias = 0.145f, portraitBias = -0.17f, landscapeShift = -0.034f,
        ),
        BILBAO(
            "bilbao", R.string.scene_bilbao, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.173f, landscapeShift = -0.042f,
        ),
        PLOVDIV(
            "plovdiv", R.string.scene_plovdiv, isCity = true,
            landscapeBias = 0.123f, portraitBias = -0.184f, landscapeShift = -0.041f,
        ),
        NANTES(
            "nantes", R.string.scene_nantes, hasWater = true, isCity = true,
            landscapeBias = 0.126f, portraitBias = -0.16f, landscapeShift = -0.036f,
        ),
        BIELEFELD(
            "bielefeld", R.string.scene_bielefeld, isCity = true,
            landscapeBias = 0.139f, portraitBias = -0.162f, landscapeShift = -0.034f,
        ),
        VARNA(
            "varna", R.string.scene_varna, hasWater = true, isCity = true,
            landscapeBias = 0.124f, portraitBias = -0.165f, landscapeShift = -0.044f,
        ),
        ESPOO(
            "espoo", R.string.scene_espoo, hasWater = true, isCity = true,
            landscapeBias = 0.117f, portraitBias = -0.175f, landscapeShift = -0.04f,
        ),
        LUBLIN(
            "lublin", R.string.scene_lublin, isCity = true,
            landscapeBias = 0.119f, portraitBias = -0.179f, landscapeShift = -0.034f,
        ),
        CORDOBA(
            "cordoba", R.string.scene_cordoba, hasWater = true, isCity = true,
            landscapeBias = 0.113f, portraitBias = -0.172f, landscapeShift = -0.044f,
        ),
        GAIA(
            "gaia", R.string.scene_gaia, hasWater = true, isCity = true,
            landscapeBias = 0.117f, portraitBias = -0.174f, landscapeShift = -0.04f,
        ),
        BYDGOSZCZ(
            "bydgoszcz", R.string.scene_bydgoszcz, hasWater = true, isCity = true,
            landscapeBias = 0.113f, portraitBias = -0.167f, landscapeShift = -0.044f,
        ),
        MONTPELLIER(
            "montpellier", R.string.scene_montpellier, isCity = true,
            landscapeBias = 0.127f, portraitBias = -0.192f, landscapeShift = -0.046f,
        );

        val hasTurbines get() = this == ALPINE || this == WIND || this == OFFSHORE
        val hasVehicle get() = this == LONDON || this == BERLIN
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
