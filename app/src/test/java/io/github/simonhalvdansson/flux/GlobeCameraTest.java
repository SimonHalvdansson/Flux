package io.github.simonhalvdansson.flux;

import org.junit.Test;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

public class GlobeCameraTest {
    @Test public void panningKeepsTheFocusOnEuropeAndReversesImmediately() {
        GlobeCamera camera = new GlobeCamera();
        camera.latitude = 52;
        camera.longitude = 14;
        camera.zoom = 4;
        camera.update(1080, 1800, false);
        camera.panEurope(100000f, -100000f);
        assertEquals(34, camera.longitude, 0.001);
        assertEquals(68, camera.latitude, 0.001);
        camera.panEurope(-1f, 1f);
        assertTrue(camera.longitude < 34 && camera.latitude < 68);
        camera.panEurope(-100000f, 100000f);
        assertEquals(-12, camera.longitude, 0.001);
        assertEquals(35, camera.latitude, 0.001);
    }

    @Test public void welcomeHorizonApproachesItsFinalPositionInOneDirection() {
        GlobeCamera camera = new GlobeCamera();
        float previousTop = Float.NEGATIVE_INFINITY;
        for (int i = 0; i <= 100; i++) {
            camera.zoom = GlobeCamera.WORLD_ZOOM + (GlobeCamera.WELCOME_ZOOM - GlobeCamera.WORLD_ZOOM) * i / 100f;
            camera.update(1080, 945, true);
            float top = camera.centerY - camera.radius;
            assertTrue(top >= previousTop);
            previousTop = top;
        }
    }

    @Test public void welcomeEndsWithTheSelectedZoneAtTheCenter() {
        GlobeAtlas.Location oslo = new GlobeAtlas.Location("NO1", "10.75", "59.91");
        GlobeCamera camera = new GlobeCamera();
        camera.latitude = oslo.latitude;
        camera.longitude = oslo.longitude;
        camera.zoom = GlobeCamera.WELCOME_ZOOM;
        camera.update(1080, 945, true);
        float[] pixel = new float[2];
        assertTrue(camera.project(oslo, pixel));
        assertEquals(540f, pixel[0], 0.01f);
        assertEquals(472.5f, pixel[1], 0.01f);
    }
}
