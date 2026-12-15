package io.github.simonhalvdansson.flux

import androidx.compose.animation.core.animateDpAsState
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.chrisbanes.haze.hazeSource
import dev.chrisbanes.haze.rememberHazeState
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import kotlinx.coroutines.launch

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
    val choices = remember { Scene.values() }
    val pager = rememberPagerState(initialPage = initial) { choices.size }
    val scope = rememberCoroutineScope()
    val haze = rememberHazeState()
    val font = remember { FontFamily(Font(R.font.google_sans_flex_rounded)) }
    val index = pager.currentPage
    LaunchedEffect(pager) { snapshotFlow { pager.settledPage }.collect(change) }
    val paper = if (night) Color(0xff111627) else Color(0xffe5e9f1)
    val tint = Color(0x9b0d172b)
    BoxWithConstraints(Modifier.fillMaxSize().background(paper)) {
        val wide = maxWidth > maxHeight * .82f
        HorizontalPager(
            pager,
            Modifier.fillMaxSize().hazeSource(haze),
            key = { choices[it].name },
        ) { i ->
            Box(Modifier.fillMaxSize().background(paper)) {
                if (light != null) {
                    key(wide) { Hillside(choices[i], light, wide, false, tilt) { 0f } }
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
        Box(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing).padding(16.dp)) {
            Box(Modifier.align(Alignment.TopStart)) {
                action(R.drawable.ic_settings_back, R.string.settings_back, cancel)
            }
            Box(Modifier.align(Alignment.BottomCenter).padding(bottom = 62.dp)) {
                GlassPane(haze, tint, Modifier.matchParentSize(), 36.dp, 14.dp)
                Column(
                    Modifier.padding(horizontal = 24.dp, vertical = 14.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        BasicText(
                            stringResource(choices[index].title),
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
                            val width by animateDpAsState(if (index == i) 21.dp else 6.dp)
                            Box(
                                Modifier.width(27.dp).height(26.dp).clip(CircleShape).clickable(
                                    onClickLabel = stringResource(item.title)
                                ) {
                                    scope.launch { pager.animateScrollToPage(i) }
                                },
                                contentAlignment = Alignment.Center,
                            ) {
                                Spacer(
                                    Modifier.width(width)
                                        .height(6.dp)
                                        .background(
                                            if (index == i) Color.White else Color.White.copy(.44f),
                                            CircleShape,
                                        )
                                )
                            }
                        }
                    }
                }
            }
            CompositionLocalProvider(
                LocalScene provides haze,
                androidx.compose.material3.LocalContentColor provides Color.White,
            ) {
                Lens(
                    Modifier.align(Alignment.BottomCenter).testTag("use-scene"),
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
