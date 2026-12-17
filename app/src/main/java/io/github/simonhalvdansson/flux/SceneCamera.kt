package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.DataInputStream
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.sin

// The near Old Town roofs meet the distant sky in one grid cell. Reduce
// eye travel there to keep triangles upright during a tilt and a tab switch.
internal val Scene.parallaxScale get() = if (this == Scene.EDINBURGH) .7f else 1f

/** The camera embedded in each FLX4 depth grid. Distances are in Blender metres. */
internal class SceneCamera private constructor(data: ByteBuffer) {
    init {
        data.order(ByteOrder.LITTLE_ENDIAN)
        check(data.int == 0x34584c46) { "Expected FLX4" }
    }

    val columns = data.short.toInt()
    val rows = data.short.toInt()
    val span = data.float
    val rise = data.float
    val focal = data.float
    val eyeX = data.float
    val eyeD = data.float
    val eyeZ = data.float
    val cosine = data.float
    val sine = data.float

    // All rays in the clear sky have the same depth and no material.
    // Retain the first and last full rows only, with every column intact.
    fun skyRowsToSkip(depths: ByteBuffer): Int {
        val start = depths.position()
        for (i in 0 until (columns + 1) * (rows + 1)) {
            if (depths.getShort(start + 2 * i).toInt() != 25_000) {
                return (i / (columns + 1) - 2).coerceAtLeast(0)
            }
        }
        return rows - 1
    }

    // Project a world point (right, forward, up) onto the same plane as the Cycles maps.
    fun scale(d: Float, z: Float) = focal / ((d - eyeD) * cosine - (z - eyeZ) * sine)

    fun x(x: Float, d: Float, z: Float) = (x - eyeX) * scale(d, z)

    fun y(d: Float, z: Float) = ((d - eyeD) * sine + (z - eyeZ) * cosine) * scale(d, z)

    companion object {
        const val TAB_X = .0015f
        const val TILT_X = .0048f
        const val TILT_Y = .0038f

        fun read(data: ByteBuffer) = SceneCamera(data)

        fun read(input: InputStream): SceneCamera {
            val header = ByteArray(40)
            DataInputStream(input).readFully(header)
            return read(ByteBuffer.wrap(header))
        }
    }
}

/** A moving cutout, with its contact point following a straight path in camera space. */
internal class SceneRoute(input: InputStream) {
    private val data = ByteBuffer.wrap(input.readBytes()).order(ByteOrder.LITTLE_ENDIAN)

    init {
        check(data.remaining() == 60 && data.int == 0x41584c46) { "Expected FLXA" }
    }

    private val from = FloatArray(3) { data.float }
    private val rest = FloatArray(3) { data.float }
    private val to = FloatArray(3) { data.float }
    val seconds = data.float
    private val start = (rest[0] - from[0]) / (to[0] - from[0])
    private val left = data.float
    private val top = data.float
    private val width = data.float
    private val height = data.float
    val bounds = FloatArray(4)

    // Use the same resting pose in the gallery, when animation is disabled, and at t=0.
    // Reuse the uniform storage so there are no per-frame allocations on the EGL thread.
    fun project(camera: SceneCamera, time: Float, boat: Boolean): Float {
        val phase = (time / seconds) % 1f
        val t = (start + phase) % 1f
        fun point(i: Int) = from[i] + (to[i] - from[i]) * t
        val depth = point(2)
        val scale = camera.focal / depth
        val size = rest[2] / depth
        val wave = phase * (2 * Math.PI).toFloat()
        val heave = if (boat) .035f * sin(wave * 11f) + .018f * sin(wave * 18f) else 0f
        bounds[0] = point(0) * scale + left * size
        bounds[1] = (point(1) + heave) * scale + top * size
        bounds[2] = width * size
        bounds[3] = height * size
        return depth
    }
}
