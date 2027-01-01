package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import java.io.File
import org.junit.Assert.*
import org.junit.Test

class CitySuggestionsTest {
    private val cities = File(checkNotNull(System.getProperty("diorama.centers"))).useLines(block = ::cityCenters)

    @Test fun everyCityHasOneCenter() {
        assertEquals(Scene.entries.filter { it.group == SceneGroup.Cities }.toSet(), cities.map { it.scene }.toSet())
        assertEquals(cities.size, cities.distinctBy { it.scene }.size)
        assertTrue(cities.all { it.lat in 30.0..72.0 && it.lon in -12.0..36.0 })
    }

    @Test fun marketSuggestionsUseTheLocalZone() {
        assertEquals(Scene.OSLO, cities.first { it.area == "NO1" }.scene)
        assertEquals(Scene.MALMO, cities.first { it.area == "SE4" }.scene)
        assertEquals(Scene.AARHUS, cities.first { it.area == "DK1" }.scene)
    }

    @Test fun nearestCityCanBeOptionalAndDistantLocationsGetNoMatch() {
        assertEquals(Scene.LUND, nearestScene(cities, 55.702, 13.193))
        assertEquals(Scene.OSLO, nearestScene(cities, 59.916, 10.743))
        assertEquals(Scene.COPENHAGEN, nearestScene(cities, 55.676, 12.568))
        assertNull(nearestScene(cities, 0.0, 0.0))
    }
}
