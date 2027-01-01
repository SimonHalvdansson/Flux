package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.unit.dp
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import kotlin.math.abs
import org.junit.Assert.*
import org.junit.Test

class SceneFramingTest {
    @Test
    fun wideCoversTheWholeCameraAndTiltNeverExposesAnEdge() {
        for (scene in Scene.entries) for (aspect in listOf(.42f, .47f, .5f, 9f / 16f, .78f, 1.5f, 2.23f)) {
            val view = SceneViewport(scene, aspect > 1f, aspect)
            val full = SceneFraming(0f)
            assertEquals(1f, full.scale(view), 0f)
            assertEquals(0f, full.y(view, -1f), 0f)
            assertTrue(SceneFraming.Standard.scale(view) < SceneFraming(2f).scale(view))
            for (lens in listOf(0f, .1f, .75f, 1f, 1.45f, 2f)) {
                val frame = SceneFraming(lens)
                val limit = (frame.scale(view) - 1f) * .5f + .000001f
                for (move in listOf(-1f, 0f, 1f)) {
                    assertTrue(abs(frame.x(view, move)) <= limit)
                    assertTrue(abs(frame.y(view, move)) <= limit)
                }
            }
        }
    }

    @Test
    fun standardAdaptsToShortPhonesAndPinchingAcrossItPreservesTheFocus() {
        for (scene in Scene.entries) {
            val tall = SceneViewport(scene, false, 810f / 1818f)
            val short = SceneViewport(scene, false, 720f / 1280f)
            assertEquals(1.18f, tall.scale(1f), .00001f)
            assertEquals(1.04f, short.scale(1f), .00001f)
            assertEquals(tall.scale(0f), short.scale(0f), 0f)
            assertEquals(tall.scale(2f), short.scale(2f), 0f)
            for (i in 0..40) {
                val lens = i / 20f
                assertEquals(lens, short.lensAt(short.scale(lens)), .00001f)
            }
            val initial = SceneFraming(lens = .85f)
            val zoom = initial.transform(short, 1.12f, .1f, -.1f, 0f, 0f)
            assertTrue(zoom.lens > 1f)
            val back = zoom.transform(short, 1f / 1.12f, .1f, -.1f, 0f, 0f)
            assertEquals(initial.lens, back.lens, .00001f)
            assertEquals(initial.portraitX, back.portraitX, .00001f)
            assertEquals(initial.portraitY, back.portraitY, .00001f)
            val sensor = Offset(.51f, -.7f)
            val eye = initial.eye(short, sensor)
            assertEquals(sensor.x, eye.x, .00001f)
            assertEquals(sensor.y, eye.y, .00001f)
        }
    }

    @Test
    fun landscapeCompositionPreservesTheFocalPointAndManualRange() {
        for (scene in Scene.entries) {
            val view = SceneViewport(scene, true, 1600f / 810f)
            val frame = SceneFraming.Standard
            assertEquals(scene.landscapeShift, frame.x(view), .00001f)
            assertEquals(0f, frame.preset(0, true).x(view), .00001f)
            val sensor = Offset(-.35f, .32f)
            assertEquals(sensor, frame.eye(view, sensor))
            val zoom = frame.transform(view, 1.07f, -.16f, .1f, 0f, 0f)
            assertEquals(1.07f * frame.x(view) + .07f * .16f, zoom.x(view), .00001f)
            val back = zoom.transform(view, 1f / 1.07f, -.16f, .1f, 0f, 0f)
            assertEquals(0f, back.landscapeX, .00001f)
            for (direction in listOf(-1f, 1f)) {
                val dragged = frame.transform(view, 1f, 0f, 0f, direction, 0f)
                assertEquals(.06f * direction, dragged.x(view), .00001f)
                assertEquals(frame, dragged.preset(1, true))
            }
        }
    }

    @Test
    fun dragAndPinchStayBoundedAndKeepTheOtherOrientation() {
        val scene = Scene.PARIS
        val phone = SceneViewport(scene, false, 21.009f / 44.7f)
        val tablet = SceneViewport(scene, true, 42.24f / 30.72f)
        val preset = SceneFraming.Standard
        val portrait = preset.transform(phone, 1.08f, .25f, -.25f, .01f, -.01f)
        assertEquals(-.01f, portrait.x(phone), .00001f)
        assertEquals(preset.y(phone) * 1.08f + .01f, portrait.y(phone), .00001f)
        val wide = portrait.transform(tablet, 3f, 0f, 0f, -4f, 3f)
        assertEquals(2f, wide.lens, 0f)
        assertEquals(-.12f, wide.x(tablet), .00001f)
        assertEquals(.12f, wide.y(tablet), .00001f)
        assertEquals(portrait.x(phone), wide.x(phone), .00001f)
        assertEquals(portrait.y(phone), wide.y(phone), .00001f)
        assertEquals(wide, SceneFraming.decode(wide.encode()))
        assertEquals(portrait.copy(lens = 1f), wide.preset(1, true))
        assertEquals(wide.landscapeY, wide.preset(1, false).landscapeY, 0f)
    }

    @Test
    fun widestLensCanExploreTheUncroppedImageAndStopsAtItsEdges() {
        val wide = SceneFraming(0f)
        for (scene in Scene.entries) {
            val phone = SceneViewport(scene, false, 9f / 20f)
            val landscape = SceneViewport(scene, true, 21f / 9f)
            val tablet = SceneViewport(scene, false, .75f)
            assertEquals(0f, wide.horizontalBias(phone), 0f)
            assertEquals(-scene.landscapeBias, wide.verticalBias(landscape), .000001f)
            for (direction in listOf(1f, -1f)) {
                val side = wide.transform(phone, 1f, 0f, 0f, direction, 0f)
                assertEquals(-direction, side.horizontalBias(phone), .000001f)
                for (view in listOf(landscape, tablet)) {
                    val end = side.transform(view, 1f, 0f, 0f, 0f, direction * 3f)
                    assertEquals(-direction, end.verticalBias(view), .000001f)
                    assertEquals(0f, end.y(view), 0f)
                    val back = end.transform(view, 1f, 0f, 0f, 0f, -direction * .01f)
                    assertTrue(abs(back.verticalBias(view)) < 1f)
                }
            }
        }
    }

    @Test
    fun manualPanMovesTheEyeWithinTheSameTiltLimits() {
        for (scene in Scene.entries) for (wide in listOf(false, true)) {
            val frame = SceneFraming.Standard
            val view = SceneViewport(scene, wide, if (wide) 2.23f else .47f)
            val sensor = Offset(.47f, -.72f)
            val centered = frame.eye(view, sensor)
            assertEquals(sensor.x, centered.x, .00001f)
            assertEquals(sensor.y, centered.y, .00001f)
            for (direction in listOf(-1f, 1f)) {
                val drag = frame.transform(view, 1f, 0f, 0f, direction, direction)
                val eye = drag.eye(view, Offset.Zero)
                assertTrue(eye.x * direction > 0f)
                assertTrue(eye.y * direction < 0f)
                for (tilt in listOf(-1f, 1f)) {
                    val offset = drag.eye(view, Offset(tilt, tilt))
                    assertTrue(abs(offset.x) <= 1f && abs(offset.y) <= 1f)
                }
                assertEquals(centered, drag.preset(1, wide).eye(view, sensor))
            }
        }
    }

    @Test
    fun portraitChartLeavesTheBridgeClearWhileKeepingItsAxisReadable() {
        for (height in listOf(720, 780, 800, 832, 909, 960)) {
            val small = height < 810
            val layout = DashboardLayout(if (small) 360.dp else 405.dp, height.dp, 1f)
            val gap = if (small) 7.dp else 13.dp
            val curve = layout.curveHeight(350.dp, small, gap, 22.dp)
            val panel = curve + (if (small) 50.dp else 73.dp)
            val chartTop = height.dp - 22.dp - 11.dp - 57.dp - gap - panel
            assertTrue(chartTop >= height.dp * .605f)
            assertTrue(curve in 122.dp..183.dp)
        }
        assertEquals(183.dp, DashboardLayout(350.dp, 740.dp, 1.5f).curveHeight(300.dp, true, 7.dp, 22.dp))
        assertEquals(183.dp, DashboardLayout(860.dp, 420.dp, 1f).curveHeight(300.dp, true, 7.dp, 22.dp))
    }

    @Test
    fun shortPhonesLeaveRoomForLandmarksWithoutOverridingEnlargedType() {
        val small = DashboardLayout(320.dp, 640.dp, 1f)
        val room = 640.dp * .32f - 24.dp
        assertEquals(45, small.priceSize(room))
        assertEquals(106.dp, small.curveHeight(300.dp, true, 7.dp, 22.dp))
        val largeText = DashboardLayout(320.dp, 640.dp, 1.5f)
        assertEquals(54, largeText.priceSize(room))
        assertEquals(183.dp, largeText.curveHeight(300.dp, true, 7.dp, 22.dp))
        assertEquals(54, DashboardLayout(360.dp, 720.dp, 1f).priceSize(200.dp))
        assertEquals(73, DashboardLayout(405.dp, 909.dp, 1f).priceSize(240.dp))
    }

    @Test
    fun landscapeProtectsTheCentreAndBothColumns() {
        val phone = DashboardLayout(780.dp, 360.dp, 1f)
        val available = 716.dp // Side navigation bar and panel padding.
        val gap = phone.panelGap(available)
        val priceWidth = (available - gap) / 2.08f
        assertTrue(priceWidth >= 271.dp)
        assertTrue(priceWidth + gap > 390.dp)
        assertEquals(12.dp + priceWidth / 2f, phone.priceCenter(740.dp))
        assertEquals(14.dp, phone.panelGap(490.dp))
        assertEquals(14.dp, DashboardLayout(780.dp, 360.dp, 1.5f).panelGap(available))
        assertEquals(28.dp, DashboardLayout(700.dp, 570.dp, 1.5f).panelGap(668.dp))
    }

    @Test
    fun missingAndDamagedPreferencesUseStandardFraming() {
        for (raw in listOf(null, "", "3,0,0,0,0", "0,0", "1,NaN,0,0,0", "unexpected"))
            assertEquals(SceneFraming.Standard, SceneFraming.decode(raw))
    }
}
