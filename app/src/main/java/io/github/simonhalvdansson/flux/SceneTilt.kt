package io.github.simonhalvdansson.flux

import android.animation.ValueAnimator
import android.app.Activity
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.view.Surface
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.geometry.Offset
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.flow.collectLatest
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.exp
import kotlin.math.hypot

/** Use gravity relative to the user's resting grip. No absolute heading or location. */
internal class SceneTilt {
    var offset by mutableStateOf(Offset.Zero)
        private set
    var motionEnabled by mutableStateOf(ValueAnimator.areAnimatorsEnabled())
        private set

    suspend fun observe(activity: Activity) {
        // One listener for the sensor, renderer and sky. This runs only while
        // resumed, including on devices without a gravity sensor.
        val changes = ValueAnimator.DurationScaleChangeListener { motionEnabled = it > 0f }
        ValueAnimator.registerDurationScaleChangeListener(changes)
        try {
            motionEnabled = ValueAnimator.areAnimatorsEnabled()
            snapshotFlow { motionEnabled }.collectLatest { if (it) trackGravity(activity) }
        } finally {
            ValueAnimator.unregisterDurationScaleChangeListener(changes)
        }
    }

    private suspend fun trackGravity(activity: Activity) {
        val manager = activity.getSystemService(SensorManager::class.java) ?: return
        val sensor = manager.getDefaultSensor(Sensor.TYPE_GRAVITY)
            ?: manager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER) ?: return
        val listener = object : SensorEventListener {
            var base: Offset? = null
            var last = 0L
            var filtered = Offset.Zero
            override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit
            override fun onSensorChanged(event: SensorEvent) {
                val (x, y, z) = event.values
                if (abs(hypot(hypot(x,y),z) - SensorManager.GRAVITY_EARTH) > 1.65f) return
                val g = when (activity.display?.rotation) {
                    Surface.ROTATION_90 -> Offset(-y,x)
                    Surface.ROTATION_180 -> Offset(-x,-y)
                    Surface.ROTATION_270 -> Offset(y,-x)
                    else -> Offset(x,y)
                }
                val angles = Offset(atan2(g.x,hypot(g.y,z)), atan2(g.y,z))
                val center = base ?: angles.also { base = it }
                val dx = ((angles.x - center.x) * 3.25f).coerceIn(-1f,1f)
                val dy = ((angles.y - center.y) * 3.25f).coerceIn(-1f,1f)
                val dt = (event.timestamp - last).coerceIn(0L,80_000_000L) * 1e-9f
                last = event.timestamp
                filtered += (Offset(dx,dy) - filtered) * (1f - exp(-dt * 8f))
                if ((filtered - offset).getDistanceSquared() > .000025f) offset = filtered
            }
        }
        if (!manager.registerListener(listener, sensor, 16_667)) return
        try {
            awaitCancellation()
        } finally {
            manager.unregisterListener(listener)
            offset = Offset.Zero
        }
    }
}
