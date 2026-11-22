package io.github.simonhalvdansson.flux;

import android.app.Application;

import androidx.appcompat.app.AppCompatDelegate;

import com.google.android.material.color.DynamicColors;

public class FluxApplication extends Application {
    @Override
    public void onCreate() {
        super.onCreate();
        AppCompatDelegate.setDefaultNightMode(AppearancePreferences.getNightMode(PriceRepository.getPreferences(this)));
        DynamicColors.applyToActivitiesIfAvailable(this);
    }
}

