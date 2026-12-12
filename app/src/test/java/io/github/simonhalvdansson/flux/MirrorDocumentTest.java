package io.github.simonhalvdansson.flux;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import org.junit.Test;

import java.io.IOException;
import java.time.Duration;
import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertThrows;
import static org.junit.Assert.assertTrue;

public class MirrorDocumentTest {
    private static final String LEGACY = "{\"country_code\":\"NO\",\"prices\":[]}";
    private static final ZoneId OSLO = ZoneId.of("Europe/Oslo");

    @Test
    public void readsOnlyCompactAndPreservesNegativePricesFxAndGaps() throws Exception {
        String raw = feed("NOK", "{\"base\":\"EUR\",\"quote\":\"NOK\",\"rate\":10.5}",
                "[[1800,900,[-12.5,0]],[5400,3600,[51.23],[0.538]]]");
        List<String> requests = new ArrayList<>();
        MirrorDocument loaded = MirrorDocument.load("NO", path -> {
            requests.add(path);
            return raw;
        }, () -> false);

        assertEquals(List.of("data-v2"), requests);
        assertEquals(raw, loaded.raw);
        JSONArray prices = prices(loaded);
        assertEquals(3, prices.length());
        assertEquals(-0.0125, prices.getJSONObject(0).getDouble("price_per_kwh_eur"), 0);
        assertEquals(-0.0125 * 10.5, prices.getJSONObject(0).getDouble("price_per_kwh"), 0);
        assertEquals("1970-01-01T01:00:00Z", prices.getJSONObject(1).getString("end_utc"));
        assertEquals("1970-01-01T01:30:00Z", prices.getJSONObject(2).getString("start_utc"));
        assertEquals("1970-01-01T02:30:00Z", prices.getJSONObject(2).getString("end_utc"));
        assertEquals(0.538, prices.getJSONObject(2).getDouble("price_per_kwh"), 0);
    }

    @Test
    public void storesUtcAcrossTheRepeatedOsloHour() throws Exception {
        long start = OffsetDateTime.parse("2026-10-25T02:45:00+02:00").toEpochSecond();
        String raw = feed("EUR", "null", "[[" + start + ",900,[14,15]]]");
        JSONArray prices = prices(MirrorDocument.parseCached(raw, "NO"));
        OffsetDateTime first = local(prices.getJSONObject(0), "start_utc");
        OffsetDateTime second = local(prices.getJSONObject(1), "start_utc");
        assertEquals(OffsetDateTime.parse("2026-10-25T02:45:00+02:00"), first);
        assertEquals(OffsetDateTime.parse("2026-10-25T02:00:00+01:00"), second);
        assertEquals(Duration.ofMinutes(15), Duration.between(first, second));
        assertEquals(0.015, prices.getJSONObject(1).getDouble("price_per_kwh"), 0);
    }

    @Test
    public void retainsLastGoodRowsWithErrorAndUsesNoLegacyCallForEmptyAreas() throws Exception {
        String raw = """
                {"version":2,"country_code":"NO","currency":"EUR","areas":[
                  {"area_code":"NO1","error":"timed out","retained_dates":["2026-12-12"],
                   "runs":[[0,900,[32]]]},
                  {"area_code":"NO3","runs":[]}
                ]}
                """;
        List<String> requests = new ArrayList<>();
        MirrorDocument result = MirrorDocument.load("NO", path -> {
            requests.add(path);
            return raw;
        }, () -> false);
        assertEquals(List.of("data-v2"), requests);
        JSONArray areas = result.prices.getJSONArray("areas");
        assertEquals(2, areas.length());
        assertEquals(1, prices(result).length());
        assertEquals("timed out", areas.getJSONObject(0).getString("error"));
        assertEquals("NO3", areas.getJSONObject(1).getString("area_code"));
        assertEquals(0, areas.getJSONObject(1).getJSONArray("prices").length());
    }

    @Test
    public void readsExplicitLocalPricesWhenExchangeRateIsMissing() throws Exception {
        String raw = feed("NOK", "null", "[[0,900,[42.5],[0.45]]]");
        assertEquals(0.45, prices(MirrorDocument.parseCached(raw, "NO"))
                .getJSONObject(0).getDouble("price_per_kwh"), 0);
    }

    @Test
    public void fallsBackFromHttpOrMalformedCompactResponses() throws Exception {
        for (String malformed : new String[]{null, "invalid json", LEGACY,
                feed("NOK", "null", "[[0,900,[12]]]"),
                feed("EUR", "null", "[[0,900,[12]],[1,900,[21]]]"),
                feed("EUR", "null", "[[0,0,[12]]]"),
                feed("EUR", "null", "[[0,900,[12],[4,5]]]"),
                feed("EUR", "null", "[[0,900,[\"not numeric\"]]]"),
                feed("EUR", "null", "[[0,900,[12]]]").replace("\"NO\"", "\"SE\"")}) {
            List<String> requests = new ArrayList<>();
            MirrorDocument result = MirrorDocument.load("NO", path -> {
                requests.add(path);
                if (path.equals("data")) return LEGACY;
                if (malformed == null) throw new IOException("HTTP 404");
                return malformed;
            }, () -> false);
            assertEquals(List.of("data-v2", "data"), requests);
            assertEquals(LEGACY, result.raw);
        }
    }

    @Test
    public void cancelledPreviewNeverStartsLegacyRequest() {
        AtomicBoolean cancelled = new AtomicBoolean(false);
        List<String> requests = new ArrayList<>();
        assertThrows(IOException.class, () -> MirrorDocument.load("NO", path -> {
            requests.add(path);
            cancelled.set(true);
            throw new IOException("Cancelled");
        }, cancelled::get));
        assertEquals(List.of("data-v2"), requests);
    }

    @Test
    public void legacyAtlasCacheRemainsReadable() throws Exception {
        MirrorDocument doc = MirrorDocument.parseCached(LEGACY, "NO");
        assertEquals(LEGACY, doc.raw);
        assertTrue(doc.prices.has("prices"));
        assertFalse(doc.prices.has("areas"));
    }

    private static JSONArray prices(MirrorDocument doc) throws JSONException {
        return doc.prices.getJSONArray("areas").getJSONObject(0).getJSONArray("prices");
    }

    private static OffsetDateTime local(JSONObject obj, String key) throws JSONException {
        return OffsetDateTime.parse(obj.getString(key)).atZoneSameInstant(OSLO).toOffsetDateTime();
    }

    private static String feed(String currency, String rate, String runs) {
        return "{\"version\":2,\"country_code\":\"NO\",\"currency\":\"" + currency
                + "\",\"exchange_rate\":" + rate + ",\"areas\":[{\"area_code\":\"NO1\",\"runs\":" + runs + "}]}";
    }
}
