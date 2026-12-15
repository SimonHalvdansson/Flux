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
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.RuntimeShader;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.AnimatedVectorDrawable;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.InputDevice;
import android.view.LayoutInflater;
import android.view.MotionEvent;
import android.view.ContextThemeWrapper;
import android.view.View;
import android.view.ViewTreeObserver;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.ViewAnimator;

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
    @Test public void launchArtworkContainsTheAuroraAndTheCompletedPinkMark() {
        try (ActivityScenario<WelcomeActivity> scenario = ActivityScenario.launch(new Intent(InstrumentationRegistry.getInstrumentation().getTargetContext(), WelcomeActivity.class).putExtra(WelcomeActivity.DEBUG_REPLAY, true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))) {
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

    @Test public void everyMarketHasSolarCoordinates() throws Exception {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        for (RegionConfig.Country country : RegionConfig.getCountries()) {
            for (RegionConfig.Area area : country.getAreas()) {
                GlobeAtlas.Location place = GlobeAtlas.marketLocation(context, country.getCode(), area.getCode());
                assertTrue(area.getCode(), place != null);
                assertEquals(country.hasMultipleAreas() ? area.getCode() : country.getCode(), place.code);
                assertTrue(place.latitude > 30 && place.latitude < 72);
                assertTrue(place.longitude > -12 && place.longitude < 40);
            }
        }
    }

    @Test public void bundledGlobeShaderCompiles() throws Exception {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        GlobeAtlas atlas = GlobeAtlas.load(context).get(10, TimeUnit.SECONDS);
        // AGSL is compiled by Android at runtime. A syntax error otherwise leaves only the sky.
        RuntimeShader shader = new RuntimeShader(atlas.shaderSource);
        shader.setFloatUniform("selected", -1f);
        shader.setFloatUniform("density", context.getResources().getDisplayMetrics().density);
    }

    @Test public void globePansAsThePinchSpreads() {
        try (ActivityScenario<EuropePricesActivity> scenario = ActivityScenario.launch(EuropePricesActivity.class)) {
            InstrumentationRegistry.getInstrumentation().waitForIdleSync();
            scenario.onActivity(screen -> {
                View viewport = screen.findViewById(R.id.atlas_globe);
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
}
