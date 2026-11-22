package io.github.simonhalvdansson.flux;

import org.junit.Test;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class CurrentPriceResolverTest {
    private static final Instant NOW = Instant.parse("2026-10-25T01:15:00Z");

    @Test
    public void resolvesByInstantAcrossRepeatedHour() {
        List<PriceFetcher.PriceEntry> prices = List.of(
                interval("2026-10-25T02:15:00+02:00", "2026-10-25T02:30:00+02:00"),
                interval("2026-10-25T02:15:00+01:00", "2026-10-25T02:30:00+01:00"));
        assertEquals(1, CurrentPriceResolver.findCurrentIndex(prices, NOW));
    }

    @Test
    public void gapCanHaveUpcomingPricesWithoutACurrentPrice() {
        List<PriceFetcher.PriceEntry> prices = List.of(
                interval("2026-10-25T01:00:00Z", "2026-10-25T01:15:00Z"),
                interval("2026-10-25T01:30:00Z", "2026-10-25T01:45:00Z"));
        assertEquals(-1, CurrentPriceResolver.findCurrentIndex(prices, NOW));
        assertTrue(PriceRepository.hasUpcomingPrices(prices, NOW));
    }

    @Test
    public void emptyOrExpiredResponseDoesNotQualifyToReplaceCache() {
        List<PriceFetcher.PriceEntry> prices = List.of(
                interval("2026-10-25T01:00:00Z", "2026-10-25T01:15:00Z"));
        assertEquals(-1, CurrentPriceResolver.findCurrentIndex(prices, NOW));
        assertFalse(PriceRepository.hasUpcomingPrices(prices, NOW));
        assertFalse(PriceRepository.hasUpcomingPrices(List.of(), NOW));
    }

    private static PriceFetcher.PriceEntry interval(String start, String end) {
        PriceFetcher.PriceEntry entry = new PriceFetcher.PriceEntry();
        entry.startTime = OffsetDateTime.parse(start);
        entry.endTime = OffsetDateTime.parse(end);
        return entry;
    }
}
