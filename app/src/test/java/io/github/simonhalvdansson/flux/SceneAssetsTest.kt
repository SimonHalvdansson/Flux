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
        landmark(Scene.OFFSHORE, 1.7f, -12f, 5.03f)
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
        landmark(Scene.LONDON, 1.051f, -11.67f, -2.14f)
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
        landmark(Scene.HAMBURG, -7.021f, 36.186f, 11.726f)
        landmark(Scene.HAMBURG, 10.157f, 39.491f, 10.937f)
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
        landmark(Scene.SOFIA, -5.771f, -3.187f, 15.137f)
        landmark(Scene.SOFIA, 2.953f, 2.371f, 13.556f)
        landmark(Scene.SOFIA, -7.266f, -4.14f, 2.803f)
        landmark(Scene.SOFIA, 6.837f, -3.726f, 0.454f)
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
        landmark(Scene.NAPLES, 3.669f, 31.137f, 1.452f)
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
        landmark(Scene.VALENCIA, 6.7703f, 10.1878f, 5.0093f)
        landmark(Scene.VALENCIA, -5.4797f, 18.8942f, 4.823f)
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
        landmark(Scene.FRANKFURT, -4.35f, 21.111f, 9.261f)
        landmark(Scene.FRANKFURT, 8.533f, -6.05f, 4.183f)
        landmark(Scene.FRANKFURT, -2.793f, -8.32f, 2.259f)
        // Zaragoza • Basilica del Pilar
        landmark(Scene.ZARAGOZA, -3.6238f, 15.638f, 10.734f)
        landmark(Scene.ZARAGOZA, 8.4715f, 9.6239f, 10.734f)
        landmark(Scene.ZARAGOZA, 0.9889f, 9.745f, 8.946f)
        landmark(Scene.ZARAGOZA, -6.7327f, -1.2022f, 1.344f)
        // Seville • Plaza de España
        landmark(Scene.SEVILLE, -3.932f, 12.397f, 11.766f)
        landmark(Scene.SEVILLE, 10.563f, 29.827f, 9.341f)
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
        landmark(Scene.STUTTGART, 8.991f, 41.317f, 5.478f)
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
        landmark(Scene.DRESDEN, 3.347f, 8.683f, 11.367f)
        landmark(Scene.DRESDEN, 3.215f, 7.289f, 7.131f)
        landmark(Scene.DRESDEN, -8.057f, 8.17f, 8.063f)
        landmark(Scene.DRESDEN, -0.463f, -4.555f, 0.353f)
        // Poznań • Stary Rynek
        landmark(Scene.POZNAN, 2.58f, 1.915f, 15.41f)
        landmark(Scene.POZNAN, 5.82f, -1.02f, 7.964f)
        landmark(Scene.POZNAN, 3.787f, -2.014f, 0.514f)
        landmark(Scene.POZNAN, -5.54f, -5.489f, 4.324f)
        landmark(Scene.POZNAN, 10.16f, -6.198f, 0.237f)
        // Nuremberg • Weinstadel & Henkersteg
        landmark(Scene.NUREMBERG, 8.6623f, 26.1109f, 7.1f)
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
        landmark(Scene.TOULOUSE, -3.246f, -4.384f, 1.496f)
        landmark(Scene.TOULOUSE, 3.653f, -7.805f, 1.588f)
        landmark(Scene.TOULOUSE, -10.209f, 14.325f, 6.681f)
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
        landmark(Scene.BOLOGNA, 0.955f, 4.427f, 15.13f)
        landmark(Scene.BOLOGNA, -1.641f, 3.812f, 7.319f)
        landmark(Scene.BOLOGNA, 9.672f, 34.311f, 9.001f)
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
        landmark(Scene.MALMO, 2.911f, 60f, 3.393f)
        landmark(Scene.MALMO, 12.2365f, 58.3925f, 3.393f)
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
        landmark(Scene.NOVISAD, -6.868f, -8.71f, 0.471f)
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
        landmark(Scene.PLOVDIV, -9.3358f, 18.7091f, 3.1646f)
        landmark(Scene.PLOVDIV, 10.7777f, 30.3467f, -0.322f)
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
