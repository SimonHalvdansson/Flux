package io.github.simonhalvdansson.flux;

import android.animation.ValueAnimator;
import android.content.Context;
import android.content.SharedPreferences;
import android.view.View;
import android.view.animation.PathInterpolator;
import android.widget.TextView;

import com.google.android.material.button.MaterialButtonToggleGroup;
import com.google.android.material.card.MaterialCardView;
import com.google.android.material.color.MaterialColors;

import java.time.Instant;
import java.time.ZoneId;
import java.util.Collections;
import java.util.List;

final class PricePlannerController {
    static final String KEY_HOURS = "planner_duration_hours";
    private final Context context;
    private final SharedPreferences prefs;
    private static final PathInterpolator ENTER = new PathInterpolator(.05f, .7f, .1f, 1f);
    private static final PathInterpolator EXIT = new PathInterpolator(.3f, 0f, .8f, .15f);
    private record Summary(String day, String endDay, String range, String rate, String basis, String missing) {}
    private Summary target;
    private Summary displayed;
    private final View summary, days, arrow, chips;
    private final TextView day, endDay, basisLabel, missingLabel;
    private final TextView range;
    private final TextView rate;
    private final View timelineGroup;
    private final PlannerTimelineView timeline;
    private final TextView horizon;
    private final MaterialButtonToggleGroup durations;
    private List<PriceFetcher.PriceEntry> entries = Collections.emptyList();
    private String country;
    private boolean hasRendered;

    PricePlannerController(View root, SharedPreferences prefs) {
        this.context = root.getContext();
        this.prefs = prefs;
        int surface = MaterialColors.getColor(root, com.google.android.material.R.attr.colorSurface);
        int accent = MaterialColors.getColor(root, com.google.android.material.R.attr.colorTertiary);
        ((MaterialCardView) root).setCardBackgroundColor(MaterialColors.layer(surface, accent, 0.08f));
        summary = root.findViewById(R.id.planner_summary);
        days = root.findViewById(R.id.planner_days);
        arrow = root.findViewById(R.id.planner_day_arrow);
        chips = root.findViewById(R.id.planner_chips);
        basisLabel = root.findViewById(R.id.planner_basis);
        missingLabel = root.findViewById(R.id.planner_unavailable);
        endDay = root.findViewById(R.id.planner_end_day);
        day = root.findViewById(R.id.planner_day);
        range = root.findViewById(R.id.planner_range);
        rate = root.findViewById(R.id.planner_rate);
        timelineGroup = root.findViewById(R.id.planner_timeline_group);
        timeline = root.findViewById(R.id.planner_timeline);
        horizon = root.findViewById(R.id.planner_horizon);
        durations = root.findViewById(R.id.planner_duration_group);
        durations.check(buttonFor(getSavedHours(prefs)));
        durations.addOnButtonCheckedListener((group, checkedId, checked) -> {
            if (!checked) return;
            int hours = checkedId == R.id.planner_one_hour ? 1 : checkedId == R.id.planner_four_hours ? 4 : 2;
            if (getSavedHours(prefs) == hours) return;
            prefs.edit().putInt(KEY_HOURS, hours).apply();
            if (country != null) render(entries, country);
            PriceCardReceiver.requestUpdate(context, PlanWidget.class);
        });
    }

    static int getSavedHours(SharedPreferences prefs) {
        int hours = prefs.getInt(KEY_HOURS, 2);
        return hours == 1 || hours == 4 ? hours : 2;
    }

    void render(List<PriceFetcher.PriceEntry> adjustedEntries, String selectedCountry) {
        entries = adjustedEntries == null ? Collections.emptyList() : adjustedEntries;
        country = selectedCountry;
        Instant now = Instant.now();
        ZoneId zone = RegionConfig.getZoneId(country);
        int hours = getSavedHours(prefs);
        durations.check(buttonFor(hours));
        boolean animate = hasRendered && !entries.isEmpty() && range.isLaidOut()
                && range.isShown() && ValueAnimator.areAnimatorsEnabled();
        hasRendered = true;
        CheapestWindowResolver.Window best = CheapestWindowResolver.find(entries, now, hours);
        if (best == null) {
            show(new Summary(null, null, context.getString(R.string.planner_waiting), null, null,
                    context.getString(R.string.planner_missing_run, hours)), animate);
            timelineGroup.setVisibility(View.GONE);
            timeline.clearWindow();
            return;
        }

        String average = context.getString(R.string.planner_average,
                PriceDisplayUtils.formatPrice(best.averagePrice, country, prefs),
                PriceDisplayUtils.getUnitText(country, prefs));
        boolean vat = prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true);
        boolean fee = PriceDisplayUtils.parseGridFee(GridFeePreferences.getSavedGridFee(prefs, country),
                country, prefs) != 0;
        int basis = vat ? (fee ? R.string.planner_vat_and_fee : R.string.planner_vat)
                : (fee ? R.string.planner_fee : R.string.planner_before_vat);
        String detail = context.getString(basis);
        if (prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false)) {
            detail = context.getString(R.string.planner_pair, detail, context.getString(R.string.planner_support));
        }
        String startDay = PriceWindowFormatter.day(context, best.start, zone, now);
        String lastDay = PriceWindowFormatter.day(context, best.end, zone, now);
        show(new Summary(startDay, startDay.equals(lastDay) ? null : lastDay,
                PriceWindowFormatter.range(context, best.start, best.end, zone), average, detail, null), animate);

        Instant last = best.end;
        for (int i = entries.size() - 1; i >= 0; i--) {
            if (CheapestWindowResolver.isUsable(entries.get(i))) {
                last = entries.get(i).endTime.toInstant();
                break;
            }
        }
        timeline.bind(entries, now, last, best, animate);
        horizon.setText(PriceWindowFormatter.horizon(context, last, zone));
        timelineGroup.setVisibility(View.VISIBLE);
    }

    private void show(Summary next, boolean animate) {
        if (next.equals(target) && animate) return;
        target = next;
        summary.animate().cancel();
        if (!animate) {
            bindSummary(next);
            summary.setAlpha(1f);
            summary.setTranslationY(0f);
            return;
        }
        Runnable enter = () -> {
            if (target != next) return;
            if (!next.equals(displayed)) {
                bindSummary(next);
                summary.setTranslationY(3 * summary.getResources().getDisplayMetrics().density);
            }
            summary.animate().alpha(1f).translationY(0f).setDuration(170).setInterpolator(ENTER).start();
        };
        if (next.equals(displayed)) enter.run();
        else summary.animate().alpha(0f).setDuration(Math.round(85 * summary.getAlpha()))
                .setInterpolator(EXIT).withEndAction(enter).start();
    }

    private void bindSummary(Summary value) {
        displayed = value;
        days.setVisibility(value.day == null ? View.GONE : View.VISIBLE);
        day.setText(value.day);
        int endVisibility = value.endDay == null ? View.GONE : View.VISIBLE;
        arrow.setVisibility(endVisibility);
        endDay.setVisibility(endVisibility);
        endDay.setText(value.endDay);
        range.setText(value.range);
        chips.setVisibility(value.missing == null ? View.VISIBLE : View.GONE);
        rate.setText(value.rate);
        basisLabel.setText(value.basis);
        missingLabel.setVisibility(value.missing == null ? View.GONE : View.VISIBLE);
        missingLabel.setText(value.missing);
    }

    private static int buttonFor(int hours) {
        if (hours == 1) return R.id.planner_one_hour;
        if (hours == 4) return R.id.planner_four_hours;
        return R.id.planner_two_hours;
    }
}
