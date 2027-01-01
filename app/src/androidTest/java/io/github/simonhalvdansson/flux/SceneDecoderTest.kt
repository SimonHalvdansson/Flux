package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.content.Context
import androidx.test.platform.app.InstrumentationRegistry
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import java.io.DataInputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Exercise the native decoder and the actual packaged assets, including reconstructed WebP.
 * Cities from Google Play are only covered when the APK holds them, see -Pscenes in scenes/README.md.
 */
class SceneDecoderTest {
    private fun scenes(context: Context) = Scene.entries.filter { SceneStore.of(context).has(it) }

    @Test
    fun galleryAndPrefetchShareTheSameCompleteStill() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        for (wide in listOf(false, true)) {
            val cache = GalleryStills(context, Exposure.SUNSET, wide)
            // Cover the three paths for stills with rotors, transparency and city crops.
            for (scene in listOf(Scene.OFFSHORE, Scene.WIND, Scene.OSLO)) {
                val (prefetch, page) = List(2) { async { checkNotNull(cache.load(scene)) } }.awaitAll()
                assertSame(prefetch, page)
                assertSame(page, cache[scene])
                val aspect = if (!wide) .47f else if (scene.isCity) 1.375f else 1.125f
                assertEquals(aspect, page.width.toFloat() / page.height, .01f)
            }
        }
    }

    @Test
    fun sampledModelMapsFitTheirHalfResolutionUpload() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        for (scene in scenes(context)) {
            for (path in setOf(scene.modelPath(false), scene.modelPath(true))) {
                val header = ByteBuffer.allocate(24).order(ByteOrder.LITTLE_ENDIAN)
                context.openScene(path + "mesh.bin").use { DataInputStream(it).readFully(header.array()) }
                val width = header.getInt(16)
                val height = header.getInt(20)
                val bitmap = context.sceneImage(path + "evening.avif", width, height, 2)
                try {
                    assertEquals(path, width / 2, bitmap.width)
                    assertEquals(path, height / 2, bitmap.height)
                } finally {
                    bitmap.recycle()
                }
            }
        }
    }

    @Test
    fun citiesFromGooglePlayShowTheirPreview() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        for (scene in Scene.entries - scenes(context).toSet()) {
            // Two files per city, and both crops.
            for ((phase, wide) in listOf(Exposure.SUNSET to false, Exposure.NIGHT to true)) {
                val preview = scene.preview(context, phase, wide)
                try {
                    assertEquals(scene.name, if (wide) 1.375f else .47f, preview.width.toFloat() / preview.height, .01f)
                } finally {
                    preview.recycle()
                }
            }
        }
    }

    @Test
    fun allExposuresDecodeWithTheExpectedProjection() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        for (scene in scenes(context)) for (wide in listOf(false, true)) {
            val (width, height) = when {
                scene.isCity && wide -> 2304 to 1676
                scene.isCity -> 1146 to 2438
                wide -> 1728 to 1536
                else -> 1222 to 2600
            }
            for (phase in Exposure.entries) {
                val name = scene.lightPath(wide, phase)
                val base = scene.texture(context, phase, plants = false, wide = wide)
                try {
                    assertEquals(name, width, base.width)
                    assertEquals(name, height, base.height)
                } finally {
                    base.recycle()
                }
                if (!scene.hasForeground) continue
                val front = scene.texture(context, phase, plants = true, wide = wide)
                try {
                    assertEquals(name, width, front.width)
                    assertEquals(name, if (wide) height else 2028, front.height)
                    assertTrue(name, front.hasAlpha() && front.isPremultiplied)
                } finally {
                    front.recycle()
                }
            }
        }
    }
}
