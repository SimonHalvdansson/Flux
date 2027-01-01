package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.core.view.WindowCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.repeatOnLifecycle

/** Like European prices, leave the window transition and predictive back to Android. */
class ScenePickerActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        WindowCompat.getInsetsController(window, window.decorView).isAppearanceLightStatusBars = false
        setContent {
            FluxTheme(regional = true) {
                val prefs = LocalSettings.current
                var preview by rememberSaveable {
                    mutableIntStateOf(AppearancePreferences.scene(prefs).ordinal)
                }
                val tilt = remember { SceneTilt() }
                LaunchedEffect(tilt) {
                    lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
                        tilt.observe(this@ScenePickerActivity)
                    }
                }
                SceneGallery(
                    initial = preview,
                    light = LocalSun.current,
                    tilt = tilt,
                    night = LocalNight.current,
                    change = { preview = it },
                    cancel = { finish() },
                    preview = { scene -> Dashboard(route = null, preview = scene) {} },
                ) { scene, frame ->
                    AppearancePreferences.selectScene(prefs, scene, frame)
                    finish()
                }
            }
        }
    }
}
