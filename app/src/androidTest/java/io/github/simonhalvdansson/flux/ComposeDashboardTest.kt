package io.github.simonhalvdansson.flux

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import dev.chrisbanes.haze.hazeSource
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.time.Instant
import java.time.ZoneId
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test

class ComposeDashboardTest {
    @get:Rule val ui = createComposeRule()
    private val context = InstrumentationRegistry.getInstrumentation().targetContext
    private val prefs = context.getSharedPreferences("dashboard-ui-test", Context.MODE_PRIVATE)
    private val market = Market("NO", "NO1")

    private fun screen(body: @Composable () -> Unit) {
        prefs
            .edit()
            .clear()
            .putString(PriceUpdateJobService.KEY_SELECTED_COUNTRY, "NO")
            .putString(PriceUpdateJobService.KEY_SELECTED_AREA, "NO1")
            .commit()
        ui.setContent {
            FluxTheme(prefs = prefs) {
                Box(
                    Modifier.fillMaxSize().hazeSource(LocalScene.current).background(Color.DarkGray)
                )
                body()
            }
        }
    }

    @Test
    fun galleryUsesTheRightSceneWhenReturningToACity() {
        var chosen: Scene? = null
        var preview = Scene.OSLO.ordinal
        screen {
            SceneGallery(preview, null, remember { SceneTilt() }, false, { preview = it }, {}) {
                chosen = it
            }
        }
        ui.onNodeWithText("Cities").assertIsSelected()
        ui.onNodeWithText("Oslo").assertIsDisplayed()
        ui.onNodeWithContentDescription("London").performClick()
        ui.onNodeWithText("London").assertIsDisplayed()
        ui.onNodeWithText("Energy").performClick()
        ui.onNodeWithContentDescription("Biogas").performClick()
        ui.onNodeWithText("Biogas").assertIsDisplayed()
        ui.runOnIdle { assertEquals(Scene.BIOGAS.ordinal, preview) }
        ui.onNodeWithText("Cities").performClick()
        ui.onNodeWithText("London").assertIsDisplayed()
        ui.onNodeWithTag("use-scene").performClick()
        ui.runOnIdle { assertEquals(Scene.LONDON, chosen) }
    }

    @Test
    fun norwayZonesAreAllVisibleWhenBergenIsSelected() {
        screen { MarketChoice(market.region, "NO5", true) { _, _ -> } }
        ui.onNodeWithText("NO5").performClick()
        for (area in market.region.getAreas()) ui.onNodeWithText(area.getLabel())
            .assertIsDisplayed()
        ui.onNodeWithText(market.region.getAreas().last().getLabel()).assertIsSelected()
        ui.onNodeWithTag("market-menu").performTouchInput { swipeUp() }
        ui.onNodeWithText(market.region.getAreas().first().getLabel()).assertIsDisplayed()
    }

    @Test
    fun swedishZoneMenuFitsItsLabels() {
        val sweden = Market("SE", "SE1")
        screen { MarketChoice(sweden.region, sweden.zone, true) { _, _ -> } }
        ui.onNodeWithText("SE1").performClick()
        val menu = ui.onNodeWithTag("market-menu").fetchSemanticsNode().boundsInRoot
        val root = ui.onRoot().fetchSemanticsNode().boundsInRoot
        assertTrue(menu.width < root.width * .7f)
        for (zone in sweden.region.getAreas()) ui.onNodeWithText(zone.getLabel()).assertIsDisplayed()
    }

    @Test
    fun longCountryMenuOpensAtTheSelectedMarket() {
        screen { MarketChoice(market.region, market.zone, false, full = true) { _, _ -> } }
        ui.onNodeWithText(market.region.getDisplayName()).performClick()
        ui.onNode(hasText(market.region.getDisplayName()) and isSelected()).assertIsDisplayed()
    }

    private fun settings(start: Sheet) {
        screen {
            var page by remember { mutableStateOf<Sheet?>(start) }
            SettingsOverlay(page, TransformOrigin.Center, market, emptyList()) { page = it }
        }
    }

    @Test
    fun estimateStaysEditableAndOnlySaveAppliesIt() {
        val key = GridFeePreferences.getPreferenceKey("NO", "NO1")
        val estimate = requireNotNull(GridFeeEstimate.find(context, "NO", "NO1"))
        val price = market.price(estimate.perKwh, prefs)
        settings(Sheet.Fee)
        fun applyAverage() {
            ui.onNodeWithText(
                    context.getString(R.string.fee_use_estimate, price, market.unit(prefs))
                )
                .performClick()
            ui.onNodeWithTag("fee").assertTextContains(price)
            assertFalse(prefs.contains(key))
        }
        applyAverage()
        ui.onNodeWithText(context.getString(android.R.string.cancel)).performClick()
        ui.onNodeWithText(context.getString(R.string.grid_fee_label))
            .performScrollTo()
            .performClick()
        applyAverage()
        val save = ui.onNodeWithText(context.getString(R.string.settings_save))
        ui.onNodeWithTag("fee").performTextReplacement("-1")
        save.performScrollTo().performClick()
        ui.onNodeWithText(context.getString(R.string.settings_fee_invalid)).assertExists()
        assertFalse(prefs.contains(key))
        ui.onNodeWithTag("fee").performTextReplacement("0,42")
        save.performScrollTo().performClick()
        ui.waitForIdle()
        assertEquals("0,42", prefs.getString(key, null))
    }

    @Test
    fun localSunlightKeepsTheFixedTimeVisibleButDisabled() {
        settings(Sheet.Lighting)
        ui.onNodeWithText(context.getString(R.string.light_fixed)).assertIsDisplayed()
        ui.onNodeWithContentDescription(context.getString(R.string.light_time))
            .assertIsDisplayed().assertIsNotEnabled()
    }

    @Test
    fun chartSettingsHaveSampleDataBeforePricesLoad() {
        settings(Sheet.Chart)
        ui.onNodeWithText(context.getString(R.string.settings_preview_sample)).assertIsDisplayed()
        ui.onNodeWithTag("price-chart").assertIsDisplayed()
        ui.onNodeWithText(context.getString(R.string.chart_graph)).performClick()
        ui.waitForIdle()
        assertEquals(1, prefs.getInt(CHART_MODE, -1))
        val hourly = ui.onNodeWithText(context.getString(R.string.settings_pool))
        hourly.assertDoesNotExist()
        ui.onNodeWithText(context.getString(R.string.chart_bars)).performClick()
        hourly.performScrollTo().assertIsDisplayed()
    }

    @Test
    fun hourlyOptionsKeepTheirLeftEdgeAndCollapseWithTheirGap() {
        var mode by mutableIntStateOf(0)
        screen {
            Column(Modifier.testTag("form"), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                ChartOptionsForm(mode, true, 0, { mode = it }, {}, {})
            }
        }
        val hourly = ui.onNodeWithText(context.getString(R.string.settings_pool))
        val form = ui.onNodeWithTag("form")
        val left = hourly.getUnclippedBoundsInRoot().left
        fun height() = form.getUnclippedBoundsInRoot().let { it.bottom - it.top }
        val expanded = height()
        ui.mainClock.autoAdvance = false
        ui.runOnIdle { mode = 1 }
        ui.mainClock.advanceTimeBy(160)
        val midway = height()
        ui.mainClock.advanceTimeBy(96)
        val lastFrame = height()
        ui.mainClock.advanceTimeBy(160)
        val collapsed = height()
        assertTrue(collapsed < midway && midway < expanded)
        assertTrue(lastFrame - collapsed < 3.dp)
        ui.runOnIdle { mode = 0 }
        ui.mainClock.advanceTimeBy(112)
        assertEquals(left, hourly.getUnclippedBoundsInRoot().left)
        ui.mainClock.autoAdvance = true
        assertEquals(expanded, height())
    }

    @Test
    fun aboutOpensTheBundledNoticeAndComesBack() {
        settings(Sheet.About)
        ui.onNodeWithContentDescription(context.getString(R.string.replay_icon)).assertIsDisplayed()
        ui.onNodeWithText(context.getString(R.string.licenses)).performScrollTo().performClick()
        ui.onNodeWithText("Haze").performScrollTo().performClick()
        ui.onNodeWithText(context.getString(R.string.license_project)).assertIsDisplayed()
        ui.onNodeWithContentDescription(context.getString(R.string.settings_back)).performClick()
        ui.onNodeWithText("Haze").assertIsDisplayed()
    }

    @Test
    fun chartSeriesInterpolatesAndCanReverseBeforeSettling() {
        var target by mutableStateOf(floatArrayOf(0f, 1f))
        lateinit var bars: State<FloatArray>
        ui.setContent { bars = animatedSeries(target, 310) }
        ui.mainClock.autoAdvance = false
        ui.runOnIdle { target = floatArrayOf(1f, 0f) }
        ui.mainClock.advanceTimeBy(140)
        val middle = bars.value[0]
        assertTrue(middle > 0f && middle < 1f)
        assertEquals(1f - middle, bars.value[1], .001f)
        ui.runOnIdle { target = floatArrayOf(0f, 1f) }
        ui.mainClock.advanceTimeBy(100)
        assertTrue(bars.value[0] > 0f && bars.value[0] < middle)
        ui.mainClock.advanceTimeBy(350)
        assertArrayEquals(target, bars.value, .001f)
        ui.mainClock.autoAdvance = true
    }

    @Test
    fun inspectionMovesAndClearsOutsidePlot() {
        val sample = MainWidgetRenderDataResolver.buildSampleEntries(market.region.getZoneId())
        screen {
            var selection by remember { mutableIntStateOf(-1) }
            Box(Modifier.fillMaxSize().pointerClear { selection = -1 }) {
                PriceCurve(sample, market, selection, { selection = it })
            }
        }
        val chart = ui.onNodeWithTag("price-chart")
        chart.performTouchInput { click(center) }
        val before = ui.onNodeWithTag("inspection").fetchSemanticsNode().boundsInRoot
        chart.performTouchInput { click(Offset(width * .9f, height * .45f)) }
        assertTrue(
            ui.onNodeWithTag("inspection").fetchSemanticsNode().boundsInRoot.left > before.left
        )
        ui.onRoot().performTouchInput { click(bottomCenter - Offset(0f, 100f)) }
        ui.onNodeWithTag("inspection").assertDoesNotExist()
    }

    @Test
    fun dailyDetailsKeepTheSelectedDayWhileDismissing() {
        val zone = market.region.getZoneId()
        val sample = MainWidgetRenderDataResolver.buildSampleEntries(zone)
        val date = sample.first().startTime.atZoneSameInstant(zone).toLocalDate()
        val days = (-1..1).map {
            AveragePriceSummaryResolver.resolveDay(sample, market.country, it, date, zone)
        }
        var index by mutableIntStateOf(-1)
        screen {
            val progress by predictiveExpansion(index >= 0, .4f) { index = -1 }
            DailySheet(days, index, market, progress) { index = -1 }
        }
        for (i in days.indices) {
            ui.runOnIdle { index = i }
            val title = ui.onNodeWithText(context.getString(days[i].titleResId))
            title.assertIsDisplayed()
            ui.mainClock.autoAdvance = false
            ui.onNodeWithContentDescription(context.getString(R.string.close_dialog)).performClick()
            ui.mainClock.advanceTimeBy(96)
            title.assertExists()
            ui.mainClock.autoAdvance = true
            title.assertDoesNotExist()
        }
    }

    @Test
    fun midnightBelongsToTheLastCoveredMarketDay() {
        val oslo = ZoneId.of("Europe/Oslo")
        val now = Instant.parse("2026-03-28T23:30:00Z")
        // The local day is only 23 hours long when daylight saving starts.
        assertEquals(
            context.getString(R.string.planner_midnight_tonight),
            PriceWindowFormatter.horizon(context, Instant.parse("2026-03-29T22:00:00Z"), oslo, now),
        )
        assertEquals(
            context.getString(R.string.planner_midnight_tomorrow),
            PriceWindowFormatter.horizon(context, Instant.parse("2026-03-30T22:00:00Z"), oslo, now),
        )
    }

    @Test
    fun backToNowVisitsIntermediateSlotsAndEndsLive() {
        var slot by mutableLongStateOf(900L)
        val updates = mutableListOf<Long>()
        screen {
            AtlasTime(if (slot == 0L) 90000L else slot, slot == 0L, 1L, 110L, 90000L) {
                updates.add(it)
                slot = it
            }
        }
        ui.onNodeWithText(context.getString(R.string.atlas_return_now)).performClick()
        ui.waitForIdle()
        assertTrue(updates.any { it in 1800L until 90000L })
        assertEquals(0L, updates.last())
    }

    @Test
    fun scrubbingDoesNotMoveTheTimelineWhenBackToNowAppears() {
        var time by mutableLongStateOf(0L)
        screen {
            AtlasTime(if (time == 0L) 4500L else time, time == 0L, 1L, 10L) { time = it }
        }
        val timeline = ui.onNodeWithTag("timeline")
        val before = timeline.fetchSemanticsNode().boundsInRoot
        timeline.performTouchInput { click(centerLeft) }
        val action = ui.onNodeWithText(context.getString(R.string.atlas_return_now))
        action.assertIsDisplayed()
        assertEquals(before, timeline.fetchSemanticsNode().boundsInRoot)
        ui.mainClock.autoAdvance = false
        action.performClick()
        ui.mainClock.advanceTimeBy(64)
        action.assertExists()
        ui.onNodeWithText(context.getString(R.string.atlas_nearest)).assertDoesNotExist()
        ui.mainClock.autoAdvance = true
        action.assertDoesNotExist()
        assertEquals(before, timeline.fetchSemanticsNode().boundsInRoot)
    }

    @Test
    fun timelineUpdatesBeforeReleaseAndCanReturnToLiveFromExpiredData() {
        var time by mutableLongStateOf(0L)
        screen {
            AtlasTime(if (time == 0L) 90000L else time, time == 0L, 1L, 10L) { time = it }
        }
        ui.onNodeWithText(context.getString(R.string.atlas_nearest)).performClick()
        ui.waitForIdle()
        assertEquals(9000L, time)
        val timeline = ui.onNodeWithTag("timeline")
        timeline.performTouchInput {
            down(centerRight)
            moveTo(center)
            moveTo(centerLeft)
        }
        ui.waitForIdle()
        assertEquals(900L, time)
        timeline.performTouchInput { up() }
        ui.onNodeWithText(context.getString(R.string.atlas_return_now)).performClick()
        ui.waitForIdle()
        assertEquals(0L, time)
    }
}
