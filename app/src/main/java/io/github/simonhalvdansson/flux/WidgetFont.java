package io.github.simonhalvdansson.flux;

import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Typeface;
import android.graphics.text.PositionedGlyphs;
import android.graphics.text.TextRunShaper;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.TypefaceSpan;
import android.view.View;
import android.view.ViewGroup;
import android.widget.RemoteViews;
import android.widget.TextView;

import java.io.File;
import java.util.Arrays;

/** Uses the installed rounded Flex preset when available, preserving existing fonts otherwise. */
final class WidgetFont {
    private static final String ROUNDED_FAMILY = "variable-body-medium-emphasized";
    private static final String OUTLINE_SAMPLE = "Hamburgefontsiv 0123456789 AaGgQq";

    // Font availability is stable for this process; avoid shaping probes on every widget row.
    private static final class ResolvedFont {
        static final boolean AVAILABLE = isRoundedGoogleSansFlex();
    }

    private WidgetFont() {
    }

    static String familyName() {
        return ResolvedFont.AVAILABLE ? ROUNDED_FAMILY : "sans-serif";
    }

    static void setText(RemoteViews views, int viewId, CharSequence text) {
        if (!ResolvedFont.AVAILABLE || text == null || text.length() == 0) {
            views.setTextViewText(viewId, text);
            return;
        }
        SpannableString styledText = new SpannableString(text);
        // A family-name span survives RemoteViews parceling and retains the TextView's bold style.
        styledText.setSpan(new TypefaceSpan(ROUNDED_FAMILY), 0, styledText.length(),
                Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        views.setTextViewText(viewId, styledText);
    }

    static void applyToPreview(View view) {
        if (!ResolvedFont.AVAILABLE) {
            return;
        }
        if (view instanceof TextView) {
            TextView textView = (TextView) view;
            Typeface current = textView.getTypeface();
            int style = current == null ? Typeface.NORMAL : current.getStyle();
            textView.setTypeface(Typeface.create(ROUNDED_FAMILY, style));
        } else if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                applyToPreview(group.getChildAt(i));
            }
        }
    }

    private static boolean isRoundedGoogleSansFlex() {
        // Ported from Harmonic-HN's WidgetSystemFont: OEMs can assign other fonts to this name.
        try {
            for (int style : new int[]{Typeface.NORMAL, Typeface.BOLD}) {
                Paint candidate = new Paint();
                candidate.setTypeface(Typeface.create(ROUNDED_FAMILY, style));
                candidate.setTextSize(32f);
                PositionedGlyphs glyphs = TextRunShaper.shapeTextRun(
                        "Aa", 0, 2, 0, 2, 0f, 0f, false, candidate);
                if (glyphs.glyphCount() == 0) {
                    return false;
                }
                File fontFile = glyphs.getFont(0).getFile();
                if (fontFile == null || !fontFile.getName().startsWith("GoogleSansFlex")) {
                    return false;
                }
                // Font axes can be empty for a system preset. Compare actual outlines instead.
                // Pixel's preset uses optical size 14 and weights 500/800 for normal/bold.
                float[] rounded = referenceOutline(style, 100);
                if (Arrays.equals(rounded, referenceOutline(style, 0))
                        || !Arrays.equals(rounded, outline(candidate))) {
                    return false;
                }
            }
            return true;
        } catch (RuntimeException ignored) {
            // A device-specific font probe failure must not prevent widget updates.
            return false;
        }
    }

    private static float[] referenceOutline(int style, int roundness) {
        Paint paint = new Paint();
        paint.setTypeface(Typeface.create("google-sans-flex", Typeface.NORMAL));
        paint.setTextSize(32f);
        paint.setFontVariationSettings("'wght' " + (style == Typeface.BOLD ? 800 : 500)
                + ", 'wdth' 100, 'GRAD' 0, 'opsz' 14, 'slnt' 0, 'ROND' " + roundness);
        return outline(paint);
    }

    private static float[] outline(Paint paint) {
        Path path = new Path();
        paint.getTextPath(OUTLINE_SAMPLE, 0, OUTLINE_SAMPLE.length(), 0f, 0f, path);
        return path.approximate(0.01f);
    }
}
