package io.github.simonhalvdansson.flux

import androidx.compose.ui.geometry.Offset
import io.github.simonhalvdansson.flux.AppearancePreferences.Scene
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.DeflaterOutputStream
import kotlin.math.abs
import org.junit.Assert.*
import org.junit.Test

class ModelRendererTest {
    private val assets = SceneFiles

    private fun camera(scene: Scene, wide: Boolean): ModelCamera {
        val reference = assets.resolve(scene.folderPath(wide) + "villa.mesh")
            .inputStream().use { SceneCamera.read(it) }
        val header = assets.resolve(scene.modelPath(wide) + "mesh.bin")
            .inputStream().use { it.readNBytes(100) }
        return ModelCamera(reference, ByteBuffer.wrap(header).order(ByteOrder.LITTLE_ENDIAN).getFloat(52))
    }

    @Test
    fun referenceEyeAndLensAreSharedWithTheLightweightRenderer() {
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val camera = camera(scene, wide)
            with(camera.reference) {
                camera.move(-1f, Offset.Zero, SceneCrop(), span / rise)
                assertArrayEquals(floatArrayOf(eyeX, eyeD, eyeZ), camera.eye, .0001f)
                assertEquals(cosine, camera.axes[2], .00001f)
                assertEquals(sine, camera.axes[3], .00001f)
                assertEquals(2f / span, camera.crop[0], .00001f)
                assertEquals(2f / rise, camera.crop[1], .00001f)
                val projected = FloatArray(3)
                camera.project(1.25f, 6f, 3.2f, projected)
                assertEquals(x(1.25f, 6f, 3.2f), projected[0], .0001f)
                assertEquals(y(6f, 3.2f), projected[1], .0001f)
            }
        }
    }

    @Test
    fun lensAndDragProjectToThePreviewThroughoutTheEntrance() {
        for (scene in listOf(Scene.ALPINE, Scene.COPENHAGEN, Scene.PRAGUE)) {
            for (aspect in listOf(.42f, .5625f, .78f, 1.2f, 2.3f)) {
                val wide = aspect > 1f
                val view = SceneViewport(scene, wide, aspect)
                val camera = camera(scene, wide)
                val ref = camera.reference
                val sx = maxOf(1f, ref.span / ref.rise / aspect)
                val sy = maxOf(1f, aspect * ref.rise / ref.span)
                for (lens in listOf(0f, .57f, 1f, 2f)) {
                    for (drag in listOf(-.21f, 0f, .085f, .22f)) {
                        val frame = SceneFraming(lens, drag, -drag, drag, -drag)
                        for (pan in listOf(-1f, .25f, 1f)) {
                            for (progress in listOf(0f, .44f, 1f)) {
                                val zoom = 1f + (frame.scale(view) - 1f) * progress
                                val dx = frame.x(view, -.21f * (pan + 1f)) * progress
                                val dy = frame.y(view) * progress
                                val expected = floatArrayOf(
                                    2f * sx / ref.span * zoom,
                                    2f * sy / ref.rise * zoom,
                                    -frame.horizontalBias(view) * (sx - 1f) * zoom + 2f * dx,
                                    frame.verticalBias(view) * (sy - 1f) * zoom - 2f * dy,
                                )
                                camera.move(pan, Offset(.73f, -.4f), frame.crop(view, pan, progress), aspect)
                                assertArrayEquals("$scene $aspect $lens $drag $pan $progress",
                                    expected, camera.crop, .00001f)
                            }
                        }
                    }
                }
            }
        }
    }

    @Test
    fun movingTheCameraSeparatesObjectsOnTheSameRayInBothOrientations() {
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val camera = camera(scene, wide)
            val ref = camera.reference
            fun separation(pan: Float, tilt: Offset): Offset {
                camera.move(pan, tilt, SceneCrop(), if (wide) 2.1f else .45f)
                fun point(distance: Float): Offset {
                    val p = FloatArray(3)
                    camera.project(ref.eyeX, ref.eyeD + ref.cosine * distance, ref.eyeZ - ref.sine * distance, p)
                    return Offset(p[0], p[1])
                }
                return point(camera.near * 4.5f) - point(camera.near * 8f)
            }
            val id = scene.modelPath(wide)
            assertTrue(id, separation(-1f, Offset.Zero).getDistance() < .0002f)
            val middle = separation(0f, Offset.Zero)
            assertTrue(id, middle.x < -.8f && middle.y < -.32f)
            assertTrue(id, separation(1f, Offset.Zero).x < middle.x - .8f)
            val tilt = separation(-1f, Offset(1f, -1f))
            assertTrue(id, tilt.x > .5f && tilt.y < -.4f)
        }
    }

    private fun ModelData.word(v: Int, lane: Int) = buffer.getShort(v * 12 + lane * 2).toInt() and 65535
    private fun ModelData.point(v: Int, axis: Int) = origin[axis] + size[axis] * (word(v, axis) / 65535f)
    private fun ModelData.vertex(i: Int) = buffer.getInt(vertexBytes + 4 * i)

    @Test
    fun spillwayMotionStartsAtTheLipAndReachesThePool() {
        val mesh = assets.resolve(Scene.HYDRO.modelPath(false) + "mesh.bin")
        val data = mesh.inputStream().use(::ModelData)
        val water = (0 until data.vertices).filter { data.word(it, 5) == 260 }
        assertEquals(SPILLWAY_LIP, water.maxOf { data.point(it, 2) }, .002f)
        // The lowest row of the mesh includes a few centimetres of spray.
        assertEquals(SPILLWAY_LIP - SPILLWAY_DROP, water.minOf { data.point(it, 2) }, .05f)
    }

    // Intersect the opaque triangles with three lines just inside the frame.
    // Looking down on the first tab used to expose sky *below* the Vltava.
    // Check the uncropped camera so zoom and the bottom card cannot hide it.
    private fun checkGround(scene: Scene, wide: Boolean, data: ModelData) = with(data) {
        val camera = camera(scene, wide)
        val ref = camera.reference
        val count = if (wide) solidCount else portraitCount
        val x = FloatArray(vertices)
        val y = FloatArray(vertices)
        val projected = FloatArray(3)
        val border = .999f
        val segments = ArrayList<ClosedFloatingPointRange<Float>>()
        fun checkLine(axis: FloatArray, at: Float, along: FloatArray, start: Float) {
            segments.clear()
            fun intersect(a: Int, b: Int) =
                along[a] + (along[b] - along[a]) * ((at - axis[a]) / (axis[b] - axis[a]))
            for (i in 0 until count step 3) {
                val a = vertex(i)
                val b = vertex(i + 1)
                val c = vertex(i + 2)
                val ab = (axis[a] < at) != (axis[b] < at)
                val ac = (axis[a] < at) != (axis[c] < at)
                if ((!ab && !ac) || word(a, 5) == 265) continue // Sky
                val lo = if (ab) intersect(a, b) else intersect(b, c)
                val hi = if (ac) intersect(a, c) else intersect(b, c)
                segments.add(minOf(lo, hi)..maxOf(lo, hi))
            }
            var end = start
            for (segment in segments.sortedBy { it.start }) {
                if (segment.start > end + .002f) break
                end = maxOf(end, segment.endInclusive)
                if (end >= border) return
            }
            fail("$scene wide=$wide at eye ${camera.eye.contentToString()} has a gap on " +
                "${if (axis === x) "x" else "y"}=$at after $end")
        }
        for (pan in -1..1) for (dx in listOf(-1f, 1f)) for (dy in listOf(-1f, 1f)) {
            camera.move(pan.toFloat(), Offset(dx, dy), SceneCrop(), ref.span / ref.rise)
            for (v in 0 until vertices) {
                val travel = (word(v, 5) - 512).coerceAtLeast(0) / 255f
                val side = point(v, 0) + (camera.eye[0] - ref.eyeX) * travel
                camera.project(side, point(v, 1), point(v, 2), projected)
                x[v] = 2f * projected[0] / ref.span
                y[v] = -2f * projected[1] / ref.rise
            }
            checkLine(y, border, x, -border)
            checkLine(x, -border, y, .15f)
            checkLine(x, border, y, .15f)
        }
    }

    // The portrait prefix is baked offline. Use the actual mobile orbit here
    // so widening it cannot silently remove a roof, branch or moving vehicle.
    private fun checkPortraitEdges(scene: Scene, data: ModelData) = with(data) {
        if (data.portraitCount == data.solidCount) return@with
        val camera = camera(scene, false)
        val ref = camera.reference
        val projected = FloatArray(3)
        val field = ref.span * .5f
        val end = data.vertexBytes + data.solidCount * 4
        val start = data.vertexBytes + data.portraitCount * 4
        val side = IntArray(data.vertices)
        for (pan in -1..1) for (dx in listOf(-1f, 1f)) for (dy in listOf(-1f, 1f)) {
            camera.move(pan.toFloat(), Offset(dx, dy), SceneCrop(), ref.span / ref.rise)
            side.fill(0)
            for (i in start until end step 12) {
                var edge = 0
                for (j in i until i + 12 step 4) {
                    val v = data.buffer.getInt(j)
                    if (side[v] == 0) {
                        val material = word(v, 5)
                        check(material != 257 && material != 269) { "$scene discarded moving geometry" }
                        val travel = (material - 512).coerceAtLeast(0) / 255f
                        val x = point(v, 0) + (camera.eye[0] - ref.eyeX) * travel
                        camera.project(x, point(v, 1), point(v, 2), projected)
                        check(abs(projected[0]) > field) { "$scene vertex $v inside the portrait field" }
                        side[v] = if (projected[0] < 0) -1 else 1
                    }
                    check(edge == 0 || edge == side[v]) { "$scene triangle crosses the portrait field" }
                    edge = side[v]
                }
            }
        }
    }

    // A canopy may span several rows of trees. A steep depth change
    // between adjacent leaves used to turn the ridge into long streaks
    // on the third tab, even though the reference frame looked perfect.
    private fun checkFoliage(scene: Scene, wide: Boolean, model: ModelData) = with(model) {
        val camera = camera(scene, wide)
        val aspect = camera.reference.span / camera.reference.rise
        val original = Array(3) { FloatArray(3) }
        val moved = Array(3) { FloatArray(3) }
        fun area(p: Array<FloatArray>) =
            (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) -
                (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])
        fun project(i: Int, out: Array<FloatArray>) {
            for (j in 0..2) {
                val v = vertex(i + j)
                camera.project(point(v, 0), point(v, 1), point(v, 2), out[j])
            }
        }
        for (i in model.solidCount until model.count step 3) {
            if (word(vertex(i), 5) != 263) continue
            camera.move(-1f, Offset.Zero, SceneCrop(), aspect)
            project(i, original)
            val before = area(original)
            if (abs(before) < .02f) continue
            camera.move(1f, Offset(-1f, -1f), SceneCrop(), aspect)
            project(i, moved)
            val ratio = area(moved) / before
            check(ratio in .5f..1.6f) { "$scene foliage triangle ${i / 3} folded or stretched by $ratio" }
        }
    }

    @Test
    fun brdaRiverbedStaysUnderTheWaterAfterMeshReduction() {
        val path = Scene.BYDGOSZCZ.modelPath(false)
        val model = assets.resolve(path + "mesh.bin").inputStream().use(::ModelData)
        // The two quays used to become one continuous ramp over the river.
        // Check the actual encoded surfaces at three points in the channel.
        with(model) {
            for ((x, d) in listOf(-10f to -12f, 0f to -11f, 9f to -14f)) {
                var bed = Float.NEGATIVE_INFINITY
                var water = Float.NEGATIVE_INFINITY
                for (i in 0 until solidCount step 3) {
                    val a = vertex(i)
                    val tag = word(a, 5)
                    if (tag != 268 && tag !in 512..767) continue
                    val b = vertex(i + 1)
                    val c = vertex(i + 2)
                    val ax = point(a, 0)
                    val ad = point(a, 1)
                    val bx = point(b, 0) - ax
                    val bd = point(b, 1) - ad
                    val cx = point(c, 0) - ax
                    val cd = point(c, 1) - ad
                    val area = bx * cd - bd * cx
                    if (abs(area) < 1e-6f) continue
                    val u = ((x - ax) * cd - (d - ad) * cx) / area
                    val v = ((d - ad) * bx - (x - ax) * bd) / area
                    if (u < 0f || v < 0f || u + v > 1f) continue
                    val z = (1f - u - v) * point(a, 2) + u * point(b, 2) + v * point(c, 2)
                    if (tag == 268) bed = maxOf(bed, z) else water = maxOf(water, z)
                }
                assertTrue("Brda at ($x, $d), bed $bed, water $water",
                    bed.isFinite() && water.isFinite() && bed < water)
            }
        }
    }

    @Test
    fun everyCameraHasAnIndexedModelWithAllItsMaterialsAndLighting() {
        val checked = mutableSetOf<String>()
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val id = scene.modelPath(wide)
            if (!checked.add(id)) continue
            val folder = assets.resolve(id)
            val model = folder.resolve("mesh.bin").inputStream().use(::ModelData)
            checkGround(scene, wide, model)
            checkFoliage(scene, wide, model)
            if (scene.modelPath(false) != scene.modelPath(true)) {
                assertEquals(id, model.solidCount, model.portraitCount)
            } else {
                checkGround(scene, true, model)
                checkPortraitEdges(scene, model)
            }
            assertTrue(id, model.vertices in 1000 until model.count)
            assertEquals(id, model.alphaOffset + (model.height - model.alphaTop) * model.width, model.buffer.limit())
            assertEquals(id, 0, model.buffer.position())
            val materials = mutableSetOf<Int>()
            var nearest = Int.MAX_VALUE
            var farthest = 0
            val values = model.buffer.asShortBuffer()
            for (i in 0 until model.vertices) {
                val tag = values.get(i * 6 + 5).toInt() and 65535
                materials.add(tag)
                // In Wave energy the converters are the only built structures.
                if (tag == 0 || tag == 269) {
                    val depth = values.get(i * 6 + 1).toInt() and 65535
                    nearest = minOf(nearest, depth)
                    farthest = maxOf(farthest, depth)
                }
            }
            // Alpha-masked objects must never occlude later fragments by
            // writing depth. Their transparent texels blend as zero.
            for (i in 0 until model.count) {
                val vertex = model.buffer.getInt(model.vertexBytes + i * 4)
                val tag = values.get(vertex * 6 + 5).toInt() and 65535
                val translucent = tag == 258 || tag == 263 || tag == 264 || tag == 266 ||
                    tag == 267 || tag == 272 || tag == 273
                check(translucent == (i >= model.solidCount)) { "$id material $tag in wrong draw at index $i" }
            }
            assertTrue(id, farthest - nearest > 100)
            assertTrue(id, materials.all { it in 0..269 || it in 272..273 || it in 512..767 })
            assertTrue(id, 265 in materials) // Sky
            assertEquals(id, scene.hasWater, materials.any { it in 512..767 })
            assertEquals(id, scene.hasVehicle, 257 in materials)
            assertEquals(id, scene == Scene.WAVE, 269 in materials)
            if (!scene.hasVehicle) assertEquals(id, 0f, model.route[9], 0f)
            assertEquals(id, scene == Scene.PARIS, 258 in materials)
            if (scene == Scene.HYDRO) assertTrue(materials.containsAll(listOf(260, 261)))
            if (scene in listOf(Scene.NUCLEAR, Scene.COAL, Scene.GEOTHERMAL)) assertTrue(id, 264 in materials)
            if (scene == Scene.COPENHAGEN) assertTrue(materials.any { it in 128..255 })
            if (materials.any { it == 263 || it == 264 || it == 266 }) {
                assertTrue(id, model.alphaTop < model.height)
                assertTrue(id, (model.alphaOffset until model.buffer.limit()).any { model.buffer.get(it) != 0.toByte() })
            }
            for (exposure in Exposure.entries) {
                val file = folder.resolve(exposure.file + ".avif")
                val header = file.inputStream().use { it.readNBytes(1024) }
                assertEquals(file.path, "ftypavif", header.decodeToString(4, 12))
                val meta = ByteBuffer.wrap(header)
                val ispe = (0..header.size - 16).first { meta.getInt(it) == 0x69737065 }
                assertEquals(file.path, model.width, meta.getInt(ispe + 8))
                assertEquals(file.path, model.height, meta.getInt(ispe + 12))
            }
        }
        val packaged = assets.paths().filter { it.substringBeforeLast('/').endsWith("/live") }.toSet()
        val expected = checked.flatMap { folder ->
            listOf(folder + "mesh.bin") + Exposure.entries.map { folder + it.file + ".avif" }
        }
        assertEquals(expected.toSet(), packaged)
    }

    @Test
    fun bridgeVehiclesLoopFromTheirAuthoredPose() {
        for (scene in Scene.entries.filter { it.hasVehicle }) {
            val data = assets.resolve(scene.modelPath(false) + "mesh.bin").inputStream().use(::ModelData)
            val path = data.route
            assertTrue(path[9] > 0f)
            val route = ModelRoute(path)
            for (t in listOf(0f, path[9], 2 * path[9])) {
                route.move(t)
                assertArrayEquals(FloatArray(3), route.offset, .0001f)
            }
            route.move(path[9] * .25f)
            assertTrue(abs(route.offset[0]) > 1f)
        }
    }

    @Test
    fun offshoreBoatStaysMooredInFrontOfTheTurbines() {
        // There must still be a boat when the travelling route is absent.
        val scene = Scene.OFFSHORE
        assertFalse(scene.hasVehicle)
        val data = assets.resolve(scene.modelPath(false) + "mesh.bin").inputStream().use(::ModelData)
        assertEquals(0f, data.route[9], 0f)
        val deck = (0 until data.vertices).count { v ->
            data.word(v, 5) == 0 && abs(data.point(v, 0) + 2.31f) < .92f &&
                abs(data.point(v, 1) + 18.5f) < .52f && data.point(v, 2) in .18f..1.1f
        }
        assertTrue("Missing moored boat in front of the nearest turbine", deck > 30)
    }

    @Test
    fun narrowDeltasKeepTheirRunningSumAcrossBlocksAndTheirFullPrecision() {
        val count = 8193
        val header = ByteBuffer.allocate(100).order(ByteOrder.LITTLE_ENDIAN)
        header.putInt(0x344d4c46).putInt(count).putInt(count).putInt(count)
            .putInt(2048).putInt(2).putInt(1)
        header.position(40)
        repeat(4) { header.putFloat(1f) }
        header.putInt(96, count)
        val out = ByteArrayOutputStream()
        out.write(header.array())
        DeflaterOutputStream(out).use { stream ->
            repeat(6) { lane ->
                // The first five signed steps are 32767, -128, -127, 127, -32768.
                stream.write(byteArrayOf(3, 0, -128, -128, -127, 127, -128))
                stream.write(ByteArray(8192 - 5))
                stream.write(byteArrayOf(-1, 127, -128, -1, 0, -128))
                stream.write(byteArrayOf(0, 0, lane.toByte()))
            }
            // Start with a large index, step back, then cross the boundary.
            stream.write(byteArrayOf(1, 0, -128, -1))
            stream.write(ByteArray(8192 - 2))
            stream.write(byteArrayOf(0, 32, 0, 0))
            stream.write(byteArrayOf(1, 0, -128, 1, -32, -1, -1))
            stream.write(ByteArray(2048) { it.toByte() })
        }
        val model = ModelData(out.toByteArray().inputStream())
        assertEquals(32767, model.word(0, 0))
        assertEquals(32639, model.word(1, 0))
        assertEquals(32512, model.word(2, 0))
        for (lane in 0..5) assertEquals(65536 - 129 + lane, model.word(8192, lane))
        assertEquals(8192, model.vertex(0))
        assertEquals(8191, model.vertex(8191))
        assertEquals(0, model.vertex(8192))
        assertEquals(0, model.buffer.position())
        assertEquals(255, model.buffer.get(model.alphaOffset + 2047).toInt() and 255)
    }

    @Test
    fun malformedShortBlocksAreRejected() {
        val header = ByteBuffer.allocate(100).order(ByteOrder.LITTLE_ENDIAN)
        header.putInt(0x344d4c46).putInt(3).putInt(3).putInt(3)
            .putInt(2048).putInt(1).putInt(1)
        header.position(40)
        repeat(4) { header.putFloat(1f) }
        header.putInt(96, 3)
        for (bad in listOf(
            byteArrayOf(4, 0, 0, 0, 0), // Too many words
            byteArrayOf(0, 0, -128, 0, 0), // Unmatched marker
            byteArrayOf(1, 0, 0, 0, 0, 0, 0), // Unused word
        )) {
            val out = ByteArrayOutputStream()
            out.write(header.array())
            DeflaterOutputStream(out).use { it.write(bad) }
            assertThrows(IllegalStateException::class.java) { ModelData(out.toByteArray().inputStream()) }
        }
    }

    @Test
    fun malformedModelsFailBeforeAnyUpload() {
        val file = assets.resolve(Scene.COPENHAGEN.modelPath(false) + "mesh.bin")
        val header = file.inputStream().use { it.readNBytes(100) }
        assertThrows(IOException::class.java) { ModelData(header.inputStream()) }
        val bytes = ByteBuffer.wrap(header).order(ByteOrder.LITTLE_ENDIAN)
        for (offset in listOf(0, 4, 8, 12, 16, 20, 52, 96)) {
            val initial = bytes.getInt(offset)
            bytes.putInt(offset, 0)
            assertThrows(IllegalStateException::class.java) { ModelData(header.inputStream()) }
            bytes.putInt(offset, initial)
        }
    }
}
