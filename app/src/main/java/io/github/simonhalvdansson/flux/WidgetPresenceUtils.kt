package io.github.simonhalvdansson.flux

import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Context
import android.util.Log
import java.util.concurrent.Executor
import java.util.concurrent.Executors
import java.util.function.Consumer

/** Helper utilities related to widget instance bookkeeping. */
object WidgetPresenceUtils {
    private const val TAG: String = "WidgetPresenceUtils"
    private val UPDATES: Executor =
        Executors.newSingleThreadExecutor({ task -> Thread(task, "flux-widget-updates") })

    @JvmStatic
    fun hasAnyWidgetInstances(context: Context): Boolean {
        val manager: AppWidgetManager = AppWidgetManager.getInstance(context)
        return hasWidgets(context, manager, MainWidget::class.java) ||
            hasWidgets(context, manager, ListWidget::class.java) ||
            hasWidgets(context, manager, PlanWidget::class.java) ||
            hasWidgets(context, manager, CurrentPriceWidget::class.java)
    }

    @JvmStatic
    fun updateAllWidgets(context: Context) {
        PriceCardReceiver.requestUpdate(context, MainWidget::class.java)
        PriceCardReceiver.requestUpdate(context, ListWidget::class.java)
        PriceCardReceiver.requestUpdate(context, CurrentPriceWidget::class.java)
        PriceCardReceiver.requestUpdate(context, PlanWidget::class.java)
    }

    @JvmStatic
    fun runUpdateAsync(context: Context, update: Consumer<Context>) {
        val app: Context = context.getApplicationContext()
        UPDATES.execute({ update.accept(app) })
    }

    @JvmStatic
    fun ensureUpdateJobScheduled(context: Context) {
        PriceUpdateScheduler.schedulePriceUpdateJob(context)
    }

    private fun hasWidgets(
        context: Context,
        manager: AppWidgetManager,
        widgetClass: Class<*>,
    ): Boolean {
        val componentName = ComponentName(context, widgetClass)
        var ids: IntArray
        try {
            ids = manager.getAppWidgetIds(componentName)
        } catch (e: RuntimeException) {
            Log.w(TAG, "Unable to query widget instances for " + widgetClass.getSimpleName(), e)
            return false
        }
        return ids.isNotEmpty()
    }
}
