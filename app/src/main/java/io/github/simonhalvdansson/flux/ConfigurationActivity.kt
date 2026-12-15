package io.github.simonhalvdansson.flux

import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import dev.chrisbanes.haze.hazeSource

class ConfigurationActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val id =
            intent.getIntExtra(
                AppWidgetManager.EXTRA_APPWIDGET_ID,
                AppWidgetManager.INVALID_APPWIDGET_ID,
            )
        val result = Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id)
        setResult(RESULT_CANCELED, result)
        val provider = AppWidgetManager.getInstance(this).getAppWidgetInfo(id)?.provider
        if (id == AppWidgetManager.INVALID_APPWIDGET_ID || provider == null) {
            finish()
            return
        }
        val list = provider == ComponentName(this, ListWidget::class.java)
        enableEdgeToEdge()
        setContent {
            FluxTheme {
                val prefs = LocalSettings.current
                val increments = listOf(15, 30, 60, 120)
                var interval by rememberSaveable {
                    mutableIntStateOf(WidgetPreferences.getListIncrementMinutes(prefs, id))
                }
                var pool by rememberSaveable {
                    mutableIntStateOf(
                        if (list) WidgetPreferences.getListPoolMode(prefs, id)
                        else WidgetPreferences.getMainBarPoolMode(prefs, id)
                    )
                }
                var mode by rememberSaveable {
                    mutableIntStateOf(WidgetPreferences.getChartMode(prefs, id))
                }
                var axis by rememberSaveable {
                    mutableStateOf(WidgetPreferences.getMainChartShowYAxis(prefs, id))
                }
                Box(
                    Modifier.fillMaxSize()
                        .hazeSource(LocalScene.current)
                        .background(
                            Brush.verticalGradient(
                                listOf(
                                    MaterialTheme.colorScheme.secondaryContainer,
                                    MaterialTheme.colorScheme.surface,
                                )
                            )
                        )
                )
                Box(
                    Modifier.fillMaxSize()
                        .windowInsetsPadding(WindowInsets.safeDrawing)
                        .padding(16.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Lens(Modifier.widthIn(max = 560.dp).fillMaxWidth()) {
                        Column(
                            Modifier.verticalScroll(rememberScrollState()).padding(20.dp),
                            verticalArrangement = Arrangement.spacedBy(14.dp),
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                IconButton(onClick = { finish() }) {
                                    Glyph(R.drawable.ic_settings_back, R.string.settings_back)
                                }
                                Ink(
                                    stringResource(
                                        if (list) R.string.list_widget_settings_title
                                        else R.string.main_widget_settings_title
                                    ),
                                    20,
                                    720,
                                )
                            }
                            if (list) {
                                Ink(stringResource(R.string.widget_list_increment_title), 15, 630)
                                Segments(
                                    listOf(
                                            R.string.increment_15_minutes,
                                            R.string.increment_30_minutes,
                                            R.string.increment_1_hour,
                                            R.string.increment_2_hours,
                                        )
                                        .map { stringResource(it) },
                                    increments.indexOf(interval),
                                ) {
                                    interval = increments[it]
                                }
                                AnimatedVisibility(WidgetPreferences.listPoolingEnabled(interval)) {
                                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                        Ink(stringResource(R.string.widget_list_pool_title))
                                        PoolSegments(pool) { pool = it }
                                    }
                                }
                            } else {
                                AndroidView(
                                    { ChartWidgetPreview(it) },
                                    Modifier.fillMaxWidth().height(195.dp),
                                    update = { it.show(mode, pool, axis) },
                                )
                                ChartOptionsForm(
                                    mode,
                                    axis,
                                    pool,
                                    { mode = it },
                                    { axis = it },
                                    { pool = it },
                                )
                            }
                            Button(
                                onClick = {
                                    if (list) {
                                        WidgetPreferences.setListIncrementMinutes(
                                            prefs,
                                            id,
                                            interval,
                                        )
                                        WidgetPreferences.setListPoolMode(prefs, id, pool)
                                    } else {
                                        WidgetPreferences.setChartMode(prefs, id, mode)
                                        WidgetPreferences.setMainBarPoolMode(prefs, id, pool)
                                        WidgetPreferences.setMainChartShowYAxis(prefs, id, axis)
                                    }
                                    PriceCardReceiver.requestUpdate(
                                        this@ConfigurationActivity,
                                        if (list) ListWidget::class.java
                                        else MainWidget::class.java,
                                    )
                                    WidgetPresenceUtils.ensureUpdateJobScheduled(
                                        this@ConfigurationActivity
                                    )
                                    setResult(RESULT_OK, result)
                                    finish()
                                },
                                modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                            ) {
                                Ink(stringResource(R.string.done))
                            }
                        }
                    }
                }
            }
        }
    }
}
