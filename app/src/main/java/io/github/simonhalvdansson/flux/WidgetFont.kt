package io.github.simonhalvdansson.flux

import android.graphics.Paint
import android.graphics.Path
import android.graphics.Typeface
import android.graphics.text.PositionedGlyphs
import android.graphics.text.TextRunShaper
import java.util.Arrays

/** Uses the installed rounded Flex preset when available, preserving existing fonts otherwise. */
object WidgetFont {
    const private val ROUNDED_FAMILY: String = "variable-body-medium-emphasized"
    const private val OUTLINE_SAMPLE: String = "Hamburgefontsiv 0123456789 AaGgQq"

    // Font availability is stable for this process; avoid shaping probes on every widget row.
    private class ResolvedFont {
        companion object {
            @JvmField val AVAILABLE: Boolean = isRoundedGoogleSansFlex()
        }
    }

    @JvmStatic
    fun familyName(): String {
        return (if (ResolvedFont.AVAILABLE) ROUNDED_FAMILY else "sans-serif")
    }

    private fun isRoundedGoogleSansFlex(): Boolean {
        // Ported from Harmonic-HN's WidgetSystemFont: OEMs can assign other fonts to this name.
        try {
            for (style in intArrayOf(Typeface.NORMAL, Typeface.BOLD)) {
                val candidate = Paint()
                candidate.setTypeface(Typeface.create(ROUNDED_FAMILY, style))
                candidate.setTextSize(32f)
                val glyphs: PositionedGlyphs =
                    TextRunShaper.shapeTextRun(
                        "Aa",
                        0,
                        2,
                        0,
                        2,
                        0f,
                        0f,
                        false,
                        candidate,
                    )
                if (glyphs.glyphCount() == 0) {
                    return false
                }
                val fontFile = glyphs.getFont(0).getFile()
                if (fontFile == null || !fontFile.getName().startsWith("GoogleSansFlex")) {
                    return false
                }
                // Font axes can be empty for a system preset. Compare actual outlines instead.
                // Pixel's preset uses optical size 14 and weights 500/800 for normal/bold.
                val rounded: FloatArray = referenceOutline(style, 100)
                if (
                    Arrays.equals(rounded, referenceOutline(style, 0)) ||
                        !Arrays.equals(rounded, outline(candidate))
                ) {
                    return false
                }
            }
            return true
        } catch (ignored: RuntimeException) {
            // A device-specific font probe failure must not prevent widget updates.
            return false
        }
    }

    private fun referenceOutline(style: Int, roundness: Int): FloatArray {
        val paint = Paint()
        paint.setTypeface(Typeface.create("google-sans-flex", Typeface.NORMAL))
        paint.setTextSize(32f)
        paint.setFontVariationSettings(
            "'wght' " +
                ((if (style == Typeface.BOLD) 800 else 500)) +
                ", 'wdth' 100, 'GRAD' 0, 'opsz' 14, 'slnt' 0, 'ROND' " +
                roundness
        )
        return outline(paint)
    }

    private fun outline(paint: Paint): FloatArray {
        val path = Path()
        paint.getTextPath(OUTLINE_SAMPLE, 0, OUTLINE_SAMPLE.length, 0f, 0f, path)
        return path.approximate(0.01f)
    }
}
