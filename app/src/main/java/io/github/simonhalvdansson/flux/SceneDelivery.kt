package io.github.simonhalvdansson.flux

import io.github.simonhalvdansson.diorama.*
import android.icu.text.ListFormatter
import android.text.format.Formatter
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.LocalContentColor
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.TransformOrigin
import kotlin.math.roundToInt
import androidx.compose.animation.core.spring
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ripple
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.util.lerp
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.LineBreak
import androidx.compose.ui.unit.dp
import io.github.simonhalvdansson.diorama.AppearancePreferences.Scene

private val bright = Color(0xffd5f6ff)
private val onBright = Color(0xff12344a)

/** The part of the gallery's action row that fetches a city, with the size or the progress in place of a second label. */
@Composable
private fun DownloadLabel(delivery: Delivery, short: Boolean) {
    val context = LocalContext.current
    Row(
        Modifier.height(52.dp).padding(horizontal = 22.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(9.dp),
    ) {
        if (delivery is Delivery.Coming) {
            Spacer(Modifier.size(20.dp))
            Ink("${(delivery.share * 100).toInt()} %", 16, 710, lines = 1)
        } else {
            Spacer(Modifier.size(20.dp))
            Ink(
                if (delivery.bytes > 0 && !short)
                    stringResource(R.string.scene_download_size, Formatter.formatShortFileSize(context, delivery.bytes))
                else stringResource(R.string.scene_download),
                16, 710, lines = 1,
            )
        }
    }
}

@Composable
private fun ProgressRing(share: Float) {
    val sweep by animateFloatAsState(360f * share, tween(240), label = "Download")
    Spacer(Modifier.size(20.dp).drawBehind {
        val line = 3.dp.toPx()
        val area = Size(size.width - line, size.height - line)
        val corner = Offset(line / 2, line / 2)
        drawArc(Color.White.copy(.3f), 0f, 360f, false, corner, area, style = Stroke(line))
        // A dot at the top shows that the download has begun before the first bytes arrive.
        drawArc(Color.White, -90f, sweep.coerceAtLeast(8f), false, corner, area, style = Stroke(line, cap = StrokeCap.Round))
    })
}

/** A single piece of glass, always anchored to the bottom action row. Measure
 * the text at its final width so wrapping never changes during the morph.
 * The tray icon travels from the button baseline to the heading. */
@Composable
private fun DeliverySurface(
    modifier: Modifier,
    face: Delivery,
    reveal: Float,
    compactWidth: Dp,
    short: Boolean,
    expanded: Boolean,
    open: () -> Unit,
    body: @Composable () -> Unit,
) {
    val removal = face == Delivery.Here
    val closed = !expanded && reveal == 0f
    val interactions = remember { MutableInteractionSource() }
    val pressed by interactions.collectIsPressedAsState()
    val press by animateFloatAsState(if (pressed && closed) 1f else 0f, spring(.76f, 650f), label = "Download press")
    val radius = (26 + 4 * reveal - 7 * press).dp
    val tint = Color(0xff0d172b).copy(alpha = (.608f + .24f * reveal))
    val touch = when {
        closed -> Modifier.testTag("download-scene").clickable(
            interactions, ripple(), role = Role.Button, onClick = open)
        expanded -> Modifier.testTag("scene-delivery").tapBarrier()
        else -> Modifier.tapBarrier().clearAndSetSemantics {}
    }
    val caption = (1f - reveal * 3.6f).coerceIn(0f, 1f)
    val content = ((reveal - .38f) / .56f).coerceIn(0f, 1f)
    val icon = when (face) {
        Delivery.Here -> R.drawable.ic_delete
        else -> R.drawable.ic_download
    }
    Box(modifier.graphicsLayer {
        scaleX = 1f - .045f * press
        scaleY = scaleX
        if (removal) alpha = (reveal * 2.8f).coerceAtMost(1f)
    }) {
        GlassPane(LocalScene.current, tint, Modifier.matchParentSize(), radius,
            (6 + 20 * reveal).dp, press, expansion = reveal)
        CompositionLocalProvider(LocalContentColor provides Color.White) {
            Layout(modifier = Modifier.clip(RoundedCornerShape(radius)).then(touch), content = {
                Box(Modifier.graphicsLayer { alpha = caption }
                    .then(if (closed) Modifier else Modifier.clearAndSetSemantics {})) {
                    if (removal) Spacer(Modifier.size(52.dp)) else DownloadLabel(face, short)
                }
                Box { if (!closed) body() }
                Box(Modifier.size(20.dp).graphicsLayer {
                    scaleX = 1f + .15f * reveal
                    scaleY = scaleX
                    rotationZ = -12f * 4f * reveal * (1f - reveal)
                }) {
                    if (face is Delivery.Coming) ProgressRing(face.share) else Glyph(icon, size = 20)
                }
            }) { children, constraints ->
                val loose = constraints.copy(minWidth = 0, minHeight = 0)
                val button = children[0].measure(loose.copy(maxWidth = minOf(loose.maxWidth, compactWidth.roundToPx())))
                val panel = children[1].measure(loose.copy(minWidth = loose.maxWidth))
                val badge = children[2].measure(loose)
                val width = lerp(button.width, panel.width, reveal)
                val height = lerp(button.height, panel.height, reveal)
                // Fit the complete action row inside the growing lens. Reserve the
                // icon's space even before the question becomes fully opaque.
                val fit = minOf(width.toFloat() / panel.width.coerceAtLeast(1),
                    height.toFloat() / panel.height.coerceAtLeast(1), 1f)
                val inset = (width - panel.width * fit) / 2
                val handoff = (reveal / .5f).coerceAtMost(1f)
                val left = lerp(if (removal) 16.dp.toPx() else 22.dp.toPx(),
                    inset + 30.dp.toPx() * fit - badge.width / 2f, handoff)
                val top = lerp((button.height - badge.height) / 2f,
                    32.dp.toPx() * fit - badge.height / 2f, handoff)
                layout(width, height) {
                    if (caption > 0f) button.placeRelative(0, 0)
                    if (content > 0f) panel.placeWithLayer(inset.roundToInt(), 0) {
                        transformOrigin = TransformOrigin(0f, 0f)
                        scaleX = fit
                        scaleY = fit
                        alpha = content
                    }
                    badge.placeRelative(left.roundToInt(), top.roundToInt())
                }
            }
        }
    }
}

/** What the panel was opened for. A download that ends while nobody looks must not turn into an offer to remove it. */
internal enum class Errand { Download, Removal }

/**
 * Everything about one download: size and companions before it starts, progress and cancel while it runs, the reason
 * when it fails, and removal once it is on the phone. Without an [errand] the panel leaves. [reveal] drives the surface
 * and its content together.
 */
@Composable
internal fun DeliveryPanel(
    scene: Scene,
    store: SceneStore,
    errand: Errand?,
    reveal: Float,
    allow: () -> Unit,
    close: () -> Unit,
    compactWidth: Dp,
    short: Boolean,
    open: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val now = store.delivery(scene)
    // The download has arrived, or the pack is gone already.
    val finished = errand != null && (errand == Errand.Download) == (now == Delivery.Here)
    // Hold the last face while the panel leaves. After a rotation there may be none, so show the last step.
    val held = remember(scene) {
        arrayOf(if (!finished) now else if (now == Delivery.Here) Delivery.Coming(1, 1) else Delivery.Here)
    }
    if (!finished && (errand != null || reveal == 0f)) held[0] = now
    val face = held[0]
    LaunchedEffect(finished) { if (finished) close() }
    val freed by produceState(0L, scene, face == Delivery.Here) {
        if (face == Delivery.Here) value = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) { store.size(scene) }
    }
    val name = stringResource(scene.title)
    val others = store.companions(scene).map { stringResource(it.title) }
    val locale = LocalConfiguration.current.locales[0]
    val list = remember(others, locale) { ListFormatter.getInstance(locale).format(others) }
    fun size(bytes: Long) = Formatter.formatShortFileSize(context, bytes)

    DeliverySurface(modifier, face, reveal, compactWidth, short, errand != null, open) {
        // At the largest font sizes the text is taller than a small phone in landscape.
        Column(
            Modifier.verticalScroll(rememberScrollState()).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Ink(
                stringResource(
                    when (face) {
                        is Delivery.Coming -> R.string.scene_downloading
                        Delivery.Here -> R.string.scene_remove_title
                        else -> R.string.scene_download_title
                    }, name,
                ), 19, 730, Modifier.padding(start = 30.dp).semantics { heading() },
            )
            AnimatedContent(
                face,
                contentKey = { it::class to (it as? Delivery.Offered)?.problem },
                transitionSpec = {
                    fadeIn(tween(170, 60)) togetherWith fadeOut(tween(90)) using SizeTransform(clip = false)
                },
                label = "Download",
            ) { state ->
                Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    when (state) {
                        is Delivery.Offered -> {
                            val with = pluralStringResource(R.plurals.scene_download_with, others.size, list)
                            val problem = state.problem
                            Detail(
                                if (problem != null) stringResource(deliveryProblem(problem))
                                else if (state.bytes == 0L) stringResource(R.string.scene_download_asking)
                                else if (store.direct) stringResource(R.string.scene_download_direct, size(state.bytes))
                                else stringResource(R.string.scene_download_detail, size(state.bytes)) +
                                    if (others.isEmpty()) "" else " $with"
                            )
                            Answers(
                                R.string.scene_not_now, close,
                                if (state.problem != null) R.string.scene_download_retry else R.string.scene_download,
                                // Never start a download whose size the user hasn't seen.
                                enabled = state.bytes > 0 || state.problem != null,
                            ) { if (state.bytes > 0) store.fetch(scene) else store.ask(scene) }
                        }
                        is Delivery.Coming -> {
                            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                                Detail(
                                    if (state.held) stringResource(R.string.scene_download_held)
                                    else if (state.bytes > 0 && state.done >= state.bytes)
                                        stringResource(R.string.scene_download_unpacking)
                                    else if (state.bytes == 0L) stringResource(R.string.scene_download_asking)
                                    else stringResource(R.string.scene_download_progress, size(state.done), size(state.bytes)),
                                    // A screen reader would read out every step. It finds them at the bar.
                                    aloud = state.held,
                                )
                                ProgressBar(state.share)
                            }
                            Answers(
                                R.string.scene_download_cancel, { store.cancel(scene) },
                                if (state.held) R.string.scene_download_anyway else R.string.scene_download_hide,
                            ) { if (state.held) allow() else close() }
                        }
                        Delivery.Here -> {
                            val with = pluralStringResource(R.plurals.scene_remove_with, others.size, list)
                            Detail(
                                stringResource(R.string.scene_remove_detail, size(freed)) +
                                    if (others.isEmpty()) "" else " $with"
                            )
                            Answers(R.string.scene_keep, close, R.string.scene_remove_confirm) {
                                close()
                                store.remove(scene)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun Detail(text: String, aloud: Boolean = true) =
    Ink(
        text, 15, 560, if (aloud) Modifier.semantics { liveRegion = LiveRegionMode.Polite } else Modifier,
        Color(0xffe0ecff), breaks = LineBreak.Paragraph,
    )

@Composable
private fun ProgressBar(share: Float) {
    val filled by animateFloatAsState(share, tween(240), label = "Download")
    Spacer(
        Modifier.fillMaxWidth().height(6.dp)
            .semantics { progressBarRangeInfo = ProgressBarRangeInfo(share, 0f..1f) }
            .drawBehind {
                val round = CornerRadius(size.height / 2)
                drawRoundRect(Color.White.copy(.22f), cornerRadius = round)
                drawRoundRect(bright, size = Size((size.width * filled).coerceAtLeast(size.height), size.height), cornerRadius = round)
            }
    )
}

@Composable
private fun Answers(no: Int, dismiss: () -> Unit, yes: Int, enabled: Boolean = true, accept: () -> Unit) {
    // The two labels wrap onto separate lines at large font sizes.
    FlowRow(
        Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.End),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Box(
            Modifier.heightIn(min = 48.dp).clip(CircleShape).clickable(role = Role.Button, onClick = dismiss)
                .padding(horizontal = 16.dp),
            contentAlignment = Alignment.Center,
        ) { Ink(stringResource(no), 15, 690, lines = 1) }
        Box(
            Modifier.heightIn(min = 48.dp).alpha(if (enabled) 1f else .45f).clip(CircleShape).background(bright)
                .clickable(enabled = enabled, role = Role.Button, onClick = accept).testTag("accept-delivery")
                .padding(horizontal = 20.dp),
            contentAlignment = Alignment.Center,
        ) { Ink(stringResource(yes), 15, 710, lines = 1, color = onBright) }
    }
}
