# Scenes: where things stand and how to go on

Flux shows 347 landscapes, including 326 cities, 13 energy scenes and 8 houses. A Blender script draws each of them, Cycles lights it at five times of the day, and the app shows it as a painting or as a 3D model. Start here to change a scene, add one or repair one. See the [1 January 2027 review of 154 scenes](log.md#154-scenes-revisited) for the latest changes and measured sizes.

[What to read](#what-to-read) · [Open work](#open-work) · [Change a scene](#change-a-scene) · [Add a city](#add-a-city) · [Rules](#rules-that-are-easy-to-break) · [Known flaws](#known-flaws) · [Missing cities](#cities-that-are-not-in-the-app) · [Facts](#how-reliable-the-facts-are) · [Checks](#checks) · [Working files](#working-files)

## What to read

| Question | Answer |
| --- | --- |
| How do I draw a scene? | [drawing.md](drawing.md) |
| What should a city show? | [cities.md](cities.md) has directions for 316 cities, [research](research/README.md) has facts with sources for 184 |
| Why is something the way it is? What was tried, what went wrong? | [log.md](log.md) |
| How do cameras, light, both renderers and their files work? | [tools/HILLSIDE.md](../../tools/HILLSIDE.md) |
| Which script checks, bakes or publishes? | [tools/studio](../../tools/studio/README.md) |
| How do I look at scenes and follow the bakes? | [viewer/README.md](../../viewer/README.md) |
| What was the goal of a scene, what changed and what needs a closer look? | `python tools/studio/record.py ID` combines [the per-scene notes](records.jsonl) with the latest studio change. |
| How should I run the queue on the workstation or a MacBook? | [Scheduling and measured throughput](throughput.md) |
| Which cities does Google Play deliver, and how? | [scenes/README.md](../../scenes/README.md) |

The studio shows everything at once: `python viewer/serve.py`, then [the gallery](http://127.0.0.1:8765/) and [the status page](http://127.0.0.1:8765/status).

## Open work

<!-- open:start -->
For the current workstation run `python tools/studio/brief.py`. The queue and pending reviews are local to each checkout. For unresolved artistic notes on any machine use `python tools/studio/record.py --open`.
<!-- open:end -->

Beyond the queue, the most useful things to do are the [known flaws](#known-flaws), the [doubts in the log](log.md#doubts-that-remain) and the [missing cities](#cities-that-are-not-in-the-app).

## Change a scene

Start with `python tools/studio/brief.py ID` and the [batch workflow](../../tools/studio/README.md#review-a-batch). Leave existing workers running. On Windows the measured schedules are in [throughput.md](throughput.md). On a MacBook use the ordinary worker. If a bake is still running, `python tools/studio/brief.py --next 1 ID` prints its completion or failure once, including the log path.

Before publishing, run `python tools/studio/screen.py --stage ID` and `python tools/studio/compare.py ID`. Open `build/studio/compare/current/index.html` to see the old scene on the left and the candidate on the right. Inspect the flagged areas, the whole composition, all lights, and both orientations in the studio. Small differences may be intentional, especially moving water, reflections and steam. A clear report still needs visual review.

Update the short record with `python tools/studio/record.py ID --intent "..." --weakness "..." --next "..."`. Keep sources and longer decisions in the city directions or the log. Clear resolved fields with empty strings and leave deliberate artistic tradeoffs recorded. Every scene can be queried, including scenes that only have a studio note so far.

The commands are in [tools/studio](../../tools/studio/README.md#from-an-idea-to-the-app). In short: edit `tools/scene_ID.py`, look at it with `preview_scene.py`, check and queue it with `finish.py`, bake with `scene_queue.py run`, look at the sheets of `round.py`, publish with `release.py`. The app always holds a complete set, because a bake waits on a stage until it has been looked at.

Some older scenes fail a check that is newer than they are. Run `python tools/studio/review.py ID` before the change as well. If only the same complaints are left afterwards, `python tools/studio/enqueue.py ID "What is new"` queues the scene without the checks.

The older single-worker timings below are rough planning figures. With overlapping jobs on the Windows workstation, [the measured batches](throughput.md) delivered about 17 to 23 cities per hour before the final encoding jobs drained. A single city takes longer than the interval between completions.

| What changed | What to do | Older serial runs |
| --- | --- | --- |
| The drawing or its light | Full bake: `python tools/studio/finish.py ID` | 11 to 18 min |
| Only the baker, or the 3D model can gain | `python tools/scene_queue.py add ID --surfaces` | 7 to 10 min |
| Only the packer, or a small fault in the finished model | `sh tools/studio/packstage.sh ID` | 1 to 2 min |
| A shared module such as `city_kit.py` | `python tools/studio/fingerprint.py` names the scenes that change | |

**Commit pictures once, in their final form.** Git keeps every version of them for good, 5 to 10 MB per city and bake. Collect bakes on the stage, repair what needs it, and commit when the round is finished. GitHub refuses a push above 2 GB.

## Add a city

* **Göttingen** is drawn and checked. `python tools/studio/finish.py gottingen` queues it and `python tools/scene_queue.py run` bakes it. After a look at the sheets of `python tools/studio/round.py 1`, `python tools/studio/release.py gottingen --pack de_hanover` takes it into the app.
* **Twelve more have directions**, see [below](#cities-that-are-not-in-the-app). Their drafts in `viewer/drafts` hold the sky and the framing. Draw `tools/scene_ID.py` as [drawing.md](drawing.md) says.
* Remove `paused` from `viewer/roadmap.json` when the list goes on. The status page shows that note.
* New cities belong into a pack. There may be 100 packs, and there are 92.

## Rules that are easy to break

* **Water needs the same answer in four places:** the material name, `"water": true` in the catalog, `hasWater` in `AppearancePreferences.kt`, and the first channel of `motion.mask`.
* **Two visible faces in one plane bake black.** Lift one by 4 mm.
* **Paving at two heights less than 17 cm apart is pressed into one plane** in the model. Exceptions are listed in `TWO_LEVELS` in `pack_models.py`.
* **Open ground must be named exactly as in `LAND`** in `model_layers.py`, or it takes texture away from the houses.
* **Ground and water next to the viewer begin at about row 1.07 of the frame,** or the first tab shows nothing there when the phone is tilted.
* **White smoke and spray look too thin in the model.** `VEILS` in `pack_models.py` thickens them per scene.
* **Budget:** 0.6 to 1.1 million triangles in Blender (a few older scenes have up to 2.6), at most 90 lamps, an atlas of at most 2048 × 3584, a phone model below 400,000 triangles.
* **Landmarks** must land between the time card and the chart on the phone, 3 to 97 % across and 32 to 61 % down (`SceneAssetsTest`).
* **Never edit a scene while it is being baked,** and replace shared files in one go. The worker reads them again for every scene.
* **Only baseline 4:2:0 8-bit AVIF is safe on Android.** The packers write nothing else.
* **Tight skies:** do not lower `Sky.depth` in Palma, Utrecht, Mannheim, Łódź, Gdańsk or Graz (at least 1.466).

In the oldest scenes (alpine, city, hydro, beacon, vineyard, polder, tuscany, loch, azulejo, energy) black areas in the painting files are not faults. Another layer covers them.

## Known flaws

Check the [per-scene records](records.jsonl) first. `python tools/studio/record.py --open` lists the remaining notes. The most recent full bakes of Loures, L’Hospitalet and Seixal pass all 72 edge checks each. Their repairs survive a rebuild, including the right edge at Seixal. Small differences remain in the red hotel fins, the cobbles across the water and some narrow reflections.

The low sun positions listed below were revisited. Both lights now pass the framing check, including the gap between the cards in Bari and Cartagena. Use `python tools/studio/suns.py ID` after changing a skyline or camera.

<details>
<summary>Earlier review before the 31 December and 1 January revisions</summary>

These are earlier measurements for comparison. Pixel counts refer to the 3456 px wide lossless render. "Full tilt" means the outermost tab with the phone tilted as far as it goes.

| Scene | What can be seen | How to repair it |
| --- | --- | --- |
| Maastricht | 162 px black where two planks of a boat meet, 128 px of gaps | Separate the planks |
| Salerno | 123 px of gaps at the mountains, 25 px bare at the edge | |
| Leiden | Dark slit at one neck gable. The towering clouds look a little like mountains at night. | |
| Haarlem | Slits at the neck gables, fainter in Breda, Nijmegen and Groningen | |
| Nantes | 2,156 px at the timber bridge | |
| Miskolc | 271 px in a rowing boat | |
| Zielona Góra | The glass of the palm house is clearer in the model than in the painting | |
| Hospitalet | 402 px between slats | |
| Turku, Geneva | Small patches that differ from the painting | |
| Karlsruhe | On the outermost tab the fields behind the forest lie in its shade and look like a grey-blue river | Carry the fields on above the forest floor, full bake |
| Sundsvall | Water under the bridge is lighter than around it | |
| Gdańsk | Light flecks | |
| Białystok, Bordeaux, Bydgoszcz, Cluj-Napoca, Constanța, Eindhoven, Espoo, Gelsenkirchen, Gothenburg, Katowice, Lisbon, Lublin, Mönchengladbach, Murcia, Ostrava, Plovdiv, Porto, Rotterdam, Sintra | The low sun stands behind the time card on the phone | `suns.py ID` names a free place, `skyrow.py ID --sun X Z` sets it, then a full bake |
| Cartagena, Marseille | The same behind the price card. Cartagena has no free place | |
| Bari, Barcelona, Iași, Madrid, Naples | The sun touches the edge of a card. Bari has no better place | |
| Athens, Belgrade, Braga, Cascais, Dortmund, Granada, Košice, Lille, Lisbon, Niš, Vigo | The dawn sun stands behind hills or houses, by 60 to 100 % | It mirrors the evening sun, so moving one moves the other |
| Gaia, Würzburg, Stara Zagora | Tile ribs darker, nearest vines softer, dome greyer than painted | |

Bare or black spots of less than about 200 px, only at full tilt or only when enlarged: Albacete (tent interiors by day), Almería, Angers, Annecy, Bern, Cagliari, Elche, Feira, Heidelberg, Jyväskylä, Klaipėda, Kraków, Magdeburg, Marbella, Mülheim, Nijmegen, Perugia, Pitești, Ploiești, Reggio Emilia, Santander, Seville, Solingen, Tampere, Tours, Västerås, Volos, Zaragoza, and the hydrogen, offshore, oil, gas and coal scenes.

</details>

## Cities that are not in the app

| State | Cities |
| --- | --- |
| Drawn and checked, held back | Göttingen |
| [Directions](cities.md) and a draft | Limoges, Mataró, Heilbronn, Zwolle, Wolfsburg, Latina, Győr, Kuopio, Ede, Pforzheim, Fürth, Rybnik |
| Left out as suburbs | Offenbach, Zoetermeer, Ruda Śląska, Giugliano, Peristeri |
| Next in size, below about 125,000 people | León, Opole, Monza, Dordrecht, Metz, Barcelos, Subotica, Lahti, Perpignan, Leskovac, Winterthur, Bergamo, Bruges, Sassari, Tychy, Trento, Reutlingen, Bremerhaven, Besançon, Bottrop, Pescara, Forlì, Rouen |

`viewer/roadmap.json` holds the list by population. Its figures come from tables saved on 22 December 2026. A few are rounded estimates, among them Miskolc and Pécs.

## How reliable the facts are

* 184 cities have research notes with sources. The drawings follow them where they could be checked.
* The other new cities, and all new foregrounds, were drawn **from memory**. Outlines, colours, the number of storeys and compass bearings may be wrong.
* Every city takes liberties to fit a tall phone. Angles are pressed together, some landmarks are moved into view or drawn larger, and houses, boats, markets and festivals in front are invented. [cities.md](cities.md) lists them per city.
* Nobody has compared the later cities with photographs.

## Checks

```sh
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home" ANDROID_HOME=~/Library/Android/sdk
./gradlew :app:assembleDebug
./gradlew :app:testDebugUnitTest
(cd tools && python -m unittest test_pack_models)
```

`SceneAssetsTest` looks at the files and the framing of every scene, `ModelRendererTest` at the 3D models, `ScenePacksTest` at the packs and previews. The tests of the packers need no Blender.

## Working files

`build/` is not in git. **Do not run `gradlew clean` or `git clean`,** which would delete it. A bake can make all of it again, but that takes about 80 hours for all scenes.

| | |
| --- | --- |
| `build/mobile/ID/hill_*.png` | The lossless renders. `python tools/pack_landscapes.py ID` encodes them again, for instance at another quality. Alpine, Tuscany and Azulejo have none. |
| `build/mobile/ID/ID.blend` | The saved scene, from which `--surfaces` lights the model again. It is built from the script if it is missing. |
| `build/models` | Passes of the 3D models. `tidy.py` deletes them once a scene is published, so an atlas can't be encoded again without a bake. |
| `build/iteration/stage` | Finished bakes that wait for a look |
| `build/review` | The 3D models of the studio |

One bake at a time uses the graphics processor. The computer has to stay awake, and the queue waits when less than 5 GB of disk are free.
