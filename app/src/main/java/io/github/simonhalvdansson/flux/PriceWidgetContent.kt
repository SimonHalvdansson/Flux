package io.github.simonhalvdansson.flux

import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Typeface
import android.util.TypedValue
import androidx.core.graphics.createBitmap
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.glance.*
import androidx.glance.action.clickable
import androidx.glance.appwidget.action.actionStartActivity
import androidx.glance.appwidget.appWidgetBackground
import androidx.glance.appwidget.cornerRadius
import androidx.glance.layout.*
import androidx.glance.text.*
import androidx.glance.unit.ColorProvider
import java.time.Instant

internal data class PriceCardData(
    val area: String, val value: String, val detail: String, val day: String = "",
    val duration: String = "", val unit: String = "", val timeline: Bitmap? = null,
    val horizon: String = ""
)

internal fun readPriceCard(context: Context, planner: Boolean, now: Instant, prefs: SharedPreferences): PriceCardData {
    val country = PriceRepository.getSelectedCountryCode(context, prefs)
    val area = PriceRepository.getSelectedArea(prefs, country)
    val zone = RegionConfig.getZoneId(country)
    val entries = CurrentPriceResolver.getAdjustedEntries(context, prefs)
    val unit = PriceDisplayUtils.getUnitText(country, prefs)
    fun price(amount: Double) = PriceDisplayUtils.formatPrice(amount, country, prefs)
    if (!planner) {
        val entry = entries.getOrNull(CurrentPriceResolver.findCurrentIndex(entries, now))
        if (entry == null || !CheapestWindowResolver.isUsable(entry)) {
            return PriceCardData(area, context.getString(R.string.current_price_unavailable),
                context.getString(R.string.plan_widget_empty_detail))
        }
        return PriceCardData(area, price(entry.pricePerKwh),
            PriceWindowFormatter.range(context, entry.startTime.toInstant(), entry.endTime.toInstant(), zone),
            unit = unit)
    }
    val hours = PricePlannerController.getSavedHours(prefs)
    val duration = context.getString(R.string.plan_widget_duration, hours)
    val window = CheapestWindowResolver.find(entries, now, hours)
        ?: return PriceCardData(area, context.getString(R.string.plan_widget_empty_title),
            context.getString(R.string.plan_widget_empty_detail), duration = duration)
    return PriceCardData(area, PriceWindowFormatter.range(context, window.start, window.end, zone),
        context.getString(R.string.planner_average, price(window.averagePrice), unit),
        PriceWindowFormatter.days(context, window.start, window.end, zone, now), duration,
        timeline = priceStrip(entries, now, window),
        horizon = PriceWindowFormatter.horizon(context, entries.last(CheapestWindowResolver::isUsable).endTime.toInstant(), zone))
}

// One small alpha mask per snapshot, shared by every size in the launcher's RemoteViews.
// Gaps stay empty. The underline preserves the exact span even for hourly source intervals.
private fun priceStrip(entries: List<PriceFetcher.PriceEntry>, now: Instant,
                       window: CheapestWindowResolver.Window): Bitmap {
    val rows = entries.filter { CheapestWindowResolver.isUsable(it) && it.endTime.toInstant() > now }
    val min = rows.minOf { it.pricePerKwh }
    val max = rows.maxOf { it.pricePerKwh }
    val seconds = (rows.maxOf { it.endTime.toEpochSecond() } - now.epochSecond).coerceAtLeast(1)
    val mask = createBitmap(384, 40, Bitmap.Config.ALPHA_8)
    val canvas = Canvas(mask)
    val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    fun x(time: Long) = ((time - now.epochSecond).toFloat() / seconds * mask.width).coerceIn(0f, 384f)
    val start = x(window.start.epochSecond)
    val end = x(window.end.epochSecond)
    for (row in rows) {
        val left = x(row.startTime.toEpochSecond())
        val right = x(row.endTime.toEpochSecond())
        val level = if (max == min) .5f else ((row.pricePerKwh - min) / (max - min)).toFloat()
        val inset = ((right - left) * .12f).coerceAtMost(1f)
        val top = 28f * (1f - level)
        paint.alpha = 90
        canvas.drawRoundRect(left + inset, top, right - inset, 33f, 1f, 1f, paint)
        if (right > start && left < end) {
            paint.alpha = 255
            canvas.drawRoundRect(maxOf(start, left + inset), top, minOf(end, right - inset), 33f, 1f, 1f, paint)
        }
    }
    paint.alpha = 255
    canvas.drawRoundRect(start, 36f, end, 40f, 2f, 2f, paint)
    return mask
}

private val white = ColorProvider(Color.White)
private val lilac = ColorProvider(Color(0xffeee8ff))

@Composable
internal fun PriceWidgetContent(card: PriceCardData, planner: Boolean) {
    val context = LocalContext.current
    val size = LocalSize.current
    val scale = context.resources.configuration.fontScale.coerceAtLeast(1f)
    val height = size.height.value / scale
    val short = height < 136
    val narrow = size.width.value / scale < 220
    val compact = height < 100
    val inset = if (compact) 8.dp else if (short || narrow) 12.dp else 18.dp
    val verticalInset = when {
        compact -> 4.dp
        height < 208 -> 8.dp
        else -> inset
    }
    val textWidth = size.width - inset * 2 - 4.dp
    val primary = if (planner) GlanceTheme.colors.onSurface else white
    val secondary = if (planner) GlanceTheme.colors.onSecondaryContainer else lilac
    val title = context.getString(if (planner) R.string.plan_widget_name else R.string.current_price_label)
    // On a narrow launcher cell the punctuation can sit closer to the times while preserving
    // both meridiems and the zone labels for the repeated hour at the end of daylight saving.
    val range = if (planner && narrow) card.value.replace(" – ", "–").replace('\u00a0', '\u202f') else card.value
    val action = if (planner) PlanWidget.ACTION_SHOW_PLANNER else CurrentPriceWidget.ACTION_SHOW_PRICE
    val intent = Intent(context, MainActivity::class.java).setAction(action)
        .putExtra(MainActivity.EXTRA_DISABLE_CHART_ANIMATION, true)
    val surface = if (planner) GlanceModifier.background(R.color.widget_plan_surface)
        else GlanceModifier.background(ImageProvider(R.drawable.widget_price_contours), ContentScale.FillBounds)
    Column(
        modifier = GlanceModifier.fillMaxSize().appWidgetBackground().then(surface)
            .cornerRadius(android.R.dimen.system_app_widget_background_radius)
            .clickable(actionStartActivity(intent)).padding(horizontal = inset, vertical = verticalInset),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Row(modifier = GlanceModifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            WidgetLabel(title, if (compact) 11 else if (short) 13 else 16, secondary, bold = true,
                modifier = GlanceModifier.defaultWeight())
            val badge = if (planner) card.duration else card.area
            val badgeColor = if (planner) GlanceTheme.colors.secondary else ColorProvider(Color(0xff55517e))
            val badgeInk = if (planner) GlanceTheme.colors.onSecondary else white
            Box(GlanceModifier.background(badgeColor).cornerRadius(20.dp)
                .padding(horizontal = 8.dp, vertical = 2.dp)) {
                WidgetLabel(badge, 11, badgeInk, bold = true)
            }
        }
        if (planner) {
            val areaDay = if (card.day.isEmpty()) card.area
                else context.getString(R.string.plan_widget_day_area, card.day, card.area)
            Spacer(GlanceModifier.height(if (short) 3.dp else 8.dp))
            WidgetLabel(areaDay, if (short) 11 else 13, secondary)
            val rangeSize = when {
                compact -> 15
                narrow || card.value.length > 22 -> 17
                size.width.value / scale >= 300 -> 31
                else -> 24
            }
            val fittedRangeSize = fittedSize(range, textWidth, rangeSize, if (compact) 12 else 15)
            WidgetLabel(range, fittedRangeSize, primary, bold = true, lines = 2)
            WidgetLabel(card.detail, if (short) 12 else 14, secondary, lines = 2)
            if (card.timeline != null && height >= 154) {
                Spacer(GlanceModifier.height(8.dp))
                val tall = height >= 210 && (card.value.length <= 22 || height >= 230)
                Image(ImageProvider(card.timeline), null, GlanceModifier.fillMaxWidth().height(if (tall) 30.dp else 22.dp),
                    contentScale = ContentScale.FillBounds, colorFilter = ColorFilter.tint(secondary))
                if (tall && !narrow) {
                    Row(GlanceModifier.fillMaxWidth()) {
                        WidgetLabel(context.getString(R.string.planner_now), 11, secondary, modifier = GlanceModifier.defaultWeight())
                        WidgetLabel(card.horizon, 11, secondary)
                    }
                }
            }
        } else {
            Spacer(GlanceModifier.height(if (short) 2.dp else 8.dp))
            val numberSize = when {
                card.unit.isEmpty() -> if (narrow) 16 else 20
                compact -> 23
                narrow || card.value.length > 6 -> 28
                short -> 34
                else -> 44
            }
            val unitSize = if (narrow) 12 else 15
            val fittedNumberSize = fittedSize(card.value, textWidth, numberSize, 15, card.unit, unitSize)
            Row(verticalAlignment = Alignment.CenterVertically) {
                WidgetLabel(card.value, fittedNumberSize, primary, bold = true, lines = if (card.unit.isEmpty()) 2 else 1)
                if (card.unit.isNotEmpty()) {
                    Spacer(GlanceModifier.width(6.dp))
                    WidgetLabel(card.unit, unitSize, secondary)
                }
            }
            val detail = if (compact && card.unit.isNotEmpty()) card.detail.replace(" – ", "–") else card.detail
            val detailSize = if (compact) fittedSize(detail, textWidth, 12, 9) else if (short) 12 else 14
            WidgetLabel(detail, detailSize, secondary, lines = 2)
        }
    }
}

@Composable
internal fun fittedSize(value: String, width: Dp, maximum: Int, minimum: Int, unit: String = "", unitSize: Int = 0): Int {
    val resources = LocalContext.current.resources
    return remember(value, width, maximum, minimum, unit, unitSize, resources.configuration.fontScale) {
        val metrics = resources.displayMetrics
        val paint = Paint().apply { typeface = Typeface.create(WidgetFont.familyName(), Typeface.NORMAL) }
        fun pixels(sp: Int) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, sp.toFloat(), metrics)
        var available = width.value * metrics.density
        if (unit.isNotEmpty()) {
            paint.textSize = pixels(unitSize)
            available -= paint.measureText(unit) + 6 * metrics.density
        }
        paint.typeface = Typeface.create(WidgetFont.familyName(), Typeface.BOLD)
        (maximum downTo minimum).firstOrNull { sp ->
            paint.textSize = pixels(sp)
            paint.measureText(value) <= available
        } ?: minimum
    }
}

@Composable
internal fun WidgetLabel(text: String, size: Int, color: ColorProvider, bold: Boolean = false,
                        lines: Int = 1, modifier: GlanceModifier = GlanceModifier) {
    Text(text, modifier, style = TextStyle(color = color, fontSize = size.sp,
        fontFamily = FontFamily(WidgetFont.familyName()),
        fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal), maxLines = lines)
}
