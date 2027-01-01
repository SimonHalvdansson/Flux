package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animate
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.LocalContentColor
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.Saver
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.graphics.Shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.sp
import androidx.compose.foundation.text.BasicText
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import kotlin.math.roundToInt
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

/** Keep the selected framing if the activity is recreated in the middle of a transition. */
@Stable
internal class FramingDraft(start: SceneFraming) {
    var target by mutableStateOf(start)
        private set
    var visible by mutableStateOf(start)
        private set
    private var animation: Job? = null

    fun moveTo(frame: SceneFraming) {
        animation?.cancel()
        target = frame
        visible = frame
    }

    fun animateTo(scope: CoroutineScope, frame: SceneFraming) {
        animation?.cancel()
        val from = visible
        target = frame
        animation = scope.launch {
            animate(0f, 1f, animationSpec = tween(260)) { t, _ ->
                visible = from.towards(frame, t)
            }
            visible = frame
        }
    }

    companion object {
        val saver = Saver<FramingDraft, String>(
            save = { it.target.encode() },
            restore = { FramingDraft(SceneFraming.decode(it)) },
        )
    }
}

/** The real dashboard supplies the price, time and chart. Only the camera is interactive. */
@Composable
internal fun SceneFrameEditor(
    scene: Scene,
    layout: DashboardLayout,
    draft: FramingDraft,
    cancel: () -> Unit,
    apply: () -> Unit,
    progress: Float = 1f,
    dashboard: @Composable () -> Unit,
) {
    val scope = rememberCoroutineScope()
    val wide = layout.wide
    val view = remember(scene, wide, layout.aspect) { SceneViewport(scene, wide, layout.aspect) }
    val selected by remember(draft) { derivedStateOf { draft.target.lens.roundToInt() } }

    // Let a hold or drag reveal details behind the chart, even on a small
    // split-screen window. Restore the actual layout on the last finger up.
    var holding by remember { mutableStateOf(false) }
    val overlay by animateFloatAsState(
        if (holding) 0f else 1f,
        tween(180, delayMillis = if (holding) 70 else 0),
    )
    val reveal = ((progress - .18f) / .82f).coerceIn(0f, 1f)
    Box(Modifier.fillMaxSize().graphicsLayer {
        alpha = overlay * reveal
    }.clearAndSetSemantics {}) {
        dashboard()
    }
    // Observe without consuming. The transform detector must still receive
    // every pointer, including drags beginning on the price or chart.
    Spacer(
        Modifier.fillMaxSize().testTag("frame-gestures").pointerInput(Unit) {
            awaitEachGesture {
                awaitFirstDown(requireUnconsumed = false)
                holding = true
                try {
                    while (awaitPointerEvent(PointerEventPass.Final).changes.any { it.pressed }) {
                        // Stay dimmed through a pinch even after the first finger lifts.
                    }
                } finally {
                    holding = false
                }
            }
        }.pointerInput(view) {
            detectTransformGestures { center, pan, zoom, _ ->
                draft.moveTo(
                    draft.visible.transform(
                        view, zoom,
                        center.x / size.width - .5f, center.y / size.height - .5f,
                        pan.x / size.width, pan.y / size.height,
                    )
                )
            }
        }
    )
    val tint = Color(0xcd101b31)
    CompositionLocalProvider(LocalContentColor provides Color.White) {
        DashboardPanels(layout, content = {
            BoxWithConstraints(Modifier.fillMaxWidth().graphicsLayer {
                alpha = reveal
                // Retreat into the safe area on Back, away from the system bars.
                translationY = (1f - reveal) * 16.dp.toPx()
                scaleX = .95f + .05f * reveal
                scaleY = scaleX
            }) {
                val showHint = maxWidth > 245.dp * LocalDensity.current.fontScale
                Row(
                    Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    GlassAction(R.drawable.ic_dialog_close, R.string.scene_frame_cancel, tint = tint, run = cancel)
                    if (showHint) {
                        BasicText(
                            stringResource(R.string.scene_frame_hint),
                            modifier = Modifier.weight(1f).padding(horizontal = 8.dp),
                            maxLines = 2,
                            style = TextStyle(
                                textAlign = TextAlign.Center,
                                color = Color.White, fontFamily = rounded, fontWeight = FontWeight.Bold,
                                fontSize = 14.sp, shadow = Shadow(Color(0xdd10182d), Offset(0f, 2f), 6f),
                            ),
                        )
                    }
                    Lens(
                        Modifier.heightIn(min = 48.dp), 24.dp, tint, small = true,
                        click = { draft.animateTo(scope, SceneFraming.Standard) },
                    ) {
                        Ink(
                            stringResource(R.string.scene_frame_reset), 15, 700,
                            Modifier.padding(horizontal = 16.dp, vertical = 12.dp),
                        )
                    }
                }
            }
        }, outlook = {
            Row(
                Modifier.widthIn(max = 424.dp).fillMaxWidth().graphicsLayer {
                    alpha = reveal
                    translationY = (reveal - 1f) * 18.dp.toPx()
                    scaleX = .95f + .05f * reveal
                    scaleY = scaleX
                },
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                LensSelector(Modifier.weight(1f), tint, selected) { lens ->
                    draft.animateTo(scope, draft.target.preset(lens, wide))
                }
                Lens(
                    Modifier.size(56.dp).testTag("apply-framing"), 28.dp,
                    Color(0xff315685), small = true,
                    click = apply,
                ) {
                    Box(Modifier.size(56.dp), contentAlignment = Alignment.Center) {
                        Glyph(R.drawable.ic_settings_check, R.string.scene_select, 24)
                    }
                }
            }
        })
    }
}

@Composable
private fun LensSelector(modifier: Modifier, tint: Color, selected: Int, choose: (Int) -> Unit) {
    val labels = listOf(
        stringResource(R.string.scene_wide),
        stringResource(R.string.scene_standard),
        stringResource(R.string.scene_close),
    )
    BoxWithConstraints(modifier) {
        // A split dashboard or large type can leave too little room for three
        // full labels. Use the same anchored choice list as the market picker.
        if (maxWidth < 192.dp * LocalDensity.current.fontScale.coerceAtLeast(1f)) {
            val menu = LocalMenu.current
            var anchor by remember { mutableStateOf(Rect.Zero) }
            Lens(
                Modifier.fillMaxWidth().testTag("lens-menu").onGloballyPositioned { anchor = it.boundsInRoot() },
                tint = tint, small = true,
                click = { menu.current = Choices(anchor, labels, selected, area = false, save = choose) },
            ) {
                Row(
                    Modifier.fillMaxWidth().heightIn(min = 56.dp).padding(horizontal = 12.dp),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Ink(labels[selected], 14, 710, Modifier.weight(1f, fill = false))
                    Spacer(Modifier.width(4.dp))
                    Glyph(R.drawable.ic_chevron_down_24, size = 18)
                }
            }
        } else {
            Lens(tint = tint, small = true) {
                Row(Modifier.fillMaxWidth().padding(4.dp)) {
                    labels.forEachIndexed { i, label ->
                        val active = i == selected
                        val fill by animateColorAsState(if (active) Color(0xffd5f6ff) else Color.Transparent)
                        val ink by animateColorAsState(if (active) Color(0xff12344a) else Color.White)
                        Box(
                            Modifier.weight(if (i == 1) 1.35f else 1f)
                                .heightIn(min = 48.dp).pressTab(active) { choose(i) }
                                .background(fill, CircleShape)
                                .padding(horizontal = 3.dp, vertical = 10.dp),
                            contentAlignment = Alignment.Center,
                        ) {
                            Ink(label, 14, 710, lines = 1, color = ink)
                        }
                    }
                }
            }
        }
    }
}
