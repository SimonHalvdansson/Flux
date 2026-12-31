package io.github.simonhalvdansson.flux

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.BlendMode
import android.graphics.Paint
import android.util.LruCache
import androidx.compose.animation.Crossfade
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearOutSlowInEasing
import androidx.compose.animation.core.snap
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.*
import androidx.compose.ui.BiasAbsoluteAlignment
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
import androidx.core.graphics.createBitmap
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.currentStateAsState
import androidx.lifecycle.repeatOnLifecycle
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.DataInputStream
import java.io.IOException
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.time.Instant
import java.util.zip.InflaterInputStream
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

internal fun Scene.folderPath(wide: Boolean = false) =
    "hillside/" + (if (folder.isEmpty()) "" else "$folder/") + if (wide) "wide/" else ""

// Both orientations of a city share one image and crop it in the renderer.
internal fun Scene.lightPath(wide: Boolean, exposure: Exposure) =
    folderPath(wide && !isCity) + exposure.file + ".avif"

// Only the offshore array has separate placements for the wider camera.
internal fun Scene.turbineTable(wide: Boolean) =
    folderPath(wide && this == Scene.OFFSHORE) + "turbines.csv"

internal fun Scene.turbineHubs(context: Context, wide: Boolean): FloatArray =
    context.openScene(turbineTable(wide)).bufferedReader().useLines { lines ->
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
private fun Bitmap.drawRotors(hubs: FloatArray, camera: SceneCamera, exposure: Exposure, scene: Scene) {
    val offshore = scene == Scene.OFFSHORE
    val canvas = android.graphics.Canvas(this)
    canvas.translate(width / 2f, height / 2f)
    canvas.scale(width / camera.span, -height / camera.rise)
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
        val right = hubs[i]
        val forward = hubs[i + 1]
        val elevation = hubs[i + 2]
        val cx = camera.x(right, forward, elevation)
        val cy = camera.y(forward, elevation)
        val radius = hubs[i + 3]
        val r = radius * camera.scale(forward, elevation)
        if (offshore) {
            val depth = ((forward - 3f) / 323f).coerceIn(0f, 1f)
            paint.alpha = (255f * (1f - .63f * depth * depth * depth)).roundToInt()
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
                val uWorld = right + radius * (.809f * x - .588f * z)
                val dWorld = forward - radius * (.588f * x + .809f * z)
                val height = elevation + radius * y
                blade.lineTo(camera.x(uWorld, dWorld, height), camera.y(dWorld, height))
            }
            for (j in 0..16) edge(j / 16f, -1f)
            for (j in 16 downTo 0) edge(j / 16f, 1f)
            blade.close()
            canvas.drawPath(blade, paint)
        }
        canvas.restore()
    }
}

internal fun Scene.route(context: Context, wide: Boolean) =
    context.openScene(folderPath(wide && !isCity) + "actor.path").use { SceneRoute(it) }

internal fun Scene.vehicle(context: Context, exposure: Exposure, wide: Boolean, mutable: Boolean = false): Bitmap =
    context.openScene(folderPath(wide && !isCity) + "actor_${exposure.file}.webp").use {
        val options = BitmapFactory.Options().apply { inMutable = mutable }
        checkNotNull(BitmapFactory.decodeStream(it, null, options))
    }

// The railing crosses the wheels in the resting pose too. Map its mask
// to the vehicle bitmap only, before compositing onto the gallery still.
private fun Bitmap.behindBridge(context: Context, source: String, camera: SceneCamera, rect: FloatArray) {
    val rgb = context.openScene(source).use { InflaterInputStream(it).use { stream -> stream.readBytes() } }
    for (i in 0 until 480 * 1024) rgb[i] = rgb[3 * i + 2]
    val mask = createBitmap(480, 1024, Bitmap.Config.ALPHA_8)
    mask.copyPixelsFromBuffer(ByteBuffer.wrap(rgb))
    val w = width * camera.span / rect[2]
    val h = height * camera.rise / rect[3]
    val x = -w * (.5f + rect[0] / camera.span)
    val y = -h * (.5f - rect[1] / camera.rise)
    val paint = Paint(Paint.FILTER_BITMAP_FLAG).apply { blendMode = BlendMode.DST_OUT }
    android.graphics.Canvas(this).drawBitmap(mask, null, android.graphics.RectF(x, y, x + w, y + h), paint)
    mask.recycle()
}

// Keep both the gallery cache and the two light maps bounded even when a
// decoder returns a full-resolution AVIF despite the sampling request.
internal fun Context.sceneImage(
    path: String, width: Int, height: Int, sample: Int, mutable: Boolean = false,
): Bitmap {
    val options = BitmapFactory.Options().apply {
        inSampleSize = sample
        inMutable = mutable
    }
    val image = openScene(path).use {
        checkNotNull(BitmapFactory.decodeStream(it, null, options)) { "Invalid image at $path" }
    }
    // Odd dimensions may round either way when decoding quarter-size stills.
    if (image.width in width / sample..(width + sample - 1) / sample &&
        image.height in height / sample..(height + sample - 1) / sample) return image
    return try {
        check(image.width == width && image.height == height) { "Mismatched image at $path" }
        val scaled = Bitmap.createScaledBitmap(image, width / sample, height / sample, true)
        if (mutable && !scaled.isMutable) {
            scaled.copy(Bitmap.Config.ARGB_8888, true).also { scaled.recycle() }
        } else scaled
    } finally {
        image.recycle()
    }
}

// Crop the shared master before upload. The unused part of a city
// would cost an extra 11 MB per light in the portrait GPU texture.
private fun Bitmap.cropCity(wide: Boolean, mutable: Boolean): Bitmap {
    val w = if (wide) width else (width * (21.009f / 42.24f)).roundToInt()
    val h = if (wide) (height * (30.72f / 44.7f)).roundToInt() else height
    val crop = Bitmap.createBitmap(this, (width - w) / 2, (height - h) / 2, w, h)
    if (crop !== this) recycle()
    if (!mutable || crop.isMutable) return crop
    return crop.copy(Bitmap.Config.ARGB_8888, true).also { crop.recycle() }
}

internal fun Scene.texture(
    context: Context,
    exposure: Exposure,
    plants: Boolean,
    sample: Int = 1,
    wide: Boolean = false,
    mutable: Boolean = false,
): Bitmap {
    if (!plants) {
        val path = lightPath(wide, exposure)
        if (!isCity) return if (wide) context.sceneImage(path, 1728, 1536, sample, mutable)
                            else context.sceneImage(path, 1222, 2600, sample, mutable)
        return context.sceneImage(path, 2304, 2438, sample, mutable).cropCity(wide, mutable)
    }

    val folder = folderPath(wide)
    val coverage = context.openScene(folder + "canopy.alpha").use { it.readBytes() }
    val webp = context.openScene(folder + "wind_${exposure.file}.webp").use {
        foregroundWebP(it, coverage)
    }
    val options = BitmapFactory.Options().apply { inSampleSize = sample }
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

// Apply the live shader's upper-sky grade to the still before adding the
// foreground. Otherwise the sky changes colour as soon as the GL view appears.
// Work on the decoder thread in strips, including for a full-size fallback.
private fun Bitmap.tintSky(exposure: Exposure) {
    fun fade(x: Float, lo: Float, hi: Float): Float {
        val t = ((x - lo) / (hi - lo)).coerceIn(0f, 1f)
        return 1f - t * t * (3f - 2f * t)
    }
    val gain = fade(exposure.darkness, .18f, .85f)
    if (gain == 0f) return
    val rows = (height * .295f).roundToInt()
    val pixels = IntArray(width * 32)
    for (start in 0 until rows step 32) {
        val count = minOf(32, rows - start)
        getPixels(pixels, 0, width, 0, start, width, count)
        for (y in 0 until count) {
            val amount = gain * fade((start + y + .5f) / height, .02f, .295f)
            val red = 1f - .15f * amount
            val green = 1f - .064f * amount
            val blue = 1f + .045f * amount
            for (i in y * width until (y + 1) * width) {
                val p = pixels[i]
                val r = (((p shr 16) and 255) * red).roundToInt()
                val g = (((p shr 8) and 255) * green).roundToInt()
                val b = ((p and 255) * blue).roundToInt().coerceAtMost(255)
                pixels[i] = android.graphics.Color.rgb(r, g, b)
            }
        }
        setPixels(pixels, 0, width, 0, start, width, count)
    }
}

// Composite at the requested sample size on the decoder thread. The gallery needs
// a single complete frame per neighbour, including the cropped foreground layer.
private fun Scene.still(context: Context, exposure: Exposure, sample: Int, wide: Boolean): ImageBitmap? =
    try {
        composite(context, exposure, sample, wide)
    } catch (failure: IOException) {
        android.util.Log.w("Hillside", "Missing preview for $name", failure)
        null
    } catch (failure: IllegalStateException) {
        if (failure is kotlinx.coroutines.CancellationException) throw failure
        android.util.Log.w("Hillside", "Could not decode preview for $name", failure)
        null
    } catch (_: OutOfMemoryError) {
        // The still can be our last fallback after a failed GL upload.
        // Keep the cached thumbnail or the plain sky until memory recovers.
        null
    }

private fun Scene.composite(context: Context, exposure: Exposure, sample: Int, wide: Boolean): ImageBitmap {
    if (!SceneStore.of(context).has(this)) return preview(context, exposure, wide).asImageBitmap()
    val frame = texture(context, exposure, false, sample, wide, mutable = true)
    return frame.apply {
        tintSky(exposure)
        if (hasForeground) {
            val plants = texture(context, exposure, true, sample, wide)
            val top = if (wide) 0f else height * .22f
            val bounds = android.graphics.RectF(0f, top, width.toFloat(), height.toFloat())
            android.graphics.Canvas(this).drawBitmap(plants, null, bounds, Paint(Paint.FILTER_BITMAP_FLAG))
            plants.recycle()
        }
        if (hasTurbines || hasVehicle) {
            val camera = context.openScene(folderPath(wide) + "villa.mesh").use { SceneCamera.read(it) }
            if (hasVehicle) {
                val route = route(context, wide)
                route.project(camera, 0f)
                val rect = route.bounds
                val x = width * (.5f + rect[0] / camera.span)
                val y = height * (.5f - rect[1] / camera.rise)
                val bounds = android.graphics.RectF(
                    x, y, x + width * rect[2] / camera.span, y + height * rect[3] / camera.rise,
                )
                val bitmap = vehicle(context, exposure, wide, mutable = isCity)
                if (isCity) bitmap.behindBridge(context, folderPath(wide) + "motion.mask", camera, rect)
                android.graphics.Canvas(this).drawBitmap(bitmap, null, bounds, Paint(Paint.FILTER_BITMAP_FLAG))
                bitmap.recycle()
            }
            if (hasTurbines) drawRotors(turbineHubs(context, wide), camera, exposure, this@composite)
        }
    }.asImageBitmap()
}

// The app ships one small picture by daylight and one by night of every city that Google Play delivers.
internal fun Scene.preview(context: Context, exposure: Exposure, wide: Boolean): Bitmap {
    val path = "previews/" + folder + if (exposure.darkness > .3f) "-night.avif" else ".avif"
    val frame = context.assets.open(path).use { checkNotNull(BitmapFactory.decodeStream(it)) { "Invalid image at $path" } }
    return frame.cropCity(wide, mutable = false)
}

// A gallery owns at most six quarter-size stills. Switching collections can
// reuse a prepared image while the previous renderer is being released.
internal class GalleryStills(
    private val context: Context,
    private val exposure: Exposure,
    private val wide: Boolean,
) {
    // A preview and the pictures that replace it after a download are different entries.
    private val cache = LruCache<Pair<Scene, Boolean>, ImageBitmap>(6)
    private val store = SceneStore.of(context)
    private val locks = Array(Scene.entries.size) { Mutex() }
    private val decoder = Dispatchers.IO.limitedParallelism(2)

    operator fun get(scene: Scene): ImageBitmap? = cache.get(scene to store.has(scene))

    suspend fun load(scene: Scene): ImageBitmap? =
        get(scene) ?: locks[scene.ordinal].withLock {
            // Paging can request the same still just as prefetch starts.
            get(scene) ?: withContext(decoder) {
                val here = store.has(scene)
                scene.still(context, exposure, sample = 4, wide)?.also { cache.put(scene to here, it) }
            }
        }
}

internal val HillsideLight.nearest get() = if (blend < .5f) from else to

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
    // Both the gallery and Frame preview the first dashboard tab.
    pan: () -> Float = { -1f },
) {
    val wide = layout.wide
    val view = remember(scene, wide, layout.aspect) { SceneViewport(scene, wide, layout.aspect) }
    val current by rememberUpdatedState(framing)
    val bias by remember(view) {
        derivedStateOf {
            val frame = current()
            Offset(frame.horizontalBias(view), frame.verticalBias(view))
        }
    }
    val prefs = LocalSettings.current
    val requested = remember(prefs, LocalVersion.current) { AppearancePreferences.usesModel(prefs) }
    val life by LocalLifecycleOwner.current.lifecycle.currentStateAsState()
    // A city that is still at Google Play has nothing but its preview.
    val here = SceneStore.of(LocalContext.current).has(scene)
    // Retain the preview across activity changes. Release a stopped dashboard's
    // EGL window, multisample buffers, mesh and light maps behind the gallery.
    val active = live && here && life.isAtLeast(Lifecycle.State.STARTED)
    val paused = !life.isAtLeast(Lifecycle.State.RESUMED)
    var modelFailed by remember(scene, wide, live, requested) { mutableStateOf(false) }
    val target = requested && !modelFailed
    var displayed by remember(scene, wide, live) { mutableStateOf(target) }
    val model = displayed
    var fallback by remember(scene, wide, live, model) { mutableStateOf(false) }
    var ready by remember(scene, wide, active, model) { mutableStateOf(false) }
    val reveal = remember(scene, wide, live, model) { Animatable(0f) }
    LaunchedEffect(ready, reveal, target) {
        // Only one renderer needs to be resident. Cover its TextureView
        // with the matching preview before replacing its EGL context. A
        // quick second tap can reverse this fade without loading a scene.
        if (model != target) {
            if (ready && !modelFailed) reveal.animateTo(0f, tween(150))
            displayed = target
        } else if (ready) reveal.animateTo(1f, tween(260))
        else reveal.snapTo(0f)
    }
    // Keep the neighbouring still at its starting crop. Settling the pager
    // must not reset an outgoing page or move a still before GL has a frame.
    val approach = remember(scene, wide) {
        Animatable(if (tilt.motionEnabled) 0f else 1f)
    }
    LaunchedEffect(approach, live, ready, fallback, here, tilt.motionEnabled) {
        if (!tilt.motionEnabled) approach.snapTo(1f)
        else if (live && (ready || fallback || !here)) {
            approach.animateTo(1f, tween(if (gallery == null) 1100 else 720, easing = LinearOutSlowInEasing))
        }
    }
    // Only the preview, sky decorations and lightweight renderer are
    // transformed as layers. Zooming a finished model image would soften
    // its railings and masonry, especially at the closest framing.
    val transform = Modifier.graphicsLayer {
        val crop = framing().crop(view, pan(), approach.value, if (model) 0f else reveal.value, tilt.offset)
        scaleX = crop.scale
        scaleY = crop.scale
        translationX = size.width * crop.shift.x
        translationY = size.height * crop.shift.y
    }
    val overlay = if (model) transform else Modifier
    Box(Modifier.fillMaxSize().then(if (model) Modifier else transform)) {
        val exposure = light.nearest
        val context = LocalContext.current
        // Keep one quarter-resolution preview ready for a renderer change.
        // A failed renderer may have run out of memory. Even the larger
        // static fallback stays at half resolution and reuses the preview
        // until the decode succeeds.
        val sample = if (fallback) 2 else 4
        val cache = gallery ?: preload
        val still by
            produceState(cache?.get(scene), scene, wide, exposure, sample, here) {
                val next = if (!fallback && cache != null) cache.load(scene)
                else withContext(Dispatchers.IO) { scene.still(context, exposure, sample, wide) }
                if (next != null) value = next
            }
        if (onSceneDrawn != null && still != null && LocalFirstFrame.current) LaunchedEffect(scene) {
            withFrameNanos {}
            onSceneDrawn()
        }
        val arriving by remember(approach, reveal) {
            derivedStateOf { approach.value < .47f || reveal.value < 1f }
        }
        if (!ready || arriving || fallback) {
            Box(
                Modifier.fillMaxSize().then(overlay)
                    .background(if (light.darkSky) Color(0xff102856) else Color(0xffb7c7de))
            ) {
                // Fade only from a preview to the pictures that have just been downloaded.
                val waited = remember(scene) { !here }
                Crossfade(still, animationSpec = if (waited) tween(420) else snap(), label = "Scene still") { image ->
                    if (image != null) Image(
                        image,
                        null,
                        Modifier.fillMaxSize(),
                        BiasAbsoluteAlignment(bias.x, bias.y),
                        ContentScale.Crop,
                    )
                }
            }
        }
        if (active && !fallback) key(scene, wide, model) {
            // A fast off/on can reverse the fade and keep the same View.
            // Its callbacks must still target the current preference state.
            val onFailure by rememberUpdatedState<() -> Unit> {
                if (model) {
                    modelFailed = true
                    android.widget.Toast.makeText(context, R.string.scenes_fallback, android.widget.Toast.LENGTH_SHORT).show()
                } else fallback = true
            }
            AndroidView(
                factory = { context ->
                    HillsideView(context, scene, wide, model, modelFailed, { ready = it }) { onFailure() }
                },
                update = {
                    val angle = pan()
                    val frame = current()
                    val crop = if (model) frame.crop(view, angle, approach.value) else SceneCrop(bias)
                    val eye = frame.eye(view, tilt.offset) * approach.value
                    it.show(light, angle, crop, eye, paused, tilt.motionEnabled)
                },
                modifier =
                    Modifier.fillMaxSize().graphicsLayer {
                        // The TextureView needs a draw to deliver its first-frame callback.
                        alpha = if (ready) minOf(reveal.value, approach.value / .47f).coerceAtLeast(.01f) else .01f
                    },
            )
        }
        if (skyAlpha > 0f && live && !wide && !paused && tilt.motionEnabled) {
            Box(Modifier.matchParentSize().then(overlay).graphicsLayer { alpha = skyAlpha }) {
                SkyMotion(light.darkness, LocalLifecycleOwner.current.lifecycle, view, bias)
            }
        }
    }
}

private data class Star(val x: Float, val y: Float, val radius: Float, val phase: Float)

/** Place decorations in the upper sky, following the same crop as the baked scene. */
@Composable
private fun SkyMotion(darkness: Float, lifecycle: Lifecycle, view: SceneViewport, bias: Offset) {
    val span = 1f + 2 * view.marginX
    val rise = 1f + 2 * view.marginY
    val left = (1f + bias.x) * view.marginX
    val top = (1f + bias.y) * view.marginY
    val skyHeight = .28f * rise - top
    if (skyHeight <= 0f) return
    val stars = remember {
        val rng = Random(54)
        List(66) {
            Star(
                rng.nextFloat(),
                rng.nextFloat() * .215f,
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
            val start = android.os.SystemClock.uptimeMillis() - (time * 1000).toLong()
            while (true) {
                time = (android.os.SystemClock.uptimeMillis() - start) * .001f
                when {
                    night -> delay(50L)
                    time % 34f >= 18f -> delay(500L)
                    else -> delay(33L)
                }
            }
        }
    }
    val wing = remember { Path() }
    Canvas(Modifier.fillMaxWidth().fillMaxHeight(skyHeight).graphicsLayer()) {
        val seconds = time
        if (exposure > .4f) {
            for (star in stars) {
                val pulse = sin(star.phase + seconds * (.54f + star.radius))
                drawCircle(
                    Color.White.copy(alpha = (exposure - .4f) * (.77f + .43f * pulse)),
                    star.radius.dp.toPx(),
                    Offset(size.width * (star.x * span - left), size.height * (star.y * rise - top) / skyHeight),
                )
            }
        }
        if (exposure < .7f && seconds % 34f < 18f) {
            val flight = (seconds % 34f) / 18f
            for (i in 0..2) {
                val x = flight * 1.48f - .14f - i * .098f
                val y =
                    .213f +
                        .036f * sin(x * PI.toFloat()) +
                        .009f * sin(x * 6.28f + i * 1.39f) +
                        .004f * i
                if (x in -.03f..1.03f) {
                    drawSwift(
                        wing,
                        x * span - left,
                        (y * rise - top) / skyHeight,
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
