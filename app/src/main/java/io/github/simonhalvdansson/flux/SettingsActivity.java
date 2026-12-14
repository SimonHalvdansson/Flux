package io.github.simonhalvdansson.flux;

import android.app.Dialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.method.LinkMovementMethod;
import android.text.style.URLSpan;
import android.view.LayoutInflater;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.app.AppCompatDelegate;
import androidx.core.graphics.Insets;
import androidx.core.graphics.ColorUtils;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;

import com.google.android.material.color.MaterialColors;
import com.google.android.material.card.MaterialCardView;
import com.google.android.material.dialog.MaterialAlertDialogBuilder;

import java.text.NumberFormat;
import java.time.ZonedDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;

import io.github.simonhalvdansson.flux.ChoiceMenu.Options;
import io.github.simonhalvdansson.flux.databinding.ActivitySettingsBinding;
import io.github.simonhalvdansson.flux.databinding.ActivitySettingsDetailBinding;
import io.github.simonhalvdansson.flux.databinding.DialogGridFeeBinding;
import io.github.simonhalvdansson.flux.databinding.SettingsSegmentsBinding;
import io.github.simonhalvdansson.flux.databinding.SettingsBackgroundOptionBinding;
import io.github.simonhalvdansson.flux.databinding.SettingsBackgroundPickerBinding;
import io.github.simonhalvdansson.flux.databinding.SettingsRowBinding;

public class SettingsActivity extends AppCompatActivity {
    private static final int[] NIGHT_MODES = {AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM,
            AppCompatDelegate.MODE_NIGHT_NO, AppCompatDelegate.MODE_NIGHT_YES};
    private static final int[] NIGHT_LABELS = {R.string.settings_system, R.string.settings_light,
            R.string.settings_dark};
    private static final int[] POOL_MODES = {WidgetPreferences.POOL_MODE_MIN,
            WidgetPreferences.POOL_MODE_AVERAGE, WidgetPreferences.POOL_MODE_MAX};
    private static final int[] POOL_LABELS = {R.string.settings_pool_min,
            R.string.settings_pool_average, R.string.settings_pool_max};

    private static final String PAGE = "settings_page";
    private static final String CHART = "chart";
    private static final String ABOUT = "about";
    private static final String LICENSES = "licenses";
    private static final String LICENSE = "license_entry";
    private MainChartController preview;
    private List<PriceFetcher.PriceEntry> previewEntries;
    private SharedPreferences prefs;
    private SettingsRowBinding country, area, vat, support, fee, units, scale;
    private SettingsBackgroundOptionBinding aurora, paper;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        prefs = PriceRepository.getPreferences(this);
        String page = getIntent().getStringExtra(PAGE);
        if (CHART.equals(page) || ABOUT.equals(page) || LICENSES.equals(page)) {
            createDetail(page);
            return;
        }
        ActivitySettingsBinding ui = ActivitySettingsBinding.inflate(getLayoutInflater());
        setContentView(ui.getRoot());
        ui.settingsToolbar.setNavigationOnClickListener(v -> finish());
        applyInsets(ui.getRoot(), ui.settingsToolbar, ui.settingsScroll);
        adaptColumns(ui);
        int headingColor = ColorUtils.blendARGB(color(com.google.android.material.R.attr.colorOnSurfaceVariant),
                color(androidx.appcompat.R.attr.colorPrimary), 0.45f);
        ui.settingsAppearanceHeading.setTextColor(headingColor);
        ui.settingsMarketHeading.setTextColor(headingColor);
        ui.settingsChartHeading.setTextColor(headingColor);

        segments(ui.settingsAppearanceCard, R.string.settings_theme, NIGHT_LABELS,
                indexOf(NIGHT_MODES, AppearancePreferences.getNightMode(prefs), 0),
                index -> AppearancePreferences.setNightMode(prefs, NIGHT_MODES[index]));
        SettingsBackgroundPickerBinding picker = SettingsBackgroundPickerBinding.inflate(
                getLayoutInflater(), ui.settingsAppearanceCard, true);
        aurora = backgroundChoice(picker.settingsBackgroundOptions, true);
        paper = backgroundChoice(picker.settingsBackgroundOptions, false);
        country = row(ui.settingsMarketCard, R.drawable.ic_settings_market, R.string.country_label);
        area = row(ui.settingsMarketCard, R.drawable.ic_settings_area, R.string.settings_area);
        vat = row(ui.settingsMarketCard, R.drawable.ic_settings_tax, R.string.vat_label);
        support = row(ui.settingsMarketCard, R.drawable.ic_settings_bolt, R.string.stromstotte_label);
        fee = row(ui.settingsMarketCard, R.drawable.ic_settings_receipt, R.string.grid_fee_label);
        units = row(ui.settingsMarketCard, R.drawable.ic_settings_scale, R.string.price_display_label);
        link(ui.settingsChartCard, R.drawable.ic_settings_pool, R.string.settings_chart,
                getString(R.string.settings_chart_summary), v -> openPage(CHART));
        link(ui.settingsChartCard, R.drawable.ic_info_18, R.string.about_button_label,
                getString(R.string.about_version_format, BuildConfig.VERSION_NAME), v -> openPage(ABOUT));
        if (BuildConfig.DEBUG_SETTINGS_ENABLED) {
            ui.settingsDebugSection.setVisibility(View.VISIBLE);
            link(ui.settingsDebugCard, R.drawable.ic_atlas_globe, R.string.settings_replay,
                    getString(R.string.settings_replay_summary), v -> startActivity(new Intent(this, WelcomeActivity.class)
                            .putExtra(WelcomeActivity.DEBUG_REPLAY, true)));
        }

        switchAction(vat, PriceUpdateJobService.KEY_APPLY_VAT, true);
        switchAction(support, PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, true);
        bindValues();
    }

    private void applyInsets(View root, View toolbar, View scroll) {
        getWindow().setStatusBarColor(Color.TRANSPARENT);
        getWindow().setNavigationBarColor(Color.TRANSPARENT);
        getWindow().setNavigationBarContrastEnforced(false);
        boolean light = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                != Configuration.UI_MODE_NIGHT_YES;
        var controller = WindowCompat.getInsetsController(getWindow(), root);
        controller.setAppearanceLightStatusBars(light);
        controller.setAppearanceLightNavigationBars(light);
        int toolbarHeight = toolbar.getLayoutParams().height;
        int start = toolbar.getPaddingLeft(), end = toolbar.getPaddingRight();
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets bars = insets.getInsets(WindowInsetsCompat.Type.systemBars()
                    | WindowInsetsCompat.Type.displayCutout());
            ViewGroup.LayoutParams params = toolbar.getLayoutParams();
            if (params.height != toolbarHeight + bars.top) {
                params.height = toolbarHeight + bars.top;
                toolbar.setLayoutParams(params);
            }
            toolbar.setPadding(start + bars.left, bars.top, end + bars.right, 0);
            scroll.setPadding(bars.left, 0, bars.right, bars.bottom);
            return insets;
        });
    }

    private void link(LinearLayout parent, int icon, int title, String text, View.OnClickListener action) {
        SettingsRowBinding item = row(parent, icon, title);
        summary(item, text);
        item.getRoot().setOnClickListener(action);
    }

    static Intent aboutIntent(Context context) {
        return new Intent(context, SettingsActivity.class).putExtra(PAGE, ABOUT);
    }

    private void openPage(String page) {
        startActivity(new Intent(this, SettingsActivity.class).putExtra(PAGE, page));
    }

    private void createDetail(String page) {
        ActivitySettingsDetailBinding ui = ActivitySettingsDetailBinding.inflate(getLayoutInflater());
        setContentView(ui.getRoot());
        applyInsets(ui.getRoot(), ui.detailToolbar, ui.detailScroll);
        boolean chart = CHART.equals(page);
        int title = chart ? R.string.settings_chart : LICENSES.equals(page) ? R.string.licenses : R.string.about_button_label;
        setTitle(title);
        ui.detailToolbar.setTitle(title);
        ui.detailToolbar.setNavigationOnClickListener(v -> finish());
        if (getResources().getConfiguration().screenWidthDp > 640) ui.detailContent.getLayoutParams().width = dp(640);
        if (LICENSES.equals(page)) {
            LicensesPage.show(this, ui.detailContent, getIntent().getStringExtra(LICENSE),
                    entry -> startActivity(new Intent(this, SettingsActivity.class)
                            .putExtra(PAGE, LICENSES).putExtra(LICENSE, entry)));
            return;
        }
        LayoutInflater.from(ui.detailContent.getContext()).inflate(
                chart ? R.layout.settings_chart_options : R.layout.settings_about, ui.detailContent, true);
        if (chart) {
            setupChartPreview();
        } else {
            TextView version = findViewById(R.id.about_version);
            version.setText(getString(R.string.about_version_format, BuildConfig.VERSION_NAME)
                    + (BuildConfig.DEBUG_SETTINGS_ENABLED ? " (" + BuildConfig.BUILD_TYPE + ")" : ""));
            FluxIconView icon = findViewById(R.id.about_icon);
            icon.post(icon::play);
            findViewById(R.id.about_button_flux_github).setOnClickListener(v -> openUrl(R.string.about_flux_github_url));
            findViewById(R.id.about_button_entsoe_mirror_github).setOnClickListener(v ->
                    openUrl(R.string.about_entsoe_mirror_github_url));
            findViewById(R.id.about_button_licenses).setOnClickListener(v -> openPage(LICENSES));
        }
    }

    private void openUrl(int url) {
        startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(getString(url))));
    }

    private void setupChartPreview() {
        LinearLayout controls = findViewById(R.id.chart_options_card);
        MaterialCardView chart = findViewById(R.id.bar_chart_section);
        chart.setCardBackgroundColor(MaterialColors.getColor(controls, R.attr.fluxSettingsCardColor));
        scale = row(controls, R.drawable.ic_settings_scale, R.string.settings_axis);
        segments(controls, R.string.settings_pool, POOL_LABELS, poolIndex(), index -> {
            prefs.edit().putInt(MainChartController.KEY_BAR_POOL_MODE, POOL_MODES[index]).apply();
            preview.render(previewEntries);
        });
        getLayoutInflater().inflate(R.layout.settings_chart_modes, findViewById(R.id.price_data_content), true);
        switchAction(scale, MainChartController.KEY_SHOW_Y_AXIS, false);
        String country = market().getCode();
        previewEntries = CurrentPriceResolver.getAdjustedEntries(this, prefs);
        if (previewEntries.isEmpty()) {
            ((TextView) findViewById(R.id.chart_preview_label)).setText(R.string.settings_preview_sample);
            previewEntries = samplePrices(country);
        }
        ((TextView) findViewById(R.id.curve_unit)).setText(PriceDisplayUtils.getUnitText(country, prefs));
        preview = new MainChartController(this, prefs, false, () -> preview.render(previewEntries));
        preview.setup();
        bindValues();
    }

    private static List<PriceFetcher.PriceEntry> samplePrices(String country) {
        ZonedDateTime first = ZonedDateTime.now(RegionConfig.getZoneId(country))
                .truncatedTo(ChronoUnit.HOURS).minusHours(3);
        List<PriceFetcher.PriceEntry> entries = new ArrayList<>();
        for (int i = 0; i < 96; i++) {
            PriceFetcher.PriceEntry entry = new PriceFetcher.PriceEntry();
            entry.startTime = first.plusMinutes(i * 15L).toOffsetDateTime();
            entry.endTime = entry.startTime.plusMinutes(15);
            entry.pricePerKwh = .55 + .22 * Math.cos(i * .11) + .12 * Math.sin(i * 1.45);
            entries.add(entry);
        }
        return entries;
    }

    @Override public boolean dispatchTouchEvent(MotionEvent event) {
        if (preview != null) preview.dismissTooltipOnOutsideTouch(event);
        return super.dispatchTouchEvent(event);
    }

    @Override protected void onStop() {
        if (preview != null) preview.onStop();
        super.onStop();
    }

    private void adaptColumns(ActivitySettingsBinding ui) {
        Configuration screen = getResources().getConfiguration();
        boolean twoColumns = screen.screenWidthDp >= 720 * Math.max(1f, screen.fontScale);
        int maxWidth = twoColumns ? 1000 : 620;
        ui.settingsContent.getLayoutParams().width = screen.screenWidthDp > maxWidth
                ? dp(maxWidth) : ViewGroup.LayoutParams.MATCH_PARENT;
        if (twoColumns) {
            ui.settingsColumns.setOrientation(LinearLayout.HORIZONTAL);
            ui.settingsSecondColumn.removeView(ui.settingsChartSection);
            ui.settingsFirstColumn.addView(ui.settingsChartSection);
            LinearLayout.LayoutParams first = new LinearLayout.LayoutParams(0,
                    ViewGroup.LayoutParams.WRAP_CONTENT, 1);
            first.setMarginEnd(dp(16));
            ui.settingsFirstColumn.setLayoutParams(first);
            ui.settingsSecondColumn.setLayoutParams(new LinearLayout.LayoutParams(0,
                    ViewGroup.LayoutParams.WRAP_CONTENT, 1));
        }
    }

    private SettingsRowBinding row(LinearLayout parent, int icon, int title) {
        SettingsRowBinding row = SettingsRowBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false);
        parent.addView(row.getRoot());
        row.settingsIcon.setImageResource(icon);
        row.settingsRowTitle.setText(title);
        row.getRoot().setOnClickListener(v -> openSetting(v, title));
        return row;
    }

    private void openSetting(View anchor, int title) {
        if (title == R.string.grid_fee_label) {
            SettingsDialog.show(this, title);
            return;
        }
        options(title).show(anchor);
    }

    private void segments(LinearLayout parent, int title, int[] labels, int selected,
                          IntConsumer choose) {
        SettingsSegmentsBinding row = SettingsSegmentsBinding.inflate(
                LayoutInflater.from(parent.getContext()), parent, true);
        row.segmentTitle.setText(title);
        for (int i = 0; i < labels.length; i++) {
            ((TextView) row.segments.getChildAt(i)).setText(labels[i]);
        }
        row.segments.check(row.segments.getChildAt(selected).getId());
        row.segments.addOnButtonCheckedListener((group, id, checked) -> {
            if (checked) choose.accept(group.indexOfChild(group.findViewById(id)));
        });
    }

    private void switchAction(SettingsRowBinding row, String key, boolean updateWidgets) {
        row.settingsSwitch.setVisibility(View.VISIBLE);
        row.getRoot().setAccessibilityDelegate(new View.AccessibilityDelegate() {
            @Override
            public void onInitializeAccessibilityNodeInfo(View host, AccessibilityNodeInfo info) {
                super.onInitializeAccessibilityNodeInfo(host, info);
                info.setClassName(android.widget.Switch.class.getName());
                info.setCheckable(true);
                info.setChecked(row.settingsSwitch.isChecked());
            }
        });
        row.getRoot().setOnClickListener(v -> {
            prefs.edit().putBoolean(key, !row.settingsSwitch.isChecked()).apply();
            bindValues();
            if (updateWidgets) refreshWidgets();
        });
    }

    private void summary(SettingsRowBinding row, String text) {
        row.settingsSummary.setText(text);
        row.getRoot().setContentDescription(getString(R.string.settings_row_description,
                row.settingsRowTitle.getText(), text));
    }

    private SettingsBackgroundOptionBinding backgroundChoice(LinearLayout parent, boolean atmospheric) {
        SettingsBackgroundOptionBinding option = SettingsBackgroundOptionBinding.inflate(
                getLayoutInflater(), parent, false);
        LinearLayout.LayoutParams params = (LinearLayout.LayoutParams) option.getRoot().getLayoutParams();
        if (atmospheric) params.setMarginEnd(dp(8));
        parent.addView(option.getRoot(), params);
        int label = atmospheric ? R.string.settings_aurora : R.string.settings_paper;
        option.settingsStyleLabel.setText(label);
        option.getRoot().setContentDescription(getString(label));
        if (atmospheric) {
            int[] colors = {getColor(R.color.main_backdrop_blob_blue), getColor(R.color.main_backdrop_blob_lilac),
                    getColor(R.color.main_backdrop_blob_rose)};
            option.settingsPreview.setBackground(new GradientDrawable(GradientDrawable.Orientation.BL_TR, colors));
        } else {
            option.settingsPreview.setBackgroundColor(color(com.google.android.material.R.attr.colorSurfaceContainerHigh));
        }
        option.getRoot().setOnClickListener(v -> {
            AppearancePreferences.setAtmospheric(prefs, atmospheric);
            bindBackground();
        });
        return option;
    }

    private void bindBackground() {
        boolean atmospheric = AppearancePreferences.isAtmospheric(prefs);
        markSelected(aurora, atmospheric);
        markSelected(paper, !atmospheric);
    }

    private void markSelected(SettingsBackgroundOptionBinding option, boolean selected) {
        option.getRoot().setChecked(selected);
        option.getRoot().setStrokeWidth(dp(selected ? 2 : 1));
        option.getRoot().setStrokeColor(color(selected ? androidx.appcompat.R.attr.colorPrimary
                : com.google.android.material.R.attr.colorOutlineVariant));
        option.settingsStyleLabel.setCompoundDrawablesRelativeWithIntrinsicBounds(
                0, 0, selected ? R.drawable.ic_settings_check : 0, 0);
    }

    private RegionConfig.Country market() {
        return RegionConfig.getCountry(PriceRepository.getSelectedCountryCode(this, prefs));
    }

    private void bindValues() {
        if (preview != null) {
            scale.settingsSwitch.setChecked(prefs.getBoolean(MainChartController.KEY_SHOW_Y_AXIS, true));
            summary(scale, getString(R.string.settings_axis_summary));
            preview.render(previewEntries);
            return;
        }
        RegionConfig.Country market = market();
        String code = market.getCode();
        String unit = PriceDisplayUtils.getUnitText(code, prefs);
        bindBackground();
        summary(country, market.getDisplayName());
        area.getRoot().setVisibility(market.hasMultipleAreas() ? View.VISIBLE : View.GONE);
        summary(area, RegionConfig.getAreaLabel(code, PriceRepository.getSelectedArea(prefs, code)));
        vat.settingsSwitch.setChecked(prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true));
        vat.settingsRowTitle.setText(market.getVatLabelPrefix());
        summary(vat, getString(R.string.settings_tax_summary, NumberFormat.getInstance().format(market.getVatPercent())));
        boolean norway = "NO".equals(code);
        support.getRoot().setVisibility(norway ? View.VISIBLE : View.GONE);
        support.settingsSwitch.setChecked(norway && prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false));
        summary(support, getString(R.string.stromstotte_info_message));
        summary(fee, getString(R.string.settings_grid_fee_format, GridFeePreferences.getSavedGridFee(prefs, code), unit));
        units.getRoot().setVisibility(PriceDisplayUtils.supportsDisplayStyleSelection(code) ? View.VISIBLE : View.GONE);
        summary(units, unit);
    }

    private void updateMarket(RegionConfig.Country selected, String areaCode) {
        if (!PriceRepository.changeMarket(this, prefs, selected.getCode(), areaCode)) return;
        bindValues();
        Context app = getApplicationContext();
        new Thread(() -> PriceRepository.refreshCachedPrices(app), "flux-market-refresh").start();
    }

    private Options options(int title) {
        RegionConfig.Country market = market();
        if (title == R.string.country_label) {
            return ChoiceMenu.countries(market, selected -> updateMarket(selected, selected.getAreas().get(0).getCode()));
        }
        if (title == R.string.settings_area) {
            return ChoiceMenu.areas(market, PriceRepository.getSelectedArea(prefs, market.getCode()),
                    selected -> updateMarket(market, selected));
        }
        if (title == R.string.price_display_label) {
            String[] styles = {PriceDisplayUtils.DISPLAY_STYLE_SWISS_RAPPEN, PriceDisplayUtils.DISPLAY_STYLE_SWISS_CENTIMES};
            int selected = styles[1].equals(PriceDisplayUtils.getSwissDisplayStyle(prefs)) ? 1 : 0;
            return new Options(labels(R.string.swiss_price_unit_rappen, R.string.swiss_price_unit_centimes), selected,
                    index -> {
                        prefs.edit().putString(PriceUpdateJobService.KEY_PRICE_DISPLAY_STYLE, styles[index]).apply();
                        bindValues();
                        refreshWidgets();
                    });
        }
        throw new IllegalArgumentException("No menu for setting " + title);
    }

    private Dialog buildDialog(Bundle args) {
        int title = args.getInt("title");
        if (title == R.string.grid_fee_label) {
            String country = args.getString("country", market().getCode());
            return feeDialog(country, args.getString("area", PriceRepository.getSelectedArea(prefs, country)));
        }
        Options choices = options(title);
        return new MaterialAlertDialogBuilder(this)
                .setTitle(title)
                .setSingleChoiceItems(choices.items(), choices.selected(), (dialog, index) -> {
                    dialog.dismiss();
                    choices.save().accept(index);
                })
                .setNegativeButton(android.R.string.cancel, null)
                .create();
    }

    private Dialog feeDialog(String countryCode, String area) {
        MaterialAlertDialogBuilder builder = new MaterialAlertDialogBuilder(this);
        DialogGridFeeBinding form = DialogGridFeeBinding.inflate(LayoutInflater.from(builder.getContext()));
        String unit = PriceDisplayUtils.getUnitText(countryCode, prefs);
        form.feeInput.setSuffixText(unit);
        form.settingsFeeField.setText(GridFeePreferences.preview(prefs, countryCode, area, countryCode.equals(market().getCode())));
        GridFeeEstimate estimate = GridFeeEstimate.find(this, countryCode, area);
        if (estimate != null) {
            String amount = PriceDisplayUtils.formatPrice(estimate.perKwh(), countryCode, prefs);
            form.feeEstimate.setText(getString(R.string.fee_use_estimate, amount, unit));
            form.feeEstimate.setOnClickListener(v -> {
                form.settingsFeeField.setText(amount);
                form.settingsFeeField.setSelection(amount.length());
                form.feeInput.setError(null);
            });
            SpannableStringBuilder citation = new SpannableStringBuilder(estimate.description(this));
            citation.append("  ").append(getString(R.string.fee_view_source), new URLSpan(estimate.source().url),
                    Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
            form.feeSource.setText(citation);
            form.feeSource.setMovementMethod(LinkMovementMethod.getInstance());
        } else {
            form.feeEstimate.setVisibility(View.GONE);
            form.feeSource.setVisibility(View.GONE);
        }
        AlertDialog dialog = builder.setTitle(R.string.grid_fee_label)
                .setView(form.getRoot())
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton(R.string.settings_save, null)
                .create();
        dialog.setOnShowListener(ignore -> {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> {
                String raw = form.settingsFeeField.getText() == null ? "" : form.settingsFeeField.getText().toString().trim();
                if (raw.isEmpty()) raw = "0";
                try {
                    double amount = Double.parseDouble(raw.replace(',', '.'));
                    if (!Double.isFinite(amount) || amount < 0) throw new NumberFormatException();
                } catch (NumberFormatException e) {
                    form.feeInput.setError(getString(R.string.settings_fee_invalid));
                    return;
                }
                prefs.edit().putString(GridFeePreferences.getPreferenceKey(countryCode, area), raw).apply();
                bindValues();
                refreshWidgets();
                dialog.dismiss();
            });
        });
        if (dialog.getWindow() != null) {
            dialog.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN
                    | WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        }
        return dialog;
    }

    private int poolIndex() {
        return indexOf(POOL_MODES, prefs.getInt(MainChartController.KEY_BAR_POOL_MODE, WidgetPreferences.POOL_MODE_AVERAGE), 1);
    }

    private void refreshWidgets() {
        WidgetPresenceUtils.runUpdateAsync(this, WidgetPresenceUtils::updateAllWidgets);
    }

    private int indexOf(int[] values, int selected, int fallback) {
        for (int i = 0; i < values.length; i++) {
            if (values[i] == selected) return i;
        }
        return fallback;
    }

    private String[] labels(int... resIds) {
        String[] labels = new String[resIds.length];
        for (int i = 0; i < resIds.length; i++) labels[i] = getString(resIds[i]);
        return labels;
    }

    private int color(int attribute) {
        return MaterialColors.getColor(this, attribute, "Flux Settings");
    }

    private int dp(float value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    public static class SettingsDialog extends FluxDialogFragment {
        static void show(SettingsActivity activity, int title) {
            Bundle args = new Bundle();
            args.putInt("title", title);
            if (title == R.string.grid_fee_label) {
                String country = activity.market().getCode();
                args.putString("country", country);
                args.putString("area", PriceRepository.getSelectedArea(activity.prefs, country));
            }
            SettingsDialog dialog = new SettingsDialog();
            dialog.setArguments(args);
            dialog.show(activity.getSupportFragmentManager(), "settings_choice");
        }

        @NonNull
        @Override
        public Dialog onCreateDialog(Bundle state) {
            return ((SettingsActivity) requireActivity()).buildDialog(requireArguments());
        }
    }
}
