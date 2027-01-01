package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.content.Intent
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalResources
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.unit.sp
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.dp
import androidx.compose.ui.util.lerp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.edit
import androidx.core.content.res.ResourcesCompat
import androidx.navigationevent.NavigationEventInfo
import androidx.navigationevent.NavigationEventTransitionState
import androidx.navigationevent.compose.NavigationBackHandler
import androidx.navigationevent.compose.rememberNavigationEventState
import io.github.simonhalvdansson.flux.PriceFetcher.PriceEntry
import java.text.NumberFormat
import kotlin.math.roundToInt
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

internal enum class Sheet(val title: Int) {
    General(R.string.settings_title),
    Fee(R.string.grid_fee_label),
    Lighting(R.string.scene_light),
    Chart(R.string.settings_chart),
    About(R.string.about_button_label),
    Licenses(R.string.licenses),
    Notice(R.string.licenses);

    fun parent() =
        when (this) {
            General -> null
            Notice -> Licenses
            Licenses -> About
            else -> General
        }
}

/** The same fraction drives the foreground, the revealed content and a cancelled swipe. */
@Composable
internal fun predictiveExpansion(
    open: Boolean,
    gestureFraction: Float,
    dismiss: () -> Unit,
): State<Float> {
    val state = rememberNavigationEventState(currentInfo = NavigationEventInfo.None)
    NavigationBackHandler(state = state, isBackEnabled = open, onBackCompleted = dismiss)
    val event = (state.transitionState as? NavigationEventTransitionState.InProgress)?.latestEvent
    return surfaceProgress(open, event?.progress?.times(gestureFraction))
}

// Track the finger without spring lag. On release, resume from the visible
// fraction for a commit, an interrupted close or a cancelled back gesture.
@Composable
private fun surfaceProgress(
    open: Boolean,
    retreat: Float?,
    expandSpec: AnimationSpec<Float> = MotionScheme.expressive().slowSpatialSpec(),
    collapseSpec: AnimationSpec<Float> = MotionScheme.expressive().defaultSpatialSpec(),
): State<Float> {
    val position = animateFloatAsState(
        if (open) 1f - (retreat ?: 0f).coerceIn(0f, 1f) else 0f,
        when {
            open && retreat != null -> snap()
            open -> expandSpec
            else -> collapseSpec
        },
        label = "Surface expansion",
    )
    return remember(position) { derivedStateOf { position.value.coerceIn(0f, 1f) } }
}

/** The header control and the open settings surface share one measured piece of glass. */
@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
internal fun SettingsOverlay(
    page: Sheet?,
    anchor: TransformOrigin,
    market: Market,
    rows: List<PriceEntry>,
    reveal: (Float) -> Unit = {},
    position: SeekableTransitionState<Sheet?> = remember { SeekableTransitionState(page) },
    navigate: (Sheet?) -> Unit,
) {
    val state = rememberSaveableStateHolder()
    var notice by rememberSaveable { mutableIntStateOf(0) }
    val navigation = rememberNavigationEventState(currentInfo = NavigationEventInfo.None)
    val back = { navigate(page?.parent()) }
    NavigationBackHandler(state = navigation, isBackEnabled = page != null, onBackCompleted = back)
    val gesture = (navigation.transitionState as? NavigationEventTransitionState.InProgress)
        ?.latestEvent?.progress
    val transition = rememberTransition(position, label = "Preferences")
    LaunchedEffect(page, gesture) {
        if (gesture != null && page?.parent() != null)
            position.seekTo(.55f * gesture.coerceIn(0f, 1f), page.parent())
        else position.animateTo(page)
    }
    val progress by surfaceProgress(
        open = page != null,
        retreat = if (page == Sheet.General) gesture?.times(.75f) else null,
        expandSpec = MotionScheme.expressive().defaultSpatialSpec(),
        // Zero hands the surface back to the button. A spring can cross it twice
        // and briefly bring the panel back after it has already disappeared.
        collapseSpec = tween(240, easing = CubicBezierEasing(.2f, 0f, 0f, 1f)),
    )
    val previewWidth by
        transition.animateDp(transitionSpec = { MotionScheme.expressive().defaultSpatialSpec() }, label = "Sheet width") {
            when (it) {
                Sheet.Fee,
                Sheet.Lighting -> 452.dp
                Sheet.Notice -> 720.dp
                else -> 560.dp
            }
        }
    val onReveal by rememberUpdatedState(reveal)
    LaunchedEffect(transition) { snapshotFlow { progress }.collect { onReveal(it) } }
    val open = page != null || progress > 0f
    val density = LocalDensity.current
    val direction = androidx.compose.ui.platform.LocalLayoutDirection.current
    val safe = WindowInsets.safeDrawing.union(WindowInsets.ime)
    val left = safe.getLeft(density, direction)
    val right = safe.getRight(density, direction)
    val top = safe.getTop(density)
    val bottom = safe.getBottom(density)
    val interactions = remember { MutableInteractionSource() }
    val pressed by interactions.collectIsPressedAsState()
    val press by animateFloatAsState(if (pressed) 1f else 0f, spring(.76f, 720f))
    val radius = (24f + 8f * progress - 10f * press * (1 - progress)).dp
    val ink = LocalContentColor.current
    val glass = androidx.compose.ui.graphics.lerp(frost(), frost(true).copy(alpha = .71f), progress)
    val input = LocalScene.current

    Box(Modifier.fillMaxSize()) {
        if (open)
            Spacer(
                Modifier.matchParentSize()
                    .background(Color(0xff05081a).copy(alpha = .29f * progress))
                    .tapBarrier(back)
            )
        Layout(
            content = {
                Box(
                    Modifier.fillMaxSize()
                        .then(
                            if (open) Modifier.tapBarrier().testTag("settings-surface")
                            else Modifier
                        )
                ) {
                    GlassPane(
                        input,
                        glass,
                        Modifier.matchParentSize(),
                        radius,
                        blur = lerp(6f, 22f, progress).dp,
                        press = press,
                        expansion = progress,
                    )
                }
                Box(
                    Modifier.size(48.dp)
                        .clip(RoundedCornerShape(radius))
                        .then(
                            if (!open)
                                Modifier.testTag("settings").clickable(
                                    interactions,
                                    ripple(),
                                    role = Role.Button,
                                ) {
                                    navigate(Sheet.General)
                                }
                            else Modifier.clearAndSetSemantics {}
                        ),
                    contentAlignment = Alignment.Center,
                ) {
                    CompositionLocalProvider(LocalContentColor provides ink) {
                        Glyph(R.drawable.ic_dashboard_tune, R.string.dashboard_settings)
                    }
                }
                Box(Modifier.fillMaxWidth().clip(RoundedCornerShape(30.dp))) {
                    if (open)
                        transition.AnimatedContent(
                            contentKey = { it ?: Sheet.General },
                            transitionSpec = {
                                val returning = initialState?.parent() == targetState
                                val sign = if (returning) -1 else 1
                                // Material shared axis X. The two pages travel in
                                // one direction, fading through the glass between them.
                                val motion = MotionScheme.expressive()
                                val enter = slideInHorizontally(motion.slowSpatialSpec()) { sign * it * 2 / 5 } +
                                    fadeIn(tween(165, 75, easing = LinearOutSlowInEasing))
                                val exit = slideOutHorizontally(motion.defaultSpatialSpec()) { -sign * it / 4 } +
                                    fadeOut(tween(105, easing = FastOutLinearInEasing))
                                (enter togetherWith exit)
                                    .using(SizeTransform { _, _ -> motion.defaultSpatialSpec() })
                            },
                        ) { destination ->
                            val section = destination ?: Sheet.General
                            state.SaveableStateProvider(section.name) {
                                Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp)) {
                                    Row(
                                        Modifier.fillMaxWidth().padding(vertical = 10.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                                    ) {
                                        FilledTonalIconButton(
                                            onClick = back,
                                            shapes = IconButtonDefaults.shapes(),
                                        ) {
                                            Glyph(
                                                R.drawable.ic_settings_back,
                                                R.string.settings_back,
                                            )
                                        }
                                        Ink(
                                            if (section == Sheet.Notice) notices[notice].name
                                            else stringResource(section.title),
                                            22,
                                            740,
                                        )
                                    }
                                    Column(
                                        Modifier.fillMaxWidth()
                                            .weight(1f, fill = false)
                                            .clipToBounds()
                                            .verticalScroll(rememberScrollState())
                                            .padding(bottom = 16.dp),
                                        verticalArrangement = Arrangement.spacedBy(
                                            if (section == Sheet.General || section == Sheet.Licenses) 5.dp
                                            else 8.dp
                                        ),
                                    ) {
                                        when (section) {
                                            Sheet.General ->
                                                Preferences(market) {
                                                    if (it == Sheet.Fee)
                                                        state.removeState(Sheet.Fee.name)
                                                    navigate(it)
                                                }
                                            Sheet.Lighting -> SceneLighting()
                                            Sheet.Fee -> FeeEditor(market, back)
                                            Sheet.Chart -> ChartPreferences(market, rows)
                                            Sheet.About -> About { navigate(Sheet.Licenses) }
                                            Sheet.Licenses ->
                                                notices.forEachIndexed { i, item ->
                                                    Setting(
                                                        item.name,
                                                        item.creator + " · " + item.terms,
                                                        item.logo.takeIf { it > 0 }
                                                            ?: R.drawable.ic_attribution,
                                                        compact = true,
                                                        tintIcon = item.logo == 0,
                                                    ) {
                                                        notice = i
                                                        state.removeState(Sheet.Notice.name)
                                                        navigate(Sheet.Notice)
                                                    }
                                                }
                                            Sheet.Notice -> NoticeBody(notices[notice])
                                        }
                                    }
                                }
                            }
                        }
                }
            },
            modifier = Modifier.fillMaxSize(),
        ) { children, bounds ->
            val width = bounds.maxWidth
            val height = bounds.maxHeight
            val pad = 14.dp.roundToPx()
            val button = 48.dp.roundToPx()
            val panelWidth =
                minOf(previewWidth.roundToPx(), width - left - right - 2 * pad).coerceAtLeast(1)
            val panelHeight = (height - top - bottom - 2 * pad).coerceAtLeast(button)
            val body = children[2].measure(Constraints(panelWidth, panelWidth, 0, panelHeight))
            val icon = children[1].measure(Constraints.fixed(button, button))
            val w = lerp(button, panelWidth, progress)
            val h = lerp(button, body.height.coerceAtLeast(button), progress)
            val lens = children[0].measure(Constraints.fixed(w, h))
            val x =
                lerp(
                    (anchor.pivotFractionX * width).roundToInt() - button / 2,
                    left + (width - left - right - panelWidth) / 2,
                    progress,
                )
            val y =
                lerp(
                    (anchor.pivotFractionY * height).roundToInt() - button / 2,
                    top + pad + (panelHeight - body.height) / 2,
                    progress,
                )
            layout(width, height) {
                lens.place(x, y)
                if (progress < .36f)
                    icon.placeWithLayer(x + (w - button) / 2, y + (h - button) / 2) {
                        alpha = (1 - progress / .36f).coerceIn(0f, 1f)
                        rotationZ = progress * 70
                    }
                // Most of the travel belongs to the glass. Reveal the controls
                // only as they approach their final size, in either direction.
                if (open && progress > .78f)
                    body.placeWithLayer(x + (w - body.width) / 2, y + (h - body.height) / 2) {
                        val f = ((progress - .78f) / .22f).coerceIn(0f, 1f)
                        alpha = f * f * (3f - 2f * f)
                        scaleX = w.toFloat() / body.width
                        scaleY = h.toFloat() / body.height.coerceAtLeast(1)
                    }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun SceneLighting() {
    val prefs = LocalSettings.current
    LocalVersion.current
    val fixed = AppearancePreferences.fixedMinutes(prefs)
    Setting(
        stringResource(R.string.light_follow),
        stringResource(R.string.light_follow_detail),
        R.drawable.ic_atlas_globe,
        fixed == null,
    ) {
        prefs.edit().putBoolean(AppearancePreferences.FOLLOW_SUN, fixed != null).apply()
    }
    val enabled = fixed != null
    val opacity by animateFloatAsState(if (enabled) 1f else .48f)
    var minute by remember(prefs) {
        mutableFloatStateOf(AppearancePreferences.savedMinutes(prefs).toFloat())
    }
    Column(
        Modifier.fillMaxWidth().padding(horizontal = 9.dp, vertical = 10.dp)
            .graphicsLayer { alpha = opacity }
    ) {
        val time = java.time.LocalTime.ofSecondOfDay(minute.roundToInt() * 60L)
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Ink(stringResource(R.string.light_fixed), 16, 700, Modifier.weight(1f))
            Ink(time.toString(), 22, 730)
        }
        val slider = rememberSliderState(value = minute / 1439f)
        val label = stringResource(R.string.light_time)
        Slider(
            state = slider,
            enabled = enabled,
            onValueChange = {
                minute = it * 1439
                slider.value = it
            },
            onValueChangeFinished = {
                prefs
                    .edit()
                    .putInt(AppearancePreferences.FIXED_TIME, minute.roundToInt())
                    .apply()
            },
            modifier = Modifier.fillMaxWidth().semantics { contentDescription = label },
        )
        Ink(stringResource(R.string.light_fixed_detail), 14)
    }
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
internal fun Setting(
    title: String,
    detail: String,
    icon: Int,
    checked: Boolean? = null,
    compact: Boolean = false,
    tintIcon: Boolean = true,
    run: () -> Unit,
) {
    val role = if (checked == null) Role.Button else Role.Switch
    Row(
        Modifier.fillMaxWidth()
            .clip(RoundedCornerShape(21.dp))
            .background(MaterialTheme.colorScheme.surface.copy(alpha = .48f))
            .semantics {
                if (checked != null)
                    toggleableState = androidx.compose.ui.state.ToggleableState(checked)
            }
            .clickable(role = role, onClick = run)
            .heightIn(min = if (compact) 48.dp else 54.dp)
            .padding(horizontal = if (compact) 10.dp else 14.dp, vertical = if (compact) 7.dp else 9.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(if (compact) 8.dp else 12.dp),
    ) {
        Box(
            Modifier.size(if (compact) 32.dp else 36.dp)
                .background(MaterialTheme.colorScheme.secondaryContainer, CircleShape),
            contentAlignment = Alignment.Center,
        ) {
            if (tintIcon) {
                CompositionLocalProvider(LocalContentColor provides MaterialTheme.colorScheme.onSecondaryContainer) {
                    Glyph(icon, size = if (compact) 18 else 20)
                }
            } else {
                Image(painterResource(icon), null, Modifier.size(32.dp).clip(CircleShape))
            }
        }
        Column(Modifier.weight(1f)) {
            Ink(title, 16, 680)
            val secondary = LocalContentColor.current.copy(alpha = .8f)
            if (checked != null && detail.isNotBlank()) {
                // Either description can wrap at large font sizes.
                AnimatedContent(
                    targetState = detail,
                    transitionSpec = {
                        (fadeIn(tween(155, delayMillis = 70)) togetherWith fadeOut(tween(95)))
                            .using(SizeTransform { _, _ -> MotionScheme.expressive().defaultSpatialSpec() })
                    },
                    label = "Switch description",
                ) { Ink(it, 13, 565, color = secondary) }
            } else if (detail.isNotBlank()) {
                Ink(detail, 13, 565, color = secondary)
            }
        }
        if (checked != null) Switch(checked, null)
        else Glyph(R.drawable.ic_dashboard_next, size = 16)
    }
}

@Composable
private fun Preferences(market: Market, navigate: (Sheet) -> Unit) {
    val context = LocalContext.current
    val prefs = LocalSettings.current
    LocalVersion.current
    val scene = AppearancePreferences.scene(prefs)
    fun toggle(key: String, default: Boolean) {
        prefs.edit().putBoolean(key, !prefs.getBoolean(key, default)).apply()
        WidgetPresenceUtils.runUpdateAsync(context, WidgetPresenceUtils::updateAllWidgets)
    }
    Setting(
        stringResource(R.string.change_scene),
        stringResource(scene.title),
        R.drawable.ic_settings_background,
    ) {
        context.startActivity(Intent(context, ScenePickerActivity::class.java))
    }
    val model = AppearancePreferences.usesModel(prefs)
    Setting(
        stringResource(R.string.scenes_3d),
        stringResource(if (model) R.string.scenes_model else R.string.scenes_depth),
        R.drawable.ic_scene_model,
        checked = model,
    ) {
        prefs.edit { putBoolean(AppearancePreferences.SCENES_3D, !model) }
    }
    val time = AppearancePreferences.fixedMinutes(prefs)
    Setting(
        stringResource(R.string.scene_light),
        if (time == null) stringResource(R.string.light_follow)
        else
            stringResource(R.string.light_fixed) +
                " · " +
                java.time.LocalTime.ofSecondOfDay(time * 60L),
        R.drawable.ic_planner_window,
    ) {
        navigate(Sheet.Lighting)
    }
    Setting(
        stringResource(R.string.settings_chart),
        stringResource(R.string.settings_chart_summary),
        R.drawable.ic_chart_mode_smooth,
    ) {
        navigate(Sheet.Chart)
    }
    Ink(
        stringResource(R.string.settings_market),
        14,
        720,
        Modifier.padding(start = 12.dp, top = 9.dp),
    )
    val region = market.region
    val tax = PriceUpdateJobService.KEY_APPLY_VAT
    Setting(
        region.getVatLabelPrefix(),
        stringResource(
            R.string.settings_tax_summary,
            NumberFormat.getInstance().format(region.getVatPercent()),
        ),
        R.drawable.ic_settings_tax,
        prefs.getBoolean(tax, true),
    ) {
        toggle(tax, true)
    }
    if (market.country == "NO") {
        val key = PriceUpdateJobService.KEY_APPLY_STROMSTOTTE
        Setting(
            stringResource(R.string.stromstotte_label),
            stringResource(R.string.stromstotte_info_message),
            R.drawable.ic_settings_bolt,
            prefs.getBoolean(key, false),
        ) {
            toggle(key, false)
        }
    }
    Setting(
        stringResource(R.string.grid_fee_label),
        stringResource(
            R.string.settings_grid_fee_format,
            GridFeePreferences.getSavedGridFee(prefs, market.country),
            market.unit(prefs),
        ),
        R.drawable.ic_settings_receipt,
    ) {
        navigate(Sheet.Fee)
    }
    if (market.country == "CH") {
        Ink(stringResource(R.string.price_display_label), 15, 690)
        val styles =
            listOf(
                PriceDisplayUtils.DISPLAY_STYLE_SWISS_RAPPEN,
                PriceDisplayUtils.DISPLAY_STYLE_SWISS_CENTIMES,
            )
        Segments(
            listOf(
                stringResource(R.string.swiss_price_unit_rappen),
                stringResource(R.string.swiss_price_unit_centimes),
            ),
            styles.indexOf(PriceDisplayUtils.getSwissDisplayStyle(prefs)),
        ) {
            prefs
                .edit()
                .putString(PriceUpdateJobService.KEY_PRICE_DISPLAY_STYLE, styles[it])
                .apply()
            WidgetPresenceUtils.runUpdateAsync(context, WidgetPresenceUtils::updateAllWidgets)
        }
    }
    Ink(
        stringResource(R.string.settings_more),
        14,
        720,
        Modifier.padding(start = 12.dp, top = 9.dp),
    )
    Setting(
        stringResource(R.string.about_button_label),
        stringResource(R.string.about_version_format, BuildConfig.VERSION_NAME),
        R.drawable.ic_info_18,
    ) {
        navigate(Sheet.About)
    }
    if (BuildConfig.DEBUG_SETTINGS_ENABLED) {
        Setting(
            stringResource(R.string.settings_replay),
            stringResource(R.string.settings_replay_summary),
            R.drawable.ic_atlas_globe,
        ) {
            context.startActivity(
                Intent(context, WelcomeActivity::class.java)
                    .putExtra(WelcomeActivity.DEBUG_REPLAY, true)
            )
        }
    }
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun FeeEditor(market: Market, close: () -> Unit) {
    val prefs = LocalSettings.current
    val context = LocalContext.current
    val uri = LocalUriHandler.current
    val unit = market.unit(prefs)
    var draft by
        rememberSaveable(market) {
            mutableStateOf(GridFeePreferences.getSavedGridFee(prefs, market.country))
        }
    var error by rememberSaveable { mutableStateOf(false) }
    val estimate = remember(market) { GridFeeEstimate.find(context, market.country, market.zone) }
    OutlinedTextField(
        draft,
        {
            draft = it
            error = false
        },
        Modifier.fillMaxWidth().testTag("fee"),
        label = { Text(unit) },
        singleLine = true,
        isError = error,
        shape = RoundedCornerShape(18.dp),
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
    )
    if (error)
        Ink(
            stringResource(R.string.settings_fee_invalid),
            14,
            650,
            color = MaterialTheme.colorScheme.error,
        )
    if (estimate != null) {
        val amount = market.price(estimate.perKwh, prefs)
        Column(
            Modifier.fillMaxWidth()
                .background(LocalContentColor.current.copy(.07f), RoundedCornerShape(19.dp))
                .padding(13.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Ink(estimate.description(context), 14)
            FlowRow(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalArrangement = Arrangement.spacedBy(5.dp),
            ) {
                FilledTonalButton(
                    onClick = {
                        draft = amount
                        error = false
                    },
                    shapes = ButtonDefaults.shapes(),
                    contentPadding = PaddingValues(horizontal = 13.dp),
                ) {
                    Ink(stringResource(R.string.fee_use_estimate, amount, unit), 14, 690)
                }
                OutlinedButton(
                    onClick = { uri.openUri(estimate.source.url) },
                    shapes = ButtonDefaults.shapes(),
                    colors =
                        ButtonDefaults.outlinedButtonColors(
                            contentColor = LocalContentColor.current
                        ),
                    contentPadding = PaddingValues(horizontal = 15.dp),
                ) {
                    Ink(stringResource(R.string.fee_view_source), 14, 650)
                    Spacer(Modifier.width(6.dp))
                    Glyph(R.drawable.ic_open_in_new, size = 18)
                }
            }
        }
    }
    Ink(
        stringResource(R.string.grid_fee_help),
        14,
        modifier = Modifier.padding(horizontal = 4.dp, vertical = 5.dp),
    )
    Row(
        Modifier.fillMaxWidth().padding(top = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(10.dp, Alignment.End),
    ) {
        val actionSize = Modifier.height(48.dp).widthIn(min = 106.dp)
        TextButton(
            onClick = close,
            shapes = ButtonDefaults.shapes(),
            modifier = actionSize,
            colors = ButtonDefaults.textButtonColors(contentColor = LocalContentColor.current),
        ) {
            Ink(stringResource(android.R.string.cancel), 15, 680)
        }
        Button(
            shapes = ButtonDefaults.shapes(),
            modifier = actionSize,
            onClick = {
                val raw = draft.trim().ifEmpty { "0" }
                val v = raw.replace(',', '.').toDoubleOrNull()
                if (v == null || !v.isFinite() || v < 0.0) error = true
                else {
                    close()
                    val key = GridFeePreferences.getPreferenceKey(market.country, market.zone)
                    if (prefs.getString(key, null) != raw) {
                        prefs.edit().putString(key, raw).apply()
                        WidgetPresenceUtils.runUpdateAsync(context) {
                            if (WidgetPresenceUtils.hasAnyWidgetInstances(it))
                                WidgetPresenceUtils.updateAllWidgets(it)
                        }
                    }
                }
            },
        ) {
            Ink(stringResource(R.string.settings_save), weight = 700)
        }
    }
}

@Composable
internal fun ChartOptionsForm(
    mode: Int,
    axis: Boolean,
    pool: Int,
    onMode: (Int) -> Unit,
    onAxis: (Boolean) -> Unit,
    onPool: (Int) -> Unit,
) {
    Segments(
        listOf(R.string.chart_bars, R.string.chart_graph, R.string.chart_lines).map {
            stringResource(it)
        },
        mode,
        onMode,
    )
    // Keep the gap inside the transition so removing the last row doesn't resize the sheet again.
    Column(Modifier.fillMaxWidth()) {
        Setting(
            stringResource(R.string.settings_axis),
            stringResource(R.string.settings_axis_summary),
            R.drawable.ic_settings_scale,
            axis,
        ) {
            onAxis(!axis)
        }
        AnimatedVisibility(
            visible = mode == 0,
            enter =
                expandVertically(tween(210), expandFrom = Alignment.Top, clip = false) +
                    fadeIn(tween(130, delayMillis = 120)),
            exit =
                fadeOut(tween(90)) +
                    shrinkVertically(tween(180, delayMillis = 80), shrinkTowards = Alignment.Top, clip = false),
        ) {
            Column(
                Modifier.fillMaxWidth().padding(top = 8.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Ink(stringResource(R.string.settings_pool), 15, 700)
                PoolSegments(pool, onPool)
            }
        }
    }
}

@Composable
internal fun PoolSegments(pool: Int, update: (Int) -> Unit) {
    Segments(
        listOf(
                R.string.settings_pool_average,
                R.string.settings_pool_min,
                R.string.settings_pool_max,
            )
            .map { stringResource(it) },
        pool,
        update,
    )
}

@Composable
private fun ChartPreferences(market: Market, rows: List<PriceEntry>) {
    val prefs = LocalSettings.current
    LocalVersion.current
    val mode = prefs.getInt(CHART_MODE, 0)
    val sample = rows.isEmpty()
    val data =
        remember(rows, market) {
            rows.ifEmpty {
                MainWidgetRenderDataResolver.buildSampleEntries(market.region.getZoneId())
            }
        }
    Ink(
        stringResource(if (sample) R.string.settings_preview_sample else R.string.settings_preview),
        14,
        680,
    )
    PriceCurve(data, market, -1, {}, true)
    ChartOptionsForm(
        mode,
        prefs.getBoolean(CHART_AXIS, true),
        prefs.getInt(CHART_POOL, 0),
        { prefs.edit().putInt(CHART_MODE, it).apply() },
        { prefs.edit().putBoolean(CHART_AXIS, it).apply() },
        { prefs.edit().putInt(CHART_POOL, it).apply() },
    )
}

@Composable
private fun About(licenses: () -> Unit) {
    val uri = LocalUriHandler.current
    val theme = LocalContext.current.theme
    val resources = LocalResources.current
    val replay = stringResource(R.string.replay_icon)
    val fluxUrl = stringResource(R.string.about_flux_github_url)
    val mirrorUrl = stringResource(R.string.about_entsoe_mirror_github_url)
    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
        key(LocalConfiguration.current, theme) {
            val mark = remember {
                ResourcesCompat.getDrawable(resources, R.drawable.flux_splash_motion, theme)!!
                    .mutate()
                    as android.graphics.drawable.AnimatedVectorDrawable
            }
            AndroidView(
                factory = { ctx ->
                    android.widget.ImageView(ctx).apply {
                        setImageDrawable(mark)
                        post { mark.start() }
                    }
                },
                modifier =
                    Modifier.size(86.dp)
                        .semantics { contentDescription = replay }
                        .clip(CircleShape)
                        .clickable(role = Role.Button) {
                            mark.reset()
                            mark.start()
                        }
                        // The splash vector draws the entire logo in the middle two thirds.
                        .graphicsLayer { scaleX = 1.5f; scaleY = 1.5f },
            )
        }
    }
    Ink(stringResource(R.string.about_version_format, BuildConfig.VERSION_NAME), 16, 700)
    Ink(stringResource(R.string.about_description), 15)
    Setting(
        stringResource(R.string.about_flux_github_button),
        "",
        R.drawable.ic_link_preview_github,
    ) {
        uri.openUri(fluxUrl)
    }
    Setting(
        stringResource(R.string.about_entsoe_mirror_github_button),
        "",
        R.drawable.ic_link_preview_github,
    ) {
        uri.openUri(mirrorUrl)
    }
    Setting(stringResource(R.string.licenses), "", R.drawable.ic_attribution, run = licenses)
}

private data class Notice(
    val name: String,
    val creator: String,
    val terms: String,
    val file: String?,
    val url: String,
    val logo: Int,
) {
    constructor(
        name: String,
        creator: String,
        url: String,
        logo: Int,
    ) : this(name, creator, "Apache License 2.0", "apache_2.txt", url, logo)
}

private val notices =
    listOf(
        Notice(
            "AndroidX",
            "Google",
            "https://developer.android.com/jetpack/androidx",
            R.drawable.library_logo_androidx,
        ),
        Notice("Error Prone annotations", "Google", "https://errorprone.info/", 0),
        Notice(
            "Google Play Asset Delivery",
            "Google",
            "Play Core SDK Terms of Service",
            null,
            "https://developer.android.com/guide/playcore/license",
            0,
        ),
        Notice(
            "Google Play services",
            "Google",
            "Android SDK License Agreement",
            null,
            "https://developer.android.com/studio/terms",
            0,
        ),
        Notice(
            "Google Sans Flex",
            "Google Sans Flex Authors",
            "SIL Open Font License 1.1",
            "google_sans_flex_ofl.txt",
            "https://github.com/googlefonts/googlesans-flex",
            0,
        ),
        Notice("Guava ListenableFuture", "Google", "https://github.com/google/guava", 0),
        Notice("Haze", "Chris Banes", "https://github.com/chrisbanes/haze/", 0),
        Notice(
            "JetBrains annotations",
            "JetBrains",
            "https://github.com/JetBrains/java-annotations",
            0,
        ),
        Notice("JSpecify", "JSpecify", "https://jspecify.dev/", 0),
        Notice(
            "Kotlin standard library",
            "JetBrains",
            "https://kotlinlang.org/",
            R.drawable.library_logo_kotlin,
        ),
        Notice(
            "kotlinx.coroutines",
            "JetBrains",
            "https://github.com/Kotlin/kotlinx.coroutines",
            R.drawable.library_logo_coroutines,
        ),
        Notice(
            "kotlinx.serialization",
            "JetBrains",
            "https://github.com/Kotlin/kotlinx.serialization",
            R.drawable.library_logo_kotlin,
        ),
        Notice(
            "Material Components for Android",
            "Google",
            "https://github.com/material-components/material-components-android",
            R.drawable.library_logo_material_components,
        ),
        Notice(
            "Natural Earth",
            "Natural Earth contributors",
            "Public domain",
            null,
            "https://www.naturalearthdata.com/about/terms-of-use/",
            0,
        ),
        Notice("GeoNames", "GeoNames contributors", "CC BY 4.0", null, "https://www.geonames.org/", 0),
        Notice("OkHttp", "Square", "https://square.github.io/okhttp/", 0),
        Notice("Okio", "Square", "https://square.github.io/okio/", 0),
        Notice(
            "Product Sans",
            "Google",
            "Proprietary",
            null,
            "https://fonts.google.com/license/productsans",
            0,
        ),
        Notice(
            "Public Suffix List",
            "PSL contributors",
            "Mozilla Public License 2.0",
            "mpl_2.txt",
            "https://publicsuffix.org/",
            0,
        ),
    )

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
private fun NoticeBody(item: Notice) {
    val context = LocalContext.current
    val uri = LocalUriHandler.current
    val body =
        when {
            item.file != null ->
                produceState("", context, item.file) {
                    value = withContext(Dispatchers.IO) {
                        context.assets.open("licenses/" + item.file).bufferedReader().use {
                            reflowLicense(it.readText())
                        }
                    }
                }.value
            item.name == "Natural Earth" -> stringResource(R.string.license_earth_notice)
            item.name == "GeoNames" -> stringResource(R.string.license_geonames_notice)
            item.name == "Product Sans" -> stringResource(R.string.license_product_sans_notice)
            else -> stringResource(R.string.license_notice_unavailable)
        }
    Column(
        Modifier.fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface.copy(alpha = .48f), RoundedCornerShape(21.dp))
            .padding(horizontal = 14.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(3.dp),
    ) {
        Ink(item.creator, 17, 700)
        Ink(item.terms, 14, 550)
        FilledTonalButton(onClick = { uri.openUri(item.url) }, shapes = ButtonDefaults.shapes()) {
            Ink(stringResource(R.string.license_project), 14, 680)
        }
    }
    Text(
        body,
        modifier = Modifier.padding(horizontal = 6.dp, vertical = 4.dp),
        style = MaterialTheme.typography.bodyMedium.copy(
            fontFamily = rounded,
            fontWeight = FontWeight(480),
            lineHeight = 20.sp,
            lineBreak = LineBreak.Paragraph,
        ),
    )
}
