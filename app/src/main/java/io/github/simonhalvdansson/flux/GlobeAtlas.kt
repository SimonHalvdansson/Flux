package io.github.simonhalvdansson.flux

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Color
import java.io.BufferedReader
import java.io.IOException
import java.io.InputStreamReader
import java.lang.ref.WeakReference
import java.nio.charset.StandardCharsets
import java.util.LinkedHashMap
import java.util.concurrent.CompletableFuture
import java.util.concurrent.CompletionException
import java.util.function.Consumer

/** Offline Natural Earth 1:50m geography. See tools/build_globe_texture.py for the atlas format. */
class GlobeAtlas {
    open class Location {
        @JvmField val code: String
        @JvmField val longitude: Double
        @JvmField val latitude: Double
        @JvmField val sinLatitude: Double
        @JvmField val cosLatitude: Double

        constructor(code: String, lon: String, lat: String) {
            this.code = code
            longitude = (lon).toDouble()
            latitude = (lat).toDouble()
            sinLatitude = Math.sin(Math.toRadians(latitude))
            cosLatitude = Math.cos(Math.toRadians(latitude))
        }
    }

    class Country : Location {
        @JvmField val id: Int

        constructor(fields: Array<String>) : super(fields[1], fields[2], fields[3]) {

            id = (fields[0]).toInt()
        }
    }

    @JvmField val countries: MutableMap<String, Country> = LinkedHashMap()
    @JvmField val zoneCenters: MutableMap<String, Location> = LinkedHashMap()
    private val byId: Array<Country?> = arrayOfNulls<Country>(256)
    @JvmField val texture: Bitmap
    @JvmField val shaderSource: String

    private @Throws(IOException::class) constructor(context: Context) {
        context.getAssets().open("globe/earth.png").use { stream ->
            val options = BitmapFactory.Options()
            options.inScaled = false
            options.inPreferredConfig = Bitmap.Config.ARGB_8888
            texture =
                BitmapFactory.decodeStream(stream, null, options)
                    ?: throw IOException("Invalid atlas")
            texture.prepareToDraw()
        }
        context.getAssets().open("globe/earth.agsl").use { stream ->
            shaderSource = String(stream.readAllBytes(), StandardCharsets.UTF_8)
        }
        for (place in places(context).values) {
            if (place is Country) {
                countries[place.code] = place
                byId[place.id] = place
            } else {
                zoneCenters.put(place.code, place)
            }
        }
    }

    // The dashboard can load this small coordinate index without decoding the map.
    /** Uses the same projection-to-texture coordinates as earth.agsl for pixel-accurate picking. */
    fun countryAt(longitude: Double, latitude: Double): Country? {
        val europe: Boolean = longitude > -28 && longitude < 47 && latitude > 29 && latitude < 74
        val x: Double = (if (europe) (longitude + 28) / 75 else (longitude + 180) / 360)
        val y: Double = (if (europe) 1 + (74 - latitude) / 45 else (90 - latitude) / 180)
        val px: Int = Math.max(0, Math.min(2047, ((2048 * x)).toInt()))
        val py: Int = Math.max(0, Math.min(2047, ((1024 * y)).toInt()))
        return byId[Color.red(texture.getPixel(px, py))]
    }

    companion object {
        private var cached: WeakReference<GlobeAtlas> = WeakReference(null)
        private var inFlight: CompletableFuture<GlobeAtlas>? = null
        private var places: Map<String, Location>? = null

        @Synchronized
        @JvmStatic
        fun load(context: Context): CompletableFuture<GlobeAtlas> {
            val loaded = cached.get()
            if (loaded != null) return CompletableFuture.completedFuture(loaded)
            inFlight?.let {
                return it
            }
            val app: Context = context.getApplicationContext()
            val request: CompletableFuture<GlobeAtlas> =
                CompletableFuture.supplyAsync({
                    try {
                        GlobeAtlas(app)
                    } catch (e: IOException) {
                        throw CompletionException(e)
                    }
                })
            inFlight = request
            request.whenComplete({ atlas, error ->
                synchronized(GlobeAtlas::class.java) {
                    // Screens share the decoded texture while visible. A dashboard-only process can
                    // reclaim it.
                    if (atlas != null) cached = WeakReference(atlas)
                    inFlight = null
                }
            })
            return request
        }

        private @Synchronized @Throws(IOException::class) fun places(
            context: Context
        ): Map<String, Location> {
            if (places == null) {
                val index: MutableMap<String, Location> = LinkedHashMap()
                readRows(
                    context,
                    "countries.csv",
                    { fields ->
                        val country = Country(fields)
                        index.put(country.code, country)
                    },
                )
                readRows(
                    context,
                    "zone-cities.csv",
                    { fields ->
                        val city = Location(fields[0], fields[1], fields[2])
                        index.put(city.code, city)
                    },
                )
                places = index
            }
            return checkNotNull(places)
        }

        @JvmStatic
        @Throws(IOException::class)
        fun marketLocation(context: Context, country: String, area: String): Location? {
            val index: Map<String, Location> = places(context)
            return index[area] ?: index[country]
        }

        private @Throws(IOException::class) fun readRows(
            context: Context,
            name: String,
            accept: Consumer<Array<String>>,
        ) {
            BufferedReader(
                    InputStreamReader(
                        context.getAssets().open("globe/" + name),
                        StandardCharsets.UTF_8,
                    )
                )
                .use { reader ->
                    reader.forEachLine { line ->
                        if (line.isEmpty() || line.startsWith("#")) return@forEachLine
                        accept.accept(line.split(",").toTypedArray())
                    }
                }
        }
    }
}
