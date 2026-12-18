package io.github.simonhalvdansson.flux

import android.opengl.GLES30.*
import androidx.compose.ui.geometry.Offset

/** Shared EGL-thread lifecycle for the light maps of either renderer. */
internal abstract class SceneRenderer(private val maxResident: Int = Exposure.entries.size) {
    protected val textures = mutableMapOf<Exposure, IntArray>()
    protected val weights = FloatArray(5)
    private val startWeights = FloatArray(5)
    private val targetWeights = FloatArray(5)
    private var previous: HillsideLight? = null
    private var transitionStart = 0f
    protected var west = 0f
        private set
    private var startWest = 0f

    protected fun program(vertex: String, fragment: String): Int {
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

    // Interpolate from the currently displayed mix so an interrupted change never snaps.
    // Only the active bakes survive the transition. All of this runs on the EGL thread.
    fun draw(
        light: HillsideLight,
        seconds: Float,
        pan: Float,
        tilt: Offset,
        frame: SceneCrop,
        aspect: Float,
        w: Int,
        h: Int,
        animate: Boolean,
    ) {
        if (previous != light) {
            weights.copyInto(startWeights)
            targetWeights.fill(0f)
            targetWeights[light.from.ordinal] += 1f - light.blend
            targetWeights[light.to.ordinal] += light.blend
            // On low-RAM devices keep both maps of a continuous sunrise or
            // sunset. Skip a long jump's crossfade if it needs extra atlases.
            val resident = Exposure.entries.count { it in textures || targetWeights[it.ordinal] > 0f }
            if (!animate || resident > maxResident) {
                for (exposure in Exposure.entries) {
                    if (targetWeights[exposure.ordinal] == 0f)
                        textures.remove(exposure)?.let { glDeleteTextures(it.size, it, 0) }
                }
                previous = null
            }
            for (exposure in Exposure.entries) {
                if (targetWeights[exposure.ordinal] > 0f)
                    textures.getOrPut(exposure) { upload(exposure) }
            }
            startWest = west
            transitionStart = if (previous == null) seconds - 1f else seconds
            previous = light
        }
        // Finish and release the old maps even when motion is disabled mid-fade.
        if (!animate) transitionStart = seconds - 1f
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
        render(seconds, pan, tilt, frame, aspect, w, h, darkness)
    }

    protected abstract fun upload(exposure: Exposure): IntArray

    protected abstract fun render(
        seconds: Float,
        pan: Float,
        tilt: Offset,
        frame: SceneCrop,
        aspect: Float,
        w: Int,
        h: Int,
        darkness: Float,
    )
}
