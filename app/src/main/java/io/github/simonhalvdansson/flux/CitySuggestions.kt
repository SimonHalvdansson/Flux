package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.location.LocationManager
import android.os.CancellationSignal
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene
import kotlin.math.cos
import kotlin.math.sin
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withTimeoutOrNull
import kotlin.coroutines.resume

internal data class CityCenter(val scene: Scene, val area: String, val lat: Double, val lon: Double)

internal fun cityCenters(lines: Sequence<String>): List<CityCenter> {
    val scenes = Scene.entries.filter { it.group == SceneGroup.Cities }.associateBy { it.folder }
    return lines.filterNot { it.isBlank() || it.startsWith('#') }.map { line ->
        val (id, area, lat, lon) = line.split(',')
        CityCenter(scenes.getValue(id), area, lat.toDouble(), lon.toDouble())
    }.toList()
}

// Compare the haversine directly. Do not suggest a distant city outside our coverage.
internal fun nearestScene(cities: List<CityCenter>, lat: Double, lon: Double): Scene? {
    fun square(x: Double) = x * x
    val latitude = Math.toRadians(lat)
    var best = square(sin(100.0 / (2 * 6371.0)))
    var result: Scene? = null
    for (city in cities) {
        val other = Math.toRadians(city.lat)
        val distance = square(sin((other - latitude) / 2)) +
            cos(latitude) * cos(other) * square(sin(Math.toRadians(city.lon - lon) / 2))
        if (distance < best) {
            best = distance
            result = city.scene
        }
    }
    return result
}

// Only called from the open index. No geocoding, stored coordinates or background updates.
internal suspend fun Context.nearbyScene(cities: List<CityCenter>): Scene? {
    if (checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) != PackageManager.PERMISSION_GRANTED)
        return null
    val manager = getSystemService(LocationManager::class.java) ?: return null
    return withTimeoutOrNull(10_000) {
        suspendCancellableCoroutine { continuation ->
            val signal = CancellationSignal()
            continuation.invokeOnCancellation { signal.cancel() }
            try {
                if (!manager.isLocationEnabled || !manager.hasProvider(LocationManager.FUSED_PROVIDER)) {
                    continuation.resume(null)
                } else {
                    manager.getCurrentLocation(LocationManager.FUSED_PROVIDER, signal, mainExecutor) { location ->
                        continuation.resume(location?.let { nearestScene(cities, it.latitude, it.longitude) })
                    }
                }
            } catch (_: SecurityException) {
                // A one-time grant can be revoked between the check and the request.
                continuation.resume(null)
            } catch (_: IllegalArgumentException) {
                continuation.resume(null)
            }
        }
    }
}
