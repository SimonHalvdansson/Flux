package io.github.simonhalvdansson.flux

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RuntimeShader
import android.graphics.Shader
import android.os.Bundle
import android.os.Parcelable
import android.util.AttributeSet
import android.util.Log
import android.view.GestureDetector
import android.view.MotionEvent
import android.view.ViewConfiguration
import kotlin.math.abs
import kotlin.math.hypot
import android.view.View
import android.view.animation.AccelerateDecelerateInterpolator
import android.view.animation.PathInterpolator
import androidx.core.graphics.ColorUtils
import java.util.Arrays
import java.util.Collections
import java.util.HashMap
import java.util.Objects
import java.util.Random
import java.util.function.Consumer

/**
 * A shaded, orthographic Earth using an offline Natural Earth atlas and one GPU texture lookup
 * pass.
 */
class MarketGlobeView : View {
    private val camera: GlobeCamera = GlobeCamera()
    private val sky: Paint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.DITHER_FLAG)
    private val earth: Paint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.DITHER_FLAG)
    private val star: Paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val stars: FloatArray = FloatArray(48 * 3)
    private val density: Float
    private val labels: GlobeLabels
    private val gestures: GestureDetector
    private val touchSlop: Int
    private var pinchSpan = 0f
    private var pinching = false
    private val colorsById: IntArray = IntArray(256)
    private val palette: Bitmap = Bitmap.createBitmap(256, 1, Bitmap.Config.ARGB_8888)
    private var countryLabels: Map<String, String>? = null
    private var countryColors: Map<String, Int> = Collections.emptyMap()
    private var atlas: GlobeAtlas? = null
    private var shader: RuntimeShader? = null
    private var flight: ValueAnimator? = null
    private var stepTarget: Float = Float.NaN
    private var selected: String? = null
    private var previousSelection: String? = null
    private var selectionProgress = 1f
    private val selectionAnimation = ValueAnimator.ofFloat(0f, 1f).apply {
        duration = 135
        interpolator = PathInterpolator(0f, 0f, .2f, 1f)
        addUpdateListener {
            selectionProgress = it.animatedFraction
            shader?.setFloatUniform("selectionProgress", selectionProgress)
            invalidate()
        }
    }
    private var toolbarInset: Int = 0
    private var timelineInset: Int = 0
    private var selectedArea: String? = null
    private var pendingFocus: String? = null
    private var pendingEurope: Boolean = false
    private var pendingAnimation: Boolean = false
    private var priceMode: Boolean = false
    private var loading: Boolean = false
    private var awaitingFirstFrame: Boolean = false
    private val firstFrameReady: Runnable = Runnable(::applyPendingCamera)
    private var interactive: Boolean = true
    private var listener: Consumer<String>? = null
    private var tappedCountry: String? = null

    constructor(context: Context) : this(context, null) {}

    constructor(context: Context, attrs: AttributeSet?) : super(context, attrs) {

        density = getResources().getDisplayMetrics().density
        labels = GlobeLabels(context)
        val random = Random(12971)
        for (i in 0 until stars.size) stars[i] = random.nextFloat()
        touchSlop = ViewConfiguration.get(context).scaledTouchSlop
        gestures =
            GestureDetector(
                context,
                object : GestureDetector.SimpleOnGestureListener() {

                    override fun onDown(event: MotionEvent): Boolean {
                        return true
                    }

                    override fun onScroll(
                        first: MotionEvent?,
                        current: MotionEvent,
                        dx: Float,
                        dy: Float,
                    ): Boolean {
                        // GestureDetector reports the centroid delta for multiple pointers.
                        // Apply it alongside the change in span.
                        camera.panEurope(dx, dy)
                        cameraChanged()
                        return true
                    }

                    // Select on release. A second tap can still zoom the selected market.
                    override fun onSingleTapUp(event: MotionEvent): Boolean {
                        if (atlas == null) return false
                        var code = labels.hit(event.getX(), event.getY())
                        if (code == null) {
                            val target =
                                camera.pick(atlas ?: return false, event.getX(), event.getY())
                            if (target != null) code = target.code
                        }
                        if (
                            code == null ||
                                (RegionConfig.getCountry(code) == null &&
                                    !countryColors.containsKey(code))
                        ) {
                            return false
                        }
                        tappedCountry = code
                        return performClick()
                    }

                    override fun onDoubleTap(event: MotionEvent): Boolean {
                        zoomBy(1.45f)
                        return true
                    }
                },
            )
        gestures.setIsLongpressEnabled(false)
        setInteractive(true)
    }

    fun setCountryColors(colors: Map<String, Int>) {
        if (priceMode && countryColors.equals(colors)) return
        priceMode = true
        countryColors = HashMap(colors)
        updatePalette()
    }

    fun setCountryLabels(values: Map<String, String>) {
        // The price screen keeps one immutable set of captions per time slot.
        if (values === countryLabels) return
        countryLabels = values
        labels.setValues(values)
        invalidate()
    }

    fun setSelectedCountry(iso2: String?) {
        if (Objects.equals(selected, iso2)) return
        selectionAnimation.cancel()
        previousSelection = selected
        selected = iso2
        val animate = priceMode && shader != null && isAttachedToWindow && ValueAnimator.areAnimatorsEnabled()
        selectionProgress = if (animate) 0f else 1f
        if (priceMode) updateSelection() else updatePalette()
        if (animate) selectionAnimation.start()
    }

    fun setOnCountrySelectedListener(listener: Consumer<String>) {
        this.listener = listener
    }

    fun setInteractive(enabled: Boolean) {
        interactive = enabled
        setClickable(enabled)
        setFocusable(enabled)
        setImportantForAccessibility(
            (if (enabled) IMPORTANT_FOR_ACCESSIBILITY_YES else IMPORTANT_FOR_ACCESSIBILITY_NO)
        )
        if (enabled && getContentDescription() == null)
            setContentDescription(getContext().getString(R.string.globe_map))
    }

    private var welcomeSplit = false

    fun setWelcomeSplit(split: Boolean) {
        if (welcomeSplit == split) return
        welcomeSplit = split
        cameraChanged()
    }

    fun setToolbarInset(pixels: Int) {
        if (toolbarInset == pixels) return
        toolbarInset = pixels
        labels.setTopInset(pixels)
        cameraChanged()
    }

    fun setTimelineInset(pixels: Int) {
        if (timelineInset == pixels) return
        timelineInset = pixels
        cameraChanged()
    }

    fun avoidLabelOverlap(vararg controls: Rect) {
        labels.setControlBounds(controls)
    }

    fun showEurope(animate: Boolean) {
        pendingFocus = null
        pendingEurope = atlas == null
        if (pendingEurope && interactive) {
            camera.longitude = 14.0
            camera.latitude = 52.0
            camera.zoom = MIN_ZOOM
        }
        pendingAnimation = animate
        if (!pendingEurope) moveCamera(14.0, 52.0, EUROPE_ZOOM, animate)
    }

    fun focusCountry(iso2: String, animate: Boolean) {
        focusMarket(iso2, null, animate)
    }

    fun focusMarket(iso2: String, areaCode: String?, animate: Boolean) {
        pendingEurope = false
        selectedArea = areaCode
        if (atlas == null || awaitingFirstFrame) {
            pendingFocus = iso2
            pendingAnimation = animate
            return
        }
        val target = markerFor(iso2)
        if (target == null) {
            showEurope(animate)
            return
        }
        moveCamera(
            target.longitude,
            target.latitude,
            (if (interactive) maxOf(camera.zoom, 6.5f) else GlobeCamera.WELCOME_ZOOM),
            animate,
        )
    }

    private fun markerFor(iso2: String?): GlobeAtlas.Location? {
        val atlas = atlas ?: return null
        val zone = atlas.zoneCenters.get(selectedArea)
        return (if (zone != null) zone else atlas.countries.get(iso2))
    }

    fun zoomBy(factor: Float) {
        if (!java.lang.Float.isFinite(factor) || factor <= 0) return
        val base: Float =
            (if (flight?.isRunning == true && java.lang.Float.isFinite(stepTarget)) stepTarget
            else camera.zoom)
        val start: Float = camera.zoom
        val end: Float = clampZoom(base * factor)
        cancelFlight()
        if (start == end || !ValueAnimator.areAnimatorsEnabled()) {
            camera.zoom = end
            cameraChanged()
            return
        }
        stepTarget = end
        val flight = ValueAnimator.ofFloat(0f, 1f)
        this.flight = flight
        flight.setDuration(170)
        flight.setInterpolator(ZOOM_EASING)
        flight.addUpdateListener({ frame ->
            camera.zoom =
                ((start * Math.pow(end / start.toDouble(), frame.animatedFraction.toDouble())))
                    .toFloat()
            cameraChanged()
        })
        flight.start()
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        if (shader != null) {
            prepareFirstFrame()
            return
        }
        if (loading) return
        loading = true
        GlobeAtlas.load(getContext())
            .thenAcceptAsync(
                { loaded ->
                    loading = false
                    atlas = loaded
                    val shader = RuntimeShader(loaded.shaderSource)
                    this.shader = shader
                    val texture =
                        BitmapShader(loaded.texture, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP)
                    texture.setFilterMode(BitmapShader.FILTER_MODE_LINEAR)
                    shader.setInputBuffer("atlas", texture)
                    shader.setFloatUniform("density", density)
                    earth.setShader(shader)
                    updatePalette()
                    prepareFirstFrame()
                },
                getContext().getMainExecutor(),
            )
            .exceptionally({ error ->
                loading = false
                Log.e("MarketGlobe", "Could not render the bundled geographic atlas", error)
                null
            })
    }

    private fun prepareFirstFrame() {
        cameraChanged()
        if (!isAttachedToWindow()) return
        if (
            !interactive &&
                pendingFocus != null &&
                pendingAnimation &&
                ValueAnimator.areAnimatorsEnabled() &&
                isHardwareAccelerated()
        ) {
            // Submit the textured world pose before starting the camera's animation clock.
            awaitingFirstFrame = true
            getViewTreeObserver().registerFrameCommitCallback(firstFrameReady)
        } else {
            applyPendingCamera()
        }
    }

    private fun applyPendingCamera() {
        awaitingFirstFrame = false
        if (!isAttachedToWindow()) return
        if (pendingFocus != null) {
            val code = pendingFocus ?: return
            pendingFocus = null
            focusMarket(code, selectedArea, pendingAnimation)
        } else if (pendingEurope) {
            showEurope(pendingAnimation)
        }
    }

    private fun updatePalette() {
        val shader = shader ?: return
        val atlas = atlas ?: return
        Arrays.fill(colorsById, LAND)
        colorsById[0] = OCEAN
        for (country in atlas.countries.values) {
            val defaultColor: Int =
                (if (!priceMode && RegionConfig.getCountry(country.code) != null) 0xffa5b7d3.toInt()
                else LAND)
            colorsById[country.id] = countryColors.getOrDefault(country.code, defaultColor)
        }
        val focused = atlas.countries.get(selected)
        if (focused != null && !priceMode) colorsById[focused.id] = 0xff7cd8c8.toInt()
        palette.setPixels(colorsById, 0, 256, 0, 0, 256, 1)
        val colorShader = BitmapShader(palette, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP)
        colorShader.setFilterMode(BitmapShader.FILTER_MODE_NEAREST)
        shader.setInputBuffer("palette", colorShader)
        shader.setFloatUniform("priceMode", if (priceMode) 1f else 0f)
        updateSelection()
    }

    // A tap only changes uniforms. Keep the price texture for the entire time slot.
    private fun updateSelection() {
        val shader = shader ?: return
        val atlas = atlas ?: return
        val focused = atlas.countries[selected]
        shader.setFloatUniform("selected", focused?.id?.toFloat() ?: -1f)
        shader.setFloatUniform("previousSelection", atlas.countries[previousSelection]?.id?.toFloat() ?: -1f)
        shader.setFloatUniform("selectionProgress", selectionProgress)
        invalidate()
    }

    private fun moveCamera(lon: Double, lat: Double, zoom: Float, animate: Boolean) {
        cancelFlight()
        if (!animate || !ValueAnimator.areAnimatorsEnabled() || !isAttachedToWindow()) {
            camera.longitude = lon
            camera.latitude = lat
            camera.zoom = zoom
            cameraChanged()
            return
        }
        val fromLon: Double = camera.longitude
        val fromLat: Double = camera.latitude
        val fromZoom: Float = camera.zoom
        val deltaLon: Double = GlobeCamera.wrap(lon - fromLon)
        val flight = ValueAnimator.ofFloat(0f, 1f)
        this.flight = flight
        flight.setDuration((if (fromZoom <= 1.1f) 1800 else 680))
        flight.setInterpolator((if (interactive) FLIGHT else WELCOME_FLIGHT))
        flight.addUpdateListener({ value ->
            val t: Float = value.animatedValue as Float
            camera.longitude = GlobeCamera.wrap(fromLon + deltaLon * t)
            camera.latitude = fromLat + (lat - fromLat) * t
            camera.zoom =
                ((fromZoom * Math.pow(zoom / fromZoom.toDouble(), t.toDouble()))).toFloat()
            cameraChanged()
        })
        flight.start()
    }

    private fun cancelFlight() {
        stepTarget = Float.NaN
        if (flight != null) {
            flight?.cancel()
            flight = null
        }
    }

    override fun onDetachedFromWindow() {
        cancelFlight()
        selectionAnimation.end()
        if (awaitingFirstFrame) {
            getViewTreeObserver().unregisterFrameCommitCallback(firstFrameReady)
            awaitingFirstFrame = false
        }
        super.onDetachedFromWindow()
    }

    override fun onSizeChanged(width: Int, height: Int, oldWidth: Int, oldHeight: Int) {
        if (width <= 0 || height <= 0) return
        sky.setShader(
            LinearGradient(
                0f,
                0f,
                width.toFloat(),
                height.toFloat(),
                0xff1c2345.toInt(),
                0xff10152a.toInt(),
                Shader.TileMode.CLAMP,
            )
        )
        cameraChanged()
    }

    private fun cameraChanged() {
        // The sphere extends under the floating timeline. Aim at the unobstructed map.
        camera.update(
            if (welcomeSplit) width / 2 else width,
            Math.max(0, height - timelineInset),
            !interactive,
        )
        camera.centerY += Math.min(toolbarInset * 0.35f, getHeight() * 0.08f)
        val shader = shader
        if (shader != null && camera.radius > 0) {
            shader.setFloatUniform("center", camera.centerX, camera.centerY)
            shader.setFloatUniform("radius", camera.radius)
            shader.setFloatUniform(
                "camera",
                (camera.sinLatitude).toFloat(),
                (camera.cosLatitude).toFloat(),
                (camera.longitudeRad).toFloat(),
            )
        }
        invalidate()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val width: Int = getWidth()
        val height: Int = getHeight()
        canvas.drawRect(0f, 0f, width.toFloat(), height.toFloat(), sky)
        for (i in 0 until stars.size step 3) {
            val strength: Float = stars[i + 2]
            star.setColor(0x00d8e2ff or ((28 + strength * 71).toInt() shl 24))
            canvas.drawCircle(
                stars[i] * width,
                stars[i + 1] * height,
                density * (0.35f + strength * 0.5f),
                star,
            )
        }
        val shader = shader
        if (shader != null && camera.radius > 0) {
            canvas.drawRect(0f, 0f, width.toFloat(), height.toFloat(), earth)
            val pinOpacity: Float =
                (if (interactive) 1f else Math.max(0f, Math.min(1f, (camera.zoom - 1.5f) / 0.55f)))
            labels.draw(
                canvas,
                atlas ?: return,
                camera,
                selected,
                markerFor(selected),
                width,
                height - timelineInset,
                pinOpacity,
                previousSelection,
                selectionProgress,
            )
        }
    }

    // The platform's minimum scaling span can exceed the usable width of a narrow map.
    // Use touch slop to distinguish a deliberate pinch from two-finger panning.
    private fun updatePinch(event: MotionEvent) {
        val action = event.actionMasked
        if (event.pointerCount != 2 ||
            (action != MotionEvent.ACTION_MOVE && action != MotionEvent.ACTION_POINTER_DOWN)
        ) {
            pinchSpan = 0f
            pinching = false
            return
        }
        val span = hypot(event.getX(1) - event.getX(0), event.getY(1) - event.getY(0))
        if (span < touchSlop * 2) {
            pinchSpan = 0f
            pinching = false
            return
        }
        if (pinchSpan == 0f) {
            pinchSpan = span
            return
        }
        if (!pinching && abs(span - pinchSpan) < touchSlop * 2) return
        pinching = true
        camera.zoom = clampZoom(camera.zoom * span / pinchSpan)
        pinchSpan = span
        cameraChanged()
    }

    override fun onTouchEvent(event: MotionEvent): Boolean {
        if (!interactive) return false
        val action: Int = event.getActionMasked()
        if (action == MotionEvent.ACTION_DOWN || action == MotionEvent.ACTION_POINTER_DOWN) {
            // Stop the old flight before GestureDetector starts a new double-tap zoom.
            cancelFlight()
            getParent().requestDisallowInterceptTouchEvent(true)
        }
        updatePinch(event)
        gestures.onTouchEvent(event)
        if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {
            getParent().requestDisallowInterceptTouchEvent(false)
        }
        return true
    }

    override fun performClick(): Boolean {
        super.performClick()
        val code: String? = (if (tappedCountry != null) tappedCountry else selected)
        tappedCountry = null
        if (listener == null || code == null) return false
        listener?.accept(code)
        return true
    }

    public override fun onSaveInstanceState(): Parcelable {
        val state = Bundle()
        state.putParcelable("view", super.onSaveInstanceState())
        state.putDouble("lon", camera.longitude)
        state.putDouble("lat", camera.latitude)
        state.putFloat("zoom", camera.zoom)
        state.putString("pendingFocus", (if (interactive) pendingFocus else selected))
        state.putString("area", selectedArea)
        state.putBoolean("pendingEurope", pendingEurope)
        return state
    }

    override fun onRestoreInstanceState(parcel: Parcelable) {
        if (!(parcel is Bundle)) {
            super.onRestoreInstanceState(parcel)
            return
        }
        val state = parcel
        super.onRestoreInstanceState(state.getParcelable("view", Parcelable::class.java))
        pendingFocus = null
        pendingEurope = false
        selectedArea = state.getString("area")
        moveCamera(
            state.getDouble("lon"),
            state.getDouble("lat"),
            state.getFloat("zoom", 1f),
            false,
        )
        val focus = state.getString("pendingFocus")
        if (focus != null) focusMarket(focus, selectedArea, false)
        else if (state.getBoolean("pendingEurope")) showEurope(false)
    }

    companion object {
        private val OCEAN: Int = 0xff253861.toInt()
        private val LAND: Int = 0xff68738f.toInt()
        private val RAMP: IntArray =
            intArrayOf(0xff63dbcf.toInt(), 0xffa7b9ef.toInt(), 0xffffab80.toInt())
        const private val EUROPE_ZOOM: Float = 3.95f
        const private val MIN_ZOOM: Float = 2.6f
        const private val MAX_ZOOM: Float = 13f
        private val FLIGHT: PathInterpolator = PathInterpolator(0.31f, 0f, 0.15f, 1f)
        private val WELCOME_FLIGHT: AccelerateDecelerateInterpolator =
            AccelerateDecelerateInterpolator()
        private val ZOOM_EASING: PathInterpolator = PathInterpolator(0.2f, 0f, 0f, 1f)

        @JvmStatic
        fun priceColor(fraction: Float): Int {
            val t: Float = fraction.coerceIn(0f, 1f) * 2
            return (if (t < 1) ColorUtils.blendARGB(RAMP[0], RAMP[1], t)
            else ColorUtils.blendARGB(RAMP[1], RAMP[2], t - 1))
        }

        private fun clampZoom(zoom: Float): Float {
            return Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, zoom))
        }
    }
}
