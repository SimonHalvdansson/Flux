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
internal fun rememberSceneLight(
    region: Pair<String, String>,
    lifecycle: Lifecycle,
    fixed: Int? = null,
    initialLight: SceneLight? = null,
): SceneLight? {
    val context = LocalContext.current.applicationContext
    // Keep the last exposure on screen while a new location is resolved, including
    // when switching from the fixed clock back to local sunlight.
    val light by
        produceState<SceneLight?>(
            fixed?.let { SceneLight.fixed(it) } ?: initialLight,
            region,
            lifecycle,
            fixed,
        ) {
            if (fixed != null) {
                value = SceneLight.fixed(fixed)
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
                    value = SceneLight.at(now, city.latitude, city.longitude)
                    delay(60_000L - now.toEpochMilli() % 60_000L)
                }
            }
        }
    return light
}

@Composable
internal fun DashboardScene(
    scene: Scene,
    light: SceneLight,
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
    io.github.simonhalvdansson.diorama.SceneCanvas(
        scene, light, layout.wide, layout.aspect, tilt, framing,
        requested = model, firstFrame = LocalFirstFrame.current, live = live,
        skyAlpha = skyAlpha, gallery = gallery, preload = preload, onSceneDrawn = onSceneDrawn, pan = pan,
    )
}
