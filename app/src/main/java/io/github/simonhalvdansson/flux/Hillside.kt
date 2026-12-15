package io.github.simonhalvdansson.flux

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.BitmapFactory
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearOutSlowInEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.*
import androidx.compose.ui.BiasAlignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.repeatOnLifecycle
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.IOException
import java.time.Instant
import kotlin.math.PI
import kotlin.math.sin
import kotlin.random.Random
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

@Composable
internal fun rememberHillsideLight(
    region: Pair<String, String>,
    lifecycle: Lifecycle,
    fixed: Int? = null,
): HillsideLight? {
    val context = LocalContext.current.applicationContext
    // Keep the last exposure on screen while a new location is resolved, including
    // when switching from the fixed clock back to local sunlight.
    val light by
        produceState<HillsideLight?>(
            fixed?.let { HillsideLight.fixed(it) },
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

internal fun Scene.folderPath(wide: Boolean = false) =
    "hillside/" + (if (folder.isEmpty()) "" else "$folder/") + if (wide) "wide/" else ""

internal fun Scene.texture(
    context: Context,
    exposure: Exposure,
    plants: Boolean,
    sample: Int = 1,
    wide: Boolean = false,
): android.graphics.Bitmap {
    val options = BitmapFactory.Options().apply { inSampleSize = sample }
    if (this == Scene.ALPINE && !wide)
        return BitmapFactory.decodeResource(
            context.resources,
            if (plants) exposure.plants else exposure.base,
            options,
        )
    val name = if (exposure == Exposure.SUNSET) "evening" else exposure.name.lowercase()
    val prefix = if (plants) "wind_" else ""
    return context.assets.open(folderPath(wide) + prefix + name + ".webp").use {
        checkNotNull(BitmapFactory.decodeStream(it, null, options))
    }
}

@Composable
internal fun Hillside(
    scene: Scene,
    light: HillsideLight,
    wide: Boolean,
    compact: Boolean,
    tilt: SceneTilt,
    pan: () -> Float,
) {
    val bias = if (wide) -.045f else -.24f
    var fallback by remember { mutableStateOf(false) }
    var ready by remember { mutableStateOf(false) }
    val approach = remember { Animatable(if (ValueAnimator.areAnimatorsEnabled()) 0f else 1f) }
    LaunchedEffect(ready, fallback) {
        if (ready || fallback) approach.animateTo(1f, tween(1100, easing = LinearOutSlowInEasing))
    }
    Box(
        Modifier.fillMaxSize().graphicsLayer {
            val motion = tilt.offset
            // Leave room above the coastal ridge for the entire swept blade area.
            val coastal = scene == Scene.WIND && !wide
            val zoom =
                if (wide) .035f else if (coastal) .065f else if (compact && !wide) .08f else .11f
            scaleX = 1.015f + (zoom - .015f) * approach.value
            scaleY = scaleX
            val margin = (scaleY - 1f) * .5f
            translationY =
                size.height *
                    margin *
                    ((if (wide) 0f else if (coastal) -.35f else -.78f) + .057f * motion.y)
            translationX = size.width * margin * (-pan() * .62f + .08f * motion.x)
        }
    ) {
        val exposure = if (light.blend < .5f) light.from else light.to
        val context = LocalContext.current
        // Have a matching sky and a tiny version of the scene ready while EGL uploads
        // the meshes. Release it once the live view has taken over.
        val arriving by remember { derivedStateOf { approach.value < .47f } }
        if (!ready || arriving || fallback) {
            val sample = if (fallback) 1 else 8
            val still by
                produceState<androidx.compose.ui.graphics.ImageBitmap?>(null, exposure, sample) {
                    value =
                        withContext(Dispatchers.IO) {
                            scene.texture(context, exposure, false, sample, wide).asImageBitmap()
                        }
                }
            Box(
                Modifier.fillMaxSize()
                    .background(if (light.darkSky) Color(0xff102856) else Color(0xffb7c7de))
            ) {
                still?.let {
                    Image(
                        it,
                        null,
                        Modifier.fillMaxSize(),
                        BiasAlignment(0f, bias),
                        ContentScale.Crop,
                    )
                }
            }
        }
        if (fallback) {
            val foliage by
                produceState<androidx.compose.ui.graphics.ImageBitmap?>(null, exposure) {
                    value =
                        withContext(Dispatchers.IO) {
                            scene.texture(context, exposure, true, wide = wide).asImageBitmap()
                        }
                }
            foliage?.let {
                Image(
                    it,
                    null,
                    Modifier.fillMaxSize().graphicsLayer {
                        val ratio = if (wide) 1.125f else .47f
                        val factor = maxOf(size.width / ratio / size.height, 1f)
                        scaleX = maxOf(1f, ratio * size.height / size.width)
                        scaleY = factor * (if (wide) 1f else .78f)
                        translationY =
                            size.height *
                                ((if (wide) 0f else .11f) * factor - .5f * bias * (factor - 1f))
                    },
                    contentScale = ContentScale.FillBounds,
                )
            }
        } else {
            AndroidView(
                factory = { HillsideView(it, scene, wide, { ready = true }) { fallback = true } },
                update = { it.show(light, pan(), bias, tilt.offset) },
                modifier =
                    Modifier.fillMaxSize().graphicsLayer {
                        // The TextureView needs a draw to deliver its first-frame callback.
                        alpha = (approach.value / .47f).coerceIn(.01f, 1f)
                    },
            )
        }
    }
}

private data class Star(val x: Float, val y: Float, val radius: Float, val phase: Float)

/** Keep the bird paths and stars independent of the landscape animation. */
@Composable
internal fun SkyMotion(darkness: Float, lifecycle: Lifecycle) {
    val stars = remember {
        val rng = Random(54)
        List(66) {
            Star(
                rng.nextFloat(),
                rng.nextFloat() * .267f,
                .27f + rng.nextFloat() * .53f,
                rng.nextFloat() * 6.28f,
            )
        }
    }
    var time by remember { mutableFloatStateOf(0f) }
    val exposure by androidx.compose.animation.core.animateFloatAsState(darkness, tween(580))
    val night = darkness > .65f
    LaunchedEffect(lifecycle, night) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            if (!ValueAnimator.areAnimatorsEnabled()) return@repeatOnLifecycle
            val start = android.os.SystemClock.uptimeMillis() - (time * 1000).toLong()
            while (true) {
                time = (android.os.SystemClock.uptimeMillis() - start) * .001f
                if (!night && time % 34f >= 18f) delay(500L)
                else androidx.compose.runtime.withFrameNanos {}
            }
        }
    }
    val wing = remember { Path() }
    Canvas(Modifier.fillMaxWidth().fillMaxHeight(.37f).graphicsLayer()) {
        val seconds = time
        if (exposure > .4f) {
            for (star in stars) {
                val pulse = sin(star.phase + seconds * (.54f + star.radius))
                drawCircle(
                    Color.White.copy(alpha = (exposure - .4f) * (.77f + .43f * pulse)),
                    star.radius.dp.toPx(),
                    Offset(size.width * star.x, size.height * star.y / .37f),
                )
            }
        }
        if (exposure < .7f && seconds % 34f < 18f) {
            val flight = (seconds % 34f) / 18f
            for (i in 0..2) {
                val x = flight * 1.48f - .14f - i * .098f
                val y =
                    .274f +
                        .039f * sin(x * PI.toFloat()) +
                        .009f * sin(x * 6.28f + i * 1.39f) +
                        .004f * i
                if (x in -.03f..1.03f) {
                    drawSwift(
                        wing,
                        x,
                        y / .37f,
                        seconds,
                        i,
                        ((.7f - exposure) / .3f).coerceIn(0f, 1f),
                    )
                }
            }
        }
    }
}

private fun DrawScope.drawSwift(
    wing: Path,
    x: Float,
    y: Float,
    seconds: Float,
    index: Int,
    visibility: Float,
) {
    val span = (6.85f - index * .75f).dp.toPx()
    val cx = size.width * x
    val cy = size.height * y
    val glide = (.5f + .5f * sin(seconds * 2f + index)).coerceAtMost(.75f)
    val flap = sin(seconds * (2f * PI.toFloat() * 1.65f) + index * 2.15f) * glide
    wing.reset()
    for (side in 0..1) {
        val w = if (side == 0) span else -span
        wing.moveTo(cx, cy)
        wing.quadraticTo(
            cx + w * .36f,
            cy - span * (.6f + flap * .42f),
            cx + w,
            cy - span * (.19f + flap),
        )
        wing.quadraticTo(cx + w * .39f, cy - span * (.35f + flap * .42f), cx, cy + span * .21f)
    }
    drawPath(wing, Color(0x9a253348), alpha = visibility)
}
