package io.github.simonhalvdansson.flux

import android.app.AlarmManager
import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import androidx.annotation.VisibleForTesting
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.glance.GlanceId
import androidx.glance.appwidget.GlanceAppWidget
import androidx.glance.appwidget.GlanceAppWidgetReceiver
import androidx.glance.appwidget.SizeMode
import androidx.glance.appwidget.provideContent
import androidx.work.Constraints
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.withContext
import java.time.Instant

// Preserve the receiver name so Android also updates already placed planner widgets.
class PlanWidget : PriceCardReceiver() {
    override val glanceAppWidget = CheapestWindowGlanceWidget()

    companion object {
        const val ACTION_SHOW_PLANNER = "io.github.simonhalvdansson.flux.SHOW_PLANNER"
    }
}

class CurrentPriceWidget : PriceCardReceiver() {
    override val glanceAppWidget = CurrentPriceGlanceWidget()

    companion object {
        const val ACTION_SHOW_PRICE = "io.github.simonhalvdansson.flux.SHOW_CURRENT_PRICE"
    }
}

abstract class PriceCardReceiver : GlanceAppWidgetReceiver() {
    abstract override val glanceAppWidget: PriceGlanceWidget

    override fun onEnabled(context: Context) {
        WidgetPresenceUtils.ensureUpdateJobScheduled(context)
        val request = OneTimeWorkRequestBuilder<InitialWidgetPrices>()
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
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
            BOUNDARY, Intent.ACTION_TIME_CHANGED, Intent.ACTION_TIMEZONE_CHANGED,
            Intent.ACTION_LOCALE_CHANGED -> requestUpdate(context, javaClass)
            else -> super.onReceive(context, intent)
        }
    }

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        if (appWidgetIds.isEmpty()) return
        glanceAppWidget.revision.update { it + 1 }
        // A non-waking redraw only reads cached prices. Network updates use the shared price job.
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

/** A widget placed before Flux has been opened can populate as soon as the network is available. */
class InitialWidgetPrices(context: Context, params: WorkerParameters) : Worker(context, params) {
    override fun doWork(): Result {
        val context = applicationContext
        if (WidgetPresenceUtils.hasAnyWidgetInstances(context)) {
            val entries = CurrentPriceResolver.getAdjustedEntries(context, PriceRepository.getPreferences(context))
            if (CurrentPriceResolver.findCurrentIndex(entries) < 0) PriceRepository.refreshCachedPrices(context)
        }
        return Result.success()
    }
}

abstract class PriceGlanceWidget : GlanceAppWidget() {
    override val sizeMode = SizeMode.Exact
    internal abstract val planner: Boolean
    internal abstract val revision: MutableStateFlow<Long>

    companion object {
        // Tests bind their own Android widget IDs and supply an isolated price cache for those IDs.
        @VisibleForTesting
        @Volatile internal var preferencesFor: (Context, GlanceId) -> SharedPreferences =
            { context, _ -> PriceRepository.getPreferences(context) }
    }

    override suspend fun provideGlance(context: Context, id: GlanceId) {
        val initialRevision = revision.value
        fun read() = readPriceCard(context, planner, Instant.now(), preferencesFor(context, id))
        val initial = withContext(Dispatchers.IO) { read() }
        // Glance can reuse a live composition across update() calls. Refresh that composition
        // as well as loading the latest persisted data when the launcher starts a new session.
        val changes = revision.filter { it != initialRevision }.map { read() }.flowOn(Dispatchers.IO)
        provideContent {
            val card by changes.collectAsState(initial)
            PriceWidgetContent(card, planner)
        }
    }
}

class CurrentPriceGlanceWidget : PriceGlanceWidget() {
    override val planner = false
    override val revision get() = updates
    private companion object { val updates = MutableStateFlow(0L) }
}

class CheapestWindowGlanceWidget : PriceGlanceWidget() {
    override val planner = true
    override val revision get() = updates
    private companion object { val updates = MutableStateFlow(0L) }
}
