package io.github.simonhalvdansson.flux;

import android.content.Context;
import android.text.format.DateFormat;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

final class PriceWindowFormatter {
    private PriceWindowFormatter() {}

    static String range(Context context, Instant start, Instant end, ZoneId zone) {
        ZonedDateTime from = start.atZone(zone);
        ZonedDateTime to = end.atZone(zone);
        // During the autumn clock change even a range wholly within the repeated hour is ambiguous.
        boolean showZone = !from.getOffset().equals(to.getOffset())
                || zone.getRules().getValidOffsets(from.toLocalDateTime()).size() > 1
                || zone.getRules().getValidOffsets(to.toLocalDateTime()).size() > 1;
        DateTimeFormatter format = timeFormatter(context);
        String fromTime = format.format(from);
        String toTime = format.format(to);
        if (showZone) {
            fromTime += " " + zoneLabel(context, from);
            toTime += " " + zoneLabel(context, to);
        }
        return context.getString(R.string.planner_time_range,
                fromTime.replace(' ', '\u00a0'), toTime.replace(' ', '\u00a0'));
    }

    static String day(Context context, Instant start, ZoneId zone, Instant now) {
        LocalDate today = now.atZone(zone).toLocalDate();
        LocalDate date = start.atZone(zone).toLocalDate();
        if (date.equals(today)) return context.getString(R.string.average_today_label);
        if (date.equals(today.plusDays(1))) return context.getString(R.string.average_tomorrow_label);
        return date.format(DateTimeFormatter.ofPattern("EEE, MMM d", locale(context)));
    }

    static String days(Context context, Instant start, Instant end, ZoneId zone, Instant now) {
        String day = day(context, start, zone, now);
        if (!start.atZone(zone).toLocalDate().equals(end.atZone(zone).toLocalDate())) {
            day = context.getString(R.string.planner_day_span, day, day(context, end, zone, now));
        }
        return day;
    }

    static String horizon(Context context, Instant end, ZoneId zone) {
        ZonedDateTime time = end.atZone(zone);
        return context.getString(R.string.planner_through, time.format(DateTimeFormatter.ofPattern("EEE",
                locale(context))), time.format(timeFormatter(context)));
    }

    private static String zoneLabel(Context context, ZonedDateTime time) {
        String name = time.format(DateTimeFormatter.ofPattern("z", locale(context)));
        if (name.startsWith("GMT+") || name.startsWith("GMT-")) {
            // CLDR may omit European abbreviations in a user's locale (notably US English).
            name = time.format(DateTimeFormatter.ofPattern("z", Locale.UK));
        }
        if (name.startsWith("GMT+") || name.startsWith("GMT-")) {
            int seconds = time.getOffset().getTotalSeconds();
            int hours = Math.abs(seconds) / 3600;
            int minutes = Math.abs(seconds) / 60 % 60;
            return "UTC" + (seconds < 0 ? "−" : "+") + hours
                    + (minutes == 0 ? "" : String.format(Locale.ROOT, ":%02d", minutes));
        }
        return name;
    }

    private static DateTimeFormatter timeFormatter(Context context) {
        Locale locale = locale(context);
        String pattern = DateFormat.getBestDateTimePattern(locale,
                DateFormat.is24HourFormat(context) ? "Hm" : "hm");
        return DateTimeFormatter.ofPattern(pattern, locale);
    }

    private static Locale locale(Context context) {
        return context.getResources().getConfiguration().getLocales().get(0);
    }
}
