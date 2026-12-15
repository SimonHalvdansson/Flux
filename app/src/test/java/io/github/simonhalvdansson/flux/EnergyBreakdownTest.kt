package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.flux.GenerationMix.Source
import java.time.Instant
import org.junit.Assert.*
import org.junit.Test

class EnergyBreakdownTest {
    private val now = Instant.parse("2026-12-14T20:30:00Z")
    private val stamp = Instant.parse("2026-12-14T19:00:00Z").epochSecond
    private val feed = """{"version":1,"areas":{"NO1":{"start":$stamp,"mw":{"B12":50,"B11":10,"B19":20,"B18":10,"B20":10}}}}"""

    @Test fun readsTheSelectedAreaAndCombinesHydroAndWindTypes() {
        val mix = requireNotNull(GenerationMix.read(feed, "NO1", now))
        assertEquals(mapOf(Source.HYDRO to .6, Source.WIND to .3, Source.OTHER to .1), mix.shares)
        assertNull(GenerationMix.read(feed, "NO2", now))
    }

    @Test fun keepsTheLastReportedHourAcrossAnOvernightDelay() {
        val nextMorning = Instant.parse("2026-12-15T09:30:00Z")
        assertEquals(Instant.ofEpochSecond(stamp), GenerationMix.read(feed, "NO1", nextMorning)?.start)
        assertNotNull(GenerationMix.read(feed, "NO1", Instant.ofEpochSecond(stamp + 86_400)))
        assertNull(GenerationMix.read(feed, "NO1", Instant.ofEpochSecond(stamp + 86_401)))
    }

    @Test fun skipsUnfinishedStaleAndInvalidReports() {
        assertNull(GenerationMix.read(feed, "NO1", now.minusSeconds(3600)))
        assertNull(GenerationMix.read(feed, "NO1", now.plusSeconds(23 * 3600)))
        assertNull(GenerationMix.read(feed.replace("50", "-1"), "NO1", now))
        assertNull(GenerationMix.read("{", "NO1", now))
        assertNull(GenerationMix.read(feed.replace("version\":1", "version\":2"), "NO1", now))
    }

    @Test fun appliesSupportBeforeVatAndLeavesGridFeeAlone() {
        val split = PriceDisplayUtils.splitPrice(1.77, "NO", true, true, .42)
        assertTrue(split.supported)
        assertEquals(.87, split.power, 1e-10)
        assertEquals(.2175, split.vat, 1e-10)
        assertEquals(.42, split.grid, 1e-10)
        assertEquals(1.5075, split.total(), 1e-10)
    }

    @Test fun preservesNegativePricesAndRespectsVatSetting() {
        val split = PriceDisplayUtils.splitPrice(-.4, "NO", true, true, .25)
        assertFalse(split.supported)
        assertEquals(-.10, split.vat, 1e-10)
        assertEquals(-.25, split.total(), 1e-10)
        assertEquals(0.0, PriceDisplayUtils.splitPrice(1.0, "NO", false, false, .25).vat, 0.0)
    }
}
