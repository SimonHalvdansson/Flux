package io.github.simonhalvdansson.flux

import android.app.Application
import android.os.SystemClock
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import io.github.simonhalvdansson.flux.PriceFetcher.PriceEntry
import java.util.concurrent.ConcurrentHashMap
import kotlinx.coroutines.*
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.sync.withPermit

/**
 * One country document covers every bidding zone. Keep the warmed data out of the widget cache
 * until a selection is committed. Never block the selected country on the queue of speculative
 * downloads.
 */
internal object MarketPreviews {
    data class Preview(
        val rows: List<PriceEntry>,
        val json: String?,
        val previousCache: String? = null,
    )

    private data class Country(val expires: Long, val areas: Map<String, Preview>)

    private val cache = ConcurrentHashMap<String, Country>()
    private val locks = ConcurrentHashMap<String, Mutex>()
    private val preloads = Semaphore(3)

    fun cached(market: Market): Preview? =
        cache[market.country]
            ?.takeIf { it.expires > SystemClock.elapsedRealtime() }
            ?.areas
            ?.get(market.zone)
            ?.takeIf { CurrentPriceResolver.findCurrentEntry(it.rows) != null }

    suspend fun warm(country: String) =
        withContext(Dispatchers.IO) {
            locks
                .computeIfAbsent(country) { Mutex() }
                .withLock {
                    if ((cache[country]?.expires ?: 0L) > SystemClock.elapsedRealtime())
                        return@withLock
                    try {
                        val task = currentCoroutineContext()
                        val document =
                            PriceFetcher.fetchCountryDocument(country, {}, { !task.isActive })
                                .prices
                        val zone = RegionConfig.getZoneId(country)
                        val prices =
                            RegionConfig.getAreas(country).associate { area ->
                                task.ensureActive()
                                val rows =
                                    PriceFetcher.parseMirrorResponse(
                                            document,
                                            zone,
                                            area.getCode(),
                                            false,
                                        )
                                        .entries
                                area.getCode() to
                                    Preview(rows, PriceRepository.preparePreviewCache(null, rows))
                            }
                        if (prices.values.any { it.rows.isNotEmpty() })
                            cache[country] =
                                Country(SystemClock.elapsedRealtime() + 10 * 60_000L, prices)
                    } catch (cancel: CancellationException) {
                        throw cancel
                    } catch (_: Exception) {
                        /* A failed preview falls back to the normal fetch or saved prices. */
                    }
                }
        }

    suspend fun preload(first: String) = coroutineScope {
        for (region in RegionConfig.getCountries().sortedBy { it.getCode() != first }) {
            launch { preloads.withPermit { warm(region.getCode()) } }
        }
    }
}

class WelcomePriceModel(application: Application) : AndroidViewModel(application) {
    private var preload: Job? = null

    fun preload(first: String) {
        if (preload == null) preload = viewModelScope.launch { MarketPreviews.preload(first) }
    }

    internal suspend fun read(market: Market): MarketPreviews.Preview =
        withContext(Dispatchers.IO) {
            val prefs = PriceRepository.getPreferences(getApplication())
            val saved =
                if (
                    market.country == PriceRepository.getStoredCountryCode(prefs) &&
                        market.zone == PriceRepository.getSelectedArea(prefs, market.country)
                )
                    prefs.getString(PriceRepository.KEY_JSON_DATA, null)
                else null
            val rows = PriceFetcher.parseCombinedJson(saved)
            if (CurrentPriceResolver.findCurrentEntry(rows) != null)
                return@withContext MarketPreviews.Preview(rows, saved, saved)
            MarketPreviews.warm(market.country)
            val fresh = MarketPreviews.cached(market)?.rows ?: rows
            MarketPreviews.Preview(fresh, PriceRepository.preparePreviewCache(saved, fresh), saved)
        }

    internal fun confirm(market: Market, preview: MarketPreviews.Preview?) {
        val prefs = PriceRepository.getPreferences(getApplication())
        val seed = preview?.takeIf { CurrentPriceResolver.findCurrentEntry(it.rows) != null }?.json
        PriceRepository.confirmMarket(
            prefs,
            market.country,
            market.zone,
            preview?.previousCache,
            seed,
        )
        WidgetPresenceUtils.runUpdateAsync(getApplication(), WidgetPresenceUtils::updateAllWidgets)
    }
}
