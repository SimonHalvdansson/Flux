package io.github.simonhalvdansson.flux;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class AveragePriceSummaryResolverTest {
    private static final ZoneId HELSINKI = ZoneId.of("Europe/Helsinki");
    private static final LocalDate DECEMBER_7 = LocalDate.of(2026, 12, 7);

    @Test
    public void midnightHourIsPartialNotAFullDay() {
        List<PriceFetcher.PriceEntry> entries = intervals(DECEMBER_7, 15).subList(0, 4);
        AveragePriceSummaryResolver.DaySummary day = resolve(DECEMBER_7, entries);

        assertEquals(4, day.entries.size());
        assertTrue(day.summary.hasData());
        assertFalse(day.complete);
    }

    @Test
    public void emptyAndPartialDaysAreDistinguishable() {
        AveragePriceSummaryResolver.DaySummary day = resolve(DECEMBER_7, Collections.emptyList());

        assertFalse(day.summary.hasData());
        assertFalse(day.complete);
    }

    @Test
    public void completeHourlyDayCanBeUnsorted() {
        List<PriceFetcher.PriceEntry> entries = intervals(DECEMBER_7, 60);
        Collections.reverse(entries);
        AveragePriceSummaryResolver.DaySummary day = resolve(DECEMBER_7, entries);

        assertEquals(24, day.entries.size());
        assertTrue(day.complete);
        assertEquals(0.10, day.summary.average(), 1e-9);
    }

    @Test
    public void duplicateTimeCannotHideAnInteriorGap() {
        List<PriceFetcher.PriceEntry> entries = intervals(DECEMBER_7, 15);
        entries.remove(42);
        entries.add(entries.get(0));

        assertEquals(96, entries.size());
        assertFalse(resolve(DECEMBER_7, entries).complete);
    }

    @Test
    public void aNonFinitePriceDoesNotFillAGap() {
        List<PriceFetcher.PriceEntry> entries = intervals(DECEMBER_7, 15);
        entries.get(42).pricePerKwh = Double.NaN;

        assertFalse(resolve(DECEMBER_7, entries).complete);
    }

    @Test
    public void springTransitionCompletesAfterTwentyThreeHours() {
        LocalDate date = LocalDate.of(2026, 3, 29);
        List<PriceFetcher.PriceEntry> entries = intervals(date, 15);

        assertEquals(92, entries.size());
        assertTrue(resolve(date, entries).complete);
    }

    @Test
    public void autumnTransitionNeedsBothCopiesOfTheRepeatedHour() {
        LocalDate date = LocalDate.of(2026, 10, 25);
        List<PriceFetcher.PriceEntry> entries = intervals(date, 60);

        assertEquals(25, entries.size());
        assertTrue(resolve(date, entries).complete);

        entries.remove(4);
        assertFalse(resolve(date, entries).complete);
    }

    private static AveragePriceSummaryResolver.DaySummary resolve(
            LocalDate date, List<PriceFetcher.PriceEntry> entries) {
        return AveragePriceSummaryResolver.resolveDay(entries, "FI",
                AveragePriceSummaryResolver.DAY_TOMORROW, date, HELSINKI);
    }

    private static List<PriceFetcher.PriceEntry> intervals(LocalDate date, int minutes) {
        List<PriceFetcher.PriceEntry> entries = new ArrayList<>();
        Instant end = date.plusDays(1).atStartOfDay(HELSINKI).toInstant();
        for (Instant start = date.atStartOfDay(HELSINKI).toInstant();
             start.isBefore(end); start = start.plus(minutes, ChronoUnit.MINUTES)) {
            PriceFetcher.PriceEntry entry = new PriceFetcher.PriceEntry();
            entry.startTime = start.atZone(HELSINKI).toOffsetDateTime();
            entry.endTime = start.plus(minutes, ChronoUnit.MINUTES)
                    .atZone(HELSINKI).toOffsetDateTime();
            entry.pricePerKwh = 0.10;
            entries.add(entry);
        }
        return entries;
    }
}
