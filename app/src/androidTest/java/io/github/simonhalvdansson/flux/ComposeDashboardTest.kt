package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.content.Context
import android.os.SystemClock
import android.view.MotionEvent
import androidx.compose.foundation.background
import androidx.compose.foundation.rememberScrollState
import androidx.compose.ui.Alignment
import androidx.navigationevent.DirectNavigationEventInput
import androidx.navigationevent.NavigationEvent
import androidx.navigationevent.compose.LocalNavigationEventDispatcherOwner
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.StateRestorationTester
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import dev.chrisbanes.haze.hazeSource
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import java.time.Instant
import java.time.ZoneId
import org.junit.Assert.*
import org.junit.Assume.assumeFalse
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
    fun citiesStartInThePriceAreaAndOnlyPreviewTheSuggestion() {
        var preview = Scene.ALPINE.ordinal
        screen {
            SceneGallery(Scene.ALPINE.ordinal, null, remember { SceneTilt() }, false,
                { preview = it }, {}) { _, _ -> fail("The user has not applied a city") }
        }
        ui.onNodeWithText("Cities").performClick()
        ui.onNodeWithText("Oslo").assertIsDisplayed()
        ui.runOnIdle { assertEquals(Scene.OSLO.ordinal, preview) }
        ui.onNodeWithTag("browse-cities").performClick()
        ui.onNodeWithTag("nearby-city").assertIsDisplayed()
    }

    @Test
    fun galleryUsesTheRightSceneWhenReturningToACity() {
        var chosen: Scene? = null
        var preview = Scene.OSLO.ordinal
        screen {
            SceneGallery(preview, null, remember { SceneTilt() }, false, { preview = it }, {}) { selected, _ ->
                chosen = selected
            }
        }
        ui.onNodeWithText("Cities").assertIsSelected()
        ui.onNodeWithText("Oslo").assertIsDisplayed()
        ui.onNodeWithContentDescription("London").performClick()
        ui.onNodeWithText("London").assertIsDisplayed()
        ui.onNodeWithText("Houses").performClick()
        ui.onNodeWithContentDescription("Lighthouse").performClick()
        ui.onNodeWithText("Lighthouse").assertIsDisplayed()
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
    fun cityIndexPreviewsADistantSceneWithoutCommittingIt() {
        val input = DirectNavigationEventInput()
        var preview = Scene.STOCKHOLM.ordinal
        var picked: Scene? = null
        screen {
            BackInput(input)
            SceneGallery(Scene.STOCKHOLM.ordinal, null, remember { SceneTilt() }, false,
                { preview = it }, { fail("Back should only close the index") }) { selected, _ ->
                picked = selected
            }
        }
        val browse = ui.onNodeWithTag("browse-cities")
        val list = ui.onNodeWithTag("city-index")
        browse.performClick()
        list.assertIsDisplayed()
        previewBack(input)
        ui.runOnIdle { input.backCancelled() }
        ui.onNodeWithTag("browse-stockholm").assertIsSelected()
        previewBack(input)
        ui.runOnIdle { input.backCompleted() }
        list.assertDoesNotExist()
        ui.runOnIdle { assertEquals(Scene.STOCKHOLM.ordinal, preview) }
        browse.performClick()
        list.performScrollToNode(hasTestTag("browse-zurich"))
        ui.onNodeWithTag("browse-zurich").performClick()
        list.assertDoesNotExist()
        ui.runOnIdle {
            assertEquals(Scene.ZURICH.ordinal, preview)
            assertNull(picked)
        }
        // A city that is not on the phone can only be downloaded, one that is can be used.
        if (!SceneStore.of(context).has(Scene.ZURICH)) {
            ui.onNodeWithTag("download-scene").assertIsDisplayed()
            ui.onNodeWithTag("use-scene").assertDoesNotExist()
            ui.onNodeWithTag("frame-scene").assertDoesNotExist()
        }
        browse.performClick()
        list.performScrollToNode(hasTestTag("browse-paris"))
        ui.onNodeWithTag("browse-paris").performClick()
        list.assertDoesNotExist()
        ui.onNodeWithTag("download-scene").assertDoesNotExist()
        ui.onNodeWithTag("use-scene").performClick()
        ui.runOnIdle { assertEquals(Scene.PARIS, picked) }
    }

    @Test
    fun aDownloadAsksFirstAndBackClosesThePanel() {
        val scene = Scene.ZURICH
        assumeFalse("Zürich is inside this APK", SceneStore.of(context).has(scene))
        val input = DirectNavigationEventInput()
        screen {
            BackInput(input)
            SceneGallery(scene.ordinal, null, remember { SceneTilt() }, false, {},
                { fail("Back should only close the panel") }) { _, _ -> fail("Nothing was chosen") }
        }
        val panel = ui.onNodeWithTag("scene-delivery")
        panel.assertDoesNotExist()
        ui.onNodeWithTag("download-scene").performClick()
        panel.assertIsDisplayed()
        previewBack(input)
        ui.runOnIdle { input.backCancelled() }
        panel.assertIsDisplayed()
        previewBack(input)
        ui.runOnIdle { input.backCompleted() }
        panel.assertDoesNotExist()
        ui.onNodeWithTag("download-scene").assertIsDisplayed()
    }

    @Test
    fun theDownloadPanelLeavesWithItsCity() {
        assumeFalse("Zürich is inside this APK", SceneStore.of(context).has(Scene.ZURICH))
        screen {
            SceneGallery(Scene.ZURICH.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, _ -> }
        }
        // A keyboard reaches the tabs behind the open panel. A finger and a screen reader don't.
        val houses = requireNotNull(
            ui.onNodeWithText("Houses").fetchSemanticsNode().config[SemanticsActions.OnClick].action
        )
        ui.onNodeWithTag("download-scene").performClick()
        ui.onNodeWithTag("scene-delivery").assertIsDisplayed()
        ui.onNodeWithText("Houses").assertDoesNotExist()
        ui.runOnIdle { houses() }
        ui.onNodeWithTag("scene-delivery").assertDoesNotExist()
        ui.onNodeWithText("Houses").assertIsSelected()
        ui.onNodeWithTag("use-scene").assertIsDisplayed()
    }

    @Test
    fun theDownloadPanelIsStillThereAfterARotation() {
        assumeFalse("Zürich is inside this APK", SceneStore.of(context).has(Scene.ZURICH))
        prefs.edit().clear().commit()
        val restore = StateRestorationTester(ui)
        restore.setContent {
            FluxTheme(prefs = prefs) {
                SceneGallery(Scene.ZURICH.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, _ -> }
            }
        }
        ui.onNodeWithTag("download-scene").performClick()
        restore.emulateSavedInstanceStateRestore()
        ui.onNodeWithTag("scene-delivery").assertIsDisplayed()
    }

    @Test
    fun aDownloadThatEndedUnseenIsNotOfferedForRemoval() {
        // Paris is always on the phone, as a city is that arrived while the gallery was being recreated.
        val store = SceneStore.of(context)
        var errand by mutableStateOf<Errand?>(Errand.Download)
        screen { DeliveryPanel(Scene.PARIS, store, errand, 1f, {}, { errand = null }) }
        ui.runOnIdle { assertNull(errand) }
        ui.onNodeWithText(context.getString(R.string.scene_remove_confirm)).assertDoesNotExist()
        // It is in no pack either, so there is nothing to count.
        ui.runOnIdle { errand = Errand.Removal }
        ui.onNodeWithText(context.getString(R.string.scene_remove_confirm)).assertIsDisplayed()
        assertEquals(0, store.size(Scene.PARIS))
    }

    @OptIn(ExperimentalTestApi::class)
    @Test
    fun cityIndexKeepsItsSelectedRowReachableOnShortScreens() {
        screen {
            DeviceConfigurationOverride(
                DeviceConfigurationOverride.ForcedSize(androidx.compose.ui.unit.DpSize(592.dp, 336.dp)) then
                    DeviceConfigurationOverride.FontScale(1.4f)
            ) {
                SceneGallery(Scene.LONDON.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, _ -> }
            }
        }
        ui.onNodeWithTag("browse-cities").performClick()
        ui.onNodeWithTag("browse-london").assertIsSelected().assertIsDisplayed()
        ui.onNodeWithTag("city-index").performScrollToNode(hasTestTag("browse-amsterdam"))
        ui.onNodeWithTag("browse-amsterdam").performClick()
        ui.onNodeWithText("Amsterdam").assertIsDisplayed()
        ui.onNodeWithTag("frame-scene").performClick()
        ui.onNodeWithTag("apply-framing").assertIsDisplayed()
    }

    @OptIn(ExperimentalTestApi::class)
    @Test
    fun galleryActionsLeaveRoomForThePageSelectorOnShortScreens() {
        screen {
            // 640 dp in landscape with 48 dp reserved for side navigation.
            DeviceConfigurationOverride(
                DeviceConfigurationOverride.ForcedSize(androidx.compose.ui.unit.DpSize(592.dp, 336.dp)) then
                    DeviceConfigurationOverride.FontScale(1.2f)
            ) {
                SceneGallery(Scene.SOLAR.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, _ -> }
            }
        }
        val pages = ui.onNodeWithTag("scene-pages").assertIsDisplayed().getUnclippedBoundsInRoot()
        val frame = ui.onNodeWithTag("frame-scene").assertIsDisplayed().getUnclippedBoundsInRoot()
        val apply = ui.onNodeWithTag("use-scene").assertIsDisplayed().getUnclippedBoundsInRoot()
        assertTrue(pages.right <= frame.left || pages.bottom <= frame.top)
        assertTrue(frame.right <= apply.left)
        ui.onNodeWithTag("frame-scene").performClick()
        ui.onNodeWithTag("apply-framing").assertIsDisplayed()
    }

    @Test
    fun twoFingerZoomAndDragApplyToTheChosenScene() {
        var saved: SceneFraming? = null
        screen {
            SceneGallery(Scene.BERLIN.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, frame ->
                saved = frame
            }
        }
        ui.onNodeWithTag("frame-scene").performClick()
        ui.onNodeWithTag("frame-gestures").performTouchInput {
            val near = Offset(width * .1f, 0f)
            val far = Offset(width * .34f, 0f)
            pinch(center - near, center + near, center - far, center + far)
            swipeLeft()
        }
        ui.runOnIdle { assertNull(saved) }
        ui.onNodeWithTag("apply-framing").performClick()
        ui.runOnIdle {
            val frame = requireNotNull(saved)
            assertEquals(2f, frame.lens, 0f)
            assertTrue(frame.portraitX < 0f || frame.landscapeX < 0f)
        }
    }

    private fun pickLens(name: String) {
        if (ui.onAllNodesWithTag("lens-menu").fetchSemanticsNodes().isNotEmpty())
            ui.onNodeWithTag("lens-menu").performClick()
        ui.onNodeWithText(name).performClick()
    }

    @Test
    fun framingStaysLocalUntilConfirmedAndRestoresPerScene() {
        screen {
            SceneGallery(Scene.LONDON.ordinal, null, remember { SceneTilt() }, false, {}, {}) { scene, frame ->
                AppearancePreferences.selectScene(prefs, scene, frame)
            }
        }
        ui.onNodeWithTag("frame-scene").performClick()
        pickLens("Wide")
        ui.onNodeWithText("Wide").assertIsDisplayed()
        ui.onNodeWithContentDescription("Cancel framing").performClick()
        ui.runOnIdle { assertEquals(Scene.ALPINE, AppearancePreferences.scene(prefs)) }
        ui.onNodeWithTag("frame-scene").performClick()
        ui.onNodeWithText("Standard").assertIsDisplayed()
        pickLens("Close")
        ui.onNodeWithTag("frame-gestures").performTouchInput { swipeLeft() }
        ui.onNodeWithText("Reset").performClick()
        ui.onNodeWithText("Standard").assertIsDisplayed()
        pickLens("Wide")
        ui.onNodeWithTag("apply-framing").performClick()
        ui.runOnIdle {
            assertEquals(Scene.LONDON, AppearancePreferences.scene(prefs))
            assertEquals(SceneFraming(0f), AppearancePreferences.framing(prefs, Scene.LONDON))
            assertEquals(SceneFraming.Standard, AppearancePreferences.framing(prefs, Scene.PARIS))
        }
    }

    @OptIn(ExperimentalTestApi::class)
    @Test
    fun compactLensMenuPreservesAnUnsavedFrameAcrossRecreation() {
        prefs.edit().clear().commit()
        val restore = StateRestorationTester(ui)
        var applied: SceneFraming? = null
        restore.setContent {
            DeviceConfigurationOverride(DeviceConfigurationOverride.FontScale(1.5f)) {
                FluxTheme(prefs = prefs) {
                    Box(Modifier.width(302.dp).fillMaxHeight()) {
                        SceneGallery(Scene.PARIS.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, frame ->
                            applied = frame
                        }
                    }
                }
            }
        }
        ui.onNodeWithTag("frame-scene").performClick()
        ui.onNodeWithTag("lens-menu").performClick()
        ui.onNodeWithText("Close").performClick()
        ui.onNodeWithTag("frame-gestures").performTouchInput { swipeLeft() }
        restore.emulateSavedInstanceStateRestore()
        ui.onNodeWithText("Close").assertIsDisplayed()
        ui.runOnIdle { assertNull(applied) }
        ui.onNodeWithTag("apply-framing").performClick()
        ui.runOnIdle {
            val frame = requireNotNull(applied)
            assertEquals(2f, frame.lens, 0f)
            assertTrue(frame.portraitX < 0f || frame.landscapeX < 0f)
        }
    }

    @Test
    fun changingCountryOffersItsZonesOnce() {
        var target by mutableStateOf(market)
        val sweden = Market("SE", "SE1")
        screen {
            Header(target, false, {}) { code, area -> target = Market(code, area) }
        }
        ui.onNodeWithText(market.region.getDisplayName()).performClick()
        ui.onNode(hasScrollAction() and hasAnyAncestor(hasTestTag("market-menu")))
            .performScrollToNode(hasText(sweden.region.getDisplayName()))
        val menu = ui.onNodeWithTag("market-menu")
        val initial = menu.fetchSemanticsNode()
        val start = initial.boundsInRoot
        ui.mainClock.autoAdvance = false
        ui.onNodeWithText(sweden.region.getDisplayName()).performClick()
        ui.waitForIdle()
        ui.mainClock.advanceTimeBy(112)
        val middle = menu.fetchSemanticsNode().boundsInRoot
        ui.mainClock.autoAdvance = true
        val end = menu.fetchSemanticsNode()
        assertEquals(initial.id, end.id)
        assertTrue(middle.height < start.height && middle.height > end.boundsInRoot.height)
        assertTrue(middle.left > start.left)
        val area = sweden.region.getAreas().last()
        ui.onNodeWithText(area.getLabel()).assertIsDisplayed().performClick()
        ui.onNodeWithTag("market-menu").assertDoesNotExist()
        ui.runOnIdle { assertEquals(Market("SE", area.getCode()), target) }
    }

    @Composable
    private fun BackInput(input: DirectNavigationEventInput) {
        val dispatcher = requireNotNull(LocalNavigationEventDispatcherOwner.current).navigationEventDispatcher
        DisposableEffect(dispatcher) {
            dispatcher.addInput(input)
            onDispose { dispatcher.removeInput(input) }
        }
    }

    private fun previewBack(input: DirectNavigationEventInput) {
        ui.runOnIdle {
            input.backStarted(NavigationEvent())
            input.backProgressed(NavigationEvent(progress = .66f))
        }
        ui.waitForIdle()
    }

    @Test
    fun frameCloseKeepsTheEditorComposedDuringTheReturn() {
        screen {
            SceneGallery(Scene.ALPINE.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, _ -> }
        }
        val frame = ui.onNodeWithTag("frame-scene")
        frame.performClick()
        ui.onNodeWithTag("frame-gestures").assertIsDisplayed()
        ui.mainClock.autoAdvance = false
        ui.onNodeWithContentDescription(context.getString(R.string.scene_frame_cancel)).performClick()
        ui.mainClock.advanceTimeBy(96)
        ui.onNodeWithTag("frame-gestures").assertExists()
        ui.mainClock.autoAdvance = true
        frame.assertIsDisplayed()
        ui.onNodeWithTag("frame-gestures").assertDoesNotExist()
    }

    @Test
    fun frameBackCancellationKeepsDraftAndCommitDiscardsIt() {
        val input = DirectNavigationEventInput()
        screen {
            BackInput(input)
            SceneGallery(Scene.CITY.ordinal, null, remember { SceneTilt() }, false, {}, {}) { _, _ -> }
        }
        ui.onNodeWithText("Houses").assertIsSelected()
        ui.onNodeWithTag("frame-scene").performClick()
        pickLens("Close")
        val top = ui.onNodeWithContentDescription(context.getString(R.string.scene_frame_cancel))
        val bottom = ui.onNodeWithTag("apply-framing")
        val statusEdge = top.getUnclippedBoundsInRoot().top
        val navigationEdge = bottom.getUnclippedBoundsInRoot().bottom
        previewBack(input)
        assertTrue(top.getUnclippedBoundsInRoot().top >= statusEdge)
        assertTrue(bottom.getUnclippedBoundsInRoot().bottom <= navigationEdge)
        ui.runOnIdle { input.backCancelled() }
        ui.onNodeWithText("Close").assertIsDisplayed()
        previewBack(input)
        ui.runOnIdle { input.backCompleted() }
        ui.onNodeWithTag("frame-scene").assertIsDisplayed().performClick()
        ui.onNodeWithText("Standard").assertIsDisplayed()
    }

    private fun outlookScreen(state: OutlookState, input: DirectNavigationEventInput): android.view.View {
        lateinit var view: android.view.View
        val zone = market.region.getZoneId()
        val rows = MainWidgetRenderDataResolver.buildSampleEntries(zone)
        val date = rows.first().startTime.atZoneSameInstant(zone).toLocalDate()
        val days = (-1..1).map { AveragePriceSummaryResolver.resolveDay(rows, market.country, it, date, zone) }
        val quote = QuoteFrame(market, rows, rows.first(), days)
        screen {
            view = androidx.compose.ui.platform.LocalView.current
            BackInput(input)
            var day by remember { mutableIntStateOf(-1) }
            val origin = remember { DayTransition() }
            val data = OutlookData(quote, rows.first().startTime.toInstant(), false, origin) { day = it }
            val expansion = state.expansion(day < 0)
            val hide = state.hideProgress()
            val progress by predictiveExpansion(day >= 0, .9f) { day = -1 }
            Column(
                Modifier.fillMaxSize().padding(16.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Bottom,
            ) {
                OutlookSlot(state, 320.dp, 164.dp, false, false)
                Dock(state, hide, state::press)
            }
            DashboardOutlook(state, data, rememberScrollState(), expansion, hide, false)
            DailySheet(days, day, market, progress, origin) { day = -1 }
        }
        return ui.runOnIdle { view }
    }

    @Test
    fun swipesPageAndHideWhileDockButtonsCanToggleAndReopen() {
        val state = OutlookState()
        outlookScreen(state, DirectNavigationEventInput())
        val card = ui.onNodeWithTag("outlook")
        val plan = ui.onNodeWithContentDescription(context.getString(R.string.dashboard_plan_tab))
        ui.onNodeWithTag("price-chart").performTouchInput { swipeLeft() }
        plan.assertIsSelected()
        card.performTouchInput { swipeLeft() }
        ui.runOnIdle { assertEquals(2, state.tab) }
        card.performTouchInput { swipeRight() }
        plan.assertIsSelected()
        plan.performClick()
        plan.assertIsNotSelected()
        card.assertDoesNotExist()
        plan.performClick()
        card.assertIsDisplayed().performTouchInput { swipeDown() }
        card.assertDoesNotExist()
        plan.assertIsNotSelected()
        ui.onNodeWithContentDescription(context.getString(R.string.dashboard_prices_tab)).performClick()
        ui.onNodeWithTag("price-chart").assertIsDisplayed()
    }

    @Test
    fun draggingPastTheFirstPageLeavesTheCardInPlaceForAndroidOverscroll() {
        val state = OutlookState()
        val view = outlookScreen(state, DirectNavigationEventInput())
        val card = ui.onNodeWithTag("outlook")
        val node = card.fetchSemanticsNode()
        val start = node.boundsInRoot
        // Android's stretch redraws until UP, so Espresso cannot become idle
        // between MOVE and UP. Dispatch to the same Compose view throughout.
        val down = SystemClock.uptimeMillis()
        fun send(action: Int, elapsed: Long, dx: Float) {
            val event = MotionEvent.obtain(down, down + elapsed, action, start.center.x + dx, start.center.y, 0)
            try {
                assertTrue(view.dispatchTouchEvent(event))
            } finally {
                event.recycle()
            }
        }
        val pull = start.width * .32f
        ui.runOnUiThread {
            send(MotionEvent.ACTION_DOWN, 0, 0f)
            send(MotionEvent.ACTION_MOVE, 80, pull)
        }
        ui.mainClock.advanceTimeBy(32)
        ui.runOnUiThread {
            try {
                assertEquals(0f, state.slide, 0f)
                assertEquals(start.left, node.boundsInRoot.left, 1f)
            } finally {
                send(MotionEvent.ACTION_UP, 112, pull)
            }
        }
        ui.runOnIdle { assertEquals(0, state.tab) }
        card.performTouchInput { swipeLeft() }
        ui.runOnIdle { assertEquals(1, state.tab) }
    }

    @Test
    fun shortPullMovesOneCardWithTheFingerAndCancelRestoresIt() {
        val state = OutlookState()
        outlookScreen(state, DirectNavigationEventInput())
        val card = ui.onNodeWithTag("outlook")
        val initial = card.fetchSemanticsNode().boundsInRoot
        val pull = with(ui.density) { 46.dp.toPx() }
        ui.onRoot().performTouchInput {
            down(initial.center)
            moveBy(Offset(0f, -pull), 80)
        }
        val sheet = ui.onNodeWithTag("outlook-sheet")
        val moved = initial.top - sheet.fetchSemanticsNode().boundsInRoot.top
        assertTrue(moved in (pull * .4f)..(pull + 1f))
        ui.onAllNodesWithTag("price-chart", useUnmergedTree = true).assertCountEquals(1)
        ui.onRoot().performTouchInput { cancel() }
        assertEquals(initial, card.fetchSemanticsNode().boundsInRoot)
        sheet.assertDoesNotExist()
        val indicator = ui.onNodeWithTag("dock-indicator")
        val selected = indicator.fetchSemanticsNode().boundsInRoot
        ui.onRoot().performTouchInput {
            down(initial.center)
            moveBy(Offset(0f, pull), 80)
        }
        val shrinking = card.fetchSemanticsNode().boundsInRoot
        assertEquals(initial.bottom, shrinking.bottom, 1f)
        assertTrue(shrinking.height < initial.height)
        assertTrue(indicator.fetchSemanticsNode().boundsInRoot.width < selected.width)
        ui.onRoot().performTouchInput { cancel() }
        assertEquals(initial, card.fetchSemanticsNode().boundsInRoot)
        assertEquals(selected, indicator.fetchSemanticsNode().boundsInRoot)
    }

    @Test
    fun pullingAnOpeningSheetBackDownStartsWhereTheGlassIs() {
        val state = OutlookState()
        outlookScreen(state, DirectNavigationEventInput())
        ui.mainClock.autoAdvance = false
        ui.runOnIdle { state.settleAt(PanelLevel.Details) }
        ui.waitForIdle()
        ui.mainClock.advanceTimeBy(128)
        val sheet = ui.onNodeWithTag("outlook-sheet")
        val start = sheet.fetchSemanticsNode().boundsInRoot
        val startLevel = state.displayedLevel
        val pull = with(ui.density) { 38.dp.toPx() }
        ui.onRoot().performTouchInput {
            down(start.center)
            moveBy(Offset(0f, pull), 64)
        }
        ui.waitForIdle()
        ui.mainClock.advanceTimeBy(32)
        val top = sheet.fetchSemanticsNode().boundsInRoot.top
        assertTrue(
            "Drag moved from ${start.top} to $top over $pull px. Fraction $startLevel to ${state.displayedLevel}",
            top > start.top && top <= start.top + pull + 1f,
        )
        ui.onRoot().performTouchInput { cancel() }
        ui.mainClock.autoAdvance = true
        sheet.assertIsDisplayed()
    }

    @Test
    fun reopeningADifferentPagePlacesTheIndicatorAtThePressedButtonImmediately() {
        outlookScreen(OutlookState(), DirectNavigationEventInput())
        ui.onNodeWithContentDescription(context.getString(R.string.dashboard_prices_tab)).performClick()
        ui.onNodeWithTag("outlook").assertDoesNotExist()
        val daily = ui.onNodeWithContentDescription(context.getString(R.string.dashboard_daily_tab))
        val destination = daily.fetchSemanticsNode().boundsInRoot.center.x
        ui.mainClock.autoAdvance = false
        daily.performClick()
        ui.waitForIdle()
        ui.mainClock.advanceTimeBy(64)
        val indicator = ui.onNodeWithTag("dock-indicator").fetchSemanticsNode().boundsInRoot
        assertEquals(destination, indicator.center.x, 2f)
        ui.mainClock.autoAdvance = true
        daily.assertIsSelected()
    }

    @Test
    fun holdingTheChartLetsYouInspectWithoutPaging() {
        val state = OutlookState()
        outlookScreen(state, DirectNavigationEventInput())
        val chart = ui.onNodeWithTag("price-chart")
        chart.performTouchInput { down(center) }
        ui.mainClock.advanceTimeBy(InspectHoldMillis + 32)
        ui.onNodeWithTag("inspection").assertIsDisplayed()
        chart.performTouchInput {
            advanceEventTime(InspectHoldMillis + 32)
            moveTo(centerLeft + Offset(60f, 0f))
            up()
        }
        ui.runOnIdle {
            assertEquals(0, state.tab)
            assertTrue(state.inspection >= 0)
        }
    }

    @Test
    fun expandCollapseAndPredictiveDayShareTheSelectedRow() {
        val input = DirectNavigationEventInput()
        val state = OutlookState()
        outlookScreen(state, input)
        for (i in 0..2) {
            ui.runOnIdle { state.show(i) }
            ui.onNodeWithTag("outlook").performTouchInput { swipeUp() }
            val sheet = ui.onNodeWithTag("outlook-sheet")
            sheet.assertIsDisplayed()
            if (i == 2) {
                val row = ui.onNode(hasTestTag("day-1") and hasAnyAncestor(hasTestTag("outlook-sheet")))
                val start = row.fetchSemanticsNode().boundsInRoot
                row.performClick()
                val dialog = ui.onNodeWithTag("day-sheet")
                val end = dialog.fetchSemanticsNode().boundsInRoot
                previewBack(input)
                val middle = dialog.fetchSemanticsNode().boundsInRoot
                assertTrue(middle.height > start.height && middle.height < end.height)
                ui.runOnIdle { input.backCancelled() }
                assertEquals(end, dialog.fetchSemanticsNode().boundsInRoot)
                previewBack(input)
                ui.runOnIdle { input.backCompleted() }
                dialog.assertDoesNotExist()
                sheet.assertIsDisplayed()
            }
            sheet.performTouchInput { swipeDown() }
            sheet.assertDoesNotExist()
            ui.onNodeWithTag("outlook").assertIsDisplayed()
            ui.runOnIdle { assertEquals(PanelLevel.Overview, state.level) }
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
    fun rendererSwitchPicksUpThePreviewChoiceUntilChanged() {
        settings(Sheet.General)
        ui.runOnIdle {
            prefs.edit().putBoolean("copenhagen_real_time_3d", false).commit()
            AppearancePreferences.selectScene(prefs, Scene.LISBON, SceneFraming.Standard)
        }
        val option = ui.onNodeWithText(context.getString(R.string.scenes_3d))
        option.performScrollTo().assertIsOff().performClick()
        option.assertIsOn()
        ui.runOnIdle {
            assertTrue(prefs.getBoolean(AppearancePreferences.SCENES_3D, false))
            assertTrue(AppearancePreferences.usesModel(prefs))
        }
    }

    @Test
    fun oneRendererSwitchFollowsAllScenesAndKeepsTheirSavedFrames() {
        val frame = SceneFraming(lens = 1.5f, portraitX = .04f)
        settings(Sheet.General)
        val option = ui.onNodeWithText(context.getString(R.string.scenes_3d))
        option.performScrollTo().assertIsOn().performClick()
        option.assertIsOff()
        ui.runOnIdle {
            AppearancePreferences.selectScene(prefs, Scene.COPENHAGEN, frame)
            assertFalse(AppearancePreferences.usesModel(prefs))
        }
        option.assertIsOff()
        ui.runOnIdle {
            AppearancePreferences.selectScene(prefs, Scene.PARIS, SceneFraming.Standard)
        }
        option.performScrollTo().assertIsOff().performClick()
        option.assertIsOn()
        ui.runOnIdle {
            AppearancePreferences.selectScene(prefs, Scene.WIND, SceneFraming.Standard)
            assertTrue(AppearancePreferences.usesModel(prefs))
            assertEquals(frame, AppearancePreferences.framing(prefs, Scene.COPENHAGEN))
        }
        option.assertIsOn()
    }

    @Test
    fun settingsMorphFollowsBackAndReturnsToTheSameButton() {
        val input = DirectNavigationEventInput()
        screen {
            var page by remember { mutableStateOf<Sheet?>(null) }
            BackInput(input)
            SettingsOverlay(page, TransformOrigin(.85f, .1f), market, emptyList()) { page = it }
        }
        val button = ui.onNodeWithTag("settings")
        val panel = ui.onNodeWithTag("settings-surface")
        val anchor = button.fetchSemanticsNode().boundsInRoot
        button.performClick()
        val open = panel.fetchSemanticsNode().boundsInRoot
        previewBack(input)
        val part = panel.fetchSemanticsNode().boundsInRoot
        assertTrue(part.width > anchor.width && part.width < open.width)
        assertTrue(part.height > anchor.height && part.height < open.height)
        ui.runOnIdle { input.backCancelled() }
        assertEquals(open, panel.fetchSemanticsNode().boundsInRoot)
        previewBack(input)
        ui.runOnIdle { input.backCompleted() }
        panel.assertDoesNotExist()
        assertEquals(anchor, button.fetchSemanticsNode().boundsInRoot)
    }

    @Test
    fun settingsOnlyReturnsToItsButtonOnceWhenClosing() {
        val progress = mutableListOf<Float>()
        screen {
            var page by remember { mutableStateOf<Sheet?>(Sheet.General) }
            SettingsOverlay(page, TransformOrigin(.85f, .1f), market, emptyList(), reveal = {
                progress.add(it)
            }) { page = it }
        }
        ui.onNodeWithContentDescription(context.getString(R.string.settings_back)).performClick()
        ui.onNodeWithTag("settings").assertIsDisplayed()
        ui.runOnIdle {
            assertEquals(1f, progress.first(), 0f)
            assertEquals(0f, progress.last(), 0f)
            assertTrue("Settings bounced on close: $progress", progress.zipWithNext().all { (a, b) -> b <= a })
        }
    }

    @Test
    fun settingsSubpageRestoresOnBackCancellationAndReturnsOnCommit() {
        val input = DirectNavigationEventInput()
        screen {
            var page by remember { mutableStateOf<Sheet?>(Sheet.General) }
            BackInput(input)
            SettingsOverlay(page, TransformOrigin.Center, market, emptyList()) { page = it }
        }
        val about = ui.onNodeWithText(context.getString(R.string.about_button_label))
        val licenses = ui.onNodeWithText(context.getString(R.string.licenses))
        about.performScrollTo().performClick()
        licenses.performScrollTo().assertIsDisplayed()
        val surface = ui.onNodeWithTag("settings-surface")
        val original = surface.fetchSemanticsNode().boundsInRoot
        previewBack(input)
        ui.runOnIdle { input.backCancelled() }
        licenses.assertIsDisplayed()
        assertEquals(original, surface.fetchSemanticsNode().boundsInRoot)
        previewBack(input)
        ui.runOnIdle { input.backCompleted() }
        licenses.assertDoesNotExist()
        about.performScrollTo().assertIsDisplayed()
    }

    @Test
    fun mapSelectsOnFingerUpWithoutWaitingForDoubleTapTimeout() {
        // Preload the real atlas so the view can aim at Germany before the gesture.
        val atlas = GlobeAtlas.load(context).get(10, java.util.concurrent.TimeUnit.SECONDS)
        lateinit var globe: MarketGlobeView
        var selected: String? = null
        screen {
            AndroidView(
                factory = { ctx ->
                    MarketGlobeView(ctx).also {
                        globe = it
                        it.setCountryColors(mapOf("DE" to 0xff224488.toInt()))
                        it.setOnCountrySelectedListener { code -> selected = code }
                        it.focusCountry("DE", false)
                    }
                },
                modifier = Modifier.fillMaxSize(),
            )
        }
        ui.runOnIdle {
            assertTrue(atlas.countries.containsKey("DE"))
            val now = SystemClock.uptimeMillis()
            fun send(action: Int, delay: Long) {
                val event = MotionEvent.obtain(now, now + delay, action, globe.width / 2f, globe.height / 2f, 0)
                try {
                    globe.dispatchTouchEvent(event)
                } finally {
                    event.recycle()
                }
            }
            send(MotionEvent.ACTION_DOWN, 0)
            assertNull(selected)
            send(MotionEvent.ACTION_UP, 32)
            assertEquals("DE", selected)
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
        ui.waitForIdle()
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
        ui.waitForIdle()
        ui.mainClock.advanceTimeBy(140)
        val middle = bars.value[0]
        assertTrue(middle > 0f && middle < 1f)
        assertEquals(1f - middle, bars.value[1], .001f)
        ui.runOnIdle { target = floatArrayOf(0f, 1f) }
        ui.waitForIdle()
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
    fun restoredDailyDialogTargetsTheNewPositionOfTheSameRow() {
        val zone = market.region.getZoneId()
        val rows = MainWidgetRenderDataResolver.buildSampleEntries(zone)
        val date = rows.first().startTime.atZoneSameInstant(zone).toLocalDate()
        val days = (-1..1).map { AveragePriceSummaryResolver.resolveDay(rows, market.country, it, date, zone) }
        val restore = StateRestorationTester(ui)
        var width by mutableStateOf(1f)
        lateinit var transition: DayTransition
        restore.setContent {
            FluxTheme(prefs = prefs) {
                var day by rememberSaveable { mutableIntStateOf(-1) }
                transition = remember(market) { DayTransition(day) }
                val progress by predictiveExpansion(day >= 0, .9f) { day = -1 }
                Box(Modifier.fillMaxSize().hazeSource(LocalScene.current))
                Box(Modifier.fillMaxWidth(width)) {
                    DailyRows(days, market, transition = transition) { day = it }
                }
                DailySheet(days, day, market, progress, transition) { day = -1 }
            }
        }
        val row = ui.onNodeWithTag("day-1")
        val original = row.fetchSemanticsNode().boundsInRoot
        row.performClick()
        ui.onNodeWithTag("day-sheet").assertIsDisplayed()
        ui.runOnIdle { width = .8f }
        restore.emulateSavedInstanceStateRestore()
        ui.onNodeWithTag("day-sheet").assertIsDisplayed()
        val current = row.fetchSemanticsNode().boundsInRoot
        ui.runOnIdle {
            assertTrue(current.width < original.width)
            assertEquals(1, transition.index)
            assertEquals(current, transition.origin)
        }
        ui.onNodeWithContentDescription(context.getString(R.string.close_dialog)).performClick()
        row.assertIsDisplayed()
        ui.runOnIdle { assertEquals(-1, transition.index) }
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
