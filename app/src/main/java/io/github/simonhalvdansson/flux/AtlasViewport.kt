@file:JvmName("AtlasViewport")

package io.github.simonhalvdansson.flux

import android.graphics.Rect
import androidx.compose.foundation.Image
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.onPlaced
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.platform.ComposeView
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import dev.chrisbanes.haze.HazeInput
import dev.chrisbanes.haze.HazeState
import dev.chrisbanes.haze.blur.HazeBlurStyle
import dev.chrisbanes.haze.blur.HazeColorEffect
import dev.chrisbanes.haze.blur.hazeBlur
import dev.chrisbanes.haze.hazeSource
import dev.chrisbanes.haze.rememberHazeState
import kotlin.math.roundToInt

/** Keep the map renderer and its gesture detectors together beneath the floating controls. */
fun bind(host: ComposeView): MarketGlobeView {
    val globe = MarketGlobeView(host.context).apply { id = R.id.atlas_globe }
    val center = Rect()
    val zoom = Rect()
    globe.avoidLabelOverlap(center, zoom)
    host.setContent {
        val haze = rememberHazeState()
        Box(Modifier.fillMaxSize()) {
            AndroidView(factory = { globe }, modifier = Modifier.fillMaxSize().hazeSource(haze))
            MapButton(
                R.drawable.ic_atlas_center, R.string.atlas_recenter,
                Modifier.align(Alignment.BottomStart).padding(start = 12.dp, bottom = 8.dp)
                    .reserve(center).frosted(haze),
            ) { globe.showEurope(true) }
            Row(
                Modifier.align(Alignment.BottomEnd).padding(end = 12.dp, bottom = 8.dp)
                    .reserve(zoom).frosted(haze),
            ) {
                MapButton(R.drawable.ic_atlas_minus, R.string.atlas_zoom_out) { globe.zoomBy(1 / 1.3f) }
                MapButton(R.drawable.ic_atlas_plus, R.string.atlas_zoom_in) { globe.zoomBy(1.3f) }
            }
        }
    }
    return globe
}

private fun Modifier.reserve(bounds: Rect) = onPlaced {
    val position = it.positionInRoot()
    val left = position.x.roundToInt()
    val top = position.y.roundToInt()
    bounds.set(left, top, left + it.size.width, top + it.size.height)
}

@Composable
private fun Modifier.frosted(haze: HazeState): Modifier {
    val style = remember {
        HazeBlurStyle {
            backgroundColor(Color(0xff253861))
            blurRadius(12.dp)
            noiseFactor(0f)
            colorEffects(listOf(HazeColorEffect.tint(Color(0xa6192540))))
            fallbackColorEffect(HazeColorEffect.tint(Color(0xe22a354f)))
        }
    }
    return clip(CircleShape)
        .hazeBlur(input = HazeInput.Sources(haze), style = style)
        .border(1.dp, Color.White.copy(alpha = .2f), CircleShape)
}

@Composable
private fun MapButton(icon: Int, label: Int, modifier: Modifier = Modifier, onClick: () -> Unit) {
    Image(
        painterResource(icon), stringResource(label),
        modifier.size(48.dp).clickable(role = Role.Button, onClick = onClick).padding(13.dp),
    )
}
