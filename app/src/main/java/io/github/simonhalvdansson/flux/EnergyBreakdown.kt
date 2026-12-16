package io.github.simonhalvdansson.flux

import android.content.Context
import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.LocalContentColor
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.repeatOnLifecycle
import io.github.simonhalvdansson.flux.GenerationMix.Source
import java.io.IOException
import java.time.Instant
import java.time.format.DateTimeFormatter
import kotlin.math.roundToInt
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.json.JSONException
import org.json.JSONObject

internal object EnergyBreakdown {
    private data class Bill(
        val parts: PriceDisplayUtils.Components,
        val country: String,
        val unit: String,
        val area: String,
    )

    @Composable
    fun Summary(entry: PriceFetcher.PriceEntry, country: String, unit: String, area: String) {
        val bill = Bill(entry.components ?: return, country, unit, area)
        val owner = androidx.lifecycle.compose.LocalLifecycleOwner.current
        val context = LocalContext.current
        val mix by key(area) { rememberGeneration(owner, context, area) }
        val numbers =
            java.text.NumberFormat.getNumberInstance(RegionConfig.getNumberLocale(country)).apply {
                isGroupingUsed = false
                minimumFractionDigits = 0
                maximumFractionDigits = 5
            }
        fun format(price: Double) =
            numbers.format(price).let { if (it == numbers.format(-0.0)) numbers.format(0) else it }
        Column(Modifier.fillMaxWidth().animateContentSize().padding(16.dp)) {
            Charges(bill)
            Divider()
            if (mix != null) {
                Production(bill, requireNotNull(mix))
                Divider()
            }
            @Composable
            fun detail(label: Int, value: String) {
                FlowRow(
                    Modifier.fillMaxWidth().padding(vertical = 3.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Label(stringResource(label))
                    Label(value, bold = true)
                }
            }
            val local = entry.pricePerKwh * RegionConfig.getPriceDisplayMultiplier(country)
            detail(
                R.string.current_price_exact,
                stringResource(R.string.current_price_details_value_exact, format(local), unit),
            )
            if (entry.pricePerKwhEur.isFinite()) {
                detail(
                    R.string.current_price_euros,
                    stringResource(
                        R.string.current_price_details_value_original,
                        format(entry.pricePerKwhEur),
                    ),
                )
            }
        }
    }

    @Composable
    private fun rememberGeneration(
        owner: androidx.lifecycle.LifecycleOwner,
        context: Context,
        area: String,
    ) =
        produceState<GenerationMix?>(null, owner, area) {
            owner.lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
                val cache = context.getSharedPreferences("generation", Context.MODE_PRIVATE)
                suspend fun read() =
                    withContext(Dispatchers.IO) {
                        GenerationMix.read(cache.getString("json", "") ?: "", area, Instant.now())
                    }
                while (true) {
                    value = read()
                    val age = System.currentTimeMillis() - cache.getLong("fetched", 0L)
                    if (age !in 0L until REFRESH_MS) {
                        withContext(Dispatchers.IO) {
                            refreshGeneration(cache, System.currentTimeMillis())
                        }
                        value = read()
                    }
                    delay(if (age in 0L until REFRESH_MS) REFRESH_MS - age else REFRESH_MS)
                }
            }
        }

    @Composable
    private fun Charges(bill: Bill) {
        val p = bill.parts
        val costs =
            listOf(
                Part(
                    if (p.supported) R.string.cost_supported else R.string.cost_power,
                    Color(0xff81decb),
                    p.power,
                ),
                Part(R.string.cost_grid, Color(0xffb0b3ff), p.grid),
                Part(R.string.cost_vat, Color(0xffffc58d), p.vat),
            )
        Heading(stringResource(R.string.cost_title), bill.unit)
        // A conventional percent bar would misrepresent negative spot prices.
        val proportional = costs.all { it.value >= 0 } && p.total() > 0
        if (proportional) Stripe(costs, separated = true)
        Layout(
            modifier = Modifier.fillMaxWidth().padding(top = 8.dp),
            content = {
                for (cost in costs) {
                    Column {
                        Key(cost)
                        Label(PriceDisplayUtils.formatPrice(cost.value, bill.country), 18, true)
                    }
                }
            },
        ) { children, bounds ->
            val gap = 8.dp.roundToPx()
            val width = bounds.maxWidth
            val available = (width - gap * (children.size - 1)).coerceAtLeast(0)
            val natural = children.map { it.maxIntrinsicWidth(bounds.maxHeight) }
            val limit = if (natural.sum() <= available) available else available / children.size
            val labels = children.map { it.measure(bounds.copy(minWidth = 0, maxWidth = limit)) }
            // Anchor each key at its stripe start, reserving room for every subsequent label.
            layout(width, labels.maxOf { it.height }) {
                var left = 0
                var remaining = labels.sumOf { it.width + gap } - gap
                var fraction = 0.0
                labels.forEachIndexed { i, label ->
                    val ideal = if (proportional) (fraction * width).roundToInt() else i * (width + gap) / labels.size
                    val x = ideal.coerceIn(left, (width - remaining).coerceAtLeast(left))
                    label.placeRelative(x, 0)
                    remaining -= label.width + gap
                    left = x + label.width + gap
                    if (proportional) fraction += costs[i].value / p.total()
                }
            }
        }
    }

    @Composable
    private fun Production(bill: Bill, mix: GenerationMix) {
        val zone = RegionConfig.getZoneId(bill.country)
        val time = run {
            val date = mix.start.atZone(zone)
            val prefix =
                if (date.toLocalDate() == Instant.now().atZone(zone).toLocalDate()) ""
                else date.format(DateTimeFormatter.ofPattern("d MMM "))
            prefix +
                PriceWindowFormatter.range(
                    LocalContext.current,
                    mix.start,
                    mix.start.plusSeconds(3600),
                    zone,
                )
        }
        Heading(stringResource(R.string.generation_title), time)
        val parts =
            mix.shares.map { (type, share) ->
                when (type) {
                    Source.HYDRO -> Part(R.string.mix_hydro, Color(0xff84c5ff), share)
                    Source.WIND -> Part(R.string.mix_wind, Color(0xff83ebca), share)
                    Source.SOLAR -> Part(R.string.mix_solar, Color(0xffffd078), share)
                    Source.NUCLEAR -> Part(R.string.mix_nuclear, Color(0xffc4afff), share)
                    Source.FOSSIL -> Part(R.string.mix_fossil, Color(0xffffa996), share)
                    Source.BIOMASS -> Part(R.string.mix_biomass, Color(0xffc0e284), share)
                    Source.OTHER -> Part(R.string.mix_other, Color(0xffc5c8d9), share)
                }
            }
        Stripe(parts)
        FlowRow(
            Modifier.padding(top = 7.dp),
            horizontalArrangement = Arrangement.spacedBy(13.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            for (part in parts) {
                val pct =
                    when {
                        part.value < .01 -> "<1%"
                        part.value > .99 && parts.size > 1 -> ">99%"
                        else -> "${(part.value * 100).roundToInt()}%"
                    }
                Key(part, pct)
            }
        }
    }
}

private const val REFRESH_MS = 15 * 60_000L

private fun refreshGeneration(cache: android.content.SharedPreferences, now: Long) {
    try {
        val json = PriceFetcher.fetchGeneration()
        val feed = JSONObject(json)
        if (feed.optInt("version") == 1 && feed.optJSONObject("areas") != null) {
            cache.edit().putString("json", json).putLong("fetched", now).apply()
        }
    } catch (_: IOException) {
        // Offline. The reader checks the cached observation's age independently.
    } catch (_: JSONException) {
        // Keep the last valid document when a mirror response is incomplete.
    }
}

private data class Part(val label: Int, val color: Color, val value: Double)

@Composable
private fun Label(text: String, size: Int = 13, bold: Boolean = false) {
    Ink(
        text,
        size,
        if (bold) 720 else 590,
        color = LocalContentColor.current.copy(alpha = if (bold) 1f else .86f),
    )
}

@Composable
private fun Divider() {
    Spacer(
        Modifier.fillMaxWidth()
            .padding(top = 9.dp, bottom = 7.dp)
            .height(1.dp)
            .background(LocalContentColor.current.copy(.19f))
    )
}

@Composable
private fun Heading(text: String, detail: String) {
    FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Box(Modifier.padding(end = 8.dp)) { Label(text, 16, true) }
        Label(detail)
    }
}

@Composable
private fun Key(part: Part, suffix: String = "") {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(5.dp),
    ) {
        Spacer(Modifier.size(7.dp).background(part.color, CircleShape))
        Label(stringResource(part.label))
        if (suffix.isNotEmpty()) Label(suffix, bold = true)
    }
}

@Composable
private fun Stripe(parts: List<Part>, separated: Boolean = false) {
    val total = parts.sumOf { it.value }
    Canvas(Modifier.fillMaxWidth().padding(top = 8.dp).height(7.dp).clip(CircleShape)) {
        val gap = if (separated) 2.dp.toPx() else 0f
        val available = (size.width - gap * (parts.count { it.value > 0 } - 1)).coerceAtLeast(0f)
        var x = 0f
        for (part in parts) {
            if (part.value <= 0) continue
            val width = available * (part.value / total).toFloat()
            val radius = minOf(gap, width * .5f)
            drawRoundRect(part.color, Offset(x, 0f), Size(width, size.height), CornerRadius(radius))
            x += width + gap
        }
    }
}
