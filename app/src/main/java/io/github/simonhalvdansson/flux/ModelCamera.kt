package io.github.simonhalvdansson.flux

import androidx.compose.ui.geometry.Offset
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.DataInputStream
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.InflaterInputStream
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.sin

/** Some landscapes have different props, terrain or viewpoints on wide screens.
 * All other scenes reuse the same world-space geometry and surface textures. */
internal fun Scene.modelPath(wide: Boolean): String {
    val separate = when (this) {
        Scene.WIND, Scene.OIL, Scene.COAL, Scene.GAS,
        Scene.BIOGAS, Scene.SOLAR, Scene.CSP, Scene.GEOTHERMAL -> true
        else -> false
    }
    return folderPath(wide && separate) + "live/"
}

/** The reference eye is the first tab. Orbit its subject with a short dolly
 * away from it. The longer lenses need less angular travel to keep the same
 * miniature in view. Frame gestures adjust the crop independently. */
internal class ModelCamera(val reference: SceneCamera, private val pivot: Float) {
    val eye = FloatArray(3)
    val axes = FloatArray(4)
    val crop = FloatArray(4)
    private val pitch = atan2(reference.sine, reference.cosine)
    val near = .16f * pivot

    fun move(pan: Float, tilt: Offset, frame: SceneCrop, aspect: Float) = with(reference) {
        val step = 1f + pan.coerceIn(-1f, 1f)
        val yaw = minOf(.033f, 4.25f / focal) * step - minOf(.019f, 2.55f / focal) * tilt.x
        val down = pitch + minOf(.013f, 1.8f / focal) * step - .0135f * tilt.y
        val distance = pivot * (1f + .009f * step)
        axes[0] = cos(yaw)
        axes[1] = sin(yaw)
        axes[2] = cos(down)
        axes[3] = sin(down)
        eye[0] = eyeX + distance * axes[1] * axes[2]
        eye[1] = eyeD + (pivot * cosine - distance * axes[0] * axes[2])
        eye[2] = eyeZ + (distance * axes[3] - pivot * sine)
        val sx = maxOf(1f, span / rise / aspect)
        val sy = maxOf(1f, aspect * rise / span)
        // Express the viewport zoom in clip space so every sample of
        // the multisampled buffer contributes to the visible crop.
        crop[0] = 2f * sx * frame.scale / span
        crop[1] = 2f * sy * frame.scale / rise
        crop[2] = -frame.bias.x * (sx - 1f) * frame.scale + 2f * frame.shift.x
        crop[3] = frame.bias.y * (sy - 1f) * frame.scale - 2f * frame.shift.y
    }

    /** Project the centre of an emissive detail. Keep its halo registered
     * as the camera passes above and to either side of it. */
    fun project(x: Float, d: Float, z: Float, out: FloatArray) {
        val forward = (d - eye[1]) * axes[0] - (x - eye[0]) * axes[1]
        val scale = reference.focal / (forward * axes[2] - (z - eye[2]) * axes[3])
        out[0] = ((x - eye[0]) * axes[0] + (d - eye[1]) * axes[1]) * scale
        out[1] = (forward * axes[3] + (z - eye[2]) * axes[2]) * scale
        out[2] = scale
    }
}

private const val DELTA_BLOCK = 8192

/** Both formats store six delta-coded vertex attributes, triangle indices
 * and one shared coverage texture. Decode directly into the upload buffer. */
internal class ModelData(input: InputStream) {
    private val header = ByteBuffer.allocate(100).order(ByteOrder.LITTLE_ENDIAN).also {
        DataInputStream(input).readFully(it.array())
    }
    private val narrow = when (header.int) {
        0x334d4c46 -> false // FLM3
        0x344d4c46 -> true  // FLM4
        else -> error("Unsupported scene model")
    }
    val solidCount = header.int
    val count = header.int
    val vertices = header.int
    val width = header.int
    val height = header.int
    val alphaTop = header.int
    val origin = FloatArray(3) { header.float }
    val size = FloatArray(3) { header.float }
    val pivot = header.float
    val route = FloatArray(10) { header.float }
    val portraitCount = header.int
    val vertexBytes = vertices * 12
    val indexBytes = count * 4
    val alphaOffset = vertexBytes + indexBytes
    val buffer: ByteBuffer

    init {
        check(count in 3..1_200_000 && solidCount in 3..count)
        check(portraitCount in 3..solidCount && portraitCount % 3 == 0)
        check(count % 3 == 0 && solidCount % 3 == 0 && vertices in 3..count)
        check(width == 2048 && height in 1..3584 && alphaTop in 0..height)
        check(pivot.isFinite() && pivot > 0 && origin.all { it.isFinite() })
        check(size.all { it.isFinite() && it > 0 } && route.all { it.isFinite() })
        check(route[9] == 0f || (route[9] > 0f && route[6] != route[0]))
        buffer = ByteBuffer.allocateDirect(alphaOffset + width * (height - alphaTop))
            .order(ByteOrder.LITTLE_ENDIAN)
        DataInputStream(InflaterInputStream(input.buffered(32768))).use { stream ->
            val chunk = ByteBuffer.allocate(32768).order(ByteOrder.LITTLE_ENDIAN)
            val words = chunk.asShortBuffer()
            val ints = chunk.asIntBuffer()
            val codes = if (narrow) ByteArray(DELTA_BLOCK + 2) else null
            // De-interleave on disk to give the compressor long, coherent
            // runs. Interleave for a single cache-friendly GPU vertex fetch.
            val packed = buffer.asShortBuffer()
            for (lane in 0..5) {
                stream.deltas(vertices, 2, chunk.array(), codes, { words.get(it).toInt() }) { i, value ->
                    packed.put(i * 6 + lane, value.toShort())
                }
            }
            buffer.position(vertexBytes)
            val indices = buffer.asIntBuffer()
            stream.deltas(count, 4, chunk.array(), codes, { ints.get(it) }) { _, index ->
                check(index in 0 until vertices) { "Invalid model index" }
                indices.put(index)
            }
            buffer.position(alphaOffset)
            while (buffer.hasRemaining()) {
                val n = minOf(buffer.remaining(), chunk.capacity())
                stream.readFully(chunk.array(), 0, n)
                buffer.put(chunk.array(), 0, n)
            }
            check(stream.read() == -1) { "Trailing model data" }
        }
        buffer.rewind()
    }
}

/** FLM4 puts the common small steps first. Each -128 consumes one original
 * little-endian word. The running sum continues through block boundaries. */
private inline fun DataInputStream.deltas(
    count: Int,
    width: Int,
    words: ByteArray,
    codes: ByteArray?,
    word: (Int) -> Int,
    put: (Int, Int) -> Unit,
) {
    var offset = 0
    var value = 0
    while (offset < count) {
        if (codes == null) {
            val n = minOf(words.size / width, count - offset)
            readFully(words, 0, n * width)
            for (i in 0 until n) {
                value += word(i)
                put(offset + i, value)
            }
            offset += n
        } else {
            val n = minOf(DELTA_BLOCK, count - offset)
            readFully(codes, 0, n + 2)
            val wide = (codes[0].toInt() and 255) or ((codes[1].toInt() and 255) shl 8)
            check(wide <= n) { "Invalid model block length" }
            readFully(words, 0, wide * width)
            var next = 0
            for (i in 0 until n) {
                val delta = codes[i + 2]
                value += if (delta == Byte.MIN_VALUE) {
                    check(next < wide) { "Missing wide delta" }
                    word(next++)
                } else delta.toInt()
                put(offset + i, value)
            }
            check(next == wide) { "Unused wide delta" }
            offset += n
        }
    }
}

/** Actor translation in the same physical coordinate system as the bridge
 * and the sea. The normal depth test handles passing behind the railings. */
internal class ModelRoute(private val path: FloatArray) {
    private val start = (path[3] - path[0]) / (path[6] - path[0])
    val offset = FloatArray(3)

    fun move(seconds: Float) {
        val phase = (seconds / path[9]) % 1f
        val t = (start + phase) % 1f
        for (i in 0..2) {
            offset[i] = path[i] + (path[6 + i] - path[i]) * t - path[3 + i]
        }
    }
}
