package io.github.simonhalvdansson.flux;

import android.animation.ValueAnimator;
import android.app.Dialog;
import android.view.View;
import android.view.Window;
import android.window.BackEvent;
import android.window.OnBackAnimationCallback;
import android.window.OnBackInvokedDispatcher;

import androidx.annotation.NonNull;
import androidx.fragment.app.DialogFragment;
import androidx.interpolator.view.animation.FastOutSlowInInterpolator;

/** Harmonic's two-phase back motion, scoped to the dialog window above its activity. */
abstract class FluxDialogFragment extends DialogFragment {
    private static final float HELD_FRACTION = 0.42f;
    private float progress;
    private float direction = 1f;
    private float initialDim;
    private Window window;
    private ValueAnimator settle;
    private final OnBackAnimationCallback back = new OnBackAnimationCallback() {
        @Override
        public void onBackStarted(@NonNull BackEvent event) {
            cancelSettle();
            onBackProgressed(event);
        }

        @Override
        public void onBackProgressed(@NonNull BackEvent event) {
            if (!ValueAnimator.areAnimatorsEnabled()) return;
            direction = event.getSwipeEdge() == BackEvent.EDGE_RIGHT ? -1f : 1f;
            float remaining = 1f - event.getProgress();
            drawProgress(HELD_FRACTION * (1f - remaining * remaining));
        }

        @Override
        public void onBackCancelled() {
            settleTo(0f, 180);
        }

        @Override
        public void onBackInvoked() {
            if (progress > 0f) {
                settleTo(1f, 90);
            } else {
                requireDialog().cancel();
            }
        }
    };

    @Override
    public void onStart() {
        Dialog dialog = requireDialog();
        Window dialogWindow = dialog.getWindow();
        if (dialogWindow != null) {
            dialogWindow.setWindowAnimations(ValueAnimator.areAnimatorsEnabled() ? R.style.FluxDialogWindowMotion : 0);
        }
        super.onStart();
        if (dialogWindow != null && isCancelable()) {
            window = dialogWindow;
            initialDim = window.getAttributes().dimAmount;
            window.getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                    OnBackInvokedDispatcher.PRIORITY_DEFAULT, back);
        }
    }

    private void drawProgress(float value) {
        if (window == null) return;
        progress = value;
        float fade = Math.max(0f, (value - HELD_FRACTION) / (1f - HELD_FRACTION));
        float held = Math.min(1f, value / HELD_FRACTION);
        float wave = (float) Math.sin(value * Math.PI);
        View surface = window.getDecorView();
        float density = surface.getResources().getDisplayMetrics().density;
        surface.setScaleX(1f - 0.18f * value);
        surface.setScaleY(1f - 0.18f * value);
        surface.setTranslationX(32f * density * direction * wave);
        surface.setTranslationY(10f * density * wave);
        surface.setAlpha(1f - 0.92f * fade);
        window.setDimAmount(initialDim * (1f - 0.75f * held) * (1f - fade));
    }

    private void settleTo(float target, int duration) {
        cancelSettle();
        if (!ValueAnimator.areAnimatorsEnabled()) {
            if (target == 1f) requireDialog().cancel();
            else if (progress != 0f) drawProgress(0f);
            return;
        }
        settle = ValueAnimator.ofFloat(progress, target);
        settle.setDuration(duration);
        settle.setInterpolator(new FastOutSlowInInterpolator());
        settle.addUpdateListener(animation -> {
            drawProgress((float) animation.getAnimatedValue());
            if (target == 1f && animation.getAnimatedFraction() == 1f && window != null) {
                window.setWindowAnimations(0);
                requireDialog().cancel();
            }
        });
        settle.start();
    }

    private void cancelSettle() {
        if (settle == null) return;
        settle.cancel();
        settle = null;
    }

    @Override
    public void onStop() {
        cancelSettle();
        if (window != null) {
            window.getOnBackInvokedDispatcher().unregisterOnBackInvokedCallback(back);
            if (progress != 0f && requireDialog().isShowing()) drawProgress(0f);
            window = null;
            progress = 0f;
        }
        super.onStop();
    }
}
