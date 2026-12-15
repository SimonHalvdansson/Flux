package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.InflaterInputStream
import org.json.JSONArray
import org.junit.Assert.*
import org.junit.Test

class SceneAssetsTest {
    private val assets = File("src/main/assets")

    @Test
    fun studioAndAndroidExposeTheSameScenesAndCollections() {
        val catalog = JSONArray(File("../viewer/catalog.json").readText())
        val scenes = Scene.entries.associateBy { it.folder.ifEmpty { "alpine" } }
        assertEquals(Scene.entries.size, scenes.size)
        val ids = List(catalog.length()) { catalog.getJSONObject(it).getString("id") }
        assertEquals(scenes.keys.toList(), ids)
        repeat(catalog.length()) { i ->
            val entry = catalog.getJSONObject(i)
            val id = entry.getString("id")
            val scene = scenes.getValue(id)
            assertEquals(id, entry.optBoolean("water"), scene.hasWater)
            assertEquals(id, entry.optDouble("landscapeBias", .045).toFloat(), scene.landscapeBias, .0001f)
            assertEquals(id, entry.optDouble("portraitBias", -.78).toFloat(), scene.portraitBias, .0001f)
            assertTrue(id, kotlin.math.abs(scene.portraitBias) + .057f < 1f)
            assertEquals(id, entry.optString("collection") == "Cities", scene.isCity)
        }
    }

    @Test
    fun bothCamerasHaveTheMeshesAndShorelinesUsedByTheRenderer() {
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val folder = assets.resolve(scene.folderPath(wide))
            val mesh = folder.resolve("villa.mesh")
            val data = ByteBuffer.wrap(mesh.readBytes()).order(ByteOrder.LITTLE_ENDIAN)
            assertEquals(mesh.path, 0x32584c46, data.int)
            val vertices = data.int
            val indices = data.int
            assertTrue(mesh.path, vertices in 1..65535 && indices > 0 && indices % 3 == 0)
            assertEquals(mesh.path, vertices * 8 + indices * 2, data.remaining())
            data.position(data.position() + vertices * 8)
            assertTrue(mesh.path, (0 until indices).all { (data.short.toInt() and 0xffff) < vertices })
            if (scene.hasForeground) {
                val canopy = folder.resolve("canopy.mesh")
                val grid = ByteBuffer.wrap(canopy.readBytes()).order(ByteOrder.LITTLE_ENDIAN)
                val columns = grid.short + 1
                val rows = grid.short + 1
                assertTrue(canopy.path, columns * rows in 1..65535)
                assertEquals(canopy.path, columns * rows, grid.remaining())
                val depth = grid.array()
                assertTrue(canopy.path, (4 until depth.size).any { depth[it] == Byte.MIN_VALUE })
                assertTrue(canopy.path, (4 until depth.size).any { depth[it] != Byte.MIN_VALUE })
            }
            scene.motionMask?.let { filename ->
                val mask = folder.resolve(filename)
                val values = InflaterInputStream(mask.inputStream()).use { it.readBytes() }
                val channels = if (scene.isCity) 2 else 1
                assertEquals(mask.path, 480 * 1024 * channels, values.size)
                assertEquals(mask.path, scene.hasWater, (values.indices step channels).any { values[it] == (-1).toByte() })
                if (scene == Scene.HYDRO) {
                    assertTrue(mask.path, values.any { it.toInt() == 108 })
                    assertTrue(mask.path, values.any { it.toInt() in 1..107 })
                }
                if (scene.isCity && !scene.hasWater) {
                    assertTrue(mask.path, (1 until values.size step 2).any { values[it] != 0.toByte() })
                }
            }
        }
    }

    @Test
    fun lightingAndSharedCoverageDecodeToTheExpectedContainers() {
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val folder = assets.resolve(scene.folderPath(wide))
            val coverage = if (scene.hasForeground) folder.resolve("canopy.alpha").readBytes() else null
            for (exposure in Exposure.entries) {
                val image = assets.resolve(scene.lightPath(wide, exposure))
                if (scene.isCity && wide) {
                    assertFalse(folder.resolve("${exposure.file}.avif").exists())
                    assertEquals(assets.resolve(scene.lightPath(false, exposure)), image)
                    continue
                }
                val header = image.inputStream().use { it.readNBytes(1024) }
                assertEquals(image.path, "ftypavif", header.decodeToString(4, 12))
                // The primary item's spatial extents are big-endian in the AVIF container.
                val meta = ByteBuffer.wrap(header)
                val ispe = (0..header.size - 16).first { meta.getInt(it) == 0x69737065 }
                val expected = when {
                    scene.isCity -> 2304 to 2438
                    wide -> 1728 to 1536
                    else -> 1222 to 2600
                }
                assertEquals(image.path, expected.first, meta.getInt(ispe + 8))
                assertEquals(image.path, expected.second, meta.getInt(ispe + 12))
                if (coverage == null) continue
                val file = folder.resolve("wind_${exposure.file}.webp")
                val restored = file.inputStream().use { foregroundWebP(it, coverage) }
                val bytes = ByteBuffer.wrap(restored).order(ByteOrder.LITTLE_ENDIAN)
                assertEquals(file.path, "RIFF", restored.decodeToString(0, 4))
                assertEquals(file.path, restored.size - 8, bytes.getInt(4))
                assertEquals(file.path, "WEBPVP8X", restored.decodeToString(8, 16))
                assertEquals(file.path, "ALPH", restored.decodeToString(30, 34))
                val alphaSize = bytes.getInt(34)
                val pic = 38 + alphaSize + alphaSize % 2
                assertEquals(file.path, "VP8 ", restored.decodeToString(pic, pic + 4))
                assertEquals(file.path, coverage.size + 12, pic)
                val width = if (wide) 1728 else 1222
                val height = if (wide) 1536 else 2028
                fun dimension(offset: Int) = (bytes.getInt(offset) and 0xffffff) + 1
                assertEquals(file.path, width, dimension(24))
                assertEquals(file.path, height, dimension(27))
                assertEquals(file.path, width, bytes.getShort(pic + 14).toInt())
                assertEquals(file.path, height, bytes.getShort(pic + 16).toInt())
            }
        }
    }

    @Test
    fun turbineTablesContainPositionsAndPositiveRadiiForBothCameras() {
        for (scene in Scene.entries.filter { it.hasTurbines }) for (wide in listOf(false, true)) {
            val table = assets.resolve(scene.turbineTable(wide))
            val rows = table.readLines().filter { it.isNotBlank() }
            assertTrue(table.path, rows.isNotEmpty())
            for (row in rows) {
                val hub = row.split(',').map { it.toFloat() }
                assertEquals(table.path, 4, hub.size)
                assertTrue(table.path, hub.all { it.isFinite() } && hub.last() > 0f)
                if (wide) {
                    // Check the full swept area at the narrow end of the landscape range.
                    // The visible height before the 3.5% overscan is span / aspect.
                    val visible = 34.56f * 9 / 21
                    val centre = scene.landscapeBias * (30.72f - visible) / 2
                    val hubY = .985703f * (hub[2] - 3.76f) + .168489f * hub[1]
                    val edge = kotlin.math.abs(hubY - centre) + hub.last()
                    assertTrue("Clipped rotor in ${table.path} at $row", edge < visible / (2 * 1.035f))
                }
            }
        }
    }
}
