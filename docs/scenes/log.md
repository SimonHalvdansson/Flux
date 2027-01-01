# Work log, December 2026 and January 2027

Between 22 and 30 December 2026 Flux grew from 111 to 347 scenes, and most of the older ones were redrawn. This file says what happened, why things were decided the way they were, what was measured, what went wrong and how it was repaired. It is condensed from a much longer diary.

What stands elsewhere:

* The rules that came out of this work: [drawing.md](drawing.md). File formats and both renderers: [`tools/HILLSIDE.md`](../../tools/HILLSIDE.md).
* Open work and known flaws of single scenes: [README.md](README.md).
* What was moved, enlarged or invented in one scene: the docstring of `tools/scene_ID.py`, and "Liberties and open points" in its section of [cities.md](cities.md).
* Facts with sources: [research](research/README.md). Directions for each city: [cities.md](cities.md).

[Aims](#aims) · [Timeline](#timeline) · [The list of cities](#the-list-of-cities) · [Decisions and reasons](#decisions-and-reasons) · [Measurements](#measurements) · [Faults and remedies](#faults-and-remedies) · [Wrong directions](#wrong-directions) · [Corrections after the research](#corrections-after-the-research) · [Doubts that remain](#doubts-that-remain) · [Tried and dropped](#tried-and-dropped) · [Working on a Mac](#working-on-a-mac)

## Aims

1. Every landmark gets depth behind it: a city in several bands and the true horizon.
2. Redesigns that had been started are finished.
3. New cities are added in the order of their population.
4. A status page shows what is being drawn, baked and checked.

The app had to be complete at every moment. A scene only changed after its new version had been baked, looked at and tested.

## Timeline

| Day | Scenes in the app | What happened |
| --- | --- | --- |
| 22 December | 111 → 117 | Bake queue, quick previews and the backdrop kit. All scenes compared side by side to find the weakest. First new city: Thessaloniki, 14:52. Rule for the side of the sun, with dawn mirrored. |
| 23 December | → 138 | New sampling in the baker and a new packer that measures how much texture each part needs. London and Paris redrawn. From the evening on the houses and energy scenes. |
| 24 December | → 201 | All countryside and energy scenes finished. The last six older cities without a real backdrop redrawn: Florence, Milan, Bilbao, Bielefeld, Lund, Malmö. Low sun moved in 41 cities. |
| 25 December | → 322 | 36 cities that had been drawn before their research was done were compared with it and corrected. All 283 cities of the first list in the app by 19:48. First round of new foregrounds begun. |
| 26 December | → 346 | First and second round of foregrounds finished, third begun. Work stopped at 08:41. |
| 30 December | 347 | Work went on at 18:24. Salerno was the last new city, then no more were added. The last foregrounds were drawn and most of them published. Göttingen was finished but held back. The cities were divided into download packs, and the app learned to fetch them. |
| 31 December | 347 | The last bakes, until a quarter to five in the morning. The two nights gave Brno and Montpellier new foregrounds, 30 cities a lower evening sun, Luxembourg closed turret tops, and 13 cities a sharper 3D model under the same picture. Everything went to GitHub. |
| 31 December, evening | 347 | [24 scenes revisited](#24-scenes-revisited) and a smaller base app. The list of packs stayed the same. |
| 1 January 2027 | 347 | [154 scenes revisited](#154-scenes-revisited), including the first 24. Oulu was the last to finish. The queue is empty. |

At the end the app held 326 cities, 13 energy scenes and 8 houses, and nothing waited for a bake. The cities with a lower sun are Leipzig, Łódź, Münster, Antwerp, Kaunas, Vienna, Hanover, Palma, Nuremberg, The Hague, Mannheim, Augsburg, Brussels, Helsinki, Poznań, Riga, Valencia, Graz, Stuttgart, Rome, Lyon, Verona, Venice, Zagreb, Palermo, Vilnius, Toulouse, Tallinn, Bologna and Málaga.

### 24 scenes revisited

The gallery at the end of the first pass is in `07ca38a`. Compare the evening thumbnails first, then switch between both renderers on the phone. The thumbnail crops the upper and lower edges of the portrait.

* **Energy.** Solar and biogas gained a strip of pasture between the machinery and the viewer. Look for the service boat among the turbines, the crew launch below the oil platform, the skiff below the cooling towers and the gannets over the wave machines. The mirror field and hydrogen plant have service roads with vehicles. The landscape cameras keep the mower, cleaning truck and tanker in view on wide phones. `SceneAssetsTest` checks the framing of these vehicles, the platform and launch, and the turbine blades up to 21∶9.
* **Houses.** The town house has a florist, a cyclist and a planted footpath. A family of ducks swims past the landing of the floating house.
* **Cities.** Amsterdam, Arnhem, Brăila, Brno, Gijón, Halle, Messina, Paris, Radom, Ravenna, Sabadell, Sofia, Trondheim and Warsaw. The scene notes in `viewer/progress.json` name the changes. Recheck the shore of Messina, the house above Arnhem and the right-hand mill in Radom at full tilt. The bright water under the landing in Trondheim showed through a narrow gap behind the boat. A timber strake and two tyre fenders now shelter it. In Sofia the remaining `blackwhy` hits are the iron crosses of the windows. The upper storey of a hipped house gave its name to the hit.

In addition to the 24 new bakes, Berlin has a higher landscape frame to fit the tip of the Fernsehturm and the launch on the Spree on the same screen. Moving the view a little left kept the shaft clear of the price chart.

On the last tab, `darkgap` picks out the field boundaries at the biogas farm and behind the cooling towers. The rows of hedges are part of the painting. There are still small differences between the two renderers, especially the heather on the near cliff of the oil scene and the colour of fine ironwork and foliage. Compare both at the same crop before treating a colour difference as a hole.

With the same 29 scenes installed, the scene folders went from 248.44 to 223.92 MB, plus 28.22 MB for the 636 city previews. Two fresh release APKs measured 281.06 and 256.44 MB. These are decimal sizes on disk. The optional cities saved another 6.44 MB across the packs. The method and encoder settings are in [HILLSIDE.md](../../tools/HILLSIDE.md). Bake new images from Cycles, keep their original dimensions and use the optional lossless pass last.

To review these changes on a phone without Play, include the 11 affected packs in a debug build. This makes a 73-scene APK. Run a normal `assembleDebug` afterwards to return to the base set.

```powershell
./gradlew.bat :app:assembleDebug '-Pscenes=bg_sofia,cz_prague,de_leipzig,es_sabadell,es_vigo,it_bologna,it_palermo,nl_arnhem,no_bergen,pl_warsaw,ro_constanta'
```

### 154 scenes revisited

The final pass covers all 13 energy scenes, all 8 houses and 133 cities. Look for the dolphins in Algeciras, the glowing balloon above Vilnius and the fish lanterns over the cycle lane in Oulu. The [scene records](records.jsonl) and `python tools/studio/record.py ID` give the intent, changes and remaining issues. At full tilt small slivers remain in a few places, including Cagliari, Mülheim and Catania. Steam and reflections sometimes look softer in the model. The [queue measurements](throughput.md) cover scheduling, memory use and the MacBook settings.

Compared with `07ca38a9`, the 29 installed scene folders went from 248.44 to 210.43 MB and the previews from 28.42 to 26.07 MB. The unsigned release APK went from 281.06 to 240.89 MB. The 92 optional packs saved another 83.95 MB in scene files. Of the 154 revisions, 151 got smaller. Offshore, hydrogen and nuclear grew by 1.63 MB altogether. All sizes use decimal MB.

After the art changes, the 162 repacked models decoded to the same data as before lossless compression. Both APKs matched their source assets. The release bundle held all 6,274 expected scene and preview files across 93 modules, checked byte for byte.

## The list of cities

`viewer/roadmap.json` holds 337 cities by population, from tables saved on 22 December. 324 of them are in the app.

* The first lists went down to 150,000 people (283 cities), a second one to 138,000 (27 more), a third one to 125,000 (27 more).
* The figures for Miskolc, Pécs, Győr and Rhodes are rounded estimates.
* Suburbs of larger cities were left out: Offenbach, Zoetermeer, Ruda Śląska, Giugliano, Peristeri.
* Sixteen cities came before their turn. Seven of them are the first scene of their electricity price area: Reggio Calabria, Stavanger (NO2), Tromsø (NO4), Luxembourg, Cagliari, Sundsvall (SE2) and Luleå (SE1).
* Pictures of the same kind were spread out, so that two river towns or two mines do not follow each other. The directions of the later cities name two earlier pictures from which they have to differ.
* The last 54 cities have no research note. They were drawn from memory.

## Decisions and reasons

### Drawing

* **No photographs.** Nothing was taken from photo collections. The drawings follow written facts, coordinates and memory. Outlines, colours and the number of storeys should therefore be looked at by somebody who knows the place.
* **No company names or logos.** Five landmarks carry their real lettering, because they are known by it: LISNAVE in Almada, LE NEGRESCO in Nice, HOLLAND-AMERIKA LIJN in Rotterdam, NORDSTERN in Gelsenkirchen and METROPOLIS in Madrid. Jerez has a bottle as a weathervane, without lettering. Modena is captioned "Ghirlandina" and not after the brand of its museum.
* **Nothing that would look frozen.** Only water, leaves, flags and smoke move on the phone. The dolphins of Cascais and Setúbal therefore only show their backs.
* **Kiel** shows the rolling footbridge. The famous folding bridge was lifted out in November 2026.
* **Barcelona's** sea was painted before and became live water.
* **Late cities show an event or a season** (a festival, a harvest, a skating race, snow), so that three hundred pictures do not look alike.

Some things are drawn larger than they are, because they would not read on a phone:

| Scene | Enlarged |
| --- | --- |
| Brașov | The white letters on Tâmpa, 6 times |
| Oulu | The bronze policeman, 5 times |
| Edinburgh | The Forth Bridge, 3 times |
| Patras | The Rio–Antirrio bridge, 2.5 to 3 times |
| Aix-en-Provence | Sainte-Victoire, 2 to 3 times too steep |
| Cagliari | The Castello, 2.5 times. The flamingos, 1.75 to 1.9 times |
| Helsingborg | Kronborg on the far shore, 2 times |
| Craiova, Livorno, Örebro | Bridge towers, bandstand and water tower, 1.5 times |

### Light

* **The evening sun belongs in the west.** Older scenes followed no rule. Now the bearing of the view decides: between 90 and 270° the sun stands on the right, otherwise on the left. At dawn it stands mirrored.
* **The disc has to be seen.** On the phone it used to stand behind the time card in many cities. It moved below the card, to about `v` .316. Where the skyline is too high it stands in the gap between price and time, at about .249: Brașov, Terrassa, Craiova, Rennes, Oulu, Móstoles, Copenhagen, Oslo, Nice, Szczecin and Budapest.
* **Only the disc moved, not the light.** The lighting of a scene that had been judged good stayed as it was.
* **All cities checked.** On 30 December `tools/studio/suns.py` went over every city. In 39 the disc still stood behind a card or touched one. Thirteen of the best known were baked again that night, and Málaga, where the disc touched the edge of the phone. The others are in the [known flaws](README.md#known-flaws).

### Foregrounds

A second look at all pictures at phone size showed that bare water, empty lawns and parks of equal, dark trees were now the weakest part. They were redrawn in three rounds of 8, 12 and 12 cities. The third round was the last one. A fourth would have changed pictures that were already good.

Better foregrounds do not cost more. Loose groups of different trees need far fewer leaves than an even wood. Millions of triangles before and after:

| Round | Scenes |
| --- | --- |
| 2: rivers and parks | Cologne 1.68 → 1.32, Zaragoza 1.00 → 1.03, Prague 1.09 → 1.05, Dresden 1.06 → .99, Szczecin 1.10 → .98, Gaia .94 → 1.01, Córdoba .99 → 1.04, Novi Sad 2.02 → 1.29, London .92 → .98, Dortmund .82 → .89, Bratislava 1.85 → 1.20, Frankfurt 1.42 → 1.11 |
| 3: the rest | Varna 2.68 → .94, Sofia 1.08 → 1.03, Bucharest 1.00 → .99, Belgrade 1.06 → 1.12, Aarhus 1.78 → .92, Bilbao 1.90 → 1.17, Düsseldorf 1.85 → 1.35, Berlin 1.10 → 1.12, Brno 1.05 → 1.04, Montpellier .98 → .87, Budapest 1.09 → .98, Strasbourg .98 → 1.04 |

The first round filled bare water in Copenhagen, Oslo, Zürich, Genoa, Nice, Hamburg, Trondheim and Alicante. These scenes have 1.1 to 2.6 million triangles.

### Order of work

* The queue takes new cities first, then redrawn pictures, then scenes that only gain a sharper model.
* Nothing goes into the app before painting and model were compared side by side, and before the outermost tab was looked at with the phone tilted both ways. Most of the faults below were only visible there.
* One bake at a time, with room for previews beside it. A second bake needs more graphics memory than there is.
* A fault that shows up once gets a check. That is where `--check`, `--overlaps`, the edge test and most helpers in `tools/studio/` come from.

### Delivery

2.4 GB of scenes are too much for one app. On 30 December the cities were divided into 92 packs that Google Play delivers on request. They hold 318 cities, one to five neighbours each, and take 7 to 34 MB. The app itself keeps the 8 houses, the 13 energy scenes and 8 capitals. `app/src/main/assets/scene_packs.txt` holds the table, `tools/scene_paths.py` finds and moves scenes.

Limits of Google Play, as read on that day: 500 MB for the base, 1.5 GB for one pack, 30 GB for all packs on request, 100 packs. The base should stay below 200 MB, because larger downloads ask before they use mobile data.

## Measurements

All times are from an Apple silicon Mac with Cycles on the GPU.

### Time

| Step | Time |
| --- | --- |
| Preview of one light | 7 to 12 s |
| Full bake of a city, at first | 18 to 25 min |
| Full bake of a city, after the changes below | 11 to 18 min, 13.3 on average. 25 to 34 min if previews run beside it all the time |
| Full bake of a house or energy scene | 13 to 28 min |
| 3D model only | 7 to 10 min |
| `assembleDebug` with 347 scenes | 2 min |

What made it faster:

| Change | Saves | Price |
| --- | --- | --- |
| Denoising on the GPU | 20 s per light (87 → 67 s) | None |
| 16 instead of 32 light samples for ground and trees of city models | 3 to 4 min | 1.6 to 1.75 levels of 255, against 4.4 between model and painting at that time |
| 32 instead of 50 samples for city paintings, except at night | 100 s | Mean error .87 instead of .71 levels, not visible |

### Size

| | |
| --- | --- |
| City in the app | 4.4 to 9.4 MB, 6.7 on average, both orientations, painting and model |
| House and energy scenes | 1.4 MB (offshore) to 13 MB (alpine) |
| Debug APK with 347 scenes | 2.54 GB, before the paintings were encoded again |
| Paintings of all cities at quality 60 instead of 70 | A fifth less, 124 MB in all. No difference to see at twice the size of the phone |
| New city, triangles in Blender | 600,000 to 900,000 |
| New city, triangles on the phone | 88,000 (Prato) to 231,000 (Seixal) |
| Working files of a bake | 400 MB, 90 MB after tidying, about 70 MB when packed again |

### Accuracy

The difference between model and painting is given in levels of 255, averaged over the picture.

* Cities now stand at 1.0 to 2.5, countryside at up to 4.5. In older versions 4 to 7 was usual, with single cities above 10.
* A model is good when its walls get 30 px per metre or more, and when `Sample scale` in the output of the packer is close to 1.
* On the outermost tab, 200 bare or black pixels (of the 3456 px wide picture) are hard to find even if one knows where they are. Larger spots were repaired.

## Faults and remedies

Each table gives what was seen, the cause and the remedy. Names in code style are functions and tables in `tools/`.

### Two faces in one place

By far the most common fault of the drawings. Two visible faces in one plane take each other's light and bake black.

| Seen | Cause | Remedy |
| --- | --- | --- |
| Dashes, specks and triangles on roofs, copings and railings | Faces in one plane. Granada had 9,486 px, Alicante 7,685, Linz 6,000, Parma 5,732, Tilburg 5,193, Trondheim 3,735 | `preview_scene.py --overlaps` finds them before a bake. Lifting one face by 4 mm brought Alicante to 256 and Trondheim to 799 |
| Black edge beside quays | The coping lies level with the paving (Utrecht, Alicante) | 12 mm proud of the paving |
| Black roof ends | The four-sided face of a narrow mansard roof folds over itself (Cluj) | The baker takes Blender's own triangles. `tools/studio/folded.py` lists such faces |
| Paving on top of the lawn, or below it | Surfaces a few millimetres apart change places when the mesh is rounded (Córdoba) | `stacked()` in `sightlines.py` keeps their order |
| Black turntable and rails (Kragujevac) | The packer presses all paving within 17 cm of height into one plane | `TWO_LEVELS` keeps the real heights for that scene |
| Black strip where a bridge lands (Nantes) | A `Ground cover` patch lay on the slab of the bridge | The patch ends where the slab begins |

### The far distance

Everything far away is painted on one flat card. Most surprises came from its edges.

| Seen | Cause | Remedy |
| --- | --- | --- |
| Houses or works missing in the model | They stand behind the card (75 of them in Duisburg) | Line `DEPTH` of `--check`. Raise `Sky.depth` |
| Bare sky below the hills on the last tab (first in Karlsruhe) | The camera rises and sees below the painted hills | `mountains()` and `hills()` go on 2.6 m below their foot. `behind()` in the baker marks what the city hides, the packer carries the colour of the hills over it |
| Dark band below a painted sea (lighthouse, oil platform) | The sea runs on below the modelled water and lies in its shade | `behind()` marks that part. The packer replaces it if it is less than .8 as bright as the part above |
| Dark band across a plain (Zaanstad, Ravenna) | The painted fields run on 9 m below the modelled ones, at 60 % of the light | `PLAINS` names the modelled fields |
| Pale columns behind towers (Haarlemmermeer) | Clouds were taken for the skyline and their colour was carried down | `Wolkenbank` in the name of a cloud |
| Smoke slides off its chimney | It was painted on the card | Smoke has its own layer, `NAME • steam` |
| White smoke, spray and fountains too thin | The painting mixes light, the phone mixes colours | `VEILS` thickens them, 2 to 4.5 times |
| Wind turbines float above the horizon (Toruń) | They stood at the height of the city, not on the ridge behind it | `hills(...).crest(u)`. `tools/studio/floating.py` searches for such things |
| Ghost spires and specks in the sky (Cologne) | Taking colours from the painting copied walls onto the card | Strips of sky narrower than 31 px are left alone, and beside a building only colours close to those of the card are taken |

### The near edge

The first tab shows a strip of ground that is not in the picture when the phone is tilted.

| Seen | Cause | Remedy |
| --- | --- | --- |
| Bare strip at the lower edge (Loures, Nijmegen, Trieste) | Ground or water ended .3 to .6 m too soon, or there was only paving, which does not count as ground | Ground and water from row 1.07. Line `CARD` of `--check`, `tools/studio/edgetest.py` |
| A slit at the picture's side edge (Seixal, 1.5 cm) | Two house corners lie exactly on the edge | Initially joined by hand. On 1 January the rebuilt street and shore passed all 72 edge checks after a full bake. |
| Slits beside a sunken road (Hospitalet) | The ground ends at the wall | Ground goes 5 cm under the walls |

### Ground and water

| Seen | Cause | Remedy |
| --- | --- | --- |
| Holes in the paving (Messina) | Thinned ground rose through it | `needed_lines()` keeps every row and column without which the ground would stray by more than 5 cm, with at most 24,000 triangles a sheet |
| A river with 282,000 triangles (Cologne) | A fine sheet cut to its banks is no regular grid any more, so it could not be thinned | `thinned()` brings such sheets to 24,000 |
| Bare spots along the bank (Ulm) | The water ended .3 m behind the edge of the bank, the bank came out of it at .53 m, with cells of .42 m | Water goes .8 m under the bank. `tools/studio/barewhere.py` names the place |
| One looks below the quay wall (Maastricht) | Its foot stood at a fixed height while the river sinks with the plain | The foot follows the plain. `tools/studio/groundat.py` |
| Black wedge and dark strip in a river bed (Elche) | The paving ran straight on where the river bends in under the town | The paving ends at the bank |
| Still water, or none in portrait (Hospitalet) | The flag `water` was set for a pond that only landscape shows. One bake was lost | A still copy of the material, no flag. `--check` now looks at both pictures |
| Black wedges in the surf (Gijón) | Water cast a shadow on its own bed | Water casts none when the ground is baked |
| Bright water below a deck on posts (Enschede) | The packer replaces black water, meant for the inside of rocks | Dark water that the painting shows as well stays |
| The image of a tower leans on the last tab (Enschede) | Reflections are fixed where they stand in the main view, and lean by about ten degrees | `MIRRORS` lets the image follow the tower. For one tower in still water in front |
| Reflections smear at boats and gravel bars (Zaragoza) | They were pinned to the bank, not to the hull | Boxes round the hulls in `RIVER_BANKS` |
| Far rivers sharp like a wall | A paler copy of the water counted as masonry | `HAZY_WATER` |

### Texture and sharpness

| Seen | Cause | Remedy |
| --- | --- | --- |
| Too little texture for everything (Porto at .51 of what it needed) | Ground, water and trees that no position of the camera shows took space. In Porto it was two thirds of the ground | `sightlines.py` drops them and cuts the rest to what is seen: Porto .87, Stuttgart .56 → .80 |
| Houses at 33 instead of 48 px/m (Reggio Emilia) | The fields were called `Field • …` and counted as buildings | Exact names from `LAND`. `tools/studio/landfit.py` |
| Dark dashes along cornices | Samples of a thin ledge fell into its shade | `match_painting.py` takes the colours from the lossless render wherever the main view shows them: Stuttgart 5.21 → 4.42, Vienna 6.30 → 4.70, Varna 7.12 → 6.17. Files grow by 5 to 12 % |
| A quarter of the colour samples black | A large wall was given up after a few probes that met something in front of it | Up to 240 probes, small faces at up to four visible points, and a pass that marks covered samples. Ghent: 31.8 → 5.1 black pixels per 10,000, file 10 % smaller |
| Glass missing from a tower, the town shines through (21 of 24 panes of the Iberdrola tower in Bilbao) | Bars exactly at a quarter, half and three quarters of the pane hid every regular probe | Staggered probes from 60 px on. Costs 3 to 13 s per bake. `tools/studio/missing.py` |
| Slate roofs black or too pale | Reflections were recorded from above | Recorded from the eye of the viewer: Madrid 10.4 → 8.8 on the phone, 12.2 → 10.1 in landscape |
| Near houses look washed out | Haze began at the first row | `clear=` in `District` |

### Trees

| Seen | Cause | Remedy |
| --- | --- | --- |
| Crowns fold on the last tab | Corners of a tree card were pushed too far apart where one tree stands far in front of the next | `Patch.settle()` bounds the stretch to .58 to 1.5 |
| Sky shines through dark crowns (4.1 % of the leaves in Vilnius) | Leaves that are black by day were removed, which was meant for leaves inside houses | Only leaves behind a wall are removed (`Pack.indoors`) |
| A tree lost its top and showed the black wall behind it (Sofia) | Leaves in batches without a record of single crowns were counted as one tree, so `--rows` suggested four rows only | Leaves are counted one by one. Twenty scenes got 13 to 21 rows instead of 4 to 15. An early version of `--rows` was also 1 m too far |

### Single scenes

* Luxembourg: hollow turret tops looked black in the painting. Each turret got a platform inside.
* Haarlem, Breda, Nijmegen and Groningen: neck gables without an end wall leave a dark slit.
* Cagliari: the flamingos were too small, and pink on pink water. They became larger and coral red.
* Verona and Lyon: streets and lawns within centimetres of each other. Repaired in the scripts, and both baked again.

## Wrong directions

Coordinates showed that several older pictures were mirrored or lit from the wrong side. All were turned or relit:

| Scene | What was wrong |
| --- | --- |
| Trondheim | The cathedral was mirrored |
| Sofia | The cathedral was drawn from the opposite side |
| Toulouse | The Pont Neuf was mirrored |
| Lund | The university and Kungshuset stood on the wrong sides |
| Malmö | The slant of the bridge was mirrored |
| Florence, Bilbao | The evening sun stood on the wrong side |
| London | The view is from the south bank at 328°, not from the north bank |
| Munich, Rome, Paris | They look north, south-east (127°) and south-south-east (154°). Things that lie behind the viewer stood in the picture: the Alps, St Peter's and the Vittoriano, Montmartre |
| Seville, Kraków, Montpellier | They look east, north and south-south-west. The Giralda, Wawel and Pic Saint-Loup were planned for the background, but lie behind the viewer |

Some new views were turned while they were drawn, because the first direction hid the subject:

* Breda looks along 110°, not 145 to 155°.
* Nijmegen looks along 130°, so that the bridge is not seen from its end.
* Castellón looks along 38°, so that the church shows its front.
* Kassel looks along 85°. Along the axis the octagon hides the cascades.
* Rimini: the fishing quarter of San Giuliano was first planned on the wrong bank.

The 30 December survey found four more reversed sunsets. On 31 December the evening sun moved to the left in north-facing **Brno** and north-east-facing **Amsterdam**, and to the right in **Trondheim** and **Warsaw**, which look south-west. Check the bearing before moving the light in **Berlin**. Its script says north-east, although the television tower stands at about 97° from the Bode Museum.

## Corrections after the research

Thirty-six cities were drawn before their research note was finished. Afterwards each was compared with it. What was corrected:

| Scene | Correction |
| --- | --- |
| Potsdam | Belvedere moved to the right of the Picture Gallery |
| Oeiras | Palace of Pombal taken off the waterfront |
| Odivelas | Gothic Memorial to the right of the chancel |
| Modena | Museum left, station right |
| Leverkusen | Casino and ring of lamps out, both lie behind the viewer |
| Haarlem | Bakenes church to the left of the mill |
| Linköping | Vreta Abbey out |
| Apeldoorn | Glass forecourt added, Zutphen at the left |
| Kragujevac | Church, konak and gymnasium to the right of the foundry |
| Gondomar | Arena to the right of Monte Crasto |
| Mülheim | Gasometer to the left of the town hall |
| Burgos | Low tableland instead of a snowy sierra |
| Kielce | No climbers on the protected crag |
| Albacete | Bullring to the right of the gate |
| Heraklion | Loggia between St Titus and St Minas |
| Saarbrücken | No smoke from the closed ironworks |
| Oradea | The near town mirrored |
| Ploiești | Palace of Culture to the right, in front |
| Sosnowiec | Stone obelisk instead of a brick monument |

Oldenburg, Alcorcón and Matosinhos got smaller corrections of the same kind. Before that, notes had already changed Verona (the snow lies on the Carega group at 19°, so it moved to the left), Gaia (36 columns in the cloister), Chemnitz (one tower on the castle church, true colours of the chimney) and Debrecen (the Aranybika really stands on the west side).

Small differences were left in Nijmegen, Castellón, Reims, Santander, Saint-Étienne, Arnhem, Reggio Emilia, Ludwigshafen and Hagen, because a change would not be seen.

The lesson: drawing first and checking later costs a second bake. Bearings from coordinates take minutes and catch most errors.

## Doubts that remain

These cities have no research note. The points below were noticed while they were drawn or checked and could not be settled. Look here first if somebody who knows the place finds a fault.

| City | Doubt |
| --- | --- |
| Algeciras | The pale cliff of Gibraltar is seen nearly edge-on from here. The southern summit is the highest |
| Amiens | The Somme leaves to the north-west |
| Annecy | The bow of the Palais de l'Isle really points up the canal |
| Bern | The Kornhaus bridge is swung round, the clock tower turned by 70° |
| Brest | The Penfeld lies to the left of the castle |
| Bytom | Place of the Krystyna shaft |
| Famalicão | The town lies at 15°, Landim at 57° |
| Foggia, Huelva | Several distant places |
| Göttingen | June sun at 310°, St James's at 345°, Plesse at 16° |
| Ingolstadt | Hops grow south of the city, not here |
| Lausanne | Height of the castle |
| Leiden | The nave of the Hooglandse Kerk is too low |
| Lleida | The Paeria may turn its front to the square |
| Maastricht | The fort lies nearer to 212° |
| Pécs | The theatre stands east of the mosque, Tettye at 12 to 18° |
| Pitești | Monastery at 334°, church at 311° |
| Rhodes | The gate with the round towers faces away from the viewer |
| Salerno | Castle hill 263 m high, station at 316°, Vietri at 281° |
| Stara Zagora | The theatre opens to the east, the lake lies in the west |
| Tours | The dance café belongs on the south bank |
| Würzburg | The Käppele lies nearer to 180° |
| Zielona Góra | The half-timbered church and the tower of the wall are probably swapped |

## Tried and dropped

* **Tables of texture sizes by hand,** one row per city. They were out of date as soon as a scene changed. The packer now measures what each part needs.
* **Four previews at once.** The computer began to swap. Three run well.
* **Two bakes at once.** Each Blender process reserves about 7 GB of graphics memory, whatever the size of the picture, and renders fail when it runs out.
* **Compressing Blender's finished PNG files again.** They are already at the highest level, and a second pass gains nothing. The packers' own lossless renders did gain: 4.59 GB for 253 scenes in 78 minutes, by writing them at level 9 instead of 1.
* **A second layer of water** for the bend in a reflection at night in the offshore scene. The slope in use is the steepest that does not fold the picture, and the fault is small.

## Working on a Mac

* **Keep the computer awake.** Bakes only creep on while it sleeps, and their measured times are worthless. This cost four days.
* **Space.** Blender writes about 10 GB of compiled shaders a day into its cache folder. A bake leaves 400 MB. The queue pauses when less than 5 GB are free, and `tools/studio/tidy.py` removes what can be made again. Files on the stage that equal those in the app can be turned into APFS clones (1.6 GB for 3,724 files).
* **Studio models** are written as `.glb.xz` instead of `.glb.gz`. The same bytes take 44 to 48 % of the space (7.14 → 3.46 GB).
* **"Insufficient Memory" from Metal** means that too many processes render at once. A machine with 32 GB has room for one bake and one preview. `tools/render_memory.py` lets previews take turns there and on the processor, and repeats a render that ran out of memory.
* **Never edit a scene or a shared file while it is being baked.** The worker reads shared files again for every scene. Replace several changed files in one go.
* **Compare at the same lens.** The pictures of `preview_scene.py` use the standard lens, about 1.24 times larger than the widest framing on the comparison sheets.
