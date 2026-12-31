package io.github.simonhalvdansson.flux

import android.content.Context
import android.content.SharedPreferences
import android.content.SharedPreferences.Editor
import android.content.pm.PackageManager
import android.telephony.TelephonyManager
import android.util.Log
import java.time.Instant
import java.util.ArrayList
import java.util.Locale
import java.util.concurrent.ExecutionException
import java.util.concurrent.FutureTask
import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject

object PriceRepository {
    private const val TAG: String = "PriceRepository"
    private const val FALLBACK_COUNTRY_CODE: String = "NO"
    private val REFRESH_LOCK: Any = Any()
    private var currentRefresh: FutureTask<Void>? = null
    private var locationGeneration: Long = 0L
    const val PREFS_NAME: String = "spot_price_prefs"
    const val KEY_JSON_DATA: String = "combined_json_data"

    @JvmStatic
    fun getPreferences(context: Context): SharedPreferences {
        return context
            .getApplicationContext()
            .getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
    }

    @JvmStatic
    fun getSelectedCountryCode(context: Context): String {
        return getSelectedCountryCode(context, getPreferences(context))
    }

    @JvmStatic
    fun getStoredCountryCode(prefs: SharedPreferences): String? {
        return normalizeCountryCode(
            prefs.getString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, null)
        )
    }

    @JvmStatic
    fun getSelectedCountryCode(context: Context, prefs: SharedPreferences): String {
        val storedCountry = getStoredCountryCode(prefs).orEmpty()
        if (RegionConfig.getCountry(storedCountry) != null) {
            return storedCountry
        }

        val inferredCountry: String = inferDefaultCountryCode(context)
        prefs.edit().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, inferredCountry).apply()
        return inferredCountry
    }

    @JvmStatic
    fun changeMarket(
        context: Context,
        prefs: SharedPreferences,
        country: String,
        area: String,
        seed: String? = null,
    ): Boolean {
        synchronized(REFRESH_LOCK) {
            if (
                country.equals(getStoredCountryCode(prefs)) &&
                    area.equals(getSelectedArea(prefs, country))
            )
                return false
            if (prefs.contains(GridFeePreferences.KEY_GRID_FEE)) {
                GridFeePreferences.getSavedGridFee(prefs, getSelectedCountryCode(context, prefs))
            }
            val editor = editNewLocation(prefs, country, area)
            if (seed != null) editor.putString(KEY_JSON_DATA, seed)
            editor.apply()
        }
        WidgetPresenceUtils.runUpdateAsync(
            context,
            { app ->
                PriceUpdateScheduler.schedulePriceUpdateJob(app)
                WidgetPresenceUtils.updateAllWidgets(app)
            },
        )
        return true
    }

    private fun editNewLocation(prefs: SharedPreferences, country: String, area: String): Editor {
        locationGeneration++
        currentRefresh = null
        val editor: Editor =
            prefs
                .edit()
                .putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, country)
                .putString(PriceUpdateJobService.KEY_SELECTED_AREA, area)
                .remove(KEY_JSON_DATA)
                .putBoolean(PriceUpdateJobService.KEY_API_ERROR, false)
        if (!"NO".equals(country))
            editor.putBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false)
        return editor
    }

    const val WELCOME_CONFIRMED: String = "welcome_market_confirmed"

    @JvmStatic
    fun confirmMarket(
        prefs: SharedPreferences,
        country: String,
        area: String,
        previousCache: String?,
        previewCache: String?,
    ) {
        synchronized(REFRESH_LOCK) {
            val changed: Boolean =
                !country.equals(getStoredCountryCode(prefs)) ||
                    !area.equals(getSelectedArea(prefs, country))
            val editor: Editor =
                (if (changed) editNewLocation(prefs, country, area)
                else
                    prefs
                        .edit()
                        .putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, country)
                        .putString(PriceUpdateJobService.KEY_SELECTED_AREA, area))
            val existing = prefs.getString(KEY_JSON_DATA, null)
            // A refresh that finished after the preview was prepared owns the newer same-market
            // cache.
            if (
                previewCache != null &&
                    (changed || existing == null || existing.equals(previousCache))
            ) {
                editor
                    .putString(KEY_JSON_DATA, previewCache)
                    .putBoolean(PriceUpdateJobService.KEY_API_ERROR, false)
            }
            editor.putBoolean(WELCOME_CONFIRMED, true).apply()
        }
    }

    @JvmStatic
    @Throws(JSONException::class)
    fun preparePreviewCache(
        sameMarketCache: String?,
        preview: List<PriceFetcher.PriceEntry>,
    ): String? {
        if (preview.isEmpty()) return null
        val existing: List<PriceFetcher.PriceEntry> =
            PriceFetcher.parseCombinedJson(sameMarketCache)
        if (existing.isEmpty()) return serialize(preview)
        if (CurrentPriceResolver.findCurrentEntry(existing) != null) return sameMarketCache
        val combined: MutableList<PriceFetcher.PriceEntry> = ArrayList(existing)
        for (interval in preview) {
            if (
                CurrentPriceResolver.findCurrentIndex(existing, interval.startTime.toInstant()) ==
                    -1
            ) {
                combined.add(interval)
            }
        }
        combined.sortBy { it.startTime.toInstant() }
        return serialize(combined)
    }

    @JvmStatic
    fun refreshCachedPrices(context: Context) {
        val appContext: Context = context.getApplicationContext()
        val prefs: SharedPreferences = getPreferences(appContext)
        var task: FutureTask<Void>
        synchronized(REFRESH_LOCK) {
            if (currentRefresh?.isDone != false) {
                val country: String = getSelectedCountryCode(appContext, prefs)
                val area: String = getSelectedArea(prefs, country)
                val generation: Long = locationGeneration
                currentRefresh =
                    FutureTask({
                        fetchAndStore(appContext, prefs, country, area, generation)
                        null
                    })
            }
            task = checkNotNull(currentRefresh)
        }
        // An activity refresh and the periodic job can share the same network call.
        task.run()
        try {
            task.get()
        } catch (e: InterruptedException) {
            Thread.currentThread().interrupt()
        } catch (e: ExecutionException) {
            Log.e(TAG, "Unable to refresh prices", e.cause)
        }
    }

    @JvmStatic
    fun getSelectedArea(prefs: SharedPreferences, country: String): String {
        val selected = prefs.getString(PriceUpdateJobService.KEY_SELECTED_AREA, null)
        if (RegionConfig.getAreaLabel(country, selected) != null) {
            return checkNotNull(selected)
        }
        return RegionConfig.getAreas(country).get(0).getCode()
    }

    private fun fetchAndStore(
        appContext: Context,
        prefs: SharedPreferences,
        country: String,
        area: String,
        generation: Long,
    ) {
        val result: PriceFetcher.PriceFetchResult = PriceFetcher.fetchAvailablePrices(country, area)
        val now: Instant = Instant.now()
        val usable: Boolean = hasUpcomingPrices(result.entries, now)
        var json: String? = null
        if (usable) {
            try {
                // A publisher may roll over to tomorrow before midnight or
                // temporarily omit part of today. Keep valid same-market rows.
                val cached = prefs.getString(KEY_JSON_DATA, null)?.let(CurrentPriceResolver::sourceRows).orEmpty()
                json = serialize(mergePrices(cached, result.entries, now))
            } catch (e: JSONException) {
                Log.w(TAG, "Unable to store fetched prices", e)
            }
        }
        synchronized(REFRESH_LOCK) {
            if (generation != locationGeneration) {
                return
            }
            val editor: Editor = prefs.edit()
            if (json != null) {
                editor.putString(KEY_JSON_DATA, json)
            }
            // A failed or expired response must not erase previously published intervals.
            editor
                .putBoolean(PriceUpdateJobService.KEY_API_ERROR, result.apiError || json == null)
                .apply()
        }
        WidgetPresenceUtils.updateAllWidgets(appContext)
    }

    internal fun mergePrices(
        cached: List<PriceFetcher.PriceEntry>,
        published: List<PriceFetcher.PriceEntry>,
        now: Instant,
    ): List<PriceFetcher.PriceEntry> {
        // Revisions can also change an hourly price to quarters or vice versa.
        // Never let an older quote shadow a published interval.
        val retained = cached.filter { old ->
            old.endTime.toInstant() > now && CheapestWindowResolver.isUsable(old) &&
                published.none { it.startTime.isBefore(old.endTime) && it.endTime.isAfter(old.startTime) }
        }
        return if (retained.isEmpty()) published
        else (published + retained).sortedBy { it.startTime.toInstant() }
    }

    @JvmStatic
    fun hasUpcomingPrices(entries: List<PriceFetcher.PriceEntry>, now: Instant): Boolean {
        for (entry in entries) {
            if (entry.endTime.toInstant().isAfter(now)) {
                return true
            }
        }
        return false
    }

    private @Throws(JSONException::class) fun serialize(
        entries: List<PriceFetcher.PriceEntry>
    ): String {
        val combined = JSONArray()
        for (entry in entries) {
            val obj = JSONObject()
            obj.put("price_per_kWh", entry.pricePerKwh)
            if (!entry.pricePerKwhEur.isNaN()) {
                obj.put("price_per_kwh_eur", entry.pricePerKwhEur)
            }
            if (!entry.exchangeRatePerEur.isNaN()) {
                obj.put("exchange_rate_per_eur", entry.exchangeRatePerEur)
            }
            if (!entry.currency.isNullOrEmpty()) {
                obj.put("currency", entry.currency)
            }
            obj.put("time_start", entry.startTime.toString())
            obj.put("time_end", entry.endTime.toString())
            combined.put(obj)
        }
        return combined.toString()
    }

    @JvmStatic
    fun inferDefaultCountryCode(context: Context): String {
        val appContext: Context = context.getApplicationContext()
        val telephonyManager: TelephonyManager? =
            appContext.getSystemService(TelephonyManager::class.java)
        val packageManager: PackageManager = appContext.getPackageManager()

        var networkCountry: String? = null
        if (
            telephonyManager != null &&
                packageManager.hasSystemFeature(PackageManager.FEATURE_TELEPHONY_RADIO_ACCESS)
        ) {
            try {
                networkCountry = telephonyManager.getNetworkCountryIso()
            } catch (e: UnsupportedOperationException) {
                Log.w(TAG, "Network country unavailable on this device", e)
            }
        }

        var simCountry: String? = null
        if (
            telephonyManager != null &&
                packageManager.hasSystemFeature(PackageManager.FEATURE_TELEPHONY_SUBSCRIPTION)
        ) {
            try {
                simCountry = telephonyManager.getSimCountryIso()
            } catch (e: UnsupportedOperationException) {
                Log.w(TAG, "SIM country unavailable on this device", e)
            }
        }

        return firstSupportedCountry(
            networkCountry,
            simCountry,
            Locale.getDefault().getCountry(),
            FALLBACK_COUNTRY_CODE,
        )
    }

    private fun firstSupportedCountry(vararg countryCodes: String?): String {
        for (countryCode in countryCodes) {
            val normalizedCountry = normalizeCountryCode(countryCode) ?: continue
            if (RegionConfig.getCountry(normalizedCountry) != null) {
                return normalizedCountry
            }
        }
        return FALLBACK_COUNTRY_CODE
    }

    private fun normalizeCountryCode(countryCode: String?): String? {
        if (countryCode == null) {
            return null
        }
        val normalized: String = countryCode.trim().uppercase(Locale.US)
        return (if (normalized.isEmpty()) null else normalized)
    }
}
