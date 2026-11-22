package io.github.simonhalvdansson.flux;

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.util.AttributeSet;
import android.view.View;
import android.view.animation.PathInterpolator;

import com.google.android.material.color.MaterialColors;

import java.time.Instant;
import java.util.List;

/** A compact strip of remaining published prices, with the selected run underlined. */
public final class PlannerTimelineView extends View {
    private static final PathInterpolator MOTION = new PathInterpolator(.2f, 0f, 0f, 1f);
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final int accent = MaterialColors.getColor(this, com.google.android.material.R.attr.colorTertiary);
    private final int muted = MaterialColors.layer(
            MaterialColors.getColor(this, com.google.android.material.R.attr.colorSurface), accent, 0.30f);
    private final float density = getResources().getDisplayMetrics().density;
    // Start, end and height fractions are computed once per price or selection change.
    private float[] bars = new float[0];
    private int barCount;
    private float windowStart;
    private float windowEnd;
    private float targetStart;
    private float targetEnd;
    private boolean hasWindow;
    private ValueAnimator move;

    public PlannerTimelineView(Context context, AttributeSet attrs) {
        super(context, attrs);
    }

    void bind(List<PriceFetcher.PriceEntry> entries, Instant now, Instant end,
              CheapestWindowResolver.Window window, boolean animate) {
        long first = now.getEpochSecond();
        long duration = end.getEpochSecond() - first;
        double min = Double.POSITIVE_INFINITY;
        double max = Double.NEGATIVE_INFINITY;
        for (PriceFetcher.PriceEntry entry : entries) {
            if (!CheapestWindowResolver.isUsable(entry) || !entry.endTime.toInstant().isAfter(now)) continue;
            min = Math.min(min, entry.pricePerKwh);
            max = Math.max(max, entry.pricePerKwh);
        }
        if (bars.length < entries.size() * 3) bars = new float[entries.size() * 3];
        barCount = 0;
        for (PriceFetcher.PriceEntry entry : entries) {
            if (!CheapestWindowResolver.isUsable(entry) || entry.endTime.toEpochSecond() <= first) continue;
            bars[barCount++] = (float) (Math.max(first, entry.startTime.toEpochSecond()) - first) / duration;
            bars[barCount++] = (float) (entry.endTime.toEpochSecond() - first) / duration;
            bars[barCount++] = max == min ? 0.5f : (float) ((entry.pricePerKwh - min) / (max - min));
        }
        float nextStart = (float) (window.start.getEpochSecond() - first) / duration;
        float nextEnd = (float) (window.end.getEpochSecond() - first) / duration;
        if (!hasWindow || !animate) {
            clearWindow();
            windowStart = nextStart;
            windowEnd = nextEnd;
        } else if (Math.abs(nextStart - targetStart) * getWidth() >= 1f
                || Math.abs(nextEnd - targetEnd) * getWidth() >= 1f) {
            if (move != null) move.cancel();
            float fromStart = windowStart;
            float fromEnd = windowEnd;
            move = ValueAnimator.ofFloat(0f, 1f);
            float distance = Math.max(Math.abs(fromStart - nextStart), Math.abs(fromEnd - nextEnd));
            move.setDuration(215 + Math.round(85 * Math.min(1f, distance)));
            move.setInterpolator(MOTION);
            move.addUpdateListener(frame -> {
                float fraction = frame.getAnimatedFraction();
                windowStart = fromStart + (nextStart - fromStart) * fraction;
                windowEnd = fromEnd + (nextEnd - fromEnd) * fraction;
                invalidate();
            });
            move.start();
        } else if (move == null || !move.isRunning()) {
            windowStart = nextStart;
            windowEnd = nextEnd;
        }
        targetStart = nextStart;
        targetEnd = nextEnd;
        hasWindow = true;
        invalidate();
    }

    void clearWindow() {
        if (move != null) move.cancel();
        move = null;
        hasWindow = false;
    }

    @Override protected void onDetachedFromWindow() {
        clearWindow();
        super.onDetachedFromWindow();
    }

    @Override protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        float width = getWidth();
        float base = getHeight() - 4 * density;
        int orientation = canvas.save();
        if (getLayoutDirection() == LAYOUT_DIRECTION_RTL) canvas.scale(-1, 1, width / 2, 0);
        paint.setColor(muted);
        drawBars(canvas, width, base);
        int saved = canvas.save();
        canvas.clipRect(windowStart * width, 0, windowEnd * width, getHeight());
        paint.setColor(accent);
        drawBars(canvas, width, base);
        canvas.drawRoundRect(windowStart * width, base + density, windowEnd * width,
                getHeight(), density, density, paint);
        canvas.restoreToCount(saved);
        canvas.restoreToCount(orientation);
    }

    private void drawBars(Canvas canvas, float width, float base) {
        for (int i = 0; i < barCount; i += 3) {
            float left = bars[i] * width;
            float right = bars[i + 1] * width;
            float gap = Math.min(density, (right - left) * 0.20f);
            float height = 3 * density + bars[i + 2] * (base - 3 * density);
            canvas.drawRoundRect(left, base - height, right - gap, base, density, density, paint);
        }
    }
}
