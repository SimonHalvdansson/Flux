package io.github.simonhalvdansson.flux;

import android.animation.ValueAnimator;
import android.content.Context;
import android.text.Layout;
import android.transition.ChangeBounds;
import android.transition.TransitionManager;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;

import androidx.interpolator.view.animation.FastOutSlowInInterpolator;

import java.text.NumberFormat;
import java.util.Objects;

import io.github.simonhalvdansson.flux.databinding.CurrentPriceDetailRowBinding;

/** The dashboard's price and its exact breakdown share one disclosure control. */
final class CurrentPriceCard {
    private static final FastOutSlowInInterpolator EASING = new FastOutSlowInInterpolator();

    private final View header, indicator;
    private final LinearLayout panel;
    private final PriceRevealLayout reveal;
    private final ScrollView scroll;
    private final ChangeBounds bounds = new ChangeBounds();
    private final CurrentPriceDetailRowBinding exact, euro, exchange, interval;
    private final CurrentPriceDetailRowBinding[] rows;
    private PriceFetcher.PriceEntry entry;
    private String country, unit, timeRange;
    private boolean expanded;

    CurrentPriceCard(View header, LinearLayout panel, boolean expanded) {
        this.header = header;
        this.panel = panel;
        reveal = (PriceRevealLayout) panel.getParent();
        scroll = header.getRootView().findViewById(R.id.main_container);
        // Only these ancestor edges and following siblings can move. This includes the
        // outlook on a phone, while a tablet's neighboring column keeps its position.
        for (View child = reveal; child != scroll; ) {
            ViewGroup parent = (ViewGroup) child.getParent();
            for (int i = parent.indexOfChild(child); i < parent.getChildCount(); i++) {
                bounds.addTarget(parent.getChildAt(i));
            }
            child = parent;
        }
        bounds.setInterpolator(EASING);
        this.expanded = expanded;
        indicator = header.findViewById(R.id.current_price_expand_indicator);
        exact = addRow(R.string.current_price_exact);
        euro = addRow(R.string.current_price_euros);
        exchange = addRow(R.string.current_price_details_label_exchange_rate);
        interval = addRow(R.string.current_price_interval);
        rows = new CurrentPriceDetailRowBinding[]{exact, euro, exchange, interval};
        header.setOnClickListener(v -> toggle());
        header.setAccessibilityDelegate(new View.AccessibilityDelegate() {
            @Override
            public void onInitializeAccessibilityNodeInfo(View host, AccessibilityNodeInfo info) {
                super.onInitializeAccessibilityNodeInfo(host, info);
                if (entry != null) {
                    info.setClassName(Button.class.getName());
                    info.addAction(expanded ? AccessibilityNodeInfo.AccessibilityAction.ACTION_COLLAPSE
                            : AccessibilityNodeInfo.AccessibilityAction.ACTION_EXPAND);
                }
            }

            @Override
            public boolean performAccessibilityAction(View host, int action, android.os.Bundle args) {
                if (entry != null && action == (expanded ? AccessibilityNodeInfo.ACTION_COLLAPSE
                        : AccessibilityNodeInfo.ACTION_EXPAND)) return host.performClick();
                return super.performAccessibilityAction(host, action, args);
            }
        });
        header.addOnLayoutChangeListener((v, left, top, right, bottom, oldLeft, oldTop, oldRight, oldBottom) -> {
            if (entry != null && right - left != oldRight - oldLeft) {
                fitRows(right - left);
            }
        });
    }

    private CurrentPriceDetailRowBinding addRow(int label) {
        CurrentPriceDetailRowBinding row = CurrentPriceDetailRowBinding.inflate(
                LayoutInflater.from(panel.getContext()), panel, true);
        row.breakdownLabel.setText(label);
        return row;
    }

    boolean isExpanded() {
        return expanded;
    }

    void bind(PriceFetcher.PriceEntry current, String countryCode, String unitText, String times) {
        boolean wasAvailable = entry != null;
        boolean changed = entry != current || !Objects.equals(country, countryCode)
                || !Objects.equals(unit, unitText) || !Objects.equals(timeRange, times);
        entry = current;
        country = countryCode;
        unit = unitText;
        timeRange = times;
        header.setEnabled(current != null);
        indicator.setVisibility(current != null ? View.VISIBLE : View.GONE);
        describeState();
        if (changed && current != null) {
            bindRows();
        }
        boolean open = current != null && expanded;
        reveal.setExpanded(open);
        // A price refresh can arrive during motion. Let an in-flight chevron settle.
        if (!header.isLaidOut() || !wasAvailable || current == null) {
            indicator.animate().cancel();
            indicator.setRotation(open ? 180f : 0f);
        }
    }

    private void bindRows() {
        Context context = panel.getContext();
        NumberFormat numbers = NumberFormat.getNumberInstance(RegionConfig.getNumberLocale(country));
        numbers.setGroupingUsed(false);
        numbers.setMinimumFractionDigits(0);
        numbers.setMaximumFractionDigits(5);
        double local = entry.pricePerKwh * RegionConfig.getPriceDisplayMultiplier(country);
        exact.breakdownValue.setText(context.getString(R.string.current_price_details_value_exact,
                format(numbers, local), unit));
        interval.breakdownValue.setText(timeRange);
        boolean hasEuroPrice = Double.isFinite(entry.pricePerKwhEur);
        euro.getRoot().setVisibility(hasEuroPrice ? View.VISIBLE : View.GONE);
        if (hasEuroPrice) {
            euro.breakdownValue.setText(context.getString(R.string.current_price_details_value_original,
                    format(numbers, entry.pricePerKwhEur)));
        }
        String currency = entry.currency == null || entry.currency.isEmpty()
                ? RegionConfig.getCurrency(country) : entry.currency;
        boolean hasRate = !"EUR".equals(currency) && Double.isFinite(entry.exchangeRatePerEur)
                && entry.exchangeRatePerEur > 0;
        exchange.getRoot().setVisibility(hasRate ? View.VISIBLE : View.GONE);
        if (hasRate) {
            exchange.breakdownValue.setText(context.getString(R.string.current_price_details_value_exchange_rate,
                    format(numbers, entry.exchangeRatePerEur), currency));
        }
        fitRows(header.getWidth());
    }

    private static String format(NumberFormat numbers, double value) {
        String text = numbers.format(value);
        return text.equals(numbers.format(-0.0)) ? numbers.format(0.0) : text;
    }

    private void fitRows(int width) {
        if (width <= 0) return;
        float gap = 16f * panel.getResources().getDisplayMetrics().density;
        int available = width - panel.getPaddingLeft() - panel.getPaddingRight();
        boolean stacked = false;
        for (CurrentPriceDetailRowBinding row : rows) {
            if (row.getRoot().getVisibility() == View.GONE) continue;
            float labels = Layout.getDesiredWidth(row.breakdownLabel.getText(), row.breakdownLabel.getPaint());
            float values = Layout.getDesiredWidth(row.breakdownValue.getText(), row.breakdownValue.getPaint());
            if (labels + gap + values > available) {
                stacked = true;
                break;
            }
        }
        int orientation = stacked ? LinearLayout.VERTICAL : LinearLayout.HORIZONTAL;
        for (CurrentPriceDetailRowBinding row : rows) {
            if (row.getRoot().getOrientation() == orientation) continue;
            row.getRoot().setOrientation(orientation);
            row.breakdownLabel.setLayoutParams(new LinearLayout.LayoutParams(
                    stacked ? ViewGroup.LayoutParams.MATCH_PARENT : 0, ViewGroup.LayoutParams.WRAP_CONTENT,
                    stacked ? 0 : 1));
        }
    }

    private void toggle() {
        if (entry == null) return;
        expanded = !expanded;
        describeState();
        int duration = expanded ? 220 : 180;
        float angle = expanded ? 180f : 0f;
        if (ValueAnimator.areAnimatorsEnabled() && header.isLaidOut()) {
            bounds.setDuration(duration);
            TransitionManager.beginDelayedTransition(scroll, bounds);
            indicator.animate().rotation(angle).setDuration(duration).setInterpolator(EASING).start();
        } else {
            indicator.animate().cancel();
            indicator.setRotation(angle);
        }
        reveal.setExpanded(expanded);
    }

    private void describeState() {
        header.setStateDescription(entry == null ? null : header.getResources().getString(
                expanded ? R.string.current_price_expanded : R.string.current_price_collapsed));
    }
}
