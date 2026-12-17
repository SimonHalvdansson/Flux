package io.github.simonhalvdansson.flux

import android.net.ConnectivityManager
import android.net.Network
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.layout
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.asFlow
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.repeatOnLifecycle
import dev.chrisbanes.haze.hazeSource
import java.text.NumberFormat
import java.time.Instant
import java.time.ZoneId
import kotlin.math.roundToInt
import kotlinx.coroutines.delay

private const val STEP = 900L

private fun liveSlot() = Instant.now().epochSecond / STEP * STEP

class EuropePricesActivity : ComponentActivity() {
    private val model: AtlasPriceModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        androidx.core.view.WindowCompat.getInsetsController(window, window.decorView)
            .isAppearanceLightStatusBars = false
        setContent { FluxTheme { Atlas() } }
    }

    @Composable
    private fun Atlas() {
        val revision by remember { model.revisions.asFlow() }.collectAsStateWithLifecycle(0)
        val countries = RegionConfig.getCountries()
        var selected by rememberSaveable {
            mutableStateOf(PriceRepository.getSelectedCountryCode(this))
        }
        var browse by rememberSaveable { mutableLongStateOf(0) }
        var now by remember { mutableLongStateOf(liveSlot()) }
        var expanded by rememberSaveable { mutableStateOf(false) }
        var sortPrice by rememberSaveable { mutableStateOf(true) }
        val globe = remember {
            MarketGlobeView(this).apply {
                id = R.id.atlas_globe
                setInteractive(true)
                setOnCountrySelectedListener { selected = it }
                showEurope(true)
            }
        }
        LaunchedEffect(Unit) {
            lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
                while (true) {
                    now = liveSlot()
                    model.refresh()
                    delay(900250L - System.currentTimeMillis() % 900000)
                }
            }
        }
        DisposableEffect(model) {
            val network = getSystemService(ConnectivityManager::class.java)
            val callback =
                object : ConnectivityManager.NetworkCallback() {
                    override fun onAvailable(network: Network) = runOnUiThread {
                        model.connectionChanged(true)
                    }

                    override fun onLost(network: Network) = runOnUiThread {
                        model.connectionChanged(false)
                    }
                }
            network?.registerDefaultNetworkCallback(callback)
            onDispose { network?.unregisterNetworkCallback(callback) }
        }
        val slot = if (browse == 0L) now else browse
        val quotes = remember(slot, revision) { model.markets.mapValues { it.value.at(slot) } }
        val earliest = model.markets.values.minOfOrNull { it.first } ?: now
        val latest = model.markets.values.maxOfOrNull { it.end - 1 } ?: now
        val reported = remember(quotes) { quotes.filterValues { it.published > 0 } }
        val colors = remember(reported) {
            val low = reported.values.minOfOrNull { it.mean } ?: 0.0
            val high = reported.values.maxOfOrNull { it.mean } ?: 0.0
            reported.mapValues { (_, q) ->
                MarketGlobeView.priceColor(
                    if (high == low) .5f else ((q.mean - low) / (high - low)).toFloat()
                )
            }
        }
        val priceFormat = remember {
            NumberFormat.getInstance().apply {
                minimumFractionDigits = 2
                maximumFractionDigits = 2
            }
        }
        val whole = remember { NumberFormat.getIntegerInstance() }
        fun label(n: Double) =
            if (kotlin.math.abs(n) < 1.0) priceFormat.format(n) else whole.format(n)
        fun amount(n: Double?) = if (n == null || !n.isFinite()) "—" else priceFormat.format(n)
        val order = remember(reported, sortPrice) {
            if (!sortPrice) countries
            else countries.sortedBy { reported[it.getCode()]?.mean ?: Double.MAX_VALUE }
        }
        val captions = remember(reported, priceFormat) {
            buildMap {
                for ((code, price) in reported) {
                    put(code, label(price.mean))
                    val country = RegionConfig.getCountry(code) ?: continue
                    if (country.hasMultipleAreas()) {
                        country.getAreas().forEachIndexed { i, zone ->
                            val rate = price.zones.getOrNull(i)
                            if (rate != null && rate.isFinite()) put(zone.getCode(), label(rate))
                        }
                    }
                }
            }
        }
        val quote = quotes[selected]
        val market = requireNotNull(RegionConfig.getCountry(selected))
        val darkGlass = Color(0xf510192f)
        val safe = WindowInsets.safeDrawing
        val density = LocalDensity.current
        BoxWithConstraints(Modifier.fillMaxSize()) {
            val dual = maxWidth >= 550.dp && maxWidth > maxHeight * .83f
            val mapSpace = if (dual) .57f else 1f
            val expansion by predictiveExpansion(expanded && !dual, .52f) { expanded = false }
            val controlsAlpha = (1f - expansion * 2.5f).coerceIn(0f, 1f)
            Box(
                Modifier.fillMaxSize()
                    .hazeSource(LocalScene.current)
                    .background(
                        Brush.linearGradient(
                            listOf(Color(0xff15244e), Color(0xff325675), Color(0xff0f1c37))
                        )
                    )
            ) {
                AndroidView({ globe }, Modifier.fillMaxWidth(mapSpace).fillMaxHeight()) {
                    it.setCountryColors(colors)
                    it.setCountryLabels(captions)
                    it.setSelectedCountry(selected)
                    it.setToolbarInset(safe.getTop(density) + with(density) { 66.dp.roundToPx() })
                }
            }
            Spacer(
                Modifier.fillMaxWidth(mapSpace)
                    .background(Brush.verticalGradient(listOf(Color(0xd6081026), Color.Transparent)))
                    .statusBarsPadding()
                    .height(122.dp)
            )
            CompositionLocalProvider(LocalContentColor provides Color.White) {
                Box(
                    Modifier.fillMaxWidth(mapSpace)
                        .fillMaxHeight()
                        .windowInsetsPadding(safe)
                        .padding(13.dp)
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        GlassAction(
                            R.drawable.ic_atlas_back,
                            R.string.settings_back,
                            tint = darkGlass,
                        ) {
                            finish()
                        }
                        Ink(stringResource(R.string.atlas_title), 20, 720)
                    }
                    val smallMap = this@BoxWithConstraints.maxHeight < 545.dp
                    // The list expands over the map. Only the measured, collapsed controls
                    // define the camera viewport, never the animated height of the sheet.
                    var timelineHeight by remember(dual) { mutableIntStateOf(0) }
                    var panelHeight by remember(dual) { mutableIntStateOf(0) }
                    val cards = timelineHeight +
                        if (dual) 0 else panelHeight + with(density) { 10.dp.roundToPx() }
                    val inset = cards + safe.getBottom(density) + with(density) { 13.dp.roundToPx() }
                    val measured = timelineHeight > 0 && (dual || panelHeight > 0)
                    if (measured) SideEffect { globe.setTimelineInset(inset) }
                    if (measured && (controlsAlpha > 0f || dual)) {
                        val actions: @Composable () -> Unit = {
                            GlassAction(
                                R.drawable.ic_atlas_plus,
                                R.string.atlas_zoom_in,
                                tint = darkGlass,
                            ) {
                                globe.zoomBy(1.33f)
                            }
                            GlassAction(
                                R.drawable.ic_atlas_minus,
                                R.string.atlas_zoom_out,
                                tint = darkGlass,
                            ) {
                                globe.zoomBy(.75f)
                            }
                            GlassAction(
                                R.drawable.ic_atlas_center,
                                R.string.atlas_recenter,
                                tint = darkGlass,
                            ) {
                                globe.showEurope(true)
                            }
                        }
                        val stack =
                            Modifier.align(Alignment.BottomEnd)
                                .padding(bottom = with(density) { cards.toDp() } + 10.dp)
                                .graphicsLayer { alpha = if (dual) 1f else controlsAlpha }
                                .onGloballyPositioned {
                                    val rect = it.boundsInRoot()
                                    globe.avoidLabelOverlap(android.graphics.Rect(
                                        rect.left.toInt(), rect.top.toInt(), rect.right.toInt(), rect.bottom.toInt()
                                    ))
                                }
                                .testTag("atlas-controls")
                        if (smallMap)
                            Row(stack, horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                                actions()
                            }
                        else
                            Column(stack, verticalArrangement = Arrangement.spacedBy(7.dp)) {
                                actions()
                            }
                    }
                    if (dual || controlsAlpha > 0f) {
                        Box(
                            Modifier.align(Alignment.BottomCenter).widthIn(max = 620.dp)
                                .padding(bottom = if (dual) 0.dp else with(density) { panelHeight.toDp() } + 10.dp)
                                .graphicsLayer { alpha = if (dual) 1f else controlsAlpha }
                                .onSizeChanged { timelineHeight = it.height }
                        ) {
                            AtlasTime(slot, browse == 0L, earliest / STEP, latest / STEP, now) {
                                browse = if (it == now) 0L else it
                            }
                        }
                    }
                    if (!dual) {
                        Box(Modifier.align(Alignment.BottomCenter).widthIn(max = 620.dp).padding(top = 60.dp)) {
                            MarketPanel(
                                expanded,
                                expansion,
                                market,
                                quote,
                                order,
                                quotes,
                                colors,
                                sortPrice,
                                model.loading(),
                                model.failed,
                                { expanded = !expanded },
                                { sortPrice = it },
                                ::amount,
                                collapsedHeight = { panelHeight = it },
                            ) {
                                selected = it
                                expanded = false
                                globe.focusCountry(it, true)
                            }
                        }
                    }
                }
                if (dual)
                    Box(
                        Modifier.align(Alignment.CenterEnd)
                            .fillMaxWidth(1f - mapSpace)
                            .fillMaxHeight()
                            .windowInsetsPadding(safe)
                            .padding(12.dp)
                    ) {
                        MarketPanel(
                            true,
                            1f,
                            market,
                            quote,
                            order,
                            quotes,
                            colors,
                            sortPrice,
                            model.loading(),
                            model.failed,
                            null,
                            { sortPrice = it },
                            ::amount,
                        ) {
                            selected = it
                            globe.focusCountry(it, true)
                        }
                    }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
internal fun AtlasTime(
    slot: Long, live: Boolean, first: Long, last: Long,
    now: Long = liveSlot(), select: (Long) -> Unit,
) {
    val context = LocalContext.current
    val start = Instant.ofEpochSecond(slot)
    val zone = ZoneId.systemDefault()
    val clock = PriceWindowFormatter.range(context, start, start.plusSeconds(STEP), zone)
    val title =
        if (live) stringResource(R.string.planner_now)
        else PriceWindowFormatter.day(context, start, zone, Instant.now())
    val quarters = (last - first).coerceAtLeast(0)
    val pos = slot / STEP - first
    val label = stringResource(R.string.atlas_scrub_time)
    val onSelect by rememberUpdatedState(select)
    val returnMotion = MaterialTheme.motionScheme.slowSpatialSpec<Float>()
    var returnFrom by remember { mutableStateOf<Float?>(null) }
    val scrub = remember(returnFrom) { Animatable(returnFrom ?: 0f) }
    LaunchedEffect(returnFrom) {
        if (returnFrom == null) return@LaunchedEffect
        val target = (now / STEP - first).coerceIn(0L, quarters)
        var previous = pos
        scrub.animateTo(target.toFloat(), returnMotion) {
            val next = value.roundToInt().toLong().coerceIn(minOf(pos, target), maxOf(pos, target))
            if (next != previous && next != target) onSelect((first + next) * STEP)
            previous = next
        }
        onSelect(0L)
        returnFrom = null
    }
    fun seek(time: Long) {
        returnFrom = null
        onSelect(time)
    }
    Lens(Modifier.fillMaxWidth(), 27.dp, Color(0xa910192e), wideRefraction = true) {
        Column(
            Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 4.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Row(
                Modifier.fillMaxWidth()
                    .heightIn(min = 54.dp)
                    .padding(start = 10.dp, end = 4.dp, top = 5.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(7.dp),
            ) {
                Column(Modifier.weight(1f)) {
                    Crossfade(title, animationSpec = tween(155)) {
                        Ink(it, 12, 640, color = Color(0xff9aefe2), lines = 1)
                    }
                    Ink(clock, 15, 730, lines = 1)
                }
                val action = when {
                    !live -> R.string.atlas_return_now
                    pos !in 0..quarters -> R.string.atlas_nearest
                    else -> null
                }
                var lastAction by remember { mutableIntStateOf(R.string.atlas_return_now) }
                if (action != null) SideEffect { lastAction = action }
                AnimatedVisibility(
                    action != null,
                    enter = fadeIn(tween(180)),
                    exit = fadeOut(tween(150)),
                ) {
                    FilledTonalButton(
                        shapes = ButtonDefaults.shapes(),
                        colors =
                            ButtonDefaults.filledTonalButtonColors(
                                containerColor = Color(0x293ee2ce),
                                contentColor = Color(0xffa6f5e8),
                            ),
                        contentPadding = PaddingValues(horizontal = 13.dp, vertical = 5.dp),
                        onClick = {
                            if (action != null) {
                                if (live) seek((first + pos.coerceIn(0L, quarters)) * STEP)
                                else if (returnFrom == null) returnFrom = pos.coerceIn(0L, quarters).toFloat()
                            }
                        },
                    ) {
                        Ink(
                            stringResource(action ?: lastAction),
                            13,
                            710,
                            lines = 1,
                        )
                    }
                }
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                TimeStepButton(false, pos - 1 in 0..quarters) { seek(slot - STEP) }
                val currentBounds by rememberUpdatedState(first to last)
                val value = if (returnFrom != null) scrub.value.coerceIn(0f, quarters.toFloat())
                    else pos.coerceIn(0L, quarters).toFloat()
                val range = quarters.coerceAtLeast(1L).toFloat()
                Canvas(
                    Modifier.weight(1f)
                        .height(48.dp)
                        .testTag("timeline")
                        .semantics {
                            contentDescription = label
                            if (quarters == 0L) disabled()
                            else
                                setProgress {
                                    seek((first + it.coerceIn(0f, range).roundToInt()) * STEP)
                                    true
                                }
                        }
                        .progressSemantics(value, 0f..range, range.toInt() - 1)
                        .pointerInput(Unit) {
                            awaitEachGesture {
                                val down = awaitFirstDown()
                                // Freeze the time scale while a network refresh extends the range.
                                val (from, to) = currentBounds
                                val pad = 10.dp.toPx()
                                val width = (size.width - 2f * pad).coerceAtLeast(1f)
                                var previous = Long.MIN_VALUE
                                fun update(x: Float) {
                                    val fraction = ((x - pad) / width).coerceIn(0f, 1f)
                                    val next = from + (fraction * (to - from)).roundToInt()
                                    if (next != previous && to > from) seek(next * STEP)
                                    previous = next
                                }
                                down.consume()
                                update(down.position.x)
                                while (true) {
                                    val change =
                                        awaitPointerEvent().changes.firstOrNull { it.id == down.id }
                                            ?: break
                                    if (!change.pressed || change.isConsumed) break
                                    change.consume()
                                    update(change.position.x)
                                }
                            }
                        }
                ) {
                    val pad = 10.dp.toPx()
                    val left = Offset(pad, center.y)
                    val right = Offset(size.width - pad, center.y)
                    val thumb = Offset(pad + (size.width - 2f * pad) * (value / range), center.y)
                    drawLine(Color(0x45ffffff), left, right, 5.dp.toPx(), StrokeCap.Round)
                    drawLine(Color(0xff8ce3dc), left, thumb, 5.dp.toPx(), StrokeCap.Round)
                    drawCircle(Color(0x3366fff0), 13.dp.toPx(), thumb)
                    drawCircle(Color.White, 9.dp.toPx(), thumb)
                }
                TimeStepButton(true, pos + 1 in 0..quarters) { seek(slot + STEP) }
            }
        }
    }
}

@Composable
private fun TimeStepButton(forward: Boolean, enabled: Boolean, step: () -> Unit) {
    val interactions = remember { MutableInteractionSource() }
    val pressed by interactions.collectIsPressedAsState()
    val advance by rememberUpdatedState(step)
    var repeated by remember { mutableStateOf(false) }
    LaunchedEffect(pressed, enabled) {
        if (pressed && enabled) {
            repeated = false
            delay(380)
            while (true) {
                repeated = true
                advance()
                delay(110)
            }
        }
    }
    IconButton(
        onClick = { if (!repeated) advance() else repeated = false },
        enabled = enabled,
        interactionSource = interactions,
    ) {
        Glyph(
            R.drawable.ic_atlas_next,
            if (forward) R.string.atlas_later else R.string.atlas_earlier,
            22,
            Modifier.rotate(if (forward) 0f else 180f),
        )
    }
}

// Measure the contents at their natural size throughout a swipe, revealing them from the top.
private fun Modifier.revealHeight(fraction: Float) = clipToBounds().layout { measurable, constraints ->
    val child = measurable.measure(constraints.copy(minHeight = 0))
    layout(child.width, (child.height * fraction).roundToInt()) {
        child.placeWithLayer(0, 0) { alpha = fraction }
    }
}

@Composable
private fun MarketPanel(
    open: Boolean,
    expansion: Float,
    market: RegionConfig.Country,
    quote: AtlasMarket.Quote?,
    order: List<RegionConfig.Country>,
    quotes: Map<String, AtlasMarket.Quote>,
    colors: Map<String, Int>,
    byPrice: Boolean,
    loading: Boolean,
    failed: Int,
    toggle: (() -> Unit)?,
    sort: (Boolean) -> Unit,
    format: (Double?) -> String,
    collapsedHeight: (Int) -> Unit = {},
    choose: (String) -> Unit,
) {
    val current = market.getCode()
    val summary =
        when {
            quote == null && loading -> stringResource(R.string.atlas_loading)
            quote == null || quote.published == 0 -> stringResource(R.string.atlas_missing)
            quote.zones.size == 1 -> stringResource(R.string.atlas_single)
            quote.published < quote.zones.size ->
                stringResource(R.string.atlas_partial, quote.published, quote.zones.size)
            else -> stringResource(R.string.atlas_zone_mean, quote.published)
        }
    val expander =
        if (toggle == null) Modifier
        else
            Modifier.clickable(onClick = toggle).pointerInput(open) {
                detectVerticalDragGestures { change, dy ->
                    if ((dy < -4f && !open) || (dy > 4f && open)) {
                        change.consume()
                        toggle()
                    }
                }
            }
    Lens(
        Modifier.fillMaxWidth().testTag("market-panel"),
        radius = 29.dp,
        tint = Color(0xb3111c33),
        wideRefraction = true,
        blur = 14.dp * (1f + .4f * expansion),
    ) {
        Column(
            Modifier.fillMaxWidth()
                .clip(RoundedCornerShape(29.dp))
                .onSizeChanged { if (expansion == 0f) collapsedHeight(it.height) }
        ) {
            Row(
                Modifier.fillMaxWidth()
                    .testTag("market-header")
                    .then(expander)
                    .padding(
                        start = 19.dp,
                        end = 19.dp,
                        top = 18.dp,
                        bottom = (9f + 4f * expansion).dp,
                    ),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Box(
                    Modifier.size(41.dp)
                        .background(Color(colors[current] ?: 0xffa8b8cc.toInt()), CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Ink(current, 14, 740, color = Color(0xff131c2d))
                }
                Column(Modifier.weight(1f)) {
                    Ink(market.getDisplayName(), 17, 730)
                    Ink(summary, 12, 500, color = Color(0xffc4d2eb))
                }
                Column(horizontalAlignment = Alignment.End) {
                    Ink(format(quote?.mean), 20, 740)
                    Ink(stringResource(R.string.atlas_unit), 12)
                }
                if (toggle != null)
                    Glyph(
                        R.drawable.ic_chevron_down_24,
                        R.string.atlas_markets,
                        20,
                        Modifier.rotate(180f * (1f - expansion)),
                    )
            }
            if (expansion < 1f) {
                Row(
                    Modifier.fillMaxWidth().revealHeight(1f - expansion)
                        .then(expander)
                        .padding(start = 20.dp, end = 20.dp, top = 6.dp, bottom = 19.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(9.dp),
                ) {
                    Ink(stringResource(R.string.atlas_markets), 13, 660)
                    val prices = quotes.values.map { it.mean }.filter { it.isFinite() }
                    Ink(format(prices.minOrNull()), 12)
                    Spacer(
                        Modifier.weight(1f)
                            .height(6.dp)
                            .background(
                                Brush.horizontalGradient(
                                    (0..4).map { Color(MarketGlobeView.priceColor(it / 4f)) }
                                ),
                                CircleShape,
                            )
                    )
                    Ink(format(prices.maxOrNull()), 12)
                }
            }
            if (expansion > 0f) {
                val scroll = rememberLazyListState()
                LazyColumn(
                    Modifier.fillMaxWidth().revealHeight(expansion).testTag("markets")
                        .fadeListEdges(scroll),
                    state = scroll,
                    contentPadding =
                        PaddingValues(start = 12.dp, end = 12.dp, top = 3.dp, bottom = 26.dp),
                ) {
                    if (market.hasMultipleAreas())
                        items(market.getAreas()) { zone ->
                            val i = market.getAreas().indexOf(zone)
                            Row(
                                Modifier.padding(horizontal = 8.dp, vertical = 5.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Ink(zone.getLabel(), 13, 540, Modifier.weight(1f))
                                Ink(format(quote?.zones?.getOrNull(i)), 13, 700)
                            }
                        }
                    item {
                        Row(
                            Modifier.padding(start = 8.dp, top = 10.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Column(Modifier.weight(1f)) {
                                Ink(stringResource(R.string.atlas_markets), 20, 740)
                                Ink(
                                    stringResource(
                                        R.string.atlas_coverage,
                                        colors.size,
                                        order.size,
                                    ),
                                    12,
                                    510,
                                )
                            }
                            Row(
                                Modifier.background(Color(0x22000000), CircleShape).padding(3.dp),
                            ) {
                                listOf(true, false).forEach { price ->
                                    val active = byPrice == price
                                    val fill by animateColorAsState(if (active) Color(0xffa0e4e3) else Color.Transparent)
                                    Box(
                                        Modifier.size(46.dp, 42.dp).pressTab(active) { sort(price) }
                                            .background(fill, CircleShape),
                                        contentAlignment = Alignment.Center,
                                    ) {
                                        CompositionLocalProvider(
                                            LocalContentColor provides if (active) Color(0xff10273a) else Color.White
                                        ) {
                                            Glyph(
                                                if (price) R.drawable.ic_sort_price else R.drawable.ic_sort_name,
                                                if (price) R.string.atlas_sort_price else R.string.atlas_sort_name,
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        if (loading) LinearProgressIndicator(Modifier.fillMaxWidth())
                        if (failed > 0) Ink(stringResource(R.string.atlas_fetch_issue), 12)
                    }
                    items(order, key = { it.getCode() }) { country ->
                        val code = country.getCode()
                        Row(
                            Modifier.animateItem()
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(16.dp))
                                .background(
                                    if (code == current) Color(0x22ffffff) else Color.Transparent
                                )
                                .clickable { choose(code) }
                                .heightIn(min = 44.dp)
                                .padding(horizontal = 10.dp, vertical = 9.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            Spacer(
                                Modifier.size(11.dp)
                                    .background(
                                        Color(colors[code] ?: 0xff68738f.toInt()),
                                        CircleShape,
                                    )
                            )
                            Ink(country.getDisplayName(), 15, 590, Modifier.weight(1f))
                            Ink(format(quotes[code]?.mean), 15, 690)
                        }
                    }
                    item {
                        Ink(
                            stringResource(R.string.atlas_source),
                            11,
                            modifier = Modifier.padding(12.dp),
                            color = Color(0xffc4d2eb),
                        )
                    }
                }
            }
        }
    }
}
