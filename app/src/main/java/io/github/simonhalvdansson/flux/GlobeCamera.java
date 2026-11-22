package io.github.simonhalvdansson.flux;

/** The inverse used for touch picking and the forward transform for geographic labels share a camera. */
final class GlobeCamera {
    static final float WORLD_ZOOM = 0.90f;
    static final float WELCOME_ZOOM = 2.55f;
    private static final double MAX_TILT = Math.toRadians(42);
    private static final double WELCOME_HORIZON = WELCOME_ZOOM * (1 - Math.sin(MAX_TILT));
    double longitude = -28;
    double latitude = 28;
    float zoom = WORLD_ZOOM;
    float radius;
    float centerX;
    float centerY;
    double longitudeRad;
    double sinLatitude;
    double cosLatitude;

    void update(int width, int height, boolean welcome) {
        double tilt = MAX_TILT * Math.max(0, Math.min(1, (zoom - 1) / 1.25));
        if (welcome) {
            // Move the upper horizon in one direction as the globe grows in the frame.
            double fraction = Math.max(0, Math.min(1, (zoom - WORLD_ZOOM) / (WELCOME_ZOOM - WORLD_ZOOM)));
            double horizon = WORLD_ZOOM + (WELCOME_HORIZON - WORLD_ZOOM) * fraction;
            tilt = Math.asin(Math.max(-1, Math.min(1, 1 - horizon / zoom)));
        }
        double eyeLatitude = Math.max(-88, latitude - Math.toDegrees(tilt));
        longitudeRad = Math.toRadians(longitude);
        sinLatitude = Math.sin(Math.toRadians(eyeLatitude));
        cosLatitude = Math.cos(Math.toRadians(eyeLatitude));
        radius = Math.min(width, height) * 0.46f * zoom;
        centerX = width * 0.5f;
        centerY = height * 0.50f + radius * (float) Math.sin(Math.toRadians(latitude - eyeLatitude));
    }

    boolean project(GlobeAtlas.Location country, float[] xy) {
        double delta = Math.toRadians(country.longitude) - longitudeRad;
        double x = country.cosLatitude * Math.sin(delta);
        double towards = country.cosLatitude * Math.cos(delta);
        double depth = sinLatitude * country.sinLatitude + cosLatitude * towards;
        if (depth < 0.14) return false;
        xy[0] = centerX + (float) (radius * x);
        xy[1] = centerY - (float) (radius * (cosLatitude * country.sinLatitude - sinLatitude * towards));
        return true;
    }

    GlobeAtlas.Country pick(GlobeAtlas atlas, float px, float py) {
        if (radius <= 0) return null;
        double x = (px - centerX) / radius;
        double y = (centerY - py) / radius;
        double z2 = 1 - x * x - y * y;
        if (z2 < 0) return null;
        double z = Math.sqrt(z2);
        double lat = Math.asin(Math.max(-1, Math.min(1, sinLatitude * z + cosLatitude * y)));
        double lon = longitudeRad + Math.atan2(x, cosLatitude * z - sinLatitude * y);
        return atlas.countryAt(wrap(Math.toDegrees(lon)), Math.toDegrees(lat));
    }

    static double wrap(double longitude) {
        return longitude - 360 * Math.floor((longitude + 180) / 360);
    }
}
