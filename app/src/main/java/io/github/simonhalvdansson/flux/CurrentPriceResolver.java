package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.content.SharedPreferences;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public final class CurrentPriceResolver {
    // Dashboard, previews and widgets read the same document. Publish its key and
    // sorted source rows together; each caller still owns its adjusted entries.
    private record ParsedPrices(String json, List<PriceFetcher.PriceEntry> rows) {}
    private static volatile ParsedPrices lastDocument;

    private CurrentPriceResolver() {
    }

    public static List<PriceFetcher.PriceEntry> getAdjustedEntries(Context context, SharedPreferences prefs) {
        String combinedJson = prefs.getString(PriceRepository.KEY_JSON_DATA, null);
        if (combinedJson == null || combinedJson.isEmpty()) {
            return new ArrayList<>();
        }

        String country = PriceRepository.getSelectedCountryCode(context, prefs);
        boolean applyVat = prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true);
        boolean applyStromstotte = "NO".equals(country)
                && prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false);
        double gridFee = PriceDisplayUtils.parseGridFee(
                GridFeePreferences.getSavedGridFee(prefs, country),
                country,
                prefs
        );

        ParsedPrices document = lastDocument;
        if (document == null || !combinedJson.equals(document.json)) {
            List<PriceFetcher.PriceEntry> parsed = PriceFetcher.parseCombinedJson(combinedJson);
            parsed.sort(Comparator.comparing(o -> o.startTime));
            document = new ParsedPrices(combinedJson, parsed);
            lastDocument = document;
        }
        List<PriceFetcher.PriceEntry> entries = new ArrayList<>(document.rows.size());
        for (PriceFetcher.PriceEntry source : document.rows) {
            PriceFetcher.PriceEntry entry = new PriceFetcher.PriceEntry();
            entry.startTime = source.startTime;
            entry.endTime = source.endTime;
            entry.currency = source.currency;
            entry.exchangeRatePerEur = source.exchangeRatePerEur;
            entry.pricePerKwhEur = source.pricePerKwhEur;
            double rawLocalPrice = source.pricePerKwh;
            double adjustedLocalPrice = PriceDisplayUtils.applyPriceAdjustments(
                    rawLocalPrice,
                    country,
                    applyVat,
                    applyStromstotte,
                    gridFee
            );
            entry.pricePerKwh = adjustedLocalPrice;
            if (!Double.isNaN(entry.pricePerKwhEur)) {
                if (!Double.isNaN(entry.exchangeRatePerEur) && entry.exchangeRatePerEur > 0.0) {
                    entry.pricePerKwhEur = adjustedLocalPrice / entry.exchangeRatePerEur;
                } else if (Math.abs(rawLocalPrice) > 1e-9) {
                    entry.pricePerKwhEur = entry.pricePerKwhEur * (adjustedLocalPrice / rawLocalPrice);
                }
            }
            entries.add(entry);
        }
        return entries;
    }

    public static PriceFetcher.PriceEntry findCurrentEntry(List<PriceFetcher.PriceEntry> entries) {
        int currentIndex = findCurrentIndex(entries);
        if (currentIndex < 0) {
            return null;
        }
        return entries.get(currentIndex);
    }

    public static int findCurrentIndex(List<PriceFetcher.PriceEntry> entries) {
        return findCurrentIndex(entries, Instant.now());
    }

    static int findCurrentIndex(List<PriceFetcher.PriceEntry> entries, Instant now) {
        if (entries == null || entries.isEmpty()) {
            return -1;
        }
        for (int i = 0; i < entries.size(); i++) {
            PriceFetcher.PriceEntry entry = entries.get(i);
            if (!now.isBefore(entry.startTime.toInstant()) && now.isBefore(entry.endTime.toInstant())) {
                return i;
            }
        }
        return -1;
    }
}
