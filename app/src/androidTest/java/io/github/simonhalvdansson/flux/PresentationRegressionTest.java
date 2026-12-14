package io.github.simonhalvdansson.flux;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.RootMatchers.isPlatformPopup;
import static androidx.test.espresso.matcher.ViewMatchers.isChecked;
import static androidx.test.espresso.matcher.ViewMatchers.withText;

import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.AnimatedVectorDrawable;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.InputDevice;
import android.view.MotionEvent;
import android.view.ContextThemeWrapper;
import android.view.View;
import android.view.ViewTreeObserver;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ScrollView;
import android.widget.TextView;

import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import com.google.android.material.card.MaterialCardView;
import com.google.android.material.color.MaterialColors;
import com.google.android.material.slider.Slider;

import org.junit.Test;
import org.junit.runner.RunWith;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

@RunWith(AndroidJUnit4.class)
public final class PresentationRegressionTest {
    @Test public void reversingPriceDisclosurePreservesRowHeightAndBottomInset() throws Exception {
        org.junit.Assume.assumeTrue(android.animation.ValueAnimator.areAnimatorsEnabled());
        try (ActivityScenario<SettingsActivity> scenario = openPage("about")) {
            scenario.onActivity(screen -> {
                screen.setContentView(R.layout.activity_main);
                View header = screen.findViewById(R.id.current_price_info_trigger);
                LinearLayout panel = screen.findViewById(R.id.current_price_breakdown);
                CurrentPriceCard card = new CurrentPriceCard(header, panel, false);
                card.bind(new PriceFetcher.PriceEntry(), "NO", "kr/kWh", "10–11");
            });
            InstrumentationRegistry.getInstrumentation().waitForIdleSync();
            CountDownLatch collapsed = new CountDownLatch(1);
            AtomicBoolean preservedRows = new AtomicBoolean(true);
            scenario.onActivity(screen -> {
                View header = screen.findViewById(R.id.current_price_info_trigger);
                View reveal = screen.findViewById(R.id.current_price_reveal);
                LinearLayout rows = screen.findViewById(R.id.current_price_breakdown);
                int height = rows.getHeight();
                assertTrue(height > rows.getPaddingBottom());
                reveal.getViewTreeObserver().addOnPreDrawListener(new ViewTreeObserver.OnPreDrawListener() {
                    boolean reversed;
                    @Override public boolean onPreDraw() {
                        View last = rows.getChildAt(rows.getChildCount() - 1);
                        if (rows.getHeight() != height || height - last.getBottom() != rows.getPaddingBottom()) {
                            preservedRows.set(false);
                        }
                        if (!reversed && reveal.getHeight() > 0 && reveal.getHeight() < height) {
                            reversed = true;
                            header.post(header::performClick);
                        } else if (reversed && reveal.getHeight() == 0 && reveal.getMeasuredHeight() == 0) {
                            reveal.getViewTreeObserver().removeOnPreDrawListener(this);
                            collapsed.countDown();
                        }
                        return true;
                    }
                });
                header.performClick();
            });
            assertTrue("A partial reveal should reverse and settle closed", collapsed.await(5, TimeUnit.SECONDS));
            assertTrue("The detail rows and their bottom padding should keep their full height", preservedRows.get());
        }
    }

    @Test public void chartSettingsRenderWithOrWithoutCachedPrices() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("chart")) {
            scenario.onActivity(screen -> {
                assertEquals(View.VISIBLE, screen.findViewById(R.id.price_data_content).getVisibility());
                View options = screen.findViewById(R.id.chart_options_card);
                int surface = MaterialColors.getColor(options, R.attr.fluxSettingsCardColor);
                assertEquals(surface, ((GradientDrawable) options.getBackground()).getColor().getDefaultColor());
                assertEquals(surface, ((MaterialCardView) screen.findViewById(R.id.bar_chart_section))
                        .getCardBackgroundColor().getDefaultColor());
                assertTrue(surface != MaterialColors.getColor(options, R.attr.fluxSettingsPageColor));
                assertTrue(((TextView) screen.findViewById(R.id.curve_unit)).length() > 0);
            });
        }
    }

    @Test public void aboutIconUsesTheAnimatedLauncherForeground() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("about")) {
            scenario.onActivity(screen -> {
                assertEquals("About", screen.getTitle().toString());
                FluxIconView icon = screen.findViewById(R.id.about_icon);
                org.junit.Assert.assertNull(icon.getBackground());
                AdaptiveIconDrawable artwork = (AdaptiveIconDrawable) icon.getDrawable();
                assertTrue(artwork.getForeground() instanceof AnimatedVectorDrawable);
                assertTrue(icon.performClick());
            });
        }
    }

    @Test public void launchArtworkContainsTheAuroraAndTheCompletedPinkMark() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("about")) {
            scenario.onActivity(screen -> {
                android.util.TypedValue iconRes = new android.util.TypedValue();
                assertTrue(screen.getTheme().resolveAttribute(android.R.attr.windowSplashScreenAnimatedIcon, iconRes, true));
                AnimatedVectorDrawable art = (AnimatedVectorDrawable) screen.getDrawable(iconRes.resourceId);
                Bitmap bitmap = Bitmap.createBitmap(240, 240, Bitmap.Config.ARGB_8888);
                art.setBounds(0, 0, 240, 240);
                art.draw(new Canvas(bitmap));
                int blue = bitmap.getPixel(80, 163);
                int rose = bitmap.getPixel(165, 98);
                assertTrue(Color.blue(blue) - Color.red(blue) > 35);
                assertTrue(Color.red(rose) - Color.green(rose) > 12);
                assertEquals(0xffe5788d, bitmap.getPixel(120, 119));
            });
        }
    }

    @Test public void launchBuildsUpTheInkBeforeItReachesTheLauncherShape() {
        float scale = android.animation.ValueAnimator.getDurationScale();
        org.junit.Assume.assumeTrue(scale > 0 && scale <= 2);
        var runner = InstrumentationRegistry.getInstrumentation();
        Context context = new ContextThemeWrapper(runner.getTargetContext(), R.style.Theme_Flux);
        AnimatedVectorDrawable art = (AnimatedVectorDrawable) context.getDrawable(R.drawable.flux_splash_motion);
        Bitmap frame = Bitmap.createBitmap(192, 192, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(frame);
        int[] pixels = new int[192 * 192];
        int[] coverage = new int[1];
        Runnable draw = () -> {
            frame.eraseColor(Color.TRANSPARENT);
            art.draw(canvas);
            frame.getPixels(pixels, 0, 192, 0, 0, 192, 192);
            int count = 0;
            for (int pixel : pixels) if (pixel == 0xffe5788d) count++;
            coverage[0] = count;
        };
        runner.runOnMainSync(() -> { art.setBounds(0, 0, 192, 192); draw.run(); });
        int complete = coverage[0];
        assertTrue(complete > 100);
        runner.runOnMainSync(() -> { art.start(); draw.run(); });
        boolean sparse = false, partial = false;
        long until = android.os.SystemClock.uptimeMillis() + Math.round(800 * scale) + 100;
        while (android.os.SystemClock.uptimeMillis() < until) {
            runner.runOnMainSync(draw);
            sparse |= coverage[0] < complete * .12f;
            partial |= coverage[0] > complete * .18f && coverage[0] < complete * .85f;
            android.os.SystemClock.sleep(12);
        }
        assertTrue("The mark should start with very little ink", sparse);
        assertTrue("The pen should draw an intermediate shape", partial);
        assertTrue(coverage[0] >= complete * .96f);
    }

    @Test public void marketsUseFullWidthRowsAndScrollUnderNavigation() {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        try (ActivityScenario<EuropePricesActivity> scenario = ActivityScenario.launch(
                new Intent(context, EuropePricesActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))) {
            InstrumentationRegistry.getInstrumentation().waitForIdleSync();
            scenario.onActivity(screen -> {
                View root = screen.findViewById(R.id.atlas_root);
                LinearLayout rows = screen.findViewById(R.id.atlas_rows);
                View row = rows.getChildAt(0);
                View card = (View) rows.getParent().getParent();
                int[] cardOrigin = new int[2], rowOrigin = new int[2];
                card.getLocationInWindow(cardOrigin);
                row.getLocationInWindow(rowOrigin);
                assertEquals(cardOrigin[0], rowOrigin[0]);
                assertEquals(card.getWidth(), row.getWidth());
                assertTrue(row.isClickable() && row.getBackground() != null);
                int[] rootOrigin = new int[2];
                root.getLocationInWindow(rootOrigin);
                int bottom = root.getRootWindowInsets().getInsets(android.view.WindowInsets.Type.systemBars()
                        | android.view.WindowInsets.Type.displayCutout()).bottom;
                for (int id : new int[]{R.id.atlas_scroll, R.id.atlas_markets_scroll}) {
                    ScrollView pane = screen.findViewById(id);
                    if (pane == null) continue;
                    int[] origin = new int[2];
                    pane.getLocationInWindow(origin);
                    assertEquals(rootOrigin[1] + root.getHeight(), origin[1] + pane.getHeight());
                    assertEquals(bottom, pane.getPaddingBottom());
                    assertTrue(!pane.getClipToPadding());
                }
                assertEquals(Color.TRANSPARENT, screen.getWindow().getNavigationBarColor());
                assertTrue(!screen.getWindow().isNavigationBarContrastEnforced());
            });
        }
    }

    @Test public void dashboardKeepsBothMarketMenusVisibleWhenTheWindowNarrows() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("about")) {
            scenario.onActivity(screen -> {
                View dashboard = screen.getLayoutInflater().inflate(R.layout.activity_main, null);
                TextView country = dashboard.findViewById(R.id.dashboard_market);
                TextView zone = dashboard.findViewById(R.id.dashboard_zone);
                TextView europe = dashboard.findViewById(R.id.dashboard_europe);
                View header = (View) europe.getParent();
                country.setText("Italy");
                zone.setVisibility(View.VISIBLE);
                zone.setText("IT-CNOR");
                country.setTextSize(24);
                zone.setTextSize(24);
                float density = screen.getResources().getDisplayMetrics().density;
                for (int width : new int[]{700, 270, 700}) {
                    header.measure(View.MeasureSpec.makeMeasureSpec(Math.round(width * density), View.MeasureSpec.EXACTLY),
                            View.MeasureSpec.UNSPECIFIED);
                    header.layout(0, 0, header.getMeasuredWidth(), header.getMeasuredHeight());
                    assertEquals(width == 270 ? "" : screen.getString(R.string.atlas_link), europe.getText().toString());
                    assertEquals(1, country.getLineCount());
                    assertEquals(1, zone.getLineCount());
                    assertTrue(country.getWidth() >= country.getPaint().measureText("Italy"));
                    assertTrue(zone.getWidth() >= zone.getPaint().measureText("IT-CNOR"));
                }
            });
        }
    }

    @Test public void timelineCanReachBothEndsOfAnExpiredFeedAndReturnToLive() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("about")) {
            scenario.onActivity(screen -> {
                View map = screen.getLayoutInflater().inflate(R.layout.atlas_map, null);
                long[] requested = {-1};
                AtlasTimeline timeline = new AtlasTimeline(map, value -> requested[0] = value);
                Slider slider = map.findViewById(R.id.atlas_scrubber);
                TextView action = map.findViewById(R.id.atlas_time_action);
                long quarter = AtlasTimeline.QUARTER;
                long first = 1000 * quarter;
                long end = first + 192 * quarter;
                timeline.bind(end, true, Long.MAX_VALUE, Long.MIN_VALUE);
                assertTrue(!slider.isEnabled());
                assertEquals(View.INVISIBLE, action.getVisibility());
                timeline.bind(end, true, first, end);
                assertEquals(191f, slider.getValueTo(), 0f);
                assertEquals(191f, slider.getValue(), 0f);
                var thumb = slider.getAccessibilityNodeProvider();
                AccessibilityNodeInfo thumbInfo = thumb.createAccessibilityNodeInfo(0);
                assertTrue(thumbInfo.getContentDescription().toString().contains(screen.getString(R.string.atlas_scrub_time)));
                Bundle progress = new Bundle();
                progress.putFloat(AccessibilityNodeInfo.ACTION_ARGUMENT_PROGRESS_VALUE, 96f);
                assertTrue(thumb.performAction(0, AccessibilityNodeInfo.AccessibilityAction.ACTION_SET_PROGRESS.getId(), progress));
                assertEquals(first + 96 * quarter, requested[0]);
                action.performClick();
                assertEquals(end - quarter, requested[0]);
                timeline.bind(requested[0], false, first, end);
                assertTrue(!map.findViewById(R.id.atlas_next).isEnabled());
                assertEquals(screen.getString(R.string.atlas_return_now), action.getText().toString());
                action.performClick();
                assertEquals(0L, requested[0]);
                timeline.bind(first, false, first, end);
                assertEquals(0f, slider.getValue(), 0f);
                assertTrue(!map.findViewById(R.id.atlas_previous).isEnabled());
                map.findViewById(R.id.atlas_next).performClick();
                assertEquals(first + quarter, requested[0]);
                timeline.bind(first, true, first, first + quarter);
                assertTrue(!slider.isEnabled());
                assertEquals(View.INVISIBLE, action.getVisibility());
            });
        }
    }

    @Test public void norwayMenuFitsTheCheckedBergenLabelWithoutScrolling() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("settings")) {
            scenario.onActivity(screen -> {
                var config = screen.getResources().getConfiguration();
                org.junit.Assume.assumeTrue(config.screenHeightDp >= 600 && config.fontScale <= 1f);
                ChoiceMenu.areas(RegionConfig.getCountry("NO"), "NO5", ignored -> {})
                        .show(screen.findViewById(R.id.settings_toolbar));
            });
            onView(androidx.test.espresso.matcher.ViewMatchers.isAssignableFrom(ListView.class))
                    .inRoot(isPlatformPopup()).check((menu, error) -> {
                        if (error != null) throw error;
                        ListView list = (ListView) menu;
                        assertEquals(5, list.getChildCount());
                        assertTrue(list.isItemChecked(4));
                        assertTrue(!list.canScrollVertically(-1) && !list.canScrollVertically(1));
                    });
            androidx.test.espresso.Espresso.pressBack();
        }
    }

    @Test public void timelinePublishesTimeBeforeTheFingerLifts() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("about")) {
            scenario.onActivity(screen -> {
                View map = screen.getLayoutInflater().inflate(R.layout.atlas_map, null);
                long[] requested = {-1};
                AtlasTimeline timeline = new AtlasTimeline(map, value -> requested[0] = value);
                timeline.bind(50 * AtlasTimeline.QUARTER, false, 0, 101 * AtlasTimeline.QUARTER);
                Slider slider = map.findViewById(R.id.atlas_scrubber);
                slider.measure(View.MeasureSpec.makeMeasureSpec(900, View.MeasureSpec.EXACTLY),
                        View.MeasureSpec.UNSPECIFIED);
                slider.layout(0, 0, 900, slider.getMeasuredHeight());
                long start = SystemClock.uptimeMillis();
                touch(slider, start, 0, MotionEvent.ACTION_DOWN, .50f);
                touch(slider, start, 16, MotionEvent.ACTION_MOVE, .80f);
                assertTrue(requested[0] > 50 * AtlasTimeline.QUARTER);
                assertEquals(Math.round(slider.getValue()) * AtlasTimeline.QUARTER, requested[0]);
                touch(slider, start, 32, MotionEvent.ACTION_UP, .80f);
            });
        }
    }

    @Test public void globePansAsThePinchSpreads() {
        try (ActivityScenario<EuropePricesActivity> scenario = ActivityScenario.launch(EuropePricesActivity.class)) {
            InstrumentationRegistry.getInstrumentation().waitForIdleSync();
            scenario.onActivity(screen -> {
                View viewport = screen.findViewById(R.id.atlas_viewport);
                MarketGlobeView globe = screen.findViewById(R.id.atlas_globe);
                globe.showEurope(false);
                long start = SystemClock.uptimeMillis();
                touch(viewport, start, 0, MotionEvent.ACTION_DOWN, .32f);
                touch(viewport, start, 16, MotionEvent.ACTION_POINTER_DOWN | (1 << MotionEvent.ACTION_POINTER_INDEX_SHIFT),
                        .32f, .68f);
                touch(viewport, start, 32, MotionEvent.ACTION_MOVE, .23f, .77f);
                Bundle before = (Bundle) globe.onSaveInstanceState();
                touch(viewport, start, 48, MotionEvent.ACTION_MOVE, .25f, .95f);
                Bundle after = (Bundle) globe.onSaveInstanceState();
                assertTrue(after.getFloat("zoom") > before.getFloat("zoom"));
                assertTrue(after.getDouble("lon") < before.getDouble("lon"));
                touch(viewport, start, 64, MotionEvent.ACTION_CANCEL, .25f, .95f);
            });
        }
    }

    private static void touch(View view, long start, int elapsed, int action, float... fractions) {
        MotionEvent.PointerProperties[] pointers = new MotionEvent.PointerProperties[fractions.length];
        MotionEvent.PointerCoords[] coords = new MotionEvent.PointerCoords[fractions.length];
        for (int i = 0; i < fractions.length; i++) {
            pointers[i] = new MotionEvent.PointerProperties();
            pointers[i].id = i;
            pointers[i].toolType = MotionEvent.TOOL_TYPE_FINGER;
            coords[i] = new MotionEvent.PointerCoords();
            coords[i].x = fractions[i] * view.getWidth();
            coords[i].y = .5f * view.getHeight();
            coords[i].pressure = 1f;
        }
        MotionEvent event = MotionEvent.obtain(start, start + elapsed, action, pointers.length,
                pointers, coords, 0, 0, 1, 1, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0);
        view.dispatchTouchEvent(event);
        event.recycle();
    }

    @Test public void welcomeCountryMenuOpensOnTheCheckedMarket() {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        Intent replay = new Intent(context, WelcomeActivity.class)
                .putExtra(WelcomeActivity.DEBUG_REPLAY, true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        try (ActivityScenario<WelcomeActivity> scenario = ActivityScenario.launch(replay)) {
            var label = new java.util.concurrent.atomic.AtomicReference<String>();
            scenario.onActivity(screen -> {
                TextView field = screen.findViewById(R.id.welcome_country);
                label.set(field.getText().toString());
                field.performClick();
            });
            onView(withText(label.get())).inRoot(isPlatformPopup()).check(matches(isChecked()));
            var menu = onView(androidx.test.espresso.matcher.ViewMatchers.isAssignableFrom(ListView.class))
                    .inRoot(isPlatformPopup());
            menu.perform(androidx.test.espresso.action.ViewActions.swipeUp());
            menu.check((view, error) -> {
                if (error != null) throw error;
                ListView list = (ListView) view;
                assertTrue(!list.getClipToPadding());
                View card = (View) list.getParent();
                View window = (View) card.getParent();
                assertEquals(card.getHeight(), list.getHeight());
                float density = list.getResources().getDisplayMetrics().density;
                assertTrue(card.getElevation() > 0 && window.getPaddingLeft() > card.getElevation());
                assertTrue(window.getPaddingBottom() > card.getElevation());
                View item = list.getChildAt(0);
                assertEquals(Math.round(8 * density), item.getLeft());
                android.graphics.drawable.RippleDrawable ripple = (android.graphics.drawable.RippleDrawable) item.getBackground();
                GradientDrawable mask = (GradientDrawable) ripple.findDrawableByLayerId(android.R.id.mask);
                assertEquals(12 * density, mask.getCornerRadius(), .1f);
                // Country names at the default text scale fit comfortably inside a 220dp menu.
                if (list.getResources().getConfiguration().fontScale == 1f) {
                    assertTrue(list.getWidth() < 220 * density);
                }
                assertEquals(Color.TRANSPARENT, ((ColorDrawable) list.getSelector().getCurrent()).getColor());
            });
            androidx.test.espresso.Espresso.pressBack();
            scenario.onActivity(screen -> assertEquals(label.get(),
                    ((TextView) screen.findViewById(R.id.welcome_country)).getText().toString()));
        }
    }

    @Test public void settingsPagesDrawThroughSystemBars() {
        for (String page : new String[]{"settings", "about", "chart", "licenses"}) {
            try (ActivityScenario<SettingsActivity> scenario = openPage(page)) {
                scenario.onActivity(screen -> {
                    boolean main = page.equals("settings");
                    ScrollView scroll = screen.findViewById(main ? R.id.settings_scroll : R.id.detail_scroll);
                    View toolbar = screen.findViewById(main ? R.id.settings_toolbar : R.id.detail_toolbar);
                    View root = (View) scroll.getParent();
                    int[] pos = new int[2];
                    scroll.getLocationInWindow(pos);
                    assertEquals(root.getRootView().getHeight(), pos[1] + scroll.getHeight());
                    var bars = root.getRootWindowInsets().getInsets(android.view.WindowInsets.Type.systemBars()
                            | android.view.WindowInsets.Type.displayCutout());
                    assertEquals(bars.bottom, scroll.getPaddingBottom());
                    assertEquals(bars.top, toolbar.getPaddingTop());
                    assertTrue(!scroll.getClipToPadding());
                    assertEquals(Color.TRANSPARENT, screen.getWindow().getNavigationBarColor());
                    assertTrue(!screen.getWindow().isNavigationBarContrastEnforced());
                });
            }
        }
    }

    @Test public void aboutOpensLibraryNoticesAndReturnsToTheSameRow() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("about")) {
            onView(withText("Licenses")).perform(androidx.test.espresso.action.ViewActions.scrollTo(),
                    androidx.test.espresso.action.ViewActions.click());
            onView(withText("OkHttp")).perform(androidx.test.espresso.action.ViewActions.scrollTo(),
                    androidx.test.espresso.action.ViewActions.click());
            onView(androidx.test.espresso.matcher.ViewMatchers.withId(R.id.license_title)).check(matches(withText("Apache License 2.0")));
            onView(androidx.test.espresso.matcher.ViewMatchers.withId(R.id.license_text)).check(
                    matches(withText(org.hamcrest.Matchers.containsString("TERMS AND CONDITIONS"))));
            androidx.test.espresso.Espresso.pressBack();
            onView(withText("OkHttp")).check(matches(androidx.test.espresso.matcher.ViewMatchers.isDisplayed()));
        }
    }

    @Test public void chartInspectionMovesAndClearsWhenTappingOutside() {
        try (ActivityScenario<SettingsActivity> scenario = openPage("chart")) {
            onView(androidx.test.espresso.matcher.ViewMatchers.withId(R.id.chart_touch_overlay))
                    .perform(androidx.test.espresso.action.ViewActions.scrollTo(),
                            androidx.test.espresso.action.ViewActions.swipeRight());
            scenario.onActivity(screen -> assertTrue(
                    screen.findViewById(R.id.chart_touch_overlay).getStateDescription().length() > 0));
            onView(androidx.test.espresso.matcher.ViewMatchers.withId(R.id.chart_preview_label))
                    .perform(androidx.test.espresso.action.ViewActions.click());
            scenario.onActivity(screen -> org.junit.Assert.assertNull(
                    screen.findViewById(R.id.chart_touch_overlay).getStateDescription()));
        }
    }

    private static ActivityScenario<SettingsActivity> openPage(String page) {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        return ActivityScenario.launch(new Intent(context, SettingsActivity.class)
                .putExtra("settings_page", page).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
    }
}
