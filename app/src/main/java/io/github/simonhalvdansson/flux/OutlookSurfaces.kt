package io.github.simonhalvdansson.flux

import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.layout
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.util.lerp
import androidx.compose.ui.zIndex
import java.time.Instant
import kotlin.math.abs
import kotlin.math.roundToInt
import kotlinx.coroutines.launch

internal data class OutlookData(
    val frame: QuoteFrame,
    val clock: Instant,
    val loading: Boolean,
    val day: DayTransition,
    val selectDay: (Int) -> Unit,
)

// Reserve the card's space in the dashboard. The actual glass and its content
// live at the window level so a page can leave through the edge of the screen
// and the same card can grow above its column into a sheet.
@Composable
internal fun OutlookSlot(
    state: OutlookState, height: Dp, chartHeight: Dp, compact: Boolean, minimal: Boolean,
) {
    val density = LocalDensity.current
    SideEffect {
        state.compact = compact
        state.chartHeight = chartHeight
        state.minimal = minimal
    }
    Spacer(
        Modifier.fillMaxWidth()
            .height(if (state.hidden) 0.dp else minOf(height, with(density) { state.overviewHeight.toDp() }))
            .onGloballyPositioned {
                val pos = it.positionInRoot()
                val bottom = pos.y + it.size.height
                state.slot = Rect(pos.x, bottom - with(density) { height.toPx() }, pos.x + it.size.width, bottom)
            }
    )
}

@Composable
internal fun DashboardOutlook(
    state: OutlookState,
    data: OutlookData,
    scroll: ScrollState,
    expansion: Float,
    preview: Boolean,
) {
    val scope = rememberCoroutineScope()
    val drag = state.vertical
    LaunchedEffect(state.pageRevision) {
        if (state.pageRevision > 0) scroll.scrollTo(0)
    }
    val hiding by animateFloatAsState(
        drag?.let { (-it).coerceAtLeast(0f) } ?: if (state.hidden) 1f else 0f,
        when {
            drag != null -> snap()
            state.hidden -> MotionScheme.expressive().slowEffectsSpec()
            else -> MotionScheme.expressive().defaultSpatialSpec()
        },
        label = "Hide outlook",
    )
    val hide = (drag?.let { -it } ?: hiding).coerceIn(0f, 1f)
    SideEffect { state.displayedLevel = expansion - hide }
    val slot = state.slot
    if (slot.isEmpty || state.hidden && hide >= 1f) return
    val overscroll = rememberOverscrollEffect()
    val showMore = stringResource(R.string.expand_outlook)
    val hidePanel = stringResource(R.string.hide_outlook)
    val label = stringResource(R.string.collapse_outlook)
    val collapse = {
        state.settleAt(PanelLevel.Overview)
        if (scroll.value > 0) scope.launch { scroll.animateScrollTo(0) }
        Unit
    }
    val inSheet = expansion > 0f || state.details
    val gestures = if (preview) Modifier else Modifier
        .panelGestures(state, scope, scroll, overscroll)
        .overscroll(overscroll)
        .semantics {
            if (state.details) collapse(label) { collapse(); true }
            else {
                expand(showMore) { state.settleAt(PanelLevel.Details); true }
                dismiss(hidePanel) { state.settleAt(PanelLevel.Hidden); true }
            }
        }
    val density = LocalDensity.current
    val direction = LocalLayoutDirection.current
    val safe = WindowInsets.safeDrawing
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val pad = with(density) { 14.dp.toPx() }
        val left = safe.getLeft(density, direction) + pad
        val right = constraints.maxWidth - safe.getRight(density, direction) - pad
        val top = safe.getTop(density) + pad
        val bottom = constraints.maxHeight - safe.getBottom(density) - pad
        val available = (bottom - top).coerceAtLeast(1f)
        val windowWidth = constraints.maxWidth
        val sheetWidth = minOf(right - left, with(density) { 620.dp.toPx() }).coerceAtLeast(1f)
        val sheetHeight = minOf(available, maxOf(available * .84f, with(density) { 560.dp.toPx() }))
        val sheetTop = bottom - sheetHeight
        val normalHeight = state.overviewHeight.toFloat().coerceIn(1f, slot.height)
        val normalTop = slot.bottom - normalHeight
        SideEffect { state.expandTravel = (normalTop - sheetTop).coerceAtLeast(with(density) { 64.dp.toPx() }) }
        val width = lerp(slot.width, sheetWidth, expansion)
        val height = if (inSheet) lerp(normalHeight, sheetHeight, expansion) else slot.height
        val x = lerp(slot.left, (left + right - sheetWidth) / 2, expansion)
        val y = if (inSheet) lerp(normalTop, sheetTop, expansion) else slot.top
        val sheetLayout = with(density) { SurfaceLayout(sheetWidth.toDp(), sheetHeight.toDp(), fontScale) }
        val radius = if (state.compact) 24.dp else 30.dp
        val corner = radius + (32.dp - radius) * expansion
        val tint = androidx.compose.ui.graphics.lerp(frost(), frost(true), expansion)
        if (inSheet) Spacer(
            Modifier.matchParentSize().background(Color(0xff000617).copy(alpha = .40f * expansion))
                .tapBarrier(collapse)
        )
        Box(
            Modifier.absoluteOffset { IntOffset(x.roundToInt(), y.roundToInt()) }
                .size(with(density) { width.toDp() }, with(density) { height.toDp() }),
            contentAlignment = Alignment.BottomCenter,
        ) {
            // Keep backdrop sampling in sync with placement and let both cards
            // cross the dashboard margins. Only the window clips the page.
            fun Modifier.pageOffset(index: Int) = layout { measurable, constraints ->
                val child = measurable.measure(constraints)
                layout(child.width, child.height) {
                    val distance = index - state.tab + state.slide
                    val gap = PageGap.toPx()
                    val shift = (distance * (child.width + gap)).roundToInt()
                    val margin = if (distance < 0f) slot.left else windowWidth - slot.right
                    // In a two-column layout the page would otherwise be left
                    // fully visible over the price as soon as the swipe commits.
                    if (margin > gap && abs(distance) > .48f) {
                        child.placeWithLayer(shift, 0) {
                            alpha = ((1f - abs(distance)) / .52f).coerceIn(0f, 1f)
                        }
                    } else child.place(shift, 0)
                }
            }
            val adjacent = when {
                state.slide < 0f -> state.tab + 1
                state.slide > 0f -> state.tab - 1
                else -> -1
            }
            if (adjacent in 0..2) key(adjacent) {
                Lens(Modifier.fillMaxWidth().pageOffset(adjacent).clearAndSetSemantics {}, radius) {
                    Box(Modifier.clip(RoundedCornerShape(radius))) {
                        PanelBody(adjacent, data, state, interactive = false)
                    }
                }
            }
            key(state.pageRevision) {
                Lens(
                    Modifier.fillMaxWidth().pageOffset(state.tab).then(gestures)
                        .testTag(if (inSheet) "outlook-sheet" else "outlook")
                        .then(if (state.hidden) Modifier.clearAndSetSemantics {} else Modifier)
                        .graphicsLayer {
                            val finish = ((hide - .62f) / .38f).coerceIn(0f, 1f)
                            alpha = 1f - finish
                            scaleX = 1f - .65f * finish * finish
                        },
                    corner, tint,
                ) {
                    // Measure at the original size throughout a downward pull.
                    // Clip the contents inside the shrinking, still-rounded lens.
                    Column(
                        Modifier.fillMaxWidth().clip(RoundedCornerShape(corner))
                            .layout { measurable, constraints ->
                                val child = measurable.measure(constraints)
                                val visible = (child.height * (1f - hide)).roundToInt().coerceAtLeast(1)
                                layout(child.width, visible) {
                                    child.placeWithLayer(0, 0) {
                                        alpha = (1f - hide / .62f).coerceIn(0f, 1f)
                                    }
                                }
                            }.then(if (inSheet) Modifier.fillMaxHeight() else Modifier)
                    ) {
                        if (inSheet) {
                            Box(
                                Modifier.fillMaxWidth().height(48.dp * expansion)
                                    .graphicsLayer { alpha = expansion }
                                    .clickable(onClickLabel = label, onClick = collapse),
                                contentAlignment = Alignment.Center,
                            ) {
                                Spacer(Modifier.size(38.dp, 5.dp).background(LocalContentColor.current.copy(alpha = .44f), CircleShape))
                                Glyph(R.drawable.ic_chevron_down_24, null, 22, Modifier.align(Alignment.CenterEnd).padding(end = 16.dp))
                            }
                        }
                        Row(Modifier.fillMaxWidth().verticalScroll(scroll)) {
                            val side = sheetLayout.sideBySide && data.frame.rows.isNotEmpty()
                            val main = if (side) Modifier.width(with(density) { lerp(slot.width, sheetWidth / 2, expansion).toDp() })
                                else Modifier.fillMaxWidth()
                            Column(main) {
                                AnimatedContent(
                                    state.tab to data.frame,
                                    modifier = Modifier.onSizeChanged {
                                        if (!inSheet || state.overviewHeight == 0)
                                            state.overviewHeight = it.height
                                    },
                                    contentKey = { Triple(it.first, it.second.market, it.second.rows.isEmpty()) },
                                    transitionSpec = {
                                        (fadeIn(tween(170, 92)) togetherWith fadeOut(tween(110))).using(
                                            SizeTransform { _, _ -> MotionScheme.expressive().defaultSpatialSpec() }
                                        )
                                    },
                                    contentAlignment = Alignment.Center,
                                    label = "Panel",
                                ) { (panel, quote) ->
                                    PanelBody(panel, if (data.frame === quote) data else data.copy(frame = quote), state)
                                }
                                if (!side && inSheet) Details(state.tab, data, expansion, Modifier.fillMaxWidth())
                            }
                            if (side && inSheet) Details(
                                state.tab, data, expansion,
                                Modifier.weight(1f).wrapContentWidth(Alignment.Start, unbounded = true)
                                    .requiredWidth(sheetLayout.width / 2),
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun Details(tab: Int, data: OutlookData, progress: Float, modifier: Modifier) {
    if (data.frame.rows.isEmpty() || progress <= .15f) return
    Column(
        modifier.padding(horizontal = 16.dp).padding(bottom = 24.dp)
            .graphicsLayer { alpha = ((progress - .15f) * 1.5f).coerceIn(0f, 1f) }
    ) { PanelDetails(tab, data) }
}

@Composable
private fun PanelBody(
    panel: Int,
    data: OutlookData,
    state: OutlookState,
    interactive: Boolean = true,
) {
    val quote = data.frame
    val prefs = LocalSettings.current
    val small = state.compact
    val minimal = state.minimal
    val chartHeight = state.chartHeight
    Column(
        Modifier.fillMaxWidth().padding(
            horizontal = if (small) 13.dp else 16.dp,
            vertical = if (small) 9.dp else 14.dp,
        )
    ) {
        PanelHeading(panel, if (panel == 0) quote.market.unit(prefs) else "", small)
        Spacer(Modifier.height(if (small) 5.dp else 9.dp))
        if (quote.rows.isEmpty()) {
            Box(Modifier.fillMaxWidth().height(minOf(148.dp, chartHeight)), contentAlignment = Alignment.Center) {
                if (data.loading) CircularProgressIndicator(Modifier.size(25.dp), strokeWidth = 3.dp)
                else Ink(stringResource(R.string.current_price_unavailable))
            }
        } else when (panel) {
            0 -> PriceCurve(
                quote.rows, quote.market, state.inspection, { state.inspection = it }, height = chartHeight,
            )
            1 -> Planner(quote.rows, quote.market, data.clock, small, minimal)
            2 -> DailyRows(
                quote.days, quote.market, small, minimal,
                transition = if (interactive) data.day else null,
                select = data.selectDay,
            )
        }
    }
}

internal class SurfaceLayout(val width: Dp, height: Dp, fontScale: Float) {
    val short = height < 515.dp || fontScale > 1.25f
    val sideBySide = height < 515.dp && width >= 560.dp && fontScale <= 1.25f
}

/** The selected daily row grows to its dialog bounds and returns on the same path. */
@Composable
internal fun DaySurface(
    origin: Rect,
    progress: Float,
    dismiss: () -> Unit,
    content: @Composable (SurfaceLayout) -> Unit,
) {
    val density = LocalDensity.current
    val direction = LocalLayoutDirection.current
    val safe = WindowInsets.safeDrawing
    BoxWithConstraints(
        Modifier.fillMaxSize().zIndex(2f).background(Color(0xff000617).copy(alpha = .40f * progress))
            .tapBarrier(dismiss),
    ) {
        val left = safe.getLeft(density, direction)
        val right = constraints.maxWidth - safe.getRight(density, direction)
        val top = safe.getTop(density)
        val bottom = constraints.maxHeight - safe.getBottom(density)
        val pad = with(density) { 14.dp.toPx() }
        val available = (bottom - top - 2 * pad).coerceAtLeast(1f)
        val width = minOf(right - left - 2 * pad, with(density) { 528.dp.toPx() }).coerceAtLeast(1f)
        val height = minOf(available, with(density) { 670.dp.toPx() })
        val x = (left + right - width) / 2
        val y = (top + bottom - height) / 2
        val source = if (origin.isEmpty) Rect(x, y + height * .7f, x + width, y + height) else origin
        val w = lerp(source.width, width, progress)
        val h = lerp(source.height, height, progress)
        val radius = 19.dp + 13.dp * progress
        val targetWidth = with(density) { width.toDp() }
        val targetHeight = with(density) { height.toDp() }
        val layout = SurfaceLayout(targetWidth, targetHeight, density.fontScale)
        val shape = RoundedCornerShape(radius)
        Box(
            Modifier.absoluteOffset {
                IntOffset(lerp(source.left, x, progress).roundToInt(), lerp(source.top, y, progress).roundToInt())
            }.size(with(density) { w.toDp() }, with(density) { h.toDp() })
                .testTag("day-sheet").tapBarrier(),
        ) {
            GlassPane(
                LocalScene.current, androidx.compose.ui.graphics.lerp(frost(), frost(true), progress),
                Modifier.matchParentSize().graphicsLayer {
                    alpha = (progress * 10f).coerceIn(0f, 1f)
                },
                radius, 14.dp,
            )
            Spacer(
                Modifier.matchParentSize().clip(shape)
                    .background(dayTint().copy(alpha = dayTint().alpha * (1f - progress)))
            )
            Box(Modifier.matchParentSize().clip(shape)) {
                Box(
                    Modifier.wrapContentSize(Alignment.TopStart, unbounded = true)
                        .requiredSize(with(density) { w.toDp() }, targetHeight)
                ) { content(layout) }
            }
        }
    }
}

@Composable
private fun PanelDetails(tab: Int, data: OutlookData) {
    val quote = data.frame
    val market = quote.market
    val prefs = LocalSettings.current
    val zone = market.region.getZoneId()
    val context = LocalContext.current
    val unit = market.unit(prefs)
    val title = when (tab) {
        0 -> R.string.outlook_prices
        1 -> R.string.outlook_windows
        else -> R.string.outlook_daily
    }
    @Composable fun Heading() = Ink(stringResource(title), 17, 720, Modifier.padding(vertical = 12.dp))
    if (tab != 1) Heading()
    when (tab) {
        0 -> {
            val upcoming = remember(quote.rows, data.clock) {
                quote.rows.filter { it.endTime.toInstant().isAfter(data.clock) }.take(24)
            }
            val peak = upcoming.maxOfOrNull { abs(it.pricePerKwh) }?.coerceAtLeast(.001) ?: 1.0
            for (entry in upcoming) {
                val price = entry.pricePerKwh
                DetailLine(
                    PriceWindowFormatter.range(context, entry.startTime.toInstant(), entry.endTime.toInstant(), zone),
                    market.price(price, prefs) + " " + unit,
                    (abs(price) / peak).toFloat(),
                )
            }
            if (upcoming.isEmpty()) Ink(stringResource(R.string.dashboard_no_interval))
        }
        1 -> {
            LocalVersion.current
            val hours = prefs.plannerHours()
            val windows = remember(quote.rows, hours, data.clock) {
                CheapestWindowResolver.nextWindows(quote.rows, data.clock, hours, 7).drop(1)
            }
            if (windows.isNotEmpty()) Heading()
            for (window in windows) {
                val days = PriceWindowFormatter.days(context, window.start, window.end, zone, data.clock)
                val time = PriceWindowFormatter.range(context, window.start, window.end, zone)
                DetailLine("$days\n$time", market.price(window.averagePrice, prefs) + " " + unit)
            }
        }
        else -> for (day in quote.days) {
            if (!day.summary.hasData()) continue
            Ink(stringResource(day.titleResId), 15, 710, Modifier.padding(vertical = 6.dp))
            listOf(day.minEntry, day.maxEntry).forEachIndexed { index, entry ->
                if (entry == null) return@forEachIndexed
                val time = PriceWindowFormatter.range(context, entry.startTime.toInstant(), entry.endTime.toInstant(), zone)
                val arrow = if (index == 0) "↓" else "↑"
                DetailLine("$arrow  $time", market.price(entry.pricePerKwh, prefs) + " " + unit)
            }
        }
    }
}

@Composable
private fun DetailLine(time: String, value: String, fill: Float = 0f) {
    Box(
        Modifier.fillMaxWidth().padding(bottom = 4.dp).clip(RoundedCornerShape(14.dp))
            .background(LocalContentColor.current.copy(alpha = .055f))
    ) {
        if (fill > 0f) Box(Modifier.matchParentSize()) {
            Spacer(Modifier.fillMaxHeight().fillMaxWidth(fill).background(MaterialTheme.colorScheme.primary.copy(alpha = .14f)))
        }
        Row(
            Modifier.fillMaxWidth().heightIn(min = 44.dp).padding(horizontal = 12.dp, vertical = 7.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Ink(time, 14, 550, Modifier.weight(1f))
            Ink(value, 14, 710)
        }
    }
}
