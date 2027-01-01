package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.content.SharedPreferences
import androidx.activity.compose.BackHandler
import androidx.compose.animation.*
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.CompositingStrategy
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.LocalLifecycleOwner
import dev.chrisbanes.haze.HazeState
import dev.chrisbanes.haze.rememberHazeState

internal val rounded = FontFamily(Font(R.font.google_sans_flex_rounded))
internal val LocalScene = staticCompositionLocalOf<HazeState> { error("Missing scene") }
internal val LocalSettings = compositionLocalOf<SharedPreferences> { error("Missing preferences") }
internal val LocalVersion = compositionLocalOf { 0 }
internal val LocalMenu = staticCompositionLocalOf { MenuState() }

internal val LocalNight = compositionLocalOf { false }
internal val LocalSun = compositionLocalOf<HillsideLight?> { null }

@Composable
internal fun FluxTheme(
    regional: Boolean = false,
    prefs: SharedPreferences = PriceRepository.getPreferences(LocalContext.current),
    initialLight: HillsideLight? = null,
    content: @Composable () -> Unit,
) {
    val context = LocalContext.current
    var generation by remember { mutableIntStateOf(0) }
    DisposableEffect(prefs) {
        val listener = SharedPreferences.OnSharedPreferenceChangeListener { _, _ -> generation++ }
        prefs.registerOnSharedPreferenceChangeListener(listener)
        onDispose { prefs.unregisterOnSharedPreferenceChangeListener(listener) }
    }
    val light =
        if (regional) {
            val market =
                remember(generation) {
                    val country = PriceRepository.getSelectedCountryCode(context, prefs)
                    country to PriceRepository.getSelectedArea(prefs, country)
                }
            rememberHillsideLight(
                market,
                LocalLifecycleOwner.current.lifecycle,
                remember(generation) { AppearancePreferences.fixedMinutes(prefs) },
                initialLight,
            )
        } else null
    val dark = light?.darkSky ?: isSystemInDarkTheme()
    val palette =
        remember(context, dark) {
            if (dark) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        }
    val ink by animateColorAsState(if (dark) Color(0xfff6f7ff) else Color(0xff161e32), tween(290))
    val menu = remember { MenuState() }
    MaterialTheme(colorScheme = palette) {
        CompositionLocalProvider(
            LocalScene provides rememberHazeState(),
            LocalMenu provides menu,
            LocalSettings provides prefs,
            LocalVersion provides generation,
            LocalContentColor provides ink,
            LocalNight provides dark,
            LocalSun provides light,
        ) {
            Box(Modifier.fillMaxSize().background(palette.surface)) {
                content()
                ChoiceList(menu)
            }
        }
    }
}

@androidx.compose.ui.tooling.preview.Preview(showBackground = true, widthDp = 380)
@Composable
private fun ChartSettingsPreview() {
    FluxTheme {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            PanelHeading(0, "kr/kWh")
            ChartOptionsForm(0, true, 0, {}, {}, {})
        }
    }
}

@Composable
internal fun Ink(
    text: String,
    size: Int = 15,
    weight: Int = 500,
    modifier: Modifier = Modifier,
    color: Color = LocalContentColor.current,
    lines: Int = Int.MAX_VALUE,
    align: TextAlign? = null,
    breaks: LineBreak = LineBreak.Simple,
) {
    Text(
        text,
        modifier,
        color,
        style =
            TextStyle(
                fontFamily = rounded,
                fontSize = size.sp,
                fontWeight = FontWeight(weight),
                lineHeight = (size * 1.23f).sp,
                lineBreak = breaks,
                fontFeatureSettings = "tnum",
            ),
        textAlign = align,
        maxLines = lines,
        overflow = TextOverflow.Ellipsis,
    )
}

@Composable
internal fun Glyph(icon: Int, label: Int? = null, size: Int = 22, modifier: Modifier = Modifier) {
    Icon(painterResource(icon), label?.let { stringResource(it) }, modifier.size(size.dp))
}

@Composable
internal fun frost(dense: Boolean = false) =
    animateColorAsState(
            if (LocalNight.current) Color(0xff10182d).copy(alpha = if (dense) .82f else .56f)
            else Color(0xfff6f9ff).copy(alpha = if (dense) .82f else .53f),
            tween(290),
        )
        .value

@Composable
internal fun Lens(
    modifier: Modifier = Modifier,
    radius: Dp = 30.dp,
    tint: Color = frost(),
    small: Boolean = false,
    smoothEdge: Boolean = false,
    wideRefraction: Boolean = false,
    blur: Dp = if (small) 6.dp else 14.dp,
    click: (() -> Unit)? = null,
    content: @Composable BoxScope.() -> Unit,
) {
    val interactions = remember { MutableInteractionSource() }
    val down by interactions.collectIsPressedAsState()
    val pressure by animateFloatAsState(if (down) 1f else 0f, spring(.72f, 650f))
    val corner = if (small && click != null) radius - 10.dp * pressure else radius
    val touch =
        if (click == null) Modifier
        else
            Modifier.clip(RoundedCornerShape(corner))
                .clickable(interactions, indication = ripple(), role = Role.Button, onClick = click)
    Box(
        modifier.graphicsLayer {
            scaleX = 1f - .045f * pressure
            scaleY = scaleX
        },
        contentAlignment = Alignment.Center,
    ) {
        GlassPane(
            LocalScene.current,
            tint,
            Modifier.matchParentSize(),
            corner,
            blur,
            pressure,
            smoothEdge = smoothEdge,
            wideRefraction = wideRefraction,
        )
        Box(touch, contentAlignment = Alignment.Center, content = content)
    }
}

/** Catch taps in modal gaps without merging all controls into one accessibility node. */
@Composable
internal fun Modifier.tapBarrier(action: () -> Unit = {}): Modifier {
    val onTap by rememberUpdatedState(action)
    return pointerInput(Unit) { detectTapGestures { onTap() } }
}

@Composable
internal fun GlassAction(
    icon: Int,
    label: Int,
    modifier: Modifier = Modifier,
    tint: Color = frost(),
    run: () -> Unit,
) {
    Lens(modifier, 24.dp, tint, small = true, smoothEdge = true, click = run) {
        Box(Modifier.size(48.dp), contentAlignment = Alignment.Center) { Glyph(icon, label) }
    }
}

/** Fade only the scrolled list, keeping the glass and stationary header untouched. */
internal fun Modifier.fadeListEdges(scroll: LazyListState) =
    graphicsLayer { compositingStrategy = CompositingStrategy.Offscreen }
        .drawWithContent {
            drawContent()
            val fade = 20.dp.toPx().coerceAtMost(size.height / 2f)
            if (fade > 0f && scroll.canScrollBackward) {
                drawRect(
                    Brush.verticalGradient(listOf(Color.Transparent, Color.Black), endY = fade),
                    blendMode = BlendMode.DstIn,
                )
            }
            if (fade > 0f && scroll.canScrollForward) {
                drawRect(
                    Brush.verticalGradient(listOf(Color.Black, Color.Transparent), startY = size.height - fade),
                    blendMode = BlendMode.DstIn,
                )
            }
        }

/** Keep feedback on the foreground so it never competes with a moving selection pill. */
@Composable
internal fun Modifier.pressTab(active: Boolean, select: () -> Unit): Modifier {
    val source = remember { MutableInteractionSource() }
    val pressed by source.collectIsPressedAsState()
    val scale by animateFloatAsState(if (pressed) .87f else 1f, spring(.78f, 800f))
    return semantics { selected = active }
        .clickable(source, indication = null, role = Role.Tab, onClick = select)
        .graphicsLayer { scaleX = scale; scaleY = scale }
}

@Composable
internal fun Segments(options: List<String>, selected: Int, choose: (Int) -> Unit) {
    val accent = MaterialTheme.colorScheme.primary
    BoxWithConstraints(
        Modifier.fillMaxWidth()
            .clip(RoundedCornerShape(22.dp))
            .background(LocalContentColor.current.copy(alpha = .08f))
            .padding(3.dp)
    ) {
        val cell = maxWidth / options.size
        val x by animateDpAsState(cell * selected, spring(.78f, 380f))
        Spacer(
            Modifier.matchParentSize()
                .offset { IntOffset(x.roundToPx(), 0) }
                .wrapContentWidth(Alignment.Start)
                .width(cell)
                .background(accent, RoundedCornerShape(20.dp))
        )
        Row(Modifier.height(IntrinsicSize.Min)) {
            options.forEachIndexed { index, name ->
                val active = index == selected
                val color by
                    animateColorAsState(
                        if (active) MaterialTheme.colorScheme.onPrimary
                        else LocalContentColor.current
                    )
                Box(
                    Modifier.weight(1f)
                        .fillMaxHeight()
                        .heightIn(min = 40.dp)
                        .clip(CircleShape)
                        .semantics { this.selected = active }
                        .clickable(role = Role.RadioButton) { choose(index) }
                        .padding(horizontal = 4.dp, vertical = 7.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Ink(name, 13, 650, color = color)
                }
            }
        }
    }
}

internal class Choices(
    anchor: Rect,
    val options: List<String>,
    val selected: Int,
    val area: Boolean,
    val followCountry: String? = null,
    val save: (Int) -> Unit,
) {
    // Repositioning the new zone chip must not restart the list transition.
    var anchor by mutableStateOf(anchor)
}

internal class MenuState {
    var current by mutableStateOf<Choices?>(null)
}

@Composable
internal fun MarketChoice(
    country: RegionConfig.Country,
    zone: String,
    area: Boolean,
    modifier: Modifier = Modifier,
    full: Boolean = false,
    abbreviate: Boolean = false,
    followZones: Boolean = false,
    onChange: (String, String) -> Unit,
) {
    val state = LocalMenu.current
    val countries = RegionConfig.getCountries()
    val areas = country.getAreas()
    val prefs = LocalSettings.current
    val title = stringResource(if (area) R.string.settings_area else R.string.country_label)
    val selection =
        if (area) areas.indexOfFirst { it.getCode() == zone } else countries.indexOf(country)
    val labels = if (area) areas.map { it.getLabel() } else countries.map { it.getDisplayName() }
    var anchor by remember { mutableStateOf(Rect.Zero) }
    fun showChoices() {
        state.current = Choices(anchor, labels, selection, area) { index ->
            if (area) onChange(country.getCode(), areas[index].getCode())
            else {
                val next = countries[index]
                val code = next.getCode()
                val selectedZone = PriceRepository.getSelectedArea(prefs, code)
                if (followZones && code != country.getCode() && next.hasMultipleAreas()) {
                    val zones = next.getAreas()
                    // Keep the same menu alive while the market data loads.
                    // Aim for the end of the country chip until the new area is measured.
                    state.current = Choices(
                        anchor.translate(anchor.width, 0f), zones.map { it.getLabel() },
                        zones.indexOfFirst { it.getCode() == selectedZone }, true, code,
                    ) { zoneIndex -> onChange(code, zones[zoneIndex].getCode()) }
                }
                onChange(code, selectedZone)
            }
        }
    }
    Row(
        modifier
            .onGloballyPositioned {
                anchor = it.boundsInRoot()
                val menu = state.current
                if (area && !anchor.isEmpty && menu != null &&
                    menu.followCountry == country.getCode() && menu.anchor != anchor
                ) {
                    menu.anchor = anchor
                }
            }
            .then(if (full) Modifier.clip(CircleShape) else Modifier)
            .semantics {
                contentDescription =
                    if (abbreviate) "$title, ${country.getDisplayName()}" else title
            }
            .clickable(role = Role.Button) { showChoices() }
            .heightIn(min = 48.dp)
            .padding(
                start = if (full) 16.dp else if (area) 5.dp else 14.dp,
                end = if (full) 16.dp else if (area || !country.hasMultipleAreas()) 14.dp else 5.dp,
            ),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (area && !full) {
            Glyph(R.drawable.ic_dashboard_next, size = 14)
            Spacer(Modifier.width(4.dp))
        }
        Ink(
            when {
                area && !full -> zone
                abbreviate -> country.getCode()
                else -> labels.getOrNull(selection).orEmpty()
            },
            16,
            700,
            Modifier.weight(1f, fill = full),
            lines = 1,
        )
        if (full) Glyph(R.drawable.ic_chevron_down_24)
    }
}

// Reveal the glass from its anchor without stretching the menu text.
private data class MenuReveal(val progress: Float, val pivot: Float) : androidx.compose.ui.graphics.Shape {
    override fun createOutline(
        size: androidx.compose.ui.geometry.Size,
        layoutDirection: androidx.compose.ui.unit.LayoutDirection,
        density: androidx.compose.ui.unit.Density,
    ): androidx.compose.ui.graphics.Outline {
        val hidden = (size.height - with(density) { 48.dp.toPx() }).coerceAtLeast(0f) * (1f - progress)
        val top = hidden * pivot
        val radius = with(density) { 26.dp.toPx() }.coerceAtMost((size.height - hidden) / 2)
        return androidx.compose.ui.graphics.Outline.Rounded(
            androidx.compose.ui.geometry.RoundRect(
                Rect(0f, top, size.width, top + size.height - hidden),
                androidx.compose.ui.geometry.CornerRadius(radius),
            )
        )
    }
}

@Composable
private fun ChoiceList(state: MenuState) {
    val visible = state.current
    var last by remember { mutableStateOf<Choices?>(null) }
    if (visible != null) SideEffect { last = visible }
    val transition = updateTransition(visible != null, label = "Market choices")
    val progress by transition.animateFloat(
        transitionSpec = {
            if (targetState) tween(220, easing = CubicBezierEasing(.05f, .7f, .1f, 1f))
            else tween(150, easing = CubicBezierEasing(.3f, 0f, .8f, .15f))
        }, label = "Reveal"
    ) { if (it) 1f else 0f }
    val surfaceAlpha by transition.animateFloat(
        transitionSpec = { if (targetState) tween(105) else tween(90, 60) },
        label = "Glass"
    ) { if (it) 1f else 0f }
    val contentAlpha by transition.animateFloat(
        transitionSpec = { if (targetState) tween(130, 60) else tween(60) },
        label = "Choices"
    ) { if (it) 1f else 0f }
    if (visible == null && !transition.currentState && !transition.isRunning) return
    val menu = visible ?: last ?: return
    val dismiss = { state.current = null }
    BackHandler(onBack = dismiss)
    val density = LocalDensity.current
    val pad = WindowInsets.safeDrawing
    BoxWithConstraints(
        Modifier.fillMaxSize()
            .background(Color(0xff050a1b).copy(alpha = .16f * progress))
            .tapBarrier(dismiss)
            .windowInsetsPadding(pad)
            .padding(10.dp)
    ) {
        val measurer = rememberTextMeasurer()
        val limit = maxWidth
        @Composable fun widthOf(item: Choices): Dp {
            val desired = if (item.area) {
                val longest = remember(item.options, measurer) {
                    val style = TextStyle(fontFamily = rounded, fontSize = 15.sp, fontWeight = FontWeight(750))
                    item.options.maxOf { measurer.measure(it, style).size.width }
                }
                // List padding, row padding, checkmark and a gap before the checkmark.
                with(density) { longest.toDp() } + 16.dp + 28.dp + 19.dp + 8.dp
            } else 215.dp * density.fontScale.coerceIn(1f, 1.5f)
            return minOf(limit, desired)
        }
        val width = widthOf(menu)
        val height = minOf(maxHeight, 520.dp)
        val insetTop = pad.getTop(density)
        val insetLeft =
            pad.getLeft(density, androidx.compose.ui.platform.LocalLayoutDirection.current)
        val x =
            with(density) { (menu.anchor.left - insetLeft).toDp() - 10.dp }
                .coerceIn(0.dp, maxWidth - width)
        val rowHeight = maxOf(48.dp, 22.dp * density.fontScale + 20.dp)
        val estimated = minOf(height, rowHeight * menu.options.size + 16.dp)
        val y =
            with(density) { (menu.anchor.bottom - pad.getTop(this)).toDp() - 6.dp }
                .coerceIn(0.dp, maxHeight - estimated)
        val position by animateIntOffsetAsState(
            with(density) { IntOffset(x.roundToPx(), y.roundToPx()) },
            MotionScheme.expressive().defaultSpatialSpec(), label = "Market anchor",
        )
        Lens(
            Modifier.absoluteOffset { position }
                .testTag("market-menu")
                .graphicsLayer {
                    val pivot = ((menu.anchor.center.y - insetTop - (y + 10.dp).toPx()) /
                        size.height.coerceAtLeast(1f)).coerceIn(0f, 1f)
                    alpha = surfaceAlpha
                    clip = true
                    shape = MenuReveal(progress, pivot)
                },
            26.dp,
            frost(true).copy(alpha = if (LocalNight.current) .82f else .69f),
            wideRefraction = true,
        ) {
            AnimatedContent(
                targetState = menu, contentKey = { it.options },
                modifier = Modifier.clip(RoundedCornerShape(26.dp)).graphicsLayer { alpha = contentAlpha },
                contentAlignment = Alignment.TopStart,
                transitionSpec = {
                    val direction = if (targetState.area) 1 else -1
                    val motion = MotionScheme.expressive()
                    val enter = slideInHorizontally(motion.slowSpatialSpec()) { direction * it / 2 } +
                        fadeIn(tween(150, 74, easing = LinearOutSlowInEasing))
                    val exit = slideOutHorizontally(motion.defaultSpatialSpec()) { -direction * it / 3 } +
                        fadeOut(tween(104, easing = FastOutLinearInEasing))
                    (enter togetherWith exit).using(SizeTransform { _, _ -> motion.defaultSpatialSpec() })
                },
                label = "Country to zone",
            ) { choices ->
                val active = visible != null && choices.options == visible.options
                val fits = rowHeight * choices.options.size + 16.dp <= height
                val list = rememberLazyListState(if (fits) 0 else (choices.selected - 3).coerceAtLeast(0))
                LazyColumn(
                    Modifier.width(widthOf(choices)).heightIn(max = height)
                        .then(if (active) Modifier else Modifier.clearAndSetSemantics {})
                        .fadeListEdges(list),
                    list, contentPadding = PaddingValues(8.dp),
                ) {
                    items(choices.options.size) { i ->
                        val selected = choices.selected == i
                        Row(
                            Modifier.fillMaxWidth()
                                .heightIn(min = rowHeight)
                                .clip(RoundedCornerShape(19.dp))
                                .background(
                                    if (selected) MaterialTheme.colorScheme.primary.copy(alpha = .17f)
                                    else Color.Transparent
                                )
                                .semantics { this.selected = selected }
                                .clickable(enabled = active, role = Role.RadioButton) {
                                    val before = state.current
                                    choices.save(i)
                                    if (state.current === before) dismiss()
                                }
                                .padding(horizontal = 14.dp, vertical = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Ink(choices.options[i], 15, if (selected) 750 else 620, Modifier.weight(1f))
                            if (selected) Glyph(R.drawable.ic_settings_check, size = 19)
                        }
                    }
                }
            }
        }
    }
}
