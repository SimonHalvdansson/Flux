package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.lifecycle.ViewModelProvider;

import com.google.android.material.button.MaterialButton;

import java.time.Instant;
import java.util.List;

/** Lets the user confirm their market before the dashboard starts fetching prices. */
public final class WelcomeActivity extends AppCompatActivity {
    static final String DEBUG_REPLAY = "replay_welcome";
    private static final String DRAFT_COUNTRY = "welcome_country";
    private static final String DRAFT_AREA = "welcome_area";

    private SharedPreferences prefs;
    private RegionConfig.Country country;
    private String area;
    private MarketGlobeView globe;
    private MaterialButton countryMenu;
    private MaterialButton areaMenu;
    private String homeCountry;
    private WelcomePriceModel preview;
    private TextView priceValue;
    private TextView priceBasis;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable tick = this::refreshPreview;

    static boolean isConfirmed(Context context) {
        return PriceRepository.getPreferences(context).getBoolean(PriceRepository.WELCOME_CONFIRMED, false);
    }

    static Intent createIntent(Context context, Intent incoming) {
        Intent welcome = new Intent(context, WelcomeActivity.class)
                .addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        copyDashboardRoute(incoming, welcome);
        return welcome;
    }

    private static void copyDashboardRoute(Intent source, Intent destination) {
        if (PlanWidget.ACTION_SHOW_PLANNER.equals(source.getAction()) || CurrentPriceWidget.ACTION_SHOW_PRICE.equals(source.getAction())) {
            destination.setAction(source.getAction());
        }
        if (source.getBooleanExtra(MainActivity.EXTRA_DISABLE_CHART_ANIMATION, false)) {
            destination.putExtra(MainActivity.EXTRA_DISABLE_CHART_ANIMATION, true);
        }
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (isConfirmed(this) && !(BuildConfig.DEBUG_SETTINGS_ENABLED && getIntent().getBooleanExtra(DEBUG_REPLAY, false))) {
            openDashboard();
            return;
        }
        FluxIconView.fadeSplashInto(this);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        setContentView(R.layout.activity_welcome);
        View root = findViewById(R.id.welcome_root);
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets bars = insets.getInsets(WindowInsetsCompat.Type.systemBars()
                    | WindowInsetsCompat.Type.displayCutout());
            v.setPadding(bars.left, bars.top, bars.right, bars.bottom);
            return insets;
        });

        prefs = PriceRepository.getPreferences(this);
        homeCountry = PriceRepository.getStoredCountryCode(prefs);
        if (RegionConfig.getCountry(homeCountry) == null) homeCountry = PriceRepository.inferDefaultCountryCode(this);
        String code = state == null ? homeCountry : state.getString(DRAFT_COUNTRY);
        country = RegionConfig.getCountry(code);
        if (country == null) country = RegionConfig.getCountry(homeCountry);
        area = state == null ? null : state.getString(DRAFT_AREA);
        if (RegionConfig.getAreaLabel(country.getCode(), area) == null) {
            area = PriceRepository.getSelectedArea(prefs, country.getCode());
        }

        globe = findViewById(R.id.welcome_globe);
        globe.setInteractive(false);
        countryMenu = findViewById(R.id.welcome_country);
        areaMenu = findViewById(R.id.welcome_area);
        priceValue = findViewById(R.id.welcome_price_value);
        priceBasis = findViewById(R.id.welcome_price_basis);
        preview = new ViewModelProvider(this).get(WelcomePriceModel.class);
        countryMenu.setOnClickListener(v -> ChoiceMenu.countries(country, selected -> {
            country = selected;
            area = PriceRepository.getSelectedArea(prefs, country.getCode());
            bindMarket(true);
        }).show(v));
        areaMenu.setOnClickListener(v -> ChoiceMenu.areas(country, area, selected -> {
            area = selected;
            bindMarket(true);
        }).show(v));
        findViewById(R.id.welcome_price_retry).setOnClickListener(v -> refreshPreview());
        findViewById(R.id.welcome_confirm).setOnClickListener(v -> confirm());
        bindMarket(state == null);
        preview.intervals.observe(this, this::showPreview);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        // Reopening the launcher should retain a pending widget destination.
        if (PlanWidget.ACTION_SHOW_PLANNER.equals(intent.getAction()) || CurrentPriceWidget.ACTION_SHOW_PRICE.equals(intent.getAction())) setIntent(intent);
    }

    @Override
    protected void onSaveInstanceState(@NonNull Bundle state) {
        super.onSaveInstanceState(state);
        if (country != null) {
            state.putString(DRAFT_COUNTRY, country.getCode());
            state.putString(DRAFT_AREA, area);
        }
    }

    private void bindMarket(boolean animate) {
        countryMenu.setText(country.getDisplayName());
        areaMenu.setText(RegionConfig.getAreaLabel(country.getCode(), area));
        findViewById(R.id.welcome_area_field).setVisibility(country.hasMultipleAreas() ? View.VISIBLE : View.GONE);
        globe.setSelectedCountry(country.getCode());
        globe.focusMarket(country.getCode(), area, animate);
        preview.select(country.getCode(), area);
    }

    @Override
    protected void onStart() {
        super.onStart();
        if (preview != null) refreshPreview();
    }

    @Override
    protected void onStop() {
        handler.removeCallbacks(tick);
        super.onStop();
    }

    private void refreshPreview() {
        preview.select(country.getCode(), area);
        showPreview(preview.intervals.getValue());
    }

    private void showPreview(List<PriceFetcher.PriceEntry> intervals) {
        handler.removeCallbacks(tick);
        PriceFetcher.PriceEntry entry = CurrentPriceResolver.findCurrentEntry(intervals);
        boolean unavailable = intervals != null && entry == null;
        findViewById(R.id.welcome_price_retry).setVisibility(unavailable ? View.VISIBLE : View.GONE);
        priceBasis.setVisibility(entry == null ? View.GONE : View.VISIBLE);
        if (entry == null) {
            priceValue.setText(unavailable ? R.string.welcome_price_unavailable : R.string.welcome_price_loading);
            if (intervals != null) {
                long now = System.currentTimeMillis();
                intervals.stream().mapToLong(interval -> interval.startTime.toInstant().toEpochMilli())
                        .filter(start -> start > now).min().ifPresent(start -> handler.postDelayed(tick, start - now));
            }
            return;
        }
        String code = country.getCode();
        boolean vat = prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_VAT, true);
        boolean support = "NO".equals(code) && prefs.getBoolean(PriceUpdateJobService.KEY_APPLY_STROMSTOTTE, false);
        String fee = GridFeePreferences.preview(prefs, code, area, code.equals(homeCountry));
        double gridFee = PriceDisplayUtils.parseGridFee(fee, code, prefs);
        double adjusted = PriceDisplayUtils.applyPriceAdjustments(entry.pricePerKwh, code, vat, support, gridFee);
        priceValue.setText(getString(R.string.welcome_price_value,
                PriceDisplayUtils.formatPrice(adjusted, code, prefs), PriceDisplayUtils.getUnitText(code, prefs)));
        int basis = vat ? (gridFee != 0 ? R.string.planner_vat_and_fee : R.string.planner_vat)
                : (gridFee != 0 ? R.string.planner_fee : R.string.planner_before_vat);
        String range = PriceWindowFormatter.range(this, entry.startTime.toInstant(), entry.endTime.toInstant(),
                RegionConfig.getZoneId(code));
        String adjustments = getString(basis);
        if (support) adjustments = getString(R.string.welcome_price_detail, adjustments, getString(R.string.planner_support));
        priceBasis.setText(getString(R.string.welcome_price_detail, range, adjustments));
        handler.postDelayed(tick, Math.max(1, entry.endTime.toInstant().toEpochMilli() - Instant.now().toEpochMilli()));
    }

    private void confirm() {
        if (isFinishing()) return;
        String code = country.getCode();
        if (!code.equals(homeCountry)) GridFeePreferences.getSavedGridFee(prefs, homeCountry);
        preview.confirm(code, area);
        openDashboard();
    }

    private void openDashboard() {
        Intent dashboard = new Intent(this, MainActivity.class);
        copyDashboardRoute(getIntent(), dashboard);
        startActivity(dashboard);
        finish();
    }
}
