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
 * Projected Cycles lighting over a first-hit perspective grid, with independently
 * animated foregrounds and instanced wind turbines. Runs on the EGL thread.
 */
internal class HillsideScene(
    private val context: Context,
    private val place: Scene,
    private val wide: Boolean,
) {
    private val camera: SceneCamera
    private val villa: Mesh
    init {
        val surface = asset("villa.mesh")
        camera = SceneCamera.read(surface)
        villa = grid(surface, camera.columns, camera.rows, skip = camera.skyRowsToSkip(surface))
    }
    private val span = camera.span
    private val rise = camera.rise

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

    // Each grid sample is a camera ray. FLX4 encodes its first hit at 2 cm
    // precision and reserves the high bit for reflective glass and solar cells.
    private fun grid(depth: ByteBuffer, nx: Int, ny: Int, step: Int = 1, skip: Int = 0): Mesh {
        check(depth.remaining() == (nx + 1) * (ny + 1) * 2)
        val offset = depth.position()
        val columns = nx / step + 1
        val rows = ny / step + 1 - skip
        val vertices = bytes(columns * rows * 8)
        val indices = bytes((columns - 1) * (rows - 1) * 12)
        for (y in 0..ny step step) for (x in 0..nx step step) {
            if (y in 1..skip) continue
            val code = depth.getShort(offset + 2 * (y * (nx + 1) + x)).toInt()
            val i = vertices.position() / 8
            vertices.putShort(x.toShort()).putShort(y.toShort())
            vertices.putShort((code and 0x7fff).toShort()).putShort((if (code < 0) 1 else 0).toShort())
            // The packer zeroes transparent cells outside the motion envelope.
            if (x == nx || y == ny || code == 0) continue
            val j = i + columns
            indices.index(i).index(j).index(i + 1).index(i + 1).index(j).index(j + 1)
        }
        return Mesh(vertices.apply { flip() }, indices.apply { flip() })
    }

    private var canopyColumns = 0
    private var canopyRows = 0
    private val canopy =
        if (!place.hasForeground) null
        else asset("canopy.mesh").let {
            canopyColumns = it.short.toInt()
            canopyRows = it.short.toInt()
            grid(it, canopyColumns, canopyRows, if (place == Scene.WIND) 2 else 1)
        }
    private val vehicle = if (place.hasVehicle) place.route(context, wide) else null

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
    private val divisions = glGetUniformLocation(landscape, "divisions")
    private val vehicleFrame = glGetUniformLocation(landscape, "vehicleFrame")
    private val vehicleDepth = glGetUniformLocation(landscape, "vehicleDepth")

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
            glUniform3f(glGetUniformLocation(windFarm, "eye"), camera.eyeX, camera.eyeZ, -camera.eyeD)
            glUniform2f(glGetUniformLocation(windFarm, "slope"), camera.cosine, camera.sine)
            glUniform1f(glGetUniformLocation(windFarm, "focal"), camera.focal)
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
        glUniform1f(glGetUniformLocation(landscape, "focal"), camera.focal)
        glUniform1i(glGetUniformLocation(landscape, "hydro"), if (place == Scene.HYDRO) 1 else 0)
        if (place == Scene.BEACON) {
            glUniform2f(glGetUniformLocation(landscape, "beacon"),
                camera.x(2.34f, .97f, 7.67f), camera.y(.97f, 7.67f))
        }
        if (place == Scene.CSP) {
            // Both orientations now look at the same physical receiver and marker.
            val center = camera.y(0f, 11.81f)
            val scale = (camera.y(0f, 13.518f) - center) / 1.684f
            glUniform2f(glGetUniformLocation(landscape, "receiver"), center, scale)
        }
        // Camera-space distances in metres. Foreground motion fades in above each outlet.
        fun plume(dx: Float, dy: Float, rise: Float, rim: Float, secondRim: Float = rim) {
            glUniform3f(glGetUniformLocation(landscape, "flow"), dx, dy, rise)
            glUniform2f(glGetUniformLocation(landscape, "vent"), rim, secondRim)
        }
        when (place) {
            Scene.GEOTHERMAL -> plume(.39f, .48f, 7.6f, camera.y(9.26f, 4.12f))
            Scene.COAL -> plume(-.84f, .36f, 1.92f * camera.scale(7.25f, 12.321f), camera.y(7.25f, 12.321f))
            Scene.NUCLEAR -> plume(-.4f, .34f, 3.1f, camera.y(8.5f, 5.32f), camera.y(10.2f, 6.63f))
            else -> Unit
        }
        glUniform1i(glGetUniformLocation(landscape, "cityView"), if (place.isCity) 1 else 0)
        glUniform1i(glGetUniformLocation(landscape, "towerLights"), if (place == Scene.PARIS) 1 else 0)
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
            // Red is water. Green is foliage or falling water, blue marks bridge occlusion or Paris lights.
            val channels = place.motionChannels
            check(mask.remaining() == 480 * 1024 * channels)
            val format = intArrayOf(GL_RED, GL_RG, GL_RGB)[channels - 1]
            val storage = intArrayOf(GL_R8, GL_RG8, GL_RGB8)[channels - 1]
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
        val names = IntArray(if (canopy != null || vehicle != null) 2 else 1)
        glGenTextures(names.size, names, 0)
        for (i in names.indices) {
            val bitmap = if (i == 1 && vehicle != null) place.vehicle(context, exposure, wide)
                         else place.texture(context, exposure, i == 1, wide = wide)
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
        bias: Offset,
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
        val shiftX = -bias.x * (x * span / 21.009f - 1f)
        val shiftY = bias.y * (y * rise / 44.7f - 1f)
        // The shader offsets vertices in screen space, opposite to camera travel.
        val eyeX = (tilt.x * SceneCamera.TILT_X - pan * SceneCamera.TAB_X) * place.parallaxScale
        val eyeY = tilt.y * SceneCamera.TILT_Y * place.parallaxScale
        glViewport(0, 0, w, h)
        glClear(GL_DEPTH_BUFFER_BIT)
        glUseProgram(landscape)
        glUniform4f(crop, x, y, shiftX, shiftY)
        glUniform3f(motion, seconds, eyeX, eyeY)
        glUniform3f(sun, 0f, darkness, west)
        glUniform1fv(weightsUniform, 5, weights, 0)
        bind(0)
        glUniform1i(pass, 0)
        glUniform2f(divisions, camera.columns.toFloat(), camera.rows.toFloat())
        villa.draw()
        vehicle?.let {
            val depth = it.project(camera, seconds, place == Scene.OFFSHORE)
            glUniform1f(vehicleDepth, depth)
            glUniform4fv(vehicleFrame, 1, it.bounds, 0)
            glUniform1i(pass, 1)
            bind(1)
            glEnable(GL_BLEND)
            glBindVertexArray(0)
            glDrawArrays(GL_TRIANGLE_STRIP, 0, 4)
            glDisable(GL_BLEND)
        }
        if (canopy != null) {
            glEnable(GL_BLEND)
            glUniform2f(divisions, canopyColumns.toFloat(), canopyRows.toFloat())
            glUniform1i(pass, 2)
            bind(1)
            canopy.draw()
            glDisable(GL_BLEND)
        }
        turbines?.run {
            glEnable(GL_DEPTH_TEST)
            glUseProgram(windFarm)
            glUniform4f(framing, x, y, shiftX, shiftY)
            glUniform1fv(lightMix, 5, weights, 0)
            glUniform3f(turn, seconds, eyeX, eyeY)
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
