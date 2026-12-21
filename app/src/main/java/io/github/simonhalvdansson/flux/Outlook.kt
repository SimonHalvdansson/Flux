package io.github.simonhalvdansson.flux

import android.content.SharedPreferences
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.util.lerp
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.dp
import io.github.simonhalvdansson.flux.AveragePriceSummaryResolver.DaySummary
import io.github.simonhalvdansson.flux.PriceFetcher.PriceEntry
import java.time.Instant
import java.time.format.DateTimeFormatter
import kotlin.math.abs

internal const val PLANNER_HOURS = "planner_duration_hours"

internal fun SharedPreferences.plannerHours() =
    getInt(PLANNER_HOURS, 2).takeIf { it == 1 || it == 4 } ?: 2

/** Keep the two ends and the hour units independently keyed, including 9 → 10. */
@Composable
private fun WindowTime(range: String, compact: Boolean) {
    val separator = stringResource(R.string.planner_time_range, "", "")
    val ends = range.split(separator, limit = 2)
    val size =
        when {
            compact && range.length > 15 -> 17
            compact -> 21
            range.length > 15 -> 22
            else -> 27
        }
    if (ends.size != 2 || range.length > 23 || LocalDensity.current.fontScale > 1.35f) {
        Ink(range, size, 780, Modifier.animateContentSize())
        return
    }
    Row(
        Modifier.clearAndSetSemantics { contentDescription = range }.testTag("planner-clock"),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        ends.forEachIndexed { index, time ->
            if (index > 0) Ink(separator, size, 780, lines = 1)
            val hour = time.takeWhile { it.isDigit() }
            val aligned = if (hour.length == 1) " " + time else time
            aligned.forEachIndexed { i, c ->
                val value = if (i == 0 && c == ' ') "" else c.toString()
                AnimatedContent(
                    value,
                    transitionSpec = {
                        (fadeIn(tween(150, 50)) togetherWith fadeOut(tween(105))).using(
                            SizeTransform(clip = false) { _, _ -> tween(210) }
                        )
                    },
                    label = "Time digit",
                ) { digit ->
                    if (digit.isNotEmpty()) Ink(digit, size, 780, lines = 1)
                    else Spacer(Modifier.width(0.dp))
                }
            }
        }
    }
}

@Composable
internal fun Planner(
    rows: List<PriceEntry>,
    market: Market,
    now: Instant,
    compact: Boolean = false,
    minimal: Boolean = false,
) {
    LocalVersion.current
    val context = LocalContext.current
    val prefs = LocalSettings.current
    val zone = market.region.getZoneId()
    val hours = prefs.plannerHours()
    val best = remember(rows, hours, now) { CheapestWindowResolver.find(rows, now, hours) }
    val vat = prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true)
    val fee =
        PriceDisplayUtils.parseGridFee(GridFeePreferences.getSavedGridFee(prefs, market.country)) >
            0.0
    val basis =
        when {
            vat && fee -> R.string.planner_vat_and_fee
            vat -> R.string.planner_vat
            fee -> R.string.planner_fee
            else -> R.string.planner_before_vat
        }
    Column(
        Modifier.fillMaxWidth().animateContentSize(),
        verticalArrangement = Arrangement.spacedBy(if (compact) 3.dp else 5.dp),
    ) {
        if (best == null) {
            Ink(stringResource(R.string.planner_waiting), 20, 720)
            Ink(stringResource(R.string.planner_missing_run, hours), 14)
        } else {
            val last = rows.last().endTime.toInstant()
            val horizon = (last.epochSecond - now.epochSecond).coerceAtLeast(1)
            Ink(PriceWindowFormatter.days(context, best.start, best.end, zone, now), 14, 700)
            WindowTime(PriceWindowFormatter.range(context, best.start, best.end, zone), compact)
            FlowRow(
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                val average =
                    stringResource(
                        R.string.planner_average,
                        market.price(best.averagePrice, prefs),
                        market.unit(prefs),
                    )
                listOf(average, stringResource(basis)).forEach {
                    Ink(
                        it,
                        12,
                        620,
                        Modifier.background(
                                LocalContentColor.current.copy(alpha = .1f),
                                RoundedCornerShape(10.dp),
                            )
                            .padding(
                                horizontal = if (compact) 6.dp else 9.dp,
                                vertical = if (compact) 3.dp else 6.dp,
                            ),
                    )
                }
            }
            if (!minimal) {
                val left by
                    animateFloatAsState(
                        (best.start.epochSecond - now.epochSecond).toFloat() / horizon,
                        tween(310),
                    )
                val right by
                    animateFloatAsState(
                        (best.end.epochSecond - now.epochSecond).toFloat() / horizon,
                        tween(310),
                    )
                val visible = remember(now, rows) { rows.filter { it.endTime.toInstant() > now } }
                val coverage = remember(visible, best) {
                    FloatArray(visible.size) { i ->
                        val start = visible[i].startTime.toEpochSecond()
                        val end = visible[i].endTime.toEpochSecond()
                        val overlap = minOf(end, best.end.epochSecond) - maxOf(start, best.start.epochSecond)
                        overlap.coerceAtLeast(0).toFloat() / (end - start).coerceAtLeast(1)
                    }
                }
                val inclusion by animatedSeries(coverage, 310)
                val max = visible.maxOfOrNull { abs(it.pricePerKwh) }?.coerceAtLeast(.001) ?: 1.0
                val accent = MaterialTheme.colorScheme.primary
                Canvas(
                    Modifier.fillMaxWidth()
                        .padding(top = if (compact) 2.dp else 6.dp)
                        .height(if (compact) 22.dp else 38.dp)
                ) {
                    fun x(t: Long) =
                        size.width * ((t - now.epochSecond).toFloat() / horizon).coerceIn(0f, 1f)
                    visible.forEachIndexed { i, row ->
                        val start = x(row.startTime.toEpochSecond())
                        val end = x(row.endTime.toEpochSecond())
                        val y = size.height * (.86f - .78f * (abs(row.pricePerKwh) / max).toFloat())
                        drawRect(
                            accent.copy(
                                alpha = .29f + .68f * inclusion[i]
                            ),
                            Offset(start, y),
                            androidx.compose.ui.geometry.Size(
                                end - start + .2f,
                                size.height * .86f - y,
                            ),
                        )
                    }
                    drawLine(
                        accent,
                        Offset(left * size.width, size.height),
                        Offset(right * size.width, size.height),
                        3.dp.toPx(),
                        androidx.compose.ui.graphics.StrokeCap.Round,
                    )
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Ink(stringResource(R.string.planner_now), 11, 720)
                    Ink(PriceWindowFormatter.horizon(context, last, zone, now), 11, 720)
                }
            }
        }
    }
    Spacer(Modifier.height(if (compact) 6.dp else 12.dp))
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(5.dp)) {
        val labels =
            listOf(
                R.string.planner_one_hour,
                R.string.planner_two_hours,
                R.string.planner_four_hours,
            )
        val icons =
            listOf(R.drawable.planner_oven, R.drawable.planner_washer, R.drawable.planner_car)
        listOf(1, 2, 4).forEachIndexed { i, value ->
            val active = hours == value
            val fill by
                animateColorAsState(
                    if (active) MaterialTheme.colorScheme.primary
                    else MaterialTheme.colorScheme.surface.copy(alpha = .77f)
                )
            val color by
                animateColorAsState(
                    if (active) MaterialTheme.colorScheme.onPrimary
                    else MaterialTheme.colorScheme.onSurface
                )
            val corner by animateDpAsState(if (active) 32.dp else 16.dp)
            Column(
                Modifier.weight(1f)
                    .clip(RoundedCornerShape(corner))
                    .background(fill)
                    .semantics { selected = active }
                    .clickable(role = Role.RadioButton) {
                        if (!active) {
                            prefs.edit().putInt(PLANNER_HOURS, value).apply()
                            PriceCardReceiver.requestUpdate(context, PlanWidget::class.java)
                        }
                    }
                    .heightIn(min = 42.dp)
                    .padding(vertical = if (compact) 5.dp else 7.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                if (!compact) Image(painterResource(icons[i]), null, Modifier.size(36.dp))
                Ink(stringResource(labels[i]), 13, 700, color = color)
            }
        }
    }
}

@Stable
internal class DayTransition(initialDay: Int = -1) {
    var index by mutableIntStateOf(initialDay)
    var origin by mutableStateOf(Rect.Zero)
    var compact by mutableStateOf(false)
    var minimal by mutableStateOf(false)
}

@Composable
internal fun DailyRows(
    days: List<DaySummary>,
    market: Market,
    compact: Boolean = false,
    minimal: Boolean = false,
    transition: DayTransition? = null,
    select: (Int) -> Unit,
) {
    Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
        days.forEachIndexed { index, day ->
            val active = transition != null && transition.index == index
            val position = remember { mutableStateOf(Rect.Zero) }
            Box(
                Modifier.fillMaxWidth()
                    .onGloballyPositioned {
                        position.value = it.boundsInRoot()
                        if (active) {
                            transition.origin = position.value
                            transition.compact = compact
                            transition.minimal = minimal
                        }
                    }
                    .graphicsLayer { alpha = if (active) 0f else 1f }
                    .clip(RoundedCornerShape(19.dp))
                    .background(dayTint())
                    .testTag("day-$index")
                    .clickable(enabled = day.summary.hasData()) {
                        if (transition != null) {
                            transition.origin = position.value
                            transition.index = index
                            transition.compact = compact
                            transition.minimal = minimal
                        }
                        select(index)
                    }
            ) {
                DayHeader(day, market, compact, minimal)
            }
        }
    }
}

@Composable
internal fun dayTint() = if (LocalNight.current) Color(0x22ffffff) else Color(0x74ffffff)

// Both endpoints use the same header. Move the price below the title before
// carrying it across, so the two never cross even when Back changes direction.
@Composable
private fun DayHeader(
    day: DaySummary,
    market: Market,
    compact: Boolean,
    minimal: Boolean,
    progress: Float = 0f,
    short: Boolean = false,
    dismiss: (() -> Unit)? = null,
) {
    val sum = day.summary
    val ready = sum.hasData()
    val prefs = LocalSettings.current
    val travel = FastOutSlowInEasing.transform(((progress - .28f) / .72f).coerceIn(0f, 1f))
    val lower = (progress / .54f).coerceIn(0f, 1f)
    val outgoing = (1f - progress * 3f).coerceIn(0f, 1f)
    val incoming = ((progress - .36f) * 1.8f).coerceIn(0f, 1f)
    val carryPrice = ready && day.complete && !short
    val grow = if (carryPrice) travel else 0f
    fun size(start: Int, end: Int) = lerp(start.toFloat(), end.toFloat(), progress).dp
    val gap = size(if (minimal) 6 else 9, 12)
    Layout(
        modifier = Modifier.fillMaxWidth().padding(
            horizontal = size(if (compact) 7 else 10, 16),
            vertical = size(if (compact) 4 else 10, if (short) 6 else 12),
        ),
        content = {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(gap),
            ) {
                Box(
                    Modifier.size(size(if (minimal) 28 else if (compact) 30 else 36, 44))
                        .background(MaterialTheme.colorScheme.secondaryContainer, CircleShape),
                    contentAlignment = Alignment.Center,
                ) {
                    Ink(day.date.dayOfMonth.toString(), lerp(14, 18, progress), 730,
                        color = MaterialTheme.colorScheme.onSecondaryContainer)
                }
                Column(verticalArrangement = Arrangement.spacedBy((-4).dp * travel)) {
                    Ink(
                        stringResource(day.titleResId),
                        lerp(if (minimal) 13 else if (compact) 14 else 16, 22, travel),
                        lerp(650, 760, travel), lines = if (minimal) 1 else 2,
                    )
                    if (ready && !minimal && outgoing > 0f)
                        Ink(
                            stringResource(R.string.dashboard_day_range, market.price(sum.minPrice(), prefs), market.price(sum.maxPrice(), prefs)),
                            12, 550, Modifier.graphicsLayer { alpha = outgoing }, lines = 1,
                        )
                    else if (!short && dismiss != null && progress > .33f)
                        Ink(
                            remember(day.date) { day.date.format(DateTimeFormatter.ofPattern("d MMMM yyyy")) },
                            14, 540, Modifier.graphicsLayer { alpha = incoming }, lines = 1,
                        )
                }
            }
            Ink(
                when {
                    ready && day.complete -> stringResource(
                        R.string.dashboard_day_price, market.price(sum.average(), prefs), market.unit(prefs),
                    )
                    ready -> stringResource(R.string.dashboard_partial_data)
                    else -> stringResource(R.string.dashboard_pending)
                },
                lerp(13, 27, grow), lerp(640, 780, grow),
                Modifier.graphicsLayer { alpha = if (carryPrice) 1f else outgoing },
                lines = if (minimal && grow == 0f) 1 else 2,
            )
            Box(contentAlignment = Alignment.Center) {
                if (ready && outgoing > 0f)
                    Glyph(R.drawable.ic_dashboard_next, size = 14, modifier = Modifier.graphicsLayer { alpha = outgoing })
                if (dismiss != null && incoming > 0f)
                    IconButton(onClick = dismiss, modifier = Modifier.graphicsLayer {
                        alpha = incoming
                        rotationZ = 45f * (1f - incoming)
                    }) {
                        Glyph(R.drawable.ic_dialog_close, R.string.close_dialog)
                    }
            }
        }
    ) { children, constraints ->
        val width = constraints.maxWidth
        val space = gap.roundToPx()
        val action = if (ready) lerp(14.dp.roundToPx(), 48.dp.roundToPx(), travel) else 0
        val icon = children[2].measure(Constraints.fixed(action, action))
        val inset = 6.dp.roundToPx()
        val priceWidth = lerp((if (compact) 102.dp else 134.dp).roundToPx(), width - inset, grow)
        val price = children[1].measure(Constraints(maxWidth = priceWidth.coerceIn(0, width)))
        val priceX = width - price.width - if (ready) action + space else 0
        val labelWidth = lerp(priceX, width - action, ((lower - .48f) / .24f).coerceIn(0f, 1f))
        val title = children[0].measure(Constraints(maxWidth = (labelWidth - space).coerceAtLeast(0)))
        val rowHeight = maxOf(title.height, action, lerp(price.height, 0, lower))
        val bottom = rowHeight + 14.dp.roundToPx()
        val height = if (carryPrice) lerp(rowHeight, bottom + price.height, lower) else rowHeight
        layout(width, height.coerceAtMost(constraints.maxHeight)) {
            title.placeRelative(0, (rowHeight - title.height) / 2)
            icon.placeRelative(width - action, (rowHeight - action) / 2)
            price.placeRelative(
                lerp(priceX, inset, grow),
                lerp((rowHeight - price.height) / 2, bottom, if (carryPrice) lower else 0f),
            )
        }
    }
}

@Composable
internal fun DailySheet(
    days: List<DaySummary>, index: Int, market: Market, progress: Float,
    transition: DayTransition? = null, dismiss: () -> Unit,
) {
    var last by remember { mutableIntStateOf(0) }
    if (index >= 0) SideEffect { last = index }
    if (index < 0 && transition?.index == -1) return
    if (index < 0 && progress == 0f) {
        if (transition == null) return
        // Keep this last frame at the row bounds until the underlying row
        // becomes visible in the same composition that removes the overlay.
        SideEffect { transition.index = -1 }
    }
    val day = days.getOrNull(if (index >= 0) index else last) ?: return
    val prefs = LocalSettings.current
    val context = LocalContext.current
    var density by rememberSaveable(day.date) { mutableIntStateOf(2) }
    val entries =
        remember(density, day) {
            if (density == 0) day.entries
            else PriceFetcher.aggregateConsecutive(day.entries, if (density == 1) 30 else 60, 0)
        }
    DaySurface(transition?.origin ?: Rect.Zero, progress, dismiss) { layout ->
        val short = layout.short
        val appear = ((progress - .22f) / .68f).coerceIn(0f, 1f)
        Column(Modifier.fillMaxSize()) {
            DayHeader(
                day, market, transition?.compact == true, transition?.minimal == true, progress, short, dismiss,
            )
            Column(
                Modifier.weight(1f).wrapContentWidth(unbounded = true).requiredWidth(layout.width)
                    .padding(horizontal = 16.dp).padding(bottom = 16.dp)
                    .graphicsLayer {
                        alpha = appear
                        translationY = (1f - appear) * 26.dp.toPx()
                    }
            ) {
                val scroll = rememberLazyListState()
                LaunchedEffect(density) {
                    val current = CurrentPriceResolver.findCurrentIndex(entries)
                    if (current >= 0 && !short) scroll.scrollToItem((current - 3).coerceAtLeast(0))
                }
                val summary: @Composable () -> Unit = {
                    if (day.summary.hasData()) {
                        if (short || !day.complete)
                            Ink(
                                market.price(day.summary.average(), prefs) + " " + market.unit(prefs),
                                27, 780,
                                Modifier.padding(start = 6.dp, top = 8.dp, bottom = 10.dp),
                            )
                        FlowRow(
                            Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            listOf(day.minEntry, day.maxEntry).forEachIndexed { i, entry ->
                                if (entry == null) return@forEachIndexed
                                val accent = if (i == 0) Color(0xffa6efdc) else Color(0xffffcfad)
                                Column(
                                    Modifier.weight(1f).widthIn(min = 122.dp)
                                        .background(accent.copy(alpha = if (LocalNight.current) .19f else .78f),
                                            RoundedCornerShape(18.dp))
                                        .padding(horizontal = 12.dp, vertical = 10.dp),
                                    verticalArrangement = Arrangement.spacedBy(3.dp),
                                ) {
                                    Row(verticalAlignment = Alignment.CenterVertically) {
                                        Glyph(
                                            if (i == 0) R.drawable.ic_average_min_16 else R.drawable.ic_average_max_16,
                                            size = 18,
                                        )
                                        Ink(market.price(entry.pricePerKwh, prefs), 17, 750, Modifier.padding(start = 5.dp))
                                    }
                                    Ink(
                                        PriceWindowFormatter.range(
                                            context, entry.startTime.toInstant(), entry.endTime.toInstant(), day.zoneId
                                        ),
                                        13, 600,
                                    )
                                }
                            }
                        }
                    }
                    Spacer(Modifier.height(9.dp))
                    Segments(
                        listOf(
                                R.string.average_details_density_15_minutes,
                                R.string.average_details_density_30_minutes,
                                R.string.average_details_density_hourly,
                            )
                            .map { stringResource(it) },
                        density,
                    ) {
                        density = it
                    }
                    Spacer(Modifier.height(9.dp))
                }
                val spread = day.summary.maxPrice() - day.summary.minPrice()
                if (!short) summary()
                LazyColumn(
                    Modifier.fillMaxWidth().weight(1f).clip(RoundedCornerShape(18.dp)).fadeListEdges(scroll),
                    scroll,
                ) {
                    if (short) item { summary() }
                    itemsIndexed(entries) { i, row ->
                        val active =
                            row.startTime.toInstant() <= Instant.now() &&
                                row.endTime.toInstant() > Instant.now()
                        val fill =
                            if (active) MaterialTheme.colorScheme.primary.copy(alpha = .22f)
                            else
                                LocalContentColor.current.copy(
                                    alpha = if (i % 2 == 0) .065f else .025f
                                )
                        Row(
                            Modifier.fillMaxWidth()
                                .background(fill)
                                .heightIn(min = 38.dp)
                                .padding(horizontal = 13.dp, vertical = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            val level =
                                if (spread > 0) ((row.pricePerKwh - day.summary.minPrice()) / spread).toFloat()
                                else .5f
                            Spacer(
                                Modifier.padding(end = 9.dp).size(8.dp)
                                    .background(Color(MarketGlobeView.priceColor(level)), CircleShape)
                            )
                            Ink(
                                PriceWindowFormatter.range(
                                    context,
                                    row.startTime.toInstant(),
                                    row.endTime.toInstant(),
                                    day.zoneId,
                                ),
                                13,
                                if (active) 740 else 510,
                                Modifier.weight(1f),
                            )
                            Ink(
                                market.price(row.pricePerKwh, prefs) + " " + market.unit(prefs),
                                13,
                                680,
                            )
                        }
                    }
                }
            }
        }
    }
}
