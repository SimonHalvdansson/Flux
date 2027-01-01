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
    private val assets = SceneFiles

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
            assertEquals(id, entry.optDouble("landscapeShift", -.04).toFloat(), scene.landscapeShift, .0001f)
            assertTrue(id, kotlin.math.abs(scene.landscapeShift) <= .06f)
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
                    // The first visible row is just below the gate. Foam
                    // covers the last few centimetres of the fall.
                    assertTrue(mask.path, (1 until values.size step 2).any { values[it].toInt() in 1..36 })
                    assertTrue(mask.path, (1 until values.size step 2).any { (values[it].toInt() and 255) in 228..254 })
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
    fun priorityLandmarksClearTheTimeAndChartOnTallAndShortPhones() {
        // Test the settled default lens of the two dashboard layouts
        // against real points from the Blender builders, in camera-axis metres.
        val frame = SceneFraming.Standard
        fun landmark(scene: Scene, x: Float, d: Float, z: Float) {
            val camera = assets.resolve(scene.folderPath(false) + "villa.mesh")
                .inputStream().use { SceneCamera.read(it) }
            for (aspect in listOf(810f / 1818f, 720f / 1280f)) {
                val view = SceneViewport(scene, false, aspect)
                val scale = frame.scale(view)
                val width = camera.span / (1f + 2f * view.marginX)
                val height = camera.rise / (1f + 2f * view.marginY)
                val u = .5f + (camera.x(x, d, z) / width - frame.horizontalBias(view) * view.marginX) * scale + frame.x(view)
                val v = .5f - (camera.y(d, z) / height + frame.verticalBias(view) * view.marginY) * scale + frame.y(view)
                assertTrue("$scene on $aspect at ($u, $v)", u in 0.03f..0.97f && v in 0.323f..0.607f)
            }
        }
        // Roof panels and front steps of the two houses.
        landmark(Scene.ALPINE, 1.71900f, 4.90706f, 7.06609f)
        landmark(Scene.ALPINE, -.21503f, -.72482f, 0f)
        landmark(Scene.CITY, -.3919f, -1.14998f, 8.573f)
        landmark(Scene.CITY, 3.24499f, -2.0675f, .081f)
        // Rooflines and entrances across the village, polder, Tuscan
        // farmhouse, loch and tiled Portuguese house.
        landmark(Scene.VINEYARD, 0f, 0f, 11.26f)
        landmark(Scene.VINEYARD, 1.9005f, -3.4285f, 1.16f)
        landmark(Scene.POLDER, -2.1152f, 1.555f, 6.55f)
        landmark(Scene.POLDER, 0.8516f, -3.8716f, 1.45f)
        landmark(Scene.TUSCANY, 1.08f, 0.31f, 7.39f)
        landmark(Scene.TUSCANY, 2.9557f, -3.4032f, 1.23f)
        landmark(Scene.LOCH, 2.2505f, 1.8254f, 5.96f)
        landmark(Scene.LOCH, 3.961f, -0.2009f, 1.579f)
        landmark(Scene.AZULEJO, 0.138f, 0.184f, 9.94f)
        landmark(Scene.AZULEJO, 1.7266f, -2.7358f, 1.78f)
        // Each wave converter's middle hinge and the tops of both
        // hydrogen tanks, down to the front of the middle electrolyser.
        landmark(Scene.WAVE, 0.31f, -1.36f, 0.384f)
        landmark(Scene.WAVE, -1.72f, 31f, 0.327f)
        landmark(Scene.WAVE, -3.32f, 73f, 0.318f)
        landmark(Scene.HYDROGEN, 0.8819f, 3.9434f, 5.84f)
        landmark(Scene.HYDROGEN, 5.4946f, 0.8214f, 5.84f)
        landmark(Scene.HYDROGEN, -4.6507f, -2.6966f, 0.926f)
        // Wind farm hubs, the first offshore hub and the moored boat.
        landmark(Scene.WIND, 3.65f, -.68f, 7.25f)
        landmark(Scene.WIND, -3.86f, 13.2f, 6.41f)
        landmark(Scene.WIND, -12.74f, 27.4f, 5.68f)
        landmark(Scene.OFFSHORE, 1.7f, -12f, 6.36f)
        landmark(Scene.OFFSHORE, -2.31f, -18.5f, 0f)
        // Digester domes, yard, steam vent and hall.
        landmark(Scene.BIOGAS, -3.68f, -1.64f, 5.777f)
        landmark(Scene.BIOGAS, 4.42f, 5.97f, 5.35f)
        landmark(Scene.BIOGAS, -3.68f, -7.21f, -1.65f)
        landmark(Scene.GEOTHERMAL, .17f, 9.26f, 4.12f)
        landmark(Scene.GEOTHERMAL, 6.94f, .24f, .23f)
        // White cutter's mast and waterline on Nyhavn.
        landmark(Scene.COPENHAGEN, -5.11609f, -10.08115f, 20.96f)
        landmark(Scene.COPENHAGEN, -3.13976f, -6.91798f, -2.46f)
        // Mast and foot of the Eiffel Tower, Saltire and Edinburgh's ramparts.
        landmark(Scene.PARIS, 0f, 196.5f, 32.693f)
        landmark(Scene.PARIS, 0f, 196.5f, 0f)
        landmark(Scene.EDINBURGH, -2.09413f, 12.93817f, 13.26f)
        landmark(Scene.EDINBURGH, 1.57387f, 8.19488f, 7.41f)
        // The tram, the Opera House roof, the canal arch and both Zürich spires.
        landmark(Scene.LISBON, -.06356f, -11.45456f, .04964f)
        landmark(Scene.LISBON, .66364f, -7.38905f, 2.26714f)
        landmark(Scene.OSLO, 4.89f, 9.76f, 8.02f)
        landmark(Scene.OSLO, -2.05f, -14.68f, -.68f)
        landmark(Scene.AMSTERDAM, 7.626f, 19.06f, 5.694f)
        landmark(Scene.AMSTERDAM, -.39f, -15.34f, 2.17f)
        landmark(Scene.AMSTERDAM, -.39f, -15.34f, -1.5f)
        landmark(Scene.ZURICH, -6.8674f, -8.751f, 12.87f)
        landmark(Scene.ZURICH, 7.487f, -6.71f, 12.1505f)
        landmark(Scene.ZURICH, 2.6514f, 16.4497f, 1.669f)
        // The crest and the foot of the front pier on the Colosseum.
        landmark(Scene.ROME, -6.07142f, 5.3364f, 4.76303f)
        landmark(Scene.ROME, .64535f, -6.5101f, -1.19f)
        // Cross on the Berliner Dom and the wheels passing below it.
        landmark(Scene.BERLIN, .63f, -7.06f, 10.5f)
        landmark(Scene.BERLIN, 0f, -23.61f, .51f)
        // Gamla Stan steeple and the moored steamer.
        landmark(Scene.STOCKHOLM, -.14f, 7.17f, 12.033f)
        landmark(Scene.STOCKHOLM, 1.71f, -12.711f, -1.052f)
        // Both Tower Bridge pinnacles and the keel of the Thames launch.
        landmark(Scene.LONDON, -5.1338f, -5.2542f, 9.7338f)
        landmark(Scene.LONDON, 5.2998f, 1.0142f, 9.7338f)
        landmark(Scene.LONDON, 1.94f, -18.6f, -1f)
        landmark(Scene.LONDON, -13.36f, 33f, 4.674f)
        landmark(Scene.LONDON, -11.437f, 58f, -1.148f)
        landmark(Scene.LONDON, 11.428f, 20.145f, 2f)
        // Trondheim • Gamle Bybro
        landmark(Scene.TRONDHEIM, 2.491f, 23.66f, 12.839f)
        landmark(Scene.TRONDHEIM, -7.814f, -5.55f, 9.65f)
        landmark(Scene.TRONDHEIM, -1.305f, 4.1f, 5.41f)
        landmark(Scene.TRONDHEIM, 6.223f, 0.631f, 0.225f)
        // Lund • Cathedral & hollyhocks
        landmark(Scene.LUND, -0.720755f, 0.334402f, 9.672f)
        landmark(Scene.LUND, 2.800755f, 1.865598f, 9.672f)
        landmark(Scene.LUND, 1.343448f, 0.402117f, 5.41f)
        landmark(Scene.LUND, 1.335473f, 0.420458f, 0.625f)
        // Madrid • Gran Vía
        landmark(Scene.MADRID, -0.659f, 0.31f, 11.324f)
        landmark(Scene.MADRID, -0.659f, 0.31f, 8.53f)
        landmark(Scene.MADRID, -0.992f, -3.157f, 2.031f)
        // Vienna • Belvedere
        landmark(Scene.VIENNA, 0f, -3.32f, 7.3f)
        landmark(Scene.VIENNA, -14.92f, -2.38f, 4.37f)
        landmark(Scene.VIENNA, 14.92f, -0.81f, 4.37f)
        landmark(Scene.VIENNA, 1.45f, -27.86f, 1.43f)
        // Hamburg • Speicherstadt
        landmark(Scene.HAMBURG, -8.05f, 53.9f, 5f)
        landmark(Scene.HAMBURG, 8.75f, 50.3f, 6.5f)
        landmark(Scene.HAMBURG, 2.635f, 1.933f, 12.739f)
        landmark(Scene.HAMBURG, -1.084f, -6.236f, 1.891f)
        // Warsaw • Castle Square
        landmark(Scene.WARSAW, 4.656f, 1.641f, 9.015f)
        landmark(Scene.WARSAW, 4.2594f, 0.6289f, 5.283f)
        landmark(Scene.WARSAW, -5.0456f, -5.1366f, 7.4571f)
        landmark(Scene.WARSAW, -5.373f, -7.0176f, 0.0817f)
        // Barcelona • Sagrada Família
        landmark(Scene.BARCELONA, 0.234f, 0.164f, 11.36f)
        landmark(Scene.BARCELONA, 2.697f, 1.624f, 9.14f)
        landmark(Scene.BARCELONA, -4.024f, -2.361f, 2.867f)
        landmark(Scene.BARCELONA, 2.09f, -2.965f, 0.685f)
        // Bucharest • Romanian Athenaeum
        landmark(Scene.BUCHAREST, -1.19f, 0.89f, 10.685f)
        landmark(Scene.BUCHAREST, 0.6467f, -5.6697f, 0.429f)
        landmark(Scene.BUCHAREST, 2.9659f, -13.9532f, 2.16f)
        // Belgrade • Kalemegdan
        landmark(Scene.BELGRADE, -2.256f, 4.386f, 14.733f)
        landmark(Scene.BELGRADE, 5.013f, 41.621f, 8.746f)
        landmark(Scene.BELGRADE, -11.558f, 7.859f, 1.283f)
        landmark(Scene.BELGRADE, 2.124f, -7.147f, 4.468f)
        landmark(Scene.BELGRADE, 2.124f, -7.026f, 2.102f)
        // Budapest • Danube & Parliament
        landmark(Scene.BUDAPEST, 0.4829f, 2.9457f, 8.34f)
        landmark(Scene.BUDAPEST, -1.476f, 0.179f, 1.436f)
        landmark(Scene.BUDAPEST, -1.4514f, -36.7538f, 3.774f)
        // Munich • Marienplatz
        landmark(Scene.MUNICH, 2.824f, -0.167f, 12.034f)
        landmark(Scene.MUNICH, -9.575f, 26.918f, 4.824f)
        landmark(Scene.MUNICH, 2.386f, -1.721f, 4.439f)
        landmark(Scene.MUNICH, -2.851f, -4.964f, 0.378f)
        // Milan • Piazza del Duomo
        landmark(Scene.MILAN, 2.374f, 3.829f, 11.844f)
        landmark(Scene.MILAN, -0.793f, -6.092f, 1.173f)
        landmark(Scene.MILAN, -8.956f, -7.496f, 5.886f)
        // Sofia • Alexander Nevsky Cathedral
        landmark(Scene.SOFIA, 7.48f, 5.255f, 15.13f)
        landmark(Scene.SOFIA, -1.244f, -0.304f, 13.556f)
        landmark(Scene.SOFIA, -8.46f, -4.9f, 2.8f)
        landmark(Scene.SOFIA, 2.644f, -6.406f, 0.454f)
        landmark(Scene.SOFIA, 8.96f, 6.2f, 2.8f)
        // Cologne • Cathedral and Hohenzollern Bridge
        landmark(Scene.COLOGNE, -7.3543f, 3.1065f, 9.445f)
        landmark(Scene.COLOGNE, -5.3822f, 4.7029f, 9.4428f)
        landmark(Scene.COLOGNE, 7.6861f, -19.1346f, 4.85375f)
        landmark(Scene.COLOGNE, -4.0297f, -10.6694f, -0.61f)
        // Naples • Bay of Naples
        landmark(Scene.NAPLES, -3.713f, -5.751f, 0.878f)
        landmark(Scene.NAPLES, 0.412f, 0.092f, 5.36f)
        landmark(Scene.NAPLES, 3.215f, 3.205f, 3.796f)
        landmark(Scene.NAPLES, 6.305f, 7.866f, 1.831f)
        landmark(Scene.NAPLES, 4.945f, 104.625f, -16.005f)
        // Marseille • Vieux-Port
        landmark(Scene.MARSEILLE, 1.9589f, 11.024f, 12.14f)
        landmark(Scene.MARSEILLE, -2.8282f, 13.0876f, 10.308f)
        landmark(Scene.MARSEILLE, -2.2764f, 11.1695f, 5.538f)
        landmark(Scene.MARSEILLE, 0.327f, -6.314f, 0.452f)
        // Turin • Mole Antonelliana
        landmark(Scene.TURIN, 1.101f, 1.07f, 14.974f)
        landmark(Scene.TURIN, -9.196f, -17.611f, 8.066f)
        landmark(Scene.TURIN, -5.713f, 2.908f, 0.918f)
        landmark(Scene.TURIN, 9.148f, 13.839f, 3.315f)
        // Valencia • City of Arts and Sciences
        landmark(Scene.VALENCIA, -0.381f, 0.12f, 4.841f)
        landmark(Scene.VALENCIA, 0.2995f, -4.483f, 0.151f)
        landmark(Scene.VALENCIA, 8.481f, 15.883f, 6.443f)
        landmark(Scene.VALENCIA, -5.4797f, 18.8942f, 5.76f)
        // Kraków • Main Market Square
        landmark(Scene.KRAKOW, 0.908f, 3.966f, 10.086f)
        landmark(Scene.KRAKOW, 3.964f, 5.3f, 8.511f)
        landmark(Scene.KRAKOW, -4.088f, -4.487f, 3.881f)
        landmark(Scene.KRAKOW, 3.995f, -1.939f, 0.291f)
        // Zagreb • St Mark’s Square
        landmark(Scene.ZAGREB, 4.1358f, 4.0185f, 12.602f)
        landmark(Scene.ZAGREB, -3.0856f, -1.9362f, 6.117f)
        landmark(Scene.ZAGREB, 2.0012f, -0.5819f, 6.076f)
        landmark(Scene.ZAGREB, -0.0054f, -3.1184f, 1.285f)
        // Frankfurt • Mainufer
        landmark(Scene.FRANKFURT, 5.729f, 11.433f, 11.287f)
        landmark(Scene.FRANKFURT, -4.1f, 25.3f, 10f)
        landmark(Scene.FRANKFURT, 8.533f, -6.05f, 4.183f)
        landmark(Scene.FRANKFURT, -3.26f, -4.89f, 2.26f)
        // Zaragoza • Basilica del Pilar
        landmark(Scene.ZARAGOZA, -3.6238f, 15.638f, 10.734f)
        landmark(Scene.ZARAGOZA, 8.4715f, 9.6239f, 10.734f)
        landmark(Scene.ZARAGOZA, 0.9889f, 9.745f, 8.946f)
        landmark(Scene.ZARAGOZA, -6.7327f, -1.2022f, 1.344f)
        // Seville • Plaza de España
        landmark(Scene.SEVILLE, -3.932f, 12.397f, 11.766f)
        landmark(Scene.SEVILLE, -15.871f, 53.487f, 1.534f)
        landmark(Scene.SEVILLE, 2.112f, -9.249f, 1.986f)
        landmark(Scene.SEVILLE, -1.291f, -11.662f, 0.171f)
        // Helsinki • Helsinki Cathedral
        landmark(Scene.HELSINKI, -1.321f, 5.673f, 9.281f)
        landmark(Scene.HELSINKI, -1.045f, 4.563f, 6.844f)
        landmark(Scene.HELSINKI, -0.363f, 1.818f, 3.723f)
        landmark(Scene.HELSINKI, 2.488f, -6.408f, 1.444f)
        // Rotterdam • Erasmusbrug
        landmark(Scene.ROTTERDAM, -5.4164f, 4.1751f, 13.846f)
        landmark(Scene.ROTTERDAM, 3.8028f, 18.1246f, 11.811f)
        landmark(Scene.ROTTERDAM, 6.3779f, -1.8836f, 5.551f)
        landmark(Scene.ROTTERDAM, -1.417f, -3.217f, 0.821f)
        // Wrocław • Rynek
        landmark(Scene.WROCLAW, -5.7364f, 4.9818f, 11.105f)
        landmark(Scene.WROCLAW, 1.9904f, -2.004f, 8.808f)
        landmark(Scene.WROCLAW, 2.1772f, -2.3094f, 4.178f)
        landmark(Scene.WROCLAW, 0.7769f, -2.6513f, 0.145f)
        // Athens • Acropolis
        landmark(Scene.ATHENS, -2.358f, 2.258f, 12.533f)
        landmark(Scene.ATHENS, 3.407f, 16.149f, 12.142f)
        landmark(Scene.ATHENS, 10.532f, 15.721f, 11.184f)
        landmark(Scene.ATHENS, -2.947f, -17.379f, 4.824f)
        landmark(Scene.ATHENS, 10.587f, -11.163f, 5.988f)
        // Łódź • Manufaktura & Poznański Palace
        landmark(Scene.LODZ, 2.462f, 5.301f, 8.143f)
        landmark(Scene.LODZ, -6.326f, 2.665f, 7.419f)
        landmark(Scene.LODZ, -0.288f, -2.762f, 4.711f)
        landmark(Scene.LODZ, 4.006f, -5.79f, 0.741f)
        // Palermo • Palermo Cathedral
        landmark(Scene.PALERMO, 3.5779f, 2.4639f, 10.549f)
        landmark(Scene.PALERMO, -2.434f, -0.8932f, 4.607f)
        landmark(Scene.PALERMO, -2.3561f, -0.6895f, 0.134f)
        landmark(Scene.PALERMO, -8.8473f, 7.2188f, 8.6637f)
        landmark(Scene.PALERMO, 7.5161f, -3.0563f, 3.0664f)
        // Düsseldorf • MedienHafen
        landmark(Scene.DUSSELDORF, -11.408f, 15.381f, 13.448f)
        landmark(Scene.DUSSELDORF, -5.61f, 6.236f, 9.97f)
        landmark(Scene.DUSSELDORF, 1.208f, 4.377f, 6.143f)
        landmark(Scene.DUSSELDORF, 8.759f, 1.969f, 8.375f)
        landmark(Scene.DUSSELDORF, 3.121f, -3.919f, 0.789f)
        // Vilnius • Gediminas’ Tower
        landmark(Scene.VILNIUS, -8.121f, 23.593f, 11.395f)
        landmark(Scene.VILNIUS, 0.128f, -4.091f, 6.607f)
        landmark(Scene.VILNIUS, 6.986f, -9.622f, 12.019f)
        landmark(Scene.VILNIUS, 6.986f, -9.622f, 0.229f)
        // Gothenburg • Lilla Bommen & Barken Viking
        landmark(Scene.GOTHENBURG, 5.007f, 3.821f, 7.399f)
        landmark(Scene.GOTHENBURG, -2.898f, -2.713f, 5.987f)
        landmark(Scene.GOTHENBURG, -5.976f, -3.756f, 0.593f)
        landmark(Scene.GOTHENBURG, 4.542f, -3.446f, 0.514f)
        // Stuttgart • Schlossplatz
        landmark(Scene.STUTTGART, -3.0051f, 0.4595f, 10.824f)
        landmark(Scene.STUTTGART, 12.729f, 86.0f, 0.342f)
        landmark(Scene.STUTTGART, 6.459f, -8.8026f, 3.862f)
        landmark(Scene.STUTTGART, 5.5586f, -11.514f, 0.125f)
        // Leipzig • Old Town Hall
        landmark(Scene.LEIPZIG, -3.108f, 0.228f, 13.112f)
        landmark(Scene.LEIPZIG, -2.546f, -0.917f, 6.147f)
        landmark(Scene.LEIPZIG, -1.233f, -0.345f, 0.235f)
        landmark(Scene.LEIPZIG, 11.353f, 22.534f, 10.435f)
        landmark(Scene.LEIPZIG, -11.353f, -5.143f, 0.222f)
        // Málaga • La Malagueta & La Farola
        landmark(Scene.MALAGA, 0.829f, -7.489f, 1.432f)
        landmark(Scene.MALAGA, -0.421f, -0.249f, 0.432f)
        landmark(Scene.MALAGA, -1.493f, 5.962f, 2.911f)
        landmark(Scene.MALAGA, 6.319f, 13.21f, 2.959f)
        // Dortmund • Westfalenstadion
        landmark(Scene.DORTMUND, -12.0884f, -4.2746f, 6.674f)
        landmark(Scene.DORTMUND, 11.9164f, 6.5486f, 6.674f)
        landmark(Scene.DORTMUND, 2.9263f, -11.4017f, 0.159f)
        landmark(Scene.DORTMUND, 10.083f, 13.116f, 9.843f)
        landmark(Scene.DORTMUND, -13.562f, 23.861f, 6.513f)
        // Riga • House of the Black Heads
        landmark(Scene.RIGA, 2.689f, 0.2767f, 10.1213f)
        landmark(Scene.RIGA, 2.7337f, -0.0886f, 6.935f)
        landmark(Scene.RIGA, -8.5576f, 22.1898f, 7.42f)
        landmark(Scene.RIGA, -0.4278f, -6.5418f, 0.011f)
        landmark(Scene.RIGA, 2.796f, -0.5988f, 0.081f)
        // Bremen • Market Square
        landmark(Scene.BREMEN, 7.157f, 15.108f, 11.264f)
        landmark(Scene.BREMEN, 1.233f, 5.01f, 11.039f)
        landmark(Scene.BREMEN, -1.334f, -7.092f, 0.239f)
        landmark(Scene.BREMEN, 6.023f, -1.017f, 0.54f)
        landmark(Scene.BREMEN, -12.167f, -4.1f, 0.233f)
        // Essen • Zollverein • Schacht XII
        landmark(Scene.ESSEN, -2.856f, 4.038f, 11.483f)
        landmark(Scene.ESSEN, -2.414f, 1.575f, 6.217f)
        landmark(Scene.ESSEN, 7.146f, 0.232f, 4.496f)
        landmark(Scene.ESSEN, -0.975f, -2.316f, 0.613f)
        // Antwerp • Antwerp Central Station
        landmark(Scene.ANTWERP, 0.633f, 2.572f, 12.692f)
        landmark(Scene.ANTWERP, -2.316f, -4.827f, 0.108f)
        landmark(Scene.ANTWERP, 5.641f, -4.144f, 6.73f)
        landmark(Scene.ANTWERP, -5.114f, -1.649f, 6.294f)
        // The Hague • Hofvijver
        landmark(Scene.HAGUE, -0.837f, 0.455f, 5.991f)
        landmark(Scene.HAGUE, -6.19f, 2.222f, 5.222f)
        landmark(Scene.HAGUE, 2.673f, 8.037f, 8.374f)
        landmark(Scene.HAGUE, 7.569f, 8.804f, 8.374f)
        landmark(Scene.HAGUE, 5.142f, 8.288f, 5.254f)
        landmark(Scene.HAGUE, 1.037f, -12.974f, -0.457f)
        // Genoa • Boccadasse
        landmark(Scene.GENOA, -10.01f, 3.253f, 12.413f)
        landmark(Scene.GENOA, -6.947f, 1.887f, 6.594f)
        landmark(Scene.GENOA, 6.691f, 3.38f, 8.262f)
        landmark(Scene.GENOA, -4.217f, -11.383f, 0.283f)
        // Dresden • Frauenkirche • Brühlsche Terrasse
        landmark(Scene.DRESDEN, 3.347f, 8.683f, 12.16f)
        landmark(Scene.DRESDEN, 3.204f, 7.178f, 7.584f)
        landmark(Scene.DRESDEN, -8.057f, 8.17f, 8.063f)
        landmark(Scene.DRESDEN, -0.463f, -4.555f, 0.353f)
        // Poznań • Stary Rynek
        landmark(Scene.POZNAN, 2.58f, 1.915f, 15.41f)
        landmark(Scene.POZNAN, 5.82f, -1.02f, 7.964f)
        landmark(Scene.POZNAN, 3.787f, -2.014f, 0.514f)
        landmark(Scene.POZNAN, -5.54f, -5.489f, 4.324f)
        landmark(Scene.POZNAN, 10.16f, -6.198f, 0.237f)
        // Nuremberg • Weinstadel & Henkersteg
        landmark(Scene.NUREMBERG, -11.279f, 50.001f, 3.59f)
        landmark(Scene.NUREMBERG, -1.2055f, 5.5417f, 8.405f)
        landmark(Scene.NUREMBERG, -7.0524f, -7.8614f, 7.457f)
        landmark(Scene.NUREMBERG, -6.5052f, -7.907f, 0.054f)
        landmark(Scene.NUREMBERG, 5.2879f, 4.227f, 4.961f)
        landmark(Scene.NUREMBERG, 9.779f, 1.9143f, 2.536f)
        // Lyon • Fourvière
        landmark(Scene.LYON, -0.684f, 25.334f, 10.336f)
        landmark(Scene.LYON, -4.459f, 21.689f, 9.901f)
        landmark(Scene.LYON, 8.413f, 23.887f, 10.071f)
        landmark(Scene.LYON, 10.227f, -20.009f, 7.824f)
        landmark(Scene.LYON, 0.439f, -12.813f, 0.317f)
        // Toulouse • Pont Neuf • La Grave
        landmark(Scene.TOULOUSE, 2.526f, 11.102f, 8.193f)
        landmark(Scene.TOULOUSE, 2.443f, 9.785f, 6.617f)
        landmark(Scene.TOULOUSE, -9.916f, -8.971f, 1.496f)
        landmark(Scene.TOULOUSE, -7.18f, -3.6f, 1.251f)
        landmark(Scene.TOULOUSE, -1.469f, 17.03f, 6.691f)
        // Hanover • New Town Hall
        landmark(Scene.HANOVER, 0.686f, 5.62f, 12.822f)
        landmark(Scene.HANOVER, -7.788f, 3.084f, 7.714f)
        landmark(Scene.HANOVER, 7.931f, 0.493f, 7.714f)
        landmark(Scene.HANOVER, -0.16f, -2.46f, 0.311f)
        // Duisburg • Tiger & Turtle
        landmark(Scene.DUISBURG, 1.241f, 1.152f, 10.834f)
        landmark(Scene.DUISBURG, 3.817f, -7.44f, 0.097f)
        landmark(Scene.DUISBURG, -12.147f, 67.619f, -5.35775f)
        landmark(Scene.DUISBURG, -10.359f, -1.94f, 3.858f)
        landmark(Scene.DUISBURG, 10.76f, 0.312f, 3.384f)
        // Gdańsk • Żuraw
        landmark(Scene.GDANSK, 3.927f, 2.965f, 11.761f)
        landmark(Scene.GDANSK, -1.401f, 2.606f, 5.154f)
        landmark(Scene.GDANSK, -5.514f, -7.916f, 5.822f)
        landmark(Scene.GDANSK, -8.066f, -9.346f, 0.064f)
        landmark(Scene.GDANSK, -6.59f, 24.545f, 8.814f)
        // Murcia • Cardenal Belluga Square
        landmark(Scene.MURCIA, -5.287f, 4.368f, 11.367f)
        landmark(Scene.MURCIA, -4.785f, 3.125f, 5.474f)
        landmark(Scene.MURCIA, 1.154f, -0.375f, 8.037f)
        landmark(Scene.MURCIA, 1.029f, -0.064f, 0.491f)
        landmark(Scene.MURCIA, 6.162f, -3.125f, 1.801f)
        // Bratislava • Bratislava Castle
        landmark(Scene.BRATISLAVA, -5.683f, 1.038f, 12.074f)
        landmark(Scene.BRATISLAVA, 5.848f, -6.712f, 10.967f)
        landmark(Scene.BRATISLAVA, -7.229f, 7.783f, 11.547f)
        landmark(Scene.BRATISLAVA, -5.945f, -20.588f, 0.006f)
        landmark(Scene.BRATISLAVA, 5.733f, -14.95f, 1.919f)
        // Tallinn • Old Town
        landmark(Scene.TALLINN, 1.562f, 15.321f, 9.585f)
        landmark(Scene.TALLINN, -7.421f, -2.579f, 7.841f)
        landmark(Scene.TALLINN, 6.493f, 5.376f, 5.553f)
        landmark(Scene.TALLINN, -4.0751f, -0.5462f, 1.976f)
        // Sintra • Pena Palace
        landmark(Scene.SINTRA, 4.17f, 8.438f, 12.266f)
        landmark(Scene.SINTRA, -7.566f, 3.111f, 11.372f)
        landmark(Scene.SINTRA, 3.882f, 7.06f, 10.036f)
        landmark(Scene.SINTRA, -1.044f, 1.956f, 4.933f)
        landmark(Scene.SINTRA, 4.885f, -0.121f, 2.085f)
        // Palma • La Seu
        landmark(Scene.PALMA, -4.082f, 0.802f, 11.066f)
        landmark(Scene.PALMA, -3.19f, -0.324f, 7.128f)
        landmark(Scene.PALMA, 2.607f, -0.268f, 2.854f)
        landmark(Scene.PALMA, 6.203f, -6.619f, 0.047f)
        landmark(Scene.PALMA, -5.623f, -4.81f, 8.55f)
        // Brno • Petrov & Denis Gardens
        landmark(Scene.BRNO, 2.725f, 2.32f, 13.773f)
        landmark(Scene.BRNO, -0.416f, -1.211f, 13.773f)
        landmark(Scene.BRNO, -4.365f, -13.128f, 0.131f)
        landmark(Scene.BRNO, 2.838f, -12.516f, 0.162f)
        landmark(Scene.BRNO, -8.583f, -6.523f, 6.914f)
        // Bologna • Le due torri
        landmark(Scene.BOLOGNA, -1.288f, 5.172f, 15.13f)
        landmark(Scene.BOLOGNA, 0.891f, 3.971f, 7.32f)
        landmark(Scene.BOLOGNA, 11.616f, 84.011f, 5.317f)
        landmark(Scene.BOLOGNA, 11.567f, 17.543f, 7.153f)
        landmark(Scene.BOLOGNA, 3.647f, 1.721f, 0.874f)
        // Szczecin • Wały Chrobrego
        landmark(Scene.SZCZECIN, -1.1709f, 11.5082f, 9.551f)
        landmark(Scene.SZCZECIN, 8.3946f, 4.3791f, 4.344f)
        landmark(Scene.SZCZECIN, 2.8875f, -3.4189f, -0.056f)
        landmark(Scene.SZCZECIN, -3.8566f, -10.7273f, 4.474f)
        landmark(Scene.SZCZECIN, -8.3241f, -11.9419f, -0.774f)
        // Utrecht • Oudegracht
        landmark(Scene.UTRECHT, 2.037f, 5.031f, 13.243f)
        landmark(Scene.UTRECHT, 2.551f, 3.988f, 6.88f)
        landmark(Scene.UTRECHT, -2.446f, -0.506f, 1.1f)
        landmark(Scene.UTRECHT, -0.999f, -3.714f, 0.252f)
        // Aarhus • ARoS & the harbour
        landmark(Scene.AARHUS, 0.084f, 7.69f, 10.496f)
        landmark(Scene.AARHUS, -11.717f, 16.206f, 9.4f)
        landmark(Scene.AARHUS, 11.259f, 4.118f, 8.8f)
        landmark(Scene.AARHUS, 5.118f, -19.38f, 0.164f)
        landmark(Scene.AARHUS, -2.216f, -16.39f, 0.27f)
        // Alicante • Castillo de Santa Bárbara
        landmark(Scene.ALICANTE, 3.253f, 18.814f, 10.513f)
        landmark(Scene.ALICANTE, -5.105f, 13.119f, 6.171f)
        landmark(Scene.ALICANTE, 4.165f, 6.054f, 1.318f)
        landmark(Scene.ALICANTE, -0.087f, -4.339f, 0.273f)
        // Malmö • Västra Hamnen
        landmark(Scene.MALMO, -3.009f, 4.911f, 13.511f)
        landmark(Scene.MALMO, -3.009f, 3.921f, 0.137f)
        landmark(Scene.MALMO, 3.21f, 66.86f, 3.393f)
        landmark(Scene.MALMO, 12.39f, 69.14f, 3.393f)
        landmark(Scene.MALMO, 1.4449f, -5.126f, 0.551f)
        // Florence • Santa Maria del Fiore
        landmark(Scene.FLORENCE, 3.719f, -1.381f, 13.581f)
        landmark(Scene.FLORENCE, -7.919f, 1.857f, 10.078f)
        landmark(Scene.FLORENCE, 4.298f, -4.349f, 5.406f)
        landmark(Scene.FLORENCE, 0.852f, -5.636f, 0.611f)
        // Novi Sad • Petrovaradin Fortress
        landmark(Scene.NOVISAD, 4.644f, -0.814f, 12.956f)
        landmark(Scene.NOVISAD, 4.644f, -0.814f, 6.018f)
        landmark(Scene.NOVISAD, -10.332f, 13.12f, 1.512f)
        landmark(Scene.NOVISAD, -3.411f, 37.448f, 3.681f)
        landmark(Scene.NOVISAD, -4.05f, -3f, 0.6f)
        // Bochum • Bergbau-Museum
        landmark(Scene.BOCHUM, 0.731f, 4.317f, 12.5664f)
        landmark(Scene.BOCHUM, -0.1674f, 4.3607f, 11.2389f)
        landmark(Scene.BOCHUM, 1.5523f, 3.9504f, 11.2389f)
        landmark(Scene.BOCHUM, -0.9595f, -2.7681f, 1.017f)
        landmark(Scene.BOCHUM, -7.133f, -3.1384f, 0.885f)
        landmark(Scene.BOCHUM, 4.2445f, -6.0043f, 0.907f)
        // Nice • Promenade des Anglais
        landmark(Scene.NICE, 0.127f, 3.147f, 11.404f)
        landmark(Scene.NICE, -0.053f, 0.811f, 6.637f)
        landmark(Scene.NICE, -0.162f, -0.614f, 2.321f)
        landmark(Scene.NICE, -6.886f, -3.412f, 1.183f)
        // Wuppertal • Schwebebahn
        landmark(Scene.WUPPERTAL, -5.443f, 1.316f, 9.053f)
        landmark(Scene.WUPPERTAL, 4.219f, -5.631f, 9.053f)
        landmark(Scene.WUPPERTAL, 9.675f, -8.089f, 9.173f)
        landmark(Scene.WUPPERTAL, 7.853f, 20.955f, 12.99f)
        // Bilbao • Guggenheim
        landmark(Scene.BILBAO, -9.3562f, 4.8685f, 8.846f)
        landmark(Scene.BILBAO, -0.1069f, 4.2022f, 11.532f)
        landmark(Scene.BILBAO, 8.6156f, -2.7261f, 6.33f)
        landmark(Scene.BILBAO, 9.5952f, -7.8652f, 2.07f)
        landmark(Scene.BILBAO, -0.8688f, -14.5931f, 0.41f)
        // Plovdiv • Ancient Theatre
        landmark(Scene.PLOVDIV, 5.0435f, 6.9072f, 9.4167f)
        landmark(Scene.PLOVDIV, -0.7426f, 8.363f, 7.0774f)
        landmark(Scene.PLOVDIV, 0.6421f, 9.3313f, 2.4184f)
        landmark(Scene.PLOVDIV, -11.5593f, 24.4f, 1.9115f)
        landmark(Scene.PLOVDIV, 11.6439f, 31f, -0.7392f)
        landmark(Scene.PLOVDIV, -2.112f, -4.502f, 0.506f)
        // Nantes • Château des ducs de Bretagne
        landmark(Scene.NANTES, -1.421f, 1.749f, 11.292f)
        landmark(Scene.NANTES, -3.237f, -2.548f, 3.331f)
        landmark(Scene.NANTES, -1.083f, 0.227f, 3.293f)
        landmark(Scene.NANTES, 4.3f, -12.603f, 1.389f)
        // Bielefeld • Sparrenburg
        landmark(Scene.BIELEFELD, 2.268f, -12.267f, 4.617f)
        landmark(Scene.BIELEFELD, -4.394f, 0.73f, 21.056f)
        landmark(Scene.BIELEFELD, -4.394f, -1.787f, 17.749f)
        landmark(Scene.BIELEFELD, 8.306f, 32.44f, 9.41f)
        // Varna • Dormition Cathedral
        landmark(Scene.VARNA, -5.1736f, -1.3866f, 16.86f)
        landmark(Scene.VARNA, 1.3789f, 2.3982f, 13.907f)
        landmark(Scene.VARNA, 4.2403f, -2.8376f, 1.34f)
        landmark(Scene.VARNA, -0.0474f, -3.2158f, 9.42f)
        landmark(Scene.VARNA, 6.7046f, 0.6934f, 9.41f)
        landmark(Scene.VARNA, -6.8864f, -2.3759f, 1.316f)
        // Espoo • Otaniemi
        landmark(Scene.ESPOO, -9.2635f, 11.3299f, 10.312f)
        landmark(Scene.ESPOO, 9.8322f, 2.703f, 10.312f)
        landmark(Scene.ESPOO, 1.2976f, 9.2594f, 10.312f)
        landmark(Scene.ESPOO, 1.2723f, -7.2185f, 3.27f)
        landmark(Scene.ESPOO, -5.1115f, -10.1107f, 0.498f)
        landmark(Scene.ESPOO, -1.8758f, 2.235f, 4.633f)
        // Lublin • Stare Miasto
        landmark(Scene.LUBLIN, -0.381f, 0.423f, 12.253f)
        landmark(Scene.LUBLIN, -0.966f, -1.573f, 8.726f)
        landmark(Scene.LUBLIN, -1.574f, -4.168f, 1.891f)
        landmark(Scene.LUBLIN, -7.533f, -8.882f, 0.219f)
        landmark(Scene.LUBLIN, 5.197f, 14.295f, 9.713f)
        // Córdoba • Puente Romano
        landmark(Scene.CORDOBA, -6.619f, 23.608f, 9.646f)
        landmark(Scene.CORDOBA, 1.103f, 19.25f, 8.485f)
        landmark(Scene.CORDOBA, -9.522f, 9.634f, 4.937f)
        landmark(Scene.CORDOBA, 6.152f, -5.223f, 0.076f)
        // Vila Nova de Gaia • Serra do Pilar
        landmark(Scene.GAIA, -3.6378f, 5.5543f, 14.876f)
        landmark(Scene.GAIA, -8.4313f, 3.2273f, 13.223f)
        landmark(Scene.GAIA, -1.2568f, 2.2535f, 7.693f)
        landmark(Scene.GAIA, 3.813f, -13.417f, -0.691f)
        landmark(Scene.GAIA, 3.1592f, -13.4939f, 7.1653f)
        // Bydgoszcz • Brda River
        landmark(Scene.BYDGOSZCZ, -7.189f, 2.225f, 8.91f)
        landmark(Scene.BYDGOSZCZ, 2.659f, 9.477f, 10.391f)
        landmark(Scene.BYDGOSZCZ, 4.707f, -2.685f, 7.914f)
        landmark(Scene.BYDGOSZCZ, 2.786f, -19.548f, 2.453f)
        landmark(Scene.BYDGOSZCZ, -9.907f, -2.135f, 2.57f)
        // Montpellier • Place de la Comédie
        landmark(Scene.MONTPELLIER, 4.6009f, 2.4108f, 9.747f)
        landmark(Scene.MONTPELLIER, 4.989f, 4.9209f, 13.667f)
        landmark(Scene.MONTPELLIER, 4.6889f, 2.98f, 1.22f)
        landmark(Scene.MONTPELLIER, -5.239f, -10.9425f, 5.21f)
        landmark(Scene.MONTPELLIER, -5.8987f, -15.2088f, 0.731f)
        landmark(Scene.MONTPELLIER, -13.577f, -5.3994f, 16.3f)
        // Thessaloniki • White Tower
        landmark(Scene.THESSALONIKI, -1.8f, 0f, 11.2f)
        landmark(Scene.THESSALONIKI, -1.8f, 0f, 9.05f)
        landmark(Scene.THESSALONIKI, -4.76f, 0f, 7.85f)
        landmark(Scene.THESSALONIKI, 1.16f, 0f, 7.85f)
        landmark(Scene.THESSALONIKI, -4.85f, 0f, 0.3f)
        landmark(Scene.THESSALONIKI, 1.25f, 0f, 0.3f)
        // Bergen • Bryggen
        landmark(Scene.BERGEN, -8.3f, 5.8f, 1.0f)
        landmark(Scene.BERGEN, -7.32f, 5.53f, 5.69f)
        landmark(Scene.BERGEN, -0.41f, 3.81f, 6.4f)
        landmark(Scene.BERGEN, 6.74f, 2.03f, 5.64f)
        landmark(Scene.BERGEN, 7.69f, 1.79f, 1.1f)
        // Ljubljana • Triple Bridge
        landmark(Scene.LJUBLJANA, 1.9f, 7.9f, 6.9f)
        landmark(Scene.LJUBLJANA, 2.6f, 15.9f, 8.4f)
        landmark(Scene.LJUBLJANA, 6.6f, 14.4f, 8.4f)
        landmark(Scene.LJUBLJANA, -0.8f, 9.2f, 1.0f)
        landmark(Scene.LJUBLJANA, -5.0f, -2.2f, 0.5f)
        landmark(Scene.LJUBLJANA, 5.0f, -1.4f, 0.5f)
        // Karlsruhe • Karlsruhe Palace
        landmark(Scene.KARLSRUHE, 0f, 0f, 8.3f)
        landmark(Scene.KARLSRUHE, 0f, 0f, 5.8f)
        landmark(Scene.KARLSRUHE, -3.3f, -4.75f, 2.3f)
        landmark(Scene.KARLSRUHE, 3.3f, -4.75f, 2.3f)
        landmark(Scene.KARLSRUHE, -7.84f, -6.83f, 1.7f)
        landmark(Scene.KARLSRUHE, 7.84f, -6.83f, 1.7f)
        // Brussels • Atomium
        landmark(Scene.BRUSSELS, 0.0f, 0.0f, 17.1f)
        landmark(Scene.BRUSSELS, -7.53f, -2.31f, 11.07f)
        landmark(Scene.BRUSSELS, 7.53f, 2.31f, 6.51f)
        landmark(Scene.BRUSSELS, 0.0f, 0.0f, 8.79f)
        landmark(Scene.BRUSSELS, 0.0f, 0.0f, 1.95f)
        // Bonn • Münster and Siebengebirge
        landmark(Scene.BONN, -2.4f, 1.2f, 12.5f)
        landmark(Scene.BONN, -5.77f, 2.11f, 9.4f)
        landmark(Scene.BONN, -6.9f, 4.3f, 2.6f)
        landmark(Scene.BONN, 2.39f, -1.15f, 6.7f)
        landmark(Scene.BONN, 1.4f, -3.0f, 1.2f)
        landmark(Scene.BONN, -4.4f, -1.4f, 0.9f)
        // Münster • Prinzipalmarkt
        landmark(Scene.MUNSTER, -1f, 0f, 9.8f)
        landmark(Scene.MUNSTER, -1f, 0f, 6.3f)
        landmark(Scene.MUNSTER, -1.75f, -0.55f, 0.1f)
        landmark(Scene.MUNSTER, 3.9f, -2.7f, 0.1f)
        landmark(Scene.MUNSTER, 6.4f, -1.8f, 3.6f)
        // Bari • Basilica di San Nicola
        landmark(Scene.BARI, -7.24f, -3.35f, 6.0f)
        landmark(Scene.BARI, -8.35f, -3.77f, 0.0f)
        landmark(Scene.BARI, -4.48f, -5.89f, 6.6f)
        landmark(Scene.BARI, -0.88f, -8.43f, 0.0f)
        landmark(Scene.BARI, 4.8f, 1.6f, 5.9f)
        landmark(Scene.BARI, 5.43f, 2.62f, 0.0f)
        // Mannheim • Water Tower
        landmark(Scene.MANNHEIM, 2.2f, 0.0f, 13.4f)
        landmark(Scene.MANNHEIM, -0.4f, 0.0f, 8.45f)
        landmark(Scene.MANNHEIM, 4.8f, 0.0f, 8.45f)
        landmark(Scene.MANNHEIM, -1.6f, 0.0f, 0.2f)
        landmark(Scene.MANNHEIM, 6.0f, 0.0f, 0.2f)
        // Kaunas • Kaunas Castle
        landmark(Scene.KAUNAS, 0.8f, 0.2f, 10.86f)
        landmark(Scene.KAUNAS, -2.5f, 0.2f, 7.6f)
        landmark(Scene.KAUNAS, 4.1f, 0.2f, 7.6f)
        landmark(Scene.KAUNAS, -2.1f, 0.2f, 0.1f)
        landmark(Scene.KAUNAS, 3.7f, 0.2f, 0.1f)
        landmark(Scene.KAUNAS, -7.97f, 2.63f, 1.5f)
        // Augsburg • Town Hall and Perlach Tower
        landmark(Scene.AUGSBURG, -7.15f, -0.3f, 11.5f)
        landmark(Scene.AUGSBURG, -8.6f, -1.35f, 2.4f)
        landmark(Scene.AUGSBURG, -3.96f, 2.26f, 9.6f)
        landmark(Scene.AUGSBURG, 2.05f, 3.6f, 9.6f)
        landmark(Scene.AUGSBURG, -0.31f, 0.03f, 7.98f)
        landmark(Scene.AUGSBURG, 3.51f, 0.85f, 4.04f)
        // Graz • Clock Tower and Kunsthaus
        landmark(Scene.GRAZ, 2.5f, 13.9f, 12.4f)
        landmark(Scene.GRAZ, 0.85f, 13.9f, 10.3f)
        landmark(Scene.GRAZ, 4.15f, 13.9f, 10.3f)
        landmark(Scene.GRAZ, -0.7f, 14.2f, 6.8f)
        landmark(Scene.GRAZ, 6.2f, 13.4f, 6.8f)
        // Catania • Piazza del Duomo and Etna
        landmark(Scene.CATANIA, 6.67f, 7.48f, 11.2f)
        landmark(Scene.CATANIA, -0.5f, 2.88f, 0.36f)
        landmark(Scene.CATANIA, 5.69f, -0.99f, 0.36f)
        landmark(Scene.CATANIA, 9.77f, 5.54f, 4.7f)
        landmark(Scene.CATANIA, 0.56f, 5.81f, 5.2f)
        landmark(Scene.CATANIA, 2.8f, 1.28f, 6.98f)
        // Valladolid • Plaza Mayor
        landmark(Scene.VALLADOLID, -0.61f, 5.08f, 12.85f)
        landmark(Scene.VALLADOLID, -4.88f, 5.8f, 9.1f)
        landmark(Scene.VALLADOLID, 3.65f, 4.33f, 9.1f)
        landmark(Scene.VALLADOLID, -6.12f, 4.91f, 0f)
        landmark(Scene.VALLADOLID, 4.52f, 3.09f, 0f)
        landmark(Scene.VALLADOLID, -2.25f, -4.48f, 3.0f)
        // Vigo • Concatedral de Santa María
        landmark(Scene.VIGO, -4.19f, -6.7f, 9.86f)
        landmark(Scene.VIGO, 0.5f, -4.81f, 9.86f)
        landmark(Scene.VIGO, -1.43f, -6.77f, 6.04f)
        landmark(Scene.VIGO, -4.61f, -7.96f, 0.0f)
        landmark(Scene.VIGO, 1.68f, -5.41f, 0.0f)
        // Strasbourg • Ponts Couverts and the cathedral
        landmark(Scene.STRASBOURG, -1.8f, 4.47f, 10.96f)
        landmark(Scene.STRASBOURG, -2.74f, 4.23f, 5.05f)
        landmark(Scene.STRASBOURG, -2.74f, 4.23f, 0.0f)
        landmark(Scene.STRASBOURG, 0.63f, 2.17f, 0.0f)
        landmark(Scene.STRASBOURG, 0.74f, 2.37f, 5.05f)
        landmark(Scene.STRASBOURG, 4.49f, 8.61f, 2.07f)
        // Cluj-Napoca • St Michael’s Church
        landmark(Scene.CLUJ, 0.0f, -0.7f, 10.95f)
        landmark(Scene.CLUJ, 0.0f, -0.7f, 0.0f)
        landmark(Scene.CLUJ, 3.3f, -0.35f, 5.28f)
        landmark(Scene.CLUJ, 4.46f, 0.99f, 0.0f)
        landmark(Scene.CLUJ, -4.53f, 6.39f, 0.0f)
        landmark(Scene.CLUJ, -3.84f, 5.79f, 4.19f)
        // Ghent • Graslei and the three towers
        landmark(Scene.GHENT, -7.6f, 0.6f, 0.3f)
        landmark(Scene.GHENT, -4.3f, 1.7f, 5.2f)
        landmark(Scene.GHENT, 2.2f, 3.8f, 5.5f)
        landmark(Scene.GHENT, -3.4f, 24.0f, 8.4f)
        landmark(Scene.GHENT, 2.7f, 38.0f, 4.8f)
        landmark(Scene.GHENT, 10.6f, 52.0f, 0.8f)
        // Porto • Ribeira
        landmark(Scene.PORTO, -1.3f, 23.8f, 9.0f)
        landmark(Scene.PORTO, 0.51f, 22.21f, 9.0f)
        landmark(Scene.PORTO, 3.97f, 15.48f, 9.06f)
        landmark(Scene.PORTO, 1.14f, 14.65f, 5.0f)
        landmark(Scene.PORTO, 6.36f, 13.75f, 5.0f)
        landmark(Scene.PORTO, -5.75f, 29.5f, 8.05f)
        // Gijón • San Lorenzo Bay
        landmark(Scene.GIJON, -3.06f, 4.62f, 8.1f)
        landmark(Scene.GIJON, -5.37f, 1.98f, 0.1f)
        landmark(Scene.GIJON, 3.33f, -2.07f, 0.1f)
        landmark(Scene.GIJON, 1.07f, -1.13f, 3.6f)
        landmark(Scene.GIJON, 6.52f, 0.15f, 1.6f)
        // Iași • Palace of Culture
        landmark(Scene.IASI, -0.17f, -0.15f, 9.1f)
        landmark(Scene.IASI, 0.04f, -1.38f, 0.5f)
        landmark(Scene.IASI, -8.29f, -3.11f, 2.9f)
        landmark(Scene.IASI, 8.47f, -0.24f, 2.9f)
        landmark(Scene.IASI, -8.29f, -3.11f, 1.2f)
        landmark(Scene.IASI, 8.47f, -0.24f, 1.2f)
        // Bordeaux • Place de la Bourse
        landmark(Scene.BORDEAUX, 0.0f, 5.45f, 6.1f)
        landmark(Scene.BORDEAUX, -7.2f, -2.5f, 4.7f)
        landmark(Scene.BORDEAUX, 7.2f, -2.5f, 4.7f)
        landmark(Scene.BORDEAUX, -8.2f, -4.0f, 0.0f)
        landmark(Scene.BORDEAUX, 8.2f, -4.0f, 0.0f)
        landmark(Scene.BORDEAUX, 0.0f, -0.2f, 0.0f)
        // Gelsenkirchen • Nordstern Park
        landmark(Scene.GELSENKIRCHEN, -3.03f, 10.28f, 8.42f)
        landmark(Scene.GELSENKIRCHEN, -4.2f, 10.4f, 6.3f)
        landmark(Scene.GELSENKIRCHEN, 0.39f, -3.56f, 5.2f)
        landmark(Scene.GELSENKIRCHEN, 7.21f, -5.44f, 5.2f)
        landmark(Scene.GELSENKIRCHEN, -5.95f, -3.06f, 2.95f)
        landmark(Scene.GELSENKIRCHEN, -3.1f, -2.17f, 0.5f)
        // Constanța • Casino and the Black Sea
        landmark(Scene.CONSTANTA, 0.46f, -2.08f, 5.95f)
        landmark(Scene.CONSTANTA, -6.14f, 1.74f, 0.3f)
        landmark(Scene.CONSTANTA, 6.45f, -2.97f, 0.3f)
        landmark(Scene.CONSTANTA, -4.8f, 1.35f, 5.1f)
        landmark(Scene.CONSTANTA, 6.45f, -2.97f, 3.4f)
        landmark(Scene.CONSTANTA, 0.46f, -2.08f, 2.9f)
        // Verona • Ponte Pietra
        landmark(Scene.VERONA, -8.1f, 20.1f, 5.9f)
        landmark(Scene.VERONA, 1.5f, 20.4f, 5.9f)
        landmark(Scene.VERONA, -5.75f, 5.75f, 0.3f)
        landmark(Scene.VERONA, 3.6f, -3.7f, 0.85f)
        landmark(Scene.VERONA, 7.0f, -7.2f, 4.8f)
        landmark(Scene.VERONA, 4.5f, 19.4f, 1.6f)
        // A Coruña • Tower of Hercules
        landmark(Scene.CORUNA, -4.2f, -0.15f, 0.1f)
        landmark(Scene.CORUNA, -0.8f, 0.15f, 0.1f)
        landmark(Scene.CORUNA, -2.35f, -1.6f, 0.35f)
        landmark(Scene.CORUNA, -4.2f, -0.15f, 6.9f)
        landmark(Scene.CORUNA, -0.8f, 0.15f, 6.9f)
        landmark(Scene.CORUNA, -2.16f, 0.5f, 11.05f)
        // Eindhoven • Evoluon
        landmark(Scene.EINDHOVEN, -2.35f, -2.9f, 0.2f)
        landmark(Scene.EINDHOVEN, -8.55f, 0.0f, 2.6f)
        landmark(Scene.EINDHOVEN, -2.35f, -6.2f, 2.6f)
        landmark(Scene.EINDHOVEN, 3.85f, 0.0f, 2.6f)
        landmark(Scene.EINDHOVEN, -2.35f, 0.0f, 5.2f)
        landmark(Scene.EINDHOVEN, 7.3f, 3.6f, 9.55f)
        // Venice • Grand Canal
        landmark(Scene.VENICE, 2.6f, 1.7f, 10.4f)
        landmark(Scene.VENICE, -0.5f, 0.3f, 4.4f)
        landmark(Scene.VENICE, -1.9f, -1.45f, 0.0f)
        landmark(Scene.VENICE, 7.7f, 4.1f, 7.2f)
        landmark(Scene.VENICE, 3.6f, -3.2f, 0.5f)
        // Uppsala • Cathedral on the Fyris
        landmark(Scene.UPPSALA, 2.47f, 4.37f, 11.13f)
        landmark(Scene.UPPSALA, 4.2f, 3.02f, 11.13f)
        landmark(Scene.UPPSALA, -2.8f, -2.23f, 2.2f)
        landmark(Scene.UPPSALA, 5.03f, 3.12f, 1.18f)
        landmark(Scene.UPPSALA, -0.05f, -0.63f, 7.3f)
        // Wiesbaden • Neroberg and the Rhine plain
        landmark(Scene.WIESBADEN, -2.2f, 0.0f, 10.1f)
        landmark(Scene.WIESBADEN, -6.12f, -1.66f, 7.4f)
        landmark(Scene.WIESBADEN, -6.12f, -1.66f, 0.4f)
        landmark(Scene.WIESBADEN, -0.54f, -3.93f, 0.4f)
        landmark(Scene.WIESBADEN, 1.72f, 1.66f, 7.4f)
        landmark(Scene.WIESBADEN, 1.72f, 1.66f, 0.5f)
        // Ostrava • Dolní Vítkovice
        landmark(Scene.OSTRAVA, 0.0f, 0.0f, 11.0f)
        landmark(Scene.OSTRAVA, -1.48f, 0.0f, 10.4f)
        landmark(Scene.OSTRAVA, 1.48f, 0.0f, 10.4f)
        landmark(Scene.OSTRAVA, -2.95f, -0.75f, 4.8f)
        landmark(Scene.OSTRAVA, 5.6f, 3.05f, 10.2f)
        landmark(Scene.OSTRAVA, 0.0f, -1.5f, 0.3f)
        // Białystok • Branicki Palace
        landmark(Scene.BIALYSTOK, -4.38f, -3.83f, 0.0f)
        landmark(Scene.BIALYSTOK, 3.96f, -1.25f, 0.0f)
        landmark(Scene.BIALYSTOK, -3.84f, -2.79f, 5.93f)
        landmark(Scene.BIALYSTOK, 2.92f, -0.7f, 5.93f)
        landmark(Scene.BIALYSTOK, -0.3f, -2.26f, 5.24f)
        landmark(Scene.BIALYSTOK, -0.22f, -2.52f, 0.0f)
        // Katowice • Spodek
        landmark(Scene.KATOWICE, -3.0f, -3.4f, 0.3f)
        landmark(Scene.KATOWICE, -8.3f, 0.0f, 1.6f)
        landmark(Scene.KATOWICE, -3.0f, -6.0f, 2.0f)
        landmark(Scene.KATOWICE, 4.5f, 0.4f, 3.0f)
        landmark(Scene.KATOWICE, -3.0f, 0.0f, 4.3f)
        landmark(Scene.KATOWICE, -0.6f, 6.8f, 3.0f)
        // Mönchengladbach • Abteiberg
        landmark(Scene.MONCHENGLADBACH, -6.9f, -0.8f, 5.0f)
        landmark(Scene.MONCHENGLADBACH, -7.8f, -2.6f, 0.0f)
        landmark(Scene.MONCHENGLADBACH, -2.6f, 0.6f, 4.6f)
        landmark(Scene.MONCHENGLADBACH, -0.4f, 1.0f, 0.0f)
        landmark(Scene.MONCHENGLADBACH, 2.5f, 8.2f, 1.8f)
        landmark(Scene.MONCHENGLADBACH, 7.9f, 4.0f, -0.3f)
        // Aachen • Aachen Cathedral
        landmark(Scene.AACHEN, 3.53f, 0.99f, 13.68f)
        landmark(Scene.AACHEN, -0.2f, 0.0f, 10.64f)
        landmark(Scene.AACHEN, -8.1f, -2.1f, 3.8f)
        landmark(Scene.AACHEN, -4.24f, -1.07f, 9.12f)
        landmark(Scene.AACHEN, 4.78f, -0.25f, 3.8f)
        // Tampere • Tammerkoski
        landmark(Scene.TAMPERE, -5.7f, 6.1f, 8.7f)
        landmark(Scene.TAMPERE, 4.95f, 8.9f, 8.1f)
        landmark(Scene.TAMPERE, -7.2f, -5.6f, 2.4f)
        landmark(Scene.TAMPERE, 7.6f, -8.2f, 2.8f)
        landmark(Scene.TAMPERE, -0.4f, 6.2f, 0.2f)
        landmark(Scene.TAMPERE, 0.6f, 2.5f, -1.5f)
        // Vitoria-Gasteiz • Plaza de la Virgen Blanca
        landmark(Scene.VITORIA, -0.07f, 8.52f, 10.2f)
        landmark(Scene.VITORIA, -0.83f, 7.6f, 2.3f)
        landmark(Scene.VITORIA, 8.5f, 11.6f, 2.3f)
        landmark(Scene.VITORIA, 3.8f, 4.7f, 1.0f)
        landmark(Scene.VITORIA, -1.2f, -3.6f, 4.2f)
        // Braunschweig • Burgplatz
        landmark(Scene.BRAUNSCHWEIG, 7.43f, 2.45f, 11.4f)
        landmark(Scene.BRAUNSCHWEIG, 9.35f, 4.8f, 11.4f)
        landmark(Scene.BRAUNSCHWEIG, -9.6f, 0.3f, 2.9f)
        landmark(Scene.BRAUNSCHWEIG, -5.9f, 14.0f, 8.4f)
        landmark(Scene.BRAUNSCHWEIG, 0.15f, -1.6f, 2.6f)
        landmark(Scene.BRAUNSCHWEIG, 10.9f, 5.2f, 6.1f)
        // Kiel • Kiel Fjord
        landmark(Scene.KIEL, 7.6f, -2.6f, -1.1f)
        landmark(Scene.KIEL, 0.9f, 11.9f, -1.1f)
        landmark(Scene.KIEL, 5.38f, 2.16f, 3.1f)
        landmark(Scene.KIEL, 2.15f, 19.55f, 3.75f)
        landmark(Scene.KIEL, 9.3f, 20.05f, 3.75f)
        landmark(Scene.KIEL, -8.2f, 13.4f, 5.0f)
        // Elche • Santa María over the palm grove
        landmark(Scene.ELCHE, -2.75f, 5.06f, 7.1f)
        landmark(Scene.ELCHE, 0.3f, 0.0f, 6.8f)
        landmark(Scene.ELCHE, -1.47f, -3.06f, 0.0f)
        landmark(Scene.ELCHE, 5.27f, -2.65f, 4.2f)
        landmark(Scene.ELCHE, 7.57f, -5.08f, 2.85f)
        landmark(Scene.ELCHE, -7.25f, -5.6f, 5.0f)
        // Timișoara • Victory Square
        landmark(Scene.TIMISOARA, 1.04f, 0.59f, 10.05f)
        landmark(Scene.TIMISOARA, -1.08f, -2.41f, 6.69f)
        landmark(Scene.TIMISOARA, 2.0f, -2.95f, 6.69f)
        landmark(Scene.TIMISOARA, -1.71f, -2.85f, 0.0f)
        landmark(Scene.TIMISOARA, 2.45f, -3.59f, 0.0f)
        landmark(Scene.TIMISOARA, 0.23f, -3.97f, 0.2f)
        // Chemnitz • Castle church on the Schlossteich
        landmark(Scene.CHEMNITZ, -5.73f, 5.61f, 9.76f)
        landmark(Scene.CHEMNITZ, -6.6f, 4.1f, 2.6f)
        landmark(Scene.CHEMNITZ, -2.0f, 6.25f, 7.75f)
        landmark(Scene.CHEMNITZ, 3.7f, 7.1f, 4.6f)
        landmark(Scene.CHEMNITZ, 2.0f, -1.1f, 2.4f)
        // Niš • Fortress and Stambol Gate
        landmark(Scene.NIS, -9.1f, -0.35f, 4.3f)
        landmark(Scene.NIS, -2.06f, -2.64f, 4.3f)
        landmark(Scene.NIS, -5.72f, -1.92f, 0.1f)
        landmark(Scene.NIS, -4.81f, 0.89f, 6.6f)
        landmark(Scene.NIS, 1.15f, -9.1f, 4.24f)
        landmark(Scene.NIS, 6.84f, -6.45f, 1.3f)
        // Magdeburg • Cathedral on the Elbe
        landmark(Scene.MAGDEBURG, 3.18f, 6.92f, 10.99f)
        landmark(Scene.MAGDEBURG, 1.23f, 8.29f, 10.81f)
        landmark(Scene.MAGDEBURG, -3.79f, -0.95f, 1.6f)
        landmark(Scene.MAGDEBURG, -2.74f, 0.55f, 5.97f)
        landmark(Scene.MAGDEBURG, 4.13f, 7.1f, 1.6f)
        // Groningen • Groninger Museum
        landmark(Scene.GRONINGEN, 0.03f, -2.8f, 9.95f)
        landmark(Scene.GRONINGEN, -0.19f, -4.49f, 0.1f)
        landmark(Scene.GRONINGEN, -8.25f, -4.04f, 1.9f)
        landmark(Scene.GRONINGEN, -6.15f, -2.2f, 3.85f)
        landmark(Scene.GRONINGEN, 5.73f, -4.66f, 4.5f)
        landmark(Scene.GRONINGEN, 7.75f, -6.23f, 2.8f)
        // Cascais • Santa Marta lighthouse
        landmark(Scene.CASCAIS, -3.3f, 0.0f, 11.4f)
        landmark(Scene.CASCAIS, -5.19f, -0.17f, 9.3f)
        landmark(Scene.CASCAIS, -1.41f, 0.17f, 9.3f)
        landmark(Scene.CASCAIS, -4.89f, -0.14f, 2.7f)
        landmark(Scene.CASCAIS, -1.71f, 0.14f, 2.7f)
        landmark(Scene.CASCAIS, -3.16f, -1.59f, 2.7f)
        // Granada • Alhambra
        landmark(Scene.GRANADA, -9.5f, -0.9f, 8.7f)
        landmark(Scene.GRANADA, -7.0f, -2.6f, 8.7f)
        landmark(Scene.GRANADA, -7.0f, -2.6f, 3.2f)
        landmark(Scene.GRANADA, -2.5f, 8.2f, 6.6f)
        landmark(Scene.GRANADA, 6.6f, -4.9f, 8.1f)
        landmark(Scene.GRANADA, 5.2f, -5.1f, 4.4f)
        // Gdynia • Dar Pomorza at the South Pier
        landmark(Scene.GDYNIA, -4.18f, -3.97f, 8.43f)
        landmark(Scene.GDYNIA, -1.11f, 0.57f, 8.7f)
        landmark(Scene.GDYNIA, 1.76f, 4.84f, 7.68f)
        landmark(Scene.GDYNIA, -8.04f, -9.69f, 2.3f)
        landmark(Scene.GDYNIA, -6.0f, -6.67f, -0.5f)
        landmark(Scene.GDYNIA, 3.47f, 7.37f, 0.94f)
        // Brașov • Black Church
        landmark(Scene.BRASOV, 7.59f, 3.82f, 9.77f)
        landmark(Scene.BRASOV, 7.81f, -0.12f, 0.0f)
        landmark(Scene.BRASOV, 8.49f, 3.66f, 6.53f)
        landmark(Scene.BRASOV, 1.27f, 3.49f, 6.43f)
        landmark(Scene.BRASOV, -4.79f, 4.59f, 3.2f)
        landmark(Scene.BRASOV, -4.79f, 4.59f, 0.0f)
        // Freiburg • Minster
        landmark(Scene.FREIBURG, -1.3f, 4.0f, 11.5f)
        landmark(Scene.FREIBURG, -1.3f, 4.0f, 5.8f)
        landmark(Scene.FREIBURG, 4.8f, -3.8f, 4.1f)
        landmark(Scene.FREIBURG, 2.01f, -2.09f, 5.7f)
        landmark(Scene.FREIBURG, -1.98f, -6.5f, 2.5f)
        landmark(Scene.FREIBURG, -8.9f, 12.1f, 5.2f)
        // Loures • Vasco da Gama Bridge
        landmark(Scene.LOURES, 2.26f, 2.47f, 10.11f)
        landmark(Scene.LOURES, 4.31f, 2.85f, 10.0f)
        landmark(Scene.LOURES, 1.44f, 2.31f, 0.21f)
        landmark(Scene.LOURES, -4.51f, 15.7f, 6.62f)
        landmark(Scene.LOURES, -0.82f, 9.69f, 2.79f)
        landmark(Scene.LOURES, 8.77f, 27.17f, 2.98f)
        // Lille • Vieille Bourse
        landmark(Scene.LILLE, 4.01f, -7.07f, 0.0f)
        landmark(Scene.LILLE, -6.4f, -1.53f, 3.9f)
        landmark(Scene.LILLE, 8.8f, 1.93f, 3.9f)
        landmark(Scene.LILLE, -0.47f, -2.93f, 10.7f)
        landmark(Scene.LILLE, -7.6f, -8.2f, 5.0f)
        landmark(Scene.LILLE, -9.1f, 18.7f, 5.0f)
        // Terrassa • Masia Freixa
        landmark(Scene.TERRASSA, 4.67f, 7.95f, 8.8f)
        landmark(Scene.TERRASSA, -6.36f, -1.8f, 2.6f)
        landmark(Scene.TERRASSA, 7.36f, 1.0f, 2.6f)
        landmark(Scene.TERRASSA, 0.07f, 2.1f, 5.0f)
        landmark(Scene.TERRASSA, 6.5f, 5.2f, 4.9f)
        // Craiova • Romanescu Park
        landmark(Scene.CRAIOVA, -7.4f, -5.2f, 5.3f)
        landmark(Scene.CRAIOVA, -7.4f, -5.2f, 2.1f)
        landmark(Scene.CRAIOVA, 4.4f, 2.5f, 5.3f)
        landmark(Scene.CRAIOVA, 4.4f, 2.5f, 2.1f)
        landmark(Scene.CRAIOVA, 6.75f, 8.3f, 7.4f)
        landmark(Scene.CRAIOVA, 6.75f, 8.3f, 2.9f)
        // Badalona • Pont del Petroli
        landmark(Scene.BADALONA, -8.9f, -9.2f, 1.6f)
        landmark(Scene.BADALONA, -6.9f, -9.2f, 1.6f)
        landmark(Scene.BADALONA, -4.9f, -9.2f, 1.6f)
        landmark(Scene.BADALONA, 1.7f, -5.0f, 1.6f)
        landmark(Scene.BADALONA, 8.4f, -1.7f, 1.5f)
        // Rennes • Place des Lices
        landmark(Scene.RENNES, 3.19f, -6.61f, 3.04f)
        landmark(Scene.RENNES, 5.98f, -5.09f, 0.0f)
        landmark(Scene.RENNES, 0.48f, -8.27f, -0.1f)
        landmark(Scene.RENNES, -8.14f, 6.67f, 0.2f)
        landmark(Scene.RENNES, -5.05f, 7.67f, 3.8f)
        // Almere • Weerwater
        landmark(Scene.ALMERE, -2.26f, -6.08f, 0.64f)
        landmark(Scene.ALMERE, 8.25f, -4.7f, 0.64f)
        landmark(Scene.ALMERE, 2.55f, -0.51f, 4.06f)
        landmark(Scene.ALMERE, 6.26f, 5.02f, 4.06f)
        landmark(Scene.ALMERE, -2.16f, 0.39f, 2.71f)
        // Krefeld • Linn Castle
        landmark(Scene.KREFELD, 1.75f, -4.6f, 10.8f)
        landmark(Scene.KREFELD, -5.5f, 1.1f, 6.2f)
        landmark(Scene.KREFELD, 4.2f, 2.3f, 7.0f)
        landmark(Scene.KREFELD, 1.75f, -6.2f, 0.2f)
        landmark(Scene.KREFELD, -3.7f, -5.1f, 0.2f)
        // Tilburg • Piushaven
        landmark(Scene.TILBURG, -4.11f, -9.34f, 6.2f)
        landmark(Scene.TILBURG, 1.83f, -7.08f, 6.2f)
        landmark(Scene.TILBURG, 6.54f, -5.29f, 0.34f)
        landmark(Scene.TILBURG, -1.17f, -8.22f, 0.5f)
        landmark(Scene.TILBURG, -6.53f, -2.98f, 6.2f)
        landmark(Scene.TILBURG, -0.58f, -0.72f, 6.2f)
        // Sabadell • Water tower on the Ripoll
        landmark(Scene.SABADELL, -1.5f, 2.0f, 11.27f)
        landmark(Scene.SABADELL, -2.7f, 1.8f, 9.05f)
        landmark(Scene.SABADELL, -0.3f, 2.2f, 9.05f)
        landmark(Scene.SABADELL, -3.35f, 1.6f, 0.12f)
        landmark(Scene.SABADELL, 0.35f, 2.4f, 0.12f)
        landmark(Scene.SABADELL, -1.5f, 0.8f, 5.9f)
        // Halle • Giebichenstein on the Saale
        landmark(Scene.HALLE, -5.37f, 0.35f, 9.55f)
        landmark(Scene.HALLE, -8.0f, 1.09f, 4.45f)
        landmark(Scene.HALLE, 3.31f, 6.34f, 4.2f)
        landmark(Scene.HALLE, 1.31f, 0.76f, 5.2f)
        landmark(Scene.HALLE, -3.6f, -5.5f, 1.6f)
        // Aalborg • Limfjord waterfront
        landmark(Scene.AALBORG, -0.78f, 3.64f, 6.8f)
        landmark(Scene.AALBORG, -4.95f, 0.03f, 5.1f)
        landmark(Scene.AALBORG, 0.35f, -0.42f, 5.65f)
        landmark(Scene.AALBORG, -5.64f, 0.44f, 0.2f)
        landmark(Scene.AALBORG, 4.23f, 0.98f, 1.2f)
        landmark(Scene.AALBORG, 2.58f, -1.76f, 0.2f)
        // Oviedo • Santa María del Naranco
        landmark(Scene.OVIEDO, 3.8f, -3.2f, 8.3f)
        landmark(Scene.OVIEDO, -3.8f, 6.2f, 8.3f)
        landmark(Scene.OVIEDO, 2.3f, -4.7f, 2.0f)
        landmark(Scene.OVIEDO, 5.6f, -2.1f, 2.0f)
        landmark(Scene.OVIEDO, -5.6f, 5.1f, 2.0f)
        // Mainz • Cathedral and Rhine
        landmark(Scene.MAINZ, -3.56f, 0.66f, 11.34f)
        landmark(Scene.MAINZ, 5.21f, 2.2f, 9.32f)
        landmark(Scene.MAINZ, -7.02f, -1.05f, 0.27f)
        landmark(Scene.MAINZ, 7.55f, 2.61f, 2.7f)
        landmark(Scene.MAINZ, 0.0f, -7.77f, 2.1f)
        landmark(Scene.MAINZ, 6.65f, 0.21f, 7.56f)
        // Košice • St Elisabeth's Cathedral
        landmark(Scene.KOSICE, -3.71f, 1.03f, 10.05f)
        landmark(Scene.KOSICE, -2.1f, -3.51f, 7.2f)
        landmark(Scene.KOSICE, -3.86f, -1.58f, 0.3f)
        landmark(Scene.KOSICE, 1.91f, -3.7f, 0.4f)
        landmark(Scene.KOSICE, 6.52f, 2.1f, 0.3f)
        landmark(Scene.KOSICE, 5.22f, 1.63f, 7.1f)
        // Cartagena • Roman theatre and harbour
        landmark(Scene.CARTAGENA, -8.15f, -7.25f, 4.2f)
        landmark(Scene.CARTAGENA, -4.91f, 4.92f, 4.3f)
        landmark(Scene.CARTAGENA, 1.86f, 5.81f, 4.3f)
        landmark(Scene.CARTAGENA, 7.27f, 1.66f, 4.2f)
        landmark(Scene.CARTAGENA, -3.94f, -6.87f, 1.57f)
        landmark(Scene.CARTAGENA, 4.47f, -2.48f, 4.3f)
        // Galați • Danube embankment
        landmark(Scene.GALATI, -2.95f, -4.51f, 6.94f)
        landmark(Scene.GALATI, -2.46f, -5.51f, 2.99f)
        landmark(Scene.GALATI, -6.39f, -7.51f, 0.1f)
        landmark(Scene.GALATI, 3.45f, -2.72f, 0.1f)
        landmark(Scene.GALATI, -2.4f, -5.63f, -1.74f)
        landmark(Scene.GALATI, 2.88f, -2.52f, -2.9f)
        // Oulu • Market square
        landmark(Scene.OULU, 1.6f, -1.5f, 5.75f)
        landmark(Scene.OULU, 0.05f, -1.5f, 3.3f)
        landmark(Scene.OULU, 3.15f, -1.5f, 3.3f)
        landmark(Scene.OULU, 1.6f, -1.5f, 0.9f)
        landmark(Scene.OULU, -4.48f, -10.13f, 5.6f)
        // Erfurt • Merchants' Bridge
        landmark(Scene.ERFURT, -9.15f, -15.46f, 7.05f)
        landmark(Scene.ERFURT, -5.38f, -15.11f, 10.0f)
        landmark(Scene.ERFURT, 3.52f, -2.26f, 4.6f)
        landmark(Scene.ERFURT, 10.78f, 7.04f, 4.3f)
        landmark(Scene.ERFURT, 4.27f, -2.6f, 0.1f)
        // Lübeck • Holstentor
        landmark(Scene.LUBECK, -3.68f, 0.4f, 10.85f)
        landmark(Scene.LUBECK, 3.51f, -0.23f, 10.85f)
        landmark(Scene.LUBECK, -6.17f, 0.62f, 7.0f)
        landmark(Scene.LUBECK, 6.08f, -0.51f, 7.0f)
        landmark(Scene.LUBECK, -0.09f, -0.9f, 0.3f)
        // Messina • Sickle harbour
        landmark(Scene.MESSINA, -2.9f, -4.8f, 10.55f)
        landmark(Scene.MESSINA, -5.8f, -4.8f, 1.9f)
        landmark(Scene.MESSINA, 0.0f, -4.8f, 1.9f)
        landmark(Scene.MESSINA, -3.7f, -4.8f, 7.9f)
        landmark(Scene.MESSINA, -2.1f, -4.8f, 7.9f)
        // Patras • Gulf and Rio Bridge
        landmark(Scene.PATRAS, 3.8f, 0.7f, 9.1f)
        landmark(Scene.PATRAS, -1.05f, -0.47f, 7.4f)
        landmark(Scene.PATRAS, 8.13f, 1.82f, 5.9f)
        landmark(Scene.PATRAS, -0.55f, -2.7f, 0.0f)
        landmark(Scene.PATRAS, 6.86f, -3.22f, 0.0f)
        // Vantaa • St Lawrence church
        landmark(Scene.VANTAA, -6.32f, -2.43f, 10.66f)
        landmark(Scene.VANTAA, 1.54f, -0.9f, 10.66f)
        landmark(Scene.VANTAA, -2.7f, -3.35f, 6.62f)
        landmark(Scene.VANTAA, 6.51f, -1.31f, 2.57f)
        landmark(Scene.VANTAA, -1.28f, -5.81f, 1.2f)
        landmark(Scene.VANTAA, -6.82f, -4.32f, 0.55f)
        // L'Hospitalet • Porta Fira
        landmark(Scene.HOSPITALET, 4.9f, -1.6f, 11.05f)
        landmark(Scene.HOSPITALET, -3.8f, 0.8f, 10.65f)
        landmark(Scene.HOSPITALET, 3.4f, -1.6f, 0.1f)
        landmark(Scene.HOSPITALET, 6.6f, -1.6f, 10.4f)
        landmark(Scene.HOSPITALET, -5.6f, 0.8f, 0.1f)
        landmark(Scene.HOSPITALET, -5.6f, 0.8f, 10.6f)
        // Móstoles • El Soto lake
        landmark(Scene.MOSTOLES, 0.2f, 5.95f, 8.98f)
        landmark(Scene.MOSTOLES, -2.9f, 8.0f, 3.6f)
        landmark(Scene.MOSTOLES, 5.3f, 8.1f, 2.4f)
        landmark(Scene.MOSTOLES, 7.4f, 14.9f, 6.0f)
        landmark(Scene.MOSTOLES, -7.4f, 5.9f, 1.6f)
        landmark(Scene.MOSTOLES, 6.6f, 5.9f, 2.2f)
        // Jerez • Sherry bodegas
        landmark(Scene.JEREZ, 0.19f, 6.91f, 9.66f)
        landmark(Scene.JEREZ, 4.05f, -0.7f, 8.49f)
        landmark(Scene.JEREZ, -6.91f, 1.16f, 1.15f)
        landmark(Scene.JEREZ, -6.91f, 1.16f, 4.07f)
        landmark(Scene.JEREZ, 4.6f, -2.0f, 1.15f)
        landmark(Scene.JEREZ, -2.8f, -0.5f, 6.98f)
        // Linz • Ars Electronica
        landmark(Scene.LINZ, -8.85f, -6.8f, 0.5f)
        landmark(Scene.LINZ, 2.05f, -7.8f, 0.74f)
        landmark(Scene.LINZ, 4.6f, -2.3f, 5.98f)
        landmark(Scene.LINZ, -4.1f, -7.5f, 4.19f)
        landmark(Scene.LINZ, 2.5f, 28.3f, 1.9f)
        landmark(Scene.LINZ, 3.9f, 17.5f, 0.55f)
        // Oberhausen • Gasometer
        landmark(Scene.OBERHAUSEN, 1.7f, 1.1f, 9.6f)
        landmark(Scene.OBERHAUSEN, -1.35f, 4.2f, 9.55f)
        landmark(Scene.OBERHAUSEN, 4.75f, 4.2f, 9.55f)
        landmark(Scene.OBERHAUSEN, 1.7f, 0.94f, 0.6f)
        landmark(Scene.OBERHAUSEN, -1.2f, 2.8f, 0.5f)
        landmark(Scene.OBERHAUSEN, -5.1f, -6.6f, 2.9f)
        // Odense • Andersen quarter
        landmark(Scene.ODENSE, 5.0f, -7.2f, 2.3f)
        landmark(Scene.ODENSE, 0.5f, -3.9f, 2.1f)
        landmark(Scene.ODENSE, 4.2f, -0.3f, 1.9f)
        landmark(Scene.ODENSE, 7.6f, -2.1f, 1.8f)
        landmark(Scene.ODENSE, -0.9f, -10.4f, 1.4f)
        landmark(Scene.ODENSE, -5.4f, -12.8f, 1.9f)
        // Braga • Bom Jesus stairway
        landmark(Scene.BRAGA, -0.22f, -0.5f, 11.12f)
        landmark(Scene.BRAGA, 5.58f, -1.68f, 11.12f)
        landmark(Scene.BRAGA, 2.54f, -1.78f, 8.53f)
        landmark(Scene.BRAGA, -1.47f, -1.41f, 0.43f)
        landmark(Scene.BRAGA, 6.37f, -2.99f, 0.65f)
        landmark(Scene.BRAGA, 2.45f, -2.2f, 2.16f)
        // Pamplona • Walls above the Arga
        landmark(Scene.PAMPLONA, 3.16f, 7.3f, 8.1f)
        landmark(Scene.PAMPLONA, 6.4f, 4.39f, 8.1f)
        landmark(Scene.PAMPLONA, -8.6f, 1.6f, 0.0f)
        landmark(Scene.PAMPLONA, 7.4f, 3.6f, 0.0f)
        landmark(Scene.PAMPLONA, -3.1f, -4.2f, 0.0f)
        // Geneva • Jet d'Eau
        landmark(Scene.GENEVA, 1.3f, -7.0f, -0.4f)
        landmark(Scene.GENEVA, 0.9f, -7.0f, 3.0f)
        landmark(Scene.GENEVA, 1.8f, -7.0f, 9.9f)
        landmark(Scene.GENEVA, 2.6f, -7.0f, 8.6f)
        landmark(Scene.GENEVA, 4.6f, -7.0f, -0.3f)
        landmark(Scene.GENEVA, 7.9f, 19.1f, 4.2f)
        // Turku • Aura river
        landmark(Scene.TURKU, -0.33f, 4.86f, 10.78f)
        landmark(Scene.TURKU, 0.64f, 4.23f, 7.41f)
        landmark(Scene.TURKU, -5.02f, -2.37f, 5.68f)
        landmark(Scene.TURKU, -1.16f, -2.59f, 3.03f)
        landmark(Scene.TURKU, 0.64f, 4.23f, 1.04f)
        // Padua • Prato della Valle
        landmark(Scene.PADUA, 6.09f, 18.49f, 6.0f)
        landmark(Scene.PADUA, 9.08f, 19.27f, 6.4f)
        landmark(Scene.PADUA, 1.05f, 12.5f, 3.13f)
        landmark(Scene.PADUA, -0.6f, 3.0f, 1.6f)
        landmark(Scene.PADUA, -8.42f, 10.3f, 1.9f)
        landmark(Scene.PADUA, -4.61f, 31.34f, 2.9f)
        // Almería • Alcazaba
        landmark(Scene.ALMERIA, -3.48f, -1.26f, 11.06f)
        landmark(Scene.ALMERIA, -7.8f, -4.3f, 9.8f)
        landmark(Scene.ALMERIA, -0.31f, -0.78f, 9.6f)
        landmark(Scene.ALMERIA, 6.39f, 16.03f, 4.7f)
        landmark(Scene.ALMERIA, -2.4f, -7.9f, 4.4f)
        landmark(Scene.ALMERIA, 5.7f, -2.8f, 6.4f)
        // Charleroi • Belfry above the Sambre
        landmark(Scene.CHARLEROI, -4.4f, 3.2f, 10.6f)
        landmark(Scene.CHARLEROI, -7.2f, 8.5f, 3.0f)
        landmark(Scene.CHARLEROI, 1.4f, 4.4f, 3.0f)
        landmark(Scene.CHARLEROI, -4.6f, 2.2f, 0.2f)
        landmark(Scene.CHARLEROI, -2.9f, 6.6f, 5.0f)
        // Alcalá de Henares • Plaza de Cervantes
        landmark(Scene.ALCALA, -5.3f, 3.4f, 5.3f)
        landmark(Scene.ALCALA, -8.45f, 2.5f, 0.0f)
        landmark(Scene.ALCALA, -2.1f, 4.4f, 0.0f)
        landmark(Scene.ALCALA, 1.29f, 18.9f, 6.9f)
        landmark(Scene.ALCALA, 6.13f, 1.5f, 2.9f)
        landmark(Scene.ALCALA, 3.73f, 9.3f, 3.1f)
        // Amadora • Águas Livres aqueduct
        landmark(Scene.AMADORA, 0.6f, -2.0f, 5.65f)
        landmark(Scene.AMADORA, 4.0f, -4.9f, 5.65f)
        landmark(Scene.AMADORA, -2.8f, 0.9f, 5.65f)
        landmark(Scene.AMADORA, -6.2f, 3.7f, 5.65f)
        landmark(Scene.AMADORA, 7.4f, -7.7f, 5.65f)
        landmark(Scene.AMADORA, -0.7f, -0.1f, 8.8f)
        // Rostock • Warnemünde beach
        landmark(Scene.ROSTOCK, 1.7f, 0.0f, 9.8f)
        landmark(Scene.ROSTOCK, 0.41f, 0.0f, 6.5f)
        landmark(Scene.ROSTOCK, 2.99f, 0.0f, 6.5f)
        landmark(Scene.ROSTOCK, 1.7f, -1.5f, 0.1f)
        landmark(Scene.ROSTOCK, 4.62f, -1.0f, 3.3f)
        landmark(Scene.ROSTOCK, 2.77f, -7.43f, 3.3f)
        // Almada • Cristo Rei
        landmark(Scene.ALMADA, -3.0f, 0.0f, 11.0f)
        landmark(Scene.ALMADA, -4.4f, 0.0f, 10.35f)
        landmark(Scene.ALMADA, -1.6f, 0.0f, 10.35f)
        landmark(Scene.ALMADA, -4.4f, -1.2f, 0.5f)
        landmark(Scene.ALMADA, -1.6f, -1.2f, 0.5f)
        landmark(Scene.ALMADA, 5.6f, -10.0f, 11.0f)
        // Debrecen • Great Church
        landmark(Scene.DEBRECEN, -5.1f, 0.6f, 11.0f)
        landmark(Scene.DEBRECEN, 2.95f, 1.6f, 11.0f)
        landmark(Scene.DEBRECEN, -6.2f, 0.1f, 0.1f)
        landmark(Scene.DEBRECEN, 4.15f, 1.3f, 0.1f)
        landmark(Scene.DEBRECEN, -1.0f, 0.2f, 4.9f)
        // Częstochowa • Jasna Góra
        landmark(Scene.CZESTOCHOWA, -1.18f, 8.77f, 11.95f)
        landmark(Scene.CZESTOCHOWA, -5.46f, 9.05f, 4.5f)
        landmark(Scene.CZESTOCHOWA, -4.51f, 0.94f, 2.95f)
        landmark(Scene.CZESTOCHOWA, 7.77f, 3.47f, 2.3f)
        landmark(Scene.CZESTOCHOWA, 2.05f, 3.03f, 2.9f)
        landmark(Scene.CZESTOCHOWA, 0.07f, 3.79f, 5.1f)
        // Brescia • Duomo and castle hill
        landmark(Scene.BRESCIA, 3.11f, 14.39f, 7.93f)
        landmark(Scene.BRESCIA, -0.27f, 11.15f, 0.0f)
        landmark(Scene.BRESCIA, 4.27f, 9.85f, 0.0f)
        landmark(Scene.BRESCIA, 8.7f, 9.9f, 1.2f)
        landmark(Scene.BRESCIA, -1.45f, 12.0f, 5.4f)
        landmark(Scene.BRESCIA, -7.41f, -5.82f, 4.73f)
        // Rzeszów • Lubomirski Castle
        landmark(Scene.RZESZOW, 3.85f, 7.98f, 9.8f)
        landmark(Scene.RZESZOW, 3.85f, 7.98f, 6.0f)
        landmark(Scene.RZESZOW, -5.41f, 9.14f, 2.4f)
        landmark(Scene.RZESZOW, 7.2f, 11.26f, 2.4f)
        landmark(Scene.RZESZOW, 1.62f, 3.85f, 0.6f)
        // Parma • Baptistery
        landmark(Scene.PARMA, 1.47f, 4.75f, 8.8f)
        landmark(Scene.PARMA, -1.65f, 4.75f, 0.0f)
        landmark(Scene.PARMA, 4.6f, 4.75f, 0.0f)
        landmark(Scene.PARMA, -3.62f, 4.79f, 9.4f)
        landmark(Scene.PARMA, -6.1f, 1.4f, 6.7f)
        landmark(Scene.PARMA, -8.44f, -0.56f, 1.4f)
        // Trieste • Piazza Unità
        landmark(Scene.TRIESTE, 2.77f, 2.3f, 5.5f)
        landmark(Scene.TRIESTE, 2.85f, 3.0f, 7.2f)
        landmark(Scene.TRIESTE, -1.77f, 3.1f, 3.2f)
        landmark(Scene.TRIESTE, -5.8f, -9.6f, 4.2f)
        landmark(Scene.TRIESTE, 6.9f, -11.0f, 3.4f)
        landmark(Scene.TRIESTE, -7.8f, 11.7f, 4.9f)
        // Seixal • Tagus sailing barges
        landmark(Scene.SEIXAL, -1.44f, 2.84f, 1.49f)
        landmark(Scene.SEIXAL, -5.49f, 4.99f, 6.56f)
        landmark(Scene.SEIXAL, -8.21f, 5.67f, 8.09f)
        landmark(Scene.SEIXAL, -8.65f, 6.67f, 0.03f)
        landmark(Scene.SEIXAL, -5.29f, 3.58f, -0.93f)
        landmark(Scene.SEIXAL, -1.57f, 2.91f, -0.93f)
        // Liège • Guillemins station
        landmark(Scene.LIEGE, -0.52f, -1.65f, 4.4f)
        landmark(Scene.LIEGE, -7.9f, 0.2f, 1.7f)
        landmark(Scene.LIEGE, 5.4f, 0.6f, 2.0f)
        landmark(Scene.LIEGE, -0.7f, 0.4f, 0.8f)
        landmark(Scene.LIEGE, -1.87f, 6.75f, 4.4f)
        // Leganés • Polvoranca
        landmark(Scene.LEGANES, -1.24f, 0.15f, 9.75f)
        landmark(Scene.LEGANES, -6.71f, -2.76f, 8.05f)
        landmark(Scene.LEGANES, -8.38f, -0.25f, 1.4f)
        landmark(Scene.LEGANES, -5.54f, -5.59f, 1.4f)
        landmark(Scene.LEGANES, 1.77f, -1.88f, 1.4f)
        landmark(Scene.LEGANES, 2.34f, 0.24f, 4.8f)
        // Tromsø • Arctic Cathedral
        landmark(Scene.TROMSO, 1.1f, 2.0f, 7.26f)
        landmark(Scene.TROMSO, -1.53f, 3.34f, 0.36f)
        landmark(Scene.TROMSO, 3.73f, 0.66f, 0.36f)
        landmark(Scene.TROMSO, 1.2f, 2.2f, 4.31f)
        landmark(Scene.TROMSO, 4.91f, 9.48f, 4.77f)
        // Prato • Emperor's Castle
        landmark(Scene.PRATO, -5.6f, 4.7f, 3.4f)
        landmark(Scene.PRATO, 1.1f, -0.2f, 3.4f)
        landmark(Scene.PRATO, 6.0f, 6.4f, 3.4f)
        landmark(Scene.PRATO, -0.7f, 11.4f, 3.4f)
        landmark(Scene.PRATO, -3.5f, 21.0f, 5.6f)
        // Getafe • Cerro de los Ángeles
        landmark(Scene.GETAFE, 1.23f, 0.1f, 11.3f)
        landmark(Scene.GETAFE, 2.68f, -0.63f, 10.35f)
        landmark(Scene.GETAFE, -0.39f, 0.25f, 10.35f)
        landmark(Scene.GETAFE, 3.9f, -4.58f, 1.72f)
        landmark(Scene.GETAFE, -3.52f, -2.45f, 1.72f)
        landmark(Scene.GETAFE, 5.92f, 2.45f, 0.2f)
        // Burgas • Pink salt pans
        landmark(Scene.BURGAS, 2.31f, 24.35f, 4.59f)
        landmark(Scene.BURGAS, 5.14f, 23.47f, 4.15f)
        landmark(Scene.BURGAS, 8.49f, 26.66f, 2.96f)
        landmark(Scene.BURGAS, -4.1f, 15.5f, 2.36f)
        landmark(Scene.BURGAS, 6.82f, 5.35f, 1.87f)
        landmark(Scene.BURGAS, -8.48f, 86.0f, -10.15f)
        // Kassel • Hercules and cascades
        landmark(Scene.KASSEL, -4.13f, 3.26f, 10.35f)
        landmark(Scene.KASSEL, -8.42f, 0.01f, 3.97f)
        landmark(Scene.KASSEL, -0.79f, 1.59f, 3.97f)
        landmark(Scene.KASSEL, 3.76f, 44.61f, -8.97f)
        landmark(Scene.KASSEL, 6.83f, 60.72f, -10.4f)
        landmark(Scene.KASSEL, 9.94f, 59.4f, -10.8f)
        // Radom • Village windmills
        landmark(Scene.RADOM, -3.65f, 1.06f, 10.17f)
        landmark(Scene.RADOM, 0.02f, 2.91f, 8.77f)
        landmark(Scene.RADOM, -2.11f, -0.36f, 6.28f)
        landmark(Scene.RADOM, -3.16f, 1.15f, 2.44f)
        landmark(Scene.RADOM, 1.76f, 2.45f, 6.73f)
        landmark(Scene.RADOM, -1.71f, 0.24f, 1.15f)
        // Breda • Spanjaardsgat
        landmark(Scene.BREDA, -7.6f, -4.2f, -0.6f)
        landmark(Scene.BREDA, -5.5f, -4.0f, 5.4f)
        landmark(Scene.BREDA, -1.35f, 0.45f, 1.0f)
        landmark(Scene.BREDA, 2.8f, 4.9f, 5.4f)
        landmark(Scene.BREDA, 4.9f, 4.4f, -0.6f)
        landmark(Scene.BREDA, 7.35f, 16.6f, 6.0f)
        // Fuenlabrada • Fuente de las Escaleras
        landmark(Scene.FUENLABRADA, -1.5f, 1.43f, 8.4f)
        landmark(Scene.FUENLABRADA, -4.1f, -4.0f, 0.6f)
        landmark(Scene.FUENLABRADA, -5.0f, -1.2f, 2.95f)
        landmark(Scene.FUENLABRADA, 5.4f, -1.5f, 0.6f)
        landmark(Scene.FUENLABRADA, 2.75f, 2.2f, 4.9f)
        landmark(Scene.FUENLABRADA, -0.76f, -5.18f, 0.6f)
        // Toruń • Vistula skyline
        landmark(Scene.TORUN, -1.1f, -4.0f, 9.0f)
        landmark(Scene.TORUN, -2.4f, -4.3f, 8.6f)
        landmark(Scene.TORUN, -1.1f, -4.0f, 5.74f)
        landmark(Scene.TORUN, 4.65f, -1.3f, 7.5f)
        landmark(Scene.TORUN, 7.2f, -0.75f, 5.9f)
        landmark(Scene.TORUN, -1.1f, -4.0f, 2.0f)
        // San Sebastián • La Concha bay
        landmark(Scene.SANSEBASTIAN, -6.35f, -1.3f, 7.2f)
        landmark(Scene.SANSEBASTIAN, -4.75f, 76.6f, -4.9f)
        landmark(Scene.SANSEBASTIAN, -0.72f, 62.6f, -6.1f)
        landmark(Scene.SANSEBASTIAN, 5.15f, 91.2f, -8.1f)
        landmark(Scene.SANSEBASTIAN, 9.75f, 57.6f, -6.3f)
        landmark(Scene.SANSEBASTIAN, 0.9f, 1.45f, 3.2f)
        // Leverkusen • Japanese Garden
        landmark(Scene.LEVERKUSEN, -6.16f, -6.5f, 0.89f)
        landmark(Scene.LEVERKUSEN, -3.23f, -7.59f, 2.47f)
        landmark(Scene.LEVERKUSEN, -0.29f, -8.68f, 0.89f)
        landmark(Scene.LEVERKUSEN, 1.88f, -5.18f, 1.75f)
        landmark(Scene.LEVERKUSEN, 4.46f, -2.31f, 3.6f)
        landmark(Scene.LEVERKUSEN, 6.94f, -3.95f, 0.5f)
        // Haarlem • Spaarne and De Adriaan
        landmark(Scene.HAARLEM, 0.15f, -2.17f, 10.52f)
        landmark(Scene.HAARLEM, -5.04f, -3.77f, 10.52f)
        landmark(Scene.HAARLEM, -5.54f, -1.5f, 4.43f)
        landmark(Scene.HAARLEM, -0.26f, -1.5f, 4.43f)
        landmark(Scene.HAARLEM, -2.9f, -3.4f, 0.0f)
        // Plzeň • Cathedral & Great Synagogue
        landmark(Scene.PLZEN, 3.15f, 2.34f, 11.42f)
        landmark(Scene.PLZEN, 3.24f, 1.71f, 5.98f)
        landmark(Scene.PLZEN, 2.74f, -3.24f, 1.68f)
        landmark(Scene.PLZEN, -4.9f, 17.72f, 6.67f)
        landmark(Scene.PLZEN, -1.34f, 18.22f, 6.67f)
        landmark(Scene.PLZEN, -3.04f, 17.37f, 2.41f)
        // Taranto • Aragonese Castle
        landmark(Scene.TARANTO, -8.25f, -3.2f, 1.7f)
        landmark(Scene.TARANTO, -7.25f, -3.1f, 3.05f)
        landmark(Scene.TARANTO, -0.35f, -3.95f, 0.2f)
        landmark(Scene.TARANTO, -5.05f, -7.7f, 0.9f)
        landmark(Scene.TARANTO, 3.2f, -0.5f, 0.0f)
        landmark(Scene.TARANTO, 2.46f, 4.87f, 3.0f)
        // Nijmegen • Waal Bridge
        landmark(Scene.NIJMEGEN, -7.4f, -7.5f, 1.2f)
        landmark(Scene.NIJMEGEN, -2.76f, -0.28f, 5.9f)
        landmark(Scene.NIJMEGEN, 2.57f, 7.94f, 1.0f)
        landmark(Scene.NIJMEGEN, 5.72f, 8.46f, 3.0f)
        landmark(Scene.NIJMEGEN, 8.36f, 9.01f, 3.2f)
        landmark(Scene.NIJMEGEN, 8.75f, 14.7f, 5.0f)
        // Castellón de la Plana • El Fadrí
        landmark(Scene.CASTELLON, 0f, -5f, 10.9f)
        landmark(Scene.CASTELLON, 0f, -5f, 8.9f)
        landmark(Scene.CASTELLON, 0f, -5f, 5.6f)
        landmark(Scene.CASTELLON, 4.6f, -8.4f, 3.9f)
        landmark(Scene.CASTELLON, -5.2f, -5.6f, 3.2f)
        landmark(Scene.CASTELLON, -2.75f, -11.4f, 3.2f)
        // Linköping • Berg locks
        landmark(Scene.LINKOPING, 1.98f, 12.28f, -1.42f)
        landmark(Scene.LINKOPING, 4.62f, 11.72f, -1.42f)
        landmark(Scene.LINKOPING, -0.93f, -1.42f, -0.26f)
        landmark(Scene.LINKOPING, 1.71f, -1.98f, -0.26f)
        landmark(Scene.LINKOPING, -2.39f, -8.26f, 0.32f)
        landmark(Scene.LINKOPING, 0.25f, -8.82f, 0.32f)
        // Hagen • Hohenlimburg Castle
        landmark(Scene.HAGEN, -7.3f, 1.9f, 3.45f)
        landmark(Scene.HAGEN, 0.85f, 4.95f, 3.3f)
        landmark(Scene.HAGEN, -1.8f, -1.6f, 1.05f)
        landmark(Scene.HAGEN, 0.85f, -2.2f, 1.6f)
        landmark(Scene.HAGEN, 4.5f, -1.0f, -0.7f)
        landmark(Scene.HAGEN, 7.4f, 35.4f, -7.7f)
        // Potsdam • Sanssouci
        landmark(Scene.POTSDAM, 0.04f, 0.36f, 3.5f)
        landmark(Scene.POTSDAM, -8.05f, 0.95f, 1.9f)
        landmark(Scene.POTSDAM, 8.07f, -0.75f, 1.9f)
        landmark(Scene.POTSDAM, -2.06f, -19.59f, 3.3f)
        landmark(Scene.POTSDAM, -0.82f, -7.76f, -1.55f)
        landmark(Scene.POTSDAM, -7.59f, 11.05f, 3.18f)
        // Apeldoorn • Het Loo Palace
        landmark(Scene.APELDOORN, -1.95f, 1.05f, 4.42f)
        landmark(Scene.APELDOORN, 1.95f, 1.05f, 4.42f)
        landmark(Scene.APELDOORN, 0f, -0.2f, 3.5f)
        landmark(Scene.APELDOORN, -8.3f, 1.15f, 1.41f)
        landmark(Scene.APELDOORN, 8.3f, 1.15f, 1.41f)
        landmark(Scene.APELDOORN, 0f, -0.15f, 0.1f)
        // Oeiras • São Julião da Barra
        landmark(Scene.OEIRAS, -0.15f, 0.7f, 6.9f)
        landmark(Scene.OEIRAS, -7.91f, -0.15f, 2.75f)
        landmark(Scene.OEIRAS, 7.35f, -1.46f, 2.75f)
        landmark(Scene.OEIRAS, 4.24f, 7.72f, 2.75f)
        landmark(Scene.OEIRAS, -2.81f, -3.2f, 2.9f)
        // Odivelas • São Dinis monastery
        landmark(Scene.ODIVELAS, -0.7f, -2.5f, 7.3f)
        landmark(Scene.ODIVELAS, -0.85f, -4.19f, 1.2f)
        landmark(Scene.ODIVELAS, -7.73f, 1.52f, 6.3f)
        landmark(Scene.ODIVELAS, -5.77f, -2.84f, 1.6f)
        landmark(Scene.ODIVELAS, 4.07f, -1.5f, 1.5f)
        landmark(Scene.ODIVELAS, 5.4f, 10.45f, 3.2f)
        // Modena • Ghirlandina
        landmark(Scene.MODENA, -1.0f, 13.6f, 8.9f)
        landmark(Scene.MODENA, -8.6f, 15.8f, 4.3f)
        landmark(Scene.MODENA, 5.6f, 13.1f, 3.7f)
        landmark(Scene.MODENA, -1.9f, 1.6f, 0.3f)
        landmark(Scene.MODENA, -7.8f, -2.6f, 0.36f)
        landmark(Scene.MODENA, 7.55f, -5.5f, 2.7f)
        // Basel • Minster and the Rhine
        landmark(Scene.BASEL, 8.02f, 11.53f, 8.04f)
        landmark(Scene.BASEL, 6.99f, 13.18f, 7.84f)
        landmark(Scene.BASEL, 2.17f, 9.02f, 1.86f)
        landmark(Scene.BASEL, 8.65f, 11.4f, 1.86f)
        landmark(Scene.BASEL, 5.53f, 8.84f, 1.86f)
        landmark(Scene.BASEL, -8.75f, 48.5f, 1.39f)
        // Kragujevac • Prince's Arsenal
        landmark(Scene.KRAGUJEVAC, -1.87f, 0.06f, 5.3f)
        landmark(Scene.KRAGUJEVAC, -5.76f, 1.24f, 2.25f)
        landmark(Scene.KRAGUJEVAC, 2.16f, -0.44f, 0.1f)
        landmark(Scene.KRAGUJEVAC, -5.12f, 8.4f, 8.4f)
        landmark(Scene.KRAGUJEVAC, 3.56f, 2.23f, 7.6f)
        landmark(Scene.KRAGUJEVAC, 0.25f, -3.2f, 0.9f)
        // Gondomar • Gramido on the Douro
        landmark(Scene.GONDOMAR, -2.21f, -5.03f, 4.94f)
        landmark(Scene.GONDOMAR, 1.74f, -5.29f, 3.72f)
        landmark(Scene.GONDOMAR, 1.45f, -5.22f, 0.03f)
        landmark(Scene.GONDOMAR, -3.77f, -8.66f, 3.72f)
        landmark(Scene.GONDOMAR, -6.06f, -10.18f, 2.21f)
        landmark(Scene.GONDOMAR, -5.97f, -9.97f, 0.03f)
        // Mülheim an der Ruhr • Wasserbahnhof
        landmark(Scene.MULHEIM, 3.28f, -4.67f, 3.46f)
        landmark(Scene.MULHEIM, -3.68f, -2.13f, 3.46f)
        landmark(Scene.MULHEIM, 3.97f, -6.57f, 0.35f)
        landmark(Scene.MULHEIM, -5.43f, -3.15f, 0.35f)
        landmark(Scene.MULHEIM, 2.0f, -11.2f, 1.8f)
        // Heraklion • Koules fortress
        landmark(Scene.HERAKLION, 3.3f, -2.0f, 1.55f)
        landmark(Scene.HERAKLION, -1.2f, -5.2f, 1.3f)
        landmark(Scene.HERAKLION, 1.1f, -2.84f, 4.1f)
        landmark(Scene.HERAKLION, -3.3f, 17.7f, 1.2f)
        landmark(Scene.HERAKLION, 5.35f, 34.2f, 1.4f)
        landmark(Scene.HERAKLION, 14.0f, 188f, -27.3f)
        // Saarbrücken • Old Bridge
        landmark(Scene.SAARBRUCKEN, -5.05f, 14.2f, 6.3f)
        landmark(Scene.SAARBRUCKEN, -9.15f, 14.9f, 4.85f)
        landmark(Scene.SAARBRUCKEN, 4.25f, 20.8f, 5.7f)
        landmark(Scene.SAARBRUCKEN, 7.9f, 39.5f, 1.8f)
        landmark(Scene.SAARBRUCKEN, 0.73f, 10.57f, 0.8f)
        landmark(Scene.SAARBRUCKEN, 7.43f, -6.03f, 0.2f)
        // Reggio Calabria • Strait of Messina
        landmark(Scene.REGGIOCALABRIA, 6.6f, 8.66f, 5.4f)
        landmark(Scene.REGGIOCALABRIA, 6.6f, 8.66f, 3.4f)
        landmark(Scene.REGGIOCALABRIA, 1.0f, 8.4f, 0.1f)
        landmark(Scene.REGGIOCALABRIA, 4.0f, 13.4f, 0.0f)
        // Darmstadt • Mathildenhöhe
        landmark(Scene.DARMSTADT, -2.93f, 5.45f, 9.4f)
        landmark(Scene.DARMSTADT, -1.31f, 4.92f, 3.9f)
        landmark(Scene.DARMSTADT, -0.07f, -1.94f, 4.2f)
        landmark(Scene.DARMSTADT, 5.2f, -3.0f, 5.0f)
        landmark(Scene.DARMSTADT, 2.98f, -4.86f, 1.7f)
        landmark(Scene.DARMSTADT, 5.2f, -3.0f, 6.2f)
        // Piraeus • Mikrolimano harbour
        landmark(Scene.PIRAEUS, -1.45f, -10.1f, 1.3f)
        landmark(Scene.PIRAEUS, 2.0f, -9.95f, 1.3f)
        landmark(Scene.PIRAEUS, -6.6f, -0.7f, 0.0f)
        landmark(Scene.PIRAEUS, 6.8f, -0.7f, 0.0f)
        landmark(Scene.PIRAEUS, 0.1f, 8.2f, 0.0f)
        landmark(Scene.PIRAEUS, 1.5f, 20.7f, 3.5f)
        // Reims • Vineyards and the cathedral
        landmark(Scene.REIMS, -7.33f, 7.79f, 8.48f)
        landmark(Scene.REIMS, -5.33f, 5.04f, 8.48f)
        landmark(Scene.REIMS, 2.41f, 12.76f, 8.38f)
        landmark(Scene.REIMS, 4.3f, 14.14f, 3.03f)
        landmark(Scene.REIMS, -6.9f, 6.0f, 0.81f)
        landmark(Scene.REIMS, 2.35f, 8.92f, 3.33f)
        // Toulon • Harbour and Mont Faron
        landmark(Scene.TOULON, -0.37f, 0.93f, 1.95f)
        landmark(Scene.TOULON, 4.73f, 12.06f, 5.1f)
        landmark(Scene.TOULON, -2.45f, 33.7f, 1.7f)
        landmark(Scene.TOULON, -5.85f, 10.1f, 3.75f)
        landmark(Scene.TOULON, 7.9f, 4.5f, 2.4f)
        landmark(Scene.TOULON, 11.47f, 177.6f, -23.02f)
        // Saint-Étienne • Couriot colliery
        landmark(Scene.SAINTETIENNE, -1.56f, 9.29f, 7.95f)
        landmark(Scene.SAINTETIENNE, -2.02f, 8.71f, 1.35f)
        landmark(Scene.SAINTETIENNE, -6.43f, 29.0f, 3.93f)
        landmark(Scene.SAINTETIENNE, 3.13f, 31.0f, 3.85f)
        landmark(Scene.SAINTETIENNE, 3.01f, -18.85f, 5.6f)
        landmark(Scene.SAINTETIENNE, 6.86f, -20.32f, 5.6f)
        // Arnhem • John Frost Bridge
        landmark(Scene.ARNHEM, -4.1f, 0.3f, 8.5f)
        landmark(Scene.ARNHEM, -4.1f, 0.3f, 0.35f)
        landmark(Scene.ARNHEM, 0.9f, 3.8f, 2.5f)
        landmark(Scene.ARNHEM, 4.92f, -6.36f, 0.95f)
        landmark(Scene.ARNHEM, 7.7f, -11.0f, 3.7f)
        // Santander • La Magdalena
        landmark(Scene.SANTANDER, -0.85f, 4.6f, 6.0f)
        landmark(Scene.SANTANDER, -1.5f, 1.6f, 0.3f)
        landmark(Scene.SANTANDER, -6.0f, -1.5f, 2.2f)
        landmark(Scene.SANTANDER, 6.7f, 54.6f, -6.2f)
        landmark(Scene.SANTANDER, 9.0f, 20.6f, -2.2f)
        // Burgos • Cathedral and the Arlanzón
        landmark(Scene.BURGOS, -6.55f, 6.33f, 9.31f)
        landmark(Scene.BURGOS, -5.76f, 3.39f, 9.31f)
        landmark(Scene.BURGOS, -7.31f, 6.78f, 0.4f)
        landmark(Scene.BURGOS, -0.89f, 6.27f, 6.9f)
        landmark(Scene.BURGOS, 5.33f, 1.67f, 1.6f)
        landmark(Scene.BURGOS, 2.55f, -4.7f, 0.2f)
        // Matosinhos • Anémona and the beach
        landmark(Scene.MATOSINHOS, -2.65f, 4.61f, 8.6f)
        landmark(Scene.MATOSINHOS, 6.65f, -8.45f, 8.8f)
        landmark(Scene.MATOSINHOS, 5.55f, -2.4f, 6.5f)
        landmark(Scene.MATOSINHOS, -2.75f, -2.4f, 4.4f)
        landmark(Scene.MATOSINHOS, -1.9f, -5.0f, 4.2f)
        landmark(Scene.MATOSINHOS, 1.9f, -2.0f, 1.3f)
        // Reggio Emilia • Mediopadana station
        landmark(Scene.REGGIOEMILIA, -9.92f, -5.25f, 2.95f)
        landmark(Scene.REGGIOEMILIA, 7.43f, 3.21f, 2.05f)
        landmark(Scene.REGGIOEMILIA, 8.45f, 10.78f, 5.0f)
        landmark(Scene.REGGIOEMILIA, -0.3f, 24.78f, 3.32f)
        landmark(Scene.REGGIOEMILIA, -11.03f, 35.6f, 1.48f)
        landmark(Scene.REGGIOEMILIA, -2.82f, 38.6f, 0.55f)
        // Ludwigshafen • Rhine chemical works
        landmark(Scene.LUDWIGSHAFEN, 1.03f, 19.52f, 8.7f)
        landmark(Scene.LUDWIGSHAFEN, -1.62f, 20.03f, 5.6f)
        landmark(Scene.LUDWIGSHAFEN, -1.85f, 19.06f, 0.1f)
        landmark(Scene.LUDWIGSHAFEN, 4.51f, 17.49f, 0.1f)
        landmark(Scene.LUDWIGSHAFEN, 8.03f, 25.4f, 6.0f)
        // Kielce • Kadzielnia quarry
        landmark(Scene.KIELCE, -3.1f, 14.2f, 2.7f)
        landmark(Scene.KIELCE, -5.6f, 9.8f, -4.5f)
        landmark(Scene.KIELCE, 6.1f, 14.2f, -0.45f)
        landmark(Scene.KIELCE, 1.05f, 36.4f, 1.4f)
        landmark(Scene.KIELCE, 7.5f, 37.4f, 0.9f)
        landmark(Scene.KIELCE, -9.05f, 44.4f, -0.4f)
        // Oradea • Crișul Repede
        landmark(Scene.ORADEA, -1.58f, -3.99f, 11.05f)
        landmark(Scene.ORADEA, 0.77f, -3.99f, 6.9f)
        landmark(Scene.ORADEA, -3.93f, -3.99f, 6.9f)
        landmark(Scene.ORADEA, -1.91f, -6.77f, 1.1f)
        landmark(Scene.ORADEA, 7.06f, -7.12f, 11.3f)
        landmark(Scene.ORADEA, 7.06f, -7.77f, 6.62f)
        // Alcorcón • Valderas castles
        landmark(Scene.ALCORCON, 2.55f, 1.92f, 10.0f)
        landmark(Scene.ALCORCON, 0.06f, 0.63f, 8.2f)
        landmark(Scene.ALCORCON, 7.24f, -0.63f, 8.2f)
        landmark(Scene.ALCORCON, 3.41f, -1.38f, 1.0f)
        landmark(Scene.ALCORCON, -4.63f, 8.42f, 5.4f)
        landmark(Scene.ALCORCON, -3.37f, 8.0f, 0.6f)
        // Albacete • September fair
        landmark(Scene.ALBACETE, -0.76f, -9.3f, 6.4f)
        landmark(Scene.ALBACETE, 2.5f, -9.3f, 6.4f)
        landmark(Scene.ALBACETE, -3.6f, -9.35f, 3.9f)
        landmark(Scene.ALBACETE, 5.4f, -9.25f, 3.9f)
        landmark(Scene.ALBACETE, 0.74f, 5.6f, 3.2f)
        landmark(Scene.ALBACETE, 7.0f, 14.7f, 4.6f)
        // Hamm • Glass Elephant
        landmark(Scene.HAMM, -2.53f, 1.84f, 10.53f)
        landmark(Scene.HAMM, -5.6f, 5.65f, 8.13f)
        landmark(Scene.HAMM, 6.96f, 6.86f, 6.96f)
        landmark(Scene.HAMM, -6.85f, -1.91f, 0.71f)
        landmark(Scene.HAMM, -0.13f, 0.69f, 0.0f)
        // Ploiești • Central Market Halls
        landmark(Scene.PLOIESTI, 4.23f, -1.67f, 9.66f)
        landmark(Scene.PLOIESTI, -0.56f, 3.85f, 6.93f)
        landmark(Scene.PLOIESTI, 0.2f, -2.28f, 2.1f)
        landmark(Scene.PLOIESTI, -6.46f, -2.86f, 2.31f)
        landmark(Scene.PLOIESTI, -5.9f, 38.0f, -0.17f)
        // Oldenburg • Palace garden
        landmark(Scene.OLDENBURG, -0.71f, 7.5f, 5.85f)
        landmark(Scene.OLDENBURG, -7.6f, 12.4f, 7.0f)
        landmark(Scene.OLDENBURG, -1.3f, 1.9f, 0.0f)
        landmark(Scene.OLDENBURG, 6.5f, -1.4f, 0.0f)
        landmark(Scene.OLDENBURG, 8.2f, 4.9f, 2.0f)
        // Sosnowiec • Three Emperors' Corner
        landmark(Scene.SOSNOWIEC, -0.14f, -1.16f, 1.66f)
        landmark(Scene.SOSNOWIEC, -1.1f, -5.25f, 1.6f)
        landmark(Scene.SOSNOWIEC, 1.22f, -5.05f, 1.6f)
        landmark(Scene.SOSNOWIEC, 0.0f, -7.1f, -0.96f)
        landmark(Scene.SOSNOWIEC, -3.85f, 42.0f, -1.4f)
        landmark(Scene.SOSNOWIEC, -9.67f, 51.5f, -2.9f)
        // Stavanger • Old Stavanger
        landmark(Scene.STAVANGER, 0f, 0.4f, 9.25f)
        landmark(Scene.STAVANGER, -1.75f, 0.4f, 7.95f)
        landmark(Scene.STAVANGER, 1.75f, 0.4f, 7.95f)
        landmark(Scene.STAVANGER, -1.65f, 0.4f, 2.7f)
        landmark(Scene.STAVANGER, 1.65f, 0.4f, 2.7f)
        landmark(Scene.STAVANGER, 0f, -1.3f, 5.5f)
        // Luxembourg • Grund & the Bock
        landmark(Scene.LUXEMBOURG, -1.67f, 0.41f, 5.5f)
        landmark(Scene.LUXEMBOURG, 5.87f, -1.11f, 5.5f)
        landmark(Scene.LUXEMBOURG, -3.13f, -0.97f, 0.1f)
        landmark(Scene.LUXEMBOURG, 6.67f, -2.96f, 0.1f)
        landmark(Scene.LUXEMBOURG, -4.87f, -11.39f, 11.6f)
        // Luleå • Gammelstad church town
        landmark(Scene.LULEA, 1.2f, -0.78f, 6.51f)
        landmark(Scene.LULEA, -6.37f, 6.79f, 6.51f)
        landmark(Scene.LULEA, -8.47f, 2.81f, 0.0f)
        landmark(Scene.LULEA, -0.5f, -2.48f, 0.0f)
        landmark(Scene.LULEA, 6.25f, -7.5f, 10.74f)
        landmark(Scene.LULEA, 8.17f, -7.5f, 0.0f)
        // Sundsvall • Stone City
        landmark(Scene.SUNDSVALL, -0.32f, 7.58f, 8.62f)
        landmark(Scene.SUNDSVALL, -5.58f, 2.12f, 6.2f)
        landmark(Scene.SUNDSVALL, -5.57f, 1.91f, 0.1f)
        landmark(Scene.SUNDSVALL, 0.39f, 6.87f, 0.1f)
        landmark(Scene.SUNDSVALL, 2.0f, 0.0f, 3.2f)
        landmark(Scene.SUNDSVALL, 2.0f, -0.85f, 0.05f)
        // Cagliari • Flamingo lagoon
        landmark(Scene.CAGLIARI, 0.0f, 15.6f, 7.25f)
        landmark(Scene.CAGLIARI, 1.0f, 17.5f, 6.85f)
        landmark(Scene.CAGLIARI, 5.7f, 14.5f, 7.3f)
        landmark(Scene.CAGLIARI, -2.75f, 18.2f, 6.4f)
        landmark(Scene.CAGLIARI, -7.2f, 11.9f, 2.8f)
        landmark(Scene.CAGLIARI, -5.4f, 9.5f, 0.5f)
        // Gliwice • Wooden radio tower
        landmark(Scene.GLIWICE, 0.0f, 0.0f, 0.1f)
        landmark(Scene.GLIWICE, -1.25f, -1.25f, 0.1f)
        landmark(Scene.GLIWICE, 1.25f, -1.25f, 0.1f)
        landmark(Scene.GLIWICE, 0.0f, 0.0f, 5.5f)
        landmark(Scene.GLIWICE, 0.0f, 0.0f, 11.0f)
        // Haarlemmermeer • Cruquius engine house
        landmark(Scene.HAARLEMMERMEER, -0.6f, 1.6f, 9.3f)
        landmark(Scene.HAARLEMMERMEER, -0.6f, -1.9f, 8.1f)
        landmark(Scene.HAARLEMMERMEER, -6.16f, 2.28f, 5.1f)
        landmark(Scene.HAARLEMMERMEER, 4.96f, 0.92f, 5.1f)
        landmark(Scene.HAARLEMMERMEER, -7.0f, 8.0f, 3.9f)
        landmark(Scene.HAARLEMMERMEER, -0.6f, -4.7f, 0.6f)
        // Le Havre • Container arches
        landmark(Scene.LEHAVRE, -1.03f, 0.4f, 9.6f)
        landmark(Scene.LEHAVRE, -4.75f, -1.75f, 0.3f)
        landmark(Scene.LEHAVRE, 4.7f, -3.1f, 0.3f)
        landmark(Scene.LEHAVRE, 8.06f, 38.0f, 1.6f)
        landmark(Scene.LEHAVRE, -8.25f, -2.6f, 0.95f)
        // Osnabrück • Cathedral & town hall
        landmark(Scene.OSNABRUCK, 0.91f, 0.44f, 10.55f)
        landmark(Scene.OSNABRUCK, -2.81f, -1.56f, 10.03f)
        landmark(Scene.OSNABRUCK, -3.28f, -2.7f, 0.3f)
        landmark(Scene.OSNABRUCK, 2.66f, -0.3f, 0.3f)
        landmark(Scene.OSNABRUCK, -7.32f, 6.2f, 3.68f)
        landmark(Scene.OSNABRUCK, -4.88f, 8.54f, 7.3f)
        // Villeurbanne • Gratte-Ciel towers
        landmark(Scene.VILLEURBANNE, 2.68f, 1.77f, 10.55f)
        landmark(Scene.VILLEURBANNE, -5.38f, 1.53f, 10.61f)
        landmark(Scene.VILLEURBANNE, -7.05f, 0.3f, 0.1f)
        landmark(Scene.VILLEURBANNE, 4.3f, 0.5f, 0.1f)
        landmark(Scene.VILLEURBANNE, -2.32f, 28.33f, 4.35f)
        // Guimarães • Castle & palace
        landmark(Scene.GUIMARAES, -1.62f, 0.3f, 9.12f)
        landmark(Scene.GUIMARAES, 0.85f, 0.3f, 9.12f)
        landmark(Scene.GUIMARAES, -5.85f, -3.5f, 6.02f)
        landmark(Scene.GUIMARAES, 4.05f, -2.2f, 5.87f)
        landmark(Scene.GUIMARAES, 1.45f, -4.5f, 0.57f)
        landmark(Scene.GUIMARAES, -7.3f, 0.9f, 5.82f)
        // Olsztyn • Łyna viaducts
        landmark(Scene.OLSZTYN, -7.8f, -2.45f, 5.1f)
        landmark(Scene.OLSZTYN, 8.17f, 0.29f, 5.1f)
        landmark(Scene.OLSZTYN, -2.6f, -1.53f, 0.45f)
        landmark(Scene.OLSZTYN, 2.96f, -0.58f, 0.45f)
        landmark(Scene.OLSZTYN, 0.16f, -0.94f, 4.4f)
        // Zaanstad • Zaanse Schans
        landmark(Scene.ZAANSTAD, 1.91f, -2.46f, 11.16f)
        landmark(Scene.ZAANSTAD, -3.61f, -0.49f, 10.75f)
        landmark(Scene.ZAANSTAD, -0.66f, -1.55f, 8.03f)
        landmark(Scene.ZAANSTAD, -2.9f, 0.2f, 3.6f)
        landmark(Scene.ZAANSTAD, 2.9f, 0.2f, 3.6f)
        landmark(Scene.ZAANSTAD, 3.7f, -3.7f, 1.3f)
        // Solingen • Müngsten Bridge
        landmark(Scene.SOLINGEN, 0.0f, -0.2f, 7.9f)
        landmark(Scene.SOLINGEN, -7.02f, -0.7f, 1.9f)
        landmark(Scene.SOLINGEN, 6.9f, -1.5f, 1.9f)
        landmark(Scene.SOLINGEN, -7.72f, 0.2f, 8.0f)
        landmark(Scene.SOLINGEN, 7.7f, -0.6f, 8.0f)
        landmark(Scene.SOLINGEN, 2.6f, -0.3f, 8.95f)
        // Larissa • Agios Achillios
        landmark(Scene.LARISSA, -1.0f, 2.4f, 8.7f)
        landmark(Scene.LARISSA, 4.95f, 0.45f, 8.54f)
        landmark(Scene.LARISSA, -6.3f, 0.5f, 2.6f)
        landmark(Scene.LARISSA, -1.2f, -6.3f, 2.1f)
        landmark(Scene.LARISSA, 7.9f, -5.6f, 2.2f)
        landmark(Scene.LARISSA, 3.4f, -7.2f, 0.15f)
        // Amersfoort • Koppelpoort
        landmark(Scene.AMERSFOORT, -4.89f, 0.18f, 8.2f)
        landmark(Scene.AMERSFOORT, 1.47f, 0.82f, 8.2f)
        landmark(Scene.AMERSFOORT, -6.2f, 0.0f, -0.6f)
        landmark(Scene.AMERSFOORT, -1.7f, 0.4f, 1.7f)
        landmark(Scene.AMERSFOORT, 5.8f, 1.1f, 6.05f)
        landmark(Scene.AMERSFOORT, 5.9f, 1.1f, 0.0f)
        // Angers • Château d'Angers
        landmark(Scene.ANGERS, -3.2f, -2.2f, 7.0f)
        landmark(Scene.ANGERS, -3.2f, -3.3f, 2.6f)
        landmark(Scene.ANGERS, 0.3f, -4.0f, 7.0f)
        landmark(Scene.ANGERS, 7.3f, -7.6f, 7.0f)
        landmark(Scene.ANGERS, 7.3f, -8.7f, 1.6f)
        landmark(Scene.ANGERS, 2.5f, 2.4f, 9.8f)
        // Bielsko-Biała • Sułkowski Castle
        landmark(Scene.BIELSKOBIALA, -1.95f, 0.1f, 9.16f)
        landmark(Scene.BIELSKOBIALA, -3.73f, -0.94f, 6.3f)
        landmark(Scene.BIELSKOBIALA, 5.45f, 1.12f, 6.3f)
        landmark(Scene.BIELSKOBIALA, -3.73f, -0.94f, 2.3f)
        landmark(Scene.BIELSKOBIALA, 5.45f, 1.12f, 2.3f)
        landmark(Scene.BIELSKOBIALA, 0.92f, -0.2f, 7.6f)
        // 's-Hertogenbosch • Bossche Broek and St John's Cathedral
        landmark(Scene.DENBOSCH, -5.98f, 1.06f, 8.84f)
        landmark(Scene.DENBOSCH, -6.9f, 0.86f, 0.0f)
        landmark(Scene.DENBOSCH, 1.75f, 2.7f, 8.6f)
        landmark(Scene.DENBOSCH, 2.57f, -1.14f, 0.0f)
        landmark(Scene.DENBOSCH, 7.7f, 3.97f, 1.8f)
        // Perugia • Medieval aqueduct
        landmark(Scene.PERUGIA, 6.2f, 1.91f, 5.29f)
        landmark(Scene.PERUGIA, -0.03f, -3.08f, 4.5f)
        landmark(Scene.PERUGIA, -5.42f, -8.76f, 3.68f)
        landmark(Scene.PERUGIA, 1.54f, -1.8f, 0.84f)
        landmark(Scene.PERUGIA, -1.98f, -4.86f, 3.5f)
        // Marbella • Old town and La Concha
        landmark(Scene.MARBELLA, 1.1f, 16.05f, 9.5f)
        landmark(Scene.MARBELLA, 0.05f, 15.4f, 1.75f)
        landmark(Scene.MARBELLA, 9.0f, 13.35f, 2.1f)
        landmark(Scene.MARBELLA, 2.65f, 14.75f, 3.9f)
        landmark(Scene.MARBELLA, -2.55f, 18.3f, 3.6f)
        landmark(Scene.MARBELLA, -8.37f, 2.15f, 5.8f)
        // Dijon • Tour Philippe le Bon
        landmark(Scene.DIJON, -1.68f, 0.98f, 12.3f)
        landmark(Scene.DIJON, 1.68f, -0.98f, 12.3f)
        landmark(Scene.DIJON, 0.0f, 0.0f, 11.7f)
        landmark(Scene.DIJON, -0.98f, -1.68f, 5.6f)
        landmark(Scene.DIJON, 1.68f, -0.98f, 5.6f)
        // Västerås • Steam power plant on Mälaren
        landmark(Scene.VASTERAS, -1.14f, 3.64f, 10.69f)
        landmark(Scene.VASTERAS, 4.18f, 2.45f, 10.69f)
        landmark(Scene.VASTERAS, -2.63f, 2.18f, 0.28f)
        landmark(Scene.VASTERAS, 4.91f, 0.49f, 0.28f)
        landmark(Scene.VASTERAS, -4.21f, 5.45f, 5.04f)
        landmark(Scene.VASTERAS, -10.24f, 46.88f, 1.64f)
        // Enschede • Torentje van Drienerlo
        landmark(Scene.ENSCHEDE, 0f, 0f, 10.7f)
        landmark(Scene.ENSCHEDE, -2.44f, -0.8f, 3.7f)
        landmark(Scene.ENSCHEDE, 2.44f, 0.8f, 3.7f)
        landmark(Scene.ENSCHEDE, -2.44f, -0.8f, 0.2f)
        landmark(Scene.ENSCHEDE, 0.8f, -2.44f, 0.2f)
        landmark(Scene.ENSCHEDE, 2.44f, 0.8f, 0.2f)
        // Klaipėda • Meridianas on the Danė
        landmark(Scene.KLAIPEDA, -0.34f, 0.1f, 10.35f)
        landmark(Scene.KLAIPEDA, -3.63f, -2.67f, 9.9f)
        landmark(Scene.KLAIPEDA, 2.84f, 2.76f, 9.3f)
        landmark(Scene.KLAIPEDA, -6.2f, -5.0f, 1.0f)
        landmark(Scene.KLAIPEDA, 5.4f, 5.0f, 0.4f)
        landmark(Scene.KLAIPEDA, -0.45f, 0.0f, -0.5f)
        // Örebro • Örebro Castle
        landmark(Scene.OREBRO, -6.6f, 8.68f, 7.9f)
        landmark(Scene.OREBRO, 0.26f, 11.73f, 7.9f)
        landmark(Scene.OREBRO, 4.0f, 3.32f, 7.9f)
        landmark(Scene.OREBRO, -7.9f, 8.2f, 0.4f)
        landmark(Scene.OREBRO, 5.3f, 3.3f, 0.4f)
        landmark(Scene.OREBRO, -2.86f, -1.1f, 0.3f)
        // Split • St Domnius and the Riva
        landmark(Scene.SPLIT, 0.3f, 11.0f, 10.2f)
        landmark(Scene.SPLIT, -0.6f, 10.0f, 4.0f)
        landmark(Scene.SPLIT, 1.25f, 10.0f, 4.0f)
        landmark(Scene.SPLIT, 3.38f, 11.9f, 6.4f)
        landmark(Scene.SPLIT, 7.7f, 1.5f, 3.8f)
        landmark(Scene.SPLIT, -7.2f, 1.4f, 3.0f)
        // Szeged • Votive Church and the Tisza
        landmark(Scene.SZEGED, -4.32f, 8.57f, 9.4f)
        landmark(Scene.SZEGED, 0.04f, 9.22f, 9.4f)
        landmark(Scene.SZEGED, -1.4f, 4.0f, 7.5f)
        landmark(Scene.SZEGED, -4.93f, 7.71f, 0.1f)
        landmark(Scene.SZEGED, 1.88f, 3.06f, 0.1f)
        landmark(Scene.SZEGED, -0.65f, -0.99f, 0.05f)
        // Salzburg • Hohensalzburg Fortress
        landmark(Scene.SALZBURG, 2.43f, 25.4f, 8.2f)
        landmark(Scene.SALZBURG, -1.5f, 26.1f, 8.3f)
        landmark(Scene.SALZBURG, -3.35f, 27.3f, 8.5f)
        landmark(Scene.SALZBURG, -7.9f, 25.7f, 5.4f)
        landmark(Scene.SALZBURG, 5.2f, 26.1f, 5.3f)
        landmark(Scene.SALZBURG, 3.0f, 17.4f, 5.6f)
        // Coimbra • University on the hill
        landmark(Scene.COIMBRA, -0.9f, 10.2f, 12.32f)
        landmark(Scene.COIMBRA, -1.85f, 9.91f, 6.38f)
        landmark(Scene.COIMBRA, 5.6f, 6.9f, 8.35f)
        landmark(Scene.COIMBRA, 5.6f, 6.9f, 5.44f)
        landmark(Scene.COIMBRA, -5.03f, 12.45f, 7.83f)
        // Herne • Crange Fair
        landmark(Scene.HERNE, -1.3f, 0f, 11.25f)
        landmark(Scene.HERNE, -6.4f, -1.25f, 6.0f)
        landmark(Scene.HERNE, 3.8f, 1.25f, 6.0f)
        landmark(Scene.HERNE, -1.3f, 0f, 6.0f)
        landmark(Scene.HERNE, -1.3f, -0.4f, 0.9f)
        // Paderborn • Pader springs and cathedral
        landmark(Scene.PADERBORN, -0.03f, 0.99f, 10.98f)
        landmark(Scene.PADERBORN, -1.79f, 0.17f, 6.6f)
        landmark(Scene.PADERBORN, 0.79f, -0.77f, 6.6f)
        landmark(Scene.PADERBORN, -1.79f, 0.17f, 0.2f)
        landmark(Scene.PADERBORN, 0.79f, -0.77f, 0.2f)
        landmark(Scene.PADERBORN, 3.89f, 5.76f, 3.95f)
        // Heidelberg • Castle and the Old Bridge
        landmark(Scene.HEIDELBERG, -7.75f, 2.9f, 6.0f)
        landmark(Scene.HEIDELBERG, -0.6f, 0.6f, 6.9f)
        landmark(Scene.HEIDELBERG, 1.75f, 5.7f, 6.45f)
        landmark(Scene.HEIDELBERG, 7.6f, -0.6f, 5.1f)
        landmark(Scene.HEIDELBERG, -1.0f, -2.6f, 1.4f)
        landmark(Scene.HEIDELBERG, 3.2f, -2.0f, 1.6f)
        // Brăila • Danube suspension bridge
        landmark(Scene.BRAILA, 6.77f, 4.11f, -2.9f)
        landmark(Scene.BRAILA, 6.7f, 4.11f, 6.5f)
        landmark(Scene.BRAILA, -8.52f, 34.03f, -6.55f)
        landmark(Scene.BRAILA, -8.48f, 34.03f, -1.1f)
        landmark(Scene.BRAILA, -2.9f, 22.15f, -3.12f)
        // Neuss • St Quirinus Minster
        landmark(Scene.NEUSS, -0.77f, -1.92f, 11.7f)
        landmark(Scene.NEUSS, -2.97f, -2.59f, 9.57f)
        landmark(Scene.NEUSS, 3.18f, 5.5f, 8.7f)
        landmark(Scene.NEUSS, 4.73f, 4.68f, 6.4f)
        landmark(Scene.NEUSS, -4.32f, -1.68f, 1.6f)
        landmark(Scene.NEUSS, 6.15f, 3.92f, 4.4f)
        // Ravenna • Sant'Apollinare in Classe
        landmark(Scene.RAVENNA, -5.22f, 6.63f, 10.83f)
        landmark(Scene.RAVENNA, -6.09f, 6.84f, 10.1f)
        landmark(Scene.RAVENNA, -0.49f, 1.44f, 5.92f)
        landmark(Scene.RAVENNA, -5.43f, 0.68f, 1.58f)
        landmark(Scene.RAVENNA, 3.57f, -1.48f, 1.58f)
        landmark(Scene.RAVENNA, 7.66f, 16.18f, 2.34f)
        // Grenoble • Bastille cable car
        landmark(Scene.GRENOBLE, -4.61f, 18.34f, 11.54f)
        landmark(Scene.GRENOBLE, -5.99f, 17.77f, 9.7f)
        landmark(Scene.GRENOBLE, 2.52f, 15.18f, 10.66f)
        landmark(Scene.GRENOBLE, -3.21f, 14.76f, 9.2f)
        landmark(Scene.GRENOBLE, -6.55f, 13.0f, 4.3f)
        landmark(Scene.GRENOBLE, 2.45f, 9.7f, 1.9f)
        // Helsingborg • Kärnan above the Öresund
        landmark(Scene.HELSINGBORG, -3.58f, 1.27f, 10.66f)
        landmark(Scene.HELSINGBORG, 2.38f, -1.27f, 10.66f)
        landmark(Scene.HELSINGBORG, -1.87f, -2.98f, 10.66f)
        landmark(Scene.HELSINGBORG, 2.38f, -1.27f, 0.52f)
        landmark(Scene.HELSINGBORG, -3.58f, 1.27f, 0.52f)
        // Vila Franca de Xira • Horses on the Tagus plain
        landmark(Scene.VILAFRANCA, 7.63f, 4.43f, 0.71f)
        landmark(Scene.VILAFRANCA, 4.68f, 9.15f, 2.67f)
        landmark(Scene.VILAFRANCA, 1.83f, 13.53f, -3.44f)
        landmark(Scene.VILAFRANCA, -3.79f, 24.08f, -0.44f)
        landmark(Scene.VILAFRANCA, -8.76f, 34.05f, -2.7f)
        landmark(Scene.VILAFRANCA, -9.66f, 35.94f, -4.62f)
        // Livorno • Terrazza Mascagni
        landmark(Scene.LIVORNO, -1.0f, 0.0f, 8.5f)
        landmark(Scene.LIVORNO, -4.3f, 0.0f, 5.6f)
        landmark(Scene.LIVORNO, 2.3f, 0.0f, 5.6f)
        landmark(Scene.LIVORNO, -5.3f, 0.0f, 0.1f)
        landmark(Scene.LIVORNO, 3.3f, 0.0f, 0.1f)
        landmark(Scene.LIVORNO, -1.0f, -4.3f, 0.1f)
        // Logroño • Stone Bridge over the Ebro
        landmark(Scene.LOGRONO, -3.42f, 13.91f, 8.04f)
        landmark(Scene.LOGRONO, 1.11f, 19.62f, 6.9f)
        landmark(Scene.LOGRONO, 3.89f, 20.18f, 6.9f)
        landmark(Scene.LOGRONO, -6.33f, -1.42f, 1.15f)
        landmark(Scene.LOGRONO, 6.45f, -0.35f, 1.15f)
        landmark(Scene.LOGRONO, 0.06f, -0.89f, 0.55f)
        // Badajoz • Puente de Palmas
        landmark(Scene.BADAJOZ, 0.1f, 22.7f, 6.6f)
        landmark(Scene.BADAJOZ, 5.25f, 21.7f, 6.6f)
        landmark(Scene.BADAJOZ, 2.5f, 21.3f, 3.7f)
        landmark(Scene.BADAJOZ, 2.5f, 21.2f, 0.2f)
        landmark(Scene.BADAJOZ, -1.2f, 0.55f, 0.1f)
        landmark(Scene.BADAJOZ, -9.35f, 33.4f, 5.0f)
        // Regensburg • Stone Bridge and cathedral
        landmark(Scene.REGENSBURG, -4.67f, 9.36f, 8.2f)
        landmark(Scene.REGENSBURG, -5.99f, 7.95f, 8.2f)
        landmark(Scene.REGENSBURG, 1.72f, -0.62f, 5.4f)
        landmark(Scene.REGENSBURG, -1.42f, -0.42f, 3.8f)
        landmark(Scene.REGENSBURG, 8.75f, 14.2f, 5.4f)
        landmark(Scene.REGENSBURG, 0.11f, -5.0f, 0.4f)
        // Zabrze • Water tower of 1909
        landmark(Scene.ZABRZE, 0f, 0f, 11.45f)
        landmark(Scene.ZABRZE, -3.05f, 0f, 8.7f)
        landmark(Scene.ZABRZE, 3.05f, 0f, 8.7f)
        landmark(Scene.ZABRZE, -2.55f, 0f, 0.7f)
        landmark(Scene.ZABRZE, 2.55f, 0f, 0.7f)
        landmark(Scene.ZABRZE, 0f, -2.55f, 0.98f)
        // Rimini • Bridge of Tiberius
        landmark(Scene.RIMINI, 0.05f, 0.38f, 1.85f)
        landmark(Scene.RIMINI, -8.14f, 0.01f, 0.4f)
        landmark(Scene.RIMINI, 8.25f, 0.75f, 0.4f)
        landmark(Scene.RIMINI, 0.05f, 0.38f, 0.87f)
        landmark(Scene.RIMINI, -1.94f, 0.29f, 0.6f)
        landmark(Scene.RIMINI, 2.05f, 0.47f, 0.6f)
        // Aix-en-Provence • Montagne Sainte-Victoire
        landmark(Scene.AIX, 3.78f, 168.0f, -20.94f)
        landmark(Scene.AIX, -2.65f, 168.0f, -22.85f)
        landmark(Scene.AIX, -9.1f, 168.0f, -25.3f)
        landmark(Scene.AIX, -15.19f, 168.0f, -27.36f)
        landmark(Scene.AIX, 9.02f, 168.0f, -27.02f)
        landmark(Scene.AIX, 13.71f, 168.0f, -31.68f)
        // Kristiansand • Kilden and Kunstsilo
        landmark(Scene.KRISTIANSAND, -5.67f, -7.17f, 4.5f)
        landmark(Scene.KRISTIANSAND, 4.17f, -1.03f, 4.5f)
        landmark(Scene.KRISTIANSAND, -3.99f, -4.71f, 3.0f)
        landmark(Scene.KRISTIANSAND, 1.22f, -1.45f, 3.0f)
        landmark(Scene.KRISTIANSAND, 6.69f, 9.1f, 6.8f)
        landmark(Scene.KRISTIANSAND, 3.97f, 7.4f, 6.8f)
        // Jyväskylä • Lake Jyväsjärvi and the Harju ridge
        landmark(Scene.JYVASKYLA, 1.7f, 7.69f, 8.5f)
        landmark(Scene.JYVASKYLA, 0.95f, 7.1f, 4.5f)
        landmark(Scene.JYVASKYLA, 2.45f, 7.1f, 4.5f)
        landmark(Scene.JYVASKYLA, 0.95f, 7.0f, 0.6f)
        landmark(Scene.JYVASKYLA, 7.3f, 7.0f, 3.9f)
        // Lleida • Seu Vella above the Segre
        landmark(Scene.LLEIDA, -5.78f, 3.41f, 10.4f)
        landmark(Scene.LLEIDA, -6.6f, 3.3f, 4.1f)
        landmark(Scene.LLEIDA, 2.52f, 3.79f, 8.5f)
        landmark(Scene.LLEIDA, 4.3f, 3.4f, 5.7f)
        landmark(Scene.LLEIDA, 8.8f, 7.25f, 6.1f)
        // Jönköping • Between Munksjön and Lake Vättern
        landmark(Scene.JONKOPING, -5.5f, 4.14f, 11.2f)
        landmark(Scene.JONKOPING, -5.77f, 3.45f, 5.78f)
        landmark(Scene.JONKOPING, -6.46f, 3.73f, 1.6f)
        landmark(Scene.JONKOPING, 0.32f, 1.79f, 1.6f)
        landmark(Scene.JONKOPING, -2.6f, 0.84f, 4.8f)
        // Salamanca • Plaza Mayor and the cathedrals
        landmark(Scene.SALAMANCA, 0.8f, 16.96f, 9.28f)
        landmark(Scene.SALAMANCA, -4.29f, 14.56f, 8.23f)
        landmark(Scene.SALAMANCA, -8.17f, 13.3f, 4.2f)
        landmark(Scene.SALAMANCA, -7.9f, 11.6f, 1.2f)
        landmark(Scene.SALAMANCA, 7.86f, 15.93f, 7.8f)
        landmark(Scene.SALAMANCA, 8.35f, 15.93f, 4.8f)
        // Clermont-Ferrand • Black cathedral and the Puy de Dôme
        landmark(Scene.CLERMONT, -4.29f, 9.77f, 9.1f)
        landmark(Scene.CLERMONT, -1.47f, 9.2f, 9.1f)
        landmark(Scene.CLERMONT, -7.1f, 1.77f, 2.0f)
        landmark(Scene.CLERMONT, -2.0f, 0.73f, 2.0f)
        landmark(Scene.CLERMONT, -5.07f, -1.3f, 0.6f)
        landmark(Scene.CLERMONT, -4.55f, 1.25f, 4.7f)
        // Le Mans • Roman wall and cathedral on the Sarthe
        landmark(Scene.LEMANS, -3.0f, 8.48f, 10.12f)
        landmark(Scene.LEMANS, -1.52f, 12.71f, 9.22f)
        landmark(Scene.LEMANS, -8.4f, 8.07f, 7.37f)
        landmark(Scene.LEMANS, -0.14f, 1.56f, 2.6f)
        landmark(Scene.LEMANS, 4.94f, -0.72f, 3.9f)
        landmark(Scene.LEMANS, -5.6f, 1.84f, 0.8f)
        // Tarragona • Roman amphitheatre by the sea
        landmark(Scene.TARRAGONA, -7.4f, 0.4f, 0.9f)
        landmark(Scene.TARRAGONA, 6.1f, -1.2f, 0.9f)
        landmark(Scene.TARRAGONA, -2.3f, -0.2f, 0.0f)
        landmark(Scene.TARRAGONA, -0.4f, -5.7f, -0.35f)
        landmark(Scene.TARRAGONA, -5.3f, 8.4f, 5.6f)
        landmark(Scene.TARRAGONA, 3.6f, 13.9f, 6.6f)
        // Leiria • Castle above the River Lis
        landmark(Scene.LEIRIA, -4.75f, 3.9f, 11.95f)
        landmark(Scene.LEIRIA, -5.6f, 3.9f, 7.2f)
        landmark(Scene.LEIRIA, 0.4f, -1.75f, 8.6f)
        landmark(Scene.LEIRIA, 4.45f, -1.95f, 10.9f)
        landmark(Scene.LEIRIA, 7.6f, -0.9f, 8.9f)
        landmark(Scene.LEIRIA, -6.1f, -3.6f, 4.6f)
        // Lausanne • Cathedral above Lake Geneva
        landmark(Scene.LAUSANNE, 0.0f, 1.7f, 10.9f)
        landmark(Scene.LAUSANNE, 7.04f, 3.14f, 9.3f)
        landmark(Scene.LAUSANNE, -6.2f, 1.7f, 1.0f)
        landmark(Scene.LAUSANNE, 7.8f, 1.7f, 1.0f)
        landmark(Scene.LAUSANNE, 0.0f, -1.2f, 0.7f)
        // Arad • Star fortress in the Mureș bend
        landmark(Scene.ARAD, 0.7f, 4.6f, 4.3f)
        landmark(Scene.ARAD, 0.72f, 4.15f, 3.4f)
        landmark(Scene.ARAD, 5.9f, 3.1f, 4.5f)
        landmark(Scene.ARAD, -4.7f, 6.6f, 3.5f)
        landmark(Scene.ARAD, -1.68f, -8.98f, 0.8f)
        landmark(Scene.ARAD, 2.58f, -12.3f, 0.8f)
        // Norrköping • Mills on the Motala rapids
        landmark(Scene.NORRKOPING, -2.89f, -6.84f, 8.47f)
        landmark(Scene.NORRKOPING, -0.91f, -7.16f, 8.47f)
        landmark(Scene.NORRKOPING, -0.91f, -7.16f, 0.6f)
        landmark(Scene.NORRKOPING, -4.0f, -0.58f, 8.47f)
        landmark(Scene.NORRKOPING, 3.05f, -1.11f, 8.47f)
        landmark(Scene.NORRKOPING, 4.8f, 6.3f, 8.2f)
        // Foggia • Wheat plain below the Gargano
        landmark(Scene.FOGGIA, -0.98f, 5.23f, 8.55f)
        landmark(Scene.FOGGIA, 2.37f, 4.45f, 7.6f)
        landmark(Scene.FOGGIA, -2.74f, -1.43f, 4.95f)
        landmark(Scene.FOGGIA, -4.45f, -0.07f, 0.1f)
        landmark(Scene.FOGGIA, 4.9f, 3.37f, 0.1f)
        landmark(Scene.FOGGIA, 6.7f, -6.1f, 0.3f)
        // Bytom • Szombierki power station
        landmark(Scene.BYTOM, 3.0f, 8.19f, 8.8f)
        landmark(Scene.BYTOM, 6.94f, 7.24f, 8.8f)
        landmark(Scene.BYTOM, 0.16f, 0.32f, 8.18f)
        landmark(Scene.BYTOM, -5.98f, 1.47f, 0.0f)
        landmark(Scene.BYTOM, 6.06f, -1.87f, 0.0f)
        // Huelva • Río Tinto pier on the Odiel
        landmark(Scene.HUELVA, 8.1f, -2.4f, 2.9f)
        landmark(Scene.HUELVA, 8.1f, -3.6f, 1.3f)
        landmark(Scene.HUELVA, 1.4f, -5.2f, 2.9f)
        landmark(Scene.HUELVA, -2.2f, -8.5f, 2.9f)
        landmark(Scene.HUELVA, -0.3f, 5.5f, 3.2f)
        // Vila Nova de Famalicão • Lagoncinha bridge on the River Ave
        landmark(Scene.FAMALICAO, -8.23f, 1.59f, 0.94f)
        landmark(Scene.FAMALICAO, -2.03f, -0.19f, 2.02f)
        landmark(Scene.FAMALICAO, -2.59f, -0.03f, 1.4f)
        landmark(Scene.FAMALICAO, 0.96f, -0.28f, 2.75f)
        landmark(Scene.FAMALICAO, -0.37f, -1.35f, -0.95f)
        landmark(Scene.FAMALICAO, 8.06f, -3.08f, 1.1f)
        // Santa Maria da Feira • Castle and the medieval festival
        landmark(Scene.FEIRA, 0.2f, 9.48f, 13.3f)
        landmark(Scene.FEIRA, -2.2f, 3.32f, 13.3f)
        landmark(Scene.FEIRA, -4.24f, 7.06f, 13.3f)
        landmark(Scene.FEIRA, 2.24f, 5.74f, 13.3f)
        landmark(Scene.FEIRA, 1.33f, -0.3f, 4.9f)
        landmark(Scene.FEIRA, 8.75f, 6.55f, 5.5f)
        // Stara Zagora • Roman theatre and straight avenues
        landmark(Scene.STARAZAGORA, 9.6f, 45.0f, -0.4f)
        landmark(Scene.STARAZAGORA, 9.4f, 44.0f, -4.67f)
        landmark(Scene.STARAZAGORA, -3.55f, 20.1f, 4.2f)
        landmark(Scene.STARAZAGORA, -9.3f, 23.7f, 1.9f)
        landmark(Scene.STARAZAGORA, 7.2f, 18.0f, 4.1f)
        landmark(Scene.STARAZAGORA, 4.4f, 10.2f, 3.9f)
        // Brest • Castle and the roadstead
        landmark(Scene.BREST, -0.55f, 10.75f, 6.4f)
        landmark(Scene.BREST, 0.55f, 8.35f, 6.0f)
        landmark(Scene.BREST, 4.15f, 14.3f, 5.2f)
        landmark(Scene.BREST, -2.9f, 6.5f, 2.4f)
        landmark(Scene.BREST, 7.55f, 12.2f, 3.4f)
        landmark(Scene.BREST, 5.05f, 5.5f, 3.4f)
        // Pitești • Tulips below the Făgăraș mountains
        landmark(Scene.PITESTI, -5.21f, 2.81f, 7.47f)
        landmark(Scene.PITESTI, -1.69f, 2.21f, 7.36f)
        landmark(Scene.PITESTI, -8.58f, 1.46f, 2.81f)
        landmark(Scene.PITESTI, 2.26f, 1.53f, 2.81f)
        landmark(Scene.PITESTI, -2.12f, -0.27f, 0.02f)
        // Ingolstadt • Kreuztor and the great minster
        landmark(Scene.INGOLSTADT, -3.7f, -4.6f, 11.7f)
        landmark(Scene.INGOLSTADT, -5.9f, -5.9f, 8.2f)
        landmark(Scene.INGOLSTADT, -2.3f, -6.7f, 8.2f)
        landmark(Scene.INGOLSTADT, -5.9f, -5.9f, 1.5f)
        landmark(Scene.INGOLSTADT, -2.2f, -6.7f, 1.5f)
        landmark(Scene.INGOLSTADT, 2.9f, 11.5f, 7.1f)
        // Setúbal • Fort São Filipe above the Sado
        landmark(Scene.SETUBAL, -4.6f, 6.6f, 7.5f)
        landmark(Scene.SETUBAL, 2.2f, 2.2f, 4.2f)
        landmark(Scene.SETUBAL, -0.15f, 9.7f, 8.9f)
        landmark(Scene.SETUBAL, 3.0f, 7.9f, 9.4f)
        landmark(Scene.SETUBAL, 6.0f, 6.2f, 5.2f)
        landmark(Scene.SETUBAL, 7.0f, 13.4f, 8.3f)
        // Volos • The Argo and Mount Pelion
        landmark(Scene.VOLOS, 0.11f, -14.78f, 6.4f)
        landmark(Scene.VOLOS, 2.69f, -13.25f, 5.72f)
        landmark(Scene.VOLOS, -3.74f, 163.0f, -26.5f)
        landmark(Scene.VOLOS, -6.6f, -10.9f, 3.3f)
        landmark(Scene.VOLOS, -4.51f, 2.82f, 2.6f)
        landmark(Scene.VOLOS, 6.25f, 7.5f, 3.8f)
        // Tours • Loire barges below the cathedral
        landmark(Scene.TOURS, -4.92f, 12.07f, 7.76f)
        landmark(Scene.TOURS, -3.03f, 13.71f, 7.76f)
        landmark(Scene.TOURS, 8.47f, 17.7f, 6.99f)
        landmark(Scene.TOURS, 5.6f, 13.8f, 5.9f)
        landmark(Scene.TOURS, -2.35f, 6.4f, 4.3f)
        landmark(Scene.TOURS, 1.3f, 0.6f, 0.5f)
        // Bern • The Aare loop and the high Alps
        landmark(Scene.BERN, 0.9f, 4.2f, 7.76f)
        landmark(Scene.BERN, 0.35f, 4.1f, 4.1f)
        landmark(Scene.BERN, 1.5f, 4.3f, 4.1f)
        landmark(Scene.BERN, 0.9f, 3.6f, 1.6f)
        landmark(Scene.BERN, -4.1f, 5.05f, 2.75f)
        // Miskolc • Lillafüred, Diósgyőr and the plain
        landmark(Scene.MISKOLC, 2.19f, 1.68f, 10.92f)
        landmark(Scene.MISKOLC, -4.07f, -0.28f, 9.8f)
        landmark(Scene.MISKOLC, 4.07f, 1.55f, 7.35f)
        landmark(Scene.MISKOLC, 7.75f, 24.0f, 5.0f)
        landmark(Scene.MISKOLC, 6.95f, -2.3f, 2.4f)
        landmark(Scene.MISKOLC, 0.0f, -3.6f, 1.5f)
        // Zielona Góra • Palm House above the vineyards
        landmark(Scene.ZIELONAGORA, 3.75f, 3.45f, 11.1f)
        landmark(Scene.ZIELONAGORA, 0.23f, 4.29f, 8.1f)
        landmark(Scene.ZIELONAGORA, 7.38f, 1.87f, 7.8f)
        landmark(Scene.ZIELONAGORA, 3.52f, -0.25f, 3.75f)
        landmark(Scene.ZIELONAGORA, -0.1f, -0.2f, 5.4f)
        landmark(Scene.ZIELONAGORA, -7.9f, 8.35f, 4.1f)
        // Pécs • Mosque, cathedral and the Mecsek hills
        landmark(Scene.PECS, 4.2f, 2.55f, 9.1f)
        landmark(Scene.PECS, 0.0f, 3.2f, 3.9f)
        landmark(Scene.PECS, 8.39f, 1.89f, 3.9f)
        landmark(Scene.PECS, 1.6f, 2.55f, 5.6f)
        landmark(Scene.PECS, 6.8f, 2.55f, 5.6f)
        landmark(Scene.PECS, 3.54f, -1.64f, 0.2f)
        // Amiens • Floating gardens below the cathedral
        landmark(Scene.AMIENS, 0.35f, 6.4f, 10.9f)
        landmark(Scene.AMIENS, 5.79f, 8.91f, 7.06f)
        landmark(Scene.AMIENS, 4.1f, 11.07f, 6.64f)
        landmark(Scene.AMIENS, -2.49f, 4.18f, 6.27f)
        landmark(Scene.AMIENS, -4.76f, 2.41f, 2.95f)
        landmark(Scene.AMIENS, 2.29f, 3.92f, 4.18f)
        // Rhodes • Windmills and the town of the Knights
        landmark(Scene.RHODES, 4.08f, 12.71f, 6.75f)
        landmark(Scene.RHODES, 5.96f, 12.3f, 6.0f)
        landmark(Scene.RHODES, 1.05f, 8.51f, 6.0f)
        landmark(Scene.RHODES, -2.43f, 12.9f, 5.85f)
        landmark(Scene.RHODES, -3.48f, 12.96f, 1.5f)
        landmark(Scene.RHODES, 7.32f, 12.13f, 1.5f)
        // Innsbruck • Coloured houses on the Inn, the Nordkette above
        landmark(Scene.INNSBRUCK, -8.0f, -5.6f, 4.5f)
        landmark(Scene.INNSBRUCK, -2.66f, -4.6f, 5.0f)
        landmark(Scene.INNSBRUCK, -1.1f, -4.2f, 0.3f)
        landmark(Scene.INNSBRUCK, 7.3f, -3.2f, 2.7f)
        landmark(Scene.INNSBRUCK, 7.72f, 1.5f, 7.4f)
        landmark(Scene.INNSBRUCK, 7.72f, 1.5f, 9.1f)
        // Leeuwarden • Skating past the leaning Oldehove
        landmark(Scene.LEEUWARDEN, 2.32f, -0.52f, 10.45f)
        landmark(Scene.LEEUWARDEN, 6.08f, -2.04f, 10.45f)
        landmark(Scene.LEEUWARDEN, 7.44f, 1.32f, 10.45f)
        landmark(Scene.LEEUWARDEN, 1.95f, -0.56f, 5.11f)
        landmark(Scene.LEEUWARDEN, 5.7f, -2.23f, 3.47f)
        landmark(Scene.LEEUWARDEN, 3.53f, -1.44f, 0.67f)
        // Ulm • River parade below the minster
        landmark(Scene.ULM, 0.2f, 10.6f, 10.3f)
        landmark(Scene.ULM, 0.2f, 10.6f, 5.2f)
        landmark(Scene.ULM, 4.5f, 12.4f, 6.1f)
        landmark(Scene.ULM, 2.7f, 11.5f, 4.6f)
        landmark(Scene.ULM, -5.2f, 0.0f, 4.6f)
        landmark(Scene.ULM, -5.0f, -0.6f, 1.6f)
        // Annecy • Palais de l'Isle, the lake and La Tournette
        landmark(Scene.ANNECY, -1.36f, -0.56f, 9.25f)
        landmark(Scene.ANNECY, 2.48f, 0.43f, 7.5f)
        landmark(Scene.ANNECY, 2.65f, -2.31f, 7.9f)
        landmark(Scene.ANNECY, -2.72f, -1.59f, 3.0f)
        landmark(Scene.ANNECY, 3.61f, -2.21f, 4.85f)
        landmark(Scene.ANNECY, -0.37f, -6.74f, 0.1f)
        // Würzburg • Grape harvest above the Main
        landmark(Scene.WURZBURG, 6.58f, 36.15f, 7.87f)
        landmark(Scene.WURZBURG, 2.78f, 34.19f, 6.31f)
        landmark(Scene.WURZBURG, 9.96f, 32.95f, 6.37f)
        landmark(Scene.WURZBURG, 6.72f, 33.99f, 4.49f)
        landmark(Scene.WURZBURG, 3.22f, 32.94f, 1.89f)
        landmark(Scene.WURZBURG, 9.64f, 31.64f, 1.89f)
        // Ruse • Freedom Square above the Danube
        landmark(Scene.RUSE, 0.6f, 0.0f, 11.58f)
        landmark(Scene.RUSE, -0.44f, -0.03f, 11.23f)
        landmark(Scene.RUSE, -1.33f, -1.04f, 2.72f)
        landmark(Scene.RUSE, 1.65f, -1.93f, 2.72f)
        landmark(Scene.RUSE, -2.3f, -1.2f, 1.15f)
        landmark(Scene.RUSE, 2.35f, -2.6f, 1.15f)
        // Ferrara • The moated castle of the Este
        landmark(Scene.FERRARA, -2.12f, 0.78f, 8.0f)
        landmark(Scene.FERRARA, 4.37f, 4.53f, 7.7f)
        landmark(Scene.FERRARA, -5.87f, 7.27f, 7.4f)
        landmark(Scene.FERRARA, 0.62f, 11.02f, 7.2f)
        landmark(Scene.FERRARA, 2.76f, -1.77f, 1.3f)
        // Algeciras • The bay and the Rock of Gibraltar
        landmark(Scene.ALGECIRAS, 2.3f, 36.8f, 5.6f)
        landmark(Scene.ALGECIRAS, 5.7f, 37.9f, 5.4f)
        landmark(Scene.ALGECIRAS, 8.8f, 38.8f, 5.2f)
        landmark(Scene.ALGECIRAS, 4.5f, 30.0f, 0.3f)
        landmark(Scene.ALGECIRAS, 0.6f, 30.4f, 1.2f)
        landmark(Scene.ALGECIRAS, -7.9f, 30.5f, 6.4f)
        // Maastricht • The old bridge over the Meuse
        landmark(Scene.MAASTRICHT, -0.85f, 13.14f, 6.99f)
        landmark(Scene.MAASTRICHT, -3.49f, 15.44f, 6.99f)
        landmark(Scene.MAASTRICHT, -3.48f, 12.78f, 3.69f)
        landmark(Scene.MAASTRICHT, -3.48f, 12.78f, 0.4f)
        landmark(Scene.MAASTRICHT, 3.61f, 20.93f, 6.34f)
        landmark(Scene.MAASTRICHT, 5.48f, 19.31f, 6.61f)
        // Umeå • Midsummer in the city of birches
        landmark(Scene.UMEA, 2.6f, 5.37f, 9.1f)
        landmark(Scene.UMEA, 1.35f, 5.48f, 4.4f)
        landmark(Scene.UMEA, 3.85f, 5.26f, 4.4f)
        landmark(Scene.UMEA, 2.48f, 4.05f, 0.5f)
        landmark(Scene.UMEA, 7.5f, 9.5f, 1.6f)
        // Leiden • Old ships on the Galgewater
        landmark(Scene.LEIDEN, -2.1f, -0.8f, 9.8f)
        landmark(Scene.LEIDEN, -7.7f, -3.8f, 10.4f)
        landmark(Scene.LEIDEN, -6.2f, -2.5f, 3.0f)
        landmark(Scene.LEIDEN, 2.4f, 30.2f, 4.2f)
        landmark(Scene.LEIDEN, 4.2f, 2.2f, 3.3f)
        // Salerno • Arechi's castle above the gulf
        landmark(Scene.SALERNO, 0.65f, 21.8f, 8.85f)
        landmark(Scene.SALERNO, -5.15f, 20.9f, 8.3f)
        landmark(Scene.SALERNO, 3.85f, 21.05f, 8.25f)
        landmark(Scene.SALERNO, 5.0f, 9.5f, 6.4f)
        landmark(Scene.SALERNO, 5.5f, 25.0f, 6.4f)
        // Reservoir, spray apron, lighthouse finial and end of the landing.
        // The dam and upper lake are scaled around the waterline and
        // moved 9.6 m upstream together in scene_hydro.py.
        landmark(Scene.HYDRO, 0f, 18.895f, 4.1429f)
        landmark(Scene.HYDRO, 2.86f, 10.315f, -1.62f)
        landmark(Scene.BEACON, 2.34f, .97f, 9.57f)
        landmark(Scene.BEACON, -.98f, -14.3f, -.27f)
        landmark(Scene.BERLIN, -.91f, -29.35f, -1.62f)
        // Charles Bridge tower finial and the nearest cutwater.
        landmark(Scene.PRAGUE, 5.97528f, -7.30267f, 12.53743f)
        landmark(Scene.PRAGUE, -11.29979f, -46.86997f, -.819f)
        landmark(Scene.OIL, .76521f, .52863f, 13.25f)
        landmark(Scene.OIL, -2.48765f, -2.85496f, -1.44f)
        landmark(Scene.COAL, 3.37f, 7.25f, 12.34f)
        landmark(Scene.COAL, -5.42f, -4.89f, 0f)
        landmark(Scene.NUCLEAR, -.25f, 18.4f, 6.693f)
        landmark(Scene.NUCLEAR, -9.75f, 10.2f, 0f)
        landmark(Scene.NUCLEAR, 6.65814f, 4.57677f, 4.96f)
        landmark(Scene.GAS, 5.64717f, 3.50824f, 11.76f)
        landmark(Scene.GAS, -6.76061f, -6.06367f, 0f)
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
    fun bridgeTrafficFollowsACompleteLoopInAllLightStates() {
        for (scene in Scene.entries.filter { it.hasVehicle }) for (wide in listOf(false, true)) {
            val source = assets.resolve(scene.folderPath(wide && !scene.isCity))
            val camera = assets.resolve(scene.folderPath(wide) + "villa.mesh")
                .inputStream().use { SceneCamera.read(it) }
            val route = source.resolve("actor.path").inputStream().use { SceneRoute(it) }
            route.project(camera, 0f)
            val initial = route.bounds.copyOf()
            assertTrue(initial.all { it.isFinite() } && initial[2] > 0 && initial[3] > 0)
            if (!wide) {
                val frame = SceneFraming.Standard
                val view = SceneViewport(scene, false, 810f / 1818f)
                val scale = frame.scale(view) / camera.rise
                val top = .5f - initial[1] * scale + frame.y(view)
                assertTrue("$scene vehicle behind the dashboard", top > .32f && top + initial[3] * scale < .607f)
            }
            route.project(camera, route.seconds * .25f)
            assertTrue(kotlin.math.abs(initial[0] - route.bounds[0]) > 1f)
            route.project(camera, route.seconds)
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
            route.project(camera, 0f)
            val previous = route.bounds.copyOf()
            var wraps = 0
            for (i in 1..1024) {
                route.project(camera, route.seconds * i / 1024)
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
    fun landmarksAndForegroundVehiclesStayInFrameOnWidePhones() {
        // Depth and elevation in the baked camera's coordinates, before the phone crop.
        fun checkFrame(scene: Scene, upper: Pair<Float, Float>, lower: Pair<Float, Float>, inset: Float) {
            val camera = assets.resolve(scene.folderPath(true) + "villa.mesh")
                .inputStream().use { SceneCamera.read(it) }
            for (aspect in listOf(16f / 9f, 20f / 9f, 21f / 9f)) {
                val viewport = SceneViewport(scene, true, aspect)
                val frame = SceneFraming.Standard
                val visible = camera.rise / (1f + 2f * viewport.marginY)
                for ((depth, z) in listOf(upper, lower)) {
                    val height = camera.y(depth, z) / visible + frame.verticalBias(viewport) * viewport.marginY
                    val v = .5f - height * frame.scale(viewport) + frame.y(viewport)
                    assertTrue("$scene at $aspect, screen y=$v", v in inset..(1f - inset))
                }
            }
        }
        checkFrame(Scene.OIL, .529f to 13.25f, -6.4f to -1.44f, .04f) // Beacon and launch
        checkFrame(Scene.SOLAR, 24f to 3.88f, -31.757f to 2.423f, .05f) // Far field and mower
        checkFrame(Scene.HYDROGEN, 3.943f to 6.55f, -19.05f to -.06f, .05f) // Tank and tanker
        checkFrame(Scene.CSP, 0f to 13.546f, -14.63f to -1.36f, .025f) // Aerial and cleaning truck
        checkFrame(Scene.BERLIN, 24.5f to 16.65f, -29.35f to -1.62f, .02f) // TV tower and Spree launch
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
                    val limit = visible / (2 * SceneFraming.Standard.scale(SceneViewport(scene, true, 21f / 9f)))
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
