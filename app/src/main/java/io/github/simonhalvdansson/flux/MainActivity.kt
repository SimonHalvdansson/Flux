package io.github.simonhalvdansson.flux

import android.content.Intent
import android.content.SharedPreferences
import android.os.Bundle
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
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.core.view.WindowCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.repeatOnLifecycle
import dev.chrisbanes.haze.hazeSource
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import io.github.simonhalvdansson.flux.PriceFetcher.PriceEntry
import java.time.Instant
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull

// The daylight clock and signal icons can fall on dark branches. Limit the
// additional light to the corner of the sky with foliage in this camera.
@Composable
private fun CanopyScrim(scene: Scene, width: Int, shade: Float, twilight: Float) {
    val corner =
        when (scene) {
            Scene.AMSTERDAM, Scene.COPENHAGEN, Scene.ZURICH -> .13f
            Scene.LONDON -> .87f
            else -> return
        }
    if (shade >= 1f) return
    val tint = Color(0xffd3e1f7)
    val amount = .5f * (1f - shade) * (1f - .56f * twilight)
    Spacer(
        Modifier.fillMaxWidth().aspectRatio(4f).background(
            Brush.radialGradient(
                .63f to tint.copy(alpha = amount),
                1f to tint.copy(alpha = 0f),
                center = Offset(corner * width, -.1f * width),
                radius = .33f * width,
            )
        )
    )
}

class MainActivity : ComponentActivity() {
    companion object {
        const val EXTRA_DISABLE_CHART_ANIMATION =
            "io.github.simonhalvdansson.flux.extra.DISABLE_CHART_ANIMATION"
    }

    private var route by mutableStateOf<Intent?>(null)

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
        PriceUpdateScheduler.schedulePriceUpdateJob(this)
        if (savedInstanceState == null) route = intent
        setContent { FluxTheme(regional = true) { Dashboard(route) { route = null } } }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        route = intent
    }
}

internal data class Market(val country: String, val zone: String) {
    val region = requireNotNull(RegionConfig.getCountry(country))

    fun unit(prefs: SharedPreferences) = PriceDisplayUtils.getUnitText(country, prefs)

    fun price(value: Double, prefs: SharedPreferences) =
        PriceDisplayUtils.formatPrice(value, country, prefs)
}

@Composable
private fun MainActivity.Dashboard(route: Intent?, handled: () -> Unit) {
    val prefs = LocalSettings.current
    LocalVersion.current
    val code = PriceRepository.getSelectedCountryCode(this, prefs)
    val market = Market(code, PriceRepository.getSelectedArea(prefs, code))
    val scene = AppearancePreferences.scene(prefs)
    val night = LocalNight.current
    val tilt = remember { SceneTilt() }
    var clock by remember { mutableStateOf(Instant.now()) }
    var retry by remember { mutableIntStateOf(0) }
    var loading by remember(market) { mutableStateOf(true) }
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
                if (first || CurrentPriceResolver.findCurrentEntry(latestRows) == null) {
                    first = false
                    loading = true
                    withContext(Dispatchers.IO) {
                        PriceRepository.refreshCachedPrices(applicationContext)
                    }
                    loading = false
                }
                delay(900250L - System.currentTimeMillis() % 900000L)
            }
        }
    }
    var preview by rememberSaveable { mutableIntStateOf(scene.ordinal) }
    var day by rememberSaveable(market) { mutableIntStateOf(-1) }
    var tab by rememberSaveable {
        mutableIntStateOf(if (route?.action == PlanWidget.ACTION_SHOW_PLANNER) 1 else 0)
    }
    var expanded by rememberSaveable { mutableStateOf(false) }
    var inspection by remember { mutableIntStateOf(-1) }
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
    val current = remember(rows, clock) { CurrentPriceResolver.findCurrentEntry(rows) }
    val light = LocalSun.current
    val darkSky = light?.darkSky ?: night
    val pan by
        animateFloatAsState(
            when (tab) {
                1 -> -1f
                2 -> 1f
                else -> 0f
            },
            spring(.86f, 90f),
        )
    LaunchedEffect(tilt) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            tilt.observe(this@Dashboard)
        }
    }
    SideEffect {
        WindowCompat.getInsetsController(window, window.decorView).isAppearanceLightStatusBars =
            if (page == Sheet.Scenes) false else !darkSky
    }
    LaunchedEffect(route) {
        val action = route?.action ?: return@LaunchedEffect
        if (
            action == PlanWidget.ACTION_SHOW_PLANNER ||
                action == CurrentPriceWidget.ACTION_SHOW_PRICE
        ) {
            tab = if (action == PlanWidget.ACTION_SHOW_PLANNER) 1 else 0
            page = null
            day = -1
            top.scrollTo(0)
            withFrameNanos {}
            scroll.scrollTo(if (tab == 1) scroll.maxValue else 0)
        }
        handled()
    }
    BackHandler(page == null && (inspection >= 0 || expanded || day >= 0)) {
        when {
            day >= 0 -> day = -1
            inspection >= 0 -> inspection = -1
            else -> expanded = false
        }
    }
    BoxWithConstraints(Modifier.fillMaxSize().pointerClear { inspection = -1 }) {
        val wide = maxWidth > maxHeight * .82f
        val dual = (maxWidth >= 690.dp && wide) || (maxWidth > maxHeight && maxWidth >= 485.dp)
        val compact = maxHeight < 780.dp || LocalDensity.current.fontScale > 1.15f
        val shortWide = wide && maxHeight < 530.dp
        val rootSize = constraints
        val tall = maxHeight > 650.dp
        Box(
            Modifier.fillMaxSize()
                .hazeSource(LocalScene.current)
                .background(if (night) Color(0xff111627) else Color(0xffe5e9f1))
        ) {
            if (light != null) {
                val galleryOpen = page == Sheet.Scenes
                key(scene, wide) {
                    Hillside(scene, light, wide, compact, tilt, paused = galleryOpen) { pan }
                }
                if (!wide && !galleryOpen) SkyMotion(light.darkness, lifecycle)
                val shade by animateFloatAsState(if (darkSky) 1f else 0f, tween(420))
                val sky by
                    animateColorAsState(
                        if (darkSky) Color(0xff101932) else Color(0xffe9eeff),
                        tween(420),
                    )
                if (compact || wide) {
                    // Keep the contrast gradient centred on the price when the header
                    // occupies a larger fraction of a short landscape display.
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
                                                rootSize.maxWidth * .25f,
                                                rootSize.maxHeight * focusY,
                                            ),
                                        radius = rootSize.maxWidth * .34f,
                                    )
                                else Brush.verticalGradient(*stops)
                            )
                    )
                } else {
                    val strength by animateFloatAsState(light.twilight, tween(580))
                    CanopyScrim(scene, rootSize.maxWidth, shade, strength)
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
        val frame =
            remember(market, rows, current, days) { QuoteFrame(market, rows, current, days) }
        val scope = rememberCoroutineScope()
        var request by remember { mutableStateOf<Job?>(null) }
        var switching by remember { mutableStateOf(false) }
        var reveal by remember { mutableFloatStateOf(if (page == null) 0f else 1f) }
        val selection = LocalMenu.current
        LaunchedEffect(selection.current != null) {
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
                    inspection = -1
                    switching = false
                }
            }
        }
        val dayVisibility by animateFloatAsState(if (day >= 0) 0f else 1f, tween(210))
        val content: @Composable ColumnScope.() -> Unit = {
            Header(
                market,
                Modifier.onGloballyPositioned {
                    val center = it.positionInRoot()
                    anchor =
                        TransformOrigin(
                            (center.x + it.size.width * .5f) / rootSize.maxWidth,
                            (center.y + it.size.height * .5f) / rootSize.maxHeight,
                        )
                },
                switching,
                choose,
            )
            Column(
                Modifier.fillMaxWidth().weight(1f).clipToBounds().verticalScroll(top),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                val gap by
                    animateDpAsState(
                        when {
                            shortWide -> 6.dp
                            dual && tall -> 38.dp
                            expanded -> 6.dp
                            compact -> 11.dp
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
                    Column(
                        Modifier.fillMaxWidth(),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        PriceHero(
                            quote.current,
                            quote.market,
                            loading,
                            expanded,
                            compact || shortWide,
                        ) {
                            expanded = !expanded
                        }
                        if (
                            quote.current == null &&
                                !loading &&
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
            // Only the content can scroll at extreme font sizes. The dock stays on the safe edge.
            Column(
                Modifier.fillMaxWidth()
                    .heightIn(max = panelHeight)
                    .clipToBounds()
                    .verticalScroll(scroll),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Lens(
                    Modifier.fillMaxWidth().testTag("outlook"),
                    radius = if (small) 24.dp else 30.dp,
                ) {
                    AnimatedContent(
                        tab to frame,
                        contentKey = {
                            Triple(it.first, it.second.market, it.second.rows.isEmpty())
                        },
                        transitionSpec = {
                            (fadeIn(tween(170, 92)) togetherWith fadeOut(tween(110))).using(
                                SizeTransform { _, _ -> tween(305, easing = FastOutSlowInEasing) }
                            )
                        },
                        contentAlignment = Alignment.Center,
                        label = "Panel",
                    ) { (panel, quote) ->
                        Column(
                            Modifier.fillMaxWidth()
                                .padding(
                                    horizontal = if (small) 13.dp else 16.dp,
                                    vertical = if (small) 9.dp else 14.dp,
                                )
                        ) {
                            PanelHeading(
                                panel,
                                if (panel == 0) quote.market.unit(prefs) else "",
                                small,
                            )
                            Spacer(Modifier.height(if (small) 5.dp else 9.dp))
                            if (quote.rows.isEmpty()) {
                                Box(
                                    Modifier.fillMaxWidth()
                                        .height(minOf(148.dp, panelHeight * .56f)),
                                    contentAlignment = Alignment.Center,
                                ) {
                                    if (loading || switching)
                                        CircularProgressIndicator(
                                            Modifier.size(25.dp),
                                            strokeWidth = 3.dp,
                                        )
                                    else Ink(stringResource(R.string.current_price_unavailable))
                                }
                            } else
                                when (panel) {
                                    0 ->
                                        PriceCurve(
                                            quote.rows,
                                            quote.market,
                                            inspection,
                                            { inspection = it },
                                            height =
                                                (panelHeight - (if (small) 52.dp else 74.dp))
                                                    .coerceIn(72.dp, 183.dp),
                                        )
                                    1 ->
                                        Planner(
                                            quote.rows,
                                            quote.market,
                                            clock,
                                            small,
                                            panelHeight < 235.dp,
                                        )
                                    2 ->
                                        DailyRows(
                                            quote.days,
                                            quote.market,
                                            small,
                                            minimal = shortDays,
                                        ) {
                                            day = it
                                        }
                                }
                        }
                    }
                }
            }
            Spacer(Modifier.height(gap))
            Dock(tab) {
                inspection = -1
                tab = it
            }
        }
        BoxWithConstraints(
            Modifier.fillMaxSize()
                .windowInsetsPadding(WindowInsets.safeDrawing)
                .padding(
                    horizontal = if (shortWide) 12.dp else 16.dp,
                    vertical = if (shortWide) 6.dp else 11.dp,
                )
                .clipToBounds()
                .graphicsLayer { alpha = dayVisibility * (1f - reveal * 2.5f).coerceIn(0f, 1f) }
                .then(if (page != null || day >= 0) Modifier.clearAndSetSemantics {} else Modifier),
            contentAlignment = Alignment.Center,
        ) {
            val available = maxHeight
            if (dual) {
                Row(
                    Modifier.widthIn(max = 1140.dp).fillMaxSize(),
                    horizontalArrangement = Arrangement.spacedBy(if (shortWide) 14.dp else 28.dp),
                ) {
                    Column(
                        Modifier.weight(1f).fillMaxHeight(),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        content()
                    }
                    Column(
                        Modifier.weight(1.08f).fillMaxHeight(),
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
                    ) {
                        content()
                    }
                    outlook((available - (if (compact) 221.dp else 264.dp)).coerceAtLeast(150.dp))
                }
            }
        }
        Box(
            Modifier.graphicsLayer { alpha = dayVisibility }
                .then(if (day >= 0) Modifier.clearAndSetSemantics {} else Modifier)
        ) {
            SettingsOverlay(
                page,
                anchor,
                market,
                rows,
                { reveal = it },
                position = settingsPosition,
                scenes = {
                    SceneGallery(
                        preview,
                        light,
                        tilt,
                        night,
                        { preview = it },
                        { page = Sheet.General },
                    ) {
                        AppearancePreferences.selectScene(prefs, it)
                        page = Sheet.General
                    }
                },
            ) {
                if (it == Sheet.Scenes) preview = scene.ordinal
                page = it
            }
        }
        DailySheet(days, day, market) { day = -1 }
    }
}

private data class QuoteFrame(
    val market: Market,
    val rows: List<PriceEntry>,
    val current: PriceEntry?,
    val days: List<AveragePriceSummaryResolver.DaySummary>,
)

@Composable
private fun Header(
    market: Market,
    anchor: Modifier,
    switching: Boolean,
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
                Lens(radius = 24.dp, small = true) {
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
                                onChange = choose,
                            )
                            if (place.region.hasMultipleAreas())
                                MarketChoice(place.region, place.zone, true, onChange = choose)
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
            Spacer(anchor.size(48.dp))
        }
    }
}

@Composable
private fun PriceHero(
    entry: PriceEntry?,
    market: Market,
    loading: Boolean,
    open: Boolean,
    compact: Boolean,
    toggle: () -> Unit,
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
            when {
                compact || value.length > 6 -> 54
                else -> 73
            },
            780,
            Modifier.weight(1f, fill = false),
            lines = 1,
        )
        if (entry != null) Ink(unit, 17, 650, Modifier.padding(start = 9.dp, top = 23.dp))
    }
    Spacer(Modifier.height(6.dp))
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
            Lens(Modifier.padding(top = 11.dp).fillMaxWidth(), 28.dp, frost(true)) {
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
internal fun Dock(index: Int, onSelect: (Int) -> Unit) {
    val tabs =
        listOf(
            R.string.dashboard_prices_tab,
            R.string.dashboard_plan_tab,
            R.string.dashboard_daily_tab,
        )
    val slide by animateFloatAsState(index.toFloat(), spring(.69f, 340f))
    Lens(Modifier.width(206.dp).testTag("dock"), radius = 32.dp, small = true, tint = frost(true)) {
        Box(Modifier.padding(4.dp)) {
            Box(
                Modifier.offset { IntOffset((slide * 66.dp.toPx()).toInt(), 0) }
                    .size(66.dp, 49.dp)
                    .graphicsLayer {
                        val stretch = kotlin.math.abs(slide - index).coerceAtMost(1f)
                        scaleX = 1f + stretch * .23f
                        scaleY = 1f - stretch * .14f
                    }
                    .background(
                        Brush.verticalGradient(listOf(Color(0xff4c6da4), Color(0xff28457d))),
                        CircleShape,
                    )
            )
            Row {
                tabs.forEachIndexed { i, label ->
                    val active = i == index
                    val scale by animateFloatAsState(if (active) 1.1f else .93f, spring(.55f, 400f))
                    val ink by
                        animateColorAsState(if (active) Color.White else LocalContentColor.current)
                    Box(
                        Modifier.size(66.dp, 49.dp)
                            .clip(CircleShape)
                            .semantics { selected = active }
                            .clickable(role = Role.Tab) { onSelect(i) },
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
