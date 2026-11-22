package io.github.simonhalvdansson.flux

import android.Manifest
import android.appwidget.AppWidgetHost
import android.appwidget.AppWidgetHostView
import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Context
import android.graphics.Rect
import android.os.Bundle
import android.os.SystemClock
import android.util.SizeF
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.glance.appwidget.GlanceAppWidgetManager
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.time.Instant
import java.util.concurrent.FutureTask
import java.util.concurrent.ConcurrentHashMap

/** Exercise actual provider broadcasts, WorkManager sessions and launcher-side RemoteViews inflation. */
@RunWith(AndroidJUnit4::class)
class PriceWidgetHostTest {
    private val instrumentation = InstrumentationRegistry.getInstrumentation()
    private val context: Context = instrumentation.targetContext
    private val manager = AppWidgetManager.getInstance(context)
    private val host = AppWidgetHost(context, 0xF10C)
    private val prefs = instrumentation.context.getSharedPreferences("widget-host-fixture", Context.MODE_PRIVATE)
    private val boundIds = ConcurrentHashMap.newKeySet<Int>()

    private fun snapshot(planner: Boolean, now: Instant) = readPriceCard(context, planner, now, prefs)

    @Test fun twoLiveProvidersResizeAndFollowMarketAndPricingChanges() {
        val originalSource = PriceGlanceWidget.preferencesFor
        val glanceManager = GlanceAppWidgetManager(context)
        val now = Instant.now()
        val start = now.epochSecond / 900 * 900
        val prices = JSONArray()
        repeat(32) { index ->
            prices.put(JSONObject().put("time_start", Instant.ofEpochSecond(start + 900 * index).toString())
                .put("time_end", Instant.ofEpochSecond(start + 900 * (index + 1)).toString())
                .put("price_per_kWh", if (index < 8) -.25 else 1.25).put("currency", "SEK"))
        }
        try {
            PriceGlanceWidget.preferencesFor = { ctx, id ->
                if (glanceManager.getAppWidgetId(id) in boundIds) prefs else originalSource(ctx, id)
            }
            prefs.edit().clear().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "SE")
                .putString(PriceUpdateJobService.KEY_SELECTED_AREA, "SE3")
                .putInt(PricePlannerController.KEY_HOURS, 1)
                .putString(GridFeePreferences.getPreferenceKey("SE", "SE3"), "0")
                .putBoolean(PriceUpdateJobService.KEY_APPLY_VAT, false)
                .putString(PriceRepository.KEY_JSON_DATA, prices.toString()).commit()
            onMain { host.startListening() }
            val current = bind(CurrentPriceWidget::class.java, 180, 110)
            val planner = bind(PlanWidget::class.java, 210, 125)
            val initial = snapshot(false, now)
            assertEquals("SE3", initial.area)
            assertTrue(initial.value.contains("0,25") && initial.value.length == 5)
            val nextPrice = snapshot(false, Instant.ofEpochSecond(start + 8 * 900))
            assertEquals("1,25", nextPrice.value)
            val afterPublication = Instant.ofEpochSecond(start + 32 * 900)
            assertEquals(context.getString(R.string.current_price_unavailable),
                snapshot(false, afterPublication).value)
            assertNull(snapshot(true, afterPublication).timeline)
            awaitText(current, initial.value, initial.unit, "SE3", initial.detail)
            val plan = snapshot(true, now)
            awaitText(planner, plan.value, plan.duration, plan.detail)

            resize(planner, 320, 190)
            awaitText(planner, plan.value, plan.detail)
            resize(planner, 360, 230)
            val largeEnoughForAxis = 230 / context.resources.configuration.fontScale >= 210
            if (largeEnoughForAxis) awaitText(planner, plan.value, plan.detail, plan.horizon)
            else awaitText(planner, plan.value, plan.detail)
            resize(current, 150, 90)
            awaitText(current, initial.value, initial.unit, initial.detail)
            resize(planner, 180, 110)
            prefs.edit().putInt(PricePlannerController.KEY_HOURS, 4)
                .putString(GridFeePreferences.getPreferenceKey("SE", "SE3"), "1,00").commit()
            PriceCardReceiver.requestUpdate(context, CurrentPriceWidget::class.java)
            PriceCardReceiver.requestUpdate(context, PlanWidget::class.java)
            val updated = snapshot(true, Instant.now())
            assertNotEquals(plan.value, updated.value)
            awaitText(planner, updated.duration, updated.value, updated.detail)
            awaitText(current, "0,75")

            for (i in 0 until prices.length()) {
                prices.getJSONObject(i).put("price_per_kWh", 1234.56).put("currency", "HUF")
            }
            prefs.edit().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "HU")
                .putString(PriceUpdateJobService.KEY_SELECTED_AREA, "HU")
                .putString(PriceRepository.KEY_JSON_DATA, prices.toString()).commit()
            PriceCardReceiver.requestUpdate(context, CurrentPriceWidget::class.java)
            val forints = snapshot(false, now)
            assertTrue(forints.value.startsWith("1234"))
            awaitText(current, forints.value, forints.unit, "HU")

            prefs.edit().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "GR")
                .putString(PriceUpdateJobService.KEY_SELECTED_AREA, "GR")
                .remove(PriceRepository.KEY_JSON_DATA).commit()
            PriceCardReceiver.requestUpdate(context, CurrentPriceWidget::class.java)
            PriceCardReceiver.requestUpdate(context, PlanWidget::class.java)
            awaitText(current, "GR", context.getString(R.string.current_price_unavailable))
            awaitText(planner, "GR", context.getString(R.string.plan_widget_empty_title))
        } finally {
            onMain { host.stopListening(); host.deleteHost() }
            PriceGlanceWidget.preferencesFor = originalSource
            prefs.edit().clear().commit()
        }
    }

    private data class Placed(val view: AppWidgetHostView, var width: Int, var height: Int)

    private fun bind(receiver: Class<out PriceCardReceiver>, width: Int, height: Int): Placed {
        val id = host.allocateAppWidgetId()
        boundIds.add(id)
        instrumentation.uiAutomation.adoptShellPermissionIdentity(Manifest.permission.BIND_APPWIDGET)
        try {
            assertTrue(manager.bindAppWidgetIdIfAllowed(id, ComponentName(context, receiver), options(width, height)))
        } finally {
            instrumentation.uiAutomation.dropShellPermissionIdentity()
        }
        return onMain { Placed(host.createView(context, id, manager.getAppWidgetInfo(id)), width, height) }
    }

    private fun options(width: Int, height: Int) = Bundle().apply {
        putParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES, arrayListOf(SizeF(width.toFloat(), height.toFloat())))
        putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, width)
        putInt(AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH, width)
        putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, height)
        putInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, height)
    }

    private fun resize(widget: Placed, width: Int, height: Int) {
        widget.width = width
        widget.height = height
        manager.updateAppWidgetOptions(widget.view.appWidgetId, options(width, height))
    }

    private fun awaitText(widget: Placed, vararg expected: String) {
        val deadline = SystemClock.elapsedRealtime() + 20_000
        var labels: List<String>
        do {
            labels = onMain {
                val view = widget.view
                val density = context.resources.displayMetrics.density
                fun spec(dp: Int, padding: Int) = View.MeasureSpec.makeMeasureSpec((dp * density).toInt() + padding, View.MeasureSpec.EXACTLY)
                view.measure(spec(widget.width, view.paddingLeft + view.paddingRight), spec(widget.height, view.paddingTop + view.paddingBottom))
                view.layout(0, 0, view.measuredWidth, view.measuredHeight)
                buildList {
                    fun visit(child: View) {
                        if (child.visibility != View.VISIBLE) return
                        if (child is TextView && child.layout != null && child.lineCount > 0) {
                            val bounds = Rect()
                            child.getDrawingRect(bounds)
                            view.offsetDescendantRectToMyCoords(child, bounds)
                            val lastLine = child.lineCount - 1
                            val layout = child.layout
                            val fits = bounds.top >= 0 && bounds.bottom <= view.height &&
                                bounds.left >= 0 && bounds.right <= view.width &&
                                layout.getEllipsisCount(lastLine) == 0 &&
                                layout.getLineEnd(lastLine) >= child.text.length &&
                                layout.getLineBottom(lastLine) <= child.height
                            add(if (fits) child.text.toString() else "clipped: ${child.text} ($bounds, line ${layout.getLineBottom(lastLine)}/${child.height})")
                        }
                        if (child is ViewGroup) for (i in 0 until child.childCount) visit(child.getChildAt(i))
                    }
                    visit(view)
                }
            }
            fun normalize(text: String) = text.filterNot(Char::isWhitespace)
            if (labels.map(::normalize).containsAll(expected.map(::normalize))) return
            SystemClock.sleep(150)
        } while (SystemClock.elapsedRealtime() < deadline)
        fail("Expected ${expected.toList()} in ${widget.width}×${widget.height} widget. Rendered $labels")
    }

    private fun <T> onMain(block: () -> T): T {
        val task = FutureTask(block)
        instrumentation.runOnMainSync(task)
        return task.get()
    }
}
