package io.github.simonhalvdansson.flux

import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.chrisbanes.haze.hazeSource
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch

internal enum class SceneGroup(val title: Int) {
    Houses(R.string.scenes_houses), Energy(R.string.scenes_energy), Cities(R.string.scenes_cities)
}

internal val Scene.group: SceneGroup
    get() = when {
        isCity -> SceneGroup.Cities
        this == Scene.ALPINE || this == Scene.CITY || this == Scene.BEACON -> SceneGroup.Houses
        else -> SceneGroup.Energy
    }

private val groups = Scene.entries.groupBy { it.group }

@Composable
internal fun SceneGallery(
    initial: Int,
    light: HillsideLight?,
    tilt: SceneTilt,
    night: Boolean,
    change: (Int) -> Unit,
    cancel: () -> Unit,
    preview: @Composable (Scene) -> Unit = {},
    select: (Scene, SceneFraming) -> Unit,
) {
    val start = Scene.entries.getOrElse(initial) { Scene.ALPINE }
    var group by rememberSaveable { mutableStateOf(start.group) }
    // Keep a stable pager for each collection, including during a crossfade.
    val pagers = SceneGroup.entries.associateWith { collection ->
        val items = groups.getValue(collection)
        rememberPagerState(items.indexOf(start).coerceAtLeast(0)) { items.size }
    }
    val choices = groups.getValue(group)
    val pager = pagers.getValue(group)
    val haze = LocalScene.current
    val index = pager.currentPage
    val scene = choices[index]
    val prefs = LocalSettings.current
    val saved = remember(prefs, scene) { AppearancePreferences.framing(prefs, scene) }
    var editing by rememberSaveable { mutableStateOf(false) }
    val draft = rememberSaveable(saver = FramingDraft.saver) { FramingDraft(SceneFraming.Standard) }
    val progress by predictiveExpansion(editing, .92f) { editing = false }
    val framing = editing || progress > 0f
    val onChange by rememberUpdatedState(change)
    LaunchedEffect(pager) {
        snapshotFlow { pager.settledPage }.collect { onChange(choices[it].ordinal) }
    }
    val paper = if (night) Color(0xff111627) else Color(0xffe5e9f1)
    BoxWithConstraints(Modifier.fillMaxSize().background(paper)) {
        val layout = DashboardLayout(maxWidth, maxHeight, LocalDensity.current.fontScale)
        val wide = layout.wide
        val context = LocalContext.current.applicationContext
        val exposure = light?.nearest
        val stills = remember(context, exposure, wide) {
            exposure?.let { GalleryStills(context, it, wide) }
        }
        LaunchedEffect(stills, group) {
            for ((collection, other) in pagers) {
                if (collection != group) stills?.load(groups.getValue(collection)[other.settledPage])
            }
        }
        // A tap on a distant dot can skip past the pager's adjacent pages.
        LaunchedEffect(stills, pager) {
            if (stills != null) {
                snapshotFlow { pager.targetPage }.collectLatest { stills.load(choices[it]) }
            }
        }
        AnimatedContent(
            targetState = group,
            modifier = Modifier.fillMaxSize().hazeSource(haze),
            transitionSpec = { fadeIn(tween(240)) togetherWith fadeOut(tween(90, delayMillis = 165)) },
            label = "Scene collection",
        ) { collection ->
            val scenes = groups.getValue(collection)
            val pages = pagers.getValue(collection)
            HorizontalPager(
                pages,
                Modifier.fillMaxSize(),
                beyondViewportPageCount = 1,
                key = { scenes[it].name },
                userScrollEnabled = collection == group && !framing,
            ) { i ->
                Box(Modifier.fillMaxSize().clipToBounds().background(paper)) {
                    if (light != null) {
                        // Only the settled page owns an active EGL thread.
                        key(wide) {
                            val item = scenes[i]
                            val frame = remember(prefs, item) { AppearancePreferences.framing(prefs, item) }
                            Hillside(
                                item, light, layout, tilt,
                                framing = {
                                    if (framing && item == scene) frame.towards(draft.visible, progress) else frame
                                },
                                live = pages.settledPage == i,
                                paused = collection != group,
                                skyAlpha = progress,
                                gallery = stills,
                            ) { if (item == scene) -progress else 0f }
                        }
                    }
                }
            }
        }
        if (progress < 1f) {
            GalleryControls(
                Modifier.fillMaxSize().graphicsLayer {
                    alpha = (1f - 2.3f * progress).coerceIn(0f, 1f)
                    scaleX = 1f - .055f * progress
                    scaleY = scaleX
                }.then(if (framing) Modifier.clearAndSetSemantics {} else Modifier),
                group, { group = it }, pager, cancel,
                frame = {
                    draft.moveTo(saved)
                    editing = true
                },
                apply = { select(scene, saved) },
            )
        }
        if (framing) {
            SceneFrameEditor(
                scene, layout, draft,
                cancel = { editing = false },
                apply = { if (editing) select(scene, draft.target) },
                progress = progress,
                dashboard = { preview(scene) },
            )
        }
    }
}

@Composable
private fun GalleryControls(
    modifier: Modifier,
    group: SceneGroup,
    choose: (SceneGroup) -> Unit,
    pager: androidx.compose.foundation.pager.PagerState,
    cancel: () -> Unit,
    frame: () -> Unit,
    apply: () -> Unit,
) {
    val choices = groups.getValue(group)
    val index = pager.currentPage
    val scope = rememberCoroutineScope()
    val haze = LocalScene.current
    val tint = Color(0x9b0d172b)
    val font = remember { FontFamily(Font(R.font.google_sans_flex_rounded)) }
    Box(modifier) {
        @Composable
        fun action(icon: Int, text: Int, run: () -> Unit) {
            Box(Modifier.size(48.dp), contentAlignment = Alignment.Center) {
                GlassPane(haze, tint, Modifier.matchParentSize(), 24.dp, 7.dp)
                Image(
                    painterResource(icon),
                    stringResource(text),
                    Modifier.fillMaxSize()
                        .clip(CircleShape)
                        .clickable(role = Role.Button, onClick = run)
                        .padding(12.dp),
                    colorFilter = ColorFilter.tint(Color.White),
                )
            }
        }
        Spacer(
            Modifier.fillMaxWidth()
                .background(Brush.verticalGradient(listOf(Color(0x9909162c), Color.Transparent)))
                .statusBarsPadding().height(128.dp)
        )
        BoxWithConstraints(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing).padding(16.dp)) {
            // A side navigation bar can take a full button's width in landscape.
            val scale = LocalDensity.current.fontScale.coerceAtLeast(1f)
            val selectorWidth = 280.dp
            val sideBySide = maxHeight < 458.dp && maxWidth >= selectorWidth + 208.dp
            val actionSpace = if (sideBySide) maxWidth - selectorWidth - 12.dp else maxWidth
            val iconOnly = actionSpace < 160.dp + 130.dp * scale || scale > 1.25f
            val checkOnly = actionSpace < 140.dp + 80.dp * scale
            FlowRow(
                Modifier.align(Alignment.TopStart).fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    action(R.drawable.ic_settings_back, R.string.settings_back, cancel)
                    Ink(stringResource(R.string.scene_title), 22, 740, color = Color.White)
                }
                Box(Modifier.width(240.dp * scale)) {
                    GlassPane(haze, tint, Modifier.matchParentSize(), 24.dp, 7.dp, smoothEdge = true)
                    Row(Modifier.fillMaxWidth().padding(horizontal = 4.dp)) {
                        SceneGroup.entries.forEach { collection ->
                            val active = group == collection
                            val fill by animateColorAsState(
                                if (active) Color(0xffd5f6ff) else Color.Transparent, tween(180)
                            )
                            val ink by animateColorAsState(
                                if (active) Color(0xff12344a) else Color.White, tween(180)
                            )
                            Box(
                                Modifier.weight(1f).heightIn(min = 48.dp)
                                    .pressTab(active) { choose(collection) }
                                    .padding(vertical = 5.dp)
                                    .background(fill, CircleShape)
                                    .padding(horizontal = 4.dp, vertical = 8.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                Ink(stringResource(collection.title), 14, 710, color = ink)
                            }
                        }
                    }
                }
            }
            Box(
                Modifier.align(if (sideBySide) Alignment.BottomStart else Alignment.BottomCenter)
                    .padding(bottom = if (sideBySide) 0.dp else 62.dp)
                    .widthIn(max = selectorWidth).testTag("scene-pages")
            ) {
                GlassPane(haze, tint, Modifier.matchParentSize(), 36.dp, 14.dp)
                Column(
                    Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        BasicText(
                            stringResource(choices[index].title),
                            Modifier.weight(1f, fill = false),
                            style =
                                TextStyle(
                                    color = Color.White,
                                    fontFamily = font,
                                    fontSize = 19.sp,
                                    fontWeight = FontWeight.Bold,
                                ),
                        )
                        BasicText(
                            stringResource(R.string.scene_index, index + 1, choices.size),
                            style =
                                TextStyle(
                                    color = Color(0xffe0ecff),
                                    fontFamily = font,
                                    fontSize = 14.sp,
                                ),
                        )
                    }
                    Row(
                        horizontalArrangement = Arrangement.Center,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        choices.forEachIndexed { i, item ->
                            val active = index == i
                            val label = stringResource(item.title)
                            val width by animateDpAsState(if (active) 19.dp else 6.dp)
                            Spacer(
                                Modifier.weight(1f).height(32.dp).clip(CircleShape)
                                    .semantics {
                                        contentDescription = label
                                        selected = active
                                    }
                                    .clickable(role = Role.Tab) {
                                        scope.launch { pager.animateScrollToPage(i) }
                                    }
                                    .drawBehind {
                                        val w = width.toPx().coerceAtMost(size.width - 2.dp.toPx()).coerceAtLeast(0f)
                                        val h = 6.dp.toPx()
                                        drawRoundRect(
                                            if (active) Color.White else Color.White.copy(.44f),
                                            Offset((size.width - w) / 2, (size.height - h) / 2),
                                            Size(w, h),
                                            CornerRadius(h / 2),
                                        )
                                    }
                            )
                        }
                    }
                }
            }
            CompositionLocalProvider(
                androidx.compose.material3.LocalContentColor provides Color.White,
            ) {
                Row(
                    Modifier.align(if (sideBySide) Alignment.BottomEnd else Alignment.BottomCenter)
                        .widthIn(max = actionSpace),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Lens(
                        Modifier.testTag("frame-scene"),
                        radius = 26.dp, tint = tint, small = true,
                        click = {
                            if (!pager.isScrollInProgress) frame()
                        },
                    ) {
                        Row(
                            Modifier.height(52.dp).padding(horizontal = 17.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Glyph(R.drawable.ic_scene_frame, if (iconOnly) R.string.scene_frame else null, 20)
                            if (!iconOnly) Ink(stringResource(R.string.scene_frame), 16, 710)
                        }
                    }
                    Lens(
                        Modifier.testTag("use-scene"),
                        radius = 26.dp, tint = tint, small = true,
                        click = { if (!pager.isScrollInProgress) apply() },
                    ) {
                        Row(
                            Modifier.height(52.dp).padding(horizontal = 22.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Glyph(R.drawable.ic_settings_check, if (checkOnly) R.string.scene_select else null, 20)
                            if (!checkOnly) Ink(stringResource(R.string.scene_select), 16, 710, lines = 1)
                        }
                    }
                }
            }
        }
    }
}
