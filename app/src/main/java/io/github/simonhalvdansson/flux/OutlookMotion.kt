package io.github.simonhalvdansson.flux

import androidx.compose.animation.core.animate
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.snap
import androidx.compose.foundation.OverscrollEffect
import androidx.compose.foundation.ScrollState
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.material3.MotionScheme
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.listSaver
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.input.nestedscroll.NestedScrollSource
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.util.VelocityTracker
import androidx.compose.ui.unit.Velocity
import androidx.compose.ui.unit.dp
import androidx.navigationevent.NavigationEventInfo
import androidx.navigationevent.NavigationEventTransitionState
import androidx.navigationevent.compose.NavigationBackHandler
import androidx.navigationevent.compose.rememberNavigationEventState
import kotlin.math.abs
import kotlin.math.sign
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

internal enum class PanelLevel { Hidden, Overview, Details }

@Stable
internal class OutlookState(tab: Int = 0, level: PanelLevel = PanelLevel.Overview) {
    var tab by mutableIntStateOf(tab)
        private set
    var level by mutableStateOf(level)
        private set
    var slide by mutableFloatStateOf(0f)
        private set
    var pageRevision by mutableIntStateOf(0)
        private set
    var vertical by mutableStateOf<Float?>(null)
        private set
    var slot by mutableStateOf(Rect.Zero)
    var overviewHeight by mutableIntStateOf(0)
    // Read by the gesture detector when taking over a settling card.
    var expandTravel = 0f
    var displayedLevel = if (details) 1f else if (hidden) -1f else 0f
    var compact by mutableStateOf(false)
    var chartHeight by mutableStateOf(183.dp)
    var minimal by mutableStateOf(false)
    var inspection by mutableIntStateOf(-1)
    private var settling: Job? = null
    val details get() = level == PanelLevel.Details
    val hidden get() = level == PanelLevel.Hidden
    val page get() = (tab - slide).coerceIn(0f, 2f)
    val camera get() = if (hidden) 0f else page - 1f

    fun show(index: Int) {
        settleAt(PanelLevel.Overview)
        tab = index
    }

    fun press(index: Int) {
        if (index == tab && !hidden) settleAt(PanelLevel.Hidden) else show(index)
    }

    fun settleAt(next: PanelLevel) {
        settling?.cancel()
        inspection = -1
        slide = 0f
        vertical = null
        level = next
    }

    // Return only the distance consumed, leaving Android's edge effect the rest.
    fun dragPage(delta: Float): Float {
        settling?.cancel()
        inspection = -1
        val previous = slide
        slide = (slide + delta).coerceIn(if (tab == 2) 0f else -1f, if (tab == 0) 0f else 1f)
        return slide - previous
    }

    fun finishPage(scope: CoroutineScope, velocity: Float, cancelled: Boolean) {
        val direction = slide.sign.toInt()
        val next = tab - direction
        val enough = abs(slide) >= .28f || velocity * direction > 1.1f
        val advance = !cancelled && next in 0..2 && enough && velocity * direction > -1.1f
        settling = scope.launch {
            animate(
                slide, if (advance) direction.toFloat() else 0f,
                initialVelocity = velocity.coerceIn(-3f, 3f),
                animationSpec = MotionScheme.expressive().slowEffectsSpec(),
            ) { value, _ -> slide = direction * (value * direction).coerceIn(0f, 1f) }
            if (advance) {
                // The incoming card has already arrived. Don't morph it a second time.
                pageRevision++
                tab = next
            }
            slide = 0f
        }
    }

    fun dragLevel(value: Float) {
        settling?.cancel()
        slide = 0f
        inspection = -1
        vertical = value.coerceIn(if (details) 0f else -1f, 1f)
    }

    fun resumeLevel() {
        vertical = null
    }

    fun finishLevel(velocity: Float, cancelled: Boolean, threshold: Float = .28f) {
        val position = vertical ?: return
        val projected = position + velocity.coerceIn(-3f, 3f) * .12f
        settleAt(when {
            cancelled -> level
            details -> if (projected < 1f - threshold) PanelLevel.Overview else level
            position > 0f && projected > threshold -> PanelLevel.Details
            position < 0f && projected < -threshold -> PanelLevel.Hidden
            else -> PanelLevel.Overview
        })
    }

    companion object {
        val saver = listSaver<OutlookState, Int>(
            save = { listOf(it.tab, it.level.ordinal) },
            restore = { OutlookState(it[0], PanelLevel.entries[it[1]]) },
        )
    }
}

internal const val ContentFadeEnd = .62f

internal fun outlookContentAlpha(hide: Float) = (1f - hide / ContentFadeEnd).coerceIn(0f, 1f)

@Composable
internal fun OutlookState.hideProgress(): Float {
    val drag = vertical
    val hiding by animateFloatAsState(
        drag?.let { (-it).coerceAtLeast(0f) } ?: if (hidden) 1f else 0f,
        when {
            drag != null -> snap()
            hidden -> MotionScheme.expressive().slowEffectsSpec()
            else -> MotionScheme.expressive().defaultSpatialSpec()
        },
        label = "Hide outlook",
    )
    return (drag?.let { -it } ?: hiding).coerceIn(0f, 1f)
}

@Composable
internal fun OutlookState.expansion(enabled: Boolean): Float {
    val navigation = rememberNavigationEventState(currentInfo = NavigationEventInfo.None)
    NavigationBackHandler(navigation, isBackEnabled = details && enabled) {
        settleAt(PanelLevel.Overview)
    }
    val back = (navigation.transitionState as? NavigationEventTransitionState.InProgress)?.latestEvent
    val drag = vertical
    val fraction by animateFloatAsState(
        drag?.coerceAtLeast(0f) ?: if (details) 1f - .86f * (back?.progress ?: 0f) else 0f,
        when {
            drag != null || (details && back != null) -> snap()
            details -> MotionScheme.expressive().slowSpatialSpec()
            else -> MotionScheme.expressive().defaultSpatialSpec()
        },
        label = "Outlook sheet",
    )
    return drag?.coerceAtLeast(0f) ?: fraction.coerceIn(0f, 1f)
}

// Choose one axis after touch slop. A deliberate hold leaves the gesture to
// the chart. A scrolled sheet gives the list first refusal until it reaches its top.
internal fun Modifier.panelGestures(
    state: OutlookState,
    scope: CoroutineScope,
    scroll: ScrollState,
    overscroll: OverscrollEffect?,
) = pointerInput(state, scroll, overscroll) {
    awaitEachGesture {
        val down = awaitFirstDown(requireUnconsumed = false, pass = PointerEventPass.Initial)
        val sheet = state.details
        val handle = sheet && down.position.y < 48.dp.toPx()
        val pageWidth = size.width + PageGap.toPx()
        val upTravel = state.expandTravel.coerceAtLeast(1f)
        val downTravel = minOf(state.overviewHeight.toFloat(), state.slot.height).coerceAtLeast(1f)
        val tracker = VelocityTracker()
        tracker.addPosition(down.uptimeMillis, Offset.Zero)
        var horizontal = false
        var claimed = false
        var released = false
        var delta = Offset.Zero
        var slop = 0f
        var previousX = 0f
        // Stop a spring on contact. Waiting for slop lets the sheet keep
        // travelling between the first down event and the first drag event.
        val level = state.displayedLevel
        val startHeight = level * if (level >= 0f) upTravel else downTravel
        val interrupted = level != 0f && abs(level) < 1f
        if (interrupted) state.dragLevel(level)
        try {
            while (true) {
                val event = awaitPointerEvent(PointerEventPass.Initial)
                val point = event.changes.singleOrNull() ?: break
                if (point.isConsumed || point.id != down.id) break
                // The sheet changes position under the pointer. Both positions
                // in each event use the same local coordinates, unlike the original down.
                delta += point.position - point.previousPosition
                tracker.addPosition(point.uptimeMillis, delta)
                if (!claimed) {
                    if (!point.pressed) break
                    if (delta.getDistance() < viewConfiguration.touchSlop) continue
                    horizontal = abs(delta.x) > abs(delta.y)
                    if (horizontal && (sheet || point.uptimeMillis - down.uptimeMillis >= InspectHoldMillis)) break
                    if (!horizontal && !handle) {
                        if (sheet && !interrupted && delta.y < 0f) break
                        if (delta.y > 0f && scroll.canScrollBackward) break
                        if (!sheet && delta.y < 0f && scroll.canScrollForward && down.position.y > 52.dp.toPx()) break
                    }
                    slop = viewConfiguration.touchSlop * (if (horizontal) delta.x else delta.y).sign
                    previousX = slop
                    if (interrupted && horizontal) state.resumeLevel()
                    claimed = true
                }
                point.consume()
                if (!point.pressed) {
                    released = true
                    break
                }
                if (horizontal) {
                    val step = Offset(delta.x - previousX, 0f)
                    val consume: (Offset) -> Offset = {
                        Offset(state.dragPage(it.x / pageWidth) * pageWidth, 0f)
                    }
                    if (overscroll == null) consume(step)
                    else overscroll.applyToScroll(step, NestedScrollSource.UserInput, consume)
                    previousX = delta.x
                } else {
                    val height = startHeight - (delta.y - slop)
                    state.dragLevel(height / if (height >= 0f) upTravel else downTravel)
                }
            }
        } finally {
            if (interrupted && !claimed) state.resumeLevel()
            if (claimed) {
                val velocity = tracker.calculateVelocity()
                if (horizontal) {
                    val edge = (state.tab == 0 && velocity.x > 0f) || (state.tab == 2 && velocity.x < 0f)
                    val fling = if (released) Velocity(velocity.x, 0f) else Velocity.Zero
                    if (overscroll != null) scope.launch {
                        overscroll.applyToFling(fling) { if (edge) Velocity.Zero else it }
                    }
                    state.finishPage(scope, velocity.x / pageWidth, !released)
                } else {
                    val travel = if ((state.vertical ?: 0f) < 0f) downTravel else upTravel
                    // A taller display should not require a longer flick.
                    state.finishLevel(-velocity.y / travel, !released, minOf(.28f, 80.dp.toPx() / travel))
                }
            }
        }
    }
}

internal val PageGap = 20.dp
internal const val InspectHoldMillis = 200L
