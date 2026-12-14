package io.github.simonhalvdansson.flux

import android.appwidget.AppWidgetManager
import android.content.Context
import android.content.SharedPreferences
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.PorterDuff
import android.graphics.PorterDuffXfermode
import android.util.SizeF
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.DpSize
import androidx.compose.ui.unit.dp
import androidx.core.graphics.createBitmap
import androidx.glance.*
import androidx.glance.layout.*
import kotlinx.coroutines.flow.MutableStateFlow
import java.time.ZonedDateTime
import java.time.format.DateTimeFormatter
import kotlin.math.abs
import kotlin.math.roundToInt

internal data class ChartOptions(val mode: Int, val pooling: Int, val axis: Boolean)

internal data class WidgetChart(val data: MainWidgetRenderDataResolver.RenderData,
    val plot: Bitmap?, val ticks: List<String>, val hours: List<String>, val mode: Int)

internal class ChartGlanceWidget : PriceGlanceWidget<WidgetChart>() {
    override val revision get() = updates
    private companion object { val updates = MutableStateFlow(0L) }

    override suspend fun snapshot(context: Context, widgetId: Int, prefs: SharedPreferences): WidgetChart {
        val bounds = AppWidgetManager.getInstance(context).getAppWidgetOptions(widgetId)
        val sizes = bounds.getParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES, SizeF::class.java).orEmpty()
        val width = sizes.maxOfOrNull { it.width } ?: bounds.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH, 320).toFloat()
        val height = sizes.maxOfOrNull { it.height } ?: bounds.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 150).toFloat()
        val options = ChartOptions(WidgetPreferences.getChartMode(prefs, widgetId),
            WidgetPreferences.getMainBarPoolMode(prefs, widgetId), WidgetPreferences.getMainChartShowYAxis(prefs, widgetId))
        return readWidgetChart(context, prefs, options, DpSize(width.dp, height.dp))
    }

    @Composable override fun Content(data: WidgetChart) = ChartWidgetContent(data)
}

internal fun readWidgetChart(context: Context, prefs: SharedPreferences, options: ChartOptions,
                             size: DpSize, sampleWhenEmpty: Boolean = false): WidgetChart {
    val data = MainWidgetRenderDataResolver.resolve(context, prefs, options.pooling, sampleWhenEmpty)
    if (!data.hasData) return WidgetChart(data, null, emptyList(), emptyList(), options.mode)
    val maximum = maxOf(data.barScaleMax, data.graphScaleMax)
    val scale = (if (options.axis) ChartYAxisUtils.resolveRoundedScaleMax(maximum) else maximum).takeIf { it > 0 } ?: 1.0
    // Share one transparent plot across every Glance size. Even a landscape tablet uses at most 720 KiB.
    val density = context.resources.displayMetrics.density
    val width = ((size.width.value - 24) * density).roundToInt().coerceIn(64, 768)
    val height = ((size.height.value - 68) * density).roundToInt().coerceIn(40, 240)
    val zone = RegionConfig.getZoneId(data.country)
    val now = ZonedDateTime.now(zone)
    val plot = when (options.mode) {
        WidgetPreferences.CHART_MODE_GRAPH -> GraphUtils.createLineGraphBitmapCubic(context, data.graphDisplayEntries, scale, width, height, now)
        WidgetPreferences.CHART_MODE_LINES -> GraphUtils.createStepLineGraphBitmap(context, data.graphDisplayEntries, scale, width, height)
        else -> {
            val bitmap = createBitmap(width, height)
            val canvas = Canvas(bitmap)
            val step = width.toFloat() / data.barDisplayEntries.size
            val gap = minOf(step * .11f, 2 * density)
            data.barDisplayEntries.forEachIndexed { i, entry ->
                val bar = context.getDrawable(BarChartUtils.resolveBarBackgroundRes(entry, now))!!.mutate()
                val top = height - (abs(entry.pricePerKwh) / scale * height).roundToInt().coerceIn(1, height)
                bar.setBounds((i * step + gap).toInt(), top, ((i + 1) * step - gap).roundToInt(), height)
                bar.draw(canvas)
            }
            bitmap
        }
    }
    val ticks = if (options.axis) {
        val canvas = Canvas(plot)
        val guide = Paint().apply {
            color = context.getColor(android.R.color.system_accent3_500)
            alpha = 70
            strokeWidth = density
            xfermode = PorterDuffXfermode(PorterDuff.Mode.DST_OVER)
        }
        ChartYAxisUtils.TICK_FRACTIONS.map { fraction ->
            val y = height * (1 - fraction)
            canvas.drawLine(0f, y, width.toFloat(), y, guide)
            ChartYAxisUtils.formatAxisValue(scale * fraction, data.country)
        }
    } else emptyList()
    val hour = DateTimeFormatter.ofPattern("HH", RegionConfig.getNumberLocale(data.country))
    val labels = data.barDisplayEntries.map { hour.format(it.startTime.atZoneSameInstant(zone)) }
    return WidgetChart(data, plot, ticks, labels, options.mode)
}

@Composable
internal fun ChartWidgetContent(chart: WidgetChart, preview: Boolean = false) {
    val size = LocalSize.current
    val context = LocalContext.current
    val fontScale = context.resources.configuration.fontScale.coerceAtLeast(1f)
    val compact = size.height.value / fontScale < 116
    val inset = if (compact) 5.dp else 12.dp
    ForecastSurface(inset, clickableCard = !preview) {
        val bitmap = chart.plot
        if (bitmap == null) { ForecastEmpty(); return@ForecastSurface }
        val data = chart.data
        val width = size.width - inset * 2
        val ink = GlanceTheme.colors.onSecondaryContainer
        val head = (if (compact) 25 else 54).dp * fontScale
        val axisHeight = 14.dp * fontScale
        val plotHeight = (size.height - inset * 2 - head - axisHeight).coerceAtLeast(8.dp)
        Row(GlanceModifier.fillMaxWidth().height(head), verticalAlignment = Alignment.CenterVertically) {
            if (compact) {
                ForecastPrice(data.currentPriceText, data.unitText, width * .53f, 17)
                Spacer(GlanceModifier.width(8.dp))
                WidgetLabel(data.currentTimeText.trimEnd(':'), 11, ink)
            } else {
                val showExtrema = width.value / fontScale >= 218
                Column(GlanceModifier.defaultWeight()) {
                    WidgetLabel(data.currentTimeText.trimEnd(':'), 12, ink)
                    ForecastPrice(data.currentPriceText, data.unitText, if (showExtrema) width * .48f else width, 25)
                }
                if (showExtrema) Column {
                    WidgetLabel(data.maxText, 11, ink)
                    WidgetLabel(data.minText, 11, ink)
                }
            }
        }
        val axisWidth = if (chart.ticks.isEmpty()) 0.dp else
            (chart.ticks.maxOf { it.length } * 6 + 4).dp * fontScale
        Row(GlanceModifier.fillMaxWidth().height(plotHeight)) {
            if (axisWidth > 0.dp) TickLabels(chart.ticks, axisWidth, plotHeight, fontScale)
            val mode = when (chart.mode) {
                WidgetPreferences.CHART_MODE_GRAPH -> R.string.chart_graph
                WidgetPreferences.CHART_MODE_LINES -> R.string.chart_lines
                else -> R.string.chart_bars
            }
            Image(ImageProvider(bitmap), context.getString(mode),
                GlanceModifier.defaultWeight().fillMaxHeight(), contentScale = ContentScale.FillBounds)
        }
        Row(GlanceModifier.fillMaxWidth().height(axisHeight).padding(start = axisWidth)) {
            val maxLabels = ((width - axisWidth).value / (34 * fontScale)).toInt().coerceIn(2, 8)
            val step = (chart.hours.size + maxLabels - 1) / maxLabels
            chart.hours.filterIndexed { index, _ -> index % step == 0 }.forEach {
                WidgetLabel(it, 10, ink, modifier = GlanceModifier.defaultWeight())
            }
        }
    }
}

@Composable
private fun TickLabels(ticks: List<String>, width: Dp, height: Dp, fontScale: Float) {
    val labelHeight = 13.dp * fontScale
    Column(GlanceModifier.width(width).fillMaxHeight()) {
        var bottom = 0.dp
        ticks.forEachIndexed { i, label ->
            val top = height * (1 - ChartYAxisUtils.TICK_FRACTIONS[i]) - labelHeight / 2
            if (top >= bottom && top + labelHeight <= height) {
                Spacer(GlanceModifier.height(top - bottom))
                Box(GlanceModifier.height(labelHeight), contentAlignment = Alignment.CenterStart) {
                    WidgetLabel(label, 9, GlanceTheme.colors.onSecondaryContainer)
                }
                bottom = top + labelHeight
            }
        }
    }
}
