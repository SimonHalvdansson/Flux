package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Shader;
import android.util.AttributeSet;
import android.widget.FrameLayout;

/** A static field of contours for the price card. Rebuild paths only when its bounds change. */
public final class PriceContourView extends FrameLayout {
    private final Paint surface = new Paint(Paint.DITHER_FLAG);
    private final Paint ink = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path contours = new Path();

    public PriceContourView(Context context, AttributeSet attrs) {
        super(context, attrs);
        setWillNotDraw(false);
        ink.setStyle(Paint.Style.STROKE);
        ink.setStrokeWidth(getResources().getDisplayMetrics().density * 0.85f);
    }

    @Override
    protected void onSizeChanged(int w, int h, int oldW, int oldH) {
        if (w == 0 || h == 0) return;
        surface.setShader(new LinearGradient(0, h, w, 0,
                new int[]{0xff232549, 0xff393768, 0xff65558c}, null, Shader.TileMode.CLAMP));
        ink.setShader(new LinearGradient(w * 0.25f, h, w, 0,
                0x007db5ff, 0xb9d7c1ff, Shader.TileMode.CLAMP));
        contours.rewind();
        for (int i = -4; i < 34; i++) {
            float t = i / 30f;
            contours.moveTo(w * 0.14f, h * (1.2f + t * 0.5f));
            contours.cubicTo(w * 0.52f, h * (1.3f - t * 0.4f),
                    w * (0.46f + t * 0.14f), h * (0.34f + t * 0.45f),
                    w * 0.73f, h * (0.45f + t * 0.58f));
            contours.cubicTo(w * 0.88f, h * (0.54f + t * 0.6f),
                    w * 0.92f, h * (0.02f + t * 1.0f),
                    w * 1.08f, h * (-0.35f + t * 1.4f));
        }
    }

    @Override
    protected void onDraw(Canvas canvas) {
        canvas.drawRect(0, 0, getWidth(), getHeight(), surface);
        canvas.drawPath(contours, ink);
    }
}
