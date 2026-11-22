package io.github.simonhalvdansson.flux;

import org.junit.Test;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

public class CheapestWindowResolverTest {
    private static final Instant MORNING = Instant.parse("2026-11-22T08:00:00Z");

    @Test public void weightsActualTimeForMixedDurationsAndNegativePrices() {
        List<PriceFetcher.PriceEntry> entries = List.of(
                interval(0, 45, 1.0), interval(45, 60, -2.0), interval(60, 120, 0.6));
        CheapestWindowResolver.Window best = CheapestWindowResolver.find(entries, MORNING, 1);
        assertEquals(MORNING.plusSeconds(45 * 60), best.start);
        assertEquals(-0.05, best.averagePrice, 1e-10);
    }

    @Test public void ignoresPastStartsAndBreaksTiesAtEarliestQuarter() {
        List<PriceFetcher.PriceEntry> entries = List.of(interval(-60, 0, -8), interval(0, 180, 2));
        CheapestWindowResolver.Window best = CheapestWindowResolver.find(entries, MORNING.plusNanos(1), 2);
        assertEquals(MORNING.plusSeconds(15 * 60), best.start);
        assertEquals(MORNING.plusSeconds(135 * 60), best.end);
    }

    @Test public void permitsStartAtTheExactBoundaryAndEndAtLastPublishedPrice() {
        CheapestWindowResolver.Window best = CheapestWindowResolver.find(
                List.of(interval(0, 120, 3)), MORNING, 2);
        assertEquals(MORNING, best.start);
        assertEquals(MORNING.plusSeconds(7200), best.end);
    }

    @Test public void cannotBridgeGapsOrMissingPrices() {
        assertNull(CheapestWindowResolver.find(List.of(interval(0, 45, -5),
                interval(60, 90, -5)), MORNING, 1));
        assertNull(CheapestWindowResolver.find(List.of(interval(0, 45, -5),
                interval(45, 60, Double.NaN), interval(60, 90, -5)), MORNING, 1));
    }

    @Test public void canStartAfterAGap() {
        CheapestWindowResolver.Window best = CheapestWindowResolver.find(
                List.of(interval(0, 45, -5), interval(60, 120, 2)), MORNING, 1);
        assertEquals(MORNING.plusSeconds(3600), best.start);
    }

    @Test public void repeatedAndSkippedLocalHoursUseElapsedTime() {
        for (String[] change : List.of(
                new String[]{"2026-10-25T02:00:00+02:00", "2026-10-25T02:00:00+01:00", "2026-10-25T03:00:00+01:00"},
                new String[]{"2026-03-29T01:00:00+01:00", "2026-03-29T03:00:00+02:00", "2026-03-29T04:00:00+02:00"})) {
            PriceFetcher.PriceEntry first = entry(OffsetDateTime.parse(change[0]), OffsetDateTime.parse(change[1]), 1);
            PriceFetcher.PriceEntry second = entry(OffsetDateTime.parse(change[1]), OffsetDateTime.parse(change[2]), 3);
            CheapestWindowResolver.Window best = CheapestWindowResolver.find(
                    List.of(first, second), first.startTime.toInstant(), 2);
            assertEquals(second.endTime.toInstant(), best.end);
            assertEquals(2, best.averagePrice, 1e-10);
        }
    }

    private static PriceFetcher.PriceEntry interval(long startMinutes, long endMinutes, double price) {
        OffsetDateTime base = OffsetDateTime.parse(MORNING.toString());
        return entry(base.plusMinutes(startMinutes), base.plusMinutes(endMinutes), price);
    }

    private static PriceFetcher.PriceEntry entry(OffsetDateTime start, OffsetDateTime end, double price) {
        PriceFetcher.PriceEntry entry = new PriceFetcher.PriceEntry();
        entry.startTime = start;
        entry.endTime = end;
        entry.pricePerKwh = price;
        return entry;
    }
}
