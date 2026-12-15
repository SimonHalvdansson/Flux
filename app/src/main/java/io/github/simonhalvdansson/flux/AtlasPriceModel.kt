package io.github.simonhalvdansson.flux

import android.app.Application
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Handler
import android.os.Looper
import android.util.AtomicFile
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.MutableLiveData
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.nio.charset.StandardCharsets
import java.util.HashMap
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

/**
 * Country files contain every bidding zone. Fetch each file once and browse its intervals locally.
 */
class AtlasPriceModel : AndroidViewModel {
    private val workers: ExecutorService = Executors.newFixedThreadPool(4)
    private val main: Handler = Handler(Looper.getMainLooper())
    private val cacheDir: File
    @JvmField val revisions: MutableLiveData<Int> = MutableLiveData(0)
    @JvmField val markets: MutableMap<String, AtlasMarket> = HashMap()
    private val notifyViews: Runnable = { revisions.setValue((revisions.value ?: 0) + 1) }
    private var pending: Int = 0
    @JvmField var failed: Int = 0
    private var refreshedAt: Long = 0L
    private var needsConnection: Boolean = false
    private var retryWhenIdle: Boolean = false
    @Volatile private var closed: Boolean = false

    constructor(application: Application) : super(application) {

        cacheDir = application.getCacheDir()
        refresh()
    }

    fun loading(): Boolean {
        return pending > 0
    }

    fun refresh() {
        val now: Long = System.currentTimeMillis()
        val retryAfter: Long = (if (failed > 0) TimeUnit.MINUTES.toMillis(5) else FRESH_MS)
        if (loading() || now - refreshedAt < retryAfter) return
        val network =
            checkNotNull(
                getApplication<Application>().getSystemService(ConnectivityManager::class.java)
            )
        val capabilities = network.getNetworkCapabilities(network.getActiveNetwork())
        val online: Boolean =
            capabilities != null &&
                capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
        needsConnection = !online
        val countries: List<RegionConfig.Country> = RegionConfig.getCountries()
        pending = countries.size
        failed = 0
        refreshedAt = now
        notifySoon()
        for (country in countries) {
            workers.execute({ readCache(country, online) })
        }
    }

    fun connectionChanged(online: Boolean) {
        if (!online) {
            needsConnection = true
            retryWhenIdle = false
        } else if (needsConnection || failed > 0) {
            if (loading()) {
                retryWhenIdle = true
            } else {
                refreshedAt = 0
                refresh()
            }
        }
    }

    private fun readCache(country: RegionConfig.Country, online: Boolean) {
        val now: Long = System.currentTimeMillis()
        val file = AtomicFile(File(cacheDir, "atlas-" + country.getCode() + ".json"))
        var cached: AtlasMarket? = null
        if (file.getBaseFile().exists()) {
            try {
                var bytes: ByteArray
                synchronized(CACHE_LOCK) { bytes = file.readFully() }
                cached = AtlasMarket.parse(String(bytes, StandardCharsets.UTF_8), country)
            } catch (e: Exception) {
                Log.w("FluxAtlas", "Unable to read saved market " + country.getCode(), e)
            }
        }
        val fresh: Boolean =
            cached != null &&
                now - file.getBaseFile().lastModified() < FRESH_MS &&
                cached.at(now / 1000).published > 0
        publish(country.getCode(), cached, fresh || !online, !online && !fresh)
        if (fresh || !online) return
        // Queue HTTP behind the disk reads so a slow connection never delays saved prices.
        val cachedEnd: Long = (if (cached == null) Long.MIN_VALUE else cached.end)
        main.post({
            if (!closed) workers.execute({ download(country, file, cachedEnd) })
        })
    }

    private fun download(country: RegionConfig.Country, file: AtomicFile, cachedEnd: Long) {
        try {
            if (closed) return
            val json: MirrorDocument = PriceFetcher.fetchCountryDocument(country.getCode())
            val fetched: AtlasMarket = AtlasMarket.parse(json, country)
            if (
                fetched.first >= fetched.end ||
                    (fetched.end < cachedEnd && fetched.end <= System.currentTimeMillis() / 1000)
            )
                throw IOException("No usable market intervals")
            if (closed) return
            try {
                synchronized(CACHE_LOCK) { write(file, json.raw) }
            } catch (e: IOException) {
                Log.w("FluxAtlas", "Unable to cache " + country.getCode(), e)
            }
            publish(country.getCode(), fetched, true, false)
        } catch (e: Exception) {
            Log.w("FluxAtlas", "Price request failed for " + country.getCode(), e)
            publish(country.getCode(), null, true, true)
        }
    }

    private fun publish(code: String, data: AtlasMarket?, finished: Boolean, error: Boolean) {
        main.post({
            if (closed) return@post
            if (data != null) markets.put(code, data)
            if (finished) pending--
            if (error) failed++
            notifySoon()
            if (pending == 0 && retryWhenIdle) {
                retryWhenIdle = false
                connectionChanged(true)
            }
        })
    }

    private fun notifySoon() {
        if (!main.hasCallbacks(notifyViews)) main.postDelayed(notifyViews, 120)
    }

    override fun onCleared() {
        closed = true
        workers.shutdownNow()
        main.removeCallbacksAndMessages(null)
    }

    companion object {
        private val FRESH_MS: Long = TimeUnit.HOURS.toMillis(1)
        private val CACHE_LOCK: Any = Any()

        private @Throws(IOException::class) fun write(file: AtomicFile, json: String) {
            val stream: FileOutputStream = file.startWrite()
            try {
                stream.write(json.toByteArray(StandardCharsets.UTF_8))
                file.finishWrite(stream)
            } catch (e: IOException) {
                file.failWrite(stream)
                throw e
            }
        }
    }
}
