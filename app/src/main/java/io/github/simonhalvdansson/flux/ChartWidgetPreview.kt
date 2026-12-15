package io.github.simonhalvdansson.flux

import android.content.Context
import android.util.AttributeSet
import android.widget.FrameLayout
import androidx.compose.ui.unit.DpSize
import androidx.compose.ui.unit.dp
import androidx.glance.GlanceId
import androidx.glance.appwidget.GlanceAppWidget
import androidx.glance.appwidget.compose
import androidx.glance.appwidget.provideContent
import kotlinx.coroutines.*

/** Render the live Glance layout at the preview's measured size, including unsaved options. */
class ChartWidgetPreview(context: Context, attrs: AttributeSet? = null) : FrameLayout(context, attrs) {
    private var options: ChartOptions? = null
    private var render: Job? = null

    fun show(mode: Int, pooling: Int, axis: Boolean) {
        val next = ChartOptions(mode, pooling, axis)
        if (next == options) return
        options = next
        refresh()
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) = refresh()
    override fun onAttachedToWindow() { super.onAttachedToWindow(); refresh() }
    override fun onDetachedFromWindow() { render?.cancel(); super.onDetachedFromWindow() }

    private fun refresh() {
        render?.cancel()
        val selection = options ?: return
        if (!isAttachedToWindow || width == 0 || height == 0) return
        val density = resources.displayMetrics.density
        val size = DpSize((width / density).dp, (height / density).dp)
        render = CoroutineScope(Dispatchers.Main.immediate).launch {
            val data = withContext(Dispatchers.Default) {
                readWidgetChart(context, PriceRepository.getPreferences(context), selection, size, sampleWhenEmpty = true)
            }
            val preview = object : GlanceAppWidget() {
                override suspend fun provideGlance(context: Context, id: GlanceId) {
                    provideContent { ChartWidgetContent(data, preview = true) }
                }
            }
            val views = preview.compose(context, size = size)
            // AppCompat's Activity inflater substitutes views that RemoteViews cannot configure.
            val child = views.apply(context.applicationContext, this@ChartWidgetPreview)
            removeAllViews()
            addView(child)
        }
    }
}
