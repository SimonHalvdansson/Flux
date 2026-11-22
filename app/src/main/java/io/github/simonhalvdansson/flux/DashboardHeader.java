package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.text.Layout;
import android.util.AttributeSet;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.google.android.material.button.MaterialButton;

/** Keeps both market choices usable as country names, font size and window width change. */
public final class DashboardHeader extends LinearLayout {
    private LinearLayout choices;
    private TextView country, zone;
    private MaterialButton europe;
    private View logo, settings;
    private CharSequence europeLabel;
    private int iconGap;

    public DashboardHeader(Context context, AttributeSet attrs) {
        super(context, attrs);
    }

    @Override protected void onFinishInflate() {
        super.onFinishInflate();
        choices = findViewById(R.id.dashboard_market_choices);
        country = findViewById(R.id.dashboard_market);
        zone = findViewById(R.id.dashboard_zone);
        europe = findViewById(R.id.dashboard_europe);
        logo = findViewById(R.id.app_icon_button);
        settings = findViewById(R.id.dashboard_settings);
        europeLabel = europe.getText();
        iconGap = europe.getIconPadding();
    }

    @Override protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
        int available = MeasureSpec.getSize(widthMeasureSpec) - getPaddingLeft() - getPaddingRight()
                - logo.getLayoutParams().width - settings.getLayoutParams().width
                - margins(choices) - margins(europe);
        int titleWidth = textWidth(country);
        if (zone.getVisibility() == VISIBLE) titleWidth += margins(zone) + textWidth(zone);
        int iconWidth = europe.getPaddingStart() + europe.getIconSize() + europe.getPaddingEnd();
        int fullWidth = Math.max(europe.getMinWidth(), iconWidth + iconGap
                + (int) Math.ceil(Layout.getDesiredWidth(europeLabel, europe.getPaint())));
        boolean compact = titleWidth + fullWidth > available;
        if (compact != (europe.length() == 0)) {
            europe.setText(compact ? "" : europeLabel);
            europe.setIconPadding(compact ? 0 : iconGap);
        }
        int actionWidth = compact ? Math.max(europe.getMinWidth(), iconWidth) : fullWidth;
        choices.setOrientation(titleWidth + actionWidth > available ? VERTICAL : HORIZONTAL);
        super.onMeasure(widthMeasureSpec, heightMeasureSpec);
    }

    private static int textWidth(TextView view) {
        return view.getCompoundPaddingStart() + view.getCompoundPaddingEnd()
                + (int) Math.ceil(Layout.getDesiredWidth(view.getText(), view.getPaint()));
    }

    private static int margins(View view) {
        LayoutParams params = (LayoutParams) view.getLayoutParams();
        return params.getMarginStart() + params.getMarginEnd();
    }
}
