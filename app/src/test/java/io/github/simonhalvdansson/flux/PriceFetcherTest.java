package io.github.simonhalvdansson.flux;

import org.junit.Test;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.TimeZone;

import static org.junit.Assert.assertEquals;

public class PriceFetcherTest {
    @Test
    public void preservesPeakPricesInTheirDeclaredUnit() {
        assertEquals(1.40, PriceFetcher.resolveEuroPricePerKwh(1.40, 1400.0), 0.0);
        assertEquals(1.40, PriceFetcher.resolveEuroPricePerKwh(1.40, Double.NaN), 0.0);
    }

    @Test
    public void convertsMissingOrDuplicatedMwhValuesOnce() {
        assertEquals(0.053, PriceFetcher.resolveEuroPricePerKwh(53.0, 53.0), 0.0);
        assertEquals(-0.09, PriceFetcher.resolveEuroPricePerKwh(Double.NaN, -90.0), 0.0);
    }

    @Test
    public void bucketsStayOnMarketHoursWhenDeviceUsesAQuarterHourOffset() {
        PriceFetcher.PriceEntry interval = new PriceFetcher.PriceEntry();
        interval.startTime = OffsetDateTime.parse("2026-10-25T02:15:00+02:00");
        interval.endTime = interval.startTime.plusMinutes(15);
        TimeZone original = TimeZone.getDefault();
        try {
            TimeZone.setDefault(TimeZone.getTimeZone("Asia/Kathmandu"));
            List<PriceFetcher.PriceEntry> hourly = PriceFetcher.aggregateToHourly(List.of(interval));
            assertEquals(OffsetDateTime.parse("2026-10-25T02:00:00+02:00"), hourly.get(0).startTime);
        } finally {
            TimeZone.setDefault(original);
        }
    }
}
