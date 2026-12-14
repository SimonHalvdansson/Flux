package io.github.simonhalvdansson.flux

import android.appwidget.AppWidgetManager
import android.content.Context
import android.content.SharedPreferences
import android.util.SizeF
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.DpSize
import androidx.compose.ui.unit.dp
import androidx.glance.*
import androidx.glance.action.clickable
import androidx.glance.appwidget.LinearProgressIndicator
import androidx.glance.appwidget.SizeMode
import androidx.glance.unit.ColorProvider
import androidx.glance.appwidget.lazy.LazyColumn
import androidx.glance.appwidget.lazy.items
import androidx.glance.layout.*
import kotlinx.coroutines.flow.MutableStateFlow
import java.time.Instant
import java.time.format.DateTimeFormatter
import kotlin.math.abs

internal data class ForecastRow(val id: Long, val time: String, val day: String?, val price: String, val fraction: Float)
internal data class PriceListData(val current: String, val unit: String, val interval: String,
                                  val blocks: List<List<ForecastRow>>, val hostSize: DpSize? = null)

internal class PriceListGlanceWidget : PriceGlanceWidget<PriceListData?>() {
    // One collection serves both orientations. Native views expand to the launcher's bounds.
    override val sizeMode = SizeMode.Single
    override val revision get() = updates
    private companion object { val updates = MutableStateFlow(0L) }

    override suspend fun snapshot(context: Context, widgetId: Int, prefs: SharedPreferences): PriceListData? {
        val data = forecastAt(context, widgetId, prefs, Instant.now()) ?: return null
        val options = AppWidgetManager.getInstance(context).getAppWidgetOptions(widgetId)
        val sizes = options.getParcelableArrayList(AppWidgetManager.OPTION_APPWIDGET_SIZES, SizeF::class.java).orEmpty()
        // Use type and padding that fit both orientations without sending the entire list twice.
        val width = sizes.minOfOrNull { it.width } ?: options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH).toFloat()
        val height = sizes.minOfOrNull { it.height } ?: options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT).toFloat()
        return if (width > 0 && height > 0) data.copy(hostSize = DpSize(width.dp, height.dp)) else data
    }

    internal fun forecastAt(context: Context, widgetId: Int, prefs: SharedPreferences, now: Instant): PriceListData? {
        val country = PriceRepository.getSelectedCountryCode(context, prefs)
        val zone = RegionConfig.getZoneId(country)
        val all = CurrentPriceResolver.getAdjustedEntries(context, prefs)
        val index = CurrentPriceResolver.findCurrentIndex(all, now)
        if (index < 0) return null
        val current = all[index]
        val future = all.subList(index + 1, all.size)
        val minutes = WidgetPreferences.getListIncrementMinutes(prefs, widgetId)
        val displayed = if (minutes == 15) future else {
            val aligned = future.dropWhile {
                val t = it.startTime.atZoneSameInstant(zone)
                (t.hour * 60 + t.minute) % minutes != 0
            }
            PriceFetcher.aggregateConsecutive(aligned, minutes, WidgetPreferences.getListPoolMode(prefs, widgetId))
        }
        val max = displayed.maxOfOrNull { abs(it.pricePerKwh) } ?: 0.0
        val clock = DateTimeFormatter.ofPattern("HH:mm", RegionConfig.getNumberLocale(country))
        var previousDate = now.atZone(zone).toLocalDate()
        val rows = displayed.map {
            val start = it.startTime.atZoneSameInstant(zone)
            val date = start.toLocalDate()
            val day = if (date != previousDate) PriceWindowFormatter.day(context, start.toInstant(), zone, now) else null
            previousDate = date
            val time = if (zone.rules.getValidOffsets(start.toLocalDateTime()).size > 1)
                "${clock.format(start)} ${start.offset}" else clock.format(start)
            ForecastRow(start.toEpochSecond(), time, day, PriceDisplayUtils.formatPrice(it.pricePerKwh, country, prefs),
                if (max > 0) (it.pricePerKwh / max).toFloat() else 0f)
        }
        val interval = clock.format(current.startTime.atZoneSameInstant(zone)) + "–" + clock.format(current.endTime.atZoneSameInstant(zone))
        // A separate RemoteViews and tap intent per quarter can exhaust the launcher's Binder
        // buffer. Adjacent prices share a collection item and destination, and still scroll together.
        val blockSeconds = minutes * 60L * if (rows.size > 32) 8 else 1
        val blocks = rows.groupBy { it.id / blockSeconds }.values.toList()
        return PriceListData(PriceDisplayUtils.formatPrice(current.pricePerKwh, country, prefs),
            PriceDisplayUtils.getUnitText(country, prefs), interval, blocks)
    }

    @Composable override fun Content(data: PriceListData?) {
        val size = data?.hostSize ?: LocalSize.current
        val context = LocalContext.current
        val scale = context.resources.configuration.fontScale.coerceAtLeast(1f)
        val padding = if (size.width < 180.dp || size.height < 145.dp) 7.dp else 12.dp
        val width = size.width - padding * 2
        ForecastSurface(padding, clickableCard = false) {
            if (data == null) { ForecastEmpty(); return@ForecastSurface }
            val open = openDashboard()
            val ink = GlanceTheme.colors.onSecondaryContainer
            Column(GlanceModifier.fillMaxWidth().clickable(open)) {
                WidgetLabel(data.interval, 11, ink)
                ForecastPrice(data.current, data.unit, width, if (size.height.value / scale < 120) 18 else 25)
            }
            if (data.blocks.isEmpty()) {
                WidgetLabel(context.getString(R.string.widget_no_future_prices), 12, ink, lines = 2)
                return@ForecastSurface
            }
            val rowSize = if (width.value / scale < 125) 12 else 14
            val longest = data.blocks.maxOf { block -> block.maxOf { it.time.length + it.price.length } }
            val labelWidth = ((longest * rowSize * .63f + 12) * scale).dp.coerceAtMost(width)
            val negative = ColorProvider(Color(context.getColor(R.color.bar_negative)))
            val positive = ColorProvider(Color(context.getColor(android.R.color.system_accent3_500)))
            val transparent = ColorProvider(Color.Transparent)
            LazyColumn(GlanceModifier.fillMaxWidth().defaultWeight()) {
                items(data.blocks, itemId = { it.first().id }) { block ->
                    Column(GlanceModifier.fillMaxWidth().clickable(open)) {
                        block.forEach { row ->
                            if (row.day != null) WidgetLabel(row.day, 11, ink, bold = true)
                            Row(GlanceModifier.fillMaxWidth().padding(vertical = 2.dp), verticalAlignment = Alignment.CenterVertically) {
                                WidgetLabel("${row.time}    ${row.price}", rowSize, ink,
                                    modifier = GlanceModifier.width(labelWidth), lines = 2)
                                LinearProgressIndicator(abs(row.fraction), GlanceModifier.defaultWeight().height(7.dp),
                                    color = if (row.fraction < 0) negative else positive, backgroundColor = transparent)
                            }
                        }
                    }
                }
            }
        }
    }
}
