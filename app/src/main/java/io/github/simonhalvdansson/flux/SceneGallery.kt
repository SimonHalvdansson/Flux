package io.github.simonhalvdansson.flux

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
import dev.chrisbanes.haze.rememberHazeState
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch

private val energyScenes = Scene.entries.filterNot { it.isCity }
private val cityScenes = Scene.entries.filter { it.isCity }

@Composable
internal fun SceneGallery(
    initial: Int,
    light: HillsideLight?,
    tilt: SceneTilt,
    night: Boolean,
    change: (Int) -> Unit,
    cancel: () -> Unit,
    select: (Scene) -> Unit,
) {
    val start = Scene.entries.getOrElse(initial) { Scene.ALPINE }
    var cities by rememberSaveable { mutableStateOf(start.isCity) }
    // Preserve each collection's position when switching, including on rotation.
    val energyPager = rememberPagerState(energyScenes.indexOf(start).coerceAtLeast(0)) { energyScenes.size }
    val cityPager = rememberPagerState(cityScenes.indexOf(start).coerceAtLeast(0)) { cityScenes.size }
    val choices = if (cities) cityScenes else energyScenes
    val pager = if (cities) cityPager else energyPager
    val scope = rememberCoroutineScope()
    val haze = rememberHazeState()
    val font = remember { FontFamily(Font(R.font.google_sans_flex_rounded)) }
    val index = pager.currentPage
    val onChange by rememberUpdatedState(change)
    LaunchedEffect(pager) {
        snapshotFlow { pager.settledPage }.collect { onChange(choices[it].ordinal) }
    }
    val paper = if (night) Color(0xff111627) else Color(0xffe5e9f1)
    val tint = Color(0x9b0d172b)
    BoxWithConstraints(Modifier.fillMaxSize().background(paper)) {
        val wide = maxWidth > maxHeight * .82f
        val shortWide = maxWidth > 620.dp && maxHeight < 490.dp
        val context = LocalContext.current.applicationContext
        val exposure = light?.nearest
        val stills = remember(context, exposure, wide) {
            exposure?.let { GalleryStills(context, it, wide) }
        }
        val other = if (cities) energyScenes[energyPager.settledPage] else cityScenes[cityPager.settledPage]
        LaunchedEffect(stills, other) { stills?.load(other) }
        // A tap on a distant dot can skip past the pager's adjacent pages.
        LaunchedEffect(stills, pager) {
            if (stills != null) {
                snapshotFlow { pager.targetPage }.collectLatest { stills.load(choices[it]) }
            }
        }
        AnimatedContent(
            targetState = cities,
            modifier = Modifier.fillMaxSize().hazeSource(haze),
            transitionSpec = { fadeIn(tween(240)) togetherWith fadeOut(tween(90, delayMillis = 165)) },
            label = "Scene collection",
        ) { showingCities ->
            val scenes = if (showingCities) cityScenes else energyScenes
            val pages = if (showingCities) cityPager else energyPager
            HorizontalPager(
                pages,
                Modifier.fillMaxSize(),
                beyondViewportPageCount = 1,
                key = { scenes[it].name },
                userScrollEnabled = showingCities == cities,
            ) { i ->
                Box(Modifier.fillMaxSize().clipToBounds().background(paper)) {
                    if (light != null) {
                        // Only the settled page owns an active EGL thread.
                        key(wide) {
                            Hillside(
                                scenes[i], light, wide, false, tilt,
                                live = pages.settledPage == i,
                                paused = showingCities != cities,
                                gallery = stills,
                            ) { 0f }
                        }
                    }
                }
            }
        }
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
        Box(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing).padding(16.dp)) {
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
                val scale = LocalDensity.current.fontScale.coerceAtLeast(1f)
                Box(Modifier.width(174.dp * scale)) {
                    GlassPane(haze, tint, Modifier.matchParentSize(), 24.dp, 7.dp, smoothEdge = true)
                    Row(Modifier.fillMaxWidth().padding(horizontal = 4.dp)) {
                        listOf(R.string.scenes_energy, R.string.scenes_cities).forEachIndexed { i, label ->
                            val active = cities == (i == 1)
                            val fill by animateColorAsState(
                                if (active) Color(0xffd5f6ff) else Color.Transparent, tween(180)
                            )
                            val ink by animateColorAsState(
                                if (active) Color(0xff12344a) else Color.White, tween(180)
                            )
                            Box(
                                Modifier.weight(1f).heightIn(min = 48.dp)
                                    .pressTab(active) { cities = i == 1 }
                                    .padding(vertical = 5.dp)
                                    .background(fill, CircleShape)
                                    .padding(horizontal = 4.dp, vertical = 8.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                Ink(stringResource(label), 14, 710, color = ink)
                            }
                        }
                    }
                }
            }
            Box(
                Modifier.align(if (shortWide) Alignment.BottomStart else Alignment.BottomCenter)
                    .padding(bottom = if (shortWide) 0.dp else 62.dp).widthIn(max = 280.dp)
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
                LocalScene provides haze,
                androidx.compose.material3.LocalContentColor provides Color.White,
            ) {
                Lens(
                    Modifier.align(if (shortWide) Alignment.BottomEnd else Alignment.BottomCenter)
                        .testTag("use-scene"),
                    radius = 26.dp,
                    tint = tint,
                    small = true,
                    click = { select(choices[pager.currentPage]) },
                ) {
                    Row(
                        Modifier.height(52.dp).padding(horizontal = 22.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Glyph(R.drawable.ic_settings_check, size = 20)
                        Ink(stringResource(R.string.scene_select), 16, 710)
                    }
                }
            }
        }
    }
}
