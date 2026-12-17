package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.flux.PriceFetcher.PriceEntry
import java.time.OffsetDateTime
import org.junit.Assert.*
import org.junit.Test

class OutlookStateTest {
    @Test fun dockFollowsTheCameraFromLeftToRightAndHidesWithoutForgettingThePage() {
        val state = OutlookState()
        assertEquals(-1f, state.camera, 0f)
        state.dragPage(-.5f)
        assertEquals(-.5f, state.camera, 0f)
        state.show(1)
        assertEquals(0f, state.camera, 0f)
        state.show(2)
        assertEquals(1f, state.camera, 0f)
        state.press(2)
        assertTrue(state.hidden)
        assertEquals(2, state.tab)
        assertEquals(0f, state.camera, 0f)
        state.press(2)
        assertFalse(state.hidden)
        assertEquals(1f, state.camera, 0f)
    }

    @Test fun overshootingAFullPageStaysAtTheAdjacentCard() {
        val state = OutlookState(1)
        state.dragPage(-1.15f)
        assertEquals(2f, state.page, 0f)
        state.show(1)
        state.dragPage(1.15f)
        assertEquals(0f, state.page, 0f)
        state.show(0)
        assertEquals(0f, state.dragPage(.9f), 0f)
        assertEquals(0f, state.slide, 0f)
        assertEquals(-1f, state.camera, 0f)
    }

    @Test fun reversingAShortUpwardPullDoesNotHideTheCard() {
        val state = OutlookState()
        state.dragLevel(.02f)
        state.finishLevel(-15f, cancelled = false)
        assertEquals(PanelLevel.Overview, state.level)
    }

    @Test fun oneDownwardGestureNeverSkipsTheOverview() {
        val state = OutlookState(2, PanelLevel.Details)
        state.dragLevel(-1f)
        state.finishLevel(-15f, cancelled = false)
        assertEquals(PanelLevel.Overview, state.level)
        state.dragLevel(-.9f)
        state.finishLevel(-2f, cancelled = true)
        assertEquals(PanelLevel.Overview, state.level)
        state.dragLevel(-.9f)
        state.finishLevel(-2f, cancelled = false)
        assertTrue(state.hidden)
    }

    @Test fun plannerRanksNonOverlappingWindowsAndSkipsGaps() {
        val start = OffsetDateTime.parse("2026-11-22T08:00:00Z")
        fun interval(from: Long, to: Long, price: Double) = PriceEntry().apply {
            startTime = start.plusMinutes(from)
            endTime = start.plusMinutes(to)
            pricePerKwh = price
        }
        val prices = listOf(interval(0, 120, .25), interval(150, 180, -99.0), interval(240, 300, -.5))
        val now = start.toInstant()
        val alternatives = CheapestWindowResolver.nextWindows(prices, now, 1, 6)
        assertEquals(listOf(now.plusSeconds(14400), now, now.plusSeconds(3600)), alternatives.map { it.start })
        assertEquals(CheapestWindowResolver.find(prices, now, 1)?.start, alternatives.first().start)
        assertEquals(alternatives.take(2).map { it.start },
            CheapestWindowResolver.nextWindows(prices, now, 1, 2).map { it.start })
    }
}
