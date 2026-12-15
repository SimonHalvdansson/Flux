package io.github.simonhalvdansson.flux

import java.time.ZoneId
import java.util.ArrayList
import java.util.Arrays
import java.util.Collections
import java.util.Comparator
import java.util.LinkedHashMap
import java.util.Locale
import java.util.Objects

/** Centralised configuration for countries, regions and related metadata. */
object RegionConfig {
    const val BGN_PER_EUR: Double = 1.95583

    class Area {
        private val code: String
        private val label: String
        private val eicCode: String

        constructor(code: String, label: String, eicCode: String) {
            this.code = code
            this.label = label
            this.eicCode = eicCode
        }

        fun getCode(): String {
            return code
        }

        fun getLabel(): String {
            return label
        }

        fun getEicCode(): String {
            return eicCode
        }
    }

    class Country {
        private val code: String
        private val displayName: String
        private val vatPercent: Double
        private val vatLabelPrefix: String
        private val currency: String
        private val zoneId: ZoneId
        private val numberLocale: Locale
        private val priceDisplayMultiplier: Double
        private val unitLabel: String
        private val areas: List<Area>

        constructor(
            code: String,
            displayName: String,
            vatPercent: Double,
            vatLabelPrefix: String,
            currency: String,
            zoneId: ZoneId,
            numberLocale: Locale,
            priceDisplayMultiplier: Double,
            unitLabel: String,
            areas: List<Area>,
        ) {
            this.code = code
            this.displayName = displayName
            this.vatPercent = vatPercent
            this.vatLabelPrefix = vatLabelPrefix
            this.currency = currency
            this.zoneId = zoneId
            this.numberLocale = numberLocale
            this.priceDisplayMultiplier = priceDisplayMultiplier
            this.unitLabel = unitLabel
            this.areas = Collections.unmodifiableList(ArrayList(areas))
        }

        fun getCode(): String {
            return code
        }

        fun getDisplayName(): String {
            return displayName
        }

        fun getVatPercent(): Double {
            return vatPercent
        }

        fun getVatLabelPrefix(): String {
            return vatLabelPrefix
        }

        fun getCurrency(): String {
            return currency
        }

        fun getZoneId(): ZoneId {
            return zoneId
        }

        fun getNumberLocale(): Locale {
            return numberLocale
        }

        fun getPriceDisplayMultiplier(): Double {
            return priceDisplayMultiplier
        }

        fun getUnitLabel(): String {
            return unitLabel
        }

        fun getAreas(): List<Area> {
            return areas
        }

        fun hasMultipleAreas(): Boolean {
            return areas.size > 1
        }
    }

    private val COUNTRIES: List<Country>
    private val COUNTRY_BY_CODE: Map<String, Country>
    private val AREA_TO_EIC_CODE: Map<String, String>

    init {
        val countries: MutableList<Country> = ArrayList()

        countries.add(
            Country(
                "LV",
                "Latvia",
                21.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Riga"),
                Locale.forLanguageTag("lv-LV"),
                100.0,
                "c/kWh",
                listOf(area("LV", "Latvia", "10YLV-1001A00074")),
            )
        )

        countries.add(
            Country(
                "LT",
                "Lithuania",
                21.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Vilnius"),
                Locale.forLanguageTag("lt-LT"),
                100.0,
                "c/kWh",
                listOf(area("LT", "Lithuania", "10YLT-1001A0008Q")),
            )
        )

        countries.add(
            Country(
                "DE",
                "Germany",
                19.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Berlin"),
                Locale.GERMANY,
                100.0,
                "c/kWh",
                listOf(area("DE-LU", "Germany", "10Y1001A1001A82H")),
            )
        )

        countries.add(
            Country(
                "LU",
                "Luxembourg",
                17.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Luxembourg"),
                Locale.GERMANY,
                100.0,
                "c/kWh",
                listOf(area("LU", "Luxembourg", "10Y1001A1001A82H")),
            )
        )

        countries.add(
            Country(
                "EE",
                "Estonia",
                22.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Tallinn"),
                Locale.forLanguageTag("et-EE"),
                100.0,
                "c/kWh",
                listOf(area("EE", "Estonia", "10Y1001A1001A39I")),
            )
        )

        countries.add(
            Country(
                "PL",
                "Poland",
                23.0,
                "VAT",
                "PLN",
                ZoneId.of("Europe/Warsaw"),
                Locale.forLanguageTag("pl-PL"),
                1.0,
                "zł/kWh",
                listOf(area("PL", "Poland", "10YPL-AREA-----S")),
            )
        )

        countries.add(
            Country(
                "RS",
                "Serbia",
                20.0,
                "VAT",
                "RSD",
                ZoneId.of("Europe/Belgrade"),
                Locale.forLanguageTag("sr-RS"),
                1.0,
                "din/kWh",
                listOf(area("RS", "Serbia", "10YCS-SERBIATSOV")),
            )
        )

        countries.add(
            Country(
                "BG",
                "Bulgaria",
                20.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Sofia"),
                Locale.forLanguageTag("bg-BG"),
                100.0,
                "c/kWh",
                listOf(area("BG", "Bulgaria", "10YCA-BULGARIA-R")),
            )
        )

        countries.add(
            Country(
                "RO",
                "Romania",
                19.0,
                "VAT",
                "RON",
                ZoneId.of("Europe/Bucharest"),
                Locale.forLanguageTag("ro-RO"),
                1.0,
                "lei/kWh",
                listOf(area("RO", "Romania", "10YRO-TEL------P")),
            )
        )

        countries.add(
            Country(
                "SK",
                "Slovakia",
                20.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Bratislava"),
                Locale.forLanguageTag("sk-SK"),
                100.0,
                "c/kWh",
                listOf(area("SK", "Slovakia", "10YSK-SEPS-----K")),
            )
        )

        countries.add(
            Country(
                "HU",
                "Hungary",
                27.0,
                "VAT",
                "HUF",
                ZoneId.of("Europe/Budapest"),
                Locale.forLanguageTag("hu-HU"),
                1.0,
                "Ft/kWh",
                listOf(area("HU", "Hungary", "10YHU-MAVIR----U")),
            )
        )

        countries.add(
            Country(
                "HR",
                "Croatia",
                25.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Zagreb"),
                Locale.forLanguageTag("hr-HR"),
                100.0,
                "c/kWh",
                listOf(area("HR", "Croatia", "10YHR-HEP------M")),
            )
        )

        countries.add(
            Country(
                "SI",
                "Slovenia",
                22.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Ljubljana"),
                Locale.forLanguageTag("sl-SI"),
                100.0,
                "c/kWh",
                listOf(area("SI", "Slovenia", "10YSI-ELES-----O")),
            )
        )

        countries.add(
            Country(
                "GR",
                "Greece",
                24.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Athens"),
                Locale.forLanguageTag("el-GR"),
                100.0,
                "c/kWh",
                listOf(area("GR", "Greece", "10YGR-HTSO-----Y")),
            )
        )

        countries.add(
            Country(
                "AT",
                "Austria",
                20.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Vienna"),
                Locale.forLanguageTag("de-AT"),
                100.0,
                "c/kWh",
                listOf(area("AT", "Austria", "10YAT-APG------L")),
            )
        )

        countries.add(
            Country(
                "CZ",
                "Czech Republic",
                21.0,
                "VAT",
                "CZK",
                ZoneId.of("Europe/Prague"),
                Locale.forLanguageTag("cs-CZ"),
                1.0,
                "Kč/kWh",
                listOf(area("CZ", "Czech Republic", "10YCZ-CEPS-----N")),
            )
        )

        countries.add(
            Country(
                "CH",
                "Switzerland",
                8.1,
                "VAT",
                "CHF",
                ZoneId.of("Europe/Zurich"),
                Locale.forLanguageTag("de-CH"),
                100.0,
                "Rp./kWh",
                listOf(area("CH", "Switzerland", "10YCH-SWISSGRIDZ")),
            )
        )

        countries.add(
            Country(
                "IT",
                "Italy",
                22.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Rome"),
                Locale.ITALY,
                100.0,
                "c/kWh",
                Arrays.asList(
                    area("IT-CNOR", "Italy (Centre-North)", "10Y1001A1001A70O"),
                    area("IT-CSUD", "Italy (Centre-South)", "10Y1001A1001A71M"),
                    area("IT-NORD", "Italy (North)", "10Y1001A1001A73I"),
                    area("IT-SARD", "Italy (Sardinia)", "10Y1001A1001A74G"),
                    area("IT-CAL", "Italy (Calabria)", "10Y1001C--00096J"),
                    area("IT-SICI", "Italy (Sicily)", "10Y1001A1001A75E"),
                    area("IT-SUD", "Italy (South)", "10Y1001A1001A788"),
                ),
            )
        )

        countries.add(
            Country(
                "DK",
                "Denmark",
                25.0,
                "VAT",
                "DKK",
                ZoneId.of("Europe/Copenhagen"),
                Locale.forLanguageTag("da-DK"),
                1.0,
                "kr/kWh",
                Arrays.asList(
                    area("DK1", "DK1 / Vest for Storebælt / Aarhus", "10YDK-1--------W"),
                    area("DK2", "DK2 / Øst for Storebælt / København", "10YDK-2--------M"),
                ),
            )
        )

        countries.add(
            Country(
                "SE",
                "Sweden",
                25.0,
                "VAT",
                "SEK",
                ZoneId.of("Europe/Stockholm"),
                Locale.forLanguageTag("sv-SE"),
                1.0,
                "kr/kWh",
                Arrays.asList(
                    area("SE1", "SE1 / Luleå", "10Y1001A1001A44P"),
                    area("SE2", "SE2 / Sundsvall", "10Y1001A1001A45N"),
                    area("SE3", "SE3 / Stockholm", "10Y1001A1001A46L"),
                    area("SE4", "SE4 / Malmö", "10Y1001A1001A47J"),
                ),
            )
        )

        countries.add(
            Country(
                "NL",
                "Netherlands",
                21.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Amsterdam"),
                Locale.forLanguageTag("nl-NL"),
                100.0,
                "c/kWh",
                listOf(area("NL", "Netherlands", "10YNL----------L")),
            )
        )

        countries.add(
            Country(
                "BE",
                "Belgium",
                21.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Brussels"),
                Locale.forLanguageTag("nl-BE"),
                100.0,
                "c/kWh",
                listOf(area("BE", "Belgium", "10YBE----------2")),
            )
        )

        countries.add(
            Country(
                "PT",
                "Portugal",
                23.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Lisbon"),
                Locale.forLanguageTag("pt-PT"),
                100.0,
                "c/kWh",
                listOf(area("PT", "Portugal", "10YPT-REN------W")),
            )
        )

        countries.add(
            Country(
                "ES",
                "Spain",
                21.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Madrid"),
                Locale.forLanguageTag("es-ES"),
                100.0,
                "c/kWh",
                listOf(area("ES", "Spain", "10YES-REE------0")),
            )
        )

        countries.add(
            Country(
                "FI",
                "Finland",
                25.5,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Helsinki"),
                Locale.forLanguageTag("fi-FI"),
                100.0,
                "c/kWh",
                listOf(area("FI", "Finland", "10YFI-1--------U")),
            )
        )

        countries.add(
            Country(
                "NO",
                "Norway",
                25.0,
                "VAT",
                "NOK",
                ZoneId.of("Europe/Oslo"),
                Locale.forLanguageTag("nb-NO"),
                1.0,
                "kr/kWh",
                Arrays.asList(
                    area("NO1", "NO1 / Østlandet / Oslo", "10YNO-1--------2"),
                    area("NO2", "NO2 / Sørlandet / Kristiansand", "10YNO-2--------T"),
                    area("NO3", "NO3 / Midt-Norge / Trondheim", "10YNO-3--------J"),
                    area("NO4", "NO4 / Nord-Norge / Tromsø", "10YNO-4--------9"),
                    area("NO5", "NO5 / Vestlandet / Bergen", "10Y1001A1001A48H"),
                ),
            )
        )

        countries.add(
            Country(
                "FR",
                "France",
                20.0,
                "VAT",
                "EUR",
                ZoneId.of("Europe/Paris"),
                Locale.FRANCE,
                100.0,
                "c/kWh",
                listOf(area("FR", "France", "10YFR-RTE------C")),
            )
        )

        countries.sortWith(
            Comparator.comparing(Country::getDisplayName, String.CASE_INSENSITIVE_ORDER)
        )
        COUNTRIES = Collections.unmodifiableList(countries)

        val countryMap: MutableMap<String, Country> = LinkedHashMap()
        for (country in COUNTRIES) {
            countryMap.put(country.getCode(), country)
        }
        COUNTRY_BY_CODE = Collections.unmodifiableMap(countryMap)

        val areaMap: MutableMap<String, String> = LinkedHashMap()
        for (country in COUNTRIES) {
            for (area in country.getAreas()) {
                areaMap.put(area.getCode(), area.getEicCode())
            }
        }
        AREA_TO_EIC_CODE = Collections.unmodifiableMap(areaMap)
    }

    private fun area(code: String, label: String, eic: String): Area {
        return Area(code, label, eic)
    }

    @JvmStatic
    fun getCountries(): List<Country> {
        return COUNTRIES
    }

    @JvmStatic
    fun getCountry(countryCode: String?): Country? {
        if (countryCode == null) {
            return null
        }
        return COUNTRY_BY_CODE.get(countryCode)
    }

    @JvmStatic
    fun getAreas(countryCode: String?): List<Area> {
        val country = getCountry(countryCode)
        return (if (country != null) country.getAreas() else Collections.emptyList())
    }

    @JvmStatic
    fun getCurrency(countryCode: String?): String {
        val country = getCountry(countryCode)
        return (if (country != null) country.getCurrency() else "EUR")
    }

    @JvmStatic
    fun getZoneId(countryCode: String?): ZoneId {
        val country = getCountry(countryCode)
        return (if (country != null) country.getZoneId() else ZoneId.systemDefault())
    }

    @JvmStatic
    fun getVatMultiplier(countryCode: String?): Double {
        val country = getCountry(countryCode)
        if (country == null) {
            return PriceFetcher.VAT_RATE
        }
        return 1.0 + (country.getVatPercent() / 100.0)
    }

    @JvmStatic
    fun getVatPercent(countryCode: String?): Double {
        val country = getCountry(countryCode)
        return (if (country != null) country.getVatPercent() else 25.0)
    }

    @JvmStatic
    fun getVatLabel(countryCode: String?): String {
        val country = getCountry(countryCode)
        if (country == null) {
            return "VAT (+25 %)"
        }
        return country.getVatLabelPrefix() + " (+" + formatPercent(country.getVatPercent()) + " %)"
    }

    @JvmStatic
    fun getPriceDisplayMultiplier(countryCode: String?): Double {
        val country = getCountry(countryCode)
        return (if (country != null) country.getPriceDisplayMultiplier() else 1.0)
    }

    @JvmStatic
    fun getUnitLabel(countryCode: String?): String {
        return getCountry(countryCode)?.getUnitLabel() ?: "EUR/kWh"
    }

    @JvmStatic
    fun getNumberLocale(countryCode: String?): Locale {
        val country = getCountry(countryCode)
        return (if (country != null) country.getNumberLocale() else Locale.getDefault())
    }

    @JvmStatic
    fun getAreaToEicCodeMap(): Map<String, String> {
        return AREA_TO_EIC_CODE
    }

    @JvmStatic
    fun getEicCodeForArea(areaCode: String?): String? {
        if (areaCode == null) {
            return null
        }
        return AREA_TO_EIC_CODE.get(areaCode)
    }

    @JvmStatic
    fun indexOfCountryCode(countryCode: String?): Int {
        if (countryCode == null) {
            return -1
        }
        for (i in 0 until COUNTRIES.size) {
            if (Objects.equals(COUNTRIES.get(i).getCode(), countryCode)) {
                return i
            }
        }
        return -1
    }

    @JvmStatic
    fun getAreaLabel(countryCode: String?, areaCode: String?): String? {
        for (area in getAreas(countryCode)) {
            if (Objects.equals(area.getCode(), areaCode)) {
                return area.getLabel()
            }
        }
        return null
    }

    private fun formatPercent(value: Double): String {
        if (Math.abs(value - Math.rint(value)) < 1e-3) {
            return value.toInt().toString()
        }
        return String.format(Locale.US, "%.1f", value)
    }
}
