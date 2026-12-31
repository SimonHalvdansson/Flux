# Studio helpers

Small scripts that check, bake and publish the scenes. They build on `tools/preview_scene.py`, `tools/scene_queue.py` and the packers. How to draw a scene is in [drawing.md](../../docs/scenes/drawing.md), how both renderers work in [HILLSIDE.md](../HILLSIDE.md), the gallery and the status page in [viewer/README.md](../../viewer/README.md).

Run them from the repository root. `--help` prints what a script is for, how to call it and how to read its output.

They need macOS or Linux, Python 3.10 or later with NumPy, SciPy and Pillow 11.3 or later, `blender` 5.3 on the `PATH`, and a C++ compiler for `phone.cpp` (on a Mac `xcode-select --install`). `release.py` runs the Android tests, which need a JDK and the Android SDK.

## From an idea to the app

A new city, here `delft`. For a scene that is in the app already, leave out the draft and `--pack`.

```sh
# 1. Start the draft viewer/drafts/delft.json, then write tools/scene_delft.py. Last values: sun_x, and 1 for water
python tools/studio/draft.py <<'END'
delft|Delft|Two churches above the canals|-8.5|1
END
# 2. Look at the drawing, a few seconds per picture (build/previews)
python tools/preview_scene.py delft --phases evening day night
# 3. Run every check, then look at build/studio/sheets/check-delft.jpg
python tools/studio/review.py delft
# 4. Check again and put it into the queue. The worker runs in a terminal of its own, one is enough. 11 to 20 minutes a scene
python tools/studio/finish.py delft --text "New city"
python tools/scene_queue.py run
# 5. Wait for the bake. "round.py 4 90" waits for four, or until 90 minutes after the first one
python tools/studio/round.py 1
# 6. Look at build/studio/sheets/boards-1.jpg and so on and at tabs.jpg. Enlarge what looks odd
python tools/studio/blackcrop.py delft:tall:.40:.55 delft:wide:.15:.95
# 7. Publish what is good, with the tests of the app
python tools/studio/release.py delft --pack nl_hague --say "delft: new city"
# 8. Bring the list of open scenes up to date, free disk space
python tools/studio/opennow.py
python tools/studio/tidy.py 20
```

In step 4 `finish.py` refuses a scene that fails a check. Some older scenes fail one that is newer than they are. Run `review.py` before the change too, and if only the same complaints are left, queue the scene with `python tools/studio/enqueue.py delft "What is new"`.

`release.py` commits nothing. Without `--pack` it names the packs of the same country. During a long queue let `disk_guard.py` run beside the worker.

A small fault in the model often needs no new bake. After a change in `tools/pack_models.py` or after `nearedge.py`, run `sh tools/studio/packstage.sh delft` and `python tools/studio/accept.py delft`, then go on with step 6.

## Conventions

| | |
| --- | --- |
| Which files | A new bake lies on the stage, `build/iteration/stage`, laid out like the app. The scripts look there first and otherwise at the published scene. `--stage`, `--app` and `--base FOLDER` choose. |
| A place in the picture | `ID:tall:x:y` or `ID:wide:x:y`, in the phone's frame or in the landscape view, as fractions from the left and from the top. Tabs count from 1 to 3. |
| A point in the scene | `x,d,z` in metres: to the right, away from the camera, up. |
| Output | `build/studio/sheets` for pictures, `build/studio/reports` for the reports and boards, `build/studio/log.md` for what was published. |
| Good or bad | A line that ends in `ok` needs nothing. Many other lines are harmless too, so look at the place before you change anything. |

## The scripts

**Drawing**

| | |
| --- | --- |
| `draft.py` | Starts drafts of new cities |
| `look.py` | The previews of a scene side by side |
| `frontsheet.py` | A redrawn foreground beside the old one |
| `where.py` | Where objects of the scene stand, by name |
| `spot.py` | Where points of the scene land on the phone |
| `pick.py` | What lies under a place of the picture, from front to back |
| `facesat.py` | The faces around a point |
| `suns.py` | Where the low sun stands, and values to try |
| `skyrow.py` | Changes sun, depth or tree rows of a scene that is in the app |
| `landfit.py` | Is open ground named so that the baker takes it for ground? |
| `modelsize.py` | How many triangles the phone's model will have |
| `folded.py` | Four-sided faces that fold over themselves |
| `fingerprint.py` | Does a change to a shared module alter other scenes? |
| `review.py` | All checks before a bake, and one sheet |

**Queue**

| | |
| --- | --- |
| `finish.py` | `review.py`, then `enqueue.py` and `mix.py` if all is ok |
| `enqueue.py` | Puts a scene into the queue and marks it ready |
| `mix.py` | Sorts the queue, new cities first |
| `round.py` | Waits for bakes, runs `accept.py` and lays out the sheets |
| `restart_worker.sh` | Restarts the worker between two bakes after a change in `scene_queue.py` |
| `disk_guard.py` | Runs `tidy.py` whenever the disk gets full |

**Checking a bake.** `accept.py` runs the nine checks that follow it, and `lasttab.py`.

| | |
| --- | --- |
| `accept.py` | Model against painting in all lights, a board, and every check |
| `edgetest.py` | Does the model cover the lower edge on every tab? |
| `leaffold.py` | Tree cards that fold over between the tabs |
| `holesea.py` | Sky below the first row of water or ground |
| `holes.py` | Sky that shines through a gap where a wall should be |
| `missing.py` | Lost panes and other patches that differ from the painting, cities only |
| `patchgap.py` | The same in larger patches, for every scene |
| `darkgap.py` | A distance that turns dark on the last tab |
| `veils.py` | Is smoke and spray as dense as in the painting? |
| `blackwhy.py` | Black specks in the painting, and the faces that cause them |
| `lasttab.py`, `tabs.py` | The last tab with the phone tilted, one scene or several on one sheet |
| `boards.py` | The boards of several scenes, three to a sheet |
| `blackcrop.py`, `zoomin.py` | Close-ups: model beside painting, or the model alone on any tab |
| `floating.py` | Things in the sky that do not reach the ground |
| `barewhere.py`, `groundat.py` | The ground behind a bare edge, or under any place on any tab |

**Repairing without a new bake**

| | |
| --- | --- |
| `packstage.sh` | Packs the passes of a bake again |
| `nearedge.py` | Stretches ground and water that end too soon below the picture |
| `masks.py` | Exports the motion masks again after a change of `water` in the catalog |
| `rebuild.py` | Can the model of a published city be baked alone? |

**Publishing and upkeep**

| | |
| --- | --- |
| `release.py` | Copies, registers, tidies up, tests and logs |
| `opennow.py` | Writes the table of open scenes into [docs/scenes](../../docs/scenes/README.md) |
| `overview.py` | All scenes on a few sheets, in one light |
| `tidy.py` | Frees disk space, only with files that a bake can make again |
| `clones.py` | Lets the stage share the space of equal published files (APFS) |
| `repack.py`, `repack_models.py` | Store the lossless paintings, or the studio's models, in less space |

`common.py` holds the paths and small helpers, `phone.py` and `phone.cpp` draw a packed model the way the phone does.
