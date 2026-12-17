package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.InflaterInputStream
import kotlin.math.abs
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
            assertEquals(id, entry.optBoolean("vehicle"), scene.hasVehicle)
            assertEquals(id, entry.optDouble("landscapeBias", .045).toFloat(), scene.landscapeBias, .0001f)
            assertEquals(id, entry.optDouble("portraitBias", -.78).toFloat(), scene.portraitBias, .0001f)
            assertTrue(id, kotlin.math.abs(scene.portraitBias) + .057f < 1f)
            assertEquals(id, entry.optString("collection", "Energy"), scene.group.name)
        }
    }

    @Test
    fun bothCamerasHaveTheMeshesAndShorelinesUsedByTheRenderer() {
        val catalog = JSONArray(File("../viewer/catalog.json").readText())
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val folder = assets.resolve(scene.folderPath(wide))
            val mesh = folder.resolve("villa.mesh")
            val data = ByteBuffer.wrap(mesh.readBytes()).order(ByteOrder.LITTLE_ENDIAN)
            val camera = SceneCamera.read(data)
            val entry = catalog.getJSONObject(scene.ordinal)
            val span = if (!wide) 21.009f else if (scene.isCity) 42.24f else 34.56f
            val rise = if (wide) 30.72f else 44.7f
            assertEquals(mesh.path, span * 1.08f, camera.span, .001f)
            assertEquals(mesh.path, rise * 1.08f, camera.rise, .001f)
            assertEquals(mesh.path, entry.getDouble("perspectiveDistance").toFloat(), camera.focal, .001f)
            assertEquals(mesh.path, 1f, camera.cosine * camera.cosine + camera.sine * camera.sine, .0001f)
            val count = (camera.columns + 1) * (camera.rows + 1)
            assertTrue(mesh.path, count in 1..65535)
            assertEquals(mesh.path, count * 2, data.remaining())
            val skip = camera.skyRowsToSkip(data)
            assertTrue(mesh.path, skip in 0 until camera.rows)
            if (skip > 0) {
                for (i in 0 until (skip + 2) * (camera.columns + 1))
                    assertEquals(mesh.path, 25_000, data.getShort(data.position() + i * 2).toInt())
            }
            var near = Float.MAX_VALUE
            var far = 0f
            repeat(count) {
                val depth = (data.short.toInt() and 0x7fff) * .02f
                near = minOf(near, depth)
                far = maxOf(far, depth)
            }
            assertTrue("${mesh.path} has no useful depth ($near to $far)", near > 0 && far - near > 10)
            if (scene.hasForeground) {
                val canopy = folder.resolve("canopy.mesh")
                val grid = ByteBuffer.wrap(canopy.readBytes()).order(ByteOrder.LITTLE_ENDIAN)
                val columns = grid.short + 1
                val rows = grid.short + 1
                assertTrue(canopy.path, columns * rows in 1..65535)
                assertEquals(canopy.path, columns * rows * 2, grid.remaining())
                var covered = 0
                repeat(columns * rows) {
                    val depth = grid.short.toInt()
                    assertTrue(canopy.path, depth >= 0)
                    if (depth > 0) covered++
                }
                assertTrue(canopy.path, covered in 1 until columns * rows)
            }
            scene.motionMask?.let { filename ->
                val mask = folder.resolve(filename)
                val values = InflaterInputStream(mask.inputStream()).use { it.readBytes() }
                val channels = scene.motionChannels
                assertEquals(mask.path, 480 * 1024 * channels, values.size)
                assertEquals(mask.path, scene.hasWater, (values.indices step channels).any { values[it] == (-1).toByte() })
                if (scene == Scene.HYDRO) {
                    assertTrue(mask.path, (values.indices step 2).any { values[it].toInt() == 108 })
                    assertTrue(mask.path, (values.indices step 2).any { values[it].toInt() in 1..107 })
                    assertTrue(mask.path, (1 until values.size step 2).any { values[it].toInt() == -1 })
                }
                if (channels == 3) {
                    val lit = (2 until values.size step 3).count { values[it].toInt() == -1 }
                    if (scene == Scene.PARIS) assertTrue(mask.path, lit in 30..136)
                    else assertTrue(mask.path, lit in 1 until 480 * 1024)
                }
                if (scene.isCity && !scene.hasWater) {
                    assertTrue(mask.path, (1 until values.size step 2).any { values[it] != 0.toByte() })
                }
            }
        }
    }

    @Test
    fun tiltedSurfacesStayUprightAtBothEndsOfTheTabAnimation() {
        // A triangle's projected area is affine in the horizontal and vertical
        // eye shifts. Its worst case occurs at one of the four tilt corners.
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val mesh = assets.resolve(scene.folderPath(wide) + "villa.mesh")
            val data = ByteBuffer.wrap(mesh.readBytes())
            val camera = SceneCamera.read(data)
            val stride = camera.columns + 1
            val dx = camera.span / camera.columns
            val dy = camera.rise / camera.rows
            val travel = FloatArray(stride * (camera.rows + 1)) { i ->
                val x = i % stride
                val y = i / stride
                val margin = minOf(minOf(x, camera.columns - x) * dx, minOf(y, camera.rows - y) * dy)
                val u = (margin / .65f).coerceIn(0f, 1f)
                val edge = u * u * (3f - 2f * u)
                val depth = (data.short.toInt() and 0x7fff) * .02f
                (12f * camera.focal * (1f / depth - 1f / 500f)).coerceIn(0f, 24f) * edge
            }
            val maxX = (SceneCamera.TILT_X + 1.011f * SceneCamera.TAB_X) * scene.parallaxScale
            val maxY = SceneCamera.TILT_Y * scene.parallaxScale
            fun area(i: Int, step: Int) = 1f -
                abs(travel[i + step] - travel[i]) * maxX / dx -
                abs(travel[i + step * stride] - travel[i]) * maxY / dy
            var minimum = 1f
            for (y in 0 until camera.rows) for (x in 0 until camera.columns) {
                val i = y * stride + x
                minimum = minOf(minimum, area(i, 1), area(i + stride + 1, -1))
            }
            assertTrue("${mesh.path} folds at full tilt ($minimum)", minimum > 0f)
        }
    }

    @Test
    fun priorityLandmarksClearTheTimeAndChartOnTheReferencePhone() {
        // The dashboard reference is 810 × 1818. Test the settled default lens
        // against real points from the Blender builders, in camera-axis metres.
        val frame = SceneFraming.Standard
        val aspect = 810f / 1818f
        fun landmark(scene: Scene, x: Float, d: Float, z: Float) {
            val camera = assets.resolve(scene.folderPath(false) + "villa.mesh")
                .inputStream().use { SceneCamera.read(it) }
            val scale = frame.scale(false) / camera.rise
            val u = .5f + camera.x(x, d, z) * scale / aspect
            val v = .5f - camera.y(d, z) * scale + frame.y(scene, false)
            assertTrue("$scene at ($u, $v)", u in 0.03f..0.97f && v in 0.323f..0.607f)
        }
        // Mast and foot of the Eiffel Tower, Saltire and Edinburgh's ramparts.
        landmark(Scene.PARIS, 0f, 196.5f, 32.693f)
        landmark(Scene.PARIS, 0f, 196.5f, 0f)
        landmark(Scene.EDINBURGH, -2.27f, 12.72f, 13.26f)
        landmark(Scene.EDINBURGH, 2.36f, 8.91f, 7.41f)
        // Cross on the Berliner Dom and the wheels passing below it.
        landmark(Scene.BERLIN, .63f, -7.06f, 10.5f)
        landmark(Scene.BERLIN, 0f, -23.61f, .51f)
        landmark(Scene.CSP, 0f, 0f, 13.518f)
        landmark(Scene.CSP, 0f, 0f, -.9f)
        // Both ends of each battery row, rotated with the panel field.
        val c = kotlin.math.cos(.581f)
        val s = kotlin.math.sin(.581f)
        for (x in listOf(-5.42f, -.88f)) for (y in listOf(-9.76f, 9.68f)) {
            landmark(Scene.SOLAR, c * x + s * y, c * y - s * x, 3.86f)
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
    fun trafficAndServiceBoatFollowACompleteLoopInAllLightStates() {
        for (scene in Scene.entries.filter { it.hasVehicle }) for (wide in listOf(false, true)) {
            val source = assets.resolve(scene.folderPath(wide && !scene.isCity))
            val camera = assets.resolve(scene.folderPath(wide) + "villa.mesh")
                .inputStream().use { SceneCamera.read(it) }
            val route = source.resolve("actor.path").inputStream().use { SceneRoute(it) }
            val boat = scene == Scene.OFFSHORE
            route.project(camera, 0f, boat)
            val initial = route.bounds.copyOf()
            assertTrue(initial.all { it.isFinite() } && initial[2] > 0 && initial[3] > 0)
            if (!wide) {
                val frame = SceneFraming.Standard
                val scale = frame.scale(false) / camera.rise
                val top = .5f - initial[1] * scale + frame.y(scene, false)
                assertTrue("$scene vehicle behind the dashboard", top > .32f && top + initial[3] * scale < .607f)
            }
            route.project(camera, route.seconds * .25f, boat)
            assertTrue(kotlin.math.abs(initial[0] - route.bounds[0]) > 1f)
            route.project(camera, route.seconds, boat)
            assertArrayEquals(initial, route.bounds, .0001f)
            for (exposure in Exposure.entries) {
                val path = source.resolve("actor_${exposure.file}.webp")
                val header = path.inputStream().use { it.readNBytes(30) }
                assertEquals(path.path, "WEBPVP8X", header.decodeToString(8, 16))
                assertNotEquals(path.path, 0, header[20].toInt() and 16)
            }
        }
    }

    @Test
    fun vehiclesOnlyWrapOutsideTheViewOrBehindTheBridge() {
        for (scene in Scene.entries.filter { it.hasVehicle }) for (wide in listOf(false, true)) {
            val folder = assets.resolve(scene.folderPath(wide))
            val camera = folder.resolve("villa.mesh").inputStream().use { SceneCamera.read(it) }
            val route = assets.resolve(scene.folderPath(wide && !scene.isCity) + "actor.path")
                .inputStream().use { SceneRoute(it) }
            val boat = scene == Scene.OFFSHORE
            val mask = if (!scene.isCity) null else
                InflaterInputStream(folder.resolve("motion.mask").inputStream()).use { it.readBytes() }

            // Test the whole rectangle, including the adjacent texels sampled
            // by the shader. London resets inside the two stone towers.
            fun hidden(rect: FloatArray): Boolean {
                val x = .5f + rect[0] / camera.span
                val right = x + rect[2] / camera.span
                if (right <= 0f || x >= 1f) return true
                if (mask == null) return false
                val y = .5f - rect[1] / camera.rise
                val bottom = y + rect[3] / camera.rise
                val columns = (x * 480 - .5f).toInt().coerceAtLeast(0)..(right * 480 + .5f).toInt().coerceAtMost(479)
                val rows = (y * 1024 - .5f).toInt().coerceAtLeast(0)..(bottom * 1024 + .5f).toInt().coerceAtMost(1023)
                return rows.all { j -> columns.all { i -> mask[3 * (j * 480 + i) + 2] == 255.toByte() } }
            }

            // Time zero is the resting pose partway along the path. Find the
            // actual wrap and check the frames on both sides of it. A jump
            // exceeds one vehicle length even on the widest camera.
            route.project(camera, 0f, boat)
            val previous = route.bounds.copyOf()
            var wraps = 0
            for (i in 1..1024) {
                route.project(camera, route.seconds * i / 1024, boat)
                if (abs(previous[0] - route.bounds[0]) > previous[2]) {
                    assertTrue(folder.path, hidden(previous) && hidden(route.bounds))
                    wraps++
                }
                route.bounds.copyInto(previous)
            }
            assertEquals(folder.path, 1, wraps)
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
                    // Sweep the twisted tip in the actual rotor plane at a 21:9 crop.
                    val camera = assets.resolve(scene.folderPath(true) + "villa.mesh")
                        .inputStream().use { SceneCamera.read(it) }
                    val visible = camera.span * 9 / 21
                    val centre = scene.landscapeBias * (camera.rise - visible) / 2
                    val limit = visible / (2 * SceneFraming.Standard.scale(true))
                    for (degrees in 0 until 360) {
                        val theta = Math.toRadians(degrees.toDouble())
                        val c = kotlin.math.cos(theta).toFloat()
                        val s = kotlin.math.sin(theta).toFloat()
                        val d = hub[1] - hub[3] * (.588f * (.046f * c - s) + .809f * .055f)
                        val z = hub[2] + hub[3] * (.046f * s + c)
                        val edge = kotlin.math.abs(camera.y(d, z) - centre)
                        assertTrue("Clipped rotor in ${table.path} at $row", edge < limit)
                    }
                }
            }
        }
    }
}
