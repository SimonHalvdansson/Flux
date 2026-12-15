package io.github.simonhalvdansson.flux

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Shader
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.LayerDrawable
import android.util.TypedValue
import android.view.Gravity
import androidx.core.content.ContextCompat
import androidx.core.graphics.ColorUtils
import java.time.Duration
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.ZonedDateTime

object GraphUtils {
    private const val LINE_WIDTH_DP: Float = 4f
    private const val STEP_LINE_WIDTH_DP: Float = 2.5f
    private const val CIRCLE_RADIUS_DP: Float = 6f
    private const val PAD_SLOP_DP: Float = 1f
    private const val EDGE_FADE_MINUTES: Float = 38f
    private const val HORIZONTAL_EASE_POWER: Float = 1.6f
    private const val GRID_LINE_WIDTH_DP: Float = 1.5f
    private const val GRID_FADE_POWER: Float = 1.6f
    private const val GRID_ALPHA: Float = 0.25f
    private const val SELECTION_DOT_RADIUS_DP: Float = 5f
    private const val SELECTION_DOT_HALO_RADIUS_DP: Float = 9f
    private const val CUBIC_SUBDIVISIONS: Int = 8
    private const val FILL_TOP_ALPHA: Int = 140

    private class GraphPalette {
        @JvmField val past: Int
        @JvmField val current: Int
        @JvmField val future: Int

        constructor(past: Int, current: Int, future: Int) {
            this.past = past
            this.current = current
            this.future = future
        }
    }

    private fun catmullRom(p0: Float, p1: Float, p2: Float, p3: Float, t: Float): Float {
        val t2: Float = t * t
        val t3: Float = t2 * t
        return 0.5f *
            ((2f * p1) +
                (-p0 + p2) * t +
                (2f * p0 - 5f * p1 + 4f * p2 - p3) * t2 +
                (-p0 + 3f * p1 - 3f * p2 + p3) * t3)
    }

    @JvmStatic
    fun createLineGraphBitmapCubic(
        context: Context,
        data: List<PriceFetcher.PriceEntry>,
        maxPrice: Double,
        widthPx: Int,
        heightPx: Int,
        now: ZonedDateTime,
    ): Bitmap {
        return createLineGraphBitmapCubic(
            context,
            data,
            maxPrice,
            widthPx,
            heightPx,
            now,
            Float.NaN,
        )
    }

    @JvmStatic
    fun createLineGraphBitmapCubic(
        context: Context,
        data: List<PriceFetcher.PriceEntry>,
        maxPrice: Double,
        widthPx: Int,
        heightPx: Int,
        now: ZonedDateTime,
        selectedFraction: Float,
    ): Bitmap {

        val bitmap: Bitmap = Bitmap.createBitmap(widthPx, heightPx, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        if (data.size < 2 || maxPrice <= 0) {
            return bitmap
        }

        val positivePalette: GraphPalette = resolvePositivePalette(context)
        val negativePalette: GraphPalette = resolveNegativePalette(context)

        val dm: android.util.DisplayMetrics = context.getResources().getDisplayMetrics()
        val lineWidthPx: Float =
            TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, LINE_WIDTH_DP, dm)
        val circleRadius: Float =
            TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, CIRCLE_RADIUS_DP, dm)
        val n: Int = data.size
        val magnitudes: FloatArray = FloatArray(n)
        for (i in 0 until n) {
            magnitudes[i] = Math.abs((data.get(i).pricePerKwh).toFloat())
        }

        var stepMinutes: Long = 60
        if (n > 1) {
            var minStep: Long = Long.MAX_VALUE
            for (i in 0 until n - 1) {
                val minutes: Long =
                    Duration.between(data.get(i).startTime, data.get(i + 1).startTime).toMinutes()
                if (minutes > 0 && minutes < minStep) {
                    minStep = minutes
                }
            }
            if (minStep != Long.MAX_VALUE) {
                stepMinutes = Math.max(1, minStep)
            }
        }

        val subdiv: Int = CUBIC_SUBDIVISIONS
        val totalPts: Int = (n - 1) * subdiv + 1

        val line = Paint(Paint.ANTI_ALIAS_FLAG)
        line.setStyle(Paint.Style.STROKE)
        line.setStrokeWidth(lineWidthPx)
        line.setStrokeCap(Paint.Cap.ROUND)

        val area = PlotArea(widthPx, heightPx, dm.density, false)
        val usableH: Float = area.height
        val stepX: Float = area.width / ((totalPts - 1)).toFloat()
        val leftX: Float = area.left
        val bottomY: Float = area.bottom

        val firstStart: ZonedDateTime =
            data.get(0).startTime.atZoneSameInstant(ZoneId.systemDefault())
        var stepsFromStart: Float =
            Duration.between(firstStart, now).toMinutes() / stepMinutes.toFloat()
        stepsFromStart = Math.max(0f, Math.min(stepsFromStart, n - 1f))
        val nowPt: Float = stepsFromStart * subdiv

        val base: Int = (Math.floor(stepsFromStart.toDouble())).toInt()
        val i0c: Int = Math.max(0, base - 1)
        val i1c: Int = base
        val i2c: Int = Math.min(n - 1, base + 1)
        val i3c: Int = Math.min(n - 1, base + 2)
        val tNow: Float = stepsFromStart - base
        val nowYVal: Float =
            catmullRom(magnitudes[i0c], magnitudes[i1c], magnitudes[i2c], magnitudes[i3c], tNow)
        val nowYClamped: Float = Math.max(0f, Math.min((maxPrice).toFloat(), nowYVal))
        val currentX: Float = leftX + (nowPt * stepX)
        val currentY: Float = bottomY - ((nowYClamped / (maxPrice).toFloat()) * usableH)
        val currentIsNegative: Boolean = isEntryNegative(data, base)

        val layerId: Int = canvas.saveLayer(0f, 0f, widthPx.toFloat(), heightPx.toFloat(), null)

        val y0c: Float = Math.max(0f, Math.min((maxPrice).toFloat(), magnitudes[0]))
        var prevX: Float = leftX
        var prevY: Float = bottomY - ((y0c / (maxPrice).toFloat()) * usableH)
        var ptIndex: Int = 1

        val fillPath = Path()
        val positiveFill: Paint = fillPaint(heightPx, positivePalette.future)
        val negativePastFill: Paint = fillPaint(heightPx, negativePalette.past)
        val negativeFutureFill: Paint = fillPaint(heightPx, negativePalette.future)

        for (i in 0 until n - 1) {
            val i0: Int = Math.max(0, i - 1)
            val i1: Int = i
            val i2: Int = i + 1
            val i3: Int = Math.min(n - 1, i + 2)
            val segmentIsNegative: Boolean = data.get(i).pricePerKwh < 0
            val segmentPastColor: Int =
                resolveLineColor(segmentIsNegative, true, positivePalette, negativePalette)
            val segmentFutureColor: Int =
                resolveLineColor(segmentIsNegative, false, positivePalette, negativePalette)
            val pastFill: Paint = (if (segmentIsNegative) negativePastFill else positiveFill)
            val futureFill: Paint = (if (segmentIsNegative) negativeFutureFill else positiveFill)

            for (s in 1..subdiv) {
                val t: Float = s / (subdiv).toFloat()
                val yInterp: Float =
                    catmullRom(magnitudes[i0], magnitudes[i1], magnitudes[i2], magnitudes[i3], t)
                val yVal: Float = Math.max(0f, Math.min((maxPrice).toFloat(), yInterp))
                val x: Float = leftX + (ptIndex * stepX)
                val yPix: Float = bottomY - ((yVal / (maxPrice).toFloat()) * usableH)

                if (prevX < currentX && x > currentX) {
                    val ratio: Float = (currentX - prevX) / (x - prevX)
                    val splitY: Float = prevY + (ratio * (yPix - prevY))
                    drawFillSegment(
                        canvas,
                        fillPath,
                        pastFill,
                        prevX,
                        prevY,
                        currentX,
                        splitY,
                        bottomY,
                    )
                    line.setColor(segmentPastColor)
                    canvas.drawLine(prevX, prevY, currentX, splitY, line)
                    drawFillSegment(
                        canvas,
                        fillPath,
                        futureFill,
                        currentX,
                        splitY,
                        x,
                        yPix,
                        bottomY,
                    )
                    line.setColor(segmentFutureColor)
                    canvas.drawLine(currentX, splitY, x, yPix, line)
                } else {
                    val segmentColor: Int =
                        (if (x <= currentX) segmentPastColor else segmentFutureColor)
                    val fill: Paint = (if (x <= currentX) pastFill else futureFill)
                    drawFillSegment(canvas, fillPath, fill, prevX, prevY, x, yPix, bottomY)
                    line.setColor(segmentColor)
                    canvas.drawLine(prevX, prevY, x, yPix, line)
                }

                prevX = x
                prevY = yPix
                ptIndex++
            }
        }

        val gridWidth: Float = GRID_LINE_WIDTH_DP * dm.density
        val grid = Paint(Paint.ANTI_ALIAS_FLAG)
        grid.setStyle(Paint.Style.STROKE)
        grid.setStrokeWidth(gridWidth)

        val gStops = 16
        val gPos: FloatArray = FloatArray(gStops)
        for (s in 0 until gStops) {
            gPos[s] = s / ((gStops - 1)).toFloat()
        }

        val stepsPerHour: Int = Math.max(1, Math.round(60f / (stepMinutes).toFloat()))
        val gridStep: Int = Math.max(1, stepsPerHour * 2)
        for (i in 0 until n step gridStep) {
            val x: Float = leftX + ((i * subdiv) * stepX)
            val yi: Float = Math.max(0f, Math.min((maxPrice).toFloat(), magnitudes[i]))
            val yTop: Float = bottomY - ((yi / (maxPrice).toFloat()) * usableH)
            val guideColor: Int =
                resolveGuideColor(
                    data.get(i).pricePerKwh < 0,
                    isEntryPast(data.get(i), now),
                    positivePalette,
                    negativePalette,
                )
            val grad =
                android.graphics.LinearGradient(
                    x,
                    bottomY,
                    x,
                    yTop,
                    withAlphaStops(guideColor, gStops),
                    gPos,
                    android.graphics.Shader.TileMode.CLAMP,
                )
            grid.setShader(grad)
            canvas.drawLine(x, bottomY, x, yTop, grid)
        }

        val circle = Paint(Paint.ANTI_ALIAS_FLAG)
        circle.setStyle(Paint.Style.FILL)
        circle.setColor(resolveCurrentColor(currentIsNegative, positivePalette, negativePalette))
        canvas.drawCircle(currentX, currentY, circleRadius, circle)

        val edgePts: Float = subdiv * (EDGE_FADE_MINUTES / (stepMinutes).toFloat())
        val edgePx: Float = Math.max(lineWidthPx, edgePts * stepX)
        val frac: Float = Math.max(0f, Math.min(0.45f, edgePx / widthPx))
        val hStops = 64
        val hColors: IntArray = IntArray(hStops)
        val hPos: FloatArray = FloatArray(hStops)
        val hPow: Float = Math.max(1f, HORIZONTAL_EASE_POWER)

        for (i in 0 until hStops) {
            val u: Float = i / ((hStops - 1)).toFloat()
            var alphaF: Float
            if (u < frac) {
                val t: Float = u / frac
                alphaF = (Math.pow(t.toDouble(), hPow.toDouble())).toFloat()
            } else if (u > 1f - frac) {
                val t: Float = (1f - u) / frac
                alphaF = (Math.pow(t.toDouble(), hPow.toDouble())).toFloat()
            } else {
                alphaF = 1f
            }
            val a: Int = Math.round(255f * Math.max(0f, Math.min(1f, alphaF)))
            hColors[i] = android.graphics.Color.argb(a, 0, 0, 0)
            hPos[i] = u
        }

        val fadeH =
            android.graphics.LinearGradient(
                0f,
                0f,
                widthPx.toFloat(),
                0f,
                hColors,
                hPos,
                android.graphics.Shader.TileMode.CLAMP,
            )

        val mask = Paint(Paint.ANTI_ALIAS_FLAG)
        mask.setShader(fadeH)
        mask.setXfermode(
            android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.DST_IN)
        )
        canvas.drawRect(0f, 0f, widthPx.toFloat(), heightPx.toFloat(), mask)

        canvas.restoreToCount(layerId)

        drawSelectionIfPresent(
            context,
            canvas,
            data,
            maxPrice,
            widthPx,
            heightPx,
            selectedFraction,
            false,
        )
        return bitmap
    }

    @JvmStatic
    fun createStepLineGraphBitmap(
        context: Context,
        data: List<PriceFetcher.PriceEntry>,
        maxPrice: Double,
        widthPx: Int,
        heightPx: Int,
    ): Bitmap {
        return createStepLineGraphBitmap(context, data, maxPrice, widthPx, heightPx, Float.NaN)
    }

    @JvmStatic
    fun createStepLineGraphBitmap(
        context: Context,
        data: List<PriceFetcher.PriceEntry>,
        maxPrice: Double,
        widthPx: Int,
        heightPx: Int,
        selectedFraction: Float,
    ): Bitmap {

        val bitmap: Bitmap = Bitmap.createBitmap(widthPx, heightPx, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        if (data.isEmpty() || maxPrice <= 0) {
            return bitmap
        }

        val dm: android.util.DisplayMetrics = context.getResources().getDisplayMetrics()
        val lineWidthPx: Float =
            TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, STEP_LINE_WIDTH_DP, dm)
        val area = PlotArea(widthPx, heightPx, dm.density, true)
        val usableW: Float = area.width
        val usableH: Float = area.height
        val leftX: Float = area.left
        val topY: Float = area.top
        val bottomY: Float = area.bottom

        val windowStart: OffsetDateTime = data.get(0).startTime
        val windowEnd: OffsetDateTime = data.get(data.size - 1).endTime
        val totalMinutes: Long = Math.max(1L, Duration.between(windowStart, windowEnd).toMinutes())
        val now: ZonedDateTime = ZonedDateTime.now(ZoneId.systemDefault())

        val colorPast: Int = ContextCompat.getColor(context, android.R.color.system_accent3_200)
        val colorCurrent: Int = ContextCompat.getColor(context, android.R.color.system_accent3_700)
        val colorFuture: Int = ContextCompat.getColor(context, android.R.color.system_accent3_500)
        val positivePalette = GraphPalette(colorPast, colorCurrent, colorFuture)
        val negativePalette: GraphPalette = resolveNegativePalette(context)

        val line = Paint(Paint.ANTI_ALIAS_FLAG)
        line.setStyle(Paint.Style.STROKE)
        line.setStrokeWidth(lineWidthPx)
        line.setStrokeCap(Paint.Cap.BUTT)
        line.setStrokeJoin(Paint.Join.MITER)

        val wholeStepPath: android.graphics.Path =
            buildStepPath(
                data,
                maxPrice,
                windowStart,
                totalMinutes,
                leftX,
                usableW,
                usableH,
                topY,
                bottomY,
            )

        for (i in 0 until data.size) {
            val entry: PriceFetcher.PriceEntry = data.get(i)
            val startFraction: Float =
                Duration.between(windowStart, entry.startTime).toMinutes() /
                    (totalMinutes).toFloat()
            val endFraction: Float =
                Duration.between(windowStart, entry.endTime).toMinutes() / (totalMinutes).toFloat()
            val startX: Float = leftX + (usableW * startFraction)
            val endX: Float = leftX + (usableW * endFraction)
            val isNegative: Boolean = entry.pricePerKwh < 0
            val start: ZonedDateTime = entry.startTime.atZoneSameInstant(ZoneId.systemDefault())
            val end: ZonedDateTime = entry.endTime.atZoneSameInstant(ZoneId.systemDefault())
            val isCurrent: Boolean = (now.isEqual(start) || now.isAfter(start)) && now.isBefore(end)
            val isPast: Boolean = now.isAfter(end)
            val segmentColor: Int =
                resolveTimelineColor(
                    isNegative,
                    isPast,
                    isCurrent,
                    positivePalette,
                    negativePalette,
                )

            line.setColor(segmentColor)
            val clipSave: Int = canvas.save()
            canvas.clipRect(startX - lineWidthPx, 0f, endX + lineWidthPx, heightPx.toFloat())
            canvas.drawPath(wholeStepPath, line)
            canvas.restoreToCount(clipSave)
        }

        drawSelectionIfPresent(
            context,
            canvas,
            data,
            maxPrice,
            widthPx,
            heightPx,
            selectedFraction,
            true,
        )
        return bitmap
    }

    private fun resolvePositivePalette(context: Context): GraphPalette {
        return GraphPalette(
            ContextCompat.getColor(context, android.R.color.system_accent3_200),
            ContextCompat.getColor(context, android.R.color.system_accent3_700),
            ContextCompat.getColor(context, android.R.color.system_accent3_500),
        )
    }

    private fun resolveNegativePalette(context: Context): GraphPalette {
        return GraphPalette(
            ContextCompat.getColor(context, R.color.bar_negative_old),
            ContextCompat.getColor(context, R.color.bar_negative_current),
            ContextCompat.getColor(context, R.color.bar_negative),
        )
    }

    private fun resolveTimelineColor(
        isNegative: Boolean,
        isPast: Boolean,
        isCurrent: Boolean,
        positivePalette: GraphPalette,
        negativePalette: GraphPalette,
    ): Int {
        val palette: GraphPalette = (if (isNegative) negativePalette else positivePalette)
        if (isCurrent) {
            return palette.current
        }
        return (if (isPast) palette.past else palette.future)
    }

    private fun resolveGuideColor(
        isNegative: Boolean,
        isPast: Boolean,
        positivePalette: GraphPalette,
        negativePalette: GraphPalette,
    ): Int {
        return resolveEffectColor(isNegative, isPast, positivePalette, negativePalette)
    }

    private fun resolveLineColor(
        isNegative: Boolean,
        isPast: Boolean,
        positivePalette: GraphPalette,
        negativePalette: GraphPalette,
    ): Int {
        val palette: GraphPalette = (if (isNegative) negativePalette else positivePalette)
        return (if (isPast) palette.past else palette.future)
    }

    private fun resolveCurrentColor(
        isNegative: Boolean,
        positivePalette: GraphPalette,
        negativePalette: GraphPalette,
    ): Int {
        return ((if (isNegative) negativePalette else positivePalette)).current
    }

    private fun resolveStepGuideColor(
        isNegative: Boolean,
        isPast: Boolean,
        positivePalette: GraphPalette,
        negativePalette: GraphPalette,
    ): Int {
        val palette: GraphPalette = (if (isNegative) negativePalette else positivePalette)
        return (if (isPast) palette.past else palette.future)
    }

    private fun resolveEffectColor(
        isNegative: Boolean,
        isPast: Boolean,
        positivePalette: GraphPalette,
        negativePalette: GraphPalette,
    ): Int {
        if (!isNegative) {
            return positivePalette.future
        }
        return (if (isPast) negativePalette.past else negativePalette.future)
    }

    private fun isEntryNegative(data: List<PriceFetcher.PriceEntry>, index: Int): Boolean {
        if (data.isEmpty()) {
            return false
        }
        val safeIndex: Int = Math.max(0, Math.min(data.size - 1, index))
        return data.get(safeIndex).pricePerKwh < 0
    }

    private fun isEntryPast(entry: PriceFetcher.PriceEntry, now: ZonedDateTime): Boolean {
        val end: ZonedDateTime = entry.endTime.atZoneSameInstant(ZoneId.systemDefault())
        return now.isAfter(end)
    }

    private fun withAlphaStops(color: Int, stops: Int): IntArray {
        val colors: IntArray = IntArray(stops)
        val alphaPower: Float = Math.max(1f, GRID_FADE_POWER)
        for (i in 0 until stops) {
            val tt: Float = i / ((stops - 1)).toFloat()
            val a: Float = (Math.pow(1.0 - tt, alphaPower.toDouble())).toFloat()
            val alpha: Int = Math.round(255f * GRID_ALPHA * a)
            colors[i] = ColorUtils.setAlphaComponent(color, alpha)
        }
        return colors
    }

    private fun buildStepPath(
        data: List<PriceFetcher.PriceEntry>,
        maxPrice: Double,
        windowStart: OffsetDateTime,
        totalMinutes: Long,
        leftX: Float,
        usableW: Float,
        usableH: Float,
        topY: Float,
        bottomY: Float,
    ): android.graphics.Path {
        val path = android.graphics.Path()
        for (i in 0 until data.size) {
            val entry: PriceFetcher.PriceEntry = data.get(i)
            val startFraction: Float =
                Duration.between(windowStart, entry.startTime).toMinutes() /
                    (totalMinutes).toFloat()
            val endFraction: Float =
                Duration.between(windowStart, entry.endTime).toMinutes() / (totalMinutes).toFloat()
            val startX: Float = leftX + (usableW * startFraction)
            val endX: Float = leftX + (usableW * endFraction)
            var y: Float =
                bottomY -
                    (((Math.abs(entry.pricePerKwh)).toFloat() / (maxPrice).toFloat()) * usableH)
            y = Math.max(topY, Math.min(bottomY, y))
            if (i == 0) {
                path.moveTo(startX, y)
            } else {
                path.lineTo(startX, y)
            }
            path.lineTo(endX, y)
        }
        return path
    }

    private fun fillPaint(height: Int, color: Int): Paint {
        val fill = Paint(Paint.ANTI_ALIAS_FLAG)
        fill.setShader(
            LinearGradient(
                0f,
                0f,
                0f,
                height.toFloat(),
                ColorUtils.setAlphaComponent(color, FILL_TOP_ALPHA),
                ColorUtils.setAlphaComponent(color, 0),
                Shader.TileMode.CLAMP,
            )
        )
        return fill
    }

    private fun drawFillSegment(
        canvas: Canvas,
        path: Path,
        paint: Paint,
        startX: Float,
        startY: Float,
        endX: Float,
        endY: Float,
        bottomY: Float,
    ) {
        path.rewind()
        path.moveTo(startX, bottomY)
        path.lineTo(startX, startY)
        path.lineTo(endX, endY)
        path.lineTo(endX, bottomY)
        path.close()
        canvas.drawPath(path, paint)
    }

    private class PlotArea {
        @JvmField val left: Float
        @JvmField val top: Float
        @JvmField val bottom: Float
        @JvmField val width: Float
        @JvmField val height: Float

        constructor(widthPx: Int, heightPx: Int, density: Float, stepped: Boolean) {
            val lineWidth: Float = (if (stepped) STEP_LINE_WIDTH_DP else LINE_WIDTH_DP)
            left = (lineWidth / 2f + PAD_SLOP_DP) * density
            top =
                (if (stepped) left else Math.max(left, (CIRCLE_RADIUS_DP + PAD_SLOP_DP) * density))
            bottom = heightPx - left
            width = Math.max(1f, widthPx - 2f * left)
            height = Math.max(1f, bottom - top)
        }
    }

    private fun drawSelectionIfPresent(
        context: Context,
        canvas: Canvas,
        entries: List<PriceFetcher.PriceEntry>,
        maxPrice: Double,
        width: Int,
        height: Int,
        fraction: Float,
        stepped: Boolean,
    ) {
        if (!java.lang.Float.isFinite(fraction) || entries.isEmpty()) return
        val marker = SelectionMarker(context, entries, maxPrice, stepped)
        if (marker.moveTo(fraction, width, height)) marker.draw(canvas)
    }

    /**
     * A drag moves one drawable over the unchanged graph. Stepped interval edges use bitmap
     * coordinates.
     */
    class SelectionMarker : LayerDrawable {
        private val entries: List<PriceFetcher.PriceEntry>
        private val maxPrice: Double
        private val density: Float
        private val halo: Int
        private val positive: GraphPalette
        private val negative: GraphPalette
        private var current: GraphPalette? = null
        private val starts: FloatArray
        private val ends: FloatArray
        private var area: PlotArea? = null
        private var plotWidth: Int = 0
        private var plotHeight: Int = 0

        constructor(
            context: Context,
            entries: List<PriceFetcher.PriceEntry>,
            maxPrice: Double,
            stepped: Boolean,
        ) : super(arrayOf(circle(0), circle(0))) {

            this.entries = entries
            this.maxPrice = maxPrice
            density = context.getResources().getDisplayMetrics().density
            positive = resolvePositivePalette(context)
            negative = resolveNegativePalette(context)
            val dot: Int = Math.max(1, Math.round(2 * SELECTION_DOT_RADIUS_DP * density))
            halo = Math.max(1, Math.round(2 * SELECTION_DOT_HALO_RADIUS_DP * density))
            setLayerGravity(1, Gravity.CENTER)
            setLayerSize(1, dot, dot)
            if (stepped) {
                starts = FloatArray(entries.size)
                ends = FloatArray(entries.size)
                val start: OffsetDateTime = entries.get(0).startTime
                val minutes: Long =
                    Math.max(
                        1,
                        Duration.between(start, entries.get(entries.size - 1).endTime).toMinutes(),
                    )
                for (i in 0 until entries.size) {
                    starts[i] =
                        Duration.between(start, entries.get(i).startTime).toMinutes() /
                            (minutes).toFloat()
                    ends[i] =
                        Duration.between(start, entries.get(i).endTime).toMinutes() /
                            (minutes).toFloat()
                }
            } else {
                starts = floatArrayOf()
                ends = floatArrayOf()
            }
        }

        fun moveTo(fraction: Float, width: Int, height: Int): Boolean {
            val stepped: Boolean = starts.isNotEmpty()
            if ((!stepped && entries.size < 2) || maxPrice <= 0 || width <= 0 || height <= 0)
                return false
            if (area == null || plotWidth != width || plotHeight != height) {
                plotWidth = width
                plotHeight = height
                area = PlotArea(width, height, density, stepped)
            }
            val fraction = Math.max(0f, Math.min(1f, fraction))
            var index: Int
            var level: Float
            if (stepped) {
                index = 0
                while (index + 1 < ends.size && fraction >= ends[index]) index++
                if (fraction < starts[index]) return false
                level =
                    Math.min(
                        (maxPrice).toFloat(),
                        (Math.abs(entries.get(index).pricePerKwh)).toFloat(),
                    )
            } else {
                val position: Float = fraction * (entries.size - 1)
                index = (position).toInt()
                val last: Int = entries.size - 1
                val p0: Float =
                    (Math.abs(entries.get(Math.max(0, index - 1)).pricePerKwh)).toFloat()
                val p1: Float = (Math.abs(entries.get(index).pricePerKwh)).toFloat()
                val p2: Float =
                    (Math.abs(entries.get(Math.min(last, index + 1)).pricePerKwh)).toFloat()
                val p3: Float =
                    (Math.abs(entries.get(Math.min(last, index + 2)).pricePerKwh)).toFloat()
                // Interpolate the two actual samples on either side of the tap just as the bitmap
                // does.
                val sample: Float = (position - index) * CUBIC_SUBDIVISIONS
                val lower: Int = (sample).toInt()
                val first: Float =
                    Math.max(
                        0f,
                        Math.min(
                            (maxPrice).toFloat(),
                            catmullRom(p0, p1, p2, p3, lower / (CUBIC_SUBDIVISIONS).toFloat()),
                        ),
                    )
                val next: Float =
                    Math.max(
                        0f,
                        Math.min(
                            (maxPrice).toFloat(),
                            catmullRom(
                                p0,
                                p1,
                                p2,
                                p3,
                                (lower + 1) / (CUBIC_SUBDIVISIONS).toFloat(),
                            ),
                        ),
                    )
                level = first + (next - first) * (sample - lower)
            }

            val palette: GraphPalette =
                (if (entries.get(index).pricePerKwh < 0) negative else positive)
            if (palette != current) {
                current = palette
                ((getDrawable(0) as GradientDrawable)).setColor(
                    ColorUtils.setAlphaComponent(palette.current, 96)
                )
                ((getDrawable(1) as GradientDrawable)).setColor(palette.future)
            }
            val area = checkNotNull(area)
            val left: Int = Math.round(area.left + area.width * fraction - halo / 2f)
            val top: Int =
                Math.round(area.bottom - level / (maxPrice).toFloat() * area.height - halo / 2f)
            setBounds(left, top, left + halo, top + halo)
            invalidateSelf()
            return true
        }
    }

    private fun circle(color: Int): Drawable {
        val shape = GradientDrawable()
        shape.setShape(GradientDrawable.OVAL)
        shape.setColor(color)
        return shape
    }
}
