package io.github.simonhalvdansson.flux

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Typeface
import android.util.TypedValue
import java.util.ArrayList
import java.util.HashMap

/** Labels are also touch targets, including in markets that are smaller than a fingertip. */
class GlobeLabels {
    private class Tag {
        @JvmField val rect: RectF = RectF()
        @JvmField var country: String? = null
    }

    private val paint: Paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val captions: MutableMap<String, String> = HashMap()
    private val tags: ArrayList<Tag> = ArrayList()
    private val xy: FloatArray = FloatArray(2)
    private val candidate: RectF = RectF()
    private val density: Float
    private val welcomeTextSize: Float
    private val priceTextSize: Float
    private val markerTypeface: Typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
    private val priceTypeface: Typeface
    private var topInset: Int = 0
    private var count: Int = 0
    private var controlBounds: Array<out Rect> = emptyArray()

    constructor(context: Context) {
        density = context.getResources().getDisplayMetrics().density
        welcomeTextSize =
            TypedValue.applyDimension(
                TypedValue.COMPLEX_UNIT_SP,
                11f,
                context.getResources().getDisplayMetrics(),
            )
        priceTextSize =
            TypedValue.applyDimension(
                TypedValue.COMPLEX_UNIT_SP,
                9.5f,
                context.getResources().getDisplayMetrics(),
            )
        priceTypeface =
            Typeface.create(
                context.getResources().getFont(R.font.google_sans_flex_rounded),
                600,
                false,
            )
    }

    fun setTopInset(pixels: Int) {
        topInset = pixels
    }

    fun setControlBounds(bounds: Array<out Rect>) {
        controlBounds = bounds
    }

    fun setValues(values: Map<String, String>) {
        captions.clear()
        for (entry in values.entries) {
            captions.put(entry.key, entry.key + " " + entry.value)
        }
    }

    fun draw(
        canvas: Canvas,
        atlas: GlobeAtlas,
        camera: GlobeCamera,
        selected: String?,
        focus: GlobeAtlas.Location?,
        width: Int,
        height: Int,
        pinOpacity: Float,
    ) {
        count = 0
        paint.setTextSize((if (captions.isEmpty()) welcomeTextSize else priceTextSize))
        paint.setTypeface((if (captions.isEmpty()) markerTypeface else priceTypeface))
        if (focus != null && pinOpacity > 0f)
            drawTag(canvas, camera, focus, true, width, height, pinOpacity)
        if (camera.zoom < 1.75f || captions.isEmpty()) return
        for (country in atlas.countries.values) {
            if (!country.code.equals(selected) && captions.containsKey(country.code)) {
                drawTag(canvas, camera, country, false, width, height, 1f)
            }
        }
    }

    private fun drawTag(
        canvas: Canvas,
        camera: GlobeCamera,
        country: GlobeAtlas.Location,
        selected: Boolean,
        width: Int,
        height: Int,
        opacity: Float,
    ) {
        if (!camera.project(country, xy)) return
        val x: Float = xy[0]
        val y: Float = xy[1]
        val inset: Float = 4 * density
        if (x < inset || x > width - inset || y < topInset + inset || y > height - inset) return
        val caption: String = captions.getOrDefault(country.code, country.code)
        val halfWidth: Float =
            paint.measureText(caption) / 2 + ((if (selected) 6f else 3.5f)) * density
        val halfHeight: Float =
            (paint.descent() - paint.ascent()) / 2 + ((if (selected) 2.5f else 1f)) * density
        var cx: Float = Math.max(inset + halfWidth, Math.min(width - inset - halfWidth, x))
        var cy: Float = (if (selected) y - 11 * density - halfHeight else y)
        if (selected && cy - halfHeight < topInset + inset) cy = y + 11 * density + halfHeight
        candidate.set(
            cx - halfWidth - inset,
            cy - halfHeight - inset,
            cx + halfWidth + inset,
            cy + halfHeight + inset,
        )
        val obstruction = intersectingControl()
        if (obstruction != null) {
            if (!placeBeside(obstruction, width, height)) return
            cx = candidate.centerX()
            cy = candidate.centerY()
        }
        if (!selected) {
            if (candidate.top < topInset || candidate.bottom > height) return
            if (overlapsLabel()) return
        }
        if (count == tags.size) tags.add(Tag())
        val tag: Tag = tags.get(count++)
        tag.country = country.code
        tag.rect.set(cx - halfWidth, cy - halfHeight, cx + halfWidth, cy + halfHeight)
        if (selected) {
            setColor(0x45303e62, opacity)
            canvas.drawCircle(x, y, 9 * density, paint)
            setColor(0xffeffffa.toInt(), opacity)
            paint.setStyle(Paint.Style.STROKE)
            paint.setStrokeWidth(1.35f * density)
            canvas.drawCircle(x, y, 6 * density, paint)
            paint.setStyle(Paint.Style.FILL)
            canvas.drawCircle(x, y, 2.65f * density, paint)
        }
        setColor((if (selected) 0xffedfff9.toInt() else 0xe82a354f.toInt()), opacity)
        canvas.drawRoundRect(tag.rect, halfHeight, halfHeight, paint)
        setColor((if (selected) 0xff173338.toInt() else 0xfff3f5ff.toInt()), opacity)
        canvas.drawText(
            caption,
            cx - paint.measureText(caption) / 2,
            cy - (paint.descent() + paint.ascent()) / 2,
            paint,
        )
    }

    private fun intersectingControl(): Rect? {
        for (bounds in controlBounds) {
            if (
                !bounds.isEmpty() &&
                    candidate.intersects(
                        bounds.left.toFloat(),
                        bounds.top.toFloat(),
                        bounds.right.toFloat(),
                        bounds.bottom.toFloat(),
                    )
            ) {
                return bounds
            }
        }
        return null
    }

    private fun overlapsLabel(): Boolean {
        for (i in 0 until count) {
            if (RectF.intersects(candidate, tags.get(i).rect)) return true
        }
        return false
    }

    private fun placeBeside(control: Rect, width: Int, height: Int): Boolean {
        val dx: Float =
            (if (candidate.centerX() < control.exactCenterX()) control.left - candidate.right
            else control.right - candidate.left)
        val dy: Float =
            (if (candidate.centerY() < control.exactCenterY()) control.top - candidate.bottom
            else control.bottom - candidate.top)
        if (Math.abs(dx) < Math.abs(dy)) {
            return tryOffset(dx, 0f, width, height) || tryOffset(0f, dy, width, height)
        }
        return tryOffset(0f, dy, width, height) || tryOffset(dx, 0f, width, height)
    }

    private fun tryOffset(dx: Float, dy: Float, width: Int, height: Int): Boolean {
        if (Math.abs(dx) + Math.abs(dy) > 16 * density) return false
        candidate.offset(dx, dy)
        if (
            candidate.left >= 0 &&
                candidate.right <= width &&
                candidate.top >= topInset &&
                candidate.bottom <= height &&
                intersectingControl() == null &&
                !overlapsLabel()
        )
            return true
        candidate.offset(-dx, -dy)
        return false
    }

    private fun setColor(color: Int, opacity: Float) {
        paint.setColor(color)
        if (opacity < 1f) paint.setAlpha(Math.round(paint.getAlpha() * opacity))
    }

    fun hit(x: Float, y: Float): String? {
        for (i in 0 until count) {
            val tag: Tag = tags.get(i)
            if (tag.rect.contains(x, y)) return tag.country
        }
        return null
    }
}
