package io.github.simonhalvdansson.flux

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.BiasAlignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.drawOutline
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.util.lerp
import dev.chrisbanes.haze.HazeInput
import dev.chrisbanes.haze.HazeState
import dev.chrisbanes.haze.glass.GlassOptics
import dev.chrisbanes.haze.glass.GlassStyle
import dev.chrisbanes.haze.glass.OpticalSizeValue
import dev.chrisbanes.haze.glass.RefractionProfile
import dev.chrisbanes.haze.glass.hazeGlass

// Keep the first dashboard frame independent of runtime shader compilation.
internal val LocalFirstFrame = compositionLocalOf { false }

/** One continuous optical surface. Keep the type, chart and touch targets outside it. */
@Composable
internal fun GlassPane(
    input: HazeState, tint: Color, modifier: Modifier, radius: Dp = 30.dp,
    blur: Dp = 13.dp, press: Float = 0f, smoothEdge: Boolean = false,
    wideRefraction: Boolean = false,
    expansion: Float? = null,
) {
    val shape = remember(radius) { RoundedCornerShape(radius) }
    if (LocalFirstFrame.current) {
        Spacer(modifier.background(tint.copy(alpha = .72f), shape))
        return
    }
    val source = remember(input) { HazeInput.Sources(input) }
    val pressed = rememberUpdatedState(press)
    val dark = tint.red < .5f
    // During the button-to-sheet morph even the edge optics follow the bounds.
    // The compact and full presets remain unchanged for stationary lenses.
    val amount = expansion ?: if (blur <= 6.dp) 0f else 1f
    val wide = wideRefraction || expansion != null
    val style = remember(tint, shape, blur, smoothEdge, wide, amount) {
        val diffusion = lerp(1.2f, blur.value * if (wide) .28f else .45f, amount).dp
        val lens = GlassOptics.clear.copy(
            blurRadius = OpticalSizeValue.Fixed(diffusion),
            refractionStrength = 1f,
            refractionDisplacement = lerp(32f, if (wide) 94f else 76f, amount).dp,
            refractionProfile = RefractionProfile.Edge(lerp(13f, if (wide) 38f else 26f, amount).dp),
            // A second, sharp sample of the backdrop can trace a dark band inside the header.
            refractionFoldStrength = if (smoothEdge) 0f else .54f * (expansion ?: 1f),
            refractionDetailIntensity = when {
                smoothEdge -> 0f
                expansion != null -> .26f * amount
                else -> lerp(.41f, .26f, amount)
            }
        )
        GlassStyle.regular.then {
            val pressure = pressed.value
            shape(shape)
            optics(lens)
            backgroundColor(tint.copy(alpha = 1f))
            fallbackColor(tint.copy(alpha = .93f))
            tint(tint.copy(alpha = tint.alpha * lerp(.57f, .96f, amount) + pressure*.09f))
            lightPosition(BiasAlignment(-.36f + pressure * .24f, -.84f))
            specularIntensity(lerp(.62f, .33f, amount) + .12f * pressure)
            specularExponent(16f)
            ambientResponse(.018f)
            edgeShadow(Color.Transparent)
            edgeOutline(Color.Transparent, 0.dp)
            rimHighlight(0f, 0.dp, 0f)
            edgeSoftness(lerp(1.5f, 1f, amount).dp)
            chromaticAberrationStrength(.065f)
            contrast(0f)
            chromaMultiplier(1.05f)
            whitePoint(if (dark) -.075f else .025f)
        }
    }
    Spacer(modifier.shadow(4.dp, shape, clip = false, ambientColor = Color(0x28202b45),
        spotColor = Color(0x45202b45))
        .drawWithCache {
            val outline = shape.createOutline(size, layoutDirection, this)
            // The reflected skylight moves on press only. It fades
            // inside the glass and never traces a stroke around the silhouette.
            val pressure = pressed.value
            val center = Offset(size.width * (.24f + .3f * pressure),
                size.height * -.22f)
            val radius = maxOf(size.width * .54f, size.height * .98f, 1f)
            val intensity = lerp(.23f, .085f, amount)
            val light = Brush.radialGradient(listOf(
                Color.White.copy(alpha = intensity + .08f * pressure),
                Color.White.copy(alpha = 0f)
            ), center, radius)
            onDrawWithContent {
                drawContent()
                drawOutline(outline, light)
            }
        }.hazeGlass(source, style, expandLayerBounds = true))
}

