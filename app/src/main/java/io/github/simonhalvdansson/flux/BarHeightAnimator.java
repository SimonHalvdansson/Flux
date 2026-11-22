package io.github.simonhalvdansson.flux;

import android.animation.Animator;
import android.animation.AnimatorListenerAdapter;
import android.animation.AnimatorSet;
import android.animation.ValueAnimator;
import android.view.View;
import android.view.ViewGroup;

import androidx.interpolator.view.animation.LinearOutSlowInInterpolator;

import java.util.ArrayList;
import java.util.List;

final class BarHeightAnimator {
    private final View[] bars;
    private AnimatorSet animator;

    BarHeightAnimator(View root, int[] barIds) {
        bars = new View[barIds.length];
        for (int i = 0; i < barIds.length; i++) {
            bars[i] = root.findViewById(barIds[i]);
        }
    }

    void animate(int[] startHeightsPx,
                 int[] targetHeightsPx,
                 boolean[] targetVisibilities,
                 long durationMs,
                 long staggerMs) {
        cancel();

        List<Animator> animators = new ArrayList<>();
        LinearOutSlowInInterpolator interpolator = new LinearOutSlowInInterpolator();

        for (int i = 0; i < bars.length; i++) {
            View bar = bars[i];
            if (!targetVisibilities[i] && startHeightsPx[i] <= 0) {
                bar.setVisibility(View.INVISIBLE);
                setBarHeight(bar, 0);
                continue;
            }

            bar.setVisibility(View.VISIBLE);
            setBarHeight(bar, startHeightsPx[i]);
            ValueAnimator heightAnimator = ValueAnimator.ofInt(startHeightsPx[i], targetHeightsPx[i]);
            heightAnimator.setDuration(durationMs);
            heightAnimator.setStartDelay(i * staggerMs);
            heightAnimator.setInterpolator(interpolator);
            heightAnimator.addUpdateListener(valueAnimator ->
                    setBarHeight(bar, (int) valueAnimator.getAnimatedValue()));
            animators.add(heightAnimator);
        }

        AnimatorSet newAnimator = new AnimatorSet();
        animator = newAnimator;
        newAnimator.playTogether(animators);
        newAnimator.addListener(new AnimatorListenerAdapter() {
            private boolean canceled;

            @Override
            public void onAnimationCancel(Animator animation) {
                canceled = true;
            }

            @Override
            public void onAnimationEnd(Animator animation) {
                if (!canceled) {
                    applyState(targetHeightsPx, targetVisibilities);
                }
                if (animator == newAnimator) {
                    animator = null;
                }
            }
        });
        newAnimator.start();
    }

    void animateUpdates(int[] targetHeightsPx,
                        boolean[] targetVisibilities,
                        long durationMs) {
        cancel();
        int[] currentHeightsPx = getCurrentHeights();
        if (!hasStateChanges(currentHeightsPx, targetHeightsPx, targetVisibilities)) {
            applyState(targetHeightsPx, targetVisibilities);
            return;
        }
        animate(currentHeightsPx, targetHeightsPx, targetVisibilities, durationMs, 0L);
    }

    int[] getCurrentHeights() {
        int[] heightsPx = new int[bars.length];
        for (int i = 0; i < bars.length; i++) {
            ViewGroup.LayoutParams params = bars[i].getLayoutParams();
            heightsPx[i] = params != null ? params.height : 0;
        }
        return heightsPx;
    }

    void applyState(int[] targetHeightsPx, boolean[] targetVisibilities) {
        for (int i = 0; i < bars.length; i++) {
            View bar = bars[i];
            setBarHeight(bar, targetHeightsPx[i]);
            bar.setVisibility(targetVisibilities[i] ? View.VISIBLE : View.INVISIBLE);
        }
    }

    void cancel() {
        if (animator != null) {
            AnimatorSet runningAnimator = animator;
            animator = null;
            runningAnimator.cancel();
        }
    }

    private boolean hasStateChanges(int[] currentHeightsPx,
                                    int[] targetHeightsPx,
                                    boolean[] targetVisibilities) {
        for (int i = 0; i < bars.length; i++) {
            int targetVisibility = targetVisibilities[i] ? View.VISIBLE : View.INVISIBLE;
            if (currentHeightsPx[i] != targetHeightsPx[i]
                    || bars[i].getVisibility() != targetVisibility) {
                return true;
            }
        }
        return false;
    }

    private static void setBarHeight(View bar, int heightPx) {
        ViewGroup.LayoutParams params = bar.getLayoutParams();
        if (params.height != heightPx) {
            params.height = heightPx;
            bar.setLayoutParams(params);
        }
    }
}
