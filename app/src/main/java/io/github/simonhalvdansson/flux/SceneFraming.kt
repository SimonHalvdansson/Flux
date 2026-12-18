package io.github.simonhalvdansson.flux

import androidx.compose.ui.geometry.Offset
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import kotlin.math.abs

/** Crop bias within the authored image and transform about the screen centre.
 * Translation is in screen fractions. Positive shifts move right and down. */
internal data class SceneCrop(
    val bias: Offset = Offset.Zero,
    val scale: Float = 1f,
    val shift: Offset = Offset.Zero,
)

/** Unzoomed image margins in fractions of the screen after ContentScale.Crop. */
internal class SceneViewport(val scene: Scene, val wide: Boolean, aspect: Float) {
    private val sourceAspect = when {
        !wide -> 21.009f / 44.7f
        scene.isCity -> 42.24f / 30.72f
        else -> 34.56f / 30.72f
    }
    val marginX = (sourceAspect / aspect - 1f).coerceAtLeast(0f) * .5f
    val marginY = (aspect / sourceAspect - 1f).coerceAtLeast(0f) * .5f
    // A 16:9 phone already crops almost 20% more vertically than the
    // reference portrait. Give back part of the standard zoom before the
    // chart hides e.g. a boat. Keep the full range for manual framing.
    private val standard = if (wide) 1.12f else maxOf(1.04f, 1.18f * (1f - 1.25f * marginY))
    private val close = if (wide) 1.24f else 1.36f
    val anchorY = if (wide) scene.landscapeBias else (aspect - 9f / 16f).coerceIn(0f, .14f)

    fun scale(lens: Float) = if (lens <= 1f) 1f + (standard - 1f) * lens
                            else standard + (close - standard) * (lens - 1f)

    fun lensAt(scale: Float) = when {
        scale <= 1f -> 0f
        scale <= standard -> (scale - 1f) / (standard - 1f)
        scale >= close -> 2f
        else -> 1f + (scale - standard) / (close - standard)
    }
}

/**
 * Lens position runs continuously from Wide (0) through Standard (1) to Close (2).
 * The orientations share a lens but keep separate adjustments in viewport fractions.
 */
internal data class SceneFraming(
    val lens: Float = 1f,
    val portraitX: Float = 0f,
    val portraitY: Float = 0f,
    val landscapeX: Float = 0f,
    val landscapeY: Float = 0f,
) {
    fun scale(view: SceneViewport) = view.scale(lens)

    // The wide lens has no overscan. Ease the landscape composition
    // in with the available zoom margin, retaining the full drag range.
    private fun automaticX(view: SceneViewport) =
        if (view.wide) view.scene.landscapeShift * minOf(lens, 1f) else 0f

    private fun requestedX(view: SceneViewport) =
        if (view.wide) automaticX(view) + landscapeX else portraitX

    private fun automaticY(scene: Scene, wide: Boolean) =
        if (wide) 0f else .09f * scene.portraitBias * minOf(lens, 1f)

    private fun shift(value: Float, view: SceneViewport, motion: Float): Float {
        val margin = (scale(view) - 1f) / 2f
        val center = value.coerceIn(-margin, margin)
        // The widest view already reaches the boundaries. Leave parallax in
        // the depth shader, and only pan the full frame where space remains.
        return center + (margin - abs(center)) * motion.coerceIn(-1f, 1f)
    }

    fun x(view: SceneViewport, motion: Float = 0f) =
        shift(requestedX(view), view, motion)

    fun y(view: SceneViewport, motion: Float = 0f) =
        shift(if (view.wide) landscapeY else automaticY(view.scene, false) + portraitY, view, motion)

    // Use the outer layer for the zoom margin first. Any drag beyond it
    // moves the crop within the source image, even on the widest lens.
    fun horizontalBias(view: SceneViewport): Float {
        if (view.marginX == 0f) return 0f
        return ((x(view) - requestedX(view)) / (view.marginX * scale(view))).coerceIn(-1f, 1f)
    }

    fun verticalBias(view: SceneViewport): Float {
        if (view.marginY == 0f) return 0f
        val requested = if (view.wide) landscapeY else automaticY(view.scene, false) + portraitY
        val extra = requested - y(view)
        return (-view.anchorY - extra / (view.marginY * scale(view))).coerceIn(-1f, 1f)
    }

    // Combine the outer layer translation and the in-image crop in screen units.
    private fun center(view: SceneViewport): Offset {
        val zoom = scale(view)
        return Offset(
            x(view) - horizontalBias(view) * view.marginX * zoom,
            y(view) - verticalBias(view) * view.marginY * zoom,
        )
    }

    /** Move the eye slightly with a manual pan so nearer surfaces travel further.
     * Reserve the rest of the tested parallax range for the gravity sensor. */
    fun eye(view: SceneViewport, tilt: Offset): Offset {
        val pan = center(view)
        val neutral = automaticY(view.scene, view.wide) + view.anchorY * view.marginY * scale(view)
        fun axis(drag: Float, sensor: Float): Float {
            val shift = (drag * 4f).coerceIn(-.65f, .65f)
            return shift + sensor * (1f - abs(shift))
        }
        // Screen Y grows downward. The GL camera's Y axis points up.
        return Offset(axis(pan.x - automaticX(view), tilt.x), axis(neutral - pan.y, tilt.y))
    }

    /** Full-frame transform shared with the preview. The model uses this
     * to project straight into the visible pixels of the EGL surface. */
    fun crop(
        view: SceneViewport,
        pan: Float,
        progress: Float,
        depth: Float = 0f,
        motion: Offset = Offset.Zero,
    ): SceneCrop {
        val step = 1f + pan.coerceIn(-1f, 1f)
        // The depth mesh needs a little more lateral travel. Ramp it in
        // with the reveal so switching renderers keeps the same still.
        val horizontal = -.21f * step + depth * (-.15f * step + motion.x * .08f)
        return SceneCrop(
            Offset(horizontalBias(view), verticalBias(view)),
            1f + (scale(view) - 1f) * progress,
            Offset(x(view, horizontal), y(view, depth * motion.y * .057f)) * progress,
        )
    }

    // Choosing a lens recentres the current view. Reset clears both views.
    fun preset(index: Int, wide: Boolean) =
        if (wide) copy(lens = index.toFloat(), landscapeX = 0f, landscapeY = 0f)
        else copy(lens = index.toFloat(), portraitX = 0f, portraitY = 0f)

    fun transform(
        view: SceneViewport, zoom: Float,
        pivotX: Float, pivotY: Float, dx: Float, dy: Float,
    ): SceneFraming {
        // Zoom around the fingers, including when the zoom limit is reached.
        val scene = view.scene
        val wide = view.wide
        val next = if (zoom == 1f) this else copy(lens = view.lensAt(scale(view) * zoom))
        val ratio = next.scale(view) / scale(view)
        val scale = next.scale(view)
        val margin = (scale - 1f) / 2f
        val mx = scale * view.marginX
        val my = scale * view.marginY
        val pan = center(view)
        val u = (ratio * pan.x + (1f - ratio) * pivotX + dx)
            .coerceIn(-margin - mx, margin + mx)
        val v = (ratio * pan.y + (1f - ratio) * pivotY + dy)
            .coerceIn(-margin - my, margin + my) - view.anchorY * my
        return if (wide) next.copy(landscapeX = u - next.automaticX(view), landscapeY = v)
        else next.copy(portraitX = u, portraitY = v - next.automaticY(scene, wide))
    }

    fun towards(other: SceneFraming, fraction: Float): SceneFraming {
        if (fraction <= 0f || this == other) return this
        if (fraction >= 1f) return other
        fun mix(a: Float, b: Float) = androidx.compose.ui.util.lerp(a, b, fraction)
        return SceneFraming(
            mix(lens, other.lens), mix(portraitX, other.portraitX), mix(portraitY, other.portraitY),
            mix(landscapeX, other.landscapeX), mix(landscapeY, other.landscapeY),
        )
    }

    fun encode() = listOf(lens, portraitX, portraitY, landscapeX, landscapeY).joinToString(",")

    companion object {
        val Standard = SceneFraming()

        fun decode(raw: String?): SceneFraming {
            val values = raw?.split(',')?.map { it.toFloatOrNull() ?: return Standard } ?: return Standard
            if (values.size != 5 || values.any { !it.isFinite() } || values[0] !in 0f..2f) return Standard
            return SceneFraming(values[0], values[1], values[2], values[3], values[4])
        }
    }
}
