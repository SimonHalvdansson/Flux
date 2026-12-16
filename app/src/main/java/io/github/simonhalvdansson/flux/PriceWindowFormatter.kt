package io.github.simonhalvdansson.flux

import android.content.Context
import android.text.format.DateFormat
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.ZonedDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale

object PriceWindowFormatter {

    @JvmStatic
    fun range(context: Context, start: Instant, end: Instant, zone: ZoneId): String {
        val from: ZonedDateTime = start.atZone(zone)
        val to: ZonedDateTime = end.atZone(zone)
        // During the autumn clock change even a range wholly within the repeated hour is ambiguous.
        val showZone: Boolean =
            !from.getOffset().equals(to.getOffset()) ||
                zone.getRules().getValidOffsets(from.toLocalDateTime()).size > 1 ||
                zone.getRules().getValidOffsets(to.toLocalDateTime()).size > 1
        val format: DateTimeFormatter = timeFormatter(context)
        var fromTime: String = format.format(from)
        var toTime: String = format.format(to)
        if (showZone) {
            fromTime += " " + zoneLabel(context, from)
            toTime += " " + zoneLabel(context, to)
        }
        return context.getString(
            R.string.planner_time_range,
            fromTime.replace(' ', '\u00a0'),
            toTime.replace(' ', '\u00a0'),
        )
    }

    @JvmStatic
    fun day(context: Context, start: Instant, zone: ZoneId, now: Instant): String {
        val today: LocalDate = now.atZone(zone).toLocalDate()
        val date: LocalDate = start.atZone(zone).toLocalDate()
        if (date.equals(today)) return context.getString(R.string.average_today_label)
        if (date.equals(today.plusDays(1)))
            return context.getString(R.string.average_tomorrow_label)
        return date.format(DateTimeFormatter.ofPattern("EEE, MMM d", locale(context)))
    }

    @JvmStatic
    fun days(context: Context, start: Instant, end: Instant, zone: ZoneId, now: Instant): String {
        var day: String = day(context, start, zone, now)
        if (!start.atZone(zone).toLocalDate().equals(end.atZone(zone).toLocalDate())) {
            day = context.getString(R.string.planner_day_span, day, day(context, end, zone, now))
        }
        return day
    }

    @JvmStatic
    fun horizon(context: Context, end: Instant, zone: ZoneId): String =
        horizon(context, end, zone, Instant.now())

    internal fun horizon(context: Context, end: Instant, zone: ZoneId, now: Instant): String {
        val time = end.atZone(zone)
        if (time.toLocalTime() == java.time.LocalTime.MIDNIGHT) {
            val lastDay = time.toLocalDate().minusDays(1)
            val today = now.atZone(zone).toLocalDate()
            return when (lastDay) {
                today -> context.getString(R.string.planner_midnight_tonight)
                today.plusDays(1) -> context.getString(R.string.planner_midnight_tomorrow)
                else -> context.getString(
                    R.string.planner_end_day,
                    lastDay.format(DateTimeFormatter.ofPattern("EEEE", locale(context))),
                )
            }
        }
        return context.getString(
            R.string.planner_through,
            time.format(
                DateTimeFormatter.ofPattern(
                    "EEE",
                    locale(context),
                )
            ),
            time.format(timeFormatter(context)),
        )
    }

    private fun zoneLabel(context: Context, time: ZonedDateTime): String {
        var name: String = time.format(DateTimeFormatter.ofPattern("z", locale(context)))
        if (name.startsWith("GMT+") || name.startsWith("GMT-")) {
            // CLDR may omit European abbreviations in a user's locale (notably US English).
            name = time.format(DateTimeFormatter.ofPattern("z", Locale.UK))
        }
        if (name.startsWith("GMT+") || name.startsWith("GMT-")) {
            val seconds: Int = time.getOffset().getTotalSeconds()
            val hours: Int = Math.abs(seconds) / 3600
            val minutes: Int = Math.abs(seconds) / 60 % 60
            return "UTC" +
                ((if (seconds < 0) "−" else "+")) +
                hours +
                ((if (minutes == 0) "" else String.format(Locale.ROOT, ":%02d", minutes)))
        }
        return name
    }

    private fun timeFormatter(context: Context): DateTimeFormatter {
        val locale: Locale = locale(context)
        val pattern: String =
            DateFormat.getBestDateTimePattern(
                locale,
                (if (DateFormat.is24HourFormat(context)) "Hm" else "hm"),
            )
        return DateTimeFormatter.ofPattern(pattern, locale)
    }

    private fun locale(context: Context): Locale {
        return context.getResources().getConfiguration().getLocales().get(0)
    }
}
