package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.SharedPreferences.Editor;
import android.content.pm.PackageManager;
import android.telephony.TelephonyManager;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.FutureTask;

public final class PriceRepository {

    private static final String TAG = "PriceRepository";
    private static final String FALLBACK_COUNTRY_CODE = "NO";
    private static final Object REFRESH_LOCK = new Object();
    private static FutureTask<Void> currentRefresh;
    private static long locationGeneration;

    public static final String PREFS_NAME = "spot_price_prefs";
    public static final String KEY_JSON_DATA = "combined_json_data";

    private PriceRepository() {
    }

    public static SharedPreferences getPreferences(Context context) {
        return context.getApplicationContext().getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
    }

    public static String getSelectedCountryCode(Context context) {
        return getSelectedCountryCode(context, getPreferences(context));
    }

    static String getStoredCountryCode(SharedPreferences prefs) {
        return normalizeCountryCode(prefs.getString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, null));
    }

    public static String getSelectedCountryCode(Context context, SharedPreferences prefs) {
        String storedCountry = getStoredCountryCode(prefs);
        if (RegionConfig.getCountry(storedCountry) != null) {
            return storedCountry;
        }

        String inferredCountry = inferDefaultCountryCode(context);
        prefs.edit().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, inferredCountry).apply();
        return inferredCountry;
    }

    static boolean changeMarket(Context context, SharedPreferences prefs, String country, String area) {
        synchronized (REFRESH_LOCK) {
            if (country.equals(getStoredCountryCode(prefs)) && area.equals(getSelectedArea(prefs, country))) return false;
            if (prefs.contains(GridFeePreferences.KEY_GRID_FEE)) {
                GridFeePreferences.getSavedGridFee(prefs, getSelectedCountryCode(context, prefs));
            }
            editNewLocation(prefs, country, area).apply();
        }
        WidgetPresenceUtils.runUpdateAsync(context, app -> {
            PriceUpdateScheduler.schedulePriceUpdateJob(app);
            WidgetPresenceUtils.updateAllWidgets(app);
        });
        return true;
    }

    private static Editor editNewLocation(SharedPreferences prefs, String country, String area) {
        locationGeneration++;
        currentRefresh = null;
        Editor editor = prefs.edit()
                .putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, country)
                .putString(PriceUpdateJobService.KEY_SELECTED_AREA, area)
                .remove(KEY_JSON_DATA)
                .putBoolean(PriceUpdateJobService.KEY_API_ERROR, false);
        if (!"NO".equals(country)) editor.putBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false);
        return editor;
    }

    static final String WELCOME_CONFIRMED = "welcome_market_confirmed";

    static void confirmMarket(SharedPreferences prefs, String country, String area,
                              String previousCache, String previewCache) {
        synchronized (REFRESH_LOCK) {
            boolean changed = !country.equals(getStoredCountryCode(prefs)) || !area.equals(getSelectedArea(prefs, country));
            Editor editor = changed ? editNewLocation(prefs, country, area) : prefs.edit()
                    .putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, country)
                    .putString(PriceUpdateJobService.KEY_SELECTED_AREA, area);
            String existing = prefs.getString(KEY_JSON_DATA, null);
            // A refresh that finished after the preview was prepared owns the newer same-market cache.
            if (previewCache != null && (changed || existing == null || existing.equals(previousCache))) {
                editor.putString(KEY_JSON_DATA, previewCache).putBoolean(PriceUpdateJobService.KEY_API_ERROR, false);
            }
            editor.putBoolean(WELCOME_CONFIRMED, true).apply();
        }
    }

    static String preparePreviewCache(String sameMarketCache, List<PriceFetcher.PriceEntry> preview) throws JSONException {
        if (preview.isEmpty()) return null;
        List<PriceFetcher.PriceEntry> existing = PriceFetcher.parseCombinedJson(sameMarketCache);
        if (existing.isEmpty()) return serialize(preview);
        if (CurrentPriceResolver.findCurrentEntry(existing) != null) return sameMarketCache;
        List<PriceFetcher.PriceEntry> combined = new ArrayList<>(existing);
        for (PriceFetcher.PriceEntry interval : preview) {
            if (CurrentPriceResolver.findCurrentIndex(existing, interval.startTime.toInstant()) == -1) {
                combined.add(interval);
            }
        }
        combined.sort(Comparator.comparing(interval -> interval.startTime.toInstant()));
        return serialize(combined);
    }

    public static void refreshCachedPrices(Context context) {
        Context appContext = context.getApplicationContext();
        SharedPreferences prefs = getPreferences(appContext);
        FutureTask<Void> task;
        synchronized (REFRESH_LOCK) {
            if (currentRefresh == null || currentRefresh.isDone()) {
                String country = getSelectedCountryCode(appContext, prefs);
                String area = getSelectedArea(prefs, country);
                long generation = locationGeneration;
                currentRefresh = new FutureTask<>(() -> {
                    fetchAndStore(appContext, prefs, country, area, generation);
                    return null;
                });
            }
            task = currentRefresh;
        }
        // An activity refresh and the periodic job can share the same network call.
        task.run();
        try {
            task.get();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        } catch (ExecutionException e) {
            Log.e(TAG, "Unable to refresh prices", e.getCause());
        }
    }

    static String getSelectedArea(SharedPreferences prefs, String country) {
        String selected = prefs.getString(PriceUpdateJobService.KEY_SELECTED_AREA, null);
        if (RegionConfig.getAreaLabel(country, selected) != null) {
            return selected;
        }
        return RegionConfig.getAreas(country).get(0).getCode();
    }

    private static void fetchAndStore(Context appContext, SharedPreferences prefs, String country,
                                      String area, long generation) {
        PriceFetcher.PriceFetchResult result = PriceFetcher.fetchAvailablePrices(country, area);
        Instant now = Instant.now();
        boolean usable = hasUpcomingPrices(result.entries, now);
        String json = null;
        if (usable) {
            try {
                json = serialize(result.entries);
            } catch (JSONException e) {
                Log.w(TAG, "Unable to store fetched prices", e);
            }
        }
        synchronized (REFRESH_LOCK) {
            if (generation != locationGeneration) {
                return;
            }
            Editor editor = prefs.edit();
            if (json != null) {
                editor.putString(KEY_JSON_DATA, json);
            }
            // A failed or expired response must not erase previously published intervals.
            editor.putBoolean(PriceUpdateJobService.KEY_API_ERROR, result.apiError || json == null).apply();
        }
        WidgetPresenceUtils.updateAllWidgets(appContext);
    }

    static boolean hasUpcomingPrices(List<PriceFetcher.PriceEntry> entries, Instant now) {
        for (PriceFetcher.PriceEntry entry : entries) {
            if (entry.endTime != null && entry.endTime.toInstant().isAfter(now)) {
                return true;
            }
        }
        return false;
    }

    private static String serialize(List<PriceFetcher.PriceEntry> entries) throws JSONException {
        JSONArray combined = new JSONArray();
        for (PriceFetcher.PriceEntry entry : entries) {
            JSONObject obj = new JSONObject();
            obj.put("price_per_kWh", entry.pricePerKwh);
            if (!Double.isNaN(entry.pricePerKwhEur)) {
                obj.put("price_per_kwh_eur", entry.pricePerKwhEur);
            }
            if (!Double.isNaN(entry.exchangeRatePerEur)) {
                obj.put("exchange_rate_per_eur", entry.exchangeRatePerEur);
            }
            if (entry.currency != null && !entry.currency.isEmpty()) {
                obj.put("currency", entry.currency);
            }
            obj.put("time_start", entry.startTime.toString());
            obj.put("time_end", entry.endTime.toString());
            combined.put(obj);
        }
        return combined.toString();
    }

    static String inferDefaultCountryCode(Context context) {
        Context appContext = context.getApplicationContext();
        TelephonyManager telephonyManager = appContext.getSystemService(TelephonyManager.class);
        PackageManager packageManager = appContext.getPackageManager();

        String networkCountry = null;
        if (telephonyManager != null
                && packageManager.hasSystemFeature(PackageManager.FEATURE_TELEPHONY_RADIO_ACCESS)) {
            try {
                networkCountry = telephonyManager.getNetworkCountryIso();
            } catch (UnsupportedOperationException e) {
                Log.w(TAG, "Network country unavailable on this device", e);
            }
        }

        String simCountry = null;
        if (telephonyManager != null
                && packageManager.hasSystemFeature(PackageManager.FEATURE_TELEPHONY_SUBSCRIPTION)) {
            try {
                simCountry = telephonyManager.getSimCountryIso();
            } catch (UnsupportedOperationException e) {
                Log.w(TAG, "SIM country unavailable on this device", e);
            }
        }

        return firstSupportedCountry(
                networkCountry,
                simCountry,
                Locale.getDefault().getCountry(),
                FALLBACK_COUNTRY_CODE
        );
    }

    private static String firstSupportedCountry(String... countryCodes) {
        for (String countryCode : countryCodes) {
            String normalizedCountry = normalizeCountryCode(countryCode);
            if (RegionConfig.getCountry(normalizedCountry) != null) {
                return normalizedCountry;
            }
        }
        return FALLBACK_COUNTRY_CODE;
    }

    private static String normalizeCountryCode(String countryCode) {
        if (countryCode == null) {
            return null;
        }
        String normalized = countryCode.trim().toUpperCase(Locale.US);
        return normalized.isEmpty() ? null : normalized;
    }
}
