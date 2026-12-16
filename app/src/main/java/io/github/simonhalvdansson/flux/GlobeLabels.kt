package io.github.simonhalvdansson.flux

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Typeface
import android.util.TypedValue
import androidx.core.graphics.ColorUtils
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
    private val zoneOwners = RegionConfig.getCountries().filter { it.hasMultipleAreas() }
        .associate { country -> country.getCode() to country.getAreas().map { it.getCode() } }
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
        previousSelection: String?,
        selectionProgress: Float,
    ) {
        count = 0
        paint.setTextSize((if (captions.isEmpty()) welcomeTextSize else priceTextSize))
        paint.setTypeface((if (captions.isEmpty()) markerTypeface else priceTypeface))
        val zones = camera.zoom >= 5.1f && captions.isNotEmpty()
        fun drawMarket(code: String, location: GlobeAtlas.Location, emphasis: Float, opacity: Float) {
            val areas = if (zones) zoneOwners[code] else null
            if (areas != null && areas.any { it in atlas.zoneCenters }) {
                for (area in areas) {
                    val zone = atlas.zoneCenters[area] ?: continue
                    drawTag(canvas, camera, zone, emphasis, width, height, opacity, code)
                }
            } else {
                drawTag(canvas, camera, location, emphasis, width, height, opacity)
            }
        }
        if (focus != null && pinOpacity > 0f)
            drawMarket(focus.code, focus, selectionProgress, pinOpacity)
        if (camera.zoom < 1.75f || captions.isEmpty()) return
        for (country in atlas.countries.values) {
            if (country.code != selected && (country.code in captions || zones && country.code in zoneOwners)) {
                val emphasis = if (country.code == previousSelection) 1f - selectionProgress else 0f
                drawMarket(country.code, country, emphasis, 1f)
            }
        }
    }

    private fun drawTag(
        canvas: Canvas,
        camera: GlobeCamera,
        country: GlobeAtlas.Location,
        emphasis: Float,
        width: Int,
        height: Int,
        opacity: Float,
        owner: String = country.code,
    ) {
        if (!camera.project(country, xy)) return
        val x: Float = xy[0]
        val y: Float = xy[1]
        val inset: Float = 4 * density
        if (x < inset || x > width - inset || y < topInset + inset || y > height - inset) return
        val caption: String = captions.getOrDefault(country.code, country.code)
        val halfWidth: Float =
            paint.measureText(caption) / 2 + (3.5f + 2.5f * emphasis) * density
        val halfHeight: Float =
            (paint.descent() - paint.ascent()) / 2 + (1f + 1.5f * emphasis) * density
        var cx: Float = Math.max(inset + halfWidth, Math.min(width - inset - halfWidth, x))
        val zone = owner != country.code
        val lift = if (zone) 0f else 11 * density + halfHeight
        val below = y - lift - halfHeight < topInset + inset
        var cy = y + (if (below) lift else -lift) * emphasis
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
        if (zone || emphasis == 0f) {
            if (candidate.top < topInset || candidate.bottom > height) return
            if (overlapsLabel()) return
        }
        if (count == tags.size) tags.add(Tag())
        val tag: Tag = tags.get(count++)
        tag.country = owner
        tag.rect.set(cx - halfWidth, cy - halfHeight, cx + halfWidth, cy + halfHeight)
        if (!zone && emphasis > 0f) {
            setColor(0x45303e62, opacity * emphasis)
            canvas.drawCircle(x, y, 9 * density, paint)
            setColor(0xffeffffa.toInt(), opacity * emphasis)
            paint.setStyle(Paint.Style.STROKE)
            paint.setStrokeWidth(1.35f * density)
            canvas.drawCircle(x, y, 6 * density, paint)
            paint.setStyle(Paint.Style.FILL)
            canvas.drawCircle(x, y, 2.65f * density, paint)
        }
        setColor(ColorUtils.blendARGB(0xe82a354f.toInt(), 0xffedfff9.toInt(), emphasis), opacity)
        canvas.drawRoundRect(tag.rect, halfHeight, halfHeight, paint)
        setColor(ColorUtils.blendARGB(0xfff3f5ff.toInt(), 0xff173338.toInt(), emphasis), opacity)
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
