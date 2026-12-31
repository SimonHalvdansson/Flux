package io.github.simonhalvdansson.flux

import android.app.AlarmManager
import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.os.Bundle
import androidx.annotation.VisibleForTesting
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.glance.GlanceId
import androidx.glance.appwidget.GlanceAppWidget
import androidx.glance.appwidget.GlanceAppWidgetReceiver
import androidx.glance.appwidget.GlanceAppWidgetManager
import androidx.glance.appwidget.SizeMode
import androidx.glance.appwidget.provideContent
import androidx.work.Constraints
import androidx.work.BackoffPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.withContext
import java.time.Instant
import java.util.concurrent.TimeUnit

// Preserve the receiver name so Android also updates already placed planner widgets.
class PlanWidget : PriceCardReceiver() {
    override val glanceAppWidget: PriceGlanceWidget<*> = CheapestWindowGlanceWidget()

    companion object {
        const val ACTION_SHOW_PLANNER = "io.github.simonhalvdansson.flux.SHOW_PLANNER"
    }
}

class CurrentPriceWidget : PriceCardReceiver() {
    override val glanceAppWidget: PriceGlanceWidget<*> = CurrentPriceGlanceWidget()

    companion object {
        const val ACTION_SHOW_PRICE = "io.github.simonhalvdansson.flux.SHOW_CURRENT_PRICE"
    }
}

abstract class PriceCardReceiver : GlanceAppWidgetReceiver() {
    abstract override val glanceAppWidget: PriceGlanceWidget<*>

    override fun onAppWidgetOptionsChanged(context: Context, appWidgetManager: AppWidgetManager, appWidgetId: Int, newOptions: Bundle) {
        if (glanceAppWidget.sizeMode == SizeMode.Single) {
            // Glance skips resize work for a single layout. Refit the list's labels at the new span.
            context.sendBroadcast(Intent(context, javaClass).setAction(AppWidgetManager.ACTION_APPWIDGET_UPDATE)
                .putExtra(AppWidgetManager.EXTRA_APPWIDGET_IDS, intArrayOf(appWidgetId)))
        } else {
            glanceAppWidget.revision.update { it + 1 }
        }
        super.onAppWidgetOptionsChanged(context, appWidgetManager, appWidgetId, newOptions)
    }

    override fun onEnabled(context: Context) {
        WidgetPresenceUtils.ensureUpdateJobScheduled(context)
        requestPrices(context)
    }

    private fun requestPrices(context: Context) {
        val request = OneTimeWorkRequestBuilder<InitialWidgetPrices>()
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 2, TimeUnit.MINUTES)
            .build()
        WorkManager.getInstance(context).enqueueUniqueWork("initial-widget-prices", ExistingWorkPolicy.KEEP, request)
    }

    override fun onDisabled(context: Context) {
        context.getSystemService(AlarmManager::class.java).cancel(boundaryIntent(context))
        if (!WidgetPresenceUtils.hasAnyWidgetInstances(context)) {
            PriceUpdateScheduler.cancelPriceUpdateJob(context)
        }
    }

    override fun onReceive(context: Context, intent: Intent) {
        when (intent.action) {
            BOUNDARY, Intent.ACTION_MY_PACKAGE_REPLACED, Intent.ACTION_TIME_CHANGED, Intent.ACTION_TIMEZONE_CHANGED,
            Intent.ACTION_LOCALE_CHANGED -> {
                requestUpdate(context, javaClass)
                // The hourly job may have been deferred while offline or in Doze.
                // Only external triggers schedule work. A refresh broadcasts its
                // own redraw and must never create a network retry loop.
                requestPrices(context)
            }
            else -> super.onReceive(context, intent)
        }
    }

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        if (appWidgetIds.isEmpty()) return
        glanceAppWidget.revision.update { it + 1 }
        // Keep the redraw non-waking. All widget types share one coverage check.
        val quarter = 15 * 60_000L
        val boundary = (System.currentTimeMillis() / quarter + 1) * quarter + 1000
        context.getSystemService(AlarmManager::class.java)
            .set(AlarmManager.RTC, boundary, boundaryIntent(context))
        super.onUpdate(context, appWidgetManager, appWidgetIds)
    }

    private fun boundaryIntent(context: Context) = PendingIntent.getBroadcast(
        context, 0, Intent(context, javaClass).setAction(BOUNDARY), PendingIntent.FLAG_IMMUTABLE
    )

    companion object {
        private const val BOUNDARY = "io.github.simonhalvdansson.flux.WIDGET_PRICE_BOUNDARY"

        @JvmStatic fun requestUpdate(context: Context, receiver: Class<out PriceCardReceiver>) {
            val component = ComponentName(context, receiver)
            val ids = AppWidgetManager.getInstance(context).getAppWidgetIds(component)
            if (ids.isEmpty()) return
            context.sendBroadcast(Intent(AppWidgetManager.ACTION_APPWIDGET_UPDATE)
                .setComponent(component).putExtra(AppWidgetManager.EXTRA_APPWIDGET_IDS, ids))
        }
    }
}

/** Check the current interval and the next boundary, including holes in a partial response. */
internal fun needsWidgetPrices(rows: List<PriceFetcher.PriceEntry>, now: Instant): Boolean {
    val index = CurrentPriceResolver.findCurrentIndex(rows, now)
    val current = rows.getOrNull(index) ?: return true
    if (!CheapestWindowResolver.isUsable(current)) return true
    val end = current.endTime.toInstant()
    if (end > now.plusSeconds(15 * 60)) return false
    val next = rows.getOrNull(CurrentPriceResolver.findCurrentIndex(rows, end))
    return next == null || !CheapestWindowResolver.isUsable(next)
}

class InitialWidgetPrices(context: Context, params: WorkerParameters) : Worker(context, params) {
    override fun doWork(): Result {
        val context = applicationContext
        if (WidgetPresenceUtils.hasAnyWidgetInstances(context)) {
            val prefs = PriceRepository.getPreferences(context)
            fun missing(): Boolean {
                val json = prefs.getString(PriceRepository.KEY_JSON_DATA, null) ?: return true
                return needsWidgetPrices(CurrentPriceResolver.sourceRows(json), Instant.now())
            }
            if (missing()) {
                PriceRepository.refreshCachedPrices(context)
                if (runAttemptCount < 2 && missing()) return Result.retry()
            }
        }
        return Result.success()
    }
}

abstract class PriceGlanceWidget<T> : GlanceAppWidget() {
    override val sizeMode: SizeMode = SizeMode.Exact
    internal abstract val revision: MutableStateFlow<Long>
    internal abstract suspend fun snapshot(context: Context, widgetId: Int, prefs: SharedPreferences): T
    @Composable internal abstract fun Content(data: T)

    companion object {
        // Tests bind their own Android widget IDs and supply an isolated price cache for those IDs.
        @VisibleForTesting
        @Volatile internal var preferencesFor: (Context, GlanceId) -> SharedPreferences =
            { context, _ -> PriceRepository.getPreferences(context) }
    }

    override suspend fun provideGlance(context: Context, id: GlanceId) {
        val initialRevision = revision.value
        val widgetId = GlanceAppWidgetManager(context).getAppWidgetId(id)
        suspend fun read() = snapshot(context, widgetId, preferencesFor(context, id))
        val initial = withContext(Dispatchers.IO) { read() }
        // Glance can reuse a live composition across update() calls. Refresh that composition
        // as well as loading the latest persisted data when the launcher starts a new session.
        coroutineScope {
            val changes = revision.filter { it != initialRevision }.map { read() }.flowOn(Dispatchers.IO)
                .stateIn(this, SharingStarted.Lazily, initial)
            provideContent {
                val data by changes.collectAsState()
                Content(data)
            }
        }
    }
}

internal abstract class SummaryGlanceWidget(private val planner: Boolean) : PriceGlanceWidget<PriceCardData>() {
    override suspend fun snapshot(context: Context, widgetId: Int, prefs: SharedPreferences) =
        readPriceCard(context, planner, Instant.now(), prefs)
    @Composable override fun Content(data: PriceCardData) = PriceWidgetContent(data, planner)
}

internal class CurrentPriceGlanceWidget : SummaryGlanceWidget(false) {
    override val revision get() = updates
    private companion object { val updates = MutableStateFlow(0L) }
}

internal class CheapestWindowGlanceWidget : SummaryGlanceWidget(true) {
    override val revision get() = updates
    private companion object { val updates = MutableStateFlow(0L) }
}
