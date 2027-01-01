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
            landscapeBias = .10f, portraitBias = -.132f, landscapeShift = -.05f,
        ),
        OFFSHORE(
            "offshore", R.string.scene_offshore, hasWater = true,
            landscapeBias = .25f, portraitBias = -.17f, landscapeShift = -.015f,
        ),
        NUCLEAR("nuclear", R.string.scene_nuclear, hasWater = true, landscapeBias = .08f, portraitBias = -.21f),
        SOLAR("solar", R.string.scene_solar, landscapeBias = -.10f, portraitBias = -.45f, landscapeShift = -.025f),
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
        CSP("csp", R.string.scene_csp, landscapeBias = .06f, portraitBias = 0f),
        BIOGAS(
            "biogas", R.string.scene_biogas,
            landscapeBias = -.085f, portraitBias = -.6f, landscapeShift = -.015f,
        ),
        HYDROGEN(
            "hydrogen", R.string.scene_hydrogen, hasWater = true,
            landscapeBias = -.115f, portraitBias = -.22f, landscapeShift = -.06f,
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
            landscapeBias = .41f, portraitBias = -.4f, landscapeShift = -.058f,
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
            "barcelona", R.string.scene_barcelona, isCity = true, hasWater = true,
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
            "vilnius", R.string.scene_vilnius, hasWater = true, isCity = true,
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
            "sintra", R.string.scene_sintra, isCity = true, hasWater = true,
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
        ),
        THESSALONIKI(
            "thessaloniki", R.string.scene_thessaloniki, hasWater = true, isCity = true,
            landscapeBias = 0.112f, portraitBias = -0.172f, landscapeShift = -0.045f,
        ),
        BERGEN(
            "bergen", R.string.scene_bergen, hasWater = true, isCity = true,
            landscapeBias = 0.121f, portraitBias = -0.166f, landscapeShift = -0.043f,
        ),
        LJUBLJANA(
            "ljubljana", R.string.scene_ljubljana, hasWater = true, isCity = true,
            landscapeBias = 0.123f, portraitBias = -0.167f, landscapeShift = -0.046f,
        ),
        KARLSRUHE(
            "karlsruhe", R.string.scene_karlsruhe, hasWater = true, isCity = true,
            landscapeBias = 0.115f, portraitBias = -0.182f, landscapeShift = -0.04f,
        ),
        BRUSSELS(
            "brussels", R.string.scene_brussels, hasWater = true, isCity = true,
            landscapeBias = 0.113f, portraitBias = -0.178f, landscapeShift = -0.043f,
        ),
        BONN(
            "bonn", R.string.scene_bonn, hasWater = true, isCity = true,
            landscapeBias = 0.119f, portraitBias = -0.187f, landscapeShift = -0.043f,
        ),
        MUNSTER(
            "munster", R.string.scene_munster, hasWater = true, isCity = true,
            landscapeBias = 0.115f, portraitBias = -0.185f, landscapeShift = -0.045f,
        ),
        BARI(
            "bari", R.string.scene_bari, hasWater = true, isCity = true,
            landscapeBias = 0.115f, portraitBias = -0.184f, landscapeShift = -0.044f,
        ),
        MANNHEIM(
            "mannheim", R.string.scene_mannheim, hasWater = true, isCity = true,
            landscapeBias = 0.114f, portraitBias = -0.166f, landscapeShift = -0.045f,
        ),
        KAUNAS(
            "kaunas", R.string.scene_kaunas, hasWater = true, isCity = true,
            landscapeBias = 0.124f, portraitBias = -0.17f, landscapeShift = -0.046f,
        ),
        AUGSBURG(
            "augsburg", R.string.scene_augsburg, isCity = true,
            landscapeBias = 0.121f, portraitBias = -0.08f, landscapeShift = -0.042f,
        ),
        GRAZ(
            "graz", R.string.scene_graz, hasWater = true, isCity = true,
            landscapeBias = 0.121f, portraitBias = -0.179f, landscapeShift = -0.041f,
        ),
        CATANIA(
            "catania", R.string.scene_catania, hasWater = true, isCity = true,
            landscapeBias = 0.121f, portraitBias = 0.12f, landscapeShift = -0.055f,
        ),
        VALLADOLID(
            "valladolid", R.string.scene_valladolid, isCity = true,
            landscapeBias = 0.12f, portraitBias = -0.166f, landscapeShift = -0.041f,
        ),
        VIGO(
            "vigo", R.string.scene_vigo, hasWater = true, isCity = true,
            landscapeBias = 0.114f, portraitBias = -0.05f, landscapeShift = -0.043f,
        ),
        STRASBOURG(
            "strasbourg", R.string.scene_strasbourg, hasWater = true, isCity = true,
            landscapeBias = 0.123f, portraitBias = -0.184f, landscapeShift = -0.045f,
        ),
        CLUJ(
            "cluj", R.string.scene_cluj, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GHENT(
            "ghent", R.string.scene_ghent, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.01f, landscapeShift = -0.044f,
        ),
        PORTO(
            "porto", R.string.scene_porto, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GIJON(
            "gijon", R.string.scene_gijon, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        IASI(
            "iasi", R.string.scene_iasi, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BORDEAUX(
            "bordeaux", R.string.scene_bordeaux, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GELSENKIRCHEN(
            "gelsenkirchen", R.string.scene_gelsenkirchen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        CONSTANTA(
            "constanta", R.string.scene_constanta, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VERONA(
            "verona", R.string.scene_verona, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        CORUNA(
            "coruna", R.string.scene_coruna, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        EINDHOVEN(
            "eindhoven", R.string.scene_eindhoven, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VENICE(
            "venice", R.string.scene_venice, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.05f, landscapeShift = -0.044f,
        ),
        UPPSALA(
            "uppsala", R.string.scene_uppsala, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.0f, landscapeShift = -0.044f,
        ),
        WIESBADEN(
            "wiesbaden", R.string.scene_wiesbaden, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        OSTRAVA(
            "ostrava", R.string.scene_ostrava, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BIALYSTOK(
            "bialystok", R.string.scene_bialystok, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.27f, landscapeShift = -0.044f,
        ),
        KATOWICE(
            "katowice", R.string.scene_katowice, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MONCHENGLADBACH(
            "monchengladbach", R.string.scene_monchengladbach, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.08f, landscapeShift = -0.044f,
        ),
        AACHEN(
            "aachen", R.string.scene_aachen, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.0f, landscapeShift = -0.044f,
        ),
        TAMPERE(
            "tampere", R.string.scene_tampere, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VITORIA(
            "vitoria", R.string.scene_vitoria, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.05f, landscapeShift = -0.044f,
        ),
        BRAUNSCHWEIG(
            "braunschweig", R.string.scene_braunschweig, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        KIEL(
            "kiel", R.string.scene_kiel, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ELCHE(
            "elche", R.string.scene_elche, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TIMISOARA(
            "timisoara", R.string.scene_timisoara, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.35f, landscapeShift = -0.044f,
        ),
        CHEMNITZ(
            "chemnitz", R.string.scene_chemnitz, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        NIS(
            "nis", R.string.scene_nis, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MAGDEBURG(
            "magdeburg", R.string.scene_magdeburg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.09f, landscapeShift = -0.044f,
        ),
        GRONINGEN(
            "groningen", R.string.scene_groningen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        CASCAIS(
            "cascais", R.string.scene_cascais, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GRANADA(
            "granada", R.string.scene_granada, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GDYNIA(
            "gdynia", R.string.scene_gdynia, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BRASOV(
            "brasov", R.string.scene_brasov, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        FREIBURG(
            "freiburg", R.string.scene_freiburg, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LOURES(
            "loures", R.string.scene_loures, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.02f, landscapeShift = -0.044f,
        ),
        LILLE(
            "lille", R.string.scene_lille, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TERRASSA(
            "terrassa", R.string.scene_terrassa, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        CRAIOVA(
            "craiova", R.string.scene_craiova, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BADALONA(
            "badalona", R.string.scene_badalona, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        RENNES(
            "rennes", R.string.scene_rennes, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.2f, landscapeShift = -0.044f,
        ),
        ALMERE(
            "almere", R.string.scene_almere, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        KREFELD(
            "krefeld", R.string.scene_krefeld, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TILBURG(
            "tilburg", R.string.scene_tilburg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SABADELL(
            "sabadell", R.string.scene_sabadell, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        HALLE(
            "halle", R.string.scene_halle, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        AALBORG(
            "aalborg", R.string.scene_aalborg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        OVIEDO(
            "oviedo", R.string.scene_oviedo, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MAINZ(
            "mainz", R.string.scene_mainz, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        KOSICE(
            "kosice", R.string.scene_kosice, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.22f, landscapeShift = -0.044f,
        ),
        CARTAGENA(
            "cartagena", R.string.scene_cartagena, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GALATI(
            "galati", R.string.scene_galati, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        OULU(
            "oulu", R.string.scene_oulu, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ERFURT(
            "erfurt", R.string.scene_erfurt, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LUBECK(
            "lubeck", R.string.scene_lubeck, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MESSINA(
            "messina", R.string.scene_messina, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.13f, landscapeShift = -0.044f,
        ),
        PATRAS(
            "patras", R.string.scene_patras, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VANTAA(
            "vantaa", R.string.scene_vantaa, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        HOSPITALET(
            "hospitalet", R.string.scene_hospitalet, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MOSTOLES(
            "mostoles", R.string.scene_mostoles, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        JEREZ(
            "jerez", R.string.scene_jerez, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.12f, landscapeShift = -0.044f,
        ),
        LINZ(
            "linz", R.string.scene_linz, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        OBERHAUSEN(
            "oberhausen", R.string.scene_oberhausen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ODENSE(
            "odense", R.string.scene_odense, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BRAGA(
            "braga", R.string.scene_braga, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PAMPLONA(
            "pamplona", R.string.scene_pamplona, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.03f, landscapeShift = -0.044f,
        ),
        GENEVA(
            "geneva", R.string.scene_geneva, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TURKU(
            "turku", R.string.scene_turku, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PADUA(
            "padua", R.string.scene_padua, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ALMERIA(
            "almeria", R.string.scene_almeria, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        CHARLEROI(
            "charleroi", R.string.scene_charleroi, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.3f, landscapeShift = -0.044f,
        ),
        ALCALA(
            "alcala", R.string.scene_alcala, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.1f, landscapeShift = -0.044f,
        ),
        AMADORA(
            "amadora", R.string.scene_amadora, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.0f, landscapeShift = -0.044f,
        ),
        ROSTOCK(
            "rostock", R.string.scene_rostock, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.1f, landscapeShift = -0.044f,
        ),
        ALMADA(
            "almada", R.string.scene_almada, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        DEBRECEN(
            "debrecen", R.string.scene_debrecen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.19f, landscapeShift = -0.044f,
        ),
        CZESTOCHOWA(
            "czestochowa", R.string.scene_czestochowa, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.3f, landscapeShift = -0.044f,
        ),
        BRESCIA(
            "brescia", R.string.scene_brescia, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        RZESZOW(
            "rzeszow", R.string.scene_rzeszow, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.2f, landscapeShift = -0.044f,
        ),
        PARMA(
            "parma", R.string.scene_parma, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TRIESTE(
            "trieste", R.string.scene_trieste, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.2f, landscapeShift = -0.044f,
        ),
        SEIXAL(
            "seixal", R.string.scene_seixal, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LIEGE(
            "liege", R.string.scene_liege, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.2f, landscapeShift = -0.044f,
        ),
        LEGANES(
            "leganes", R.string.scene_leganes, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TROMSO(
            "tromso", R.string.scene_tromso, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PRATO(
            "prato", R.string.scene_prato, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GETAFE(
            "getafe", R.string.scene_getafe, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BURGAS(
            "burgas", R.string.scene_burgas, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        KASSEL(
            "kassel", R.string.scene_kassel, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        RADOM(
            "radom", R.string.scene_radom, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.05f, landscapeShift = -0.044f,
        ),
        BREDA(
            "breda", R.string.scene_breda, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        FUENLABRADA(
            "fuenlabrada", R.string.scene_fuenlabrada, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TORUN(
            "torun", R.string.scene_torun, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SANSEBASTIAN(
            "sansebastian", R.string.scene_sansebastian, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LEVERKUSEN(
            "leverkusen", R.string.scene_leverkusen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        HAARLEM(
            "haarlem", R.string.scene_haarlem, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PLZEN(
            "plzen", R.string.scene_plzen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.21f, landscapeShift = -0.044f,
        ),
        TARANTO(
            "taranto", R.string.scene_taranto, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        NIJMEGEN(
            "nijmegen", R.string.scene_nijmegen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        CASTELLON(
            "castellon", R.string.scene_castellon, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.24f, landscapeShift = -0.044f,
        ),
        LINKOPING(
            "linkoping", R.string.scene_linkoping, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        HAGEN(
            "hagen", R.string.scene_hagen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        POTSDAM(
            "potsdam", R.string.scene_potsdam, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        APELDOORN(
            "apeldoorn", R.string.scene_apeldoorn, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        OEIRAS(
            "oeiras", R.string.scene_oeiras, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ODIVELAS(
            "odivelas", R.string.scene_odivelas, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MODENA(
            "modena", R.string.scene_modena, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BASEL(
            "basel", R.string.scene_basel, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        KRAGUJEVAC(
            "kragujevac", R.string.scene_kragujevac, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GONDOMAR(
            "gondomar", R.string.scene_gondomar, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MULHEIM(
            "mulheim", R.string.scene_mulheim, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        HERAKLION(
            "heraklion", R.string.scene_heraklion, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SAARBRUCKEN(
            "saarbrucken", R.string.scene_saarbrucken, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        REGGIOCALABRIA(
            "reggiocalabria", R.string.scene_reggiocalabria, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        DARMSTADT(
            "darmstadt", R.string.scene_darmstadt, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PIRAEUS(
            "piraeus", R.string.scene_piraeus, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        REIMS(
            "reims", R.string.scene_reims, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TOULON(
            "toulon", R.string.scene_toulon, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SAINTETIENNE(
            "saintetienne", R.string.scene_saintetienne, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ARNHEM(
            "arnhem", R.string.scene_arnhem, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SANTANDER(
            "santander", R.string.scene_santander, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BURGOS(
            "burgos", R.string.scene_burgos, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.1f, landscapeShift = -0.044f,
        ),
        MATOSINHOS(
            "matosinhos", R.string.scene_matosinhos, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        REGGIOEMILIA(
            "reggioemilia", R.string.scene_reggioemilia, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LUDWIGSHAFEN(
            "ludwigshafen", R.string.scene_ludwigshafen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        KIELCE(
            "kielce", R.string.scene_kielce, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.4f, landscapeShift = -0.044f,
        ),
        ORADEA(
            "oradea", R.string.scene_oradea, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.03f, landscapeShift = -0.044f,
        ),
        ALCORCON(
            "alcorcon", R.string.scene_alcorcon, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ALBACETE(
            "albacete", R.string.scene_albacete, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        HAMM(
            "hamm", R.string.scene_hamm, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PLOIESTI(
            "ploiesti", R.string.scene_ploiesti, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.1f, landscapeShift = -0.044f,
        ),
        OLDENBURG(
            "oldenburg", R.string.scene_oldenburg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.08f, landscapeShift = -0.044f,
        ),
        SOSNOWIEC(
            "sosnowiec", R.string.scene_sosnowiec, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        STAVANGER(
            "stavanger", R.string.scene_stavanger, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LUXEMBOURG(
            "luxembourg", R.string.scene_luxembourg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LULEA(
            "lulea", R.string.scene_lulea, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SUNDSVALL(
            "sundsvall", R.string.scene_sundsvall, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        CAGLIARI(
            "cagliari", R.string.scene_cagliari, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GLIWICE(
            "gliwice", R.string.scene_gliwice, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.24f, landscapeShift = -0.044f,
        ),
        HAARLEMMERMEER(
            "haarlemmermeer", R.string.scene_haarlemmermeer, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LEHAVRE(
            "lehavre", R.string.scene_lehavre, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        OSNABRUCK(
            "osnabruck", R.string.scene_osnabruck, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VILLEURBANNE(
            "villeurbanne", R.string.scene_villeurbanne, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        GUIMARAES(
            "guimaraes", R.string.scene_guimaraes, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        OLSZTYN(
            "olsztyn", R.string.scene_olsztyn, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ZAANSTAD(
            "zaanstad", R.string.scene_zaanstad, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SOLINGEN(
            "solingen", R.string.scene_solingen, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LARISSA(
            "larissa", R.string.scene_larissa, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        AMERSFOORT(
            "amersfoort", R.string.scene_amersfoort, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ANGERS(
            "angers", R.string.scene_angers, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.25f, landscapeShift = -0.044f,
        ),
        BIELSKOBIALA(
            "bielskobiala", R.string.scene_bielskobiala, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        DENBOSCH(
            "denbosch", R.string.scene_denbosch, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PERUGIA(
            "perugia", R.string.scene_perugia, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MARBELLA(
            "marbella", R.string.scene_marbella, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.06f, landscapeShift = -0.044f,
        ),
        DIJON(
            "dijon", R.string.scene_dijon, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VASTERAS(
            "vasteras", R.string.scene_vasteras, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ENSCHEDE(
            "enschede", R.string.scene_enschede, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        KLAIPEDA(
            "klaipeda", R.string.scene_klaipeda, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.24f, landscapeShift = -0.044f,
        ),
        OREBRO(
            "orebro", R.string.scene_orebro, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SPLIT(
            "split", R.string.scene_split, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.16f, landscapeShift = -0.044f,
        ),
        SZEGED(
            "szeged", R.string.scene_szeged, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SALZBURG(
            "salzburg", R.string.scene_salzburg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        COIMBRA(
            "coimbra", R.string.scene_coimbra, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        HERNE(
            "herne", R.string.scene_herne, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.04f, landscapeShift = -0.044f,
        ),
        PADERBORN(
            "paderborn", R.string.scene_paderborn, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.01f, landscapeShift = -0.044f,
        ),
        HEIDELBERG(
            "heidelberg", R.string.scene_heidelberg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.17f, landscapeShift = -0.044f,
        ),
        BRAILA(
            "braila", R.string.scene_braila, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        NEUSS(
            "neuss", R.string.scene_neuss, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.0f, landscapeShift = -0.044f,
        ),
        RAVENNA(
            "ravenna", R.string.scene_ravenna, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.08f, landscapeShift = -0.044f,
        ),
        GRENOBLE(
            "grenoble", R.string.scene_grenoble, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.02f, landscapeShift = -0.044f,
        ),
        HELSINGBORG(
            "helsingborg", R.string.scene_helsingborg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VILAFRANCA(
            "vilafranca", R.string.scene_vilafranca, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LIVORNO(
            "livorno", R.string.scene_livorno, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.06f, landscapeShift = -0.044f,
        ),
        LOGRONO(
            "logrono", R.string.scene_logrono, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.07f, landscapeShift = -0.044f,
        ),
        BADAJOZ(
            "badajoz", R.string.scene_badajoz, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        REGENSBURG(
            "regensburg", R.string.scene_regensburg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.14f, landscapeShift = -0.044f,
        ),
        ZABRZE(
            "zabrze", R.string.scene_zabrze, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        RIMINI(
            "rimini", R.string.scene_rimini, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        AIX(
            "aix", R.string.scene_aix, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.22f, landscapeShift = -0.044f,
        ),
        KRISTIANSAND(
            "kristiansand", R.string.scene_kristiansand, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        JYVASKYLA(
            "jyvaskyla", R.string.scene_jyvaskyla, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LLEIDA(
            "lleida", R.string.scene_lleida, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.17f, landscapeShift = -0.044f,
        ),
        JONKOPING(
            "jonkoping", R.string.scene_jonkoping, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.3f, landscapeShift = -0.044f,
        ),
        SALAMANCA(
            "salamanca", R.string.scene_salamanca, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.22f, landscapeShift = -0.044f,
        ),
        CLERMONT(
            "clermont", R.string.scene_clermont, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LEMANS(
            "lemans", R.string.scene_lemans, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TARRAGONA(
            "tarragona", R.string.scene_tarragona, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.1f, landscapeShift = -0.044f,
        ),
        LEIRIA(
            "leiria", R.string.scene_leiria, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.12f, landscapeShift = -0.044f,
        ),
        LAUSANNE(
            "lausanne", R.string.scene_lausanne, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.05f, landscapeShift = -0.044f,
        ),
        ARAD(
            "arad", R.string.scene_arad, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        NORRKOPING(
            "norrkoping", R.string.scene_norrkoping, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.05f, landscapeShift = -0.044f,
        ),
        FOGGIA(
            "foggia", R.string.scene_foggia, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.05f, landscapeShift = -0.044f,
        ),
        BYTOM(
            "bytom", R.string.scene_bytom, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.125f, landscapeShift = -0.044f,
        ),
        HUELVA(
            "huelva", R.string.scene_huelva, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        FAMALICAO(
            "famalicao", R.string.scene_famalicao, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        FEIRA(
            "feira", R.string.scene_feira, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.08f, landscapeShift = -0.044f,
        ),
        STARAZAGORA(
            "starazagora", R.string.scene_starazagora, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        BREST(
            "brest", R.string.scene_brest, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PITESTI(
            "pitesti", R.string.scene_pitesti, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        INGOLSTADT(
            "ingolstadt", R.string.scene_ingolstadt, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.22f, landscapeShift = -0.044f,
        ),
        SETUBAL(
            "setubal", R.string.scene_setubal, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        VOLOS(
            "volos", R.string.scene_volos, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        TOURS(
            "tours", R.string.scene_tours, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.08f, landscapeShift = -0.044f,
        ),
        BERN(
            "bern", R.string.scene_bern, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MISKOLC(
            "miskolc", R.string.scene_miskolc, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.12f, landscapeShift = -0.044f,
        ),
        ZIELONAGORA(
            "zielonagora", R.string.scene_zielonagora, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        PECS(
            "pecs", R.string.scene_pecs, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        AMIENS(
            "amiens", R.string.scene_amiens, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.21f, landscapeShift = -0.044f,
        ),
        RHODES(
            "rhodes", R.string.scene_rhodes, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.1f, landscapeShift = -0.044f,
        ),
        INNSBRUCK(
            "innsbruck", R.string.scene_innsbruck, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.18f, landscapeShift = -0.044f,
        ),
        LEEUWARDEN(
            "leeuwarden", R.string.scene_leeuwarden, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ULM(
            "ulm", R.string.scene_ulm, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.3f, landscapeShift = -0.044f,
        ),
        ANNECY(
            "annecy", R.string.scene_annecy, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        WURZBURG(
            "wurzburg", R.string.scene_wurzburg, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        RUSE(
            "ruse", R.string.scene_ruse, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        FERRARA(
            "ferrara", R.string.scene_ferrara, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        ALGECIRAS(
            "algeciras", R.string.scene_algeciras, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        MAASTRICHT(
            "maastricht", R.string.scene_maastricht, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.2f, landscapeShift = -0.044f,
        ),
        UMEA(
            "umea", R.string.scene_umea, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        LEIDEN(
            "leiden", R.string.scene_leiden, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = -0.18f, landscapeShift = -0.044f,
        ),
        SALERNO(
            "salerno", R.string.scene_salerno, hasWater = true, isCity = true,
            landscapeBias = 0.118f, portraitBias = 0.05f, landscapeShift = -0.044f,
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
