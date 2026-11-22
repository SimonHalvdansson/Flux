package io.github.simonhalvdansson.flux;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

import java.util.List;

public class AtlasMarketTest {
    private final AtlasMarket market = new AtlasMarket(List.of(
            List.of(new AtlasMarket.Rate(0, 900, -15), new AtlasMarket.Rate(1800, 2700, 21)),
            List.of(new AtlasMarket.Rate(0, 3600, 45)),
            List.of()));

    @Test public void comparesSimultaneousPricesAcrossIntervalLengths() {
        AtlasMarket.Quote quote = market.at(899);
        assertEquals(2, quote.published);
        assertEquals(15, quote.mean, 0.00001);
        assertArrayEquals(new double[]{-15, 45, Double.NaN}, quote.zones, 0.00001);
        assertEquals(33, market.at(1800).mean, 0.00001);
    }

    @Test public void excludesMissingZonesAtEndBoundaryAndInGaps() {
        AtlasMarket.Quote quote = market.at(900);
        assertEquals(1, quote.published);
        assertEquals(45, quote.mean, 0.00001);
        assertTrue(Double.isNaN(quote.zones[0]));
    }

    @Test public void doesNotExtrapolateOutsidePublishedIntervals() {
        assertEquals(0L, market.first);
        assertEquals(3600L, market.end);
        assertEquals(0, market.at(-1).published);
        assertTrue(Double.isNaN(market.at(3600).mean));
    }
}
