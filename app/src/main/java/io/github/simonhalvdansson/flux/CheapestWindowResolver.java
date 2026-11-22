package io.github.simonhalvdansson.flux;

import java.time.Instant;
import java.util.List;

/** Finds a continuous run starting on a quarter hour in the published, adjusted prices. */
final class CheapestWindowResolver {
    private static final long QUARTER_SECONDS = 15 * 60;

    static final class Window {
        final Instant start;
        final Instant end;
        final double averagePrice;

        Window(long start, long end, double averagePrice) {
            this.start = Instant.ofEpochSecond(start);
            this.end = Instant.ofEpochSecond(end);
            this.averagePrice = averagePrice;
        }
    }

    private CheapestWindowResolver() {}

    /** Entries are ordered by start time, as returned by CurrentPriceResolver. */
    static Window find(List<PriceFetcher.PriceEntry> entries, Instant now, int hours) {
        if (hours <= 0 || entries == null || entries.isEmpty()) return null;
        long seconds = hours * 3600L;
        long earliestStart = now.getEpochSecond() + (now.getNano() == 0 ? 0 : 1);
        Window best = null;
        for (int i = 0; i < entries.size(); i++) {
            PriceFetcher.PriceEntry entry = entries.get(i);
            if (!isUsable(entry)) continue;
            long entryEnd = entry.endTime.toEpochSecond();
            long first = Math.max(earliestStart, entry.startTime.toEpochSecond());
            first += Math.floorMod(-first, QUARTER_SECONDS);
            // Hourly source data still permits an appliance to start on a quarter hour.
            for (long start = first; start < entryEnd; start += QUARTER_SECONDS) {
                double average = averageOver(entries, i, start, start + seconds);
                // A numerical tie should leave the earlier recommendation in place.
                if (Double.isFinite(average) && (best == null || average < best.averagePrice - 1e-10)) {
                    best = new Window(start, start + seconds, average);
                }
            }
        }
        return best;
    }

    private static double averageOver(List<PriceFetcher.PriceEntry> entries, int firstIndex,
                                      long start, long end) {
        long coveredUntil = start;
        double weightedPrice = 0;
        for (int i = firstIndex; i < entries.size(); i++) {
            PriceFetcher.PriceEntry entry = entries.get(i);
            if (!isUsable(entry) || (i > firstIndex && entry.startTime.toEpochSecond() != coveredUntil)) {
                break;
            }
            long next = Math.min(end, entry.endTime.toEpochSecond());
            weightedPrice += entry.pricePerKwh * (next - coveredUntil);
            if (next == end) return weightedPrice / (end - start);
            coveredUntil = next;
        }
        return Double.NaN;
    }

    static boolean isUsable(PriceFetcher.PriceEntry entry) {
        return entry != null && entry.startTime != null && entry.endTime != null
                && entry.endTime.isAfter(entry.startTime) && Double.isFinite(entry.pricePerKwh);
    }
}
