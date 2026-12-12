package io.github.simonhalvdansson.flux;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;
import java.time.DateTimeException;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.HashSet;
import java.util.Set;
import java.util.function.BooleanSupplier;

/** Translates each compact country response once, preserving the existing common price parser. */
final class MirrorDocument {
    private static final String COMPACT_DIR = "data-v2";
    private static final String LEGACY_DIR = "data";

    final String raw;
    final JSONObject prices;

    interface Loader {
        String fetch(String directory) throws IOException;
    }

    private MirrorDocument(String raw, JSONObject prices) {
        this.raw = raw;
        this.prices = prices;
    }

    static MirrorDocument load(String country, Loader loader, BooleanSupplier isCancelled) throws IOException {
        if (isCancelled.getAsBoolean()) throw new IOException("Price request cancelled");
        Exception compactFailure;
        try {
            String raw = loader.fetch(COMPACT_DIR);
            return new MirrorDocument(raw, expandCompact(new JSONObject(raw), country));
        } catch (IOException | JSONException failure) {
            compactFailure = failure;
        }

        // An aborted welcome preview must not start another call for its obsolete country.
        if (isCancelled.getAsBoolean()) throw new IOException("Price request cancelled", compactFailure);
        try {
            String raw = loader.fetch(LEGACY_DIR);
            return new MirrorDocument(raw, new JSONObject(raw));
        } catch (IOException | JSONException failure) {
            IOException unavailable = new IOException("No usable price mirror response for " + country, failure);
            unavailable.addSuppressed(compactFailure);
            throw unavailable;
        }
    }

    /** Atlas keeps original wire bytes on disk; installations may already have legacy documents. */
    static MirrorDocument parseCached(String raw, String country) throws JSONException {
        JSONObject document = new JSONObject(raw);
        if (document.optInt("version", 0) == 2) document = expandCompact(document, country);
        return new MirrorDocument(raw, document);
    }

    private static JSONObject expandCompact(JSONObject root, String country) throws JSONException {
        if (wholeNumber(root.get("version")) != 2 || !country.equals(root.get("country_code"))) {
            throw new JSONException("Unsupported compact price feed or incorrect country");
        }
        String currency = nonEmptyString(root.get("currency"));
        if (!currency.matches("[A-Z]{3}")) throw new JSONException("Invalid compact currency");
        JSONObject exchange = root.optJSONObject("exchange_rate");
        Object publishedRate = exchange == null ? null : exchange.opt("rate");
        double rate = "EUR".equals(currency) ? 1 : publishedRate instanceof Number
                ? ((Number) publishedRate).doubleValue() : Double.NaN;

        JSONObject decoded = new JSONObject()
                .put("country_code", country)
                .put("currency", currency)
                .put("exchange_rate", root.opt("exchange_rate"))
                .put("error", root.opt("error"));
        JSONArray areas = root.getJSONArray("areas");
        JSONArray decodedAreas = new JSONArray();
        Set<String> areaCodes = new HashSet<>();
        for (int a = 0; a < areas.length(); a++) {
            JSONObject area = areas.getJSONObject(a);
            String areaCode = nonEmptyString(area.get("area_code"));
            if (!areaCodes.add(areaCode)) {
                throw new JSONException("Duplicate compact area code");
            }
            JSONArray decodedPrices = new JSONArray();
            JSONArray runs = area.getJSONArray("runs");
            long previousEnd = Long.MIN_VALUE;
            for (int r = 0; r < runs.length(); r++) {
                JSONArray run = runs.getJSONArray(r);
                if (run.length() != 3 && run.length() != 4) {
                    throw new JSONException("Invalid compact run");
                }
                long start = wholeNumber(run.get(0));
                long step = wholeNumber(run.get(1));
                JSONArray euros = run.getJSONArray(2);
                JSONArray local = run.length() == 4 ? run.getJSONArray(3) : null;
                if (step <= 0 || start < previousEnd || euros.length() == 0
                        || (local != null && local.length() != euros.length())
                        || (local == null && (!Double.isFinite(rate) || rate <= 0))) {
                    throw new JSONException("Invalid compact intervals or exchange rate");
                }

                for (int i = 0; i < euros.length(); i++) {
                    double priceEur = finiteNumber(euros.get(i)) / 1000.0;
                    double priceLocal = local == null ? priceEur * rate : finiteNumber(local.get(i));
                    try {
                        long end = Math.addExact(start, step);
                        decodedPrices.put(new JSONObject()
                                .put("start_utc", Instant.ofEpochSecond(start).atOffset(ZoneOffset.UTC).toInstant().toString())
                                .put("end_utc", Instant.ofEpochSecond(end).atOffset(ZoneOffset.UTC).toInstant().toString())
                                .put("price_per_kwh", priceLocal)
                                .put("price_per_kwh_eur", priceEur));
                        start = end;
                    } catch (ArithmeticException | DateTimeException failure) {
                        throw new JSONException("Invalid compact interval timestamp");
                    }
                }
                previousEnd = start;
            }
            decodedAreas.put(new JSONObject()
                    .put("area_code", areaCode)
                    .put("error", area.opt("error"))
                    .put("prices", decodedPrices));
        }
        return decoded.put("areas", decodedAreas);
    }

    private static String nonEmptyString(Object value) throws JSONException {
        if (!(value instanceof String) || ((String) value).isBlank()) {
            throw new JSONException("Expected non-empty compact string");
        }
        return (String) value;
    }

    private static double finiteNumber(Object value) throws JSONException {
        if (!(value instanceof Number) || !Double.isFinite(((Number) value).doubleValue())) {
            throw new JSONException("Expected finite compact price number");
        }
        return ((Number) value).doubleValue();
    }

    private static long wholeNumber(Object value) throws JSONException {
        double number = finiteNumber(value);
        if (number != Math.rint(number) || number < -0x1p63 || number >= 0x1p63) {
            throw new JSONException("Expected a compact integer");
        }
        return ((Number) value).longValue();
    }
}
