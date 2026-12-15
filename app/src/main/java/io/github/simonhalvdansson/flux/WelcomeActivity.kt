package io.github.simonhalvdansson.flux

import android.content.Intent
import android.content.SharedPreferences
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import dev.chrisbanes.haze.hazeSource
import java.time.Instant
import kotlinx.coroutines.delay

class WelcomeActivity : ComponentActivity() {
    companion object {
        const val DEBUG_REPLAY = "replay_welcome"
    }

    private val preview: WelcomePriceModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        androidx.core.view.WindowCompat.getInsetsController(window, window.decorView)
            .isAppearanceLightStatusBars = false
        val prefs = PriceRepository.getPreferences(this)
        if (
            prefs.getBoolean(PriceRepository.WELCOME_CONFIRMED, false) &&
                !(BuildConfig.DEBUG_SETTINGS_ENABLED && intent.getBooleanExtra(DEBUG_REPLAY, false))
        ) {
            finishWelcome()
            return
        }
        setContent { FluxTheme { Welcome(prefs) } }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
    }

    private fun finishWelcome() {
        val route = Intent(this, MainActivity::class.java)
        if (
            intent.action in
                listOf(PlanWidget.ACTION_SHOW_PLANNER, CurrentPriceWidget.ACTION_SHOW_PRICE)
        ) {
            route.action = intent.action
            route.putExtra(
                MainActivity.EXTRA_DISABLE_CHART_ANIMATION,
                intent.getBooleanExtra(MainActivity.EXTRA_DISABLE_CHART_ANIMATION, false),
            )
        }
        startActivity(route)
        finish()
    }

    @OptIn(ExperimentalMaterial3ExpressiveApi::class)
    @Composable
    private fun Welcome(prefs: SharedPreferences) {
        val home = remember {
            PriceRepository.getStoredCountryCode(prefs)?.takeIf {
                RegionConfig.getCountry(it) != null
            } ?: PriceRepository.inferDefaultCountryCode(this)
        }
        var code by rememberSaveable { mutableStateOf(home) }
        var zone by rememberSaveable {
            mutableStateOf(PriceRepository.getSelectedArea(prefs, code))
        }
        val market = Market(code, zone)
        val globe = remember { MarketGlobeView(this).apply { setInteractive(false) } }
        var clock by remember { mutableStateOf(Instant.now()) }
        var retry by remember { mutableIntStateOf(0) }
        val data by
            key(market, retry) {
                produceState(MarketPreviews.cached(market)) {
                    preview.preload(home)
                    while (true) {
                        if (
                            value == null ||
                                CurrentPriceResolver.findCurrentEntry(value?.rows.orEmpty()) == null
                        )
                            value = preview.read(market)
                        clock = Instant.now()
                        delay(900230L - System.currentTimeMillis() % 900000)
                    }
                }
            }
        LaunchedEffect(market) {
            globe.setSelectedCountry(code)
            globe.focusMarket(code, zone, true)
        }
        val entry =
            remember(data, clock) { CurrentPriceResolver.findCurrentEntry(data?.rows.orEmpty()) }
        val update: (String, String) -> Unit = { next, area ->
            code = next
            zone = area
        }
        BoxWithConstraints(Modifier.fillMaxSize()) {
            val dual = maxWidth > maxHeight && maxWidth >= 680.dp
            val bottom =
                WindowInsets.safeDrawing.getBottom(
                    androidx.compose.ui.platform.LocalDensity.current
                )
            Box(
                Modifier.fillMaxSize().hazeSource(LocalScene.current).background(Color(0xff12182d))
            ) {
                AndroidView(
                    { globe },
                    Modifier.fillMaxSize(),
                ) {
                    it.setWelcomeSplit(dual)
                }
            }
            Box(
                Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing).padding(16.dp),
                contentAlignment = if (dual) Alignment.CenterEnd else Alignment.BottomCenter,
            ) {
                Column(
                    Modifier.widthIn(
                            max =
                                if (dual) minOf(510.dp, this@BoxWithConstraints.maxWidth * .46f)
                                else 520.dp
                        )
                        .fillMaxWidth()
                        .onSizeChanged {
                            globe.setTimelineInset(if (dual) 0 else it.height + bottom)
                        }
                        .clipToBounds()
                        .verticalScroll(rememberScrollState())
                ) {
                    Lens(Modifier.fillMaxWidth(), tint = frost(true)) {
                        Column(
                            Modifier.fillMaxWidth()
                                .animateContentSize(tween(275), alignment = Alignment.BottomCenter)
                                .padding(20.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp),
                        ) {
                            Ink(stringResource(R.string.welcome_title), 29, 760)
                            Ink(stringResource(R.string.welcome_market_explanation), 15)
                            AnimatedContent(
                                market,
                                transitionSpec = {
                                    (fadeIn(tween(145, 85)) togetherWith fadeOut(tween(90))).using(
                                        SizeTransform { _, _ -> tween(245) }
                                    )
                                },
                            ) { selected ->
                                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                    for (area in listOf(false, true)) if (
                                        !area || selected.region.hasMultipleAreas()
                                    ) {
                                        MarketChoice(
                                            selected.region,
                                            selected.zone,
                                            area,
                                            Modifier.fillMaxWidth()
                                                .background(
                                                    MaterialTheme.colorScheme.surface.copy(
                                                        alpha = .68f
                                                    ),
                                                    CircleShape,
                                                ),
                                            full = true,
                                            onChange = update,
                                        )
                                    }
                                }
                            }
                            Box(
                                Modifier.fillMaxWidth()
                                    .heightIn(min = 76.dp)
                                    .padding(horizontal = 3.dp),
                                contentAlignment = Alignment.CenterStart,
                            ) {
                                Crossfade(market to entry, animationSpec = tween(235)) {
                                    (place, item) ->
                                    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                                        if (item != null) {
                                            val code = place.country
                                            val zone = place.zone

                                            val vat =
                                                prefs.getBoolean(
                                                    PriceUpdateJobService.KEY_APPLY_VAT,
                                                    true,
                                                )
                                            val support =
                                                code == "NO" &&
                                                    prefs.getBoolean(
                                                        PriceUpdateJobService.KEY_APPLY_STROMSTOTTE,
                                                        false,
                                                    )
                                            val raw =
                                                GridFeePreferences.preview(
                                                    prefs,
                                                    code,
                                                    zone,
                                                    code == home,
                                                )
                                            val fee =
                                                PriceDisplayUtils.parseGridFee(raw, code, prefs)
                                            val price =
                                                PriceDisplayUtils.applyPriceAdjustments(
                                                    item.pricePerKwh,
                                                    code,
                                                    vat,
                                                    support,
                                                    fee,
                                                )
                                            Row(
                                                Modifier.fillMaxWidth(),
                                                verticalAlignment = Alignment.CenterVertically,
                                            ) {
                                                Ink(
                                                    place.price(price, prefs),
                                                    29,
                                                    760,
                                                    Modifier.alignByBaseline(),
                                                )
                                                Ink(
                                                    place.unit(prefs),
                                                    15,
                                                    620,
                                                    Modifier.padding(start = 7.dp).alignByBaseline(),
                                                )
                                                Spacer(Modifier.weight(1f))
                                                Ink(
                                                    stringResource(R.string.current_price_label),
                                                    13,
                                                    650,
                                                )
                                            }
                                            val basis =
                                                when {
                                                    vat && fee != 0.0 ->
                                                        R.string.planner_vat_and_fee
                                                    vat -> R.string.planner_vat
                                                    fee != 0.0 -> R.string.planner_fee
                                                    else -> R.string.planner_before_vat
                                                }
                                            val range =
                                                PriceWindowFormatter.range(
                                                    this@WelcomeActivity,
                                                    item.startTime.toInstant(),
                                                    item.endTime.toInstant(),
                                                    place.region.getZoneId(),
                                                )
                                            var info = stringResource(basis)
                                            if (support)
                                                info =
                                                    stringResource(
                                                        R.string.welcome_price_detail,
                                                        info,
                                                        stringResource(R.string.planner_support),
                                                    )
                                            Ink(
                                                stringResource(
                                                    R.string.welcome_price_detail,
                                                    range,
                                                    info,
                                                ),
                                                13,
                                            )
                                        } else
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                if (data == null)
                                                    Ink(
                                                        stringResource(
                                                            R.string.welcome_price_loading
                                                        )
                                                    )
                                                else {
                                                    Ink(
                                                        stringResource(
                                                            R.string.welcome_price_unavailable
                                                        )
                                                    )
                                                    TextButton(
                                                        shapes = ButtonDefaults.shapes(),
                                                        onClick = { retry++ },
                                                    ) {
                                                        Ink(
                                                            stringResource(
                                                                R.string.price_error_retry
                                                            )
                                                        )
                                                    }
                                                }
                                            }
                                    }
                                }
                            }
                            Button(
                                shapes = ButtonDefaults.shapes(),
                                onClick = {
                                    if (!isFinishing) {
                                        if (home != code)
                                            GridFeePreferences.getSavedGridFee(prefs, home)
                                        preview.confirm(market, data)
                                        finishWelcome()
                                    }
                                },
                                modifier =
                                    Modifier.fillMaxWidth()
                                        .heightIn(min = 52.dp)
                                        .testTag("welcome-confirm"),
                            ) {
                                Ink(stringResource(R.string.welcome_confirm), 16, 710)
                                Spacer(Modifier.width(10.dp))
                                Glyph(R.drawable.ic_welcome_arrow)
                            }
                        }
                    }
                }
            }
        }
    }
}
