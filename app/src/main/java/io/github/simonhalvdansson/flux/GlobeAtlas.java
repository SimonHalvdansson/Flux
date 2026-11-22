package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.lang.ref.WeakReference;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.function.Consumer;

/** Offline Natural Earth 1:50m geography. See tools/build_globe_texture.py for the atlas format. */
final class GlobeAtlas {
    static class Location {
        final String code;
        final double longitude;
        final double latitude;
        final double sinLatitude;
        final double cosLatitude;

        Location(String code, String lon, String lat) {
            this.code = code;
            longitude = Double.parseDouble(lon);
            latitude = Double.parseDouble(lat);
            sinLatitude = Math.sin(Math.toRadians(latitude));
            cosLatitude = Math.cos(Math.toRadians(latitude));
        }
    }

    static final class Country extends Location {
        final int id;

        Country(String[] fields) {
            super(fields[1], fields[2], fields[3]);
            id = Integer.parseInt(fields[0]);
        }
    }

    private static WeakReference<GlobeAtlas> cached = new WeakReference<>(null);
    private static CompletableFuture<GlobeAtlas> inFlight;
    final Map<String, Country> countries = new LinkedHashMap<>();
    final Map<String, Location> zoneCenters = new LinkedHashMap<>();
    private final Country[] byId = new Country[256];
    final Bitmap texture;
    final String shaderSource;

    static synchronized CompletableFuture<GlobeAtlas> load(Context context) {
        GlobeAtlas loaded = cached.get();
        if (loaded != null) return CompletableFuture.completedFuture(loaded);
        if (inFlight != null) return inFlight;
        Context app = context.getApplicationContext();
        CompletableFuture<GlobeAtlas> request = CompletableFuture.supplyAsync(() -> {
            try {
                return new GlobeAtlas(app);
            } catch (IOException e) {
                throw new CompletionException(e);
            }
        });
        inFlight = request;
        request.whenComplete((atlas, error) -> {
            synchronized (GlobeAtlas.class) {
                // Screens share the decoded texture while visible. A dashboard-only process can reclaim it.
                if (atlas != null) cached = new WeakReference<>(atlas);
                inFlight = null;
            }
        });
        return request;
    }

    private GlobeAtlas(Context context) throws IOException {
        try (InputStream in = context.getAssets().open("globe/earth.png")) {
            BitmapFactory.Options options = new BitmapFactory.Options();
            options.inScaled = false;
            options.inPreferredConfig = Bitmap.Config.ARGB_8888;
            texture = BitmapFactory.decodeStream(in, null, options);
            if (texture == null) throw new IOException("Unreadable globe atlas");
            texture.prepareToDraw();
        }
        try (InputStream in = context.getAssets().open("globe/earth.agsl")) {
            shaderSource = new String(in.readAllBytes(), StandardCharsets.UTF_8);
        }
        readRows(context, "countries.csv", fields -> {
            Country country = new Country(fields);
            countries.put(country.code, country);
            byId[country.id] = country;
        });
        readRows(context, "zone-cities.csv", fields -> {
            Location city = new Location(fields[0], fields[1], fields[2]);
            zoneCenters.put(city.code, city);
        });
    }

    private static void readRows(Context context, String name, Consumer<String[]> accept) throws IOException {
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(
                context.getAssets().open("globe/" + name), StandardCharsets.UTF_8))) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.isEmpty() || line.startsWith("#")) continue;
                accept.accept(line.split(","));
            }
        }
    }

    /** Uses the same projection-to-texture coordinates as earth.agsl for pixel-accurate picking. */
    Country countryAt(double longitude, double latitude) {
        boolean europe = longitude > -28 && longitude < 47 && latitude > 29 && latitude < 74;
        double x = europe ? (longitude + 28) / 75 : (longitude + 180) / 360;
        double y = europe ? 1 + (74 - latitude) / 45 : (90 - latitude) / 180;
        int px = Math.max(0, Math.min(2047, (int) (2048 * x)));
        int py = Math.max(0, Math.min(2047, (int) (1024 * y)));
        return byId[Color.red(texture.getPixel(px, py))];
    }
}
