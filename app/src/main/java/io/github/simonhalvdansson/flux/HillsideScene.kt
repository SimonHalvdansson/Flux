package io.github.simonhalvdansson.flux

import android.content.Context
import android.opengl.GLES30.*
import android.opengl.GLUtils
import android.util.Log
import androidx.compose.ui.geometry.Offset
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.nio.ByteBuffer
import java.nio.ByteOrder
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
    private val span = if (wide) 34.56f else 21.009f
    private val rise = if (wide) 30.72f else 44.7f

    private fun bytes(n: Int) = ByteBuffer.allocateDirect(n).order(ByteOrder.LITTLE_ENDIAN)

    private fun asset(name: String): ByteBuffer =
        context.assets.open(place.folderPath(wide) + name).use {
            val data = it.readBytes()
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
        val count = indices.remaining() / 4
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
            glDrawElementsInstanced(GL_TRIANGLES, count, GL_UNSIGNED_INT, 0, instances)
        }
    }

    private val villa =
        asset("villa.mesh").let { data ->
            check(data.int == 0x31584c46)
            val vertexBytes = data.int * 8
            val indexBytes = data.int * 4
            val offset = data.position()
            check(data.remaining() == vertexBytes + indexBytes)
            val vertices = data.slice().apply { limit(vertexBytes) }
            data.position(offset + vertexBytes)
            Mesh(vertices, data.slice())
        }

    private val canopy =
        asset("canopy.mesh").let { depth ->
            val nx = depth.short.toInt()
            val ny = depth.short.toInt()
            // The cape has low ground cover only. Sample its displacement grid at
            // half resolution in each direction while preserving the full leaf texture.
            val step = if (place == Scene.WIND) 2 else 1
            val columns = nx / step + 1
            val vertices = bytes(columns * (ny / step + 1) * 8)
            val indices = bytes(nx * ny * 24 / (step * step))
            for (y in 0..ny step step) for (x in 0..nx step step) {
                val z = depth.get(4 + y * (nx + 1) + x) * 250
                vertices.putShort(((x.toFloat() / nx - .5f) * span * 1000f).roundToInt().toShort())
                vertices.putShort(((.5f - y.toFloat() / ny) * rise * 1000f).roundToInt().toShort())
                vertices.putShort(z.toShort()).putShort(5)
                if (x == nx || y == ny || (!wide && y < .22f * ny - step)) continue
                val i = y / step * columns + x / step
                val j = i + columns
                indices.putInt(i).putInt(j).putInt(i + 1).putInt(i + 1).putInt(j).putInt(j + 1)
            }
            Mesh(vertices.apply { flip() }, indices.apply { flip() })
        }

    // One model instanced on the far ridge. A tapered tower, circular nacelle
    // and rotor with a wider root chord, twisted through to a fine tip.
    private fun turbine(): Mesh {
        val coast = place == Scene.WIND
        val vertices = bytes((if (coast) 1400 else 1024) * 16)
        val indices = bytes((if (coast) 7200 else 2048) * 4)
        fun vertex(x: Float, y: Float, z: Float, part: Float) {
            vertices.putFloat(x).putFloat(y).putFloat(z).putFloat(part)
        }
        fun quad(i: Int) {
            indices.putInt(i).putInt(i + 1).putInt(i + 2).putInt(i + 1).putInt(i + 3).putInt(i + 2)
        }
        if (coast) {
            // Towers and nacelles are in the Cycles pass. Sweep a twisted airfoil
            // along each moving blade. Its chord and thickness taper independently.
            val segments = 32
            val sides = 12
            for (blade in 0..2) {
                val a = blade * PI.toFloat() * 2 / 3
                for (i in 0..segments) {
                    val t = i.toFloat() / segments
                    val chord = min(.015f + .148f * t, .049f * (1f - t) + .004f)
                    val twist = .60f * (1f - t).pow(2) + .045f
                    val base = vertices.position() / 16
                    for (j in 0 until sides) {
                        val theta = j * 2f * PI.toFloat() / sides
                        val u = chord * cos(theta)
                        val v = chord * sin(theta) * (.13f + .71f * (1f - t).pow(10))
                        val x = u * cos(twist) - v * sin(twist) + .046f * t * t
                        val z = u * sin(twist) + v * cos(twist) + .045f * t * t + .01f
                        vertex(cos(a) * x - sin(a) * t, sin(a) * x + cos(a) * t, z, t)
                        if (i < segments) {
                            val p = base + j
                            val q = base + (j + 1) % sides
                            indices.putInt(p).putInt(q).putInt(p + sides)
                            indices.putInt(q).putInt(q + sides).putInt(p + sides)
                        }
                    }
                }
            }
            return Mesh(vertices.apply { flip() }, indices.apply { flip() }, GL_FLOAT)
        }
        for (i in 0..16) {
            val a = i * PI.toFloat() / 8f
            val x = cos(a)
            val z = sin(a)
            vertex(.04f * x, -1.53f, .04f * z, 0f)
            vertex(.021f * x, 0f, .021f * z, 0f)
            if (i < 16) quad(2 * i)
        }
        for (i in 0..16) {
            val a = i * PI.toFloat() / 8f
            val x = cos(a)
            val y = sin(a)
            val index = vertices.position() / 16
            vertex(.046f * x, .046f * y, -.12f, 0f)
            vertex(.046f * x, .046f * y, .08f, 0f)
            vertex(0f, 0f, .13f, 0f)
            if (i < 16) {
                indices.putInt(index).putInt(index + 1).putInt(index + 3)
                indices.putInt(index + 3).putInt(index + 4).putInt(index + 1)
                indices.putInt(index + 1).putInt(index + 4).putInt(index + 2)
            }
        }
        for (blade in 0..2) {
            val a = blade * PI.toFloat() * 2 / 3
            for (i in 0..12) {
                val t = i / 12f
                val chord = if (i < 2) .018f + .013f * i else .047f - .036f * t
                val index = vertices.position() / 16
                for (side in intArrayOf(-1, 1)) {
                    val x = side * chord + .033f * t * t
                    vertex(
                        cos(a) * x - sin(a) * t,
                        sin(a) * x + cos(a) * t,
                        .083f + side * chord * (.55f - .49f * t) + .04f * t * t,
                        1f,
                    )
                }
                if (i < 12) quad(index)
            }
        }
        return Mesh(vertices.apply { flip() }, indices.apply { flip() }, GL_FLOAT)
    }

    private val rotor = turbine()
    private val landscape = program(HILL_VERTEX, HILL_FRAGMENT)
    private val windFarm = program(ROTOR_VERTEX, ROTOR_FRAGMENT)
    private val crop = glGetUniformLocation(landscape, "crop")
    private val motion = glGetUniformLocation(landscape, "motion")
    private val sun = glGetUniformLocation(landscape, "sun")
    private val pass = glGetUniformLocation(landscape, "passId")
    private val framing = glGetUniformLocation(windFarm, "crop")
    private val turn = glGetUniformLocation(windFarm, "turn")
    private val sky = glGetUniformLocation(windFarm, "sky")
    private val textures = mutableMapOf<Exposure, IntArray>()
    private val weightsUniform = glGetUniformLocation(landscape, "weights[0]")
    private val weights = FloatArray(5)
    private val startWeights = FloatArray(5)
    private val targetWeights = FloatArray(5)
    private var previous: HillsideLight? = null
    private var transitionStart = 0f
    private var west = 0f
    private var startWest = 0f
    private var elevation = 0f
    private var startElevation = 0f

    init {
        glUseProgram(windFarm)
        glUniform1i(glGetUniformLocation(windFarm, "meadow"), if (place == Scene.WIND) 1 else 0)
        if (place == Scene.WIND) {
            val hubs =
                context.assets
                    .open(place.folderPath() + "turbines.csv")
                    .bufferedReader()
                    .useLines { rows ->
                        rows
                            .filter { it.isNotBlank() }
                            .flatMap { it.split(',') }
                            .map { it.toFloat() }
                            .toList()
                            .toFloatArray()
                    }
            check(hubs.size == 12)
            glUniform4fv(glGetUniformLocation(windFarm, "hubs[0]"), 3, hubs, 0)
        }
        glUseProgram(landscape)
        glUniform2f(glGetUniformLocation(landscape, "extent"), span, rise)
        glUniform1i(glGetUniformLocation(landscape, "beacon"), if (place == Scene.BEACON) 1 else 0)
        glUniform1i(glGetUniformLocation(landscape, "first"), 0)
        glUniform1i(glGetUniformLocation(landscape, "second"), 1)
        // Texture unit 2 is the water mask.
        glUniform1i(glGetUniformLocation(landscape, "third"), 3)
        glUniform1i(glGetUniformLocation(landscape, "fourth"), 4)
        glUniform1i(glGetUniformLocation(landscape, "fifth"), 5)
        val shore = place == Scene.HYDRO || place == Scene.BEACON || place == Scene.WIND
        glUniform1i(glGetUniformLocation(landscape, "hasShore"), if (shore) 1 else 0)
        if (shore) {
            val name = IntArray(1)
            glGenTextures(1, name, 0)
            glActiveTexture(GL_TEXTURE2)
            glBindTexture(GL_TEXTURE_2D, name[0])
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
            val coastline = asset("water.mask")
            check(coastline.remaining() == 480 * 1024)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, 480, 1024, 0, GL_RED, GL_UNSIGNED_BYTE, coastline)
            glUniform1i(glGetUniformLocation(landscape, "shore"), 2)
            glActiveTexture(GL_TEXTURE0)
        }
        glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA)
        Log.d(
            "Hillside",
            "${glGetString(GL_RENDERER)} · ${villa.count / 3} villa triangles · ${canopy.count / 3} foliage triangles",
        )
    }

    private fun upload(exposure: Exposure): IntArray {
        val names = IntArray(2)
        glGenTextures(2, names, 0)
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
            startElevation = elevation
            transitionStart =
                if (previous == null || !android.animation.ValueAnimator.areAnimatorsEnabled())
                    seconds - 1f
                else seconds
            previous = light
        }
        val t = ((seconds - transitionStart) / .58f).coerceIn(0f, 1f)
        val blend = t * t * (3 - 2 * t)
        west = startWest + (light.west - startWest) * blend
        elevation = startElevation + (light.elevation.toFloat() - startElevation) * blend
        var darkness = 0f
        for (exposure in Exposure.entries) {
            val i = exposure.ordinal
            weights[i] = startWeights[i] + (targetWeights[i] - startWeights[i]) * blend
            darkness += weights[i] * exposure.darkness
            if (t == 1f && targetWeights[i] == 0f)
                textures.remove(exposure)?.let { glDeleteTextures(2, it, 0) }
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
        glUseProgram(landscape)
        glEnable(GL_BLEND)
        glUniform1i(pass, 2)
        bind(1)
        canopy.draw()
        glDisable(GL_BLEND)
        if (place == Scene.WIND || place == Scene.ALPINE) {
            glEnable(GL_DEPTH_TEST)
            glUseProgram(windFarm)
            glUniform3f(framing, x, y, shift)
            glUniform3f(sky, darkness, west, (elevation / 14).coerceIn(0f, 1f))
            glUniform3f(turn, seconds, angle, tilt.y * .0038f)
            rotor.draw(if (place == Scene.WIND) 3 else 2)
            glDisable(GL_DEPTH_TEST)
        }
        val error = glGetError()
        check(error == GL_NO_ERROR) { "GL error $error" }
    }
}
