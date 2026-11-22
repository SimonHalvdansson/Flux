"""Rebuild Flux's household fee snapshot from the source files listed in docs/grid-fee-estimates.md."""

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def first_sheet(path):
    with ZipFile(path) as workbook:
        strings = ["".join(item.itertext()).strip() for item in
                   ElementTree.fromstring(workbook.read("xl/sharedStrings.xml"))]
        sheet = ElementTree.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
        cells = {}
        for cell in sheet.findall(".//{*}row/{*}c"):
            value = cell.findtext("{*}v")
            if value:
                cells[cell.get("r")] = strings[int(value)] if cell.get("t") == "s" else value
        return cells


def estimate(currency, rate, source):
    return {"currency": currency, "perKwh": round(rate, 7), "source": source}


def eurostat_rates(data):
    # One national-currency observation per component and country for band DC in 2025.
    assert data["id"] == ["freq", "nrg_cons", "nrg_prc", "currency", "geo", "time"]
    dimensions = {key: value["category"]["index"] for key, value in data["dimension"].items()}
    assert list(dimensions["currency"]) == ["NAC"] and list(dimensions["time"]) == ["2025"]
    assert list(dimensions["nrg_cons"]) == ["KWH2500-4999"]
    geos = dimensions["geo"]
    currencies = {"HU": "HUF", "PL": "PLN", "RO": "RON", "RS": "RSD"}
    rates = {}
    for country in "AT BE BG EE ES FI FR GR HR HU LT LU LV PL PT RO RS SI SK".split():
        geo = geos["EL" if country == "GR" else country]
        def component(code):
            index = dimensions["nrg_prc"][code] * len(geos) + geo
            return data["value"][str(index)]
        supply = component("NRG_SUP")
        delivery_before_vat = component("NETC") + component("TAX_FEE_LEV_CHRG") - component("VAT")
        # Allocate reported VAT between delivery and supply. Flux handles VAT on power separately.
        bill_before_vat = supply + delivery_before_vat
        rate = delivery_before_vat * (1 + component("VAT") / bill_before_vat)
        if country == "BG":
            rate /= 1.95583
        rates[country] = estimate(currencies.get(country, "EUR"), rate, "EUROSTAT")
    return rates


def operator_key(name):
    return re.sub(r"[^\w]", "", name.casefold())


def zonal_samples(sources):
    zones = defaultdict(set)
    for grid in load_json(sources / "esett-metering-grid-areas.json"):
        if grid["mgaType"] == "DISTRIBUTION":
            zones[(grid["country"], operator_key(grid["dsoName"]))].add(grid["mba"])

    samples = defaultdict(list)
    def add(country, name, rate, weight):
        operator = operator_key(name)
        areas = zones[(country, operator)]
        if len(areas) == 1:
            samples[next(iter(areas))].append((operator, rate, weight))

    for tariff in load_json(sources / "nve-household-grid-nov.json"):
        assert tariff["datoId"].startswith("2026-11-01")
        weight = tariff["landsvekt"]
        assert "6 000 kWh" in tariff["kundegruppe"]
        total_ore = tariff["omregnetOrekWhInk"]
        if weight and weight > 0 and total_ore is not None:
            add("NO", tariff["konsesjonar"], total_ore / 100, weight)

    cells = first_sheet(sources / "se-grid-source.xlsx")
    assert all(cells[column + "4"] == "2026" for column in ["AC", "AR", "AW"])
    assert [cells[column + "2"] for column in ["AC", "AR", "AW"]] == ["NT2010", "NT2000", "NT2070"]
    # Ei reporting units principally serving municipalities eligible for the northern tax relief.
    # Municipal coverage in this matched sample is documented in docs/grid-fee-estimates.md.
    reduced_duty_units = {
        "REL00015", "REL00590", "REL00118", "REL03046", "REL00193", "REL00029",  # SE1
        "REL00576", "REL00085", "REL00113", "REL00584", "REL00959", "REL00257",  # SE2
        "REL03077",  # Näckåns, SE3
    }
    for key, value in cells.items():
        if not re.fullmatch(r"A\d+", key) or not value.startswith("REL"):
            continue
        row = key[1:]
        annual_sek = float(cells.get("AR" + row) or 0)
        connections = float(cells.get("AW" + row) or 0)
        if annual_sek > 0 and connections > 0:
            # Ei reports that many operators filed before the 2026 statutory fee was final.
            if round(float(cells.get("AC" + row) or 0), 2) == 105.45:
                annual_sek += 139.89 - 105.45
            duty_sek = 0.264 if value in reduced_duty_units else 0.36
            add("SE", cells["B" + row], (annual_sek / 5000 + duty_sek) * 1.25, connections)

    rates = {}
    for area, rows in samples.items():
        weight = sum(weight for _, _, weight in rows)
        mean = sum(rate * weight for _, rate, weight in rows) / weight
        country = area[:2]
        currency, source = {"NO": ("NOK", "NORWEGIAN"), "SE": ("SEK", "SWEDISH")}[country]
        rates[area] = estimate(currency, mean, source)
        rates[area]["operators"] = len({operator for operator, _, _ in rows})
    assert set(rates) == set("NO1 NO2 NO3 NO4 NO5 SE1 SE2 SE3 SE4".split())
    return rates


def swiss_rate(sources):
    observations = load_json(sources / "ch-grid-2026.json")["results"]["bindings"]
    tariffs = defaultdict(dict)
    for row in observations:
        town = int(row["municipality"]["value"].rsplit("/", 1)[1])
        operator = row["operator"]["value"]
        delivery = float(row["total"]["value"]) - float(row["energy"]["value"])
        metering = float(row["meter"]["value"]) * 100 / 4500  # annual CHF to Rp./kWh
        components = sum(float(row[key]["value"]) for key in ["grid", "levy", "charge"])
        assert math.isclose(delivery, metering + components, abs_tol=.003)
        assert operator not in tariffs[town]
        tariffs[town][operator] = delivery

    population = load_json(sources / "ch-residents-2025.json")
    dims = population["dimension"]
    assert set(dims["Jahr"]["category"]["index"]) == {"2025"}
    assert set(dims["Bevölkerungstyp"]["category"]["index"]) == {"1"}
    assert all(set(dims[k]["category"]["index"]) == {"-99999"}
               for k in ["Geschlecht", "Zivilstand", "Altersklasse"])
    places = dims["Kanton (-) / Bezirk (>>) / Gemeinde (......)"]["category"]
    residents = {int(code): population["value"][i] for code, i in places["index"].items()
                 if places["label"][code].startswith("......")}
    national_total = population["value"][places["index"]["8100"]]
    covered = residents.keys() & tariffs.keys()
    matched_residents = sum(residents[town] for town in covered)
    assert matched_residents > .99 * national_total
    # The regulator doesn't give operator market shares inside multi-operator communes.
    weighted_sum = sum(residents[town] * sum(tariffs[town].values()) / len(tariffs[town])
                       for town in covered)
    return weighted_sum / matched_residents * 1.081 / 100


def build(sources):
    rates = eurostat_rates(load_json(sources / "eurostat-household-grid-2025.json"))
    rates.update(zonal_samples(sources))
    cells = first_sheet(sources / "dk-grid-source.xlsx")
    assert cells["DX8"] == cells["DX21"] == "46296"  # October 2026 in Excel's date system
    for area, first_row in [("DK1", 11), ("DK2", 24)]:
        # Distribution, DSO subscription, Energinet (incl. subscription), PSO and duty.
        fees_ore = sum(float(cells[f"DX{first_row + offset}"]) for offset in [0, 1, 2, 4, 5])
        rates[area] = estimate("DKK", fees_ore * 1.25 / 100, "DANISH")
    # Remove the tax-inclusive supply portion from the published gross household bill.
    rates["IT"] = estimate("EUR", (43.43 - (27.64 + 2.11) * 1.10) / 100, "ITALIAN")
    german_grid_and_levies = 9.24 + 1.666 + 0.446 + 1.559 + 0.941 + 2.050
    rates["DE"] = estimate("EUR", german_grid_and_levies * 1.19 / 100, "GERMAN")
    rates["CZ"] = estimate("CZK", (2352 + 28.30) * 1.21 / 1000, "CZECH")
    rates["CH"] = estimate("CHF", swiss_rate(sources), "SWISS")
    rates["NL"] = estimate("EUR", (476.87 - 628.96) / 1747 + 0.11085, "DUTCH")
    return rates


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, help="Source files listed in docs/grid-fee-estimates.md")
    args = parser.parse_args()
    rates = build(args.sources)
    target = Path(__file__).resolve().parents[1] / "app/src/main/res/raw/grid_fee_estimates.json"
    lines = [f'  "{key}": {json.dumps(value, ensure_ascii=False)}' for key, value in sorted(rates.items())]
    target.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")
