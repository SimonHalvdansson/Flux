package io.github.simonhalvdansson.flux;

import android.animation.ValueAnimator;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.transition.ChangeBounds;
import android.transition.TransitionManager;
import android.view.View;
import android.view.animation.PathInterpolator;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.OneShotPreDrawListener;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.lifecycle.ViewModelProvider;

import com.google.android.material.appbar.MaterialToolbar;
import com.google.android.material.button.MaterialButton;
import com.google.android.material.chip.ChipGroup;
import com.google.android.material.color.MaterialColors;

import java.text.NumberFormat;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public class EuropePricesActivity extends AppCompatActivity {
    private static final long QUARTER = AtlasTimeline.QUARTER;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Runnable boundary = this::tick;
    private final Map<String, View> rows = new HashMap<>();
    private final Map<String, AtlasMarket.Quote> quotes = new HashMap<>();
    private final List<RegionConfig.Country> countries = RegionConfig.getCountries();
    private AtlasPriceModel model;
    private ConnectivityManager.NetworkCallback connectivity;
    private MarketGlobeView globe;
    private LinearLayout list;
    private ScrollView scroll;
    private ChipGroup zones;
    private AtlasTimeline timeline;
    private NumberFormat priceFormat;
    private NumberFormat wholeFormat;
    private Typeface marketTypeface;
    private Typeface selectedMarketTypeface;
    private boolean sortByPrice = true;
    private String zoneCountry;
    private long browsedTime;
    private String selected;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        setContentView(R.layout.activity_europe_prices);
        scroll = findViewById(R.id.atlas_scroll);
        MaterialToolbar toolbar = findViewById(R.id.atlas_toolbar);
        toolbar.setNavigationOnClickListener(v -> finish());
        applyMapInsets(toolbar);

        Locale locale = getResources().getConfiguration().getLocales().get(0);
        priceFormat = NumberFormat.getNumberInstance(locale);
        priceFormat.setMinimumFractionDigits(2);
        priceFormat.setMaximumFractionDigits(2);
        wholeFormat = NumberFormat.getIntegerInstance(locale);
        marketTypeface = getResources().getFont(R.font.google_sans_flex_rounded);
        selectedMarketTypeface = Typeface.create(marketTypeface, Typeface.BOLD);
        selected = state == null ? PriceRepository.getSelectedCountryCode(this) : state.getString("country");
        if (RegionConfig.getCountry(selected) == null) selected = countries.get(0).getCode();
        if (state != null) {
            sortByPrice = state.getBoolean("priceOrder", true);
            browsedTime = state.getLong("interval", 0);
        }
        globe = AtlasViewport.bind(findViewById(R.id.atlas_viewport));
        globe.setInteractive(true);
        globe.setSelectedCountry(selected);
        globe.setOnCountrySelectedListener(code -> {
            if (RegionConfig.getCountry(code) == null) {
                globe.setSelectedCountry(selected);
                Toast.makeText(this, R.string.atlas_no_coverage, Toast.LENGTH_SHORT).show();
                return;
            }
            selectCountry(code, false);
        });
        globe.showEurope(state == null);
        int[] colors = new int[5];
        for (int i = 0; i < colors.length; i++) colors[i] = MarketGlobeView.priceColor(i / 4f);
        GradientDrawable ramp = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, colors);
        ramp.setCornerRadius(dp(8));
        findViewById(R.id.atlas_ramp).setBackground(ramp);
        timeline = new AtlasTimeline(findViewById(R.id.atlas_time_controls), target -> {
            browsedTime = target == nowSlot() ? 0 : target;
            render();
        });
        findViewById(R.id.atlas_sort).setOnClickListener(v -> {
            if (ValueAnimator.areAnimatorsEnabled()) {
                ChangeBounds reorder = new ChangeBounds();
                reorder.setDuration(310);
                reorder.setInterpolator(new PathInterpolator(.2f, 0f, 0f, 1f));
                TransitionManager.beginDelayedTransition(list, reorder);
            }
            sortByPrice = !sortByPrice;
            updateSortButton();
            renderList();
        });
        updateSortButton();
        zones = findViewById(R.id.atlas_zones);
        LinearLayout header = findViewById(R.id.atlas_quote_header);
        header.addOnLayoutChangeListener((v, left, top, right, bottom, oldLeft, oldTop, oldRight, oldBottom) -> {
            if (right - left == oldRight - oldLeft) return;
            float fontScale = getResources().getConfiguration().fontScale;
            boolean stack = right - left < dp(240) || (fontScale >= 1.35f && right - left < dp(430));
            header.setOrientation(stack ? LinearLayout.VERTICAL : LinearLayout.HORIZONTAL);
            View title = findViewById(R.id.atlas_country);
            LinearLayout.LayoutParams params = (LinearLayout.LayoutParams) title.getLayoutParams();
            params.width = stack ? LinearLayout.LayoutParams.MATCH_PARENT : 0;
            params.weight = stack ? 0 : 1;
            title.setLayoutParams(params);
        });
        list = findViewById(R.id.atlas_rows);
        for (RegionConfig.Country country : countries) {
            View row = getLayoutInflater().inflate(R.layout.atlas_market_row, list, false);
            ((TextView) row.findViewById(R.id.atlas_name)).setText(country.getDisplayName());
            row.setOnClickListener(v -> selectCountry(country.getCode(), true));
            GradientDrawable dot = new GradientDrawable();
            dot.setShape(GradientDrawable.OVAL);
            row.findViewById(R.id.atlas_swatch).setBackground(dot);
            rows.put(country.getCode(), row);
        }
        model = new ViewModelProvider(this).get(AtlasPriceModel.class);
        model.revisions.observe(this, revision -> render());
        if (state != null) restoreMarketPosition(state);
    }

    private void applyMapInsets(MaterialToolbar toolbar) {
        boolean edgeMap = getResources().getBoolean(R.bool.atlas_edge_map);
        View appBar = findViewById(R.id.atlas_app_bar);
        View fill = findViewById(R.id.atlas_app_bar_fill);
        View body = findViewById(R.id.atlas_body);
        View root = findViewById(R.id.atlas_root);
        int bodyLeft = body.getPaddingLeft();
        int bodyRight = body.getPaddingRight();
        if (edgeMap) {
            getWindow().setStatusBarColor(Color.TRANSPARENT);
            appBar.setBackgroundResource(R.drawable.atlas_toolbar_scrim);
            toolbar.setTitleTextColor(Color.WHITE);
            toolbar.setNavigationIconTint(Color.WHITE);
            WindowCompat.getInsetsController(getWindow(), root).setAppearanceLightStatusBars(false);
            fill.setAlpha(0);
            scroll.setOnScrollChangeListener((v, x, y, oldX, oldY) ->
                    fill.setAlpha(Math.min(1f, Math.max(0f, y / (float) dp(56)))));
        } else {
            fill.setBackgroundColor(MaterialColors.getColor(toolbar,
                    com.google.android.material.R.attr.colorSurface));
        }
        getWindow().setNavigationBarColor(Color.TRANSPARENT);
        getWindow().setNavigationBarContrastEnforced(false);
        ScrollView marketsScroll = findViewById(R.id.atlas_markets_scroll);
        scroll.setClipToPadding(false);
        if (marketsScroll != null) marketsScroll.setClipToPadding(false);
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets bars = insets.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            FrameLayout.LayoutParams titleParams = (FrameLayout.LayoutParams) toolbar.getLayoutParams();
            titleParams.setMargins(bars.left, bars.top, bars.right, 0);
            toolbar.setLayoutParams(titleParams);
            FrameLayout.LayoutParams barParams = (FrameLayout.LayoutParams) appBar.getLayoutParams();
            barParams.height = bars.top + titleParams.height;
            appBar.setLayoutParams(barParams);
            body.setPadding(bodyLeft + bars.left, edgeMap ? 0 : barParams.height, bodyRight + bars.right, 0);
            // Both panes draw behind the navigation bar. Their last items still scroll clear of it.
            scroll.setPadding(0, 0, 0, bars.bottom);
            if (marketsScroll != null) marketsScroll.setPadding(0, 0, 0, bars.bottom);
            if (edgeMap) {
                View viewport = findViewById(R.id.atlas_viewport);
                globe.setToolbarInset(barParams.height);
                int maxHeight = Math.round(getResources().getDisplayMetrics().heightPixels * 0.57f);
                LinearLayout.LayoutParams params = (LinearLayout.LayoutParams) viewport.getLayoutParams();
                params.height = Math.min(getResources().getDimensionPixelSize(R.dimen.atlas_height) + bars.top, maxHeight);
                viewport.setLayoutParams(params);
            }
            return insets;
        });
    }

    @Override
    protected void onStart() {
        super.onStart();
        connectivity = new ConnectivityManager.NetworkCallback() {
            private boolean reachable;

            @Override public void onCapabilitiesChanged(Network network, NetworkCapabilities capabilities) {
                connection(capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED));
            }

            @Override public void onLost(Network network) {
                connection(false);
            }

            private void connection(boolean online) {
                if (connectivity != this || reachable == online) return;
                reachable = online;
                model.connectionChanged(online);
            }
        };
        getSystemService(ConnectivityManager.class).registerDefaultNetworkCallback(connectivity, handler);
        tick();
    }

    @Override
    protected void onStop() {
        getSystemService(ConnectivityManager.class).unregisterNetworkCallback(connectivity);
        connectivity = null;
        handler.removeCallbacks(boundary);
        super.onStop();
    }

    private void tick() {
        model.refresh();
        render();
        long quarterMs = QUARTER * 1000;
        handler.postDelayed(boundary, quarterMs - System.currentTimeMillis() % quarterMs + 100);
    }

    @Override
    protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        state.putString("country", selected);
        state.putLong("interval", browsedTime);
        state.putBoolean("priceOrder", sortByPrice);
        ScrollView pane = marketPane();
        if (pane.getScrollY() == 0) return;
        int top = readingTop(pane);
        int[] location = new int[2];
        for (Map.Entry<String, View> item : rows.entrySet()) {
            View row = item.getValue();
            row.getLocationInWindow(location);
            int hidden = top - location[1];
            if (hidden >= 0 && hidden < row.getHeight()) {
                state.putString("firstMarket", item.getKey());
                state.putFloat("hiddenMarketFraction", (float) hidden / row.getHeight());
                state.putBoolean("separateMarketsPane", pane != scroll);
                break;
            }
        }
    }

    private ScrollView marketPane() {
        ScrollView separate = findViewById(R.id.atlas_markets_scroll);
        return separate == null ? scroll : separate;
    }

    private int readingTop(ScrollView pane) {
        int[] location = new int[2];
        pane.getLocationInWindow(location);
        int paneTop = location[1];
        View toolbar = findViewById(R.id.atlas_app_bar);
        toolbar.getLocationInWindow(location);
        return Math.max(paneTop, location[1] + toolbar.getHeight());
    }

    private void restoreMarketPosition(Bundle state) {
        View row = rows.get(state.getString("firstMarket"));
        if (row == null) return;
        // Native scroll offsets belong to the old pane. The market and its visible fraction
        // still identify the reading position when a fold moves the list into another pane.
        OneShotPreDrawListener.add(list, () -> {
            ScrollView pane = marketPane();
            if (pane != scroll && !state.getBoolean("separateMarketsPane")) scroll.scrollTo(0, 0);
            int[] location = new int[2];
            row.getLocationInWindow(location);
            int hidden = Math.round(state.getFloat("hiddenMarketFraction") * row.getHeight());
            pane.scrollBy(0, location[1] + hidden - readingTop(pane));
        });
    }

    private long nowSlot() {
        return Math.floorDiv(Instant.now().getEpochSecond(), QUARTER) * QUARTER;
    }

    private void selectCountry(String code, boolean fly) {
        selected = code;
        globe.setSelectedCountry(code);
        if (fly) {
            globe.focusCountry(code, true);
            scroll.smoothScrollTo(0, 0);
        }
        renderSelection();
        renderList();
    }

    private void render() {
        long slot = browsedTime == 0 ? nowSlot() : browsedTime;
        long earliest = Long.MAX_VALUE;
        long latest = Long.MIN_VALUE;
        double low = Double.POSITIVE_INFINITY;
        double high = Double.NEGATIVE_INFINITY;
        int reporting = 0;
        quotes.clear();
        for (Map.Entry<String, AtlasMarket> item : model.markets.entrySet()) {
            AtlasMarket market = item.getValue();
            earliest = Math.min(earliest, market.first);
            latest = Math.max(latest, market.end);
            AtlasMarket.Quote quote = market.at(slot);
            quotes.put(item.getKey(), quote);
            if (quote.published > 0) {
                low = Math.min(low, quote.mean);
                high = Math.max(high, quote.mean);
                reporting++;
            }
        }
        Map<String, Integer> colors = new HashMap<>();
        Map<String, String> labels = new HashMap<>();
        for (Map.Entry<String, AtlasMarket.Quote> item : quotes.entrySet()) {
            double mean = item.getValue().mean;
            if (!Double.isFinite(mean)) continue;
            float fraction = high > low ? (float) ((mean - low) / (high - low)) : 0.5f;
            colors.put(item.getKey(), MarketGlobeView.priceColor(fraction));
            labels.put(item.getKey(), mapPrice(mean));
        }
        globe.setCountryColors(colors);
        globe.setCountryLabels(labels);
        for (Map.Entry<String, View> item : rows.entrySet()) {
            View swatch = item.getValue().findViewById(R.id.atlas_swatch);
            ((GradientDrawable) swatch.getBackground()).setColor(colors.getOrDefault(item.getKey(), 0xff68738f));
        }
        text(R.id.atlas_low, reporting == 0 ? "—" : mapPrice(low));
        text(R.id.atlas_high, reporting == 0 ? "—" : getString(R.string.atlas_legend_high, mapPrice(high)));
        timeline.bind(slot, browsedTime == 0, earliest, latest);
        text(R.id.atlas_count, getString(R.string.atlas_count_unit,
                getString(R.string.atlas_coverage, reporting, countries.size())));
        findViewById(R.id.atlas_progress).setVisibility(model.loading() ? View.VISIBLE : View.GONE);
        findViewById(R.id.atlas_status).setVisibility(model.failed > 0 ? View.VISIBLE : View.GONE);
        renderSelection();
        renderList();
    }

    private void renderSelection() {
        RegionConfig.Country country = RegionConfig.getCountry(selected);
        AtlasMarket.Quote quote = quotes.get(selected);
        List<RegionConfig.Area> areas = country.getAreas();
        boolean available = quote != null && quote.published > 0;
        text(R.id.atlas_country, country.getDisplayName());
        text(R.id.atlas_price, available ? priceFormat.format(quote.mean) : "—");
        findViewById(R.id.atlas_price_unit).setVisibility(available ? View.VISIBLE : View.GONE);
        String basis;
        if (!available) {
            basis = getString(quote == null && model.loading() ? R.string.atlas_loading : R.string.atlas_missing);
        } else if (areas.size() == 1) {
            basis = getString(R.string.atlas_single);
        } else if (quote.published == areas.size()) {
            basis = getString(R.string.atlas_zone_mean, quote.published);
        } else {
            basis = getString(R.string.atlas_partial, quote.published, areas.size());
        }
        text(R.id.atlas_basis, basis);
        if (!selected.equals(zoneCountry)) {
            zones.removeAllViews();
            zoneCountry = selected;
        }
        zones.setVisibility(available && areas.size() > 1 ? View.VISIBLE : View.GONE);
        if (!available || areas.size() == 1) return;
        for (int i = 0; i < areas.size(); i++) {
            RegionConfig.Area area = areas.get(i);
            String price = Double.isFinite(quote.zones[i]) ? priceFormat.format(quote.zones[i]) : "—";
            if (i == zones.getChildCount()) {
                TextView chip = new TextView(this);
                chip.setTooltipText(area.getLabel());
                chip.setTextSize(13);
                chip.setTextColor(MaterialColors.getColor(zones, com.google.android.material.R.attr.colorOnSurface));
                GradientDrawable pill = new GradientDrawable();
                pill.setColor(MaterialColors.getColor(zones, com.google.android.material.R.attr.colorSurfaceContainerHighest));
                pill.setCornerRadius(dp(9));
                chip.setBackground(pill);
                chip.setPadding(dp(9), dp(5), dp(9), dp(5));
                zones.addView(chip);
            }
            setText((TextView) zones.getChildAt(i), getString(R.string.atlas_zone_price, area.getCode(), price));
        }
    }

    private String mapPrice(double value) {
        if (Math.abs(value) < 0.005) return wholeFormat.format(0);
        return Math.abs(value) < 1 ? priceFormat.format(value) : wholeFormat.format(value);
    }

    private void updateSortButton() {
        MaterialButton sort = findViewById(R.id.atlas_sort);
        sort.setIconResource(sortByPrice ? R.drawable.ic_sort_price : R.drawable.ic_sort_name);
        sort.setTooltipText(getString(sortByPrice ? R.string.atlas_sort_to_name : R.string.atlas_sort_to_price));
        sort.setText(sortByPrice ? R.string.atlas_sort_price : R.string.atlas_sort_name);
        sort.setContentDescription(getString(R.string.atlas_sort_label) + ", " + sort.getText());
    }

    private void renderList() {
        List<RegionConfig.Country> order = new ArrayList<>(countries);
        if (sortByPrice) {
            order.sort(Comparator.comparingDouble(country -> {
                AtlasMarket.Quote quote = quotes.get(country.getCode());
                return quote != null && quote.published > 0 ? quote.mean : Double.POSITIVE_INFINITY;
            }));
        }
        for (int i = 0; i < order.size(); i++) {
            RegionConfig.Country country = order.get(i);
            String code = country.getCode();
            View row = rows.get(code);
            if (list.indexOfChild(row) != i) {
                list.removeView(row);
                list.addView(row, i);
            }
            AtlasMarket.Quote quote = quotes.get(code);
            boolean available = quote != null && quote.published > 0;
            String value = available ? priceFormat.format(quote.mean) : "—";
            TextView price = row.findViewById(R.id.atlas_quote);
            if (value.contentEquals(price.getText()) && row.isSelected() == code.equals(selected)) continue;
            price.setText(value);
            ((TextView) row.findViewById(R.id.atlas_name)).setTypeface(
                    code.equals(selected) ? selectedMarketTypeface : marketTypeface);
            row.setSelected(code.equals(selected));
            row.setContentDescription(available ? getString(R.string.atlas_accessible_row, country.getDisplayName(), value)
                    : country.getDisplayName() + ", " + getString(R.string.atlas_missing));
        }
    }

    private void text(int id, String text) {
        setText(findViewById(id), text);
    }

    private static void setText(TextView label, String text) {
        if (!text.contentEquals(label.getText())) label.setText(text);
    }

    private int dp(int dp) {
        return Math.round(dp * getResources().getDisplayMetrics().density);
    }
}
