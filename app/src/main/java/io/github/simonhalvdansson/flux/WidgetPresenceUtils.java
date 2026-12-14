package io.github.simonhalvdansson.flux;

import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.util.Log;

import java.util.concurrent.Executor;
import java.util.concurrent.Executors;
import java.util.function.Consumer;

/**
 * Helper utilities related to widget instance bookkeeping.
 */
final class WidgetPresenceUtils {

    private static final String TAG = "WidgetPresenceUtils";
    private static final Executor UPDATES = Executors.newSingleThreadExecutor(
            task -> new Thread(task, "flux-widget-updates"));

    private WidgetPresenceUtils() {
        // Utility class
    }

    static boolean hasAnyWidgetInstances(Context context) {
        AppWidgetManager manager = AppWidgetManager.getInstance(context);
        return hasWidgets(context, manager, MainWidget.class)
                || hasWidgets(context, manager, ListWidget.class)
                || hasWidgets(context, manager, PlanWidget.class)
                || hasWidgets(context, manager, CurrentPriceWidget.class);
    }

    static void updateAllWidgets(Context context) {
        PriceCardReceiver.requestUpdate(context, MainWidget.class);
        PriceCardReceiver.requestUpdate(context, ListWidget.class);
        PriceCardReceiver.requestUpdate(context, CurrentPriceWidget.class);
        PriceCardReceiver.requestUpdate(context, PlanWidget.class);
    }

    static void runUpdateAsync(Context context, Consumer<Context> update) {
        Context app = context.getApplicationContext();
        UPDATES.execute(() -> update.accept(app));
    }

    static void ensureUpdateJobScheduled(Context context) {
        PriceUpdateScheduler.schedulePriceUpdateJob(context);
    }

    private static boolean hasWidgets(Context context, AppWidgetManager manager, Class<?> widgetClass) {
        ComponentName componentName = new ComponentName(context, widgetClass);
        int[] ids;
        try {
            ids = manager.getAppWidgetIds(componentName);
        } catch (RuntimeException e) {
            Log.w(TAG, "Unable to query widget instances for " + widgetClass.getSimpleName(), e);
            return false;
        }
        return ids != null && ids.length > 0;
    }
}
