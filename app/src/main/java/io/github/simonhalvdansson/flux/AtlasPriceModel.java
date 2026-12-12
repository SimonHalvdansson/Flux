package io.github.simonhalvdansson.flux;

import android.app.Application;
import android.net.ConnectivityManager;
import android.net.NetworkCapabilities;
import android.os.Handler;
import android.os.Looper;
import android.util.AtomicFile;
import android.util.Log;

import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.MutableLiveData;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/** Country files contain every bidding zone. Fetch each file once and browse its intervals locally. */
public final class AtlasPriceModel extends AndroidViewModel {
    private static final long FRESH_MS = TimeUnit.HOURS.toMillis(1);
    private static final Object CACHE_LOCK = new Object();
    private final ExecutorService workers = Executors.newFixedThreadPool(4);
    private final Handler main = new Handler(Looper.getMainLooper());
    private final File cacheDir;
    final MutableLiveData<Integer> revisions = new MutableLiveData<>(0);
    final Map<String, AtlasMarket> markets = new HashMap<>();
    private final Runnable notifyViews = () -> revisions.setValue(revisions.getValue() + 1);
    private int pending;
    int failed;
    private long refreshedAt;
    private boolean needsConnection;
    private boolean retryWhenIdle;
    private volatile boolean closed;

    public AtlasPriceModel(@NonNull Application application) {
        super(application);
        cacheDir = application.getCacheDir();
        refresh();
    }

    boolean loading() { return pending > 0; }

    void refresh() {
        long now = System.currentTimeMillis();
        long retryAfter = failed > 0 ? TimeUnit.MINUTES.toMillis(5) : FRESH_MS;
        if (loading() || now - refreshedAt < retryAfter) return;
        ConnectivityManager network = getApplication().getSystemService(ConnectivityManager.class);
        NetworkCapabilities capabilities = network.getNetworkCapabilities(network.getActiveNetwork());
        boolean online = capabilities != null && capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET);
        needsConnection = !online;
        List<RegionConfig.Country> countries = RegionConfig.getCountries();
        pending = countries.size();
        failed = 0;
        refreshedAt = now;
        notifySoon();
        for (RegionConfig.Country country : countries) {
            workers.execute(() -> readCache(country, online));
        }
    }

    void connectionChanged(boolean online) {
        if (!online) {
            needsConnection = true;
            retryWhenIdle = false;
        } else if (needsConnection || failed > 0) {
            if (loading()) {
                retryWhenIdle = true;
            } else {
                refreshedAt = 0;
                refresh();
            }
        }
    }

    private void readCache(RegionConfig.Country country, boolean online) {
        long now = System.currentTimeMillis();
        AtomicFile file = new AtomicFile(new File(cacheDir, "atlas-" + country.getCode() + ".json"));
        AtlasMarket cached = null;
        if (file.getBaseFile().exists()) {
            try {
                byte[] bytes;
                synchronized (CACHE_LOCK) { bytes = file.readFully(); }
                cached = AtlasMarket.parse(new String(bytes, StandardCharsets.UTF_8), country);
            } catch (Exception e) {
                Log.w("FluxAtlas", "Unable to read saved market " + country.getCode(), e);
            }
        }
        boolean fresh = cached != null && now - file.getBaseFile().lastModified() < FRESH_MS
                && cached.at(now / 1000).published > 0;
        publish(country.getCode(), cached, fresh || !online, !online && !fresh);
        if (fresh || !online) return;
        // Queue HTTP behind the disk reads so a slow connection never delays saved prices.
        long cachedEnd = cached == null ? Long.MIN_VALUE : cached.end;
        main.post(() -> {
            if (!closed) workers.execute(() -> download(country, file, cachedEnd));
        });
    }

    private void download(RegionConfig.Country country, AtomicFile file, long cachedEnd) {
        try {
            if (closed) return;
            MirrorDocument json = PriceFetcher.fetchCountryDocument(country.getCode());
            AtlasMarket fetched = AtlasMarket.parse(json, country);
            if (fetched.first >= fetched.end || (fetched.end < cachedEnd
                    && fetched.end <= System.currentTimeMillis() / 1000)) throw new IOException("No usable market intervals");
            if (closed) return;
            try {
                synchronized (CACHE_LOCK) { write(file, json.raw); }
            } catch (IOException e) {
                Log.w("FluxAtlas", "Unable to cache " + country.getCode(), e);
            }
            publish(country.getCode(), fetched, true, false);
        } catch (Exception e) {
            Log.w("FluxAtlas", "Price request failed for " + country.getCode(), e);
            publish(country.getCode(), null, true, true);
        }
    }

    private static void write(AtomicFile file, String json) throws IOException {
        FileOutputStream stream = file.startWrite();
        try {
            stream.write(json.getBytes(StandardCharsets.UTF_8));
            file.finishWrite(stream);
        } catch (IOException e) {
            file.failWrite(stream);
            throw e;
        }
    }

    private void publish(String code, AtlasMarket data, boolean finished, boolean error) {
        main.post(() -> {
            if (closed) return;
            if (data != null) markets.put(code, data);
            if (finished) pending--;
            if (error) failed++;
            notifySoon();
            if (pending == 0 && retryWhenIdle) {
                retryWhenIdle = false;
                connectionChanged(true);
            }
        });
    }

    private void notifySoon() {
        if (!main.hasCallbacks(notifyViews)) main.postDelayed(notifyViews, 120);
    }

    @Override
    protected void onCleared() {
        closed = true;
        workers.shutdownNow();
        main.removeCallbacksAndMessages(null);
    }
}
