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
internal fun DownloadLabel(delivery: Delivery, short: Boolean) {
    val context = LocalContext.current
    Row(
        Modifier.height(52.dp).padding(horizontal = 22.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(9.dp),
    ) {
        if (delivery is Delivery.Coming) {
            ProgressRing(delivery.share)
            Ink("${(delivery.share * 100).toInt()} %", 16, 710, lines = 1)
        } else {
            Glyph(R.drawable.ic_download, size = 20)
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
    if (errand != null && !finished) held[0] = now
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

    Box(
        modifier.graphicsLayer {
            // Grow out of the button below and return to it.
            transformOrigin = TransformOrigin(.5f, 1f)
            alpha = (1.6f * reveal).coerceAtMost(1f)
            scaleX = .86f + .14f * reveal
            scaleY = scaleX
            translationY = (1f - reveal) * 34.dp.toPx()
        }.testTag("scene-delivery")
    ) {
        GlassPane(LocalScene.current, Color(0xd80d172b), Modifier.matchParentSize().tapBarrier(), 30.dp, 26.dp)
        CompositionLocalProvider(LocalContentColor provides Color.White) {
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
                    ), 19, 730, Modifier.semantics { heading() },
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
