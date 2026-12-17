package io.github.simonhalvdansson.flux

import androidx.compose.ui.geometry.Offset
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import kotlin.math.abs

/** Unzoomed image margins in fractions of the screen after ContentScale.Crop. */
internal class SceneViewport(val scene: Scene, val wide: Boolean, aspect: Float) {
    private val sourceAspect = when {
        !wide -> 21.009f / 44.7f
        scene.isCity -> 42.24f / 30.72f
        else -> 34.56f / 30.72f
    }
    val marginX = (sourceAspect / aspect - 1f).coerceAtLeast(0f) * .5f
    val marginY = (aspect / sourceAspect - 1f).coerceAtLeast(0f) * .5f
    // Keep a portrait landmark between the price and chart on shorter screens.
    val anchorY = if (wide) scene.landscapeBias else .14f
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
    fun scale(wide: Boolean) = 1f + lens * if (wide) .12f else .18f

    private fun automaticY(scene: Scene, wide: Boolean) =
        if (wide) 0f else .09f * scene.portraitBias * minOf(lens, 1f)

    private fun shift(value: Float, wide: Boolean, motion: Float): Float {
        val margin = (scale(wide) - 1f) / 2f
        val center = value.coerceIn(-margin, margin)
        // The widest view already reaches the boundaries. Leave parallax in
        // the depth shader, and only pan the full frame where space remains.
        return center + (margin - abs(center)) * motion.coerceIn(-1f, 1f)
    }

    fun x(wide: Boolean, motion: Float = 0f) =
        shift(if (wide) landscapeX else portraitX, wide, motion)

    fun y(scene: Scene, wide: Boolean, motion: Float = 0f) =
        shift(if (wide) landscapeY else automaticY(scene, wide) + portraitY, wide, motion)

    // Use the outer layer for the zoom margin first. Any drag beyond it
    // moves the crop within the source image, even on the widest lens.
    fun horizontalBias(view: SceneViewport): Float {
        if (view.marginX == 0f) return 0f
        val requested = if (view.wide) landscapeX else portraitX
        return ((x(view.wide) - requested) / (view.marginX * scale(view.wide))).coerceIn(-1f, 1f)
    }

    fun verticalBias(view: SceneViewport): Float {
        if (view.marginY == 0f) return 0f
        val requested = if (view.wide) landscapeY else automaticY(view.scene, false) + portraitY
        val extra = requested - y(view.scene, view.wide)
        return (-view.anchorY - extra / (view.marginY * scale(view.wide))).coerceIn(-1f, 1f)
    }

    // Combine the outer layer translation and the in-image crop in screen units.
    private fun center(view: SceneViewport): Offset {
        val zoom = scale(view.wide)
        return Offset(
            x(view.wide) - horizontalBias(view) * view.marginX * zoom,
            y(view.scene, view.wide) - verticalBias(view) * view.marginY * zoom,
        )
    }

    /** Move the eye slightly with a manual pan so nearer surfaces travel further.
     * Reserve the rest of the tested parallax range for the gravity sensor. */
    fun eye(view: SceneViewport, tilt: Offset): Offset {
        val pan = center(view)
        val neutral = automaticY(view.scene, view.wide) + view.anchorY * view.marginY * scale(view.wide)
        fun axis(drag: Float, sensor: Float): Float {
            val shift = (drag * 4f).coerceIn(-.65f, .65f)
            return shift + sensor * (1f - abs(shift))
        }
        // Screen Y grows downward. The GL camera's Y axis points up.
        return Offset(axis(pan.x, tilt.x), axis(neutral - pan.y, tilt.y))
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
        val step = if (wide) .12f else .18f
        val next = if (zoom == 1f) this
                   else copy(lens = ((scale(wide) * zoom - 1f) / step).coerceIn(0f, 2f))
        val ratio = next.scale(wide) / scale(wide)
        val scale = next.scale(wide)
        val margin = (scale - 1f) / 2f
        val mx = scale * view.marginX
        val my = scale * view.marginY
        val pan = center(view)
        val u = (ratio * pan.x + (1f - ratio) * pivotX + dx)
            .coerceIn(-margin - mx, margin + mx)
        val v = (ratio * pan.y + (1f - ratio) * pivotY + dy)
            .coerceIn(-margin - my, margin + my) - view.anchorY * my
        return if (wide) next.copy(landscapeX = u, landscapeY = v)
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
