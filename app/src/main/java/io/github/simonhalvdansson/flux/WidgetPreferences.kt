package io.github.simonhalvdansson.flux

import android.appwidget.AppWidgetManager
import android.content.SharedPreferences

object WidgetPreferences {
    const val KEY_MAIN_BAR_POOL_MODE: String = "main_bar_pool_mode"
    const val KEY_LIST_INCREMENT_MINUTES: String = "list_increment_minutes"
    const val KEY_LIST_POOL_MODE: String = "list_pool_mode"
    const private val KEY_WIDGET_CHART_MODE: String = "widget_chart_mode"
    const private val KEY_WIDGET_MAIN_CHART_SHOW_Y_AXIS: String = "widget_main_chart_show_y_axis"
    const private val KEY_WIDGET_MAIN_BAR_POOL_MODE: String = "widget_main_bar_pool_mode"
    const private val KEY_WIDGET_LIST_INCREMENT_MINUTES: String = "widget_list_increment_minutes"
    const private val KEY_WIDGET_LIST_POOL_MODE: String = "widget_list_pool_mode"
    const val CHART_MODE_BARS: Int = 0
    const val CHART_MODE_GRAPH: Int = 1
    const val CHART_MODE_LINES: Int = 2
    const val POOL_MODE_AVERAGE: Int = 0
    const val POOL_MODE_MIN: Int = 1
    const val POOL_MODE_MAX: Int = 2
    const val INCREMENT_15_MINUTES: Int = 15
    const val INCREMENT_30_MINUTES: Int = 30
    const val INCREMENT_60_MINUTES: Int = 60
    const val INCREMENT_120_MINUTES: Int = 120

    @JvmStatic
    fun getChartMode(prefs: SharedPreferences): Int {
        val mode: Int = prefs.getInt(PriceUpdateJobService.KEY_CHART_MODE, CHART_MODE_BARS)
        return sanitizeChartMode(mode)
    }

    @JvmStatic
    fun getChartMode(prefs: SharedPreferences, appWidgetId: Int): Int {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return getChartMode(prefs)
        }
        val mode: Int =
            prefs.getInt(widgetKey(KEY_WIDGET_CHART_MODE, appWidgetId), getChartMode(prefs))
        return sanitizeChartMode(mode)
    }

    @JvmStatic
    fun setChartMode(prefs: SharedPreferences, appWidgetId: Int, chartMode: Int) {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return
        }
        prefs
            .edit()
            .putInt(widgetKey(KEY_WIDGET_CHART_MODE, appWidgetId), sanitizeChartMode(chartMode))
            .apply()
    }

    @JvmStatic
    fun getMainChartShowYAxis(prefs: SharedPreferences, appWidgetId: Int): Boolean {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return true
        }
        return prefs.getBoolean(widgetKey(KEY_WIDGET_MAIN_CHART_SHOW_Y_AXIS, appWidgetId), true)
    }

    @JvmStatic
    fun setMainChartShowYAxis(prefs: SharedPreferences, appWidgetId: Int, showYAxis: Boolean) {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return
        }
        prefs
            .edit()
            .putBoolean(widgetKey(KEY_WIDGET_MAIN_CHART_SHOW_Y_AXIS, appWidgetId), showYAxis)
            .apply()
    }

    @JvmStatic
    fun getMainBarPoolMode(prefs: SharedPreferences): Int {
        val mode: Int = prefs.getInt(KEY_MAIN_BAR_POOL_MODE, POOL_MODE_AVERAGE)
        return sanitizePoolMode(mode)
    }

    @JvmStatic
    fun getMainBarPoolMode(prefs: SharedPreferences, appWidgetId: Int): Int {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return getMainBarPoolMode(prefs)
        }
        val mode: Int =
            prefs.getInt(
                widgetKey(KEY_WIDGET_MAIN_BAR_POOL_MODE, appWidgetId),
                getMainBarPoolMode(prefs),
            )
        return sanitizePoolMode(mode)
    }

    @JvmStatic
    fun setMainBarPoolMode(prefs: SharedPreferences, appWidgetId: Int, poolMode: Int) {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return
        }
        prefs
            .edit()
            .putInt(
                widgetKey(KEY_WIDGET_MAIN_BAR_POOL_MODE, appWidgetId),
                sanitizePoolMode(poolMode),
            )
            .apply()
    }

    @JvmStatic
    fun getListIncrementMinutes(prefs: SharedPreferences): Int {
        val minutes: Int = prefs.getInt(KEY_LIST_INCREMENT_MINUTES, INCREMENT_15_MINUTES)
        return sanitizeIncrementMinutes(minutes)
    }

    @JvmStatic
    fun getListIncrementMinutes(prefs: SharedPreferences, appWidgetId: Int): Int {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return getListIncrementMinutes(prefs)
        }
        val minutes: Int =
            prefs.getInt(
                widgetKey(KEY_WIDGET_LIST_INCREMENT_MINUTES, appWidgetId),
                getListIncrementMinutes(prefs),
            )
        return sanitizeIncrementMinutes(minutes)
    }

    @JvmStatic
    fun setListIncrementMinutes(prefs: SharedPreferences, appWidgetId: Int, incrementMinutes: Int) {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return
        }
        prefs
            .edit()
            .putInt(
                widgetKey(KEY_WIDGET_LIST_INCREMENT_MINUTES, appWidgetId),
                sanitizeIncrementMinutes(incrementMinutes),
            )
            .apply()
    }

    @JvmStatic
    fun getListPoolMode(prefs: SharedPreferences): Int {
        val mode: Int = prefs.getInt(KEY_LIST_POOL_MODE, POOL_MODE_AVERAGE)
        return sanitizePoolMode(mode)
    }

    @JvmStatic
    fun getListPoolMode(prefs: SharedPreferences, appWidgetId: Int): Int {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return getListPoolMode(prefs)
        }
        val mode: Int =
            prefs.getInt(
                widgetKey(KEY_WIDGET_LIST_POOL_MODE, appWidgetId),
                getListPoolMode(prefs),
            )
        return sanitizePoolMode(mode)
    }

    @JvmStatic
    fun setListPoolMode(prefs: SharedPreferences, appWidgetId: Int, poolMode: Int) {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return
        }
        prefs
            .edit()
            .putInt(widgetKey(KEY_WIDGET_LIST_POOL_MODE, appWidgetId), sanitizePoolMode(poolMode))
            .apply()
    }

    @JvmStatic
    fun clearWidgetPreferences(prefs: SharedPreferences, appWidgetId: Int) {
        if (appWidgetId == AppWidgetManager.INVALID_APPWIDGET_ID) {
            return
        }
        prefs
            .edit()
            .remove(widgetKey(KEY_WIDGET_CHART_MODE, appWidgetId))
            .remove(widgetKey(KEY_WIDGET_MAIN_CHART_SHOW_Y_AXIS, appWidgetId))
            .remove(widgetKey(KEY_WIDGET_MAIN_BAR_POOL_MODE, appWidgetId))
            .remove(widgetKey(KEY_WIDGET_LIST_INCREMENT_MINUTES, appWidgetId))
            .remove(widgetKey(KEY_WIDGET_LIST_POOL_MODE, appWidgetId))
            .apply()
    }

    private fun sanitizeChartMode(mode: Int): Int {
        if (mode == CHART_MODE_GRAPH || mode == CHART_MODE_LINES) {
            return mode
        }
        return CHART_MODE_BARS
    }

    private fun sanitizePoolMode(mode: Int): Int {
        if (mode == POOL_MODE_MIN || mode == POOL_MODE_MAX) {
            return mode
        }
        return POOL_MODE_AVERAGE
    }

    private fun sanitizeIncrementMinutes(minutes: Int): Int {
        if (
            minutes == INCREMENT_30_MINUTES ||
                minutes == INCREMENT_60_MINUTES ||
                minutes == INCREMENT_120_MINUTES
        ) {
            return minutes
        }
        return INCREMENT_15_MINUTES
    }

    private fun widgetKey(baseKey: String, appWidgetId: Int): String {
        return baseKey + "_" + appWidgetId
    }

    @JvmStatic
    fun listPoolingEnabled(incrementMinutes: Int): Boolean {
        return incrementMinutes != INCREMENT_15_MINUTES
    }
}
