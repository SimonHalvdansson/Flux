package io.github.simonhalvdansson.flux

import android.content.Context
import android.opengl.GLES30.*
import android.opengl.GLUtils
import androidx.compose.ui.geometry.Offset
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene

/** A single world-space mesh with baked materials, a shared alpha mask and
 * optional instanced rotors. The EGL thread owns all GL resources. */
internal class ModelRenderer(
    private val context: Context,
    private val place: Scene,
    private val wide: Boolean,
    lowMemory: Boolean,
) : SceneRenderer(maxResident = if (lowMemory) 2 else 4) {
    // Even a two-map sunset can occupy 56 MiB at full resolution. Keep
    // all UVs and the single-channel silhouette mask at their original scale.
    private val sample = if (lowMemory) 2 else 1
    private val folder = place.modelPath(wide)
    private val reference = context.assets.open(place.folderPath(wide) + "villa.mesh").use {
        SceneCamera.read(it)
    }
    private val camera: ModelCamera
    private val shader = program(MODEL_VERTEX, MODEL_FRAGMENT)
    private fun location(name: String) = glGetUniformLocation(shader, name)
    private val eye = location("eye")
    private val axes = location("axes")
    private val crop = location("crop")
    private val screen = location("screen")
    private val clock = location("clockTime")
    private val sun = location("sun")
    private val glow = location("glow")
    private val vehicle = location("vehicle")
    private val mix = location("weights[0]")
    private val lamp = FloatArray(4)
    private val vao = IntArray(1)
    private val discard = intArrayOf(GL_DEPTH)
    private val count: Int
    private val solidCount: Int
    private val visibleSolidCount: Int
    private val width: Int
    private val height: Int
    private val route: ModelRoute?
    private val turbines = if (place.hasTurbines) Turbines() else null

    private inner class Turbines {
        private val rotor = turbine()
        private val windFarm = program(ROTOR_VERTEX, ROTOR_FRAGMENT)
        private fun uniform(name: String) = glGetUniformLocation(windFarm, name)
        private val framing = uniform("crop")
        private val turn = uniform("turn")
        private val lightMix = uniform("weights[0]")
        private val pixel = uniform("pixel")
        private val origin = uniform("eye")
        private val pitch = uniform("slope")
        private val orbit = uniform("orbit")
        private val instances: Int

        init {
            // Offshore uses all the outer towers of the combined model.
            val hubs = place.turbineHubs(context, true)
            rotor.setHubs(hubs)
            instances = hubs.size / 4
            glUseProgram(windFarm)
            glUniform1i(uniform("offshore"), if (place == Scene.OFFSHORE) 1 else 0)
            glUniform1f(uniform("spinner"), place.spinnerRadius)
            glUniform1f(uniform("focal"), reference.focal)
        }

        fun draw(seconds: Float, w: Int) {
            glUseProgram(windFarm)
            glUniform4fv(framing, 1, camera.crop, 0)
            glUniform1fv(lightMix, weights.size, weights, 0)
            glUniform3f(turn, seconds, 0f, 0f)
            glUniform1f(pixel, 2f / (camera.crop[0] * w))
            glUniform3f(origin, camera.eye[0], camera.eye[2], -camera.eye[1])
            glUniform2f(pitch, camera.axes[2], camera.axes[3])
            glUniform3f(orbit, camera.axes[0], camera.axes[1], camera.near)
            rotor.draw(instances)
        }
    }

    private fun texture(unit: Int): Int {
        val ids = IntArray(1)
        glGenTextures(1, ids, 0)
        glActiveTexture(GL_TEXTURE0 + unit)
        glBindTexture(GL_TEXTURE_2D, ids[0])
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        return ids[0]
    }

    init {
        val mesh = context.assets.open(folder + "mesh.bin").use { ModelData(it) }
        camera = ModelCamera(reference, mesh.pivot)
        count = mesh.count
        solidCount = mesh.solidCount
        // Portrait shares the leading indices with landscape. The blended
        // geometry always starts after the complete opaque section.
        visibleSolidCount = if (wide) solidCount else mesh.portraitCount
        width = mesh.width
        height = mesh.height
        route = if (mesh.route[9] > 0f) ModelRoute(mesh.route) else null
        glUseProgram(shader)
        if (place == Scene.OFFSHORE || place == Scene.OIL) {
            // Inverse depth of the sky at the outer edge of the sea.
            val horizon = if (place == Scene.OFFSHORE) 4.9f else 1.195f
            glUniform1f(location("inverseSky"), 1f / (horizon * mesh.pivot))
        }
        glUniform3fv(location("origin"), 1, mesh.origin, 0)
        glUniform3fv(location("bounds"), 1, mesh.size, 0)
        glUniform4f(location("reference"), reference.eyeX, reference.eyeD, reference.eyeZ, reference.focal)
        glUniform3f(location("lens"), reference.cosine, reference.sine, camera.near)
        glUniform1i(location("curtainWall"), if (place == Scene.OSLO) 1 else 0)
        val exhaust = location("exhaust")
        when (place) {
            Scene.GEOTHERMAL -> glUniform3f(exhaust, .39f, .48f, 4.12f)
            Scene.COAL -> glUniform3f(exhaust, -.84f, .36f, 12.321f)
            Scene.NUCLEAR -> glUniform3f(exhaust, -.4f, .34f, 5.32f)
            else -> Unit
        }
        for (phase in Exposure.entries) glUniform1i(location(phase.file + "Map"), phase.ordinal)
        val alphaHeight = height - mesh.alphaTop
        glUniform4f(location("textureScale"), 1f / width, 1f / height,
            height.toFloat() / maxOf(1, alphaHeight), 1f / reference.rise)
        val alphaUnit = Exposure.entries.size
        glUniform1i(location("alphaMap"), alphaUnit)
        texture(alphaUnit)
        if (alphaHeight > 0) {
            mesh.buffer.position(mesh.alphaOffset)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, width, alphaHeight, 0, GL_RED, GL_UNSIGNED_BYTE, mesh.buffer)
            mesh.buffer.rewind()
        } else {
            glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, 1, 1, 0, GL_RED, GL_UNSIGNED_BYTE, null)
        }
        glGenVertexArrays(1, vao, 0)
        glBindVertexArray(vao[0])
        val buffer = IntArray(2)
        glGenBuffers(2, buffer, 0)
        glBindBuffer(GL_ARRAY_BUFFER, buffer[0])
        glBufferData(GL_ARRAY_BUFFER, mesh.vertexBytes, mesh.buffer, GL_STATIC_DRAW)
        glVertexAttribPointer(0, 3, GL_UNSIGNED_SHORT, true, 12, 0)
        glVertexAttribPointer(1, 2, GL_UNSIGNED_SHORT, true, 12, 6)
        glVertexAttribPointer(2, 1, GL_UNSIGNED_SHORT, false, 12, 10)
        for (index in 0..2) glEnableVertexAttribArray(index)
        mesh.buffer.position(mesh.vertexBytes)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffer[1])
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, mesh.indexBytes, mesh.buffer, GL_STATIC_DRAW)
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA)
    }

    override fun upload(exposure: Exposure): IntArray {
        val name = folder + exposure.file + ".avif"
        val bitmap = context.sceneImage(name, width, height, sample)
        try {
            val id = texture(exposure.ordinal)
            GLUtils.texImage2D(GL_TEXTURE_2D, 0, bitmap, 0)
            return intArrayOf(id)
        } finally {
            bitmap.recycle()
        }
    }

    override fun render(
        seconds: Float, pan: Float, tilt: Offset, frame: SceneCrop, aspect: Float,
        w: Int, h: Int, darkness: Float,
    ) {
        camera.move(pan, tilt, frame, aspect)
        glViewport(0, 0, w, h)
        glClear(GL_COLOR_BUFFER_BIT or GL_DEPTH_BUFFER_BIT)
        glUseProgram(shader)
        glBindVertexArray(vao[0])
        glUniform4fv(crop, 1, camera.crop, 0)
        glUniform3fv(eye, 1, camera.eye, 0)
        glUniform4fv(axes, 1, camera.axes, 0)
        glUniform2f(screen, 2f / w, 2f / h)
        glUniform1f(clock, seconds)
        glUniform2f(sun, darkness, west)
        glUniform1fv(mix, weights.size, weights, 0)
        route?.let {
            it.move(seconds)
            glUniform3fv(vehicle, 1, it.offset, 0)
        }
        when (place) {
            Scene.BEACON -> {
                camera.project(2.34f, .97f, 7.67f, lamp)
                glUniform4f(glow, lamp[0], lamp[1], lamp[2], 1f)
            }
            Scene.CSP -> {
                camera.project(0f, 0f, 11.81f, lamp)
                glUniform4f(glow, lamp[0], lamp[1], lamp[2], 2f)
            }
            else -> Unit
        }
        glDrawElements(GL_TRIANGLES, visibleSolidCount, GL_UNSIGNED_INT, 0)
        if (count != solidCount || turbines != null) {
            glEnable(GL_BLEND)
            glDepthMask(false)
            // The alpine turbines are behind the foreground pines. The
            // cape turbines stand in front of the distant coastal woodland.
            if (place == Scene.ALPINE) {
                turbines?.draw(seconds, w)
                glUseProgram(shader)
                glBindVertexArray(vao[0])
            }
            if (count != solidCount) glDrawElements(GL_TRIANGLES, count - solidCount, GL_UNSIGNED_INT, 4 * solidCount)
            if (place != Scene.ALPINE) turbines?.draw(seconds, w)
            glDepthMask(true)
            glDisable(GL_BLEND)
        }
        // The next frame clears depth. Tile-based GPUs can skip writing it out.
        glInvalidateFramebuffer(GL_FRAMEBUFFER, 1, discard, 0)
        val error = glGetError()
        if (error == GL_OUT_OF_MEMORY) throw OutOfMemoryError("Scene model upload")
        check(error == GL_NO_ERROR) { "Model GL error $error" }
    }
}
