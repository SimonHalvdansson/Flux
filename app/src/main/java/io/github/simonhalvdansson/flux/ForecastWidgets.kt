package io.github.simonhalvdansson.flux

import android.content.Context
import android.content.Intent
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.glance.GlanceModifier
import androidx.glance.GlanceTheme
import androidx.glance.LocalContext
import androidx.glance.action.Action
import androidx.glance.action.clickable
import androidx.glance.appwidget.action.actionStartActivity
import androidx.glance.appwidget.appWidgetBackground
import androidx.glance.appwidget.cornerRadius
import androidx.glance.background
import androidx.glance.layout.*

// Android identifies a placed widget by its receiver class, including across APK upgrades.
class MainWidget : ConfigurableWidgetReceiver() {
    override val glanceAppWidget: PriceGlanceWidget<*> = ChartGlanceWidget()
}

class ListWidget : ConfigurableWidgetReceiver() {
    override val glanceAppWidget: PriceGlanceWidget<*> = PriceListGlanceWidget()
}

abstract class ConfigurableWidgetReceiver : PriceCardReceiver() {
    override fun onDeleted(context: Context, appWidgetIds: IntArray) {
        val prefs = PriceRepository.getPreferences(context)
        appWidgetIds.forEach { WidgetPreferences.clearWidgetPreferences(prefs, it) }
        super.onDeleted(context, appWidgetIds)
    }
}

@Composable
internal fun openDashboard(): Action {
    val context = LocalContext.current
    return actionStartActivity(Intent(context, MainActivity::class.java)
        .setAction(CurrentPriceWidget.ACTION_SHOW_PRICE)
        .putExtra(MainActivity.EXTRA_DISABLE_CHART_ANIMATION, true))
}

@Composable
internal fun ForecastSurface(inset: Dp, clickableCard: Boolean = true, content: @Composable ColumnScope.() -> Unit) {
    var surface = GlanceModifier.fillMaxSize().appWidgetBackground()
        .background(GlanceTheme.colors.secondaryContainer).cornerRadius(android.R.dimen.system_app_widget_background_radius)
    if (clickableCard) surface = surface.clickable(openDashboard())
    Column(surface.padding(inset), content = content)
}

@Composable
internal fun ForecastEmpty() {
    val context = LocalContext.current
    Box(GlanceModifier.fillMaxSize().clickable(openDashboard()), contentAlignment = Alignment.Center) {
        WidgetLabel(context.getString(R.string.current_price_unavailable), 16, GlanceTheme.colors.onSecondaryContainer,
            bold = true, lines = 2)
    }
}

@Composable
internal fun ForecastPrice(value: String, unit: String, width: Dp, size: Int) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        val unitSize = if (size <= 20) 11 else 13
        WidgetLabel(value, fittedSize(value, width, size, 13, unit, unitSize), GlanceTheme.colors.onSurface, bold = true)
        Spacer(GlanceModifier.width(6.dp))
        WidgetLabel(unit, unitSize, GlanceTheme.colors.onSecondaryContainer)
    }
}
