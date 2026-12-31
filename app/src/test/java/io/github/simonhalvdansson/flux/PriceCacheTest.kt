package io.github.simonhalvdansson.flux

import java.time.OffsetDateTime
import org.junit.Assert.*
import org.junit.Test

class PriceCacheTest {
    private val start = OffsetDateTime.parse("2026-12-31T23:45:00+01:00")
    private val now = start.toInstant().plusSeconds(120)
    private fun row(minutes: Long, length: Long = 15, price: Double = .27) =
        PriceFetcher.PriceEntry().apply {
            startTime = start.plusMinutes(minutes)
            endTime = startTime.plusMinutes(length)
            pricePerKwh = price
        }

    @Test fun tomorrowOnlyDoesNotDisplaceTheCurrentInterval() {
        val old = listOf(row(-15), row(0), row(15))
        val fresh = row(15, price = -.01)
        val merged = PriceRepository.mergePrices(old, listOf(fresh), now)
        assertEquals(listOf(old[1], fresh), merged)
        assertEquals(0, CurrentPriceResolver.findCurrentIndex(merged, now))
        assertEquals(1, CurrentPriceResolver.findCurrentIndex(merged, fresh.startTime.toInstant()))
    }

    @Test fun newResolutionWinsWithoutDuplicatingOrExtendingPrices() {
        val hourly = row(0, 60)
        val update = listOf(row(0), row(15), row(30), row(45))
        assertEquals(update, PriceRepository.mergePrices(listOf(hourly), update, now))
        assertEquals(listOf(hourly), PriceRepository.mergePrices(update, listOf(hourly), now))
        val future = listOf(row(30))
        val gap = PriceRepository.mergePrices(listOf(row(-15)), future, now)
        assertEquals(-1, CurrentPriceResolver.findCurrentIndex(gap, now))
    }

    @Test fun requestRecoveryOnlyForMissingOrExpiringCoverage() {
        assertTrue(needsWidgetPrices(emptyList(), now))
        assertTrue(needsWidgetPrices(listOf(row(15)), now))
        assertTrue(needsWidgetPrices(listOf(row(0)), now))
        assertTrue(needsWidgetPrices(listOf(row(0), row(30)), now))
        assertFalse(needsWidgetPrices(listOf(row(0), row(15), row(30)), now))
        assertFalse(needsWidgetPrices(listOf(row(0, 60)), now))
    }
}
