package io.github.simonhalvdansson.flux

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.SurfaceTexture
import android.opengl.EGL14.*
import android.opengl.EGLConfig
import android.opengl.GLES30
import android.os.Handler
import android.os.HandlerThread
import android.view.Choreographer
import android.util.Log
import android.view.TextureView
import androidx.compose.ui.geometry.Offset
import kotlin.math.roundToInt

/** A TextureView participates in normal HWUI compositing, including the Haze source.
 * Only the render thread owns EGL and the GPU resources belonging to that context. */
internal class HillsideView(context: Context, private val landscape: AppearancePreferences.Scene, private val wide: Boolean,
                            private val onReady: (Boolean) -> Unit, private val onFailure: () -> Unit) :
    TextureView(context), TextureView.SurfaceTextureListener {
    private var worker: SceneThread? = null
    private var visible = false
    private var paused = false
    private var lighting: HillsideLight? = null
    private var pan = 0f
    private var bias = Offset.Zero
    private var tilt = Offset.Zero
    private var ready = false

    init {
        isOpaque = false
        surfaceTextureListener = this
        importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO
    }

    fun show(light: HillsideLight, angle: Float, crop: Offset, motion: Offset, paused: Boolean) {
        if (paused && this.paused) return
        this.paused = paused
        tilt = motion
        lighting = light
        pan = angle
        bias = crop
        submit()
    }

    private fun submit() {
        val thread = worker ?: return
        thread.update(lighting ?: return, pan, bias, tilt, width, height, visible && !paused)
    }

    override fun onVisibilityAggregated(isVisible: Boolean) {
        super.onVisibilityAggregated(isVisible)
        visible = isVisible
        submit()
    }

    override fun onSurfaceTextureAvailable(surface: SurfaceTexture, width: Int, height: Int) {
        worker = SceneThread(surface)
        submit()
    }

    override fun onSurfaceTextureSizeChanged(surface: SurfaceTexture, width: Int, height: Int) = submit()
    override fun onSurfaceTextureUpdated(surface: SurfaceTexture) {
        if (!ready) {
            ready = true
            onReady(true)
        }
    }
    override fun onSurfaceTextureDestroyed(surface: SurfaceTexture): Boolean {
        worker?.close()
        worker = null
        ready = false
        onReady(false)
        return false // The worker releases the texture after the last EGL swap.
    }

    private inner class SceneThread(private val surface: SurfaceTexture) : Choreographer.FrameCallback {
        private val thread = HandlerThread("Hillside").apply { start() }
        private val queue = Handler(thread.looper)
        private val display = eglGetDisplay(EGL_DEFAULT_DISPLAY)
        private var eglContext = EGL_NO_CONTEXT
        private var window = EGL_NO_SURFACE
        private var scene: HillsideScene? = null
        private var light: HillsideLight? = null
        private var angle = 0f
        private var orientation = Offset.Zero
        private var framingBias = Offset.Zero
        private var aspect = .47f
        private var bufferWidth = 0
        private var bufferHeight = 0
        private var failed = false
        private var moving = false
        private var software = false
        private val vsync by lazy { Choreographer.getInstance() }
        private var queued = false
        private var lastTime = 0L
        private var seconds = 0f

        fun update(newLight: HillsideLight, newAngle: Float, crop: Offset, motion: Offset, w: Int, h: Int, active: Boolean) {
            queue.post {
                if (failed) return@post
                aspect = w.toFloat() / h.coerceAtLeast(1)
                if (w != bufferWidth || h != bufferHeight) {
                    bufferWidth = w
                    bufferHeight = h
                    resizeBuffer()
                }
                light = newLight
                angle = newAngle
                orientation = motion
                framingBias = crop
                moving = ValueAnimator.areAnimatorsEnabled()
                if (!active || aspect <= 0f) {
                    vsync.removeFrameCallback(this)
                    queued = false
                    lastTime = 0L
                } else if (!queued) {
                    queued = true
                    vsync.postFrameCallback(this)
                }
            }
        }

        private fun resizeBuffer() {
            val limit = if (software) 1080f else 2600f
            val ratio = minOf(1f, limit / maxOf(bufferWidth, bufferHeight, 1))
            surface.setDefaultBufferSize(
                (bufferWidth * ratio).roundToInt().coerceAtLeast(1),
                (bufferHeight * ratio).roundToInt().coerceAtLeast(1),
            )
        }

        private fun createScene(): HillsideScene {
            check(eglInitialize(display, null, 0, null, 0))
            val configs = arrayOfNulls<EGLConfig>(1)
            val attributes = intArrayOf(EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8,
                EGL_DEPTH_SIZE, 16, EGL_RENDERABLE_TYPE, 0x40, EGL_SURFACE_TYPE, EGL_WINDOW_BIT, EGL_NONE)
            check(eglChooseConfig(display, attributes, 0, configs, 0, 1, IntArray(1), 0))
            eglContext = eglCreateContext(display, configs[0], EGL_NO_CONTEXT,
                intArrayOf(EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE), 0)
            check(eglContext != EGL_NO_CONTEXT)
            window = eglCreateWindowSurface(display, configs[0], surface, intArrayOf(EGL_NONE), 0)
            check(eglMakeCurrent(display, window, window, eglContext))
            // Software rasterization shares CPU time with input and Compose.
            software = GLES30.glGetString(GLES30.GL_RENDERER)?.contains("SwiftShader", true) == true
            if (software) resizeBuffer()
            return HillsideScene(context.applicationContext, landscape, wide)
        }

        // Follow the active display's vsync, including adaptive refresh changes.
        private val dimensions = IntArray(2)
        override fun doFrame(frameTimeNanos: Long) {
            queued = false
            val sun = light ?: return
            val elapsed = frameTimeNanos - lastTime
            if (lastTime != 0L && moving) seconds += elapsed.coerceAtMost(120_000_000L) * 1e-9f
            lastTime = frameTimeNanos
            try {
                val renderer = scene ?: createScene().also { scene = it }
                eglQuerySurface(display, window, EGL_WIDTH, dimensions, 0)
                eglQuerySurface(display, window, EGL_HEIGHT, dimensions, 1)
                renderer.draw(sun, seconds, angle, orientation, framingBias, aspect, dimensions[0], dimensions[1])
                check(eglSwapBuffers(display, window)) { "EGL swap failed: ${eglGetError()}" }
                if (moving) {
                    queued = true
                    if (software) vsync.postFrameCallbackDelayed(this, 66L)
                    else vsync.postFrameCallback(this)
                }
            } catch (failure: Exception) {
                failed = true
                Log.e("Hillside", "Live scene unavailable, using still", failure)
                this@HillsideView.post { if (worker === this) onFailure() }
            }
        }

        fun close() {
            queue.removeCallbacksAndMessages(null)
            queue.post {
                if (queued) vsync.removeFrameCallback(this)
                if (display != EGL_NO_DISPLAY) {
                    eglMakeCurrent(display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT)
                    if (window != EGL_NO_SURFACE) eglDestroySurface(display, window)
                    if (eglContext != EGL_NO_CONTEXT) eglDestroyContext(display, eglContext)
                    eglTerminate(display)
                    eglReleaseThread()
                }
                surface.release()
                thread.quit()
            }
        }
    }
}
