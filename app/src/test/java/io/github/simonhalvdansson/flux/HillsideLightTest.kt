package io.github.simonhalvdansson.flux

import java.time.Instant
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class HillsideLightTest {
    private fun oslo(time: String) =
        HillsideLight.at(Instant.parse("2026-12-14T${time}:00Z"), 59.919, 10.748)

    @Test
    fun osloWinterSunCrossesTheHorizonAround0912And1510CET() {
        assertTrue(oslo("08:09").elevation < -.833)
        assertTrue(oslo("08:15").elevation > -.833)
        assertTrue(oslo("14:07").elevation > -.833)
        assertTrue(oslo("14:13").elevation < -.833)
        assertEquals(Exposure.DAWN, oslo("08:15").from)
        assertEquals(Exposure.DAY, oslo("11:00").from)
        assertEquals(Exposure.SUNSET, oslo("14:07").from)
        assertTrue(oslo("17:00").darkSky)
        assertFalse(oslo("11:00").darkSky)
    }

    @Test
    fun midnightSunAndPolarNightNeedNoSyntheticSunrise() {
        for (hour in 0L..23) {
            val winter =
                HillsideLight.at(
                    Instant.parse("2026-12-21T00:00:00Z").plusSeconds(hour * 3600),
                    69.635,
                    18.992,
                )
            val summer =
                HillsideLight.at(
                    Instant.parse("2026-06-21T00:00:00Z").plusSeconds(hour * 3600),
                    69.635,
                    18.992,
                )
            assertTrue(winter.elevation < -.833)
            assertTrue(summer.elevation > 0)
            assertFalse(summer.darkSky)
        }
    }

    @Test
    fun fixedLightingTraversesTheBakesWithoutAbruptChangesAtTheStops() {
        val frames = (0 until 1440).map { HillsideLight.fixed(it) }
        assertTrue(frames[0].darkSky)
        assertFalse(frames[720].darkSky)
        assertTrue(frames[1439].darkSky)
        assertEquals(
            Exposure.entries.toSet(),
            frames.map { it.from }.toSet() + frames.map { it.to },
        )
        fun HillsideLight.weight(e: Exposure) =
            (if (from == e) 1f - blend else 0f) + (if (to == e) blend else 0f)
        frames.forEachIndexed { i, frame ->
            val next = frames[(i + 1) % frames.size]
            for (e in Exposure.entries) assertEquals(frame.weight(e), next.weight(e), .012f)
        }
    }

    @Test
    fun twilightScrimPeaksAsTextChangesColorAndFadesAtBothEnds() {
        val hours = (0..1440).map { HillsideLight.fixed(it) }
        for (hour in listOf(0, 7, 12, 17, 22, 24)) {
            assertEquals(0f, hours[hour * 60].twilight, 0f)
        }
        val changes = hours.zipWithNext().filter { (a, b) -> a.darkSky != b.darkSky }
        assertEquals(2, changes.size)
        for ((a, b) in changes) assertTrue(minOf(a.twilight, b.twilight) > .96f)
        hours.zipWithNext().forEach { (a, b) ->
            assertTrue(a.twilight in 0f..1f)
            assertEquals(a.twilight, b.twilight, .032f)
        }
    }

    @Test
    fun longitudeAndSeasonChangeTheSceneAtTheSameUtcHour() {
        val winter = Instant.parse("2026-12-14T08:12:00Z")
        assertTrue(HillsideLight.at(winter, 59.919, 18.066).elevation > 0)
        assertTrue(HillsideLight.at(winter, 59.919, 5.325).elevation < -.833)
        assertEquals(
            Exposure.DAY,
            HillsideLight.at(Instant.parse("2026-06-14T08:12:00Z"), 59.919, 10.748).from,
        )
    }
}
