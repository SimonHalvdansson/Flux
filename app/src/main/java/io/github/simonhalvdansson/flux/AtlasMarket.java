package io.github.simonhalvdansson.flux;

import org.json.JSONException;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** Holds the published intervals in a common wholesale unit, independently from household fees. */
final class AtlasMarket {
    static final class Rate {
        final long start, end;
        final double eurosPerMwh;

        Rate(long start, long end, double eurosPerMwh) {
            this.start = start;
            this.end = end;
            this.eurosPerMwh = eurosPerMwh;
        }
    }

    static final class Quote {
        final double[] zones;
        final int published;
        final double mean;

        Quote(double[] zones) {
            this.zones = zones;
            double sum = 0;
            int count = 0;
            for (double value : zones) {
                if (Double.isFinite(value)) {
                    sum += value;
                    count++;
                }
            }
            published = count;
            mean = count == 0 ? Double.NaN : sum / count;
        }
    }

    private final List<List<Rate>> zones;
    final long first, end;

    AtlasMarket(List<List<Rate>> zones) {
        this.zones = zones;
        long earliest = Long.MAX_VALUE;
        long latest = Long.MIN_VALUE;
        for (List<Rate> rates : zones) {
            if (!rates.isEmpty()) {
                earliest = Math.min(earliest, rates.get(0).start);
                latest = Math.max(latest, rates.get(rates.size() - 1).end);
            }
        }
        first = earliest;
        end = latest;
    }

    static AtlasMarket parse(String payload, RegionConfig.Country market) throws JSONException {
        return parse(MirrorDocument.parseCached(payload, market.getCode()), market);
    }

    static AtlasMarket parse(MirrorDocument payload, RegionConfig.Country market) throws JSONException {
        JSONObject document = payload.prices;
        String code = document.optString("country_code", market.getCode());
        if (!market.getCode().equals(code)) throw new JSONException("Unexpected market " + code);
        if (market.hasMultipleAreas() && document.optJSONArray("areas") == null && document.isNull("area_code")) {
            throw new JSONException("Missing bidding zone for " + code);
        }
        List<List<Rate>> zones = new ArrayList<>();
        for (RegionConfig.Area area : market.getAreas()) {
            List<Rate> rates = new ArrayList<>();
            PriceFetcher.MirrorParseResult result = PriceFetcher.parseMirrorResponse(
                    document, market.getZoneId(), area.getCode(), true);
            for (PriceFetcher.PriceEntry entry : result.entries) {
                double euros = entry.pricePerKwhEur;
                if (!Double.isFinite(euros)) {
                    if ("EUR".equals(entry.currency)) euros = entry.pricePerKwh;
                    else if (entry.exchangeRatePerEur > 0) euros = entry.pricePerKwh / entry.exchangeRatePerEur;
                }
                if (Double.isFinite(euros)) {
                    rates.add(new Rate(entry.startTime.toEpochSecond(), entry.endTime.toEpochSecond(), euros * 1000));
                }
            }
            zones.add(rates);
        }
        return new AtlasMarket(zones);
    }

    Quote at(long epochSecond) {
        double[] values = new double[zones.size()];
        Arrays.fill(values, Double.NaN);
        for (int i = 0; i < zones.size(); i++) {
            for (Rate rate : zones.get(i)) {
                if (rate.start > epochSecond) break;
                if (epochSecond < rate.end) {
                    values[i] = rate.eurosPerMwh;
                    break;
                }
            }
        }
        return new Quote(values);
    }
}
