package io.github.simonhalvdansson.flux;

import android.graphics.Canvas;
import android.graphics.Outline;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.RenderNode;
import android.view.View;
import android.view.ViewOutlineProvider;

import androidx.core.graphics.ColorUtils;

import com.google.android.material.card.MaterialCardView;

/** A single rounded surface travels between the row and its dialog. Radii stay in pixels. */
final class DayCardMorph extends View {
    private final Surface start, end;
    private final RectF bounds = new RectF();
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private float radius, fraction, contentAlpha;

    DayCardMorph(View overlay, MaterialCardView row, MaterialCardView dialog) {
        super(overlay.getContext());
        int[] origin = new int[2];
        overlay.getLocationInWindow(origin);
        start = new Surface(row, origin);
        end = new Surface(dialog, origin);
        setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
        setOutlineProvider(new ViewOutlineProvider() {
            @Override
            public void getOutline(View view, Outline outline) {
                outline.setRoundRect(Math.round(bounds.left), Math.round(bounds.top),
                        Math.round(bounds.right), Math.round(bounds.bottom), radius);
            }
        });
        setClipToOutline(true);
    }

    void setFraction(float value, float contentAlpha) {
        fraction = value;
        this.contentAlpha = contentAlpha;
        bounds.set(blend(start.rect.left, end.rect.left), blend(start.rect.top, end.rect.top),
                blend(start.rect.right, end.rect.right), blend(start.rect.bottom, end.rect.bottom));
        radius = blend(start.radius, end.radius);
        setElevation(blend(start.elevation, end.elevation));
        invalidateOutline();
        invalidate();
    }

    private float blend(float first, float last) {
        return first + (last - first) * fraction;
    }

    @Override
    protected void onDraw(Canvas canvas) {
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(ColorUtils.blendARGB(start.fill, end.fill, fraction));
        canvas.drawRoundRect(bounds, radius, radius, paint);
        start.draw(canvas, bounds, Math.max(0f, 1f - fraction / 0.35f), true);
        end.draw(canvas, bounds, contentAlpha, false);
        float stroke = blend(start.stroke, end.stroke);
        if (stroke > 0f) {
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(stroke);
            paint.setColor(ColorUtils.blendARGB(start.outline, end.outline, fraction));
            float inset = stroke / 2f;
            float innerRadius = Math.max(0f, radius - inset);
            canvas.drawRoundRect(bounds.left + inset, bounds.top + inset, bounds.right - inset,
                    bounds.bottom - inset, innerRadius, innerRadius, paint);
        }
    }

    @Override
    protected void onDetachedFromWindow() {
        start.content.discardDisplayList();
        end.content.discardDisplayList();
        super.onDetachedFromWindow();
    }

    private static final class Surface {
        final MaterialCardView card;
        final RenderNode content = new RenderNode("Day card content");
        final RectF rect;
        final float radius, elevation, stroke;
        final int fill, outline;

        Surface(MaterialCardView card, int[] origin) {
            this.card = card;
            int[] pos = new int[2];
            card.getLocationInWindow(pos);
            float left = pos[0] - origin[0], top = pos[1] - origin[1];
            float scale = card.getScaleX();
            rect = new RectF(left, top, left + card.getWidth() * scale,
                    top + card.getHeight() * card.getScaleY());
            radius = card.getRadius() * scale;
            elevation = card.getCardElevation();
            fill = card.getCardBackgroundColor().getDefaultColor();
            stroke = card.getStrokeWidth() * scale;
            outline = card.getStrokeColorStateList() == null ? 0 : card.getStrokeColorStateList().getDefaultColor();
            content.setPosition(0, 0, card.getWidth(), card.getHeight());
            if (card.isHardwareAccelerated()) {
                Canvas recording = content.beginRecording();
                drawChildren(recording);
                content.endRecording();
            }
        }

        void draw(Canvas canvas, RectF bounds, float alpha, boolean center) {
            if (alpha <= 0f) return;
            canvas.save();
            float scale = bounds.width() / card.getWidth();
            float top = center ? bounds.centerY() - card.getHeight() * scale / 2f : bounds.top;
            canvas.translate(bounds.left, top);
            canvas.scale(scale, scale);
            if (canvas.isHardwareAccelerated() && content.hasDisplayList()) {
                content.setAlpha(alpha);
                canvas.drawRenderNode(content);
            } else {
                canvas.saveLayerAlpha(0, 0, card.getWidth(), card.getHeight(), Math.round(alpha * 255));
                drawChildren(canvas);
                canvas.restore();
            }
            canvas.restore();
        }

        private void drawChildren(Canvas canvas) {
            for (int index = 0; index < card.getChildCount(); index++) {
                View child = card.getChildAt(index);
                if (child.getVisibility() != VISIBLE) continue;
                canvas.save();
                canvas.translate(child.getLeft(), child.getTop());
                child.draw(canvas);
                canvas.restore();
            }
        }
    }
}
