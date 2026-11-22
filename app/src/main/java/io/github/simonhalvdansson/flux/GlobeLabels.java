package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.util.TypedValue;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;

/** Labels are also touch targets, including in markets that are smaller than a fingertip. */
final class GlobeLabels {
    private static final class Tag {
        final RectF rect = new RectF();
        String country;
    }

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Map<String, String> captions = new HashMap<>();
    private final ArrayList<Tag> tags = new ArrayList<>();
    private final float[] xy = new float[2];
    private final RectF candidate = new RectF();
    private final float density;
    private final float welcomeTextSize;
    private final float priceTextSize;
    private final Typeface markerTypeface = Typeface.create("sans-serif-medium", Typeface.NORMAL);
    private final Typeface priceTypeface;
    private int topInset;
    private int count;
    private Rect[] controlBounds = new Rect[0];

    GlobeLabels(Context context) {
        density = context.getResources().getDisplayMetrics().density;
        welcomeTextSize = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, 11,
                context.getResources().getDisplayMetrics());
        priceTextSize = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, 9.5f,
                context.getResources().getDisplayMetrics());
        priceTypeface = Typeface.create(context.getResources().getFont(R.font.google_sans_flex_rounded), 600, false);
    }

    void setTopInset(int pixels) {
        topInset = pixels;
    }

    void setControlBounds(Rect[] bounds) {
        controlBounds = bounds;
    }

    void setValues(Map<String, String> values) {
        captions.clear();
        for (Map.Entry<String, String> entry : values.entrySet()) {
            captions.put(entry.getKey(), entry.getKey() + " " + entry.getValue());
        }
    }

    void draw(Canvas canvas, GlobeAtlas atlas, GlobeCamera camera, String selected,
              GlobeAtlas.Location focus, int width, int height, float pinOpacity) {
        count = 0;
        paint.setTextSize(captions.isEmpty() ? welcomeTextSize : priceTextSize);
        paint.setTypeface(captions.isEmpty() ? markerTypeface : priceTypeface);
        if (focus != null && pinOpacity > 0f) drawTag(canvas, camera, focus, true, width, height, pinOpacity);
        if (camera.zoom < 1.75f || captions.isEmpty()) return;
        for (GlobeAtlas.Country country : atlas.countries.values()) {
            if (!country.code.equals(selected) && captions.containsKey(country.code)) {
                drawTag(canvas, camera, country, false, width, height, 1f);
            }
        }
    }

    private void drawTag(Canvas canvas, GlobeCamera camera, GlobeAtlas.Location country,
                         boolean selected, int width, int height, float opacity) {
        if (!camera.project(country, xy)) return;
        float x = xy[0];
        float y = xy[1];
        float inset = 4 * density;
        if (x < inset || x > width - inset || y < topInset + inset || y > height - inset) return;
        String caption = captions.getOrDefault(country.code, country.code);
        float halfWidth = paint.measureText(caption) / 2 + (selected ? 6 : 3.5f) * density;
        float halfHeight = (paint.descent() - paint.ascent()) / 2 + (selected ? 2.5f : 1) * density;
        float cx = Math.max(inset + halfWidth, Math.min(width - inset - halfWidth, x));
        float cy = selected ? y - 11 * density - halfHeight : y;
        if (selected && cy - halfHeight < topInset + inset) cy = y + 11 * density + halfHeight;
        candidate.set(cx - halfWidth - inset, cy - halfHeight - inset,
                cx + halfWidth + inset, cy + halfHeight + inset);
        Rect obstruction = intersectingControl();
        if (obstruction != null) {
            if (!placeBeside(obstruction, width, height)) return;
            cx = candidate.centerX();
            cy = candidate.centerY();
        }
        if (!selected) {
            if (candidate.top < topInset || candidate.bottom > height) return;
            if (overlapsLabel()) return;
        }
        if (count == tags.size()) tags.add(new Tag());
        Tag tag = tags.get(count++);
        tag.country = country.code;
        tag.rect.set(cx - halfWidth, cy - halfHeight, cx + halfWidth, cy + halfHeight);
        if (selected) {
            setColor(0x45303e62, opacity);
            canvas.drawCircle(x, y, 9 * density, paint);
            setColor(0xffeffffa, opacity);
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(1.35f * density);
            canvas.drawCircle(x, y, 6 * density, paint);
            paint.setStyle(Paint.Style.FILL);
            canvas.drawCircle(x, y, 2.65f * density, paint);
        }
        setColor(selected ? 0xffedfff9 : 0xe82a354f, opacity);
        canvas.drawRoundRect(tag.rect, halfHeight, halfHeight, paint);
        setColor(selected ? 0xff173338 : 0xfff3f5ff, opacity);
        canvas.drawText(caption, cx - paint.measureText(caption) / 2,
                cy - (paint.descent() + paint.ascent()) / 2, paint);
    }

    private Rect intersectingControl() {
        for (Rect bounds : controlBounds) {
            if (!bounds.isEmpty() && candidate.intersects(bounds.left, bounds.top, bounds.right, bounds.bottom)) {
                return bounds;
            }
        }
        return null;
    }

    private boolean overlapsLabel() {
        for (int i = 0; i < count; i++) {
            if (RectF.intersects(candidate, tags.get(i).rect)) return true;
        }
        return false;
    }

    private boolean placeBeside(Rect control, int width, int height) {
        float dx = candidate.centerX() < control.exactCenterX()
                ? control.left - candidate.right : control.right - candidate.left;
        float dy = candidate.centerY() < control.exactCenterY()
                ? control.top - candidate.bottom : control.bottom - candidate.top;
        if (Math.abs(dx) < Math.abs(dy)) {
            return tryOffset(dx, 0, width, height) || tryOffset(0, dy, width, height);
        }
        return tryOffset(0, dy, width, height) || tryOffset(dx, 0, width, height);
    }

    private boolean tryOffset(float dx, float dy, int width, int height) {
        if (Math.abs(dx) + Math.abs(dy) > 16 * density) return false;
        candidate.offset(dx, dy);
        if (candidate.left >= 0 && candidate.right <= width && candidate.top >= topInset
                && candidate.bottom <= height && intersectingControl() == null && !overlapsLabel()) return true;
        candidate.offset(-dx, -dy);
        return false;
    }

    private void setColor(int color, float opacity) {
        paint.setColor(color);
        if (opacity < 1f) paint.setAlpha(Math.round(paint.getAlpha() * opacity));
    }

    String hit(float x, float y) {
        for (int i = 0; i < count; i++) {
            Tag tag = tags.get(i);
            if (tag.rect.contains(x, y)) return tag.country;
        }
        return null;
    }
}
