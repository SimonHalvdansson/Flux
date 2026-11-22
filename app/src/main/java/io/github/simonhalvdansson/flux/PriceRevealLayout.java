package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.util.AttributeSet;
import android.widget.FrameLayout;

/** Reveal a fully measured panel without squeezing its rows or moving its bottom padding. */
public final class PriceRevealLayout extends FrameLayout {
    private boolean expanded;

    public PriceRevealLayout(Context context, AttributeSet attrs) {
        super(context, attrs);
        setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
    }

    void setExpanded(boolean expanded) {
        if (this.expanded == expanded) return;
        this.expanded = expanded;
        setImportantForAccessibility(expanded ? IMPORTANT_FOR_ACCESSIBILITY_AUTO
                : IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
        requestLayout();
    }

    @Override protected void onMeasure(int width, int height) {
        super.onMeasure(width, MeasureSpec.makeMeasureSpec(0, MeasureSpec.UNSPECIFIED));
        if (!expanded) setMeasuredDimension(getMeasuredWidth(), 0);
    }
}
