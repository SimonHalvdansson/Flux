package io.github.simonhalvdansson.flux

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Paint
import android.util.LruCache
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
import androidx.compose.ui.graphics.ImageBitmap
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
import java.io.DataInputStream
import java.io.IOException
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.time.Instant
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.random.Random
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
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

// City cameras share a single orthographic image and crop it in the renderer.
internal fun Scene.lightPath(wide: Boolean, exposure: Exposure) =
    folderPath(wide && !isCity) + exposure.file + ".avif"

// Only the offshore array has separate placements for the wider camera.
internal fun Scene.turbineTable(wide: Boolean) =
    folderPath(wide && this == Scene.OFFSHORE) + "turbines.csv"

internal fun Scene.turbineHubs(context: Context, wide: Boolean): FloatArray =
    context.assets.open(turbineTable(wide)).bufferedReader().useLines { lines ->
        lines.filter { it.isNotBlank() }
            .flatMap { it.split(',').also { row -> check(row.size == 4) } }
            .map { it.toFloat() }
            .toList()
            .toFloatArray()
    }

// Radius of the enamel hub as a fraction of blade length in the Blender models.
internal val Scene.spinnerRadius get() = if (this == Scene.ALPINE) .059f else .048f

// Blade geometry is absent from the lighting textures. Project its initial pose onto
// the preloaded still so swiping and EGL fallback both show complete turbines.
private fun Bitmap.drawRotors(hubs: FloatArray, wide: Boolean, exposure: Exposure, scene: Scene) {
    val offshore = scene == Scene.OFFSHORE
    val canvas = android.graphics.Canvas(this)
    canvas.translate(width / 2f, height / 2f)
    canvas.scale(width / (if (wide) 34.56f else 21.009f), -height / (if (wide) 30.72f else 44.7f))
    val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        // Mean blade colours in the Cycles renders, before the live shader takes over.
        color =
            when (exposure) {
                Exposure.NIGHT -> if (offshore) 0xff214676 else 0xff4b648a
                Exposure.DUSK -> if (offshore) 0xff56507a else 0xff51638d
                Exposure.DAWN -> if (offshore) 0xffb6a8aa else 0xffcfbdb7
                Exposure.SUNSET -> if (offshore) 0xffc9c0be else 0xff97a5b5
                Exposure.DAY -> if (offshore) 0xff96abc0 else 0xffbac5cb
            }.toInt()
    }
    val blade = android.graphics.Path()
    val cap = android.graphics.Path()
    for (i in hubs.indices step 4) {
        val cx = hubs[i]
        val cy = .985703f * (hubs[i + 2] - 3.76f) + .168489f * hubs[i + 1]
        val r = hubs[i + 3]
        if (offshore) {
            val depth = ((hubs[i + 1] - 2f) / 24f).coerceIn(0f, 1f)
            paint.alpha = (255f * (1f - .42f * depth * depth * depth)).roundToInt()
        }
        cap.rewind()
        cap.addCircle(cx, cy, r * scene.spinnerRadius, android.graphics.Path.Direction.CW)
        canvas.save()
        canvas.clipOutPath(cap)
        for (arm in 0..2) {
            val angle = .31f + 1.06f * (i / 4) + arm * (2 * PI / 3).toFloat()
            val c = cos(angle)
            val s = sin(angle)
            blade.rewind()
            blade.moveTo(cx, cy)
            fun edge(t: Float, side: Float) {
                val twist = .6f * (1f - t) * (1f - t) + .045f
                val chord = side * minOf(.015f + .148f * t, .049f * (1f - t) + .004f)
                val u = cos(twist) * chord + .046f * t * t
                val x = c * u - s * t
                val y = s * u + c * t
                val z = sin(twist) * chord + .045f * t * t + .01f
                blade.lineTo(
                    cx + r * (.809f * x - .588f * z),
                    cy + r * (.985703f * y - .168489f * (.588f * x + .809f * z)),
                )
            }
            for (j in 0..16) edge(j / 16f, -1f)
            for (j in 16 downTo 0) edge(j / 16f, 1f)
            blade.close()
            canvas.drawPath(blade, paint)
        }
        canvas.restore()
    }
}

internal fun Scene.texture(
    context: Context,
    exposure: Exposure,
    plants: Boolean,
    sample: Int = 1,
    wide: Boolean = false,
    mutable: Boolean = false,
): Bitmap {
    val options = BitmapFactory.Options().apply {
        inSampleSize = sample
        inMutable = mutable
    }
    if (!plants) {
        val frame = context.assets.open(lightPath(wide, exposure)).use {
            checkNotNull(BitmapFactory.decodeStream(it, null, options))
        }
        if (!isCity) return frame
        // Crop the shared master before upload. The unused part of a city
        // would cost an extra 11 MB per light in the portrait GPU texture.
        val w = if (wide) frame.width else (frame.width * (21.009f / 42.24f)).roundToInt()
        val h = if (wide) (frame.height * (30.72f / 44.7f)).roundToInt() else frame.height
        val crop = Bitmap.createBitmap(frame, (frame.width - w) / 2, (frame.height - h) / 2, w, h)
        if (crop !== frame) frame.recycle()
        return crop
    }

    val folder = folderPath(wide)
    val coverage = context.assets.open(folder + "canopy.alpha").use { it.readBytes() }
    val webp = context.assets.open(folder + "wind_${exposure.file}.webp").use {
        foregroundWebP(it, coverage)
    }
    return checkNotNull(BitmapFactory.decodeByteArray(webp, 0, webp.size, options))
}

// Use Android's native WebP decode and premultiplication for the foreground.
// Only the compressed VP8X and ALPH chunks are shared. The same mask is used
// by all five lights, with no extra decoded bitmap or GPU texture.
internal fun foregroundWebP(picture: InputStream, coverage: ByteArray): ByteArray {
    val source = DataInputStream(picture)
    val header = ByteBuffer.allocate(12).order(ByteOrder.LITTLE_ENDIAN)
    source.readFully(header.array())
    val size = header.getInt(4) + coverage.size
    header.putInt(4, size) // RIFF lengths exclude the first eight bytes.
    val result = ByteArray(size + 8)
    header.array().copyInto(result)
    coverage.copyInto(result, 12)
    val offset = 12 + coverage.size
    source.readFully(result, offset, result.size - offset)
    return result
}

// Composite at the requested sample size on the decoder thread. The gallery needs
// a single complete frame per neighbour, including the cropped foreground layer.
private fun Scene.still(context: Context, exposure: Exposure, sample: Int, wide: Boolean): ImageBitmap {
    val frame = texture(context, exposure, false, sample, wide, mutable = !isCity)
    return frame.apply {
        if (hasForeground) {
            val plants = texture(context, exposure, true, sample, wide)
            val top = if (wide) 0f else height * .22f
            val bounds = android.graphics.RectF(0f, top, width.toFloat(), height.toFloat())
            android.graphics.Canvas(this).drawBitmap(plants, null, bounds, Paint(Paint.FILTER_BITMAP_FLAG))
            plants.recycle()
        }
        if (hasTurbines) drawRotors(turbineHubs(context, wide), wide, exposure, this@still)
    }.asImageBitmap()
}

// A gallery owns at most six quarter-size stills. Switching collections can
// reuse a prepared image while the previous renderer is being released.
internal class GalleryStills(
    private val context: Context,
    private val exposure: Exposure,
    private val wide: Boolean,
) {
    private val cache = LruCache<Scene, ImageBitmap>(6)
    private val locks = Array(Scene.entries.size) { Mutex() }
    private val decoder = Dispatchers.IO.limitedParallelism(2)

    operator fun get(scene: Scene): ImageBitmap? = cache.get(scene)

    suspend fun load(scene: Scene): ImageBitmap =
        cache.get(scene) ?: locks[scene.ordinal].withLock {
            // Paging can request the same still just as prefetch starts.
            cache.get(scene) ?: withContext(decoder) {
                scene.still(context, exposure, sample = 4, wide).also { cache.put(scene, it) }
            }
        }
}

internal val HillsideLight.nearest get() = if (blend < .5f) from else to

@Composable
internal fun Hillside(
    scene: Scene,
    light: HillsideLight,
    wide: Boolean,
    compact: Boolean,
    tilt: SceneTilt,
    live: Boolean = true,
    paused: Boolean = false,
    gallery: GalleryStills? = null,
    pan: () -> Float,
) {
    // Keep tall structures inside short landscape windows. When a wider
    // portrait window trims the sky, anchor 30% down the frame to leave
    // room for the price. The still and the live texture use the same crop.
    val bias = if (wide) -scene.landscapeBias else -.4f
    var fallback by remember(live) { mutableStateOf(false) }
    var ready by remember(live) { mutableStateOf(false) }
    val approach = remember(live) { Animatable(if (ValueAnimator.areAnimatorsEnabled()) 0f else 1f) }
    LaunchedEffect(approach, ready, fallback) {
        if (ready || fallback) approach.animateTo(1f, tween(1100, easing = LinearOutSlowInEasing))
    }
    Box(
        Modifier.fillMaxSize().graphicsLayer {
            val motion = tilt.offset
            // Leave room above the coastal ridge for the entire swept blade area.
            val coastal = (scene == Scene.WIND || scene == Scene.OFFSHORE) && !wide
            val zoom =
                when {
                    wide -> .035f
                    coastal -> .065f
                    compact && scene.portraitBias < 0f -> .08f
                    else -> .11f
                }
            scaleX = 1.015f + (zoom - .015f) * approach.value
            scaleY = scaleX
            val margin = (scaleY - 1f) * .5f
            translationY =
                size.height *
                    margin *
                    ((if (wide) 0f else scene.portraitBias) + .057f * motion.y)
            translationX = size.width * margin * (-pan() * .62f + .08f * motion.x)
        }
    ) {
        val exposure = light.nearest
        val context = LocalContext.current
        // Have a matching sky and a tiny version of the scene ready while EGL uploads
        // the meshes. Release it once the live view has taken over.
        val arriving by remember(approach) { derivedStateOf { approach.value < .47f } }
        if (!ready || arriving || fallback) {
            val sample = if (fallback) 1 else 4
            val still by
                produceState(gallery?.get(scene), scene, wide, exposure, sample) {
                    value = if (!fallback && gallery != null) gallery.load(scene)
                    else withContext(Dispatchers.IO) { scene.still(context, exposure, sample, wide) }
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
        if (live && !fallback) {
            AndroidView(
                factory = { HillsideView(it, scene, wide, { ready = true }) { fallback = true } },
                update = { it.show(light, pan(), bias, tilt.offset, paused) },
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
