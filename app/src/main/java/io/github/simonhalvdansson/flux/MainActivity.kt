package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.content.Intent
import android.content.SharedPreferences
import android.os.Bundle
import android.os.SystemClock
import android.view.ViewTreeObserver
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.zIndex
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.core.view.WindowCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.lifecycleScope
import androidx.lifecycle.repeatOnLifecycle
import dev.chrisbanes.haze.hazeSource
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import io.github.simonhalvdansson.flux.PriceFetcher.PriceEntry
import java.io.IOException
import java.time.Instant
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull

class MainActivity : ComponentActivity() {
    companion object {
        const val EXTRA_DISABLE_CHART_ANIMATION =
            "io.github.simonhalvdansson.flux.extra.DISABLE_CHART_ANIMATION"
    }

    private var route by mutableStateOf<Intent?>(null)
    @Volatile private var opening: OpeningScene? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        if (
            !PriceRepository.getPreferences(this)
                .getBoolean(PriceRepository.WELCOME_CONFIRMED, false)
        ) {
            startActivity(
                Intent(intent)
                    .setClass(this, WelcomeActivity::class.java)
                    .addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP)
            )
            finish()
            return
        }
        // Resolve the local sky and start decoding in parallel with cold Compose
        // startup. The normal renderer can join this decode or proceed on its own.
        val config = resources.configuration
        val wide = DashboardLayout(config.screenWidthDp.dp, config.screenHeightDp.dp, config.fontScale).wide
        lifecycleScope.launch(Dispatchers.IO) {
            val context = applicationContext
            val prefs = PriceRepository.getPreferences(context)
            val country = PriceRepository.getSelectedCountryCode(context, prefs)
            val area = PriceRepository.getSelectedArea(prefs, country)
            val light = AppearancePreferences.fixedMinutes(prefs)?.let { HillsideLight.fixed(it) } ?: try {
                val city = GlobeAtlas.marketLocation(context, country, area) ?: return@launch
                HillsideLight.at(Instant.now(), city.latitude, city.longitude)
            } catch (_: IOException) {
                return@launch
            }
            val stills = GalleryStills(context, light.nearest, wide)
            opening = OpeningScene(light, wide, stills)
            stills.load(AppearancePreferences.scene(prefs))
        }
        PriceUpdateScheduler.schedulePriceUpdateJob(this)
        if (savedInstanceState == null) route = intent
        // The chart's position is measured in the first layout. Give Compose
        // the next pass to place it over the still before Android reveals the
        // window. Never block the splash on network, Play delivery or EGL.
        var composed = false
        var firstFrame by mutableStateOf(true)
        val decor = window.decorView
        decor.viewTreeObserver.addOnPreDrawListener(object : ViewTreeObserver.OnPreDrawListener {
            private var deadline = 0L
            override fun onPreDraw(): Boolean {
                val now = SystemClock.uptimeMillis()
                if (deadline == 0L) deadline = now + 350
                if (!composed && now < deadline) {
                    decor.postInvalidateOnAnimation()
                    return false
                }
                decor.viewTreeObserver.removeOnPreDrawListener(this)
                opening = null
                if (decor.isHardwareAccelerated) {
                    decor.viewTreeObserver.registerFrameCommitCallback { firstFrame = false }
                } else decor.post { firstFrame = false }
                return true
            }
        })
        setContent {
            CompositionLocalProvider(LocalFirstFrame provides firstFrame) {
                FluxTheme(regional = true, initialLight = opening?.light) {
                    Dashboard(route, opening = opening, onSceneDrawn = { composed = true }) { route = null }
                }
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        route = intent
    }
}

internal class OpeningScene(val light: HillsideLight, val wide: Boolean, val stills: GalleryStills)

internal data class Market(val country: String, val zone: String) {
    val region = requireNotNull(RegionConfig.getCountry(country))

    fun unit(prefs: SharedPreferences) = PriceDisplayUtils.getUnitText(country, prefs)

    fun price(value: Double, prefs: SharedPreferences) =
        PriceDisplayUtils.formatPrice(value, country, prefs)
}

@Composable
internal fun ComponentActivity.Dashboard(
    route: Intent?,
    // The framing editor supplies the background, gesture layer and controls.
    // Reuse the real price and chart layout without starting another data refresh.
    preview: Scene? = null,
    opening: OpeningScene? = null,
    onSceneDrawn: (() -> Unit)? = null,
    handled: () -> Unit,
) {
    val prefs = LocalSettings.current
    val version = LocalVersion.current
    val code = PriceRepository.getSelectedCountryCode(this, prefs)
    val market = Market(code, PriceRepository.getSelectedArea(prefs, code))
    val scene = preview ?: AppearancePreferences.scene(prefs)
    val frameSettings = remember(scene, version) { AppearancePreferences.framing(prefs, scene) }
    val night = LocalNight.current
    val store = SceneStore.of(this)
    if (preview == null) LaunchedEffect(scene) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) { store.restore(scene) }
    }
    val tilt = remember { SceneTilt() }
    var clock by remember { mutableStateOf(Instant.now()) }
    var retry by remember { mutableIntStateOf(0) }
    var loading by remember(market) { mutableStateOf(preview == null) }
    var page by rememberSaveable { mutableStateOf<Sheet?>(null) }
    val settingsPosition = remember { SeekableTransitionState(page) }
    // Save updates preferences immediately. Hold the dashboard's pricing key until the
    // editor has left, so rebuilding the chart and daily summaries doesn't compete with Back.
    val feeKey =
        if (page == Sheet.Fee || settingsPosition.currentState == Sheet.Fee)
            remember(prefs, market) { GridFeePreferences.getSavedGridFee(prefs, code) }
        else GridFeePreferences.getSavedGridFee(prefs, code)
    val rows =
        remember(
            market,
            prefs.getString(PriceRepository.KEY_JSON_DATA, null),
            prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true),
            prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false),
            feeKey,
        ) {
            CurrentPriceResolver.getAdjustedEntries(this, prefs)
        }
    val latestRows by rememberUpdatedState(rows)
    LaunchedEffect(market, retry) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            var first = loading
            while (true) {
                clock = Instant.now()
                if (preview == null && (first || CurrentPriceResolver.findCurrentEntry(latestRows) == null)) {
                    first = false
                    loading = true
                    withContext(Dispatchers.IO) {
                        PriceRepository.refreshCachedPrices(applicationContext)
                    }
                    // Let the preference listener deliver the new document before
                    // switching the placeholder from loading to unavailable.
                    withFrameNanos {}
                    clock = Instant.now()
                    loading = false
                }
                delay(900250L - System.currentTimeMillis() % 900000L)
            }
        }
    }
    var day by rememberSaveable(market) { mutableIntStateOf(-1) }
    val outlookState = rememberSaveable(saver = OutlookState.saver) {
        OutlookState(if (route?.action == PlanWidget.ACTION_SHOW_PLANNER) 1 else 0)
    }
    val dayTransition = remember(market) { DayTransition(day) }
    var expanded by rememberSaveable { mutableStateOf(false) }
    val scroll = rememberScrollState()
    val top = rememberScrollState()
    val density = LocalDensity.current
    // Reveal the breakdown on short displays without scrolling the interval control away.
    LaunchedEffect(expanded) {
        if (expanded) {
            delay(290)
            if (top.canScrollForward && top.value == 0 && !top.isScrollInProgress)
                top.animateScrollTo(
                    minOf(top.maxValue, with(density) { 94.dp.roundToPx() }),
                    tween(270),
                )
        }
    }
    var anchor by remember { mutableStateOf(TransformOrigin(1f, 0f)) }
    val days =
        remember(rows, clock, market) {
            AveragePriceSummaryResolver.resolveSurroundingDays(rows, code)
        }
    val current = remember(rows, clock) {
        rows.getOrNull(CurrentPriceResolver.findCurrentIndex(rows, clock))
    }
    val light = LocalSun.current
    val darkSky = light?.darkSky ?: night
    val pan by
        animateFloatAsState(
            outlookState.camera,
            if (outlookState.slide != 0f) snap() else spring(.86f, 90f),
        )
    LaunchedEffect(tilt) {
        if (preview != null) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            tilt.observe(this@Dashboard)
        }
    }
    DisposableEffect(darkSky, preview) {
        val bars = WindowCompat.getInsetsController(window, window.decorView)
        val prior = bars.isAppearanceLightStatusBars
        bars.isAppearanceLightStatusBars = !darkSky
        onDispose { if (preview != null) bars.isAppearanceLightStatusBars = prior }
    }
    LaunchedEffect(route) {
        val action = route?.action ?: return@LaunchedEffect
        if (
            action == PlanWidget.ACTION_SHOW_PLANNER ||
                action == CurrentPriceWidget.ACTION_SHOW_PRICE
        ) {
            outlookState.show(if (action == PlanWidget.ACTION_SHOW_PLANNER) 1 else 0)
            page = null
            day = -1
            top.scrollTo(0)
            withFrameNanos {}
            scroll.scrollTo(if (outlookState.tab == 1) scroll.maxValue else 0)
        }
        handled()
    }
    BackHandler(page == null && day < 0 && !outlookState.details && outlookState.inspection >= 0) {
        outlookState.inspection = -1
    }
    BoxWithConstraints(Modifier.fillMaxSize().pointerClear { outlookState.inspection = -1 }) {
        val layout = DashboardLayout(maxWidth, maxHeight, LocalDensity.current.fontScale)
        val wide = layout.wide
        val dual = layout.dual
        val compact = layout.compact
        val shortWide = layout.shortWide
        val safe = WindowInsets.safeDrawing.asPaddingValues()
        val rootSize = constraints
        val tall = maxHeight > 650.dp
        // The gallery supplies its own landscape. Include the contrast layer in
        // the glass backdrop in both places so the price reads the same.
        val backdrop = Modifier.fillMaxSize().hazeSource(LocalScene.current)
        Box(
            if (preview != null) backdrop
            else backdrop.background(if (night) Color(0xff111627) else Color(0xffe5e9f1))
        ) {
            if (light != null) {
                if (preview == null) key(scene, wide) {
                    val preload = opening?.takeIf { it.wide == wide && it.light.nearest == light.nearest }
                    Hillside(scene, light, layout, tilt, { frameSettings }, live = !LocalFirstFrame.current,
                        preload = preload?.stills,
                        onSceneDrawn = onSceneDrawn) { pan }
                }
                val shade by animateFloatAsState(if (darkSky) 1f else 0f, tween(420))
                val sky by
                    animateColorAsState(
                        if (darkSky) Color(0xff101932) else Color(0xffe9eeff),
                        tween(420),
                    )
                if (compact || wide) {
                    // Keep contrast behind the price as the two panels move apart.
                    val direction = LocalLayoutDirection.current
                    val left = safe.calculateLeftPadding(direction)
                    val right = safe.calculateRightPadding(direction)
                    val windowWidth = this@BoxWithConstraints.maxWidth
                    val center = layout.priceCenter(windowWidth - left - right)
                    val focusX = if (direction == LayoutDirection.Ltr) left + center else windowWidth - right - center
                    val focusY = if (shortWide) .405f else .17f
                    val fill = if (shortWide) .79f else .63f
                    val stops =
                        arrayOf(
                            0f to sky.copy(alpha = .59f + .25f * shade),
                            .45f to sky.copy(alpha = .31f + .23f * shade),
                            .88f to Color.Transparent,
                        )
                    Spacer(
                        Modifier.fillMaxSize()
                            .background(
                                if (dual)
                                    Brush.radialGradient(
                                        listOf(
                                            sky.copy(alpha = fill + (.86f - fill) * shade),
                                            sky.copy(alpha = (fill - .25f) + (.86f - fill) * shade),
                                            Color.Transparent,
                                        ),
                                        center =
                                            Offset(
                                                with(density) { focusX.toPx() },
                                                rootSize.maxHeight * focusY,
                                            ),
                                        radius = rootSize.maxWidth * .34f,
                                    )
                                else Brush.verticalGradient(*stops)
                            )
                    )
                } else {
                    val strength by animateFloatAsState(light.twilight, tween(580))
                    if (strength > 0f) {
                        // Dark text needs the most help at the status bar. Light text needs it
                        // lower down, where the price overlaps the brighter horizon.
                        fun tint(day: Float, night: Float) =
                            sky.copy(alpha = strength * (day + (night - day) * shade))
                        Spacer(
                            Modifier.fillMaxWidth().fillMaxHeight(.41f).background(
                                Brush.verticalGradient(
                                    0f to tint(.53f, .21f),
                                    .38f to tint(.30f, .32f),
                                    .55f to tint(.26f, .39f),
                                    .66f to tint(.215f, .38f),
                                    .83f to tint(.05f, .12f),
                                    1f to sky.copy(alpha = 0f),
                                )
                            )
                        )
                    }
                }
            }
        }
        val narrowScreen = maxWidth < 355.dp
        val tight = shortWide || (!dual && (maxHeight < 770.dp || maxWidth < 365.dp))
        // Keep the same space above the skyline as the reference phone.
        // On short phones use the compact price before shrinking the gap.
        val priceRoom = maxHeight * .32f - safe.calculateTopPadding()
        val priceSize = layout.priceSize(priceRoom)
        val frame =
            remember(market, rows, current, days) { QuoteFrame(market, rows, current, days) }
        val scope = rememberCoroutineScope()
        var request by remember { mutableStateOf<Job?>(null) }
        var switching by remember { mutableStateOf(false) }
        var reveal by remember { mutableFloatStateOf(if (page == null) 0f else 1f) }
        val selection = LocalMenu.current
        if (preview == null) LaunchedEffect(selection.current != null) {
            if (selection.current != null) scope.launch { MarketPreviews.preload(code) }
        }
        val choose: (String, String) -> Unit = { country, zone ->
            request?.cancel()
            val next = Market(country, zone)
            switching = next != market
            if (switching) {
                request = scope.launch {
                    val ready =
                        MarketPreviews.cached(next)
                            ?: run {
                                val job = scope.async { MarketPreviews.warm(country) }
                                withTimeoutOrNull(500) { job.await() }
                                MarketPreviews.cached(next)
                            }
                    ready?.json?.let { json ->
                        withContext(Dispatchers.Default) { CurrentPriceResolver.sourceRows(json) }
                    }
                    PriceRepository.changeMarket(
                        applicationContext,
                        prefs,
                        country,
                        zone,
                        ready?.json,
                    )
                    outlookState.inspection = -1
                    switching = false
                }
            }
        }
        val hide = outlookState.hideProgress()
        val expansion = outlookState.expansion(enabled = day < 0 && page == null)
        val dayProgress by predictiveExpansion(day >= 0, .90f) { day = -1 }
        val dayVisibility = 1f - dayProgress * .76f
        // Keep the formatted interval rows stable while only the glass is moving.
        val outlookData = remember(frame, clock, loading, switching, dayTransition) {
            OutlookData(frame, clock, loading || switching, dayTransition) { day = it }
        }
        val dayVisible = day >= 0 || dayProgress > 0f
        val covered = page != null || dayVisible || outlookState.details
        val content: @Composable ColumnScope.() -> Unit = {
            if (preview != null) Spacer(Modifier.height(48.dp))
            else Header(
                market,
                switching,
                { center -> anchor = TransformOrigin(center.x / rootSize.maxWidth, center.y / rootSize.maxHeight) },
                choose,
            )
            Column(
                Modifier.fillMaxWidth().weight(1f).clipToBounds().verticalScroll(top),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                val gap by
                    animateDpAsState(
                        when {
                            shortWide || priceSize < 54 -> 6.dp
                            dual && tall -> 38.dp
                            expanded -> 6.dp
                            priceSize == 54 -> 11.dp
                            !wide -> (priceRoom - 216.dp).coerceIn(8.dp, 23.dp)
                            else -> 23.dp
                        },
                        tween(280),
                    )
                Spacer(Modifier.height(gap))
                AnimatedContent(
                    frame,
                    modifier = Modifier.fillMaxWidth(),
                    contentKey = { it.market to (it.current != null) },
                    transitionSpec = {
                        (fadeIn(tween(210, 105)) togetherWith fadeOut(tween(115))).using(
                            SizeTransform(clip = false) { _, _ -> tween(330) }
                        )
                    },
                    contentAlignment = Alignment.TopCenter,
                ) { quote ->
                    // The outgoing loading card is still composed during the fade.
                    // It must not briefly become an error when a price arrives.
                    val waiting = loading || (quote.current == null && current != null)
                    Column(
                        Modifier.fillMaxWidth(),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        PriceHero(
                            quote.current,
                            quote.market,
                            waiting,
                            expanded,
                            priceSize,
                            toggle = if (preview != null) null else ({ expanded = !expanded }),
                        )
                        if (
                            preview == null && quote.current == null &&
                                !waiting &&
                                (prefs.getBoolean(PriceUpdateJobService.KEY_API_ERROR, false) ||
                                    quote.rows.none { it.endTime.toInstant() > clock })
                        )
                            ErrorCard(loading) {
                                retry++
                                loading = true
                            }
                    }
                }
                Spacer(Modifier.height(8.dp))
            }
        }

        val outlook: @Composable ColumnScope.(Dp) -> Unit = { limit ->
            val gap = if (tight) 7.dp else 13.dp
            val panelHeight = (limit - 57.dp - gap).coerceAtLeast(64.dp)
            val small = tight || panelHeight < 291.dp
            val shortDays = panelHeight < 235.dp || (small && narrowScreen)
            val curveHeight = layout.curveHeight(panelHeight, small, gap, safe.calculateBottomPadding())
            OutlookSlot(outlookState, panelHeight, curveHeight, small, shortDays)
            Spacer(Modifier.height(gap))
            if (preview != null) Spacer(Modifier.height(57.dp))
            else Dock(outlookState, hide) {
                outlookState.press(it)
                scope.launch { scroll.scrollTo(0) }
            }
        }
        DashboardPanels(
            layout,
            Modifier.graphicsLayer { alpha = dayVisibility * (1f - reveal * 2.5f).coerceIn(0f, 1f) }
                .then(if (covered) Modifier.clearAndSetSemantics {} else Modifier),
            content = content,
            outlook = outlook,
        )
        Box(
            Modifier.fillMaxSize().zIndex(if (expansion > 0f || outlookState.details) 1f else 0f).graphicsLayer {
                alpha = dayVisibility * (1f - reveal * 2.5f).coerceIn(0f, 1f)
            }.then(if (dayVisible || page != null) Modifier.clearAndSetSemantics {} else Modifier)
        ) {
            DashboardOutlook(outlookState, outlookData, scroll, expansion, hide, preview != null)
        }
        if (preview != null) return@BoxWithConstraints
        Box(
            Modifier.graphicsLayer { alpha = dayVisibility }
                .then(if (dayVisible || outlookState.details) Modifier.clearAndSetSemantics {} else Modifier)
        ) {
            SettingsOverlay(
                page,
                anchor,
                market,
                rows,
                { reveal = it },
                position = settingsPosition,
                navigate = { page = it },
            )
        }
        DailySheet(days, day, market, dayProgress, dayTransition) { day = -1 }
    }
}

/** Use identical columns, insets and header/dock positions in the framing editor. */
internal class DashboardLayout(width: Dp, private val height: Dp, private val fontScale: Float) {
    val aspect = width.coerceAtLeast(1.dp) / height.coerceAtLeast(1.dp)
    val wide = width > height * .82f
    val dual = (width >= 690.dp && wide) || (width > height && width >= 485.dp)
    val compact = height < 780.dp || fontScale > 1.15f
    val shortWide = wide && height < 530.dp
    val sidePadding = if (shortWide) 12.dp else 16.dp
    val rowLimit = 1140.dp
    val chartWeight = 1.08f

    fun priceSize(room: Dp) = when {
        !wide && fontScale <= 1.15f && room < 195.dp -> 45
        compact || (!wide && room < 224.dp) -> 54
        else -> 73
    }

    // Keep the centre of the landscape visible between the price and chart.
    // Give space back to the controls first on narrow windows or with large text.
    fun panelGap(available: Dp): Dp {
        val minimum = if (shortWide) 14.dp else 28.dp
        val panels = 574.dp * fontScale.coerceAtLeast(1f)
        return minOf(available * .24f, available - panels).coerceAtLeast(minimum)
    }

    fun priceCenter(safeWidth: Dp): Dp {
        if (!dual) return safeWidth / 2f
        val row = minOf(safeWidth - sidePadding * 2, rowLimit)
        val price = (row - panelGap(row)) / (1f + chartWeight)
        return (safeWidth - row + price) / 2f
    }

    // A full-height plot can hide the bridge deck on a shorter phone.
    // Fit the panel and dock in the lower 39.5% where the axis remains
    // legible. Keep the full plot for enlarged text and two-column layouts.
    fun curveHeight(panel: Dp, small: Boolean, gap: Dp, bottom: Dp): Dp {
        val heading = if (small) 52.dp else 74.dp
        val limit = if (wide || fontScale > 1.15f) 183.dp else {
            val space = height * .395f - bottom - 11.dp - 57.dp - gap - heading
            // Even at 106 dp the four vertical labels are 16.4 dp apart.
            space.coerceIn(106.dp, 183.dp)
        }
        return (panel - heading).coerceIn(72.dp, limit)
    }
}

@Composable
internal fun DashboardPanels(
    layout: DashboardLayout,
    modifier: Modifier = Modifier,
    content: @Composable ColumnScope.() -> Unit,
    outlook: @Composable ColumnScope.(Dp) -> Unit,
) {
    BoxWithConstraints(
        Modifier.fillMaxSize()
            .windowInsetsPadding(WindowInsets.safeDrawing)
            .padding(
                horizontal = layout.sidePadding,
                vertical = if (layout.shortWide) 6.dp else 11.dp,
            )
            .then(modifier),
        contentAlignment = Alignment.Center,
    ) {
        val available = maxHeight
        if (layout.dual) {
            val width = minOf(maxWidth, layout.rowLimit)
            Row(
                Modifier.width(width).fillMaxHeight(),
                horizontalArrangement = Arrangement.spacedBy(layout.panelGap(width)),
            ) {
                Column(
                    Modifier.weight(1f).fillMaxHeight(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    content = content,
                )
                Column(
                    Modifier.weight(layout.chartWeight).fillMaxHeight(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Bottom,
                ) {
                    outlook(available)
                }
            }
        } else {
            Column(
                Modifier.widthIn(max = 580.dp).fillMaxSize(),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Column(
                    Modifier.weight(1f).fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    content = content,
                )
                outlook((available - (if (layout.compact) 221.dp else 264.dp)).coerceAtLeast(150.dp))
            }
        }
    }
}

internal data class QuoteFrame(
    val market: Market,
    val rows: List<PriceEntry>,
    val current: PriceEntry?,
    val days: List<AveragePriceSummaryResolver.DaySummary>,
)

@Composable
internal fun Header(
    market: Market,
    switching: Boolean,
    onSettingsCenter: (Offset) -> Unit,
    choose: (String, String) -> Unit,
) {
    val context = LocalContext.current
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val short = maxWidth < 374.dp || LocalDensity.current.fontScale > 1.2f
        val narrow = maxWidth < 271.dp * LocalDensity.current.fontScale.coerceAtLeast(1f)
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(7.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(Modifier.weight(1f)) {
                Lens(radius = 24.dp, small = true, smoothEdge = true) {
                    AnimatedContent(
                        market,
                        contentAlignment = Alignment.CenterStart,
                        transitionSpec = {
                            (fadeIn(tween(110, 104)) togetherWith fadeOut(tween(80))).using(
                                SizeTransform { _, _ -> tween(220, easing = FastOutSlowInEasing) }
                            )
                        },
                    ) { place ->
                        Row(
                            Modifier.clip(CircleShape),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            MarketChoice(
                                place.region,
                                place.zone,
                                false,
                                Modifier.weight(1f, fill = false),
                                abbreviate = narrow,
                                followZones = true,
                                onChange = choose,
                            )
                            if (place.region.hasMultipleAreas())
                                MarketChoice(
                                    place.region, place.zone, true,
                                    onChange = choose,
                                )
                        }
                    }
                    if (switching)
                        LinearProgressIndicator(
                            Modifier.align(Alignment.BottomCenter).width(58.dp).height(2.dp)
                        )
                }
            }
            Lens(
                radius = 24.dp,
                small = true,
                smoothEdge = true,
                click = {
                    context.startActivity(Intent(context, EuropePricesActivity::class.java))
                },
            ) {
                Row(
                    Modifier.height(48.dp).padding(horizontal = if (short) 14.dp else 16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                ) {
                    Glyph(R.drawable.ic_atlas_globe, if (short) R.string.atlas_link else null, 20)
                    if (!short) Ink(stringResource(R.string.atlas_link), 14, 700)
                }
            }
            // The interactive glass is drawn in SettingsOverlay, even when closed.
            Spacer(Modifier.size(48.dp).onGloballyPositioned { onSettingsCenter(it.boundsInRoot().center) })
        }
    }
}

@Composable
private fun PriceHero(
    entry: PriceEntry?,
    market: Market,
    loading: Boolean,
    open: Boolean,
    priceSize: Int,
    toggle: (() -> Unit)?,
) {
    val prefs = LocalSettings.current
    val unit = market.unit(prefs)
    val value =
        entry?.let { market.price(it.pricePerKwh, prefs) }
            ?: stringResource(R.string.current_price_placeholder)
    Ink(stringResource(R.string.current_price_label), 17, 620)
    Row(
        Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Ink(
            value,
            if (value.length > 6) minOf(priceSize, 54) else priceSize,
            780,
            Modifier.weight(1f, fill = false),
            lines = 1,
        )
        if (entry != null) Ink(unit, 17, 650, Modifier.padding(start = 9.dp, top = if (priceSize < 54) 17.dp else 23.dp))
    }
    Spacer(Modifier.height(if (priceSize < 54) 2.dp else 6.dp))
    val angle by animateFloatAsState(if (open) 180f else 0f)
    val description =
        stringResource(
            if (open) R.string.current_price_expanded else R.string.current_price_collapsed
        )
    Lens(
        Modifier.testTag("price-toggle").semantics { stateDescription = description },
        22.dp,
        small = true,
        click = if (entry == null) null else toggle,
    ) {
        Row(
            Modifier.heightIn(min = 40.dp).padding(horizontal = 17.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(5.dp),
        ) {
            if (entry == null)
                Ink(
                    stringResource(
                        if (loading) R.string.current_price_loading
                        else R.string.current_price_unavailable
                    )
                )
            else {
                Ink(
                    PriceWindowFormatter.range(
                        LocalContext.current,
                        entry.startTime.toInstant(),
                        entry.endTime.toInstant(),
                        market.region.getZoneId(),
                    ),
                    14,
                    600,
                )
                Glyph(
                    R.drawable.ic_chevron_down_24,
                    size = 19,
                    modifier = Modifier.graphicsLayer { rotationZ = angle },
                )
            }
        }
    }
    AnimatedVisibility(
        open && entry != null,
        enter =
            expandIn(tween(340), expandFrom = Alignment.TopCenter) {
                androidx.compose.ui.unit.IntSize(it.width / 3, 0)
            } + fadeIn(tween(270, 115)),
        exit =
            shrinkOut(tween(295), shrinkTowards = Alignment.TopCenter) {
                androidx.compose.ui.unit.IntSize(it.width / 3, 0)
            } + fadeOut(tween(190)),
    ) {
        val billTransition = transition
        if (entry != null)
            Lens(
                Modifier.padding(top = 11.dp).fillMaxWidth(),
                28.dp,
                frost(true).copy(alpha = .67f),
                wideRefraction = true,
            ) {
                val opacity by
                    billTransition.animateFloat(
                        transitionSpec = {
                            tween(315, if (targetState == EnterExitState.Visible) 115 else 0)
                        },
                        label = "Bill details",
                    ) {
                        if (it == EnterExitState.Visible) 1f else 0f
                    }
                Box(Modifier.graphicsLayer { alpha = opacity }) {
                    EnergyBreakdown.Summary(entry, market.country, unit, market.zone)
                }
            }
    }
}

@Composable
private fun ErrorCard(loading: Boolean, retry: () -> Unit) {
    val context = LocalContext.current
    val online =
        context.getSystemService(android.net.ConnectivityManager::class.java)?.activeNetwork != null
    Lens(Modifier.padding(top = 18.dp).fillMaxWidth(), tint = frost(true)) {
        Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Ink(
                stringResource(
                    if (online) R.string.price_error_service_title
                    else R.string.price_error_offline_title
                ),
                18,
                700,
            )
            Ink(
                stringResource(
                    if (online) R.string.price_error_service_message
                    else R.string.price_error_offline_message
                )
            )
            Button(onClick = retry, enabled = !loading) {
                Ink(
                    stringResource(
                        if (loading) R.string.price_error_retrying else R.string.price_error_retry
                    )
                )
            }
        }
    }
}

internal val panels =
    listOf(
        R.drawable.ic_chart_mode_bars,
        R.drawable.ic_planner_window,
        R.drawable.ic_dashboard_days,
    )
internal val panelTitles =
    listOf(R.string.dashboard_curve, R.string.planner_title, R.string.dashboard_daily)

@Composable
internal fun PanelHeading(index: Int, suffix: String = "", small: Boolean = false) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = if (small) 27.dp else 36.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(9.dp),
    ) {
        Glyph(panels[index])
        Ink(stringResource(panelTitles[index]), if (small) 18 else 21, 750, Modifier.weight(1f))
        if (suffix.isNotEmpty()) Ink(suffix, 13, 700)
    }
}

@Composable
internal fun Dock(state: OutlookState, hide: Float, onSelect: (Int) -> Unit) {
    val tabs =
        listOf(
            R.string.dashboard_prices_tab,
            R.string.dashboard_plan_tab,
            R.string.dashboard_daily_tab,
        )
    val anchor = state.tab
    val drag = state.slide
    // A new selection after hiding starts at the pressed button. Only slide
    // between selections that were actually visible together.
    val slide by key(state.hidden) {
        animateFloatAsState(
            (anchor - drag).coerceIn(0f, 2f),
            if (drag == 0f) spring(.82f, 405f) else snap(),
        )
    }
    val indicator = outlookContentAlpha(hide)
    Lens(Modifier.width(206.dp).testTag("dock"), radius = 32.dp, small = true, tint = frost(true)) {
        Box(Modifier.padding(4.dp)) {
            Box(
                Modifier.offset { IntOffset((slide * 66.dp.toPx()).toInt(), 0) }
                    .size(66.dp, 49.dp)
                    .graphicsLayer {
                        val stretch = kotlin.math.abs(slide - anchor).coerceAtMost(1f)
                        alpha = indicator
                        scaleX = (.72f + .28f * indicator) * (1f + stretch * .23f)
                        scaleY = (.72f + .28f * indicator) * (1f - stretch * .14f)
                    }
                    .testTag("dock-indicator")
                    .background(
                        Brush.verticalGradient(listOf(Color(0xff4c6da4), Color(0xff28457d))),
                        CircleShape,
                    )
            )
            Row {
                tabs.forEachIndexed { i, label ->
                    val active = i == anchor && !state.hidden
                    val emphasis by animateFloatAsState(if (active) 1f else 0f, spring(.55f, 400f))
                    val scale = .93f + .17f * emphasis * indicator
                    val ink = androidx.compose.ui.graphics.lerp(
                        LocalContentColor.current, Color.White, (emphasis * indicator).coerceIn(0f, 1f),
                    )
                    Box(
                        Modifier.size(66.dp, 49.dp)
                            .clip(CircleShape)
                            .pressTab(active) { onSelect(i) },
                        contentAlignment = Alignment.Center,
                    ) {
                        CompositionLocalProvider(LocalContentColor provides ink) {
                            Glyph(
                                panels[i],
                                label,
                                23,
                                Modifier.graphicsLayer {
                                    scaleX = scale
                                    scaleY = scale
                                },
                            )
                        }
                    }
                }
            }
        }
    }
}
