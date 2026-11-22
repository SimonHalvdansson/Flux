package io.github.simonhalvdansson.flux;

import android.animation.ValueAnimator;
import android.content.Context;
import android.view.View;
import android.view.animation.PathInterpolator;
import android.widget.TextView;

import com.google.android.material.button.MaterialButton;
import com.google.android.material.slider.Slider;

import java.time.Instant;
import java.time.ZoneId;
import java.util.function.LongConsumer;

/** A quarter-hour timeline over the intervals currently published by the markets. */
final class AtlasTimeline {
    static final long QUARTER = 15 * 60;
    private final Context context;
    private final ZoneId zone;
    private final Slider slider;
    private final TextView time;
    private final MaterialButton action;
    private final View earlier, later;
    private final float hiddenOffset;
    private final PathInterpolator easing = new PathInterpolator(.2f, 0f, 0f, 1f);
    private long slot, firstSlot, actionTarget;
    private boolean dragging, actionShown;

    AtlasTimeline(View root, LongConsumer select) {
        context = root.getContext();
        zone = RegionConfig.getZoneId(PriceRepository.getSelectedCountryCode(context));
        time = root.findViewById(R.id.atlas_time);
        earlier = root.findViewById(R.id.atlas_previous);
        later = root.findViewById(R.id.atlas_next);
        earlier.setOnClickListener(v -> select.accept(slot - QUARTER));
        later.setOnClickListener(v -> select.accept(slot + QUARTER));
        action = root.findViewById(R.id.atlas_time_action);
        action.setOnClickListener(v -> select.accept(actionTarget));
        hiddenOffset = 5 * context.getResources().getDisplayMetrics().density;
        action.setAlpha(0f);
        action.setTranslationY(hiddenOffset);

        slider = root.findViewById(R.id.atlas_scrubber);
        slider.setLabelFormatter(value -> intervalLabel(slotAt(value), false));
        slider.addOnSliderTouchListener(new Slider.OnSliderTouchListener() {
            @Override public void onStartTrackingTouch(Slider view) { dragging = true; }

            @Override public void onStopTrackingTouch(Slider view) {
                dragging = false;
                select.accept(slotAt(view.getValue()));
            }
        });
        slider.addOnChangeListener((view, value, fromUser) -> {
            // Touch previews the time in the thumb label. Keyboard and accessibility steps commit directly.
            if (fromUser && !dragging) select.accept(slotAt(value));
        });
    }

    void bind(long selected, boolean live, long earliest, long end) {
        slot = selected;
        String label = intervalLabel(slot, live);
        time.setText(label);
        boolean available = earliest < end;
        long first = available ? Math.floorDiv(earliest, QUARTER) * QUARTER : 0;
        long last = available ? Math.floorDiv(end - 1, QUARTER) * QUARTER : 0;
        long nearest = Math.max(first, Math.min(slot, last));
        setEnabled(earlier, available && slot - QUARTER >= first && slot - QUARTER <= last);
        setEnabled(later, available && slot + QUARTER >= first && slot + QUARTER <= last);
        if (!dragging) {
            // Keep the range stable under the finger while more country files arrive.
            firstSlot = first;
            int quarters = (int) ((last - first) / QUARTER);
            int range = Math.max(1, quarters);
            if (slider.getValueTo() != range) slider.setValueTo(range);
            slider.setValue((nearest - first) / QUARTER);
            setEnabled(slider, quarters > 0);
        }
        boolean outside = available && (slot < first || slot > last);
        actionTarget = live && outside ? nearest : 0;
        if (!live || outside) action.setText(live ? R.string.atlas_nearest : R.string.atlas_return_now);
        showAction(!live || outside);
    }

    private long slotAt(float value) {
        return firstSlot + Math.round(value) * QUARTER;
    }

    private String intervalLabel(long epoch, boolean live) {
        Instant start = Instant.ofEpochSecond(epoch);
        String clock = PriceWindowFormatter.range(context, start, start.plusSeconds(QUARTER), zone);
        if (live) return context.getString(R.string.atlas_live_time, clock);
        return context.getString(R.string.atlas_browse_time, PriceWindowFormatter.day(context, start, zone, Instant.now()), clock);
    }

    private void showAction(boolean show) {
        if (actionShown == show) return;
        actionShown = show;
        action.animate().cancel();
        action.setClickable(show);
        action.setFocusable(show);
        action.setImportantForAccessibility(show ? View.IMPORTANT_FOR_ACCESSIBILITY_YES : View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        float alpha = show ? 1f : 0f;
        float offset = show ? 0f : hiddenOffset;
        if (!action.isLaidOut() || !ValueAnimator.areAnimatorsEnabled()) {
            action.setAlpha(alpha);
            action.setTranslationY(offset);
            action.setVisibility(show ? View.VISIBLE : View.INVISIBLE);
            return;
        }
        action.setVisibility(View.VISIBLE);
        action.animate().alpha(alpha).translationY(offset).setDuration(show ? 200 : 150)
                .setInterpolator(easing).withEndAction(() -> {
                    if (!actionShown) action.setVisibility(View.INVISIBLE);
                }).start();
    }

    private static void setEnabled(View view, boolean enabled) {
        view.setEnabled(enabled);
        view.setAlpha(enabled ? 1f : .35f);
    }
}
