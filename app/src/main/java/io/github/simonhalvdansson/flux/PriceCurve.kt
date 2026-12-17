package io.github.simonhalvdansson.flux

import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import io.github.simonhalvdansson.flux.PriceFetcher.PriceEntry
import kotlin.math.abs
import kotlin.math.roundToInt

internal const val CHART_MODE = "main_activity_chart_mode"
internal const val CHART_AXIS = "main_activity_show_y_axis"
internal const val CHART_POOL = "main_activity_bar_pool_mode"

internal fun Modifier.pointerClear(clear: () -> Unit) =
    pointerInput(Unit) {
        awaitEachGesture {
            awaitFirstDown(requireUnconsumed = false, pass = PointerEventPass.Initial)
            clear()
        }
    }

// Animate a whole series on one clock. A new target starts from the last drawn values,
// even if the previous interpolation was interrupted.
@Composable
internal fun animatedSeries(target: FloatArray, duration: Int): State<FloatArray> {
    val values = remember(target.size) { mutableStateOf(target) }
    LaunchedEffect(target) {
        val from = values.value
        if (!from.contentEquals(target)) {
            animate(0f, 1f, animationSpec = tween<Float>(duration)) { fraction, _ ->
                values.value = FloatArray(target.size) { i ->
                    androidx.compose.ui.util.lerp(from[i], target[i], fraction)
                }
            }
        }
    }
    return values
}

@Composable
internal fun PriceCurve(
    rows: List<PriceEntry>,
    market: Market,
    selected: Int,
    inspect: (Int) -> Unit,
    preview: Boolean = false,
    height: Dp = 183.dp,
) {
    LocalVersion.current
    val prefs = LocalSettings.current
    val mode = prefs.getInt(CHART_MODE, 0)
    val pooling = prefs.getInt(CHART_POOL, 0)
    val axis = prefs.getBoolean(CHART_AXIS, true)
    val country = market.country
    val current = CurrentPriceResolver.findCurrentEntry(rows)
    val zone = market.region.getZoneId()
    val hourly =
        remember(rows, current, pooling) {
            val hours = PriceFetcher.aggregateToHourly(rows, pooling)
            val start =
                (CurrentPriceResolver.findCurrentIndex(hours) - 3).coerceIn(
                    0,
                    (hours.size - 24).coerceAtLeast(0),
                )
            val slice = hours.drop(start).take(24)
            if (current == null) slice
            else BarChartUtils.applyCurrentPriceToDisplayedBars(slice, current)
        }
    if (hourly.isEmpty()) return
    val start = hourly.first().startTime.toEpochSecond()
    val end = hourly.last().endTime.toEpochSecond()
    val span = (end - start).coerceAtLeast(1)
    val intervals = remember(rows, start, end) {
        rows.filter {
            it.endTime.toEpochSecond() > start && it.startTime.toEpochSecond() < end
        }
    }
    val source = if (mode == 0) hourly else intervals
    val barAlpha by animateFloatAsState(if (mode == 0) 1f else 0f, tween(320))
    val steps by animateFloatAsState(if (mode == 2) 1f else 0f, tween(320))
    val prices by key(market, start) {
        val target = remember(hourly) { FloatArray(hourly.size) { hourly[it].pricePerKwh.toFloat() } }
        animatedSeries(target, 340)
    }
    if (source.isEmpty()) return
    val peak = source.maxOf { abs(it.pricePerKwh) }.coerceAtLeast(.001)
    val roundedMax = ChartYAxisUtils.resolveRoundedScaleMax(peak)
    val axisProgress by animateFloatAsState(if (axis) 1f else 0f, tween(340))
    val peakProgress by animateFloatAsState((if (axis) roundedMax else peak).toFloat(), tween(340))
    val ink = LocalContentColor.current
    val primary = MaterialTheme.colorScheme.primary
    val highlight = if (LocalNight.current) Color(0xff83ecce) else Color(0xff006c59)
    val measurer = rememberTextMeasurer(cacheSize = 40)
    val labels =
        remember(country, roundedMax, ink, measurer) {
            ChartYAxisUtils.TICK_FRACTIONS.map {
                measurer.measure(
                    ChartYAxisUtils.formatAxisValue(roundedMax * it, country),
                    TextStyle(
                        color = ink,
                        fontFamily = rounded,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                    ),
                )
            }
        }
    val timeLabels =
        remember(hourly, zone, ink, measurer) {
            hourly.map {
                measurer.measure(
                    it.startTime.atZoneSameInstant(zone).hour.toString().padStart(2, '0'),
                    TextStyle(
                        color = ink,
                        fontFamily = rounded,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold,
                    ),
                )
            }
        }
    val gutterWidth by animateFloatAsState(
        with(LocalDensity.current) { labels.maxOf { it.size.width } + 8.dp.toPx() },
        tween(340),
    )
    val description = stringResource(R.string.chart_inspect_label)
    val previous = stringResource(R.string.chart_previous_hour)
    val next = stringResource(R.string.chart_next_hour)
    val context = LocalContext.current
    val selectedRow = source.getOrNull(selected)
    val readout = selectedRow?.let {
        PriceWindowFormatter.range(
            context,
            it.startTime.toInstant(),
            it.endTime.toInstant(),
            zone,
        ) + "   " + market.price(it.pricePerKwh, prefs) + "\u00a0" + market.unit(prefs).replace("/", "/\u2060")
    }
    fun xFraction(entry: PriceEntry) = (entry.startTime.toEpochSecond() - start).toFloat() / span
    fun endFraction(entry: PriceEntry) = (entry.endTime.toEpochSecond() - start).toFloat() / span
    BoxWithConstraints(
        Modifier.fillMaxWidth().height(if (preview) 148.dp else height).testTag("price-chart")
    ) {
        val chartWidth = constraints.maxWidth
        val gestures =
            if (preview) Modifier
            else
                Modifier.semantics {
                        contentDescription = description
                        readout?.let { stateDescription = it }
                        customActions =
                            listOf(previous to -1, next to 1).map { (title, step) ->
                                CustomAccessibilityAction(title) {
                                    val focus =
                                        if (selected >= 0) selected
                                        else CurrentPriceResolver.findCurrentIndex(source)
                                    inspect((focus + step).coerceIn(source.indices))
                                    true
                                }
                            }
                    }
                    .pointerInput(source, axis) {
                        val gutter = if (axis) labels.maxOf { it.size.width } + 8.dp.toPx() else 0f
                        fun pick(x: Float) {
                            val f = ((x - gutter) / (size.width - gutter)).coerceIn(0f, 1f)
                            inspect(source.indexOfLast { xFraction(it) <= f }.coerceAtLeast(0))
                        }
                        awaitEachGesture {
                            val origin = awaitFirstDown()
                            var dragging = false
                            var remaining = InspectHoldMillis
                            while (true) {
                                val event = if (dragging) awaitPointerEvent()
                                    else withTimeoutOrNull(remaining) { awaitPointerEvent() }
                                if (event == null) {
                                    pick(origin.position.x)
                                    dragging = true
                                    continue
                                }
                                val point = event.changes.first()
                                remaining = InspectHoldMillis - (point.uptimeMillis - origin.uptimeMillis)
                                if (point.isConsumed) {
                                    inspect(-1)
                                    break
                                }
                                val diff = point.position - origin.position
                                if (
                                    !dragging &&
                                        abs(diff.y) > viewConfiguration.touchSlop &&
                                        abs(diff.y) > abs(diff.x)
                                ) {
                                    inspect(-1)
                                    break
                                }
                                if (!point.pressed && !dragging) pick(point.position.x)
                                if (abs(diff.x) > viewConfiguration.touchSlop) dragging = true
                                if (dragging) {
                                    point.consume()
                                    pick(point.position.x)
                                }
                                if (!point.pressed) break
                            }
                        }
                    }
        Canvas(Modifier.fillMaxSize().then(gestures)) {
            val margin = gutterWidth * axisProgress
            val h = size.height - 24.dp.toPx()
            val w = (size.width - margin).coerceAtLeast(1f)
            val step = w / hourly.size
            val scale = peakProgress.coerceAtLeast(.00001f)
            fun topOf(price: Float) = h - h * (abs(price) / scale).coerceIn(.015f, 1f)
            fun y(row: PriceEntry) = topOf(row.pricePerKwh.toFloat())
            fun x(row: PriceEntry) = margin + w * xFraction(row)
            if (axisProgress > 0f)
                labels.forEachIndexed { index, label ->
                    val dy = h * (1f - ChartYAxisUtils.TICK_FRACTIONS[index])
                    drawText(
                        label,
                        topLeft = Offset(0f, dy - label.size.height / 2f),
                        alpha = axisProgress,
                    )
                    drawLine(
                        ink.copy(alpha = .16f * axisProgress),
                        Offset(margin, dy),
                        Offset(size.width, dy),
                        1.dp.toPx(),
                    )
                }
            val stride = if (step > 25.dp.toPx()) 1 else if (step < 12.dp.toPx()) 4 else 2
            for (i in timeLabels.indices step stride) {
                val label = timeLabels[i]
                val x = margin + (i + .5f) * step - label.size.width / 2f
                drawText(
                    label,
                    topLeft =
                        Offset(
                            x.coerceIn(0f, (size.width - label.size.width).coerceAtLeast(0f)),
                            h + 6.dp.toPx(),
                        ),
                )
            }
            if (barAlpha > 0f) {
                hourly.forEachIndexed { i, row ->
                    val past = current != null && row.endTime <= current.startTime
                    val live =
                        current != null &&
                            row.startTime < current.endTime &&
                            row.endTime > current.startTime
                    val tone = if (prices[i] < 0) highlight else primary
                    val color =
                        when {
                            selected == i -> ink
                            live -> tone
                            past -> tone.copy(alpha = .38f)
                            else -> tone.copy(alpha = .77f)
                        }
                    val top = topOf(prices[i])
                    drawRoundRect(
                        color.copy(alpha = color.alpha * barAlpha),
                        Offset(margin + step * (i + .077f), top),
                        Size(step * .846f, h - top),
                        CornerRadius(step / 2),
                    )
                }
            }
            if (barAlpha < 1f && intervals.isNotEmpty()) {
                val lineAlpha = 1f - barAlpha
                val path = Path()
                path.moveTo(margin, y(intervals.first()))
                intervals.forEachIndexed { i, row ->
                    val right = margin + w * endFraction(row)
                    val p = y(row)
                    val nextY = y(intervals.getOrElse(i + 1) { row })
                    // Shorten the curved part of each interval to a vertical step.
                    val bend = androidx.compose.ui.util.lerp(x(row), right, steps)
                    val mid = (bend + right) / 2
                    path.lineTo(bend, p)
                    path.cubicTo(mid, p, mid, nextY, right, nextY)
                }
                drawPath(
                    path,
                    primary,
                    alpha = lineAlpha,
                    style =
                        Stroke(
                            (3f - .75f * steps).dp.toPx(),
                            cap = StrokeCap.Round,
                        ),
                )
                path.lineTo(size.width, h)
                path.lineTo(margin, h)
                path.close()
                drawPath(
                    path,
                    Brush.verticalGradient(listOf(primary.copy(alpha = .38f), Color.Transparent)),
                    alpha = lineAlpha,
                )
                for (row in intervals) {
                    if (row.pricePerKwh < 0 || row === current || row === selectedRow) {
                        drawCircle(
                            if (row === selectedRow) ink
                            else if (row === current) primary else highlight,
                            if (row === selectedRow || row === current) 5.dp.toPx()
                            else 2.dp.toPx(),
                            Offset(x(row), y(row)),
                            alpha = lineAlpha,
                        )
                    }
                }
            }
        }
        val width = minOf(244.dp, maxWidth)
        val lift = if (height < 170.dp) 1.dp else 7.dp
        val target =
            if (selectedRow == null || readout == null) null
            else {
                val margin = gutterWidth * axisProgress
                val center =
                    margin +
                        (chartWidth - margin) *
                            (xFraction(selectedRow) + endFraction(selectedRow)) / 2
                val px = with(LocalDensity.current) { width.toPx() }
                val right = (chartWidth - px).coerceAtLeast(0f)
                (center - px / 2).coerceIn(minOf(margin, right), right) to readout
            }
        var held by remember { mutableStateOf<Pair<Float, String>?>(null) }
        if (target != null) SideEffect { held = target }
        // Position the entire transition. An offset inside its fading layer is clipped to
        // the original readout bounds while the layer is being composited.
        val position by animateFloatAsState(
            (target ?: held)?.first ?: 0f,
            if (held == null) snap() else spring(.89f, 680f),
            label = "Chart readout",
        )
        AnimatedVisibility(
            target != null,
            modifier = Modifier.offset { IntOffset(position.roundToInt(), -lift.roundToPx()) },
            enter =
                fadeIn(tween(155)) +
                    scaleIn(spring(.78f, 530f), initialScale = .85f) +
                    slideInVertically(tween(175)) { it / 4 },
            exit = fadeOut(tween(135)) + scaleOut(tween(150), targetScale = .92f),
        ) {
            val text = (target ?: held)?.second ?: return@AnimatedVisibility
            DisposableEffect(Unit) { onDispose { held = null } }
            Lens(
                Modifier.width(width)
                    .testTag("inspection"),
                17.dp,
                frost(true),
            ) {
                Crossfade(text, animationSpec = tween(100)) {
                    Ink(it, 12, 700, Modifier.padding(horizontal = 10.dp, vertical = 8.dp))
                }
            }
        }
    }
}
