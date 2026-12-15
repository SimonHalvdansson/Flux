package io.github.simonhalvdansson.flux

import android.content.Context
import android.opengl.GLES30.*
import android.opengl.GLUtils
import android.util.Log
import androidx.compose.ui.geometry.Offset
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.InflaterInputStream
import kotlin.math.*

/**
 * Fixed architectural camera, projected Cycles illumination, depth-tested geometry. The phone draws
 * the terrain, villa, flexible canopy and wind farm. No video decoder.
 */
internal class HillsideScene(
    private val context: Context,
    private val place: Scene,
    private val wide: Boolean,
) {
    // Physical extent of the two baked projections in camera space, in metres.
    private val span = if (!wide) 21.009f else if (place.isCity) 42.24f else 34.56f
    private val rise = if (wide) 30.72f else 44.7f

    private fun bytes(n: Int) = ByteBuffer.allocateDirect(n).order(ByteOrder.LITTLE_ENDIAN)

    private fun asset(name: String, compressed: Boolean = false): ByteBuffer =
        context.assets.open(place.folderPath(wide) + name).use {
            val data = if (compressed) InflaterInputStream(it).use { stream -> stream.readBytes() } else it.readBytes()
            bytes(data.size).apply {
                put(data)
                rewind()
            }
        }

    private fun program(vertex: String, fragment: String): Int {
        fun compile(type: Int, source: String): Int {
            val shader = glCreateShader(type)
            glShaderSource(
                shader,
                "#version 300 es\nprecision highp float;\nprecision highp int;\n$source",
            )
            glCompileShader(shader)
            val status = IntArray(1)
            glGetShaderiv(shader, GL_COMPILE_STATUS, status, 0)
            check(status[0] != 0) { glGetShaderInfoLog(shader) }
            return shader
        }
        val id = glCreateProgram()
        for (shader in
            intArrayOf(compile(GL_VERTEX_SHADER, vertex), compile(GL_FRAGMENT_SHADER, fragment))) {
            glAttachShader(id, shader)
            glDeleteShader(shader)
        }
        glLinkProgram(id)
        val status = IntArray(1)
        glGetProgramiv(id, GL_LINK_STATUS, status, 0)
        check(status[0] != 0) { glGetProgramInfoLog(id) }
        return id
    }

    private class Mesh(vertices: ByteBuffer, indices: ByteBuffer, type: Int = GL_SHORT) {
        val count = indices.remaining() / 2
        private val array = IntArray(1)

        init {
            glGenVertexArrays(1, array, 0)
            glBindVertexArray(array[0])
            val buffers = IntArray(2)
            glGenBuffers(2, buffers, 0)
            glBindBuffer(GL_ARRAY_BUFFER, buffers[0])
            glBufferData(GL_ARRAY_BUFFER, vertices.remaining(), vertices, GL_STATIC_DRAW)
            glEnableVertexAttribArray(0)
            glVertexAttribPointer(0, 4, type, false, 0, 0)
            glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffers[1])
            glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.remaining(), indices, GL_STATIC_DRAW)
            glBindVertexArray(0)
        }

        fun draw(instances: Int = 1) {
            glBindVertexArray(array[0])
            glDrawElementsInstanced(GL_TRIANGLES, count, GL_UNSIGNED_SHORT, 0, instances)
        }

        fun setHubs(hubs: FloatArray) {
            val data = ByteBuffer.allocateDirect(hubs.size * 4).order(ByteOrder.nativeOrder())
            data.asFloatBuffer().put(hubs)
            val buffer = IntArray(1)
            glGenBuffers(1, buffer, 0)
            glBindVertexArray(array[0])
            glBindBuffer(GL_ARRAY_BUFFER, buffer[0])
            glBufferData(GL_ARRAY_BUFFER, data.remaining(), data, GL_STATIC_DRAW)
            glEnableVertexAttribArray(1)
            glVertexAttribPointer(1, 4, GL_FLOAT, false, 0, 0)
            glVertexAttribDivisor(1, 1)
            glBindVertexArray(0)
        }
    }

    // Every mesh, including the full canopy grid, fits in unsigned 16-bit indices.
    private fun ByteBuffer.index(i: Int): ByteBuffer = putShort(i.toShort())

    private val villa =
        asset("villa.mesh").let { data ->
            check(data.int == 0x32584c46)
            val vertexBytes = data.int * 8
            val indexBytes = data.int * 2
            val offset = data.position()
            check(data.remaining() == vertexBytes + indexBytes)
            val vertices = data.slice().apply { limit(vertexBytes) }
            data.position(offset + vertexBytes)
            Mesh(vertices, data.slice())
        }

    private val canopy =
        if (!place.hasForeground) null
        else asset("canopy.mesh").let { depth ->
            val nx = depth.short.toInt()
            val ny = depth.short.toInt()
            // The cape has low ground cover only. Sample its displacement grid at
            // half resolution in each direction while preserving the full leaf texture.
            val step = if (place == Scene.WIND) 2 else 1
            val columns = nx / step + 1
            val vertices = bytes(columns * (ny / step + 1) * 8)
            val indices = bytes(nx * ny * 12 / (step * step))
            for (y in 0..ny step step) for (x in 0..nx step step) {
                val z = depth.get(4 + y * (nx + 1) + x) * 250
                vertices.putShort(((x.toFloat() / nx - .5f) * span * 1000f).roundToInt().toShort())
                vertices.putShort(((.5f - y.toFloat() / ny) * rise * 1000f).roundToInt().toShort())
                vertices.putShort(z.toShort()).putShort(5)
                // The packer marks transparent cells outside the motion envelope with -32 m.
                if (x == nx || y == ny || z == -32000) continue
                val i = y / step * columns + x / step
                val j = i + columns
                indices.index(i).index(j).index(i + 1).index(i + 1).index(j).index(j + 1)
            }
            Mesh(vertices.apply { flip() }, indices.apply { flip() })
        }

    // Towers and nacelles are static in all three scenes. Instance three
    // blades per hub with an edge pair at each twisted airfoil section.
    private fun turbine(): Mesh {
        val segments = 32
        val vertices = bytes(6 * (segments + 1) * 16)
        val indices = bytes(18 * segments * 2)
        for (blade in 0..2) {
            val angle = blade * PI.toFloat() * 2 / 3
            val x = cos(angle)
            val y = sin(angle)
            for (i in 0..segments) {
                val t = i.toFloat() / segments
                val j = vertices.position() / 16
                vertices.putFloat(x).putFloat(y).putFloat(t).putFloat(-1f)
                vertices.putFloat(x).putFloat(y).putFloat(t).putFloat(1f)
                if (i < segments) {
                    indices.index(j).index(j + 1).index(j + 2)
                    indices.index(j + 1).index(j + 3).index(j + 2)
                }
            }
        }
        return Mesh(vertices.apply { flip() }, indices.apply { flip() }, GL_FLOAT)
    }

    private val landscape = program(HILL_VERTEX, HILL_FRAGMENT)
    private val crop = glGetUniformLocation(landscape, "crop")
    private val motion = glGetUniformLocation(landscape, "motion")
    private val sun = glGetUniformLocation(landscape, "sun")
    private val pass = glGetUniformLocation(landscape, "passId")
    private inner class Turbines {
        val rotor = turbine()
        val windFarm = program(ROTOR_VERTEX, ROTOR_FRAGMENT)
        val framing = glGetUniformLocation(windFarm, "crop")
        val turn = glGetUniformLocation(windFarm, "turn")
        val lightMix = glGetUniformLocation(windFarm, "weights[0]")
        val pixel = glGetUniformLocation(windFarm, "pixel")
        val count: Int

        init {
            val hubs = place.turbineHubs(context, wide)
            rotor.setHubs(hubs)
            count = hubs.size / 4
            glUseProgram(windFarm)
            glUniform1i(glGetUniformLocation(windFarm, "offshore"), if (place == Scene.OFFSHORE) 1 else 0)
            glUniform1f(glGetUniformLocation(windFarm, "spinner"), place.spinnerRadius)
        }
    }

    private val turbines = if (place.hasTurbines) Turbines() else null
    private val textures = mutableMapOf<Exposure, IntArray>()
    private val weightsUniform = glGetUniformLocation(landscape, "weights[0]")
    private val weights = FloatArray(5)
    private val startWeights = FloatArray(5)
    private val targetWeights = FloatArray(5)
    private var previous: HillsideLight? = null
    private var transitionStart = 0f
    private var west = 0f
    private var startWest = 0f

    init {
        glUseProgram(landscape)
        glUniform2f(glGetUniformLocation(landscape, "extent"), span, rise)
        glUniform1i(glGetUniformLocation(landscape, "beacon"), if (place == Scene.BEACON) 1 else 0)
        if (place == Scene.CSP) {
            // Projected receiver centre and tower scale from scene_csp.py.
            val receiver = glGetUniformLocation(landscape, "receiver")
            if (wide) glUniform2f(receiver, 5.93f, .84f) else glUniform2f(receiver, 6.655f, 1f)
        }
        // Camera-space distances in metres. Foreground motion fades in above each outlet.
        fun plume(dx: Float, dy: Float, rise: Float, rim: Float, secondRim: Float = rim) {
            glUniform3f(glGetUniformLocation(landscape, "flow"), dx, dy, rise)
            glUniform2f(glGetUniformLocation(landscape, "vent"), rim, secondRim)
        }
        when (place) {
            Scene.GEOTHERMAL -> plume(.39f, .48f, 7.6f, 1.92f)
            Scene.COAL -> plume(-.59f, .24f, 1.92f, if (wide) 7.74f else 8.53f)
            Scene.NUCLEAR -> plume(-.4f, .34f, 3.1f, 3f, 4.55f)
            else -> Unit
        }
        glUniform1i(glGetUniformLocation(landscape, "cityView"), if (place.isCity) 1 else 0)
        glUniform1i(glGetUniformLocation(landscape, "first"), 0)
        glUniform1i(glGetUniformLocation(landscape, "second"), 1)
        // Texture unit 2 holds the motion mask.
        glUniform1i(glGetUniformLocation(landscape, "third"), 3)
        glUniform1i(glGetUniformLocation(landscape, "fourth"), 4)
        glUniform1i(glGetUniformLocation(landscape, "fifth"), 5)
        glUniform1i(glGetUniformLocation(landscape, "hasShore"), if (place.hasWater) 1 else 0)
        place.motionMask?.let { filename ->
            val name = IntArray(1)
            glGenTextures(1, name, 0)
            glActiveTexture(GL_TEXTURE2)
            glBindTexture(GL_TEXTURE_2D, name[0])
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
            val mask = asset(filename, compressed = true)
            // The red channel identifies water. Cities also have a wind response in green.
            check(mask.remaining() == 480 * 1024 * if (place.isCity) 2 else 1)
            val format = if (place.isCity) GL_RG else GL_RED
            val storage = if (place.isCity) GL_RG8 else GL_R8
            glTexImage2D(GL_TEXTURE_2D, 0, storage, 480, 1024, 0, format, GL_UNSIGNED_BYTE, mask)
            glUniform1i(glGetUniformLocation(landscape, "motionMap"), 2)
            glActiveTexture(GL_TEXTURE0)
        }
        glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA)
        Log.d(
            "Hillside",
            "${glGetString(GL_RENDERER)} · ${villa.count / 3} villa triangles · ${(canopy?.count ?: 0) / 3} foliage triangles",
        )
    }

    private fun upload(exposure: Exposure): IntArray {
        val names = IntArray(if (canopy == null) 1 else 2)
        glGenTextures(names.size, names, 0)
        for (i in names.indices) {
            val bitmap = place.texture(context, exposure, i == 1, wide = wide)
            glBindTexture(GL_TEXTURE_2D, names[i])
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
            GLUtils.texImage2D(GL_TEXTURE_2D, 0, bitmap, 0)
            bitmap.recycle()
        }
        return names
    }

    private fun bind(layer: Int) {
        for ((exposure, ids) in textures) {
            val index = exposure.ordinal
            glActiveTexture(GL_TEXTURE0 + if (index < 2) index else index + 1)
            glBindTexture(GL_TEXTURE_2D, ids[layer])
        }
    }

    // Interpolate from the currently displayed mix so an interrupted change never snaps.
    // Only the active bakes survive the transition. All of this runs on the EGL thread.
    fun draw(
        light: HillsideLight,
        seconds: Float,
        pan: Float,
        tilt: Offset,
        bias: Float,
        aspect: Float,
        w: Int,
        h: Int,
    ) {
        if (previous != light) {
            weights.copyInto(startWeights)
            targetWeights.fill(0f)
            targetWeights[light.from.ordinal] += 1f - light.blend
            targetWeights[light.to.ordinal] += light.blend
            for (exposure in Exposure.entries) {
                if (targetWeights[exposure.ordinal] > 0f)
                    textures.getOrPut(exposure) { upload(exposure) }
            }
            startWest = west
            transitionStart =
                if (previous == null || !android.animation.ValueAnimator.areAnimatorsEnabled())
                    seconds - 1f
                else seconds
            previous = light
        }
        val t = ((seconds - transitionStart) / .58f).coerceIn(0f, 1f)
        val blend = t * t * (3 - 2 * t)
        west = startWest + (light.west - startWest) * blend
        var darkness = 0f
        for (exposure in Exposure.entries) {
            val i = exposure.ordinal
            weights[i] = startWeights[i] + (targetWeights[i] - startWeights[i]) * blend
            darkness += weights[i] * exposure.darkness
            if (t == 1f && targetWeights[i] == 0f)
                textures.remove(exposure)?.let { glDeleteTextures(it.size, it, 0) }
        }
        val x = (21.009f / span) * maxOf(1f, span / rise / aspect)
        val y = (44.7f / rise) * maxOf(1f, aspect * rise / span)
        val shift = bias * (y * rise / 44.7f - 1f)
        val angle = pan * .0015f + tilt.x * .0048f
        glViewport(0, 0, w, h)
        glClear(GL_DEPTH_BUFFER_BIT)
        glUseProgram(landscape)
        glUniform3f(crop, x, y, shift)
        glUniform3f(motion, seconds, angle, tilt.y * .0038f)
        glUniform3f(sun, 0f, darkness, west)
        glUniform1fv(weightsUniform, 5, weights, 0)
        bind(0)
        glBindVertexArray(0)
        glUniform1i(pass, 0)
        glDrawArrays(GL_TRIANGLES, 0, 3)
        glEnable(GL_DEPTH_TEST)
        glUniform1i(pass, 1)
        villa.draw()
        glDisable(GL_DEPTH_TEST)
        if (canopy != null) {
            glEnable(GL_BLEND)
            glUniform1i(pass, 2)
            bind(1)
            canopy.draw()
            glDisable(GL_BLEND)
        }
        turbines?.run {
            glEnable(GL_DEPTH_TEST)
            glUseProgram(windFarm)
            glUniform3f(framing, x, y, shift)
            glUniform1fv(lightMix, 5, weights, 0)
            glUniform3f(turn, seconds, angle, tilt.y * .0038f)
            glUniform1f(pixel, 21.009f / (x * w))
            glEnable(GL_BLEND)
            rotor.draw(count)
            glDisable(GL_BLEND)
            glDisable(GL_DEPTH_TEST)
        }
        val error = glGetError()
        check(error == GL_NO_ERROR) { "GL error $error" }
    }
}
