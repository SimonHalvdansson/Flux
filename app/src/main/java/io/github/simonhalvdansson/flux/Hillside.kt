package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.repeatOnLifecycle
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import java.io.IOException
import java.time.Instant
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

@Composable
internal fun rememberHillsideLight(
    region: Pair<String, String>,
    lifecycle: Lifecycle,
    fixed: Int? = null,
    initialLight: HillsideLight? = null,
): HillsideLight? {
    val context = LocalContext.current.applicationContext
    // Keep the last exposure on screen while a new location is resolved, including
    // when switching from the fixed clock back to local sunlight.
    val light by
        produceState<HillsideLight?>(
            fixed?.let { HillsideLight.fixed(it) } ?: initialLight,
            region,
            lifecycle,
            fixed,
        ) {
            if (fixed != null) {
                value = HillsideLight.fixed(fixed)
                return@produceState
            }
            val city =
                withContext(Dispatchers.IO) {
                    try {
                        GlobeAtlas.marketLocation(context, region.first, region.second)
                    } catch (_: IOException) {
                        null
                    }
                }
                    ?: run {
                        value = null
                        return@produceState
                    }
            lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
                while (true) {
                    val now = Instant.now()
                    value = HillsideLight.at(now, city.latitude, city.longitude)
                    delay(60_000L - now.toEpochMilli() % 60_000L)
                }
            }
        }
    return light
}

@Composable
internal fun Hillside(
    scene: Scene,
    light: HillsideLight,
    layout: DashboardLayout,
    tilt: SceneTilt,
    framing: () -> SceneFraming,
    live: Boolean = true,
    skyAlpha: Float = 1f,
    gallery: GalleryStills? = null,
    preload: GalleryStills? = null,
    onSceneDrawn: (() -> Unit)? = null,
    pan: () -> Float = { -1f },
) {
    val prefs = LocalSettings.current
    val model = remember(prefs, LocalVersion.current) { AppearancePreferences.usesModel(prefs) }
    io.github.simonhalvdansson.diorama.Hillside(
        scene, light, layout.wide, layout.aspect, tilt, framing,
        requested = model, firstFrame = LocalFirstFrame.current, live = live,
        skyAlpha = skyAlpha, gallery = gallery, preload = preload, onSceneDrawn = onSceneDrawn, pan = pan,
    )
}
