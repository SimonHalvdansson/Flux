package io.github.simonhalvdansson.flux;

import android.app.Application;
import android.content.SharedPreferences;
import android.net.ConnectivityManager;
import android.net.NetworkCapabilities;
import android.util.LruCache;

import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.MutableLiveData;

import org.json.JSONException;
import org.json.JSONObject;

import java.util.Collections;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

import okhttp3.Call;

/** Loads a draft market without changing the dashboard or widget price cache. */
public final class WelcomePriceModel extends AndroidViewModel {
    final MutableLiveData<List<PriceFetcher.PriceEntry>> intervals = new MutableLiveData<>();
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final LruCache<String, JSONObject> documents = new LruCache<>(3);
    private volatile String selectedCountry;
    private String selectedArea;
    private volatile int revision;
    private volatile Call activeCall;
    private String previousCache;
    private String previewCache;

    public WelcomePriceModel(@NonNull Application application) {
        super(application);
    }

    void select(String country, String area) {
        if (country.equals(selectedCountry) && area.equals(selectedArea)) {
            List<PriceFetcher.PriceEntry> current = intervals.getValue();
            if (current == null || CurrentPriceResolver.findCurrentEntry(current) != null) return;
        }
        int request = ++revision;
        boolean changedCountry = !country.equals(selectedCountry);
        selectedCountry = country;
        selectedArea = area;
        Call oldCall = activeCall;
        if (changedCountry && oldCall != null) oldCall.cancel();
        previousCache = null;
        previewCache = null;
        intervals.setValue(null);
        worker.execute(() -> load(request, country, area));
    }

    private void load(int request, String country, String area) {
        if (request != revision) return;
        SharedPreferences prefs = PriceRepository.getPreferences(getApplication());
        String savedJson = null;
        List<PriceFetcher.PriceEntry> fallback = Collections.emptyList();
        if (country.equals(PriceRepository.getStoredCountryCode(prefs))
                && area.equals(PriceRepository.getSelectedArea(prefs, country))) {
            savedJson = prefs.getString(PriceRepository.KEY_JSON_DATA, null);
            List<PriceFetcher.PriceEntry> saved =
                    PriceFetcher.parseCombinedJson(savedJson);
            if (CurrentPriceResolver.findCurrentEntry(saved) != null) {
                publish(request, saved, savedJson);
                return;
            }
            fallback = saved;
        }
        JSONObject document = documents.get(country);
        if (document != null) {
            List<PriceFetcher.PriceEntry> saved = parse(document, country, area);
            if (CurrentPriceResolver.findCurrentEntry(saved) != null) {
                publish(request, saved, savedJson);
                return;
            }
            if (!saved.isEmpty()) fallback = saved;
        }
        ConnectivityManager network = getApplication().getSystemService(ConnectivityManager.class);
        NetworkCapabilities capabilities = network.getNetworkCapabilities(network.getActiveNetwork());
        if (capabilities == null || !capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)) {
            publish(request, fallback, savedJson);
            return;
        }
        try {
            Call call = PriceFetcher.newCountryRequest(country);
            activeCall = call;
            if (!country.equals(selectedCountry)) return;
            JSONObject fetched = new JSONObject(PriceFetcher.fetchCountryDocument(call));
            documents.put(country, fetched);
            if (revision == request) {
                List<PriceFetcher.PriceEntry> prices = parse(fetched, country, area);
                publish(request, prices.isEmpty() ? fallback : prices, savedJson);
            }
        } catch (Exception unavailable) {
            publish(request, fallback, savedJson);
        } finally {
            activeCall = null;
        }
    }

    private List<PriceFetcher.PriceEntry> parse(JSONObject document, String country, String area) {
        return PriceFetcher.parseMirrorResponse(document, RegionConfig.getZoneId(country), area, false).entries;
    }

    private void publish(int request, List<PriceFetcher.PriceEntry> prices, String savedJson) {
        if (revision != request) return;
        String encoded = null;
        try {
            encoded = PriceRepository.preparePreviewCache(savedJson, prices);
        } catch (JSONException ignored) {
            // The preview can still be displayed when a feed contains an uncacheable value.
        }
        String seed = encoded;
        getApplication().getMainExecutor().execute(() -> {
            if (request != revision) return;
            previousCache = savedJson;
            previewCache = seed;
            intervals.setValue(prices);
        });
    }

    void confirm(String country, String area) {
        boolean matches = country.equals(selectedCountry) && area.equals(selectedArea)
                && CurrentPriceResolver.findCurrentEntry(intervals.getValue()) != null;
        PriceRepository.confirmMarket(PriceRepository.getPreferences(getApplication()), country, area,
                previousCache, matches ? previewCache : null);
        WidgetPresenceUtils.runUpdateAsync(getApplication(), WidgetPresenceUtils::updateAllWidgets);
    }

    @Override
    protected void onCleared() {
        revision++;
        selectedCountry = null;
        Call call = activeCall;
        if (call != null) call.cancel();
        worker.shutdownNow();
    }
}
