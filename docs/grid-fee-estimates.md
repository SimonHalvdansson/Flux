# Household grid-fee estimates

Flux adds the estimated household delivery bill per kWh to the spot price. It spreads fixed, capacity and meter charges across consumption and includes applicable electricity duties, levies and VAT. Retail electricity and supplier fees are excluded. Flux applies its spot-price VAT setting separately.

The [offline snapshot](../app/src/main/res/raw/grid_fee_estimates.json) stores major currency units per kWh. The dialog converts those to the market’s display unit, including euro cents and Swiss rappen or centimes. Tapping **Use average** fills the field. Saving applies it to the selected zone. An existing personal fee stays in place until the user saves a replacement.

## Norway, Sweden and Denmark

| Bidding zone | Average per kWh | Basis |
| --- | --- | --- |
| NO1 / NO2 / NO3 / NO4 / NO5 | NOK 0.74 / 0.98 / 0.84 / 0.70 / 1.06 | November 2026, 6,000 kWh/year. Respectively 11, 12, 9, 8 and 4 operators. |
| SE1 / SE2 / SE3 / SE4 | SEK 1.28 / 1.62 / 1.66 / 1.82 | January 2026, 16 A house at 5,000 kWh/year. Respectively 6, 9, 46 and 27 operators. |
| DK1 / DK2 | DKK 0.70 / 0.87 | October 2026, regulator’s 4,000 kWh/year household. |

**Norway.** Take NVE’s published tax-inclusive, capacity-inclusive `omregnetOrekWhInk` for its household profile of 1.5 kW in summer and 3 kW in winter. Weight each operator/county observation by its positive national weight (`landsvekt`) and convert øre to NOK. The NO3 result before display rounding is 0.8351009 NOK/kWh. NVE already accounts for regional tax treatment. [NVE observations](https://nettleietariffer.dataplattform.nve.no/v1/NettleiePerOmradePrManedHusholdningFritidEffekttariffer?FraDato=2026-11-01&Tariffgruppe=Husholdning&Kundegruppe=3) · [NVE methodology and reuse terms](https://api.nve.no/doc/nettleietariffer/)

**Sweden.** Divide Ei’s annual household tariff (`NT2000`, SEK including subscription, statutory fees and usage) by 5,000. Where the operator reported the previous statutory fee of SEK 105.45, replace it with the 2026 fee of SEK 139.89. Add the 2026 electricity duty and apply 25% VAT. Weight by reported 16 A connections (`NT2070`). The matched samples cover 33,867, 73,536, 162,512 and 126,027 connections respectively. Households on other fuse sizes or peak-demand tariffs can pay a different amount. [Ei household workbook](https://ei.se/download/18.71c90939186a1c167f0131a5/1778570543830/Hush%C3%A5llskunder-eln%C3%A4tsf%C3%B6retagens-eln%C3%A4tsavgifter.xlsx) · [Ei fee correction and field definitions](https://ei.se/om-oss/statistik-och-oppna-data/natavgifter---elnat)

The Swedish duty is SEK 0.36/kWh before VAT, with a SEK 0.096 reduction in eligible municipalities. We assigned duty by the principal municipalities served by each sampled operator. All six SE1 operators qualified. In SE2 the reduced duty applies to Härjeåns, Jämtkraft, Ljusdal, Umeå, Åsele and Övik in the sample. In SE3 it applies to Näckåns (Torsby). This approximates small portions of grids crossing a tax boundary. [Skatteverket rates and municipalities](https://www.skatteverket.se/elskatt)

For both countries, match regulator operator names to eSett distribution grids by country, ignoring case, punctuation and spaces. Include operators only when their matched distribution grids all belong to one bidding zone. Operators with renamed entities or multi-zone grids can be missing. The source link and operator count in the dialog identify each sample. [eSett register, retrieved 22 November 2026](https://api.opendata.esett.com/EXP03/MeteringGridAreas)

**Denmark.** Use the regulator’s monthly workbook. Sum local distribution, the local grid subscription, Energinet’s network/system price including its subscription, the PSO levy and electricity duty. In the October column these are rows 11–13 and 15–16 for DK1, and 24–26 and 28–29 for DK2. Apply 25% VAT and convert øre to DKK. The adjacent electricity retail and supplier subscription rows are outside the estimate. [October 2026 workbook](https://forsyningstilsynet.dk/Media/639295679574304376/elprisdata-upload-maanedsvis_okt26.xlsx)

## Other national sources

| Country | Household estimate | Calculation |
| --- | --- | --- |
| Czechia | 2.88 CZK/kWh | ERÚ’s revised 2026 regulated low-voltage average is 2,352 CZK/MWh following removal of the household renewables charge. Add electricity duty of 28.30 CZK/MWh and 21% VAT. The published average covers households and small businesses. [ERÚ regulated rates](https://eru.gov.cz/eru-vydal-zmenovy-cenovy-vymer-kterym-upravuje-regulovane-ceny-na-rok-2026) · [Duty and VAT](https://eru.gov.cz/jak-se-orientovat-v-radnem-vyuctovani-za-elektrinu) |
| Germany | 18.92 euro cents/kWh | BDEW’s October 2026 survey of household offers allocates the base fee over 3,500 kWh/year. Page 10 gives 9.24 cents for the network, 1.666 for concessions, 0.446 for cogeneration, 1.559 for special network use, 0.941 for offshore networks and 2.050 for electricity duty. Apply 19% VAT to that sum. The regulator independently reports 9.17 cents for the network alone. [BDEW October report](https://www.bdew.de/media/documents/BDEW_Strompreisanalyse_102026_1.pdf) · [Bundesnetzagentur monitoring](https://www.smard.de/page/home/topic-article/219708/221452/einzelhandelsdaten-strom-und-gas) |
| Italy, all seven bidding zones | About 10.7 euro cents/kWh | ARERA’s Q4 2026 reference bill for a resident household with 3 kW of contracted power and usage of 2,000 kWh/year is 43.43 cents/kWh. Subtract procurement (27.64 cents) and retail (2.11 cents), together with their 10% VAT. The remainder includes transport, metering, capacity, system charges, excise and their VAT. [ARERA Q4 breakdown](https://www.arera.it/comunicati-stampa/dettaglio/elettricita-maggior-tutela-373-nel-iv-trimestre-2026-per-i-clienti-vulnerabili) · [Residential tariff explanation](https://www.arera.it/bolletta/guida-alla-lettura-delle-voci-di-spesa) |
| Netherlands | 2.38 euro cents/kWh after credit | CBS reports €476.87/year for electricity transport, €0.11085/kWh in energy tax and a €628.96 annual tax credit per eligible electricity connection, all including VAT. Using CBS’s 2026 average of 1,747 kWh/year gives `(476.87 − 628.96) / 1747 + 0.11085`. The gross transport charge alone is 27.30 cents/kWh at that consumption. [CBS October prices](https://www.cbs.nl/en-gb/figures/detail/85592ENG) · [CBS household consumption](https://www.cbs.nl/nl-nl/nieuws/2026/09/energierekening-gemiddeld-iets-lager) |
| Switzerland | 17.35 Rp./kWh | Use ElCom’s 2026 standard product for household H4 (4,500 kWh/year). For each operator and municipality, subtract energy from the total and check against grid use, federal and local levies and annual metering. Weight municipal means by the 2025 resident population and apply 8.1% VAT. [ElCom tariff data](https://www.elcom.admin.ch/en/tariff-data-and-visualisations) · [Federal Statistical Office population](https://www.bfs.admin.ch/asset/de/px-x-0102010000_103) · [Swiss VAT](https://www.estv.admin.ch/en/vat-rates-switzerland) |

The Swiss calculation covers 2,110 municipalities and 9,115,749 of 9,127,125 residents. In 132 municipalities served by several operators, the data give no customer shares. Giving all residents in each such municipality the lowest or highest local tariff puts the national estimate between 17.19 and 17.50 Rp./kWh. The published estimate weights those local operators equally.

## Eurostat household observations

For the remaining 19 countries, Eurostat’s 2025 annual household price components give nationally observed amounts for consumption of 2,500–4,999 kWh/year. Network costs already spread fixed charges across consumption. Add reported taxes, levies and credits, then allocate VAT to the delivery portion using the effective VAT rate on the same country’s household bill. In Luxembourg the reported tax credits lower the estimate. Bulgaria, Hungary and Lithuania report no net non-VAT charges in this band, so their estimate is unchanged. [Eurostat data](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_pc_204_c?lang=EN&time=2025&nrg_cons=KWH2500-4999&currency=NAC) · [Definitions and reporting periods](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Electricity_price_statistics)

| Unit per kWh | National estimates |
| --- | --- |
| Euro cents | Austria 11.69, Belgium 19.03, Bulgaria 4.08, Croatia 7.38, Estonia 10.28, Finland 13.40, France 13.35, Greece 6.29, Latvia 10.35, Lithuania 8.36, Luxembourg 9.28, Portugal 10.51, Slovakia 8.93, Slovenia 5.99, Spain 13.08 |
| Other national currencies | Hungary 29.61 HUF, Poland 0.71 PLN, Romania 0.55 RON, Serbia 7.26 RSD |

The pre-VAT delivery amount is `NETC + TAX_FEE_LEV_CHRG − VAT`. Multiply it by `1 + VAT / (NRG_SUP + pre-VAT delivery)`. This preserves reported tax relief and counts VAT on the supply portion only through the app’s spot-price setting. Use Eurostat geography EL for Greece. Convert the Bulgarian observation from leva to euros at 1.95583 BGN/EUR. [ECB conversion rate](https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.pr260101~c830245e42.en.html)

## Rebuilding the snapshot

Run `python tools/build_grid_fee_estimates.py DIRECTORY` with the following inputs. The builder performs its calculations offline. Regulators can revise historic observations and the eSett register changes as grids and operators change.

| File in DIRECTORY | Source and selection |
| --- | --- |
| `eurostat-household-grid-2025.json` | Eurostat observations linked above, 2025, band DC, national currency. |
| `nve-household-grid-nov.json` | NVE observations linked above, November 2026, household group 3. |
| `se-grid-source.xlsx` | Ei household workbook linked above. |
| `dk-grid-source.xlsx` | Danish October workbook linked above. |
| `esett-metering-grid-areas.json` | eSett register linked above. |
| `ch-grid-2026.json` | Run the following query on [LINDAS](https://cached.lindas.admin.ch/query) and export SPARQL results as JSON. |
| `ch-residents-2025.json` | Use the [German PXWeb table](https://www.pxweb.bfs.admin.ch/api/v1/de/px-x-0102010000_103/px-x-0102010000_103.px). Select 2025, Switzerland and all municipalities, permanent residents (code 1), and totals for sex, marital status and age (code −99999). Export JSON-stat2. |

```sparql
PREFIX s: <https://energy.ld.admin.ch/elcom/electricityprice/dimension/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT ?municipality ?operator ?total ?energy ?grid ?meter ?levy ?charge
FROM <https://lindas.admin.ch/elcom/electricityprice>
WHERE {
  ?obs s:period "2026"^^xsd:gYear ;
       s:category <https://energy.ld.admin.ch/elcom/electricityprice/category/H4> ;
       s:product <https://energy.ld.admin.ch/elcom/electricityprice/product/standard> ;
       s:municipality ?municipality ; s:operator ?operator ;
       s:total ?total ; s:energy ?energy ; s:gridusage ?grid ;
       s:annualmeteringcost ?meter ; s:aidfee ?levy ; s:charge ?charge .
}
```
