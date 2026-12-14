package io.github.simonhalvdansson.flux;

import android.animation.Animator;
import android.animation.AnimatorListenerAdapter;
import android.animation.LayoutTransition;
import android.animation.ValueAnimator;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Parcelable;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.ForegroundColorSpan;
import android.text.style.RelativeSizeSpan;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.BaseAdapter;
import android.widget.FrameLayout;
import android.widget.ListView;
import android.widget.TextView;

import androidx.activity.BackEventCompat;
import androidx.activity.OnBackPressedCallback;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.view.OneShotPreDrawListener;
import androidx.core.view.ViewCompat;
import androidx.core.view.accessibility.AccessibilityNodeInfoCompat;
import androidx.interpolator.view.animation.FastOutSlowInInterpolator;
import androidx.interpolator.view.animation.LinearOutSlowInInterpolator;

import com.google.android.material.card.MaterialCardView;
import com.google.android.material.chip.ChipGroup;
import com.google.android.material.color.MaterialColors;

import java.time.LocalDate;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

import io.github.simonhalvdansson.flux.databinding.ListItemAveragePriceBinding;

final class AverageDetailsController {
    private static final String STATE_DAY_OFFSET = "state_average_details_day_offset";
    private static final String STATE_INCREMENT_MINUTES =
            "state_average_details_increment_minutes";
    private static final String STATE_LIST = "state_average_details_list";
    private static final int NO_RESTORE = Integer.MIN_VALUE;
    private static final int MAX_WIDTH_DP = 520;
    private static final int SIDE_MARGIN_DP = 24;
    private static final int ROW_SCROLL_MS = 220;
    private static final long ROW_HIGHLIGHT_HOLD_MS = 850L;
    private static final long ROW_HIGHLIGHT_FADE_MS = 900L;
    private static final int ROW_HIGHLIGHT_ALPHA = 96;

    private final AppCompatActivity activity;
    private final FrameLayout activityRoot;
    private final SharedPreferences sharedPreferences;
    private final View yesterdayAverageCard;
    private final View todayAverageCard;
    private final View tomorrowAverageCard;
    private final OnBackPressedCallback backCallback = new OnBackPressedCallback(false) {
        @Override
        public void handleOnBackStarted(@NonNull BackEventCompat backEvent) {
            startPredictiveBack(backEvent);
        }

        @Override
        public void handleOnBackProgressed(@NonNull BackEventCompat backEvent) {
            updatePredictiveBack(backEvent);
        }

        @Override
        public void handleOnBackCancelled() {
            cancelPredictiveBack();
        }

        @Override
        public void handleOnBackPressed() {
            dismiss(true);
        }
    };

    private FrameLayout overlay;
    private DayCardMorph morph;
    private ValueAnimator motion;
    private float openFraction;
    private boolean closing;
    private int dashboardAccessibility;
    private View activeSourceCard;
    private int activeDayOffset = NO_RESTORE;
    private int activeIncrementMinutes = WidgetPreferences.INCREMENT_60_MINUTES;
    private int pendingDayOffset = NO_RESTORE;
    private int pendingIncrementMinutes = WidgetPreferences.INCREMENT_60_MINUTES;
    private Parcelable pendingList;
    private boolean predictiveBackActive;

    AverageDetailsController(AppCompatActivity activity,
                             FrameLayout activityRoot,
                             SharedPreferences sharedPreferences,
                             View yesterdayAverageCard,
                             View todayAverageCard,
                             View tomorrowAverageCard,
                             Bundle savedInstanceState) {
        this.activity = activity;
        this.activityRoot = activityRoot;
        this.sharedPreferences = sharedPreferences;
        this.yesterdayAverageCard = yesterdayAverageCard;
        this.todayAverageCard = todayAverageCard;
        this.tomorrowAverageCard = tomorrowAverageCard;
        restorePendingState(savedInstanceState);
    }

    OnBackPressedCallback getBackCallback() {
        return backCallback;
    }

    void setupCardDialogs() {
        yesterdayAverageCard.setOnClickListener(
                v -> show(AveragePriceSummaryResolver.DAY_YESTERDAY, v)
        );
        todayAverageCard.setOnClickListener(
                v -> show(AveragePriceSummaryResolver.DAY_TODAY, v)
        );
        tomorrowAverageCard.setOnClickListener(
                v -> show(AveragePriceSummaryResolver.DAY_TOMORROW, v)
        );
    }

    void onSaveInstanceState(Bundle outState) {
        if (overlay == null || closing || activeDayOffset == NO_RESTORE) {
            return;
        }
        outState.putInt(STATE_DAY_OFFSET, activeDayOffset);
        outState.putInt(STATE_INCREMENT_MINUTES, activeIncrementMinutes);
        ListView list = overlay.findViewById(R.id.average_details_price_scroll);
        outState.putParcelable(STATE_LIST, list.onSaveInstanceState());
    }

    void restorePendingDialogIfPossible() {
        if (pendingDayOffset == NO_RESTORE || overlay != null) {
            return;
        }

        View sourceCard = getSourceCard(pendingDayOffset);
        if (sourceCard == null || !sourceCard.isEnabled()) {
            return;
        }

        int dayOffset = pendingDayOffset;
        int incrementMinutes = normalizeIncrement(pendingIncrementMinutes);
        Parcelable listState = pendingList;
        pendingDayOffset = NO_RESTORE;
        pendingIncrementMinutes = WidgetPreferences.INCREMENT_60_MINUTES;
        pendingList = null;
        show(dayOffset, sourceCard, false, incrementMinutes, listState);
    }

    void dismiss(boolean animate) {
        if (overlay == null) {
            return;
        }

        if (!animate || !ValueAnimator.areAnimatorsEnabled()
                || activeSourceCard == null || !activeSourceCard.isAttachedToWindow()) {
            removeOverlay(activeSourceCard);
            return;
        }
        if (closing) return;
        if (openFraction == 0f && morph == null) {
            removeOverlay(activeSourceCard);
            return;
        }
        closing = true;
        predictiveBackActive = false;
        animateCard(0f);
    }

    private void restorePendingState(Bundle savedInstanceState) {
        if (savedInstanceState == null || !savedInstanceState.containsKey(STATE_DAY_OFFSET)) {
            return;
        }
        pendingDayOffset = savedInstanceState.getInt(STATE_DAY_OFFSET, NO_RESTORE);
        pendingIncrementMinutes = savedInstanceState.getInt(
                STATE_INCREMENT_MINUTES,
                WidgetPreferences.INCREMENT_60_MINUTES
        );
        pendingList = savedInstanceState.getParcelable(STATE_LIST, Parcelable.class);
    }

    private void show(int dayOffset, View sourceCard) {
        show(dayOffset, sourceCard, true, WidgetPreferences.INCREMENT_60_MINUTES, null);
    }

    private void show(int dayOffset,
                      View sourceCard,
                      boolean animate,
                      int initialIncrementMinutes,
                      Parcelable listState) {
        if (overlay != null || sourceCard == null) {
            return;
        }

        AveragePriceSummaryResolver.DaySummary details = buildDayDetails(dayOffset);
        if (!details.complete) {
            return;
        }
        FrameLayout currentOverlay = (FrameLayout) activity.getLayoutInflater()
                .inflate(R.layout.dialog_average_details, activityRoot, false);
        View scrim = currentOverlay.findViewById(R.id.average_details_scrim);
        View detailsContainer = currentOverlay.findViewById(R.id.average_details_container);

        overlay = currentOverlay;
        activeSourceCard = sourceCard;
        activeDayOffset = dayOffset;
        activeIncrementMinutes = normalizeIncrement(initialIncrementMinutes);

        bindDialog(currentOverlay, details, activeIncrementMinutes, listState);
        scrim.setOnClickListener(v -> dismiss(true));
        currentOverlay.findViewById(R.id.average_details_close).setOnClickListener(v -> dismiss(true));
        View dashboard = activityRoot.findViewById(R.id.main_container);
        dashboardAccessibility = dashboard.getImportantForAccessibility();
        dashboard.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
        ViewCompat.setAccessibilityPaneTitle(currentOverlay, activity.getString(details.titleResId));
        ViewCompat.replaceAccessibilityAction(currentOverlay,
                AccessibilityNodeInfoCompat.AccessibilityActionCompat.ACTION_DISMISS, null,
                (view, args) -> {
                    dismiss(true);
                    return true;
                });

        activityRoot.addView(currentOverlay, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
        ));
        currentOverlay.setVisibility(View.VISIBLE);
        backCallback.setEnabled(true);
        currentOverlay.requestFocus();

        applyContainerSize(detailsContainer);
        OneShotPreDrawListener.add(currentOverlay, () -> {
            if (overlay != currentOverlay || closing) return;
            if (animate && ValueAnimator.areAnimatorsEnabled()) {
                animateCard(1f);
            } else {
                openFraction = 1f;
                scrim.setAlpha(1f);
                sourceCard.setVisibility(View.INVISIBLE);
                detailsContainer.setVisibility(View.VISIBLE);
            }
        });
    }

    private void startPredictiveBack(@NonNull BackEventCompat event) {
        if (overlay == null || morph != null || closing || !ValueAnimator.areAnimatorsEnabled()) return;
        predictiveBackActive = true;
        overlay.findViewById(R.id.average_details_container).animate().cancel();
        overlay.findViewById(R.id.average_details_scrim).animate().cancel();
        updatePredictiveBack(event);
    }

    private void updatePredictiveBack(@NonNull BackEventCompat event) {
        if (!predictiveBackActive || overlay == null) return;
        float remaining = 1f - event.getProgress();
        float progress = 0.42f * (1f - remaining * remaining);
        float wave = (float) Math.sin(Math.PI * progress);
        int direction = event.getSwipeEdge() == BackEventCompat.EDGE_RIGHT ? -1 : 1;
        View card = overlay.findViewById(R.id.average_details_container);
        card.setScaleX(1f - 0.18f * progress);
        card.setScaleY(1f - 0.18f * progress);
        card.setTranslationX(direction * dpToPx(32) * wave);
        card.setTranslationY(dpToPx(10) * wave);
        overlay.findViewById(R.id.average_details_scrim).setAlpha(1f - 0.75f * progress / 0.42f);
    }

    private void cancelPredictiveBack() {
        if (!predictiveBackActive || overlay == null) return;
        predictiveBackActive = false;
        settleOpen();
    }

    private void settleOpen() {
        View card = overlay.findViewById(R.id.average_details_container);
        card.animate().translationX(0f).translationY(0f).scaleX(1f).scaleY(1f)
                .setDuration(180).setInterpolator(new FastOutSlowInInterpolator()).start();
        overlay.findViewById(R.id.average_details_scrim).animate().alpha(1f).setDuration(180).start();
    }

    private void bindDialog(View currentOverlay,
                            AveragePriceSummaryResolver.DaySummary details,
                            int initialIncrementMinutes,
                            Parcelable listState) {
        ((TextView) currentOverlay.findViewById(R.id.average_details_title))
                .setText(details.titleResId);
        ((TextView) currentOverlay.findViewById(R.id.average_details_date))
                .setText(formatDate(details.date));
        ((TextView) currentOverlay.findViewById(R.id.average_details_average_label))
                .setText(R.string.average_label);

        TextView valueView = currentOverlay.findViewById(R.id.average_details_value);
        TextView unitView = currentOverlay.findViewById(R.id.average_details_unit);
        TextView minPriceView = currentOverlay.findViewById(R.id.average_details_min_price);
        TextView minTimeView = currentOverlay.findViewById(R.id.average_details_min_time);
        TextView maxPriceView = currentOverlay.findViewById(R.id.average_details_max_price);
        TextView maxTimeView = currentOverlay.findViewById(R.id.average_details_max_time);
        String unitText = PriceDisplayUtils.getUnitText(details.countryCode, sharedPreferences);
        valueView.setText(PriceDisplayUtils.formatPrice(
                details.summary.average(),
                details.countryCode,
                sharedPreferences
        ));
        unitView.setText(unitText);
        bindExtreme(minPriceView, minTimeView, details.minEntry, details, unitText);
        bindExtreme(maxPriceView, maxTimeView, details.maxEntry, details, unitText);
        bindExtremeActions(currentOverlay, details);

        ChipGroup chipGroup = currentOverlay.findViewById(R.id.average_details_density_chip_group);
        configureChipAnimation(chipGroup);
        chipGroup.check(getChipForIncrement(initialIncrementMinutes));
        ListView list = currentOverlay.findViewById(R.id.average_details_price_scroll);
        PriceRows rows = new PriceRows(details, unitText, initialIncrementMinutes);
        list.setAdapter(rows);
        if (listState != null) list.onRestoreInstanceState(listState);
        chipGroup.setOnCheckedChangeListener((group, checkedId) -> {
            if (checkedId == View.NO_ID) return;
            activeIncrementMinutes = getIncrementForChip(checkedId);
            rows.highlightNext = null;
            rows.entries = getDisplayEntries(details.entries, activeIncrementMinutes);
            rows.notifyDataSetChanged();
            list.setSelection(0);
        });
    }

    private void bindExtreme(TextView priceView,
                             TextView timeView,
                             PriceFetcher.PriceEntry entry,
                             AveragePriceSummaryResolver.DaySummary details,
                             String unitText) {
        String priceText = PriceDisplayUtils.formatPrice(
                entry.pricePerKwh,
                details.countryCode,
                sharedPreferences
        );
        String displayText = activity.getString(
                R.string.current_price_details_value_exact,
                priceText,
                unitText
        );
        SpannableString styledText = new SpannableString(displayText);
        int unitStart = Math.max(0, displayText.length() - unitText.length());
        int unitColor = MaterialColors.getColor(
                priceView,
                com.google.android.material.R.attr.colorOnSurfaceVariant
        );
        styledText.setSpan(
                new RelativeSizeSpan(0.78f),
                unitStart,
                displayText.length(),
                Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
        );
        styledText.setSpan(
                new ForegroundColorSpan(unitColor),
                unitStart,
                displayText.length(),
                Spanned.SPAN_EXCLUSIVE_EXCLUSIVE
        );
        priceView.setText(styledText);
        timeView.setText(formatTimeRange(entry, details.zoneId));
    }

    private String formatDate(LocalDate date) {
        Locale locale = activity.getResources().getConfiguration().getLocales().get(0);
        String pattern = android.text.format.DateFormat.getBestDateTimePattern(locale, "MMMMd");
        return date.format(DateTimeFormatter.ofPattern(pattern, locale));
    }

    private void configureChipAnimation(ChipGroup chipGroup) {
        LayoutTransition layoutTransition = new LayoutTransition();
        layoutTransition.enableTransitionType(LayoutTransition.CHANGING);
        layoutTransition.setDuration(LayoutTransition.APPEARING, 120L);
        layoutTransition.setDuration(LayoutTransition.DISAPPEARING, 120L);
        layoutTransition.setDuration(LayoutTransition.CHANGE_APPEARING, 180L);
        layoutTransition.setDuration(LayoutTransition.CHANGE_DISAPPEARING, 180L);
        layoutTransition.setDuration(LayoutTransition.CHANGING, 180L);
        chipGroup.setLayoutTransition(layoutTransition);
    }

    // Only inflate and format the visible intervals before the card can start moving.
    private final class PriceRows extends BaseAdapter {
        private final AveragePriceSummaryResolver.DaySummary details;
        private final String unit;
        private List<PriceFetcher.PriceEntry> entries;
        private PriceFetcher.PriceEntry highlightNext;

        PriceRows(AveragePriceSummaryResolver.DaySummary details, String unit, int increment) {
            this.details = details;
            this.unit = unit;
            entries = getDisplayEntries(details.entries, increment);
        }

        @Override public int getCount() { return entries.size(); }
        @Override public PriceFetcher.PriceEntry getItem(int position) { return entries.get(position); }
        @Override public long getItemId(int position) { return position; }
        @Override public boolean areAllItemsEnabled() { return false; }
        @Override public boolean isEnabled(int position) { return false; }

        @Override public View getView(int position, View recycled, ViewGroup parent) {
            ListItemAveragePriceBinding row;
            if (recycled == null) {
                row = ListItemAveragePriceBinding.inflate(activity.getLayoutInflater(), parent, false);
                row.getRoot().setTag(row);
            } else {
                row = (ListItemAveragePriceBinding) recycled.getTag();
                recycled.setForeground(null);
            }
            PriceFetcher.PriceEntry entry = getItem(position);
            row.averageDetailsPriceRowTime.setText(formatTimeRange(entry, details.zoneId));
            row.averageDetailsPriceRowValue.setText(activity.getString(R.string.current_price_details_value_exact,
                    PriceDisplayUtils.formatPrice(entry.pricePerKwh, details.countryCode, sharedPreferences), unit));
            if (entry == highlightNext) {
                highlightRow(row.getRoot());
                highlightNext = null;
            }
            return row.getRoot();
        }
    }

    private void bindExtremeActions(View currentOverlay,
                                    AveragePriceSummaryResolver.DaySummary details) {
        bindExtremeAction(
                currentOverlay.findViewById(R.id.average_details_min),
                currentOverlay,
                details.minEntry
        );
        bindExtremeAction(
                currentOverlay.findViewById(R.id.average_details_max),
                currentOverlay,
                details.maxEntry
        );
    }

    private void bindExtremeAction(View container,
                                   View currentOverlay,
                                   PriceFetcher.PriceEntry entry) {
        boolean enabled = entry != null;
        container.setEnabled(enabled);
        container.setClickable(enabled);
        container.setFocusable(enabled);
        container.setOnClickListener(enabled
                ? v -> scrollToEntry(currentOverlay, entry)
                : null);
    }

    private void scrollToEntry(View currentOverlay, PriceFetcher.PriceEntry entry) {
        ListView list = currentOverlay.findViewById(R.id.average_details_price_scroll);
        if (list.getChildCount() == 0) return;
        PriceRows rows = (PriceRows) list.getAdapter();
        for (int i = 0; i < rows.getCount(); i++) {
            PriceFetcher.PriceEntry target = rows.getItem(i);
            if (!containsEntry(target, entry)) continue;
            // An offscreen interval only has a row once the list scrolls it into view.
            View row = list.getChildAt(i - list.getFirstVisiblePosition());
            rows.highlightNext = row == null ? target : null;
            if (row != null) highlightRow(row);
            int center = (list.getHeight() - list.getChildAt(0).getHeight()) / 2 - list.getPaddingTop();
            list.smoothScrollToPositionFromTop(i, center, ROW_SCROLL_MS);
            return;
        }
    }

    private boolean containsEntry(PriceFetcher.PriceEntry displayEntry,
                                  PriceFetcher.PriceEntry targetEntry) {
        if (displayEntry == null
                || targetEntry == null
                || displayEntry.startTime == null
                || displayEntry.endTime == null
                || targetEntry.startTime == null
                || targetEntry.endTime == null) {
            return false;
        }
        boolean containsTarget = !targetEntry.startTime.isBefore(displayEntry.startTime)
                && !targetEntry.endTime.isAfter(displayEntry.endTime);
        boolean overlapsTarget = targetEntry.startTime.isBefore(displayEntry.endTime)
                && targetEntry.endTime.isAfter(displayEntry.startTime);
        return containsTarget || overlapsTarget;
    }

    private void highlightRow(View row) {
        int highlightColor = MaterialColors.getColor(
                row,
                com.google.android.material.R.attr.colorSecondaryContainer
        );
        GradientDrawable highlight = new GradientDrawable();
        highlight.setColor(withAlpha(highlightColor, ROW_HIGHLIGHT_ALPHA));
        highlight.setCornerRadius(dpToPx(12));
        row.setForeground(highlight);

        ValueAnimator animator = ValueAnimator.ofInt(ROW_HIGHLIGHT_ALPHA, 0);
        animator.setStartDelay(ROW_HIGHLIGHT_HOLD_MS);
        animator.setDuration(ROW_HIGHLIGHT_FADE_MS);
        animator.setInterpolator(new LinearOutSlowInInterpolator());
        animator.addUpdateListener(animation -> highlight.setColor(withAlpha(
                highlightColor,
                (int) animation.getAnimatedValue()
        )));
        animator.addListener(new AnimatorListenerAdapter() {
            @Override
            public void onAnimationEnd(Animator animation) {
                if (row.getForeground() == highlight) {
                    row.setForeground(null);
                }
            }
        });
        animator.start();
    }

    private int withAlpha(int color, int alpha) {
        return Color.argb(alpha, Color.red(color), Color.green(color), Color.blue(color));
    }

    private List<PriceFetcher.PriceEntry> getDisplayEntries(List<PriceFetcher.PriceEntry> entries,
                                                            int incrementMinutes) {
        if (incrementMinutes <= WidgetPreferences.INCREMENT_15_MINUTES) {
            return new ArrayList<>(entries);
        }
        return PriceFetcher.aggregateConsecutive(
                entries,
                incrementMinutes,
                WidgetPreferences.POOL_MODE_AVERAGE
        );
    }

    private int getIncrementForChip(int checkedId) {
        if (checkedId == R.id.average_details_density_30_chip) {
            return WidgetPreferences.INCREMENT_30_MINUTES;
        }
        if (checkedId == R.id.average_details_density_hourly_chip) {
            return WidgetPreferences.INCREMENT_60_MINUTES;
        }
        return WidgetPreferences.INCREMENT_15_MINUTES;
    }

    private int getChipForIncrement(int incrementMinutes) {
        if (incrementMinutes == WidgetPreferences.INCREMENT_15_MINUTES) {
            return R.id.average_details_density_15_chip;
        }
        if (incrementMinutes == WidgetPreferences.INCREMENT_30_MINUTES) {
            return R.id.average_details_density_30_chip;
        }
        return R.id.average_details_density_hourly_chip;
    }

    private int normalizeIncrement(int incrementMinutes) {
        if (incrementMinutes == WidgetPreferences.INCREMENT_15_MINUTES
                || incrementMinutes == WidgetPreferences.INCREMENT_30_MINUTES
                || incrementMinutes == WidgetPreferences.INCREMENT_60_MINUTES) {
            return incrementMinutes;
        }
        return WidgetPreferences.INCREMENT_60_MINUTES;
    }

    private View getSourceCard(int dayOffset) {
        if (dayOffset == AveragePriceSummaryResolver.DAY_YESTERDAY) {
            return yesterdayAverageCard;
        }
        if (dayOffset == AveragePriceSummaryResolver.DAY_TOMORROW) {
            return tomorrowAverageCard;
        }
        if (dayOffset == AveragePriceSummaryResolver.DAY_TODAY) {
            return todayAverageCard;
        }
        return null;
    }

    private String formatTimeRange(PriceFetcher.PriceEntry entry, ZoneId zoneId) {
        if (entry == null || entry.startTime == null || entry.endTime == null) {
            return "";
        }
        return PriceWindowFormatter.range(activity, entry.startTime.toInstant(), entry.endTime.toInstant(), zoneId);
    }

    private AveragePriceSummaryResolver.DaySummary buildDayDetails(int dayOffset) {
        String countryCode = PriceRepository.getSelectedCountryCode(activity, sharedPreferences);
        List<PriceFetcher.PriceEntry> allEntries =
                CurrentPriceResolver.getAdjustedEntries(activity, sharedPreferences);
        return AveragePriceSummaryResolver.resolveDay(allEntries, countryCode, dayOffset);
    }

    private void applyContainerSize(View detailsContainer) {
        int rootWidth = activityRoot.getWidth();
        if (rootWidth <= 0) {
            rootWidth = activity.getResources().getDisplayMetrics().widthPixels;
        }
        int availableWidth = Math.max(1, rootWidth - dpToPx(SIDE_MARGIN_DP * 2));
        int targetWidth = Math.min(availableWidth, dpToPx(MAX_WIDTH_DP));
        FrameLayout.LayoutParams params = (FrameLayout.LayoutParams) detailsContainer.getLayoutParams();
        params.width = targetWidth;
        // The parent constrains the nested scroll view in the normal layout pass.
        params.topMargin = params.bottomMargin = dpToPx(SIDE_MARGIN_DP);
        params.gravity = Gravity.CENTER;
        detailsContainer.setLayoutParams(params);
    }

    private void animateCard(float target) {
        cancelMotion();
        MaterialCardView row = (MaterialCardView) activeSourceCard;
        MaterialCardView card = overlay.findViewById(R.id.average_details_container);
        View scrim = overlay.findViewById(R.id.average_details_scrim);
        scrim.animate().cancel();
        card.animate().cancel();
        if (morph == null) {
            morph = new DayCardMorph(overlay, row, card);
            overlay.getOverlay().add(morph);
            morph.layout(0, 0, overlay.getWidth(), overlay.getHeight());
            row.setVisibility(View.INVISIBLE);
            card.setVisibility(View.INVISIBLE);
        }
        float start = openFraction;
        float startDim = scrim.getAlpha();
        motion = ValueAnimator.ofFloat(0f, 1f);
        motion.setDuration(Math.round(Math.abs(target - start) * (target == 1f ? 245 : 210)));
        motion.setInterpolator(new android.view.animation.LinearInterpolator());
        FastOutSlowInInterpolator easing = new FastOutSlowInInterpolator();
        motion.addUpdateListener(animation -> {
            float step = (float) animation.getAnimatedValue();
            openFraction = start + (target - start) * step;
            // Time the fade independently of the surface easing, including on reversal.
            float alpha = Math.max(0f, (openFraction - .36f) / .64f);
            morph.setFraction(easing.getInterpolation(openFraction), alpha);
            scrim.setAlpha(startDim + (target - startDim) * easing.getInterpolation(step));
        });
        motion.addListener(new AnimatorListenerAdapter() {
            @Override
            public void onAnimationEnd(Animator animation) {
                motion = null;
                overlay.getOverlay().remove(morph);
                morph = null;
                if (target == 1f) {
                    card.setVisibility(View.VISIBLE);
                } else {
                    removeOverlay(row);
                }
            }
        });
        motion.start();
    }

    private void cancelMotion() {
        if (motion == null) return;
        motion.removeAllListeners();
        motion.cancel();
        motion = null;
    }

    private void removeOverlay(View sourceCard) {
        cancelMotion();
        if (overlay != null && morph != null) overlay.getOverlay().remove(morph);
        morph = null;
        closing = false;
        predictiveBackActive = false;
        openFraction = 0f;
        if (sourceCard != null) {
            sourceCard.setVisibility(View.VISIBLE);
        }
        if (overlay != null) {
            overlay.animate().cancel();
            activityRoot.removeView(overlay);
            activityRoot.findViewById(R.id.main_container).setImportantForAccessibility(dashboardAccessibility);
            if (sourceCard != null && !sourceCard.isInTouchMode()) sourceCard.requestFocus();
        }
        overlay = null;
        activeSourceCard = null;
        activeDayOffset = NO_RESTORE;
        activeIncrementMinutes = WidgetPreferences.INCREMENT_60_MINUTES;
        backCallback.setEnabled(false);
    }

    private int dpToPx(int dp) {
        return Math.round(TypedValue.applyDimension(
                TypedValue.COMPLEX_UNIT_DIP,
                dp,
                activity.getResources().getDisplayMetrics()
        ));
    }
}
