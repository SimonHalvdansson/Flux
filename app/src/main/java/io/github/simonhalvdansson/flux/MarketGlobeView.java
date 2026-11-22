package io.github.simonhalvdansson.flux;

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapShader;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RuntimeShader;
import android.graphics.Shader;
import android.os.Bundle;
import android.os.Parcelable;
import android.util.AttributeSet;
import android.util.Log;
import android.view.GestureDetector;
import android.view.MotionEvent;
import android.view.ScaleGestureDetector;
import android.view.View;
import android.view.animation.AccelerateDecelerateInterpolator;
import android.view.animation.PathInterpolator;

import androidx.core.graphics.ColorUtils;

import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.Random;
import java.util.function.Consumer;

/** A shaded, orthographic Earth using an offline Natural Earth atlas and one GPU texture lookup pass. */
public final class MarketGlobeView extends View {
    private static final int OCEAN = 0xff253861;
    private static final int LAND = 0xff68738f;
    private static final int[] RAMP = {0xff63dbcf, 0xffa7b9ef, 0xffffab80};
    private static final float EUROPE_ZOOM = 3.95f;
    private static final float MIN_ZOOM = 0.75f;
    private static final float MAX_ZOOM = 6.2f;
    private static final PathInterpolator FLIGHT = new PathInterpolator(0.31f, 0f, 0.15f, 1f);
    private static final AccelerateDecelerateInterpolator WELCOME_FLIGHT = new AccelerateDecelerateInterpolator();
    private final GlobeCamera camera = new GlobeCamera();
    private final Paint sky = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.DITHER_FLAG);
    private final Paint earth = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.DITHER_FLAG);
    private final Paint star = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final float[] stars = new float[48 * 3];
    private final float density;
    private final GlobeLabels labels;
    private final GestureDetector gestures;
    private final ScaleGestureDetector pinch;
    private final int[] colorsById = new int[256];
    private final Bitmap palette = Bitmap.createBitmap(256, 1, Bitmap.Config.ARGB_8888);
    private Map<String, Integer> countryColors = Collections.emptyMap();
    private GlobeAtlas atlas;
    private RuntimeShader shader;
    private ValueAnimator flight;
    private float stepTarget = Float.NaN;
    private static final PathInterpolator ZOOM_EASING = new PathInterpolator(.2f, 0f, 0f, 1f);
    private String selected;
    private int toolbarInset;
    private String selectedArea;
    private String pendingFocus;
    private boolean pendingEurope;
    private boolean pendingAnimation;
    private boolean priceMode;
    private boolean loading;
    private boolean awaitingFirstFrame;
    private final Runnable firstFrameReady = this::applyPendingCamera;
    private boolean interactive = true;
    private Consumer<String> listener;
    private String tappedCountry;

    public MarketGlobeView(Context context) {
        this(context, null);
    }

    public MarketGlobeView(Context context, AttributeSet attrs) {
        super(context, attrs);
        density = getResources().getDisplayMetrics().density;
        labels = new GlobeLabels(context);
        Random random = new Random(12971);
        for (int i = 0; i < stars.length; i++) stars[i] = random.nextFloat();
        pinch = new ScaleGestureDetector(context, new ScaleGestureDetector.SimpleOnScaleGestureListener() {
            @Override public boolean onScale(ScaleGestureDetector detector) {
                camera.zoom = clampZoom(camera.zoom * detector.getScaleFactor());
                cameraChanged();
                return true;
            }
        });
        pinch.setQuickScaleEnabled(false);
        gestures = new GestureDetector(context, new GestureDetector.SimpleOnGestureListener() {
            @Override public boolean onDown(MotionEvent event) {
                return true;
            }

            @Override public boolean onScroll(MotionEvent first, MotionEvent current, float dx, float dy) {
                if (pinch.isInProgress() || camera.radius <= 0) return true;
                double longitudeScale = Math.max(0.32, Math.cos(Math.toRadians(camera.latitude)));
                camera.longitude = GlobeCamera.wrap(camera.longitude + Math.toDegrees(dx / camera.radius) / longitudeScale);
                camera.latitude = Math.max(-85, Math.min(85, camera.latitude - Math.toDegrees(dy / camera.radius)));
                cameraChanged();
                return true;
            }

            @Override public boolean onSingleTapConfirmed(MotionEvent event) {
                if (atlas == null) return false;
                String code = labels.hit(event.getX(), event.getY());
                if (code == null) {
                    GlobeAtlas.Country target = camera.pick(atlas, event.getX(), event.getY());
                    if (target != null) code = target.code;
                }
                if (code == null || (RegionConfig.getCountry(code) == null && !countryColors.containsKey(code))) {
                    return false;
                }
                tappedCountry = code;
                return performClick();
            }

            @Override public boolean onDoubleTap(MotionEvent event) {
                zoomBy(1.45f);
                return true;
            }
        });
        gestures.setIsLongpressEnabled(false);
        setInteractive(true);
    }

    public static int priceColor(float fraction) {
        float t = Math.min(1, Math.max(0, fraction)) * 2;
        return t < 1 ? ColorUtils.blendARGB(RAMP[0], RAMP[1], t)
                : ColorUtils.blendARGB(RAMP[1], RAMP[2], t - 1);
    }

    public void setCountryColors(Map<String, Integer> colors) {
        if (priceMode && countryColors.equals(colors)) return;
        priceMode = true;
        countryColors = new HashMap<>(colors);
        updatePalette();
    }

    public void setCountryLabels(Map<String, String> values) {
        labels.setValues(values);
        invalidate();
    }

    public void setSelectedCountry(String iso2) {
        if (Objects.equals(selected, iso2)) return;
        selected = iso2;
        updatePalette();
    }

    public void setOnCountrySelectedListener(Consumer<String> listener) {
        this.listener = listener;
    }

    public void setInteractive(boolean enabled) {
        interactive = enabled;
        setClickable(enabled);
        setFocusable(enabled);
        setImportantForAccessibility(enabled ? IMPORTANT_FOR_ACCESSIBILITY_YES : IMPORTANT_FOR_ACCESSIBILITY_NO);
        if (enabled && getContentDescription() == null) setContentDescription(getContext().getString(R.string.globe_map));
    }

    void setToolbarInset(int pixels) {
        if (toolbarInset == pixels) return;
        toolbarInset = pixels;
        labels.setTopInset(pixels);
        cameraChanged();
    }

    /** The map and its floating controls are siblings in the viewport. Reserve their full tap targets. */
    void avoidLabelOverlap(View... controls) {
        Rect[] bounds = new Rect[controls.length];
        for (int i = 0; i < bounds.length; i++) bounds[i] = new Rect();
        labels.setControlBounds(bounds);
        OnLayoutChangeListener update = (v, left, top, right, bottom, oldLeft, oldTop, oldRight, oldBottom) -> {
            for (int i = 0; i < controls.length; i++) {
                controls[i].getHitRect(bounds[i]);
                bounds[i].offset(-getLeft(), -getTop());
            }
            invalidate();
        };
        addOnLayoutChangeListener(update);
        for (View control : controls) control.addOnLayoutChangeListener(update);
    }

    public void showEurope(boolean animate) {
        pendingFocus = null;
        pendingEurope = atlas == null;
        pendingAnimation = animate;
        if (!pendingEurope) moveCamera(14, 52, EUROPE_ZOOM, animate);
    }

    public void focusCountry(String iso2, boolean animate) {
        focusMarket(iso2, null, animate);
    }

    public void focusMarket(String iso2, String areaCode, boolean animate) {
        pendingEurope = false;
        selectedArea = areaCode;
        if (atlas == null || awaitingFirstFrame) {
            pendingFocus = iso2;
            pendingAnimation = animate;
            return;
        }
        GlobeAtlas.Location target = markerFor(iso2);
        if (target == null) {
            showEurope(animate);
            return;
        }
        moveCamera(target.longitude, target.latitude, interactive ? 4.75f : GlobeCamera.WELCOME_ZOOM, animate);
    }

    private GlobeAtlas.Location markerFor(String iso2) {
        GlobeAtlas.Location zone = atlas.zoneCenters.get(selectedArea);
        return zone != null ? zone : atlas.countries.get(iso2);
    }

    public void zoomBy(float factor) {
        if (!Float.isFinite(factor) || factor <= 0) return;
        float base = flight != null && flight.isRunning() && Float.isFinite(stepTarget) ? stepTarget : camera.zoom;
        float start = camera.zoom;
        float end = clampZoom(base * factor);
        cancelFlight();
        if (start == end || !ValueAnimator.areAnimatorsEnabled()) {
            camera.zoom = end;
            cameraChanged();
            return;
        }
        stepTarget = end;
        flight = ValueAnimator.ofFloat(0f, 1f);
        flight.setDuration(170);
        flight.setInterpolator(ZOOM_EASING);
        flight.addUpdateListener(frame -> {
            camera.zoom = (float) (start * Math.pow(end / start, frame.getAnimatedFraction()));
            cameraChanged();
        });
        flight.start();
    }

    private static float clampZoom(float zoom) {
        return Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, zoom));
    }

    @Override protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        if (shader != null) {
            prepareFirstFrame();
            return;
        }
        if (loading) return;
        loading = true;
        GlobeAtlas.load(getContext()).thenAcceptAsync(loaded -> {
            loading = false;
            atlas = loaded;
            shader = new RuntimeShader(atlas.shaderSource);
            BitmapShader texture = new BitmapShader(atlas.texture, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
            texture.setFilterMode(BitmapShader.FILTER_MODE_LINEAR);
            shader.setInputBuffer("atlas", texture);
            shader.setFloatUniform("density", density);
            earth.setShader(shader);
            updatePalette();
            prepareFirstFrame();
        }, getContext().getMainExecutor()).exceptionally(error -> {
            loading = false;
            Log.e("MarketGlobe", "Could not render the bundled geographic atlas", error);
            return null;
        });
    }

    private void prepareFirstFrame() {
        cameraChanged();
        if (!isAttachedToWindow()) return;
        if (!interactive && pendingFocus != null && pendingAnimation
                && ValueAnimator.areAnimatorsEnabled() && isHardwareAccelerated()) {
            // Submit the textured world pose before starting the camera's animation clock.
            awaitingFirstFrame = true;
            getViewTreeObserver().registerFrameCommitCallback(firstFrameReady);
        } else {
            applyPendingCamera();
        }
    }

    private void applyPendingCamera() {
        awaitingFirstFrame = false;
        if (!isAttachedToWindow()) return;
        if (pendingFocus != null) {
            String code = pendingFocus;
            pendingFocus = null;
            focusMarket(code, selectedArea, pendingAnimation);
        } else if (pendingEurope) {
            showEurope(pendingAnimation);
        }
    }

    private void updatePalette() {
        if (shader == null) return;
        Arrays.fill(colorsById, LAND);
        colorsById[0] = OCEAN;
        for (GlobeAtlas.Country country : atlas.countries.values()) {
            int defaultColor = !priceMode && RegionConfig.getCountry(country.code) != null ? 0xffa5b7d3 : LAND;
            colorsById[country.id] = countryColors.getOrDefault(country.code, defaultColor);
        }
        GlobeAtlas.Country focused = atlas.countries.get(selected);
        if (focused != null && !priceMode) colorsById[focused.id] = 0xff7cd8c8;
        palette.setPixels(colorsById, 0, 256, 0, 0, 256, 1);
        BitmapShader colorShader = new BitmapShader(palette, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
        colorShader.setFilterMode(BitmapShader.FILTER_MODE_NEAREST);
        shader.setInputBuffer("palette", colorShader);
        shader.setFloatUniform("selected", focused != null ? focused.id : -1);
        invalidate();
    }

    private void moveCamera(double lon, double lat, float zoom, boolean animate) {
        cancelFlight();
        if (!animate || !ValueAnimator.areAnimatorsEnabled() || !isAttachedToWindow()) {
            camera.longitude = lon;
            camera.latitude = lat;
            camera.zoom = zoom;
            cameraChanged();
            return;
        }
        double fromLon = camera.longitude;
        double fromLat = camera.latitude;
        float fromZoom = camera.zoom;
        double deltaLon = GlobeCamera.wrap(lon - fromLon);
        flight = ValueAnimator.ofFloat(0, 1);
        flight.setDuration(fromZoom <= 1.1f ? 1800 : 680);
        flight.setInterpolator(interactive ? FLIGHT : WELCOME_FLIGHT);
        flight.addUpdateListener(value -> {
            float t = (float) value.getAnimatedValue();
            camera.longitude = GlobeCamera.wrap(fromLon + deltaLon * t);
            camera.latitude = fromLat + (lat - fromLat) * t;
            camera.zoom = (float) (fromZoom * Math.pow(zoom / fromZoom, t));
            cameraChanged();
        });
        flight.start();
    }

    private void cancelFlight() {
        stepTarget = Float.NaN;
        if (flight != null) {
            flight.cancel();
            flight = null;
        }
    }

    @Override protected void onDetachedFromWindow() {
        cancelFlight();
        if (awaitingFirstFrame) {
            getViewTreeObserver().unregisterFrameCommitCallback(firstFrameReady);
            awaitingFirstFrame = false;
        }
        super.onDetachedFromWindow();
    }

    @Override protected void onSizeChanged(int width, int height, int oldWidth, int oldHeight) {
        if (width <= 0 || height <= 0) return;
        sky.setShader(new LinearGradient(0, 0, width, height, 0xff1c2345, 0xff10152a, Shader.TileMode.CLAMP));
        cameraChanged();
    }

    private void cameraChanged() {
        camera.update(getWidth(), getHeight(), !interactive);
        camera.centerY += Math.min(toolbarInset * 0.35f, getHeight() * 0.08f);
        if (shader != null && camera.radius > 0) {
            shader.setFloatUniform("center", camera.centerX, camera.centerY);
            shader.setFloatUniform("radius", camera.radius);
            shader.setFloatUniform("camera", (float) camera.sinLatitude, (float) camera.cosLatitude,
                    (float) camera.longitudeRad);
        }
        invalidate();
    }

    @Override protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        int width = getWidth();
        int height = getHeight();
        canvas.drawRect(0, 0, width, height, sky);
        for (int i = 0; i < stars.length; i += 3) {
            float strength = stars[i + 2];
            star.setColor(0x00d8e2ff | ((int) (28 + strength * 71)) << 24);
            canvas.drawCircle(stars[i] * width, stars[i + 1] * height, density * (0.35f + strength * 0.5f), star);
        }
        if (shader != null && camera.radius > 0) {
            canvas.drawRect(0, 0, width, height, earth);
            float pinOpacity = interactive ? 1f : Math.max(0f, Math.min(1f, (camera.zoom - 1.5f) / 0.55f));
            labels.draw(canvas, atlas, camera, selected, markerFor(selected), width, height, pinOpacity);
        }
    }

    @Override public boolean onTouchEvent(MotionEvent event) {
        if (!interactive) return false;
        int action = event.getActionMasked();
        if (action == MotionEvent.ACTION_DOWN || action == MotionEvent.ACTION_POINTER_DOWN) {
            // Stop the old flight before GestureDetector starts a new double-tap zoom.
            cancelFlight();
            getParent().requestDisallowInterceptTouchEvent(true);
        }
        pinch.onTouchEvent(event);
        gestures.onTouchEvent(event);
        if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {
            getParent().requestDisallowInterceptTouchEvent(false);
        }
        return true;
    }

    @Override public boolean performClick() {
        super.performClick();
        String code = tappedCountry != null ? tappedCountry : selected;
        tappedCountry = null;
        if (listener == null || code == null) return false;
        listener.accept(code);
        return true;
    }

    @Override protected Parcelable onSaveInstanceState() {
        Bundle state = new Bundle();
        state.putParcelable("view", super.onSaveInstanceState());
        state.putDouble("lon", camera.longitude);
        state.putDouble("lat", camera.latitude);
        state.putFloat("zoom", camera.zoom);
        state.putString("pendingFocus", interactive ? pendingFocus : selected);
        state.putString("area", selectedArea);
        state.putBoolean("pendingEurope", pendingEurope);
        return state;
    }

    @Override protected void onRestoreInstanceState(Parcelable parcel) {
        if (!(parcel instanceof Bundle state)) {
            super.onRestoreInstanceState(parcel);
            return;
        }
        super.onRestoreInstanceState(state.getParcelable("view", Parcelable.class));
        pendingFocus = null;
        pendingEurope = false;
        selectedArea = state.getString("area");
        moveCamera(state.getDouble("lon"), state.getDouble("lat"), state.getFloat("zoom", 1), false);
        String focus = state.getString("pendingFocus");
        if (focus != null) focusMarket(focus, selectedArea, false);
        else if (state.getBoolean("pendingEurope")) showEurope(false);
    }
}
