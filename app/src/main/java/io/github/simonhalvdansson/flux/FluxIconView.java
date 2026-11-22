package io.github.simonhalvdansson.flux;

import android.animation.Animator;
import android.animation.AnimatorListenerAdapter;
import android.animation.AnimatorSet;
import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;
import android.app.Activity;
import android.content.Context;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.AnimatedVectorDrawable;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.LayerDrawable;
import android.util.AttributeSet;
import android.view.View;
import android.view.animation.AnimationUtils;
import androidx.appcompat.widget.AppCompatImageButton;
import androidx.core.content.res.ResourcesCompat;

/** The same adaptive artwork as the launcher, with a drawable pen stroke over the aurora. */
public final class FluxIconView extends AppCompatImageButton {
    private final AnimatedVectorDrawable mark;
    private final Drawable aurora;
    private final ObjectAnimator light;

    public FluxIconView(Context context, AttributeSet attrs) {
        super(context, attrs);
        mark = (AnimatedVectorDrawable) ResourcesCompat.getDrawable(getResources(), R.drawable.flux_mark_motion, context.getTheme()).mutate();
        setImageTintList(null);
        aurora = ResourcesCompat.getDrawable(getResources(), R.mipmap.ic_launcher_background, context.getTheme()).mutate();
        LayerDrawable background = new LayerDrawable(new Drawable[]{new ColorDrawable(0xfff4f7f7), aurora});
        setImageDrawable(new AdaptiveIconDrawable(background, mark));
        light = ObjectAnimator.ofInt(aurora, "alpha", 36, 255);
        light.setInterpolator(AnimationUtils.loadInterpolator(context, android.R.interpolator.fast_out_slow_in));
        light.setDuration(240);
        setScaleType(ScaleType.FIT_CENTER);
        setContentDescription(context.getString(R.string.replay_icon));
        setOnClickListener(v -> play());
    }

    public void play() {
        if (!ValueAnimator.areAnimatorsEnabled() || mark.isRunning()) return;
        light.start();
        mark.start();
    }

    static void fadeSplashInto(Activity activity) {
        activity.getSplashScreen().setOnExitAnimationListener(splash -> {
            if (!ValueAnimator.areAnimatorsEnabled()) {
                splash.remove();
                return;
            }
            // The system can host the icon in a separate SurfaceView above the activity.
            // Fade that surface while the splash is opaque, then uncover the dashboard.
            AnimatorSet exit = new AnimatorSet();
            ObjectAnimator reveal = ObjectAnimator.ofFloat(splash, View.ALPHA, 1f, 0f);
            reveal.setDuration(120);
            View icon = splash.getIconView();
            if (icon == null) {
                exit.play(reveal);
            } else {
                ObjectAnimator ink = ObjectAnimator.ofFloat(icon, View.ALPHA, 1f, 0f);
                ink.setDuration(95);
                exit.playSequentially(ink, reveal);
            }
            exit.addListener(new AnimatorListenerAdapter() {
                @Override public void onAnimationEnd(Animator animation) { splash.remove(); }
            });
            exit.start();
        });
    }

    @Override protected void onDetachedFromWindow() {
        light.cancel();
        aurora.setAlpha(255);
        mark.stop();
        super.onDetachedFromWindow();
    }
}
