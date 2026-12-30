# Scenes: where things stand and how to go on

Flux shows 347 landscapes: 326 cities, 13 energy scenes and 8 houses. A Blender script draws each of them, Cycles lights it at five times of the day, and the app shows it as a painting or as a 3D model. Start here to change a scene, add one or repair one. As of 31 December 2026.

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
| Which cities does Google Play deliver, and how? | [scenes/README.md](../../scenes/README.md) |

The studio shows everything at once: `python viewer/serve.py`, then [the gallery](http://127.0.0.1:8765/) and [the status page](http://127.0.0.1:8765/status).

## Open work

<!-- open:start -->
State of the bake queue on 30 December, 21:36. The [status page](http://127.0.0.1:8765/status) shows the present one.

| Scenes | What | Which | Why |
| --- | --- | --- | --- |
| 2 | Baked, not yet looked at | Antwerp, Münster | Check with `round.py` and publish with `release.py` |
| 12 | Redrawn, full bake | Kaunas, Vienna, Hanover, Palma, Nuremberg, The Hague, Mannheim, Augsburg, Brussels, Helsinki, Poznań, Riga | The script is finished, the app shows the older picture |
| 16 | Sharper 3D model, model only | Madrid, Edinburgh, Amsterdam, Málaga, Warsaw, Thessaloniki, Bari, Bergen, Catania, Graz, Karlsruhe, Ljubljana, Stockholm, Valencia, Valladolid, Vigo | The picture stays as it is |

What is in the app already works in its older version. To leave a scene out, run `python tools/scene_queue.py remove ID`. Its script, sun and tree rows are the new ones, so a later bake picks everything up.
<!-- open:end -->

After that, the most useful things are the [known flaws](#known-flaws), the [doubts in the log](log.md#doubts-that-remain) and the [missing cities](#cities-that-are-not-in-the-app).

## Change a scene

The commands are in [tools/studio](../../tools/studio/README.md#from-an-idea-to-the-app). In short: edit `tools/scene_ID.py`, preview, `review.py`, `finish.py`, bake, look at the sheets, `release.py`. The app always holds a complete set, because a bake waits on a stage until it has been looked at.

| What changed | What to do | Time |
| --- | --- | --- |
| The drawing or its light | Full bake: `python tools/studio/finish.py ID` | 11 to 18 min |
| Only the baker, or the 3D model can gain | `python tools/scene_queue.py add ID --surfaces` | 7 to 10 min |
| Only the packer, or a small fault in the finished model | `sh tools/studio/packstage.sh ID` | 1 to 2 min |
| A shared module such as `city_kit.py` | `python tools/studio/fingerprint.py` names the scenes that change | |

**Commit pictures once, in their final form.** Git keeps every version of them for good, 5 to 10 MB per city and bake. Collect bakes on the stage, repair what needs it, and commit when the round is finished. GitHub refuses a push above 2 GB.

## Add a city

* **Göttingen** is drawn and checked. `python tools/studio/finish.py gottingen` bakes it, `python tools/studio/release.py gottingen --pack de_hanover` takes it into the app.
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

None of these stands out on a phone held normally. Pixel counts refer to the 3456 px wide lossless render. "Full tilt" means the outermost tab with the phone tilted as far as it goes.

| Scene | What can be seen | How to repair it |
| --- | --- | --- |
| Luxembourg | Three turret tops at the right of the landscape view look black in the painting. The 3D model is right. | The turrets are hollow. Put a platform inside each, full bake |
| Stuttgart | Hair-thin dark line between the lawn and the paving | Separate the two faces, full bake |
| Messina | Thin black line at the lower left | End the grid `Stretto di Messina` under the Faro headland, full bake |
| Verona | A street at the far left of the landscape view lies within centimetres of the lawn and turns black at full tilt | Repaired in the script, needs a full bake |
| Maastricht | 162 px black where two planks of a boat meet, 128 px of gaps | Separate the planks |
| Salerno | 123 px of gaps at the mountains, 25 px bare at the edge | |
| Sofia | 275 px black where a roof and its iron ridge lie in one plane. The dawn sun is hidden by Vitosha. | Lift the ridge |
| Leiden | Dark slit at one neck gable. The towering clouds look a little like mountains at night. | |
| Haarlem | Slits at the neck gables, fainter in Breda, Nijmegen and Groningen | |
| Nantes | 2,156 px at the timber bridge | |
| Miskolc | 271 px in a rowing boat | |
| Zielona Góra | The glass of the palm house is clearer in the model than in the painting | |
| Halle | Three wind turbines are very thin | Larger ones are prepared in the script, base `rand.crest(u)` minus .3 |
| Arnhem | A white house stands above the church tower at full tilt | |
| Radom | The right-hand mill is cut by the edge of the phone | |
| Hospitalet | 402 px between slats | |
| Turku, Geneva | Small patches that differ from the painting | |
| Sundsvall, Trondheim | Water under the bridge and under the landing stage is lighter than around it | |
| Gdańsk | Light flecks | |
| Bydgoszcz | The low sun stands behind the time card, as the skyline leaves no other place | |
| Belgrade, Dortmund | The dawn sun is hidden by 60 % and 92 % | |
| Brno, Amsterdam, Trondheim, Warsaw | The evening sun stands on the side where it cannot be, see [the log](log.md#wrong-directions) | Settle the bearing first, then full bake |
| Gaia, Würzburg, Stara Zagora | Tile ribs darker, nearest vines softer, dome greyer than painted | |

Bare or black spots of less than about 200 px, only at full tilt or only when enlarged: Albacete (tent interiors by day), Almería, Angers, Annecy, Bern, Cagliari, Elche, Feira, Heidelberg, Jyväskylä, Klaipėda, Kraków, Magdeburg, Marbella, Mülheim, Nijmegen, Perugia, Pitești, Ploiești, Reggio Emilia, Santander, Seville, Solingen, Tampere, Tours, Västerås, Volos, Zaragoza, and the hydrogen, offshore, oil, gas and coal scenes.

Lyon, Loures and Hospitalet have a small repair in the script and in the finished model. Only the painting still shows the older state. If Seixal is baked in full again, look at the slit in its foreground, which its present model has closed by hand.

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
/bin/sh ./gradlew :app:assembleDebug
/bin/sh ./gradlew :app:testDebugUnitTest
(cd tools && python -m unittest test_pack_models)
```

`SceneAssetsTest` looks at the files and the framing of every scene, `ModelRendererTest` at the 3D models, `ScenePacksTest` at the packs and previews. The tests of the packers need no Blender.

## Working files

`build/` is not in git. **Do not run `gradlew clean` or `git clean`,** which would delete it. A bake can make all of it again, but that takes about 80 hours for all scenes.

| | |
| --- | --- |
| `build/mobile/ID/hill_*.png` | The lossless renders. `python tools/pack_landscapes.py ID` encodes them again, for instance at another quality. Alpine, Tuscany, Azulejo and Málaga have none. |
| `build/mobile/ID/ID.blend` | The saved scene, from which `--surfaces` lights the model again. It is built from the script if it is missing. |
| `build/models` | Passes of the 3D models. `tidy.py` deletes them once a scene is published, so an atlas can't be encoded again without a bake. |
| `build/iteration/stage` | Finished bakes that wait for a look |
| `build/review` | The 3D models of the studio |

One bake at a time uses the graphics processor. The computer has to stay awake, and the queue waits when less than 5 GB of disk are free.
