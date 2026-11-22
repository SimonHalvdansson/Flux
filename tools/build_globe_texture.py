"""Build Flux's offline globe assets with Python, Pillow and NumPy.

Inputs from Natural Earth (public domain):
https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_admin_0_countries.geojson
https://naturalearth.s3.amazonaws.com/50m_raster/SR_50M.zip
https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_10m_populated_places_simple.geojson

Usage: python tools/build_globe_texture.py countries.geojson SR_50M.zip cities.geojson
The two 2048 × 1024 tiles pack a country ID, terrain shading and distance
to the closest border. The lower tile adds detail over Europe.
"""

import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


SIZE = (2048, 1024)
WORLD = (-180, -90, 180, 90)
EUROPE = (-28, 29, 47, 74)
DESTINATION = Path(__file__).resolve().parents[1] / "app/src/main/assets/globe"

# Nordic markets use the cities in RegionConfig. Italy uses a city within each GME zone:
# https://gme.mercatoelettrico.org/portals/0/Documents/it-IT/20231018_ME_Zone.pdf
ZONE_CITIES = {
    "DK1": "Aarhus", "DK2": "Kobenhavn",
    "NO1": "Oslo", "NO2": "Kristiansand", "NO3": "Trondheim", "NO4": "Tromso", "NO5": "Bergen",
    "SE1": "Lulea", "SE2": "Sundsvall", "SE3": "Stockholm", "SE4": "Malmo",
    "IT-CNOR": "Florence", "IT-CSUD": "Rome", "IT-NORD": "Milan", "IT-SARD": "Cagliari",
    "IT-CAL": "Catanzaro", "IT-SICI": "Palermo", "IT-SUD": "Bari",
}


def draw_tile(countries, relief, bounds):
    west, south, east, north = bounds
    # Supersample the border field so coastlines stay smooth at both zoom levels.
    w, h = SIZE[0] * 2, SIZE[1] * 2
    ids = Image.new("L", (w, h))
    draw = ImageDraw.Draw(ids)
    for country_id, country in enumerate(countries, start=1):
        geometry = country["geometry"]
        shapes = geometry["coordinates"]
        if geometry["type"] == "Polygon":
            shapes = [shapes]
        for polygon in shapes:
            for index, ring in enumerate(polygon):
                points = [((lon - west) * w / (east - west), (north - lat) * h / (north - south))
                          for lon, lat in ring]
                draw.polygon(points, fill=country_id if index == 0 else 0)

    data = np.asarray(ids)
    border = np.zeros(data.shape, dtype=bool)
    border[:, :-1] |= data[:, :-1] != data[:, 1:]
    border[:-1, :] |= data[:-1, :] != data[1:, :]
    dist = np.full(data.shape, 255, dtype=np.uint8)
    for i in range(12):
        dist[border & (dist == 255)] = i * 21
        expanded = border.copy()
        expanded[1:, :] |= border[:-1, :]
        expanded[:-1, :] |= border[1:, :]
        expanded[:, 1:] |= border[:, :-1]
        expanded[:, :-1] |= border[:, 1:]
        border = expanded
    border_field = Image.fromarray(dist).resize(SIZE, Image.Resampling.BOX)
    rw, rh = relief.size
    box = ((west + 180) * rw / 360, (90 - north) * rh / 180,
           (east + 180) * rw / 360, (90 - south) * rh / 180)
    terrain = relief.resize(SIZE, Image.Resampling.BILINEAR, box)
    terrain = terrain.point(lambda value: min(255, max(0, 128 + 4 * (value - 206))))
    return Image.merge("RGB", (ids.resize(SIZE, Image.Resampling.NEAREST), terrain, border_field))


def main():
    countries = sorted(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["features"],
                       key=lambda feature: feature["properties"]["ADM0_A3"])
    if len(countries) >= 255:
        raise ValueError("Country IDs must fit into one texture channel")
    DESTINATION.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sys.argv[2]) as archive, archive.open("SR_50M.tif") as source:
        relief = Image.open(source)
        atlas = Image.new("RGB", (SIZE[0], SIZE[1] * 2))
        for index, bounds in enumerate((WORLD, EUROPE)):
            atlas.paste(draw_tile(countries, relief, bounds), (0, index * SIZE[1]))
        atlas.save(DESTINATION / "earth.png", optimize=True)
    # Place labels over the largest visible geographies first when nearby tags would collide.
    europe_ids = np.asarray(atlas.getchannel("R"))[SIZE[1]:, :]
    footprint = np.bincount(europe_ids.ravel(), minlength=256)
    rows = ["# Natural Earth 1:50m. Texture ID, ISO 3166-1 alpha-2, label longitude, label latitude.",
            "# Ordered by the land area in the detailed Europe tile for label placement."]
    for i, feature in sorted(enumerate(countries, start=1), key=lambda item: -int(footprint[item[0]])):
        props = feature["properties"]
        code = props["ISO_A2_EH"]
        if len(code) == 2:
            rows.append(f"{i},{code},{props['LABEL_X']:.3f},{props['LABEL_Y']:.3f}")
    (DESTINATION / "countries.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    places = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))["features"]
    cities = {(p["properties"]["iso_a2"], p["properties"]["nameascii"]): p for p in places}
    rows = ["# Natural Earth populated places. Bidding zone, city longitude, city latitude, city."]
    for zone, city in sorted(ZONE_CITIES.items()):
        place = cities[zone[:2], city]
        lon, lat = place["geometry"]["coordinates"]
        rows.append(f"{zone},{lon:.3f},{lat:.3f},{place['properties']['name']}")
    (DESTINATION / "zone-cities.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
