package io.github.simonhalvdansson.flux;

import android.content.SharedPreferences;

import androidx.appcompat.app.AppCompatDelegate;

final class AppearancePreferences {
    private static final String KEY_NIGHT_MODE = "appearance_night_mode";
    static final String KEY_ATMOSPHERIC = "appearance_atmospheric_background";

    private AppearancePreferences() {}

    static int getNightMode(SharedPreferences prefs) {
        int mode = prefs.getInt(KEY_NIGHT_MODE, AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM);
        if (mode == AppCompatDelegate.MODE_NIGHT_NO || mode == AppCompatDelegate.MODE_NIGHT_YES) {
            return mode;
        }
        return AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM;
    }

    static void setNightMode(SharedPreferences prefs, int mode) {
        prefs.edit().putInt(KEY_NIGHT_MODE, mode).apply();
        AppCompatDelegate.setDefaultNightMode(mode);
    }

    static boolean isAtmospheric(SharedPreferences prefs) {
        return prefs.getBoolean(KEY_ATMOSPHERIC, true);
    }

    static void setAtmospheric(SharedPreferences prefs, boolean atmospheric) {
        prefs.edit().putBoolean(KEY_ATMOSPHERIC, atmospheric).apply();
    }
}
