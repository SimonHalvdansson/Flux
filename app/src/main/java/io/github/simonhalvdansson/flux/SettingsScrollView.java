package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.graphics.Rect;
import android.util.AttributeSet;
import android.widget.ScrollView;

/** Draw through the navigation bar, but reveal keyboard and accessibility targets above it. */
public final class SettingsScrollView extends ScrollView {
    public SettingsScrollView(Context context, AttributeSet attrs) {
        super(context, attrs);
    }

    @Override protected int computeScrollDeltaToGetChildRectOnScreen(Rect rect) {
        int delta = super.computeScrollDeltaToGetChildRectOnScreen(rect);
        int usableHeight = getHeight() - getPaddingBottom();
        if (rect.height() <= usableHeight && rect.top >= getScrollY() + delta) {
            return Math.max(delta, rect.bottom - getScrollY() - usableHeight);
        }
        return delta;
    }
}
