package io.github.simonhalvdansson.flux

import androidx.compose.ui.test.junit4.v2.createEmptyComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import android.Manifest
import android.appwidget.AppWidgetHost
import android.appwidget.AppWidgetHostView
import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Rect
import android.os.Bundle
import android.os.SystemClock
import android.util.SizeF
import android.util.TypedValue
import android.view.View
import android.view.ViewGroup
import android.widget.ListView
import android.widget.ImageView
import android.widget.TextView
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.core.app.ActivityScenario
import androidx.test.platform.app.InstrumentationRegistry
import androidx.glance.appwidget.GlanceAppWidgetManager
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Before
import org.junit.After
import org.junit.Test
import org.junit.runner.RunWith
import java.time.Instant
import java.util.concurrent.FutureTask
import java.util.concurrent.ConcurrentHashMap

/** Exercise actual provider broadcasts, WorkManager sessions and launcher-side RemoteViews inflation. */
@RunWith(AndroidJUnit4::class)
class PriceWidgetHostTest {
    @get:org.junit.Rule val compose = createEmptyComposeRule()
    private val instrumentation = InstrumentationRegistry.getInstrumentation()
    private val context: Context = instrumentation.targetContext
    private val manager = AppWidgetManager.getInstance(context)
    private val host = AppWidgetHost(context, 0xF10C)
    private val prefs = instrumentation.context.getSharedPreferences("widget-host-fixture", Context.MODE_PRIVATE)
    private val boundIds = ConcurrentHashMap.newKeySet<Int>()

    private fun snapshot(planner: Boolean, now: Instant) = readPriceCard(context, planner, now, prefs)

    private val originalSource = PriceGlanceWidget.preferencesFor

    @Before fun listen() {
        val manager = GlanceAppWidgetManager(context)
        PriceGlanceWidget.preferencesFor = { ctx, id ->
            if (manager.getAppWidgetId(id) in boundIds) prefs else originalSource(ctx, id)
        }
        prefs.edit().clear().commit()
        onMain { host.startListening() }
    }

    @After fun release() {
        try {
            onMain { host.stopListening(); host.deleteHost() }
        } finally {
            PriceGlanceWidget.preferencesFor = originalSource
            prefs.edit().clear().commit()
        }
    }

    @Test fun twoLiveProvidersResizeAndFollowMarketAndPricingChanges() {
        val now = Instant.now()
        // Leave enough time to resize a real launcher widget even if the clock crosses a quarter.
        val start = (now.epochSecond + 120) / 900 * 900
        val prices = JSONArray()
        repeat(32) { index ->
            val from = if (index == 0) now.epochSecond / 900 * 900 else start + 900 * index
            val price = when (index) { 0 -> -.25; in 8..23 -> -1.0; else -> 1.25 }
            prices.put(JSONObject().put("time_start", Instant.ofEpochSecond(from).toString())
                .put("time_end", Instant.ofEpochSecond(start + 900 * (index + 1)).toString())
                .put("price_per_kWh", price).put("currency", "SEK"))
        }
        prefs.edit().clear().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "SE")
            .putString(PriceUpdateJobService.KEY_SELECTED_AREA, "SE3")
            .putInt(PLANNER_HOURS, 1)
            .putString(GridFeePreferences.getPreferenceKey("SE", "SE3"), "0")
            .putBoolean(PriceUpdateJobService.KEY_APPLY_VAT, false)
            .putString(PriceRepository.KEY_JSON_DATA, prices.toString()).commit()
        val current = bind(CurrentPriceWidget::class.java, 180, 110)
        val planner = bind(PlanWidget::class.java, 210, 125)
        val initial = snapshot(false, now)
        assertEquals("SE3", initial.area)
        assertTrue(initial.value.contains("0,25") && initial.value.length == 5)
        val nextPrice = snapshot(false, Instant.ofEpochSecond(start + 900))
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
        prefs.edit().putInt(PLANNER_HOURS, 4)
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
    }

    @Test fun chartAndListRetainIndependentModesPoolsAndIntervalsAcrossUpdates() {
        val now = Instant.now().epochSecond
        val start = (now + 120) / 900 * 900
        val json = JSONArray()
        repeat(192) { i ->
            val from = if (i == 0) now / 900 * 900 else start + i * 900
            json.put(JSONObject().put("time_start", Instant.ofEpochSecond(from).toString())
                .put("time_end", Instant.ofEpochSecond(start + (i + 1) * 900).toString())
                .put("price_per_kWh", (i % 8 - 4) * .25).put("currency", "SEK"))
        }
        prefs.edit().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "SE")
            .putString(PriceUpdateJobService.KEY_SELECTED_AREA, "SE3")
            .putBoolean(PriceUpdateJobService.KEY_APPLY_VAT, false)
            .putString(PriceRepository.KEY_JSON_DATA, json.toString()).commit()
        val bars = bind(MainWidget::class.java, 360, 185) {
            WidgetPreferences.setChartMode(prefs, it, WidgetPreferences.CHART_MODE_BARS)
            WidgetPreferences.setMainBarPoolMode(prefs, it, WidgetPreferences.POOL_MODE_MAX)
        }
        val exact = bind(MainWidget::class.java, 250, 70) {
            WidgetPreferences.setChartMode(prefs, it, WidgetPreferences.CHART_MODE_LINES)
            WidgetPreferences.setMainChartShowYAxis(prefs, it, false)
        }
        val quarters = bind(ListWidget::class.java, 170, 185) {
            WidgetPreferences.setListIncrementMinutes(prefs, it, 15)
        }
        val pooled = bind(ListWidget::class.java, 165, 205) {
            WidgetPreferences.setListIncrementMinutes(prefs, it, 120)
            WidgetPreferences.setListPoolMode(prefs, it, WidgetPreferences.POOL_MODE_MIN)
        }
        val price = PriceDisplayUtils.formatPrice(-1.0, "SE")
        awaitText(bars, "Bar", price, "kr/kWh")
        awaitText(exact, "Exact", price)
        awaitText(quarters, price, "kr/kWh")
        awaitText(pooled, price)
        val timePrice = Regex("""^\d\d:\d\d\s+.+""")
        fun prices(rows: List<Pair<Long, List<String>>>) = rows.flatMap { it.second }.filter(timePrice::matches)
        val quarterCount = awaitRows(quarters) { prices(it).size == 191 }
        manager.updateAppWidgetOptions(quarters.view.appWidgetId, options(170, 185, SizeF(360f, 115f)))
        awaitRows(quarters) { prices(it).size == 191 }
        val upcoming = PriceDisplayUtils.formatPrice(-.75, "SE")
        assertTrue(prices(quarterCount).first().endsWith(upcoming))
        assertEquals(start + 900, quarterCount.first().first)
        val lastTime = Instant.ofEpochSecond(start + 191 * 900).atZone(RegionConfig.getZoneId("SE"))
        assertTrue(prices(quarterCount).last().startsWith(lastTime.format(java.time.format.DateTimeFormatter.ofPattern("HH:mm"))))
        val twoHours = awaitRows(pooled) { it.isNotEmpty() && it.size < 25 }
        assertEquals(7200, twoHours[1].first - twoHours[0].first)
        val minPrice = twoHours.first().second.last()
        WidgetPreferences.setListPoolMode(prefs, pooled.view.appWidgetId, WidgetPreferences.POOL_MODE_MAX)
        WidgetPreferences.setChartMode(prefs, bars.view.appWidgetId, WidgetPreferences.CHART_MODE_GRAPH)
        PriceCardReceiver.requestUpdate(context, ListWidget::class.java)
        PriceCardReceiver.requestUpdate(context, MainWidget::class.java)
        awaitRows(pooled) { it.size == twoHours.size && it.first().second.last() != minPrice }
        awaitRows(quarters) { prices(it).size == 191 && prices(it).first().endsWith(upcoming) }
        for (minutes in listOf(30, 60)) {
            WidgetPreferences.setListIncrementMinutes(prefs, pooled.view.appWidgetId, minutes)
            WidgetPreferences.setListPoolMode(prefs, pooled.view.appWidgetId, WidgetPreferences.POOL_MODE_AVERAGE)
            PriceCardReceiver.requestUpdate(context, ListWidget::class.java)
            awaitRows(pooled) { prices(it).size in (2880 / minutes - 2)..(2880 / minutes) }
        }
        awaitText(bars, "Smooth", price)
        awaitText(exact, "Exact")
        resize(exact, 380, 220)
        awaitText(exact, "Exact", price)
        resize(quarters, 320, 200)
        awaitText(quarters, price, "kr/kWh", fontSize = "kr/kWh" to 13)
        resize(quarters, 125, 105)
        awaitText(quarters, price, "kr/kWh", fontSize = "kr/kWh" to 11)
        prefs.edit().remove(PriceRepository.KEY_JSON_DATA).commit()
        PriceCardReceiver.requestUpdate(context, MainWidget::class.java)
        PriceCardReceiver.requestUpdate(context, ListWidget::class.java)
        awaitText(bars, context.getString(R.string.current_price_unavailable))
        awaitText(quarters, context.getString(R.string.current_price_unavailable))
    }

    @Test fun listDistinguishesRepeatedMarketHoursAndThePublicationBoundary() {
        val start = Instant.parse("2026-10-24T21:45:00Z")
        val json = JSONArray()
        repeat(20) { i ->
            json.put(JSONObject().put("time_start", start.plusSeconds(i * 900L).toString())
                .put("time_end", start.plusSeconds((i + 1) * 900L).toString())
                .put("price_per_kWh", i.toDouble()).put("currency", "SEK"))
        }
        prefs.edit().putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "SE")
            .putString(PriceRepository.KEY_JSON_DATA, json.toString()).commit()
        val list = PriceListGlanceWidget()
        val rows = list.forecastAt(context, 1, prefs, start)!!.blocks.flatten()
        assertEquals(19, rows.size)
        assertEquals(listOf("02:00 +02:00", "02:00 +01:00"), rows.map { it.time }.filter { it.startsWith("02:00") })
        assertEquals(19, rows.map { it.id }.distinct().size)
        assertEquals(context.getString(R.string.average_tomorrow_label), rows.first().day)
        assertTrue(list.forecastAt(context, 1, prefs, start.plusSeconds(19 * 900L))!!.blocks.isEmpty())
        assertNull(list.forecastAt(context, 1, prefs, start.plusSeconds(20 * 900L)))
    }

    @Test fun chartConfigurationPreviewsDraftAndOnlyPersistsOnDone() {
        val chart = bind(MainWidget::class.java, 300, 150)
        val id = chart.view.appWidgetId
        val stored = PriceRepository.getPreferences(context)
        WidgetPreferences.setChartMode(stored, id, WidgetPreferences.CHART_MODE_LINES)
        val launch = Intent(context, ConfigurationActivity::class.java)
            .putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        fun waitForPreview(scenario: ActivityScenario<ConfigurationActivity>, name: String) {
            val deadline = SystemClock.elapsedRealtime() + 10_000
            do {
                var rendered = false
                scenario.onActivity {
                    val images = ArrayList<View>()
                    it.window.decorView.findViewsWithText(images, name, View.FIND_VIEWS_WITH_CONTENT_DESCRIPTION)
                    rendered = images.filterIsInstance<ImageView>().any { image -> image.drawable != null && image.width > 0 }
                }
                if (rendered) return
                SystemClock.sleep(100)
            } while (SystemClock.elapsedRealtime() < deadline)
            fail("Configuration preview did not draw $name")
        }
        try {
            ActivityScenario.launch<ConfigurationActivity>(launch).use { scenario ->
                waitForPreview(scenario, "Exact")
                compose.onNodeWithText(context.getString(R.string.chart_graph)).performClick()
                waitForPreview(scenario, "Smooth")
            }
            assertEquals(WidgetPreferences.CHART_MODE_LINES, WidgetPreferences.getChartMode(stored, id))
            ActivityScenario.launch<ConfigurationActivity>(launch).use { scenario ->
                waitForPreview(scenario, "Exact")
                compose.onNodeWithText(context.getString(R.string.chart_bars)).performClick()
                waitForPreview(scenario, "Bar")
                compose.onNodeWithText(context.getString(R.string.done)).performClick()
            }
            assertEquals(WidgetPreferences.CHART_MODE_BARS, WidgetPreferences.getChartMode(stored, id))
        } finally {
            WidgetPreferences.clearWidgetPreferences(stored, id)
        }
    }

    private fun awaitRows(widget: Placed, matches: (List<Pair<Long, List<String>>>) -> Boolean): List<Pair<Long, List<String>>> {
        val deadline = SystemClock.elapsedRealtime() + 20_000
        var rows: List<Pair<Long, List<String>>>
        do {
            rows = onMain {
                fun children(view: View): Sequence<View> = sequence {
                    yield(view)
                    if (view is ViewGroup) for (i in 0 until view.childCount) yieldAll(children(view.getChildAt(i)))
                }
                val list = children(widget.view).filterIsInstance<ListView>().firstOrNull() ?: return@onMain emptyList()
                val adapter = list.adapter ?: return@onMain emptyList()
                (0 until adapter.count).map { index ->
                    val row = adapter.getView(index, null, list)
                    adapter.getItemId(index) to children(row).filterIsInstance<TextView>().map { it.text.toString() }.toList()
                }
            }
            if (matches(rows)) return rows
            SystemClock.sleep(200)
        } while (SystemClock.elapsedRealtime() < deadline)
        fail("Collection did not update. Rendered ${rows.size} rows, first ${rows.firstOrNull()}")
        return rows
    }

    private data class Placed(val view: AppWidgetHostView, var width: Int, var height: Int)

    private fun bind(receiver: Class<out PriceCardReceiver>, width: Int, height: Int, configure: (Int) -> Unit = {}): Placed {
        val id = host.allocateAppWidgetId()
        boundIds.add(id)
        configure(id)
        instrumentation.uiAutomation.adoptShellPermissionIdentity(Manifest.permission.BIND_APPWIDGET)
        try {
            assertTrue(manager.bindAppWidgetIdIfAllowed(id, ComponentName(context, receiver), options(width, height)))
        } finally {
            instrumentation.uiAutomation.dropShellPermissionIdentity()
        }
        return onMain { Placed(host.createView(context, id, manager.getAppWidgetInfo(id)), width, height) }
    }

    private fun options(width: Int, height: Int, vararg alternatives: SizeF) = Bundle().apply {
        val sizes = arrayListOf(SizeF(width.toFloat(), height.toFloat()), *alternatives)
        putParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES, sizes)
        putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, sizes.minOf { it.width }.toInt())
        putInt(AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH, sizes.maxOf { it.width }.toInt())
        putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, sizes.minOf { it.height }.toInt())
        putInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, sizes.maxOf { it.height }.toInt())
    }

    private fun resize(widget: Placed, width: Int, height: Int) {
        widget.width = width
        widget.height = height
        manager.updateAppWidgetOptions(widget.view.appWidgetId, options(width, height))
    }

    private fun awaitText(widget: Placed, vararg expected: String, fontSize: Pair<String, Int>? = null) {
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
                        if (child is ImageView && child.width > 0 && child.height > 0 && child.drawable != null) {
                            child.contentDescription?.let { add(it.toString()) }
                        }
                        if (child is TextView && child.layout != null && child.lineCount > 0) {
                            if (fontSize != null && child.text.toString() == fontSize.first) {
                                val px = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, fontSize.second.toFloat(), child.resources.displayMetrics)
                                if (kotlin.math.abs(child.textSize - px) > 1f) {
                                    add("wrong size: ${child.text} (${child.textSize}px, expected ${px}px)")
                                    return
                                }
                            }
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
