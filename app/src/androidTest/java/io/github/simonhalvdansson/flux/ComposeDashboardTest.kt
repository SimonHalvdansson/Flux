package io.github.simonhalvdansson.flux

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import dev.chrisbanes.haze.hazeSource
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
            FluxTheme {
                Box(
                    Modifier.fillMaxSize().hazeSource(LocalScene.current).background(Color.DarkGray)
                )
                CompositionLocalProvider(LocalSettings provides prefs) { body() }
            }
        }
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
    fun chartSettingsHaveSampleDataBeforePricesLoad() {
        settings(Sheet.Chart)
        ui.onNodeWithText(context.getString(R.string.settings_preview_sample)).assertIsDisplayed()
        ui.onNodeWithTag("price-chart").assertIsDisplayed()
        ui.onNodeWithText(context.getString(R.string.chart_graph)).performClick()
        ui.waitForIdle()
        assertEquals(1, prefs.getInt(CHART_MODE, -1))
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
        action.performClick()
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
