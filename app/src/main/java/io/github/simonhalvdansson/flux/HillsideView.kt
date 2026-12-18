package io.github.simonhalvdansson.flux

import android.app.ActivityManager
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
internal class HillsideView(
    context: Context,
    private val landscape: AppearancePreferences.Scene,
    private val wide: Boolean,
    private val model: Boolean,
    fallback: Boolean,
    private val onReady: (Boolean) -> Unit,
    private val onFailure: () -> Unit,
) : TextureView(context), TextureView.SurfaceTextureListener {
    private companion object {
        // Pager flings can discard several TextureViews before the first
        // AVIF decode finishes. Only one EGL thread should warm a scene at
        // once. This lock never touches the UI thread or a steady-state draw.
        val firstFrame = Any()
    }

    private class EglFailure(code: Int) : IllegalStateException("EGL error 0x${code.toString(16)}")

    private var worker: SceneThread? = null
    private var visible = false
    private var paused = false
    private var animate = false
    private val lowMemory = fallback || context.getSystemService(ActivityManager::class.java)?.isLowRamDevice == true
    private var lighting: HillsideLight? = null
    private var pan = 0f
    private var framing = SceneCrop()
    private var tilt = Offset.Zero
    private var ready = false

    init {
        isOpaque = false
        surfaceTextureListener = this
        importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO
    }

    fun show(light: HillsideLight, angle: Float, crop: SceneCrop, motion: Offset, paused: Boolean, animate: Boolean) {
        if (paused && this.paused) return
        this.paused = paused
        this.animate = animate
        tilt = motion
        lighting = light
        pan = angle
        framing = crop
        submit()
    }

    private fun submit() {
        val thread = worker ?: return
        thread.update(lighting ?: return, pan, framing, tilt, width, height, visible && !paused, animate)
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
        @Volatile private var closing = false
        private var display = EGL_NO_DISPLAY
        private var eglContext = EGL_NO_CONTEXT
        private var window = EGL_NO_SURFACE
        private var scene: SceneRenderer? = null
        private var light: HillsideLight? = null
        private var angle = 0f
        private var orientation = Offset.Zero
        private var projection = SceneCrop()
        private var aspect = .47f
        private var bufferWidth = 0
        private var bufferHeight = 0
        private var failed = false
        private var moving = false
        private var software = false
        private var reduced = lowMemory
        private var retried = false
        private val vsync by lazy { Choreographer.getInstance() }
        private var queued = false
        private var idleFrame = false
        private var interactiveUntil = 0L
        private var lastTilt = Offset.Zero
        private var lastTime = 0L
        private var seconds = 0f

        fun update(
            newLight: HillsideLight, newAngle: Float, crop: SceneCrop, motion: Offset,
            w: Int, h: Int, active: Boolean, animate: Boolean,
        ) {
            queue.post {
                if (closing || failed) return@post
                // Don't let tiny changes from a resting accelerometer drive
                // the full model at the panel's maximum refresh rate.
                if (newAngle != angle || crop != projection || newLight != light ||
                    (motion - lastTilt).getDistanceSquared() > .0009f) {
                    interactiveUntil = System.nanoTime() + 200_000_000L
                    lastTilt = motion
                    if (idleFrame && !software) {
                        vsync.removeFrameCallback(this)
                        idleFrame = false
                        queued = false
                    }
                }
                aspect = w.toFloat() / h.coerceAtLeast(1)
                if (w != bufferWidth || h != bufferHeight) {
                    bufferWidth = w
                    bufferHeight = h
                    resizeBuffer()
                }
                light = newLight
                angle = newAngle
                orientation = motion
                projection = crop
                moving = animate
                if (!active || w <= 0 || h <= 0) {
                    vsync.removeFrameCallback(this)
                    queued = false
                    idleFrame = false
                    lastTime = 0L
                } else if (!queued) {
                    queued = true
                    vsync.postFrameCallback(this)
                }
            }
        }

        private fun resizeBuffer() {
            val limit = when {
                software -> 1080f
                reduced -> 1440f
                model -> 2160f
                else -> 2600f
            }
            val ratio = minOf(1f, limit / maxOf(bufferWidth, bufferHeight, 1))
            surface.setDefaultBufferSize(
                (bufferWidth * ratio).roundToInt().coerceAtLeast(1),
                (bufferHeight * ratio).roundToInt().coerceAtLeast(1),
            )
        }

        private fun requireEgl(success: Boolean) {
            if (!success) throw EglFailure(eglGetError())
        }

        private fun createScene(): SceneRenderer {
            val device = eglGetDisplay(EGL_DEFAULT_DISPLAY)
            requireEgl(device != EGL_NO_DISPLAY && eglInitialize(device, null, 0, null, 0))
            display = device
            val configs = arrayOfNulls<EGLConfig>(1)
            // Thin rigging benefits from MSAA. Keep a non-multisampled path
            // for drivers with fewer window configurations.
            fun choose(depth: Int, samples: Int): Boolean {
                val attributes = intArrayOf(EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8,
                    EGL_DEPTH_SIZE, depth, EGL_SAMPLES, samples, EGL_RENDERABLE_TYPE, 0x40,
                    EGL_SURFACE_TYPE, EGL_WINDOW_BIT, EGL_NONE)
                val count = IntArray(1)
                return eglChooseConfig(display, attributes, 0, configs, 0, 1, count, 0) && count[0] > 0
            }
            requireEgl((model && ((!reduced && (choose(24, 4) || choose(24, 2))) || choose(24, 0))) || choose(16, 0))
            eglContext = eglCreateContext(display, configs[0], EGL_NO_CONTEXT,
                intArrayOf(EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE), 0)
            requireEgl(eglContext != EGL_NO_CONTEXT)
            window = eglCreateWindowSurface(display, configs[0], surface, intArrayOf(EGL_NONE), 0)
            requireEgl(window != EGL_NO_SURFACE && eglMakeCurrent(display, window, window, eglContext))
            // Software rasterization shares CPU time with input and Compose.
            software = GLES30.glGetString(GLES30.GL_RENDERER)?.contains("SwiftShader", true) == true
            if (software) resizeBuffer()
            return if (model) ModelRenderer(context.applicationContext, landscape, wide, reduced)
                   else HillsideScene(context.applicationContext, landscape, wide, reduced)
        }

        // Follow the active display's vsync, including adaptive refresh changes.
        private val dimensions = IntArray(2)
        override fun doFrame(frameTimeNanos: Long) {
            queued = false
            idleFrame = false
            if (closing) return
            val sun = light ?: return
            val elapsed = frameTimeNanos - lastTime
            if (moving && elapsed in 1L..14_999_999L) {
                queued = true
                vsync.postFrameCallback(this)
                return
            }
            if (lastTime != 0L && moving) seconds += elapsed.coerceAtMost(120_000_000L) * 1e-9f
            lastTime = frameTimeNanos
            try {
                val renderer = scene
                if (renderer == null) {
                    synchronized(firstFrame) {
                        if (closing) return
                        val initial = createScene()
                        scene = initial
                        if (closing) return
                        if (!draw(initial, sun)) return
                    }
                } else {
                    if (!draw(renderer, sun)) return
                }
                if (closing) return
                requireEgl(eglSwapBuffers(display, window))
                if (moving) {
                    queued = true
                    idleFrame = frameTimeNanos > interactiveUntil
                    if (software) vsync.postFrameCallbackDelayed(this, 66L)
                    else if (idleFrame) vsync.postFrameCallbackDelayed(this, 36L)
                    else vsync.postFrameCallback(this)
                }
            } catch (failure: Exception) {
                fail(failure)
            } catch (failure: OutOfMemoryError) {
                // Direct vertex buffers and native bitmap allocation can
                // exhaust a small heap before GL reports a driver error.
                fail(failure)
            }
        }

        private fun draw(renderer: SceneRenderer, sun: HillsideLight): Boolean {
            requireEgl(eglQuerySurface(display, window, EGL_WIDTH, dimensions, 0))
            requireEgl(eglQuerySurface(display, window, EGL_HEIGHT, dimensions, 1))
            if (dimensions[0] == 0 || dimensions[1] == 0) return false
            renderer.draw(sun, seconds, angle, orientation, projection, aspect, dimensions[0], dimensions[1], moving)
            return true
        }

        private fun fail(failure: Throwable) {
            if (closing) return
            // A driver may advertise MSAA but fail to allocate the actual
            // window. Retry on this same texture with a smaller buffer and
            // two sampled maps before passing the scene to the depth path.
            if (!retried && (failure is EglFailure || (!reduced && failure is OutOfMemoryError))) {
                retried = true
                reduced = true
                releaseEgl()
                if (closing) return
                resizeBuffer()
                queued = true
                vsync.postFrameCallback(this)
                return
            }
            failed = true
            Log.e("Hillside", "Live scene unavailable, using fallback", failure)
            this@HillsideView.post { if (worker === this) onFailure() }
        }

        private fun releaseEgl() {
            scene = null
            if (display == EGL_NO_DISPLAY) return
            eglMakeCurrent(display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT)
            if (window != EGL_NO_SURFACE) eglDestroySurface(display, window)
            if (eglContext != EGL_NO_CONTEXT) eglDestroyContext(display, eglContext)
            eglTerminate(display)
            window = EGL_NO_SURFACE
            eglContext = EGL_NO_CONTEXT
            display = EGL_NO_DISPLAY
        }

        fun close() {
            closing = true
            queue.removeCallbacksAndMessages(null)
            queue.post {
                try {
                    if (queued) vsync.removeFrameCallback(this)
                    releaseEgl()
                } finally {
                    eglReleaseThread()
                    surface.release()
                    thread.quit()
                }
            }
        }
    }
}
