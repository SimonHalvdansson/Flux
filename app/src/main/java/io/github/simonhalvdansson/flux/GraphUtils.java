package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.LinearGradient;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.LayerDrawable;
import android.view.Gravity;
import android.util.TypedValue;

import androidx.core.content.ContextCompat;
import androidx.core.graphics.ColorUtils;

import java.time.Duration;
import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.List;

public class GraphUtils {

    private static final float LINE_WIDTH_DP = 4f;
    private static final float STEP_LINE_WIDTH_DP = 2.5f;
    private static final float CIRCLE_RADIUS_DP = 6f;
    private static final float PAD_SLOP_DP = 1f;
    private static final float EDGE_FADE_MINUTES = 38f;
    private static final float HORIZONTAL_EASE_POWER = 1.6f;
    private static final float GRID_LINE_WIDTH_DP = 1.5f;
    private static final float GRID_FADE_POWER = 1.6f;
    private static final float GRID_ALPHA = 0.25f;
    private static final float SELECTION_DOT_RADIUS_DP = 5f;
    private static final float SELECTION_DOT_HALO_RADIUS_DP = 9f;
    private static final int CUBIC_SUBDIVISIONS = 8;
    private static final int FILL_TOP_ALPHA = 140;

    private static final class GraphPalette {
        final int past;
        final int current;
        final int future;

        GraphPalette(int past, int current, int future) {
            this.past = past;
            this.current = current;
            this.future = future;
        }
    }

    private static float catmullRom(float p0, float p1, float p2, float p3, float t) {
        float t2 = t * t;
        float t3 = t2 * t;
        return 0.5f * ((2f * p1)
                + (-p0 + p2) * t
                + (2f * p0 - 5f * p1 + 4f * p2 - p3) * t2
                + (-p0 + 3f * p1 - 3f * p2 + p3) * t3);
    }

    public static Bitmap createLineGraphBitmapCubic(
            Context context,
            List<PriceFetcher.PriceEntry> data,
            double maxPrice,
            int widthPx,
            int heightPx,
            ZonedDateTime now) {
        return createLineGraphBitmapCubic(context, data, maxPrice, widthPx, heightPx, now, Float.NaN);
    }

    public static Bitmap createLineGraphBitmapCubic(
            Context context,
            List<PriceFetcher.PriceEntry> data,
            double maxPrice,
            int widthPx,
            int heightPx,
            ZonedDateTime now,
            float selectedFraction) {

        Bitmap bitmap = Bitmap.createBitmap(widthPx, heightPx, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        if (data == null || data.size() < 2 || maxPrice <= 0) {
            return bitmap;
        }

        GraphPalette positivePalette = resolvePositivePalette(context);
        GraphPalette negativePalette = resolveNegativePalette(context);

        android.util.DisplayMetrics dm = context.getResources().getDisplayMetrics();
        float lineWidthPx = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, LINE_WIDTH_DP, dm);
        float circleRadius = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, CIRCLE_RADIUS_DP, dm);
        final int n = data.size();
        float[] magnitudes = new float[n];
        for (int i = 0; i < n; i++) {
            magnitudes[i] = Math.abs((float) data.get(i).pricePerKwh);
        }

        long stepMinutes = 60;
        if (n > 1) {
            long minStep = Long.MAX_VALUE;
            for (int i = 0; i < n - 1; i++) {
                long minutes = Duration.between(data.get(i).startTime, data.get(i + 1).startTime).toMinutes();
                if (minutes > 0 && minutes < minStep) {
                    minStep = minutes;
                }
            }
            if (minStep != Long.MAX_VALUE) {
                stepMinutes = Math.max(1, minStep);
            }
        }

        final int subdiv = CUBIC_SUBDIVISIONS;
        final int totalPts = (n - 1) * subdiv + 1;

        Paint line = new Paint(Paint.ANTI_ALIAS_FLAG);
        line.setStyle(Paint.Style.STROKE);
        line.setStrokeWidth(lineWidthPx);
        line.setStrokeCap(Paint.Cap.ROUND);

        PlotArea area = new PlotArea(widthPx, heightPx, dm.density, false);
        float usableH = area.height;
        float stepX = area.width / (float) (totalPts - 1);
        float leftX = area.left;
        float bottomY = area.bottom;

        ZonedDateTime firstStart = data.get(0).startTime.atZoneSameInstant(ZoneId.systemDefault());
        float stepsFromStart = (float) (Duration.between(firstStart, now).toMinutes() / (float) stepMinutes);
        stepsFromStart = Math.max(0f, Math.min(stepsFromStart, n - 1));
        float nowPt = stepsFromStart * subdiv;

        int base = (int) Math.floor(stepsFromStart);
        int i0c = Math.max(0, base - 1);
        int i1c = base;
        int i2c = Math.min(n - 1, base + 1);
        int i3c = Math.min(n - 1, base + 2);
        float tNow = stepsFromStart - base;
        float nowYVal = catmullRom(magnitudes[i0c], magnitudes[i1c], magnitudes[i2c], magnitudes[i3c], tNow);
        float nowYClamped = Math.max(0f, Math.min((float) maxPrice, nowYVal));
        float currentX = leftX + (nowPt * stepX);
        float currentY = bottomY - ((nowYClamped / (float) maxPrice) * usableH);
        boolean currentIsNegative = isEntryNegative(data, base);

        int layerId = canvas.saveLayer(0, 0, widthPx, heightPx, null);

        float y0c = Math.max(0f, Math.min((float) maxPrice, magnitudes[0]));
        float prevX = leftX;
        float prevY = bottomY - ((y0c / (float) maxPrice) * usableH);
        int ptIndex = 1;

        Path fillPath = new Path();
        Paint positiveFill = fillPaint(heightPx, positivePalette.future);
        Paint negativePastFill = fillPaint(heightPx, negativePalette.past);
        Paint negativeFutureFill = fillPaint(heightPx, negativePalette.future);

        for (int i = 0; i < n - 1; i++) {
            int i0 = Math.max(0, i - 1);
            int i1 = i;
            int i2 = i + 1;
            int i3 = Math.min(n - 1, i + 2);
            boolean segmentIsNegative = data.get(i).pricePerKwh < 0;
            int segmentPastColor = resolveLineColor(segmentIsNegative, true, positivePalette, negativePalette);
            int segmentFutureColor = resolveLineColor(segmentIsNegative, false, positivePalette, negativePalette);
            Paint pastFill = segmentIsNegative ? negativePastFill : positiveFill;
            Paint futureFill = segmentIsNegative ? negativeFutureFill : positiveFill;

            for (int s = 1; s <= subdiv; s++) {
                float t = s / (float) subdiv;
                float yInterp = catmullRom(magnitudes[i0], magnitudes[i1], magnitudes[i2], magnitudes[i3], t);
                float yVal = Math.max(0f, Math.min((float) maxPrice, yInterp));
                float x = leftX + (ptIndex * stepX);
                float yPix = bottomY - ((yVal / (float) maxPrice) * usableH);

                if (prevX < currentX && x > currentX) {
                    float ratio = (currentX - prevX) / (x - prevX);
                    float splitY = prevY + (ratio * (yPix - prevY));
                    drawFillSegment(canvas, fillPath, pastFill, prevX, prevY, currentX, splitY, bottomY);
                    line.setColor(segmentPastColor);
                    canvas.drawLine(prevX, prevY, currentX, splitY, line);
                    drawFillSegment(canvas, fillPath, futureFill, currentX, splitY, x, yPix, bottomY);
                    line.setColor(segmentFutureColor);
                    canvas.drawLine(currentX, splitY, x, yPix, line);
                } else {
                    int segmentColor = x <= currentX ? segmentPastColor : segmentFutureColor;
                    Paint fill = x <= currentX ? pastFill : futureFill;
                    drawFillSegment(canvas, fillPath, fill, prevX, prevY, x, yPix, bottomY);
                    line.setColor(segmentColor);
                    canvas.drawLine(prevX, prevY, x, yPix, line);
                }

                prevX = x;
                prevY = yPix;
                ptIndex++;
            }
        }

        float gridWidth = GRID_LINE_WIDTH_DP * dm.density;
        Paint grid = new Paint(Paint.ANTI_ALIAS_FLAG);
        grid.setStyle(Paint.Style.STROKE);
        grid.setStrokeWidth(gridWidth);

        final int gStops = 16;
        float[] gPos = new float[gStops];
        for (int s = 0; s < gStops; s++) {
            gPos[s] = s / (float) (gStops - 1);
        }

        int stepsPerHour = Math.max(1, Math.round(60f / (float) stepMinutes));
        int gridStep = Math.max(1, stepsPerHour * 2);
        for (int i = 0; i < n; i += gridStep) {
            float x = leftX + ((i * subdiv) * stepX);
            float yi = Math.max(0f, Math.min((float) maxPrice, magnitudes[i]));
            float yTop = bottomY - ((yi / (float) maxPrice) * usableH);
            int guideColor = resolveGuideColor(
                    data.get(i).pricePerKwh < 0,
                    isEntryPast(data.get(i), now),
                    positivePalette,
                    negativePalette
            );
            android.graphics.Shader grad = new android.graphics.LinearGradient(
                    x,
                    bottomY,
                    x,
                    yTop,
                    withAlphaStops(guideColor, gStops),
                    gPos,
                    android.graphics.Shader.TileMode.CLAMP
            );
            grid.setShader(grad);
            canvas.drawLine(x, bottomY, x, yTop, grid);
        }

        Paint circle = new Paint(Paint.ANTI_ALIAS_FLAG);
        circle.setStyle(Paint.Style.FILL);
        circle.setColor(resolveCurrentColor(currentIsNegative, positivePalette, negativePalette));
        canvas.drawCircle(currentX, currentY, circleRadius, circle);

        float edgePts = subdiv * (EDGE_FADE_MINUTES / (float) stepMinutes);
        float edgePx = Math.max(lineWidthPx, edgePts * stepX);
        float frac = Math.max(0f, Math.min(0.45f, edgePx / widthPx));
        final int hStops = 64;
        int[] hColors = new int[hStops];
        float[] hPos = new float[hStops];
        float hPow = Math.max(1f, HORIZONTAL_EASE_POWER);

        for (int i = 0; i < hStops; i++) {
            float u = i / (float) (hStops - 1);
            float alphaF;
            if (u < frac) {
                float t = u / frac;
                alphaF = (float) Math.pow(t, hPow);
            } else if (u > 1f - frac) {
                float t = (1f - u) / frac;
                alphaF = (float) Math.pow(t, hPow);
            } else {
                alphaF = 1f;
            }
            int a = Math.round(255f * Math.max(0f, Math.min(1f, alphaF)));
            hColors[i] = android.graphics.Color.argb(a, 0, 0, 0);
            hPos[i] = u;
        }

        android.graphics.Shader fadeH = new android.graphics.LinearGradient(
                0,
                0,
                widthPx,
                0,
                hColors,
                hPos,
                android.graphics.Shader.TileMode.CLAMP
        );

        Paint mask = new Paint(Paint.ANTI_ALIAS_FLAG);
        mask.setShader(fadeH);
        mask.setXfermode(new android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.DST_IN));
        canvas.drawRect(0, 0, widthPx, heightPx, mask);

        canvas.restoreToCount(layerId);

        drawSelectionIfPresent(context, canvas, data, maxPrice, widthPx, heightPx, selectedFraction, false);
        return bitmap;
    }

    public static Bitmap createStepLineGraphBitmap(
            Context context,
            List<PriceFetcher.PriceEntry> data,
            double maxPrice,
            int widthPx,
            int heightPx) {
        return createStepLineGraphBitmap(context, data, maxPrice, widthPx, heightPx, Float.NaN);
    }

    public static Bitmap createStepLineGraphBitmap(
            Context context,
            List<PriceFetcher.PriceEntry> data,
            double maxPrice,
            int widthPx,
            int heightPx,
            float selectedFraction) {

        Bitmap bitmap = Bitmap.createBitmap(widthPx, heightPx, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        if (data == null || data.isEmpty() || maxPrice <= 0) {
            return bitmap;
        }

        android.util.DisplayMetrics dm = context.getResources().getDisplayMetrics();
        float lineWidthPx = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, STEP_LINE_WIDTH_DP, dm);
        PlotArea area = new PlotArea(widthPx, heightPx, dm.density, true);
        float usableW = area.width;
        float usableH = area.height;
        float leftX = area.left;
        float topY = area.top;
        float bottomY = area.bottom;

        OffsetDateTime windowStart = data.get(0).startTime;
        OffsetDateTime windowEnd = data.get(data.size() - 1).endTime;
        long totalMinutes = Math.max(1L, Duration.between(windowStart, windowEnd).toMinutes());
        ZonedDateTime now = ZonedDateTime.now(ZoneId.systemDefault());

        int colorPast = ContextCompat.getColor(context, android.R.color.system_accent3_200);
        int colorCurrent = ContextCompat.getColor(context, android.R.color.system_accent3_700);
        int colorFuture = ContextCompat.getColor(context, android.R.color.system_accent3_500);
        GraphPalette positivePalette = new GraphPalette(colorPast, colorCurrent, colorFuture);
        GraphPalette negativePalette = resolveNegativePalette(context);

        Paint line = new Paint(Paint.ANTI_ALIAS_FLAG);
        line.setStyle(Paint.Style.STROKE);
        line.setStrokeWidth(lineWidthPx);
        line.setStrokeCap(Paint.Cap.BUTT);
        line.setStrokeJoin(Paint.Join.MITER);

        android.graphics.Path wholeStepPath = buildStepPath(data, maxPrice, windowStart, totalMinutes, leftX, usableW, usableH, topY, bottomY);

        for (int i = 0; i < data.size(); i++) {
            PriceFetcher.PriceEntry entry = data.get(i);
            float startFraction = Duration.between(windowStart, entry.startTime).toMinutes() / (float) totalMinutes;
            float endFraction = Duration.between(windowStart, entry.endTime).toMinutes() / (float) totalMinutes;
            float startX = leftX + (usableW * startFraction);
            float endX = leftX + (usableW * endFraction);
            boolean isNegative = entry.pricePerKwh < 0;
            ZonedDateTime start = entry.startTime.atZoneSameInstant(ZoneId.systemDefault());
            ZonedDateTime end = entry.endTime.atZoneSameInstant(ZoneId.systemDefault());
            boolean isCurrent = (now.isEqual(start) || now.isAfter(start)) && now.isBefore(end);
            boolean isPast = now.isAfter(end);
            int segmentColor = resolveTimelineColor(isNegative, isPast, isCurrent, positivePalette, negativePalette);

            line.setColor(segmentColor);
            int clipSave = canvas.save();
            canvas.clipRect(startX - lineWidthPx, 0f, endX + lineWidthPx, heightPx);
            canvas.drawPath(wholeStepPath, line);
            canvas.restoreToCount(clipSave);
        }

        drawSelectionIfPresent(context, canvas, data, maxPrice, widthPx, heightPx, selectedFraction, true);
        return bitmap;
    }

    private static GraphPalette resolvePositivePalette(Context context) {
        return new GraphPalette(
                ContextCompat.getColor(context, android.R.color.system_accent3_200),
                ContextCompat.getColor(context, android.R.color.system_accent3_700),
                ContextCompat.getColor(context, android.R.color.system_accent3_500)
        );
    }

    private static GraphPalette resolveNegativePalette(Context context) {
        return new GraphPalette(
                ContextCompat.getColor(context, R.color.bar_negative_old),
                ContextCompat.getColor(context, R.color.bar_negative_current),
                ContextCompat.getColor(context, R.color.bar_negative)
        );
    }

    private static int resolveTimelineColor(boolean isNegative,
                                            boolean isPast,
                                            boolean isCurrent,
                                            GraphPalette positivePalette,
                                            GraphPalette negativePalette) {
        GraphPalette palette = isNegative ? negativePalette : positivePalette;
        if (isCurrent) {
            return palette.current;
        }
        return isPast ? palette.past : palette.future;
    }

    private static int resolveGuideColor(boolean isNegative,
                                         boolean isPast,
                                         GraphPalette positivePalette,
                                         GraphPalette negativePalette) {
        return resolveEffectColor(isNegative, isPast, positivePalette, negativePalette);
    }

    private static int resolveLineColor(boolean isNegative,
                                        boolean isPast,
                                        GraphPalette positivePalette,
                                        GraphPalette negativePalette) {
        GraphPalette palette = isNegative ? negativePalette : positivePalette;
        return isPast ? palette.past : palette.future;
    }

    private static int resolveCurrentColor(boolean isNegative,
                                           GraphPalette positivePalette,
                                           GraphPalette negativePalette) {
        return (isNegative ? negativePalette : positivePalette).current;
    }

    private static int resolveStepGuideColor(boolean isNegative,
                                             boolean isPast,
                                             GraphPalette positivePalette,
                                             GraphPalette negativePalette) {
        GraphPalette palette = isNegative ? negativePalette : positivePalette;
        return isPast ? palette.past : palette.future;
    }

    private static int resolveEffectColor(boolean isNegative,
                                          boolean isPast,
                                          GraphPalette positivePalette,
                                          GraphPalette negativePalette) {
        if (!isNegative) {
            return positivePalette.future;
        }
        return isPast ? negativePalette.past : negativePalette.future;
    }

    private static boolean isEntryNegative(List<PriceFetcher.PriceEntry> data, int index) {
        if (data.isEmpty()) {
            return false;
        }
        int safeIndex = Math.max(0, Math.min(data.size() - 1, index));
        return data.get(safeIndex).pricePerKwh < 0;
    }

    private static boolean isEntryPast(PriceFetcher.PriceEntry entry, ZonedDateTime now) {
        ZonedDateTime end = entry.endTime.atZoneSameInstant(ZoneId.systemDefault());
        return now.isAfter(end);
    }

    private static int[] withAlphaStops(int color, int stops) {
        int[] colors = new int[stops];
        float alphaPower = Math.max(1f, GRID_FADE_POWER);
        for (int i = 0; i < stops; i++) {
            float tt = i / (float) (stops - 1);
            float a = (float) Math.pow(1f - tt, alphaPower);
            int alpha = Math.round(255f * GRID_ALPHA * a);
            colors[i] = ColorUtils.setAlphaComponent(color, alpha);
        }
        return colors;
    }

    private static android.graphics.Path buildStepPath(List<PriceFetcher.PriceEntry> data,
                                                       double maxPrice,
                                                       OffsetDateTime windowStart,
                                                       long totalMinutes,
                                                       float leftX,
                                                       float usableW,
                                                       float usableH,
                                                       float topY,
                                                       float bottomY) {
        android.graphics.Path path = new android.graphics.Path();
        for (int i = 0; i < data.size(); i++) {
            PriceFetcher.PriceEntry entry = data.get(i);
            float startFraction = Duration.between(windowStart, entry.startTime).toMinutes() / (float) totalMinutes;
            float endFraction = Duration.between(windowStart, entry.endTime).toMinutes() / (float) totalMinutes;
            float startX = leftX + (usableW * startFraction);
            float endX = leftX + (usableW * endFraction);
            float y = bottomY - (((float) Math.abs(entry.pricePerKwh) / (float) maxPrice) * usableH);
            y = Math.max(topY, Math.min(bottomY, y));
            if (i == 0) {
                path.moveTo(startX, y);
            } else {
                path.lineTo(startX, y);
            }
            path.lineTo(endX, y);
        }
        return path;
    }

    private static Paint fillPaint(int height, int color) {
        Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);
        fill.setShader(new LinearGradient(0, 0, 0, height,
                ColorUtils.setAlphaComponent(color, FILL_TOP_ALPHA),
                ColorUtils.setAlphaComponent(color, 0), Shader.TileMode.CLAMP));
        return fill;
    }

    private static void drawFillSegment(Canvas canvas, Path path, Paint paint,
                                        float startX, float startY, float endX, float endY, float bottomY) {
        path.rewind();
        path.moveTo(startX, bottomY);
        path.lineTo(startX, startY);
        path.lineTo(endX, endY);
        path.lineTo(endX, bottomY);
        path.close();
        canvas.drawPath(path, paint);
    }

    private static final class PlotArea {
        final float left, top, bottom, width, height;

        PlotArea(int widthPx, int heightPx, float density, boolean stepped) {
            float lineWidth = stepped ? STEP_LINE_WIDTH_DP : LINE_WIDTH_DP;
            left = (lineWidth / 2f + PAD_SLOP_DP) * density;
            top = stepped ? left : Math.max(left, (CIRCLE_RADIUS_DP + PAD_SLOP_DP) * density);
            bottom = heightPx - left;
            width = Math.max(1f, widthPx - 2f * left);
            height = Math.max(1f, bottom - top);
        }
    }

    private static void drawSelectionIfPresent(Context context, Canvas canvas,
                                                List<PriceFetcher.PriceEntry> entries, double maxPrice,
                                                int width, int height, float fraction, boolean stepped) {
        if (!Float.isFinite(fraction) || entries.isEmpty()) return;
        SelectionMarker marker = new SelectionMarker(context, entries, maxPrice, stepped);
        if (marker.moveTo(fraction, width, height)) marker.draw(canvas);
    }

    /** A drag moves one drawable over the unchanged graph. Stepped interval edges use bitmap coordinates. */
    static final class SelectionMarker extends LayerDrawable {
        private final List<PriceFetcher.PriceEntry> entries;
        private final double maxPrice;
        private final float density;
        private final int halo;
        private final GraphPalette positive, negative;
        private GraphPalette current;
        private final float[] starts, ends;
        private PlotArea area;
        private int plotWidth, plotHeight;

        SelectionMarker(Context context, List<PriceFetcher.PriceEntry> entries, double maxPrice, boolean stepped) {
            super(new Drawable[]{circle(0), circle(0)});
            this.entries = entries;
            this.maxPrice = maxPrice;
            density = context.getResources().getDisplayMetrics().density;
            positive = resolvePositivePalette(context);
            negative = resolveNegativePalette(context);
            int dot = Math.max(1, Math.round(2 * SELECTION_DOT_RADIUS_DP * density));
            halo = Math.max(1, Math.round(2 * SELECTION_DOT_HALO_RADIUS_DP * density));
            setLayerGravity(1, Gravity.CENTER);
            setLayerSize(1, dot, dot);
            if (stepped) {
                starts = new float[entries.size()];
                ends = new float[entries.size()];
                OffsetDateTime start = entries.get(0).startTime;
                long minutes = Math.max(1, Duration.between(start, entries.get(entries.size() - 1).endTime).toMinutes());
                for (int i = 0; i < entries.size(); i++) {
                    starts[i] = Duration.between(start, entries.get(i).startTime).toMinutes() / (float) minutes;
                    ends[i] = Duration.between(start, entries.get(i).endTime).toMinutes() / (float) minutes;
                }
            } else {
                starts = ends = null;
            }
        }

        boolean moveTo(float fraction, int width, int height) {
            boolean stepped = starts != null;
            if ((!stepped && entries.size() < 2) || maxPrice <= 0 || width <= 0 || height <= 0) return false;
            if (area == null || plotWidth != width || plotHeight != height) {
                plotWidth = width;
                plotHeight = height;
                area = new PlotArea(width, height, density, stepped);
            }
            fraction = Math.max(0f, Math.min(1f, fraction));
            int index;
            float level;
            if (stepped) {
                index = 0;
                while (index + 1 < ends.length && fraction >= ends[index]) index++;
                if (fraction < starts[index]) return false;
                level = Math.min((float) maxPrice, (float) Math.abs(entries.get(index).pricePerKwh));
            } else {
                float position = fraction * (entries.size() - 1);
                index = (int) position;
                int last = entries.size() - 1;
                float p0 = (float) Math.abs(entries.get(Math.max(0, index - 1)).pricePerKwh);
                float p1 = (float) Math.abs(entries.get(index).pricePerKwh);
                float p2 = (float) Math.abs(entries.get(Math.min(last, index + 1)).pricePerKwh);
                float p3 = (float) Math.abs(entries.get(Math.min(last, index + 2)).pricePerKwh);
                // Interpolate the two actual samples on either side of the tap just as the bitmap does.
                float sample = (position - index) * CUBIC_SUBDIVISIONS;
                int lower = (int) sample;
                float first = Math.max(0f, Math.min((float) maxPrice,
                        catmullRom(p0, p1, p2, p3, lower / (float) CUBIC_SUBDIVISIONS)));
                float next = Math.max(0f, Math.min((float) maxPrice,
                        catmullRom(p0, p1, p2, p3, (lower + 1) / (float) CUBIC_SUBDIVISIONS)));
                level = first + (next - first) * (sample - lower);
            }

            GraphPalette palette = entries.get(index).pricePerKwh < 0 ? negative : positive;
            if (palette != current) {
                current = palette;
                ((GradientDrawable) getDrawable(0)).setColor(ColorUtils.setAlphaComponent(palette.current, 96));
                ((GradientDrawable) getDrawable(1)).setColor(palette.future);
            }
            int left = Math.round(area.left + area.width * fraction - halo / 2f);
            int top = Math.round(area.bottom - level / (float) maxPrice * area.height - halo / 2f);
            setBounds(left, top, left + halo, top + halo);
            invalidateSelf();
            return true;
        }
    }

    private static Drawable circle(int color) {
        GradientDrawable shape = new GradientDrawable();
        shape.setShape(GradientDrawable.OVAL);
        shape.setColor(color);
        return shape;
    }
}
