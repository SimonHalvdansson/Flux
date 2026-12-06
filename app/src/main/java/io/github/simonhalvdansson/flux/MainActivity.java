package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;
import android.net.ConnectivityManager;
import android.net.NetworkCapabilities;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.TextUtils;
import android.view.View;
import android.view.MotionEvent;
import android.widget.ScrollView;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.content.res.AppCompatResources;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.insets.GradientProtection;
import androidx.core.view.insets.ProtectionLayout;
import androidx.fragment.app.Fragment;

import com.google.android.material.button.MaterialButton;
import com.google.android.material.color.MaterialColors;
import com.google.android.material.progressindicator.CircularProgressIndicator;

import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.util.Collections;
import java.util.List;

public class MainActivity extends AppCompatActivity {
    public static final String EXTRA_DISABLE_CHART_ANIMATION =
            "io.github.simonhalvdansson.flux.extra.DISABLE_CHART_ANIMATION";
    private static final String STATE_PRICE_EXPANDED = "price_expanded";

    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable render = this::renderDashboard;
    private final Runnable intervalRefresh = this::onIntervalBoundary;
    private final SharedPreferences.OnSharedPreferenceChangeListener changes = this::onPreferenceChanged;
    private SharedPreferences prefs;
    private MainChartController chart;
    private PricePlannerController planner;
    private AverageDetailsController details;
    private View[] dayCards;
    private TextView market;
    private TextView zone;
    private TextView price;
    private TextView unit;
    private TextView interval;
    private CurrentPriceCard priceCard;
    private MaterialButton retry;
    private CircularProgressIndicator progress;
    private record MarketLocation(String country, String area) {}
    private MarketLocation refreshing;
    private boolean started;
    private List<PriceFetcher.PriceEntry> entries;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (!WelcomeActivity.isConfirmed(this)) {
            GlobeAtlas.load(this);
            startActivity(WelcomeActivity.createIntent(this, getIntent()));
            finish();
            return;
        }
        FluxIconView.fadeSplashInto(this);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        setContentView(R.layout.activity_main);
        prefs = PriceRepository.getPreferences(this);
        market = findViewById(R.id.dashboard_market);
        zone = findViewById(R.id.dashboard_zone);
        Drawable caret = AppCompatResources.getDrawable(this, R.drawable.ic_dashboard_next).mutate();
        int caretSize = Math.round(market.getTextSize() * .9f);
        caret.setBounds(0, 0, caretSize, caretSize);
        caret.setTint(zone.getCurrentTextColor());
        zone.setCompoundDrawablesRelative(caret, null, null, null);
        market.setOnClickListener(v -> ChoiceMenu.countries(selectedCountry(), country ->
                updateMarket(country, country.getAreas().get(0).getCode())).show(v));
        zone.setOnClickListener(v -> {
            RegionConfig.Country country = selectedCountry();
            ChoiceMenu.areas(country, PriceRepository.getSelectedArea(prefs, country.getCode()),
                    area -> updateMarket(country, area)).show(v);
        });
        price = findViewById(R.id.current_price_value);
        unit = findViewById(R.id.current_price_unit);
        interval = findViewById(R.id.current_price_label);
        Fragment oldPriceDialog = getSupportFragmentManager().findFragmentByTag("price");
        boolean expanded = oldPriceDialog != null || state != null && state.getBoolean(STATE_PRICE_EXPANDED);
        if (oldPriceDialog != null) getSupportFragmentManager().beginTransaction().remove(oldPriceDialog).commit();
        priceCard = new CurrentPriceCard(findViewById(R.id.current_price_info_trigger),
                findViewById(R.id.current_price_breakdown), expanded);
        retry = findViewById(R.id.price_error_retry_button);
        progress = findViewById(R.id.price_error_progress);
        dayCards = new View[]{findViewById(R.id.yesterday_average_card),
                findViewById(R.id.today_average_card), findViewById(R.id.tomorrow_average_card)};

        boolean animate = state == null && !getIntent().getBooleanExtra(EXTRA_DISABLE_CHART_ANIMATION, false);
        chart = new MainChartController(this, prefs, animate, this::renderChart);
        chart.setup();
        planner = new PricePlannerController(findViewById(R.id.price_planner), prefs);
        details = new AverageDetailsController(this, findViewById(R.id.activity_root), prefs,
                dayCards[0], dayCards[1], dayCards[2], state);
        details.setupCardDialogs();
        getOnBackPressedDispatcher().addCallback(this, details.getBackCallback());
        findViewById(R.id.dashboard_settings).setOnClickListener(v ->
                startActivity(new Intent(this, SettingsActivity.class)));
        findViewById(R.id.dashboard_europe).setOnClickListener(v ->
                startActivity(new Intent(this, EuropePricesActivity.class)));
        if (state == null) findViewById(R.id.app_icon_button).post(() ->
                ((FluxIconView) findViewById(R.id.app_icon_button)).play());
        retry.setOnClickListener(v -> refreshPrices());
        applyInsets();
        PriceUpdateScheduler.schedulePriceUpdateJob(this);
        if (state == null || prefs.getString(PriceRepository.KEY_JSON_DATA, null) == null) {
            refreshPrices();
        }
        if (state == null) handleWidgetIntent(getIntent());
    }

    @Override
    protected void onStart() {
        super.onStart();
        if (chart == null) return;
        started = true;
        entries = null;
        prefs.registerOnSharedPreferenceChangeListener(changes);
        applyAppearance();
        renderDashboard();
        if (CurrentPriceResolver.findCurrentEntry(entries) == null) refreshPrices();
        scheduleBoundary();
    }

    @Override public boolean dispatchTouchEvent(MotionEvent event) {
        if (chart != null) chart.dismissTooltipOnOutsideTouch(event);
        return super.dispatchTouchEvent(event);
    }

    @Override
    protected void onStop() {
        if (chart == null) {
            super.onStop();
            return;
        }
        started = false;
        prefs.unregisterOnSharedPreferenceChangeListener(changes);
        handler.removeCallbacks(render);
        handler.removeCallbacks(intervalRefresh);
        chart.onStop();
        super.onStop();
    }

    @Override
    protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        if (details != null) details.onSaveInstanceState(state);
        if (priceCard != null) state.putBoolean(STATE_PRICE_EXPANDED, priceCard.isExpanded());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handleWidgetIntent(intent);
    }

    private void handleWidgetIntent(Intent intent) {
        ScrollView scroll = findViewById(R.id.main_container);
        if (CurrentPriceWidget.ACTION_SHOW_PRICE.equals(intent.getAction())) {
            scroll.post(() -> scroll.smoothScrollTo(0, 0));
            return;
        }
        if (!PlanWidget.ACTION_SHOW_PLANNER.equals(intent.getAction())) return;
        View card = findViewById(R.id.price_planner);
        scroll.post(() -> {
            Rect bounds = new Rect();
            card.getDrawingRect(bounds);
            scroll.offsetDescendantRectToMyCoords(card, bounds);
            scroll.smoothScrollTo(0, Math.max(0, bounds.top - scroll.getPaddingTop()));
        });
    }

    private void applyInsets() {
        ScrollView scroll = findViewById(R.id.main_container);
        ViewCompat.setOnApplyWindowInsetsListener(scroll, (view, windowInsets) -> {
            Insets bars = windowInsets.getInsets(WindowInsetsCompat.Type.systemBars()
                    | WindowInsetsCompat.Type.displayCutout());
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom);
            return windowInsets;
        });
        ViewCompat.requestApplyInsets(scroll);
    }

    private void applyAppearance() {
        boolean atmospheric = AppearancePreferences.isAtmospheric(prefs);
        findViewById(R.id.dashboard_backdrop).setVisibility(atmospheric ? View.VISIBLE : View.GONE);
        ProtectionLayout root = findViewById(R.id.activity_root);
        boolean dark = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;
        int color = atmospheric ? getColor(R.color.main_backdrop_base_top) :
                MaterialColors.getColor(root, dark ? com.google.android.material.R.attr.colorSurface
                        : com.google.android.material.R.attr.colorSurfaceContainerHigh);
        root.setBackgroundColor(color);
        root.setProtections(Collections.singletonList(new GradientProtection(WindowInsetsCompat.Side.TOP, color)));
    }

    private void onPreferenceChanged(SharedPreferences preferences, String key) {
        if (chart.consumePreferenceChange(key)) return;
        if (key == null || AppearancePreferences.KEY_ATMOSPHERIC.equals(key)) applyAppearance();
        boolean pricesChanged = key == null || PriceRepository.KEY_JSON_DATA.equals(key)
                || PriceUpdateJobService.KEY_SELECTED_COUNTRY.equals(key)
                || PriceUpdateJobService.KEY_SELECTED_AREA.equals(key)
                || PriceUpdateJobService.KEY_APPLY_VAT.equals(key)
                || PriceUpdateJobService.KEY_APPLY_STROMSTOTTE.equals(key)
                || PriceUpdateJobService.KEY_PRICE_DISPLAY_STYLE.equals(key)
                || GridFeePreferences.KEY_GRID_FEE.equals(key)
                || key.startsWith(GridFeePreferences.KEY_GRID_FEE_PREFIX);
        if (pricesChanged) entries = null;
        if (pricesChanged || PriceUpdateJobService.KEY_API_ERROR.equals(key)
                || MainChartController.isRenderPreferenceKey(key)) {
            handler.removeCallbacks(render);
            handler.post(render);
        }
    }

    private void onIntervalBoundary() {
        renderDashboard();
        if (CurrentPriceResolver.findCurrentEntry(entries) == null) refreshPrices();
        scheduleBoundary();
    }

    private void scheduleBoundary() {
        long quarterMs = Duration.ofMinutes(15).toMillis();
        handler.postDelayed(intervalRefresh, quarterMs - System.currentTimeMillis() % quarterMs + 250);
    }

    private void refreshPrices() {
        String country = PriceRepository.getSelectedCountryCode(this, prefs);
        MarketLocation request = new MarketLocation(country, PriceRepository.getSelectedArea(prefs, country));
        if (request.equals(refreshing)) return;
        refreshing = request;
        Context app = getApplicationContext();
        retry.setEnabled(false);
        progress.setVisibility(View.VISIBLE);
        new Thread(() -> {
            try {
                PriceRepository.refreshCachedPrices(app);
            } finally {
                handler.post(() -> {
                    if (request != refreshing) return;
                    refreshing = null;
                    if (started) {
                        handler.removeCallbacks(render);
                        handler.post(render);
                    }
                });
            }
        }, "Flux price refresh").start();
    }

    private RegionConfig.Country selectedCountry() {
        return RegionConfig.getCountry(PriceRepository.getSelectedCountryCode(this, prefs));
    }

    private void updateMarket(RegionConfig.Country country, String area) {
        if (PriceRepository.changeMarket(this, prefs, country.getCode(), area)) refreshPrices();
    }

    private void bindMarketName(RegionConfig.Country region, String area) {
        bindTitleChoice(market, R.string.country_label, region.getDisplayName());
        zone.setVisibility(region.hasMultipleAreas() ? View.VISIBLE : View.GONE);
        if (region.hasMultipleAreas()) bindTitleChoice(zone, R.string.settings_area, area);
    }

    private void bindTitleChoice(TextView choice, int label, String value) {
        if (TextUtils.equals(choice.getText(), value)) return;
        choice.setText(value);
        choice.setContentDescription(getString(R.string.settings_row_description, getString(label), value));
    }

    private void renderDashboard() {
        if (!started) return;
        String country = PriceRepository.getSelectedCountryCode(this, prefs);
        if (entries == null) entries = CurrentPriceResolver.getAdjustedEntries(this, prefs);
        List<PriceFetcher.PriceEntry> prices = entries;
        RegionConfig.Country region = RegionConfig.getCountry(country);
        String area = PriceRepository.getSelectedArea(prefs, country);
        bindMarketName(region, area);

        String unitText = PriceDisplayUtils.getUnitText(country, prefs);
        PriceFetcher.PriceEntry current = CurrentPriceResolver.findCurrentEntry(prices);
        unit.setText(current == null ? "" : unitText);
        Instant now = Instant.now();
        boolean hasUpcoming = !prices.isEmpty() && prices.get(prices.size() - 1).endTime.toInstant().isAfter(now);
        boolean hasError = prefs.getBoolean(PriceUpdateJobService.KEY_API_ERROR, false);
        if (current == null) {
            price.setText(R.string.current_price_placeholder);
            interval.setText(!hasError && prices.isEmpty() && refreshing != null
                    ? R.string.dashboard_loading : R.string.dashboard_no_interval);
            priceCard.bind(null, country, unitText, null);
        } else {
            price.setText(PriceDisplayUtils.formatPrice(current.pricePerKwh, country, prefs));
            ZoneId zone = region.getZoneId();
            String times = PriceWindowFormatter.range(this, current.startTime.toInstant(), current.endTime.toInstant(), zone);
            interval.setText(times);
            priceCard.bind(current, country, unitText, times);
        }
        findViewById(R.id.bar_chart_section).setVisibility(hasUpcoming ? View.VISIBLE : View.GONE);
        ((TextView) findViewById(R.id.curve_unit)).setText(unitText);
        if (hasUpcoming) renderChart();
        boolean showError = current == null && (hasError || (!hasUpcoming && refreshing == null));
        findViewById(R.id.price_error_state).setVisibility(showError ? View.VISIBLE : View.GONE);
        if (showError) bindError();
        planner.render(prices, country);
        findViewById(R.id.dashboard_daily).setVisibility(prices.isEmpty() ? View.GONE : View.VISIBLE);
        if (!prices.isEmpty()) {
            List<AveragePriceSummaryResolver.DaySummary> days =
                    AveragePriceSummaryResolver.resolveSurroundingDays(prices, country);
            for (int i = 0; i < days.size(); i++) bindDay(dayCards[i], days.get(i), unitText);
            details.restorePendingDialogIfPossible();
        }
    }

    private void renderChart() {
        if (started && entries != null && !entries.isEmpty()) chart.render(entries);
    }

    private void bindDay(View card, AveragePriceSummaryResolver.DaySummary day, String unitText) {
        boolean complete = day.complete;
        ((TextView) card.findViewById(R.id.day_date)).setText(String.valueOf(day.date.getDayOfMonth()));
        ((TextView) card.findViewById(R.id.day_label)).setText(day.titleResId);
        TextView range = card.findViewById(R.id.day_extrema);
        range.setVisibility(complete ? View.VISIBLE : View.GONE);
        if (complete) {
            String low = PriceDisplayUtils.formatPrice(day.summary.minPrice(), day.countryCode, prefs);
            String high = PriceDisplayUtils.formatPrice(day.summary.maxPrice(), day.countryCode, prefs);
            range.setText(getString(R.string.dashboard_day_range, low, high));
            range.setContentDescription(getString(R.string.dashboard_spoken_range, low, high, unitText));
        }
        TextView value = card.findViewById(R.id.day_price);
        value.setText(complete ? getString(R.string.dashboard_day_price,
                PriceDisplayUtils.formatPrice(day.summary.average(), day.countryCode, prefs), unitText)
                : getString(day.summary.hasData() ? R.string.dashboard_partial_data
                        : day.titleResId == R.string.average_tomorrow_label
                                ? R.string.dashboard_pending : R.string.average_unavailable_short));
        card.setClickable(complete);
        card.setFocusable(complete);
        card.setEnabled(complete);
        card.findViewById(R.id.day_chevron).setVisibility(complete ? View.VISIBLE : View.INVISIBLE);
    }

    private void bindError() {
        ConnectivityManager manager = getSystemService(ConnectivityManager.class);
        NetworkCapabilities caps = manager == null ? null : manager.getNetworkCapabilities(manager.getActiveNetwork());
        boolean online = caps != null && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);
        ((TextView) findViewById(R.id.price_error_title)).setText(online
                ? R.string.price_error_service_title : R.string.price_error_offline_title);
        ((TextView) findViewById(R.id.price_error_message)).setText(online
                ? R.string.price_error_service_message : R.string.price_error_offline_message);
        retry.setEnabled(refreshing == null);
        retry.setText(refreshing != null ? R.string.price_error_retrying : R.string.price_error_retry);
        progress.setVisibility(refreshing != null ? View.VISIBLE : View.GONE);
    }
}
