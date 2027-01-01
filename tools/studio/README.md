# Studio helpers

Small scripts that check, bake and publish the scenes. They build on `tools/preview_scene.py`, `tools/scene_queue.py` and the packers. How to draw a scene is in [drawing.md](../../docs/scenes/drawing.md), how both renderers work in [HILLSIDE.md](../HILLSIDE.md), the gallery and the status page in [viewer/README.md](../../viewer/README.md).

Run them from the repository root. `--help` prints what a script is for, how to call it and how to read its output.

For rendering and full visual checks, use Python 3.10 or later with NumPy, SciPy and Pillow 11.3 or later, `blender` on the `PATH` and a C++ compiler for `phone.cpp`. On a Mac use `xcode-select --install` for the compiler. The original Mac workflow uses Blender 5.3. `release.py` runs the Android tests, which need a JDK and the Android SDK.

The Windows workstation uses Blender 5.2 LTS. Put `blender.exe` on the path, set `$env:PYTHONUTF8='1'` and run the first phone check in an x64 Visual Studio Developer PowerShell with `cl.exe` available. The check compiles a local DLL under `build` and reuses it until `phone.cpp` changes. Queue locks, the Gradle wrapper and the priority of background recompression follow the host OS. The shell scripts below remain for Unix shells.

Check [the live queue](http://127.0.0.1:8765/status) before starting a worker. With a free Windows workstation, `python tools/scene_queue.py run --overlap` prepares both city cameras and maps surfaces while lighting runs. On a MacBook keep `python tools/scene_queue.py run` for Metal. See [throughput and GPU memory](../../docs/scenes/throughput.md) for measurements, the optional `--stagger` experiment and how to compare runs.

## Review a batch

Start here on an existing checkout. Run the commands from the repository root. They work with the app's packs, staged scenes and the shared Alpine folder. The reports, saved copies and images stay under `build/studio`.

1. **Check what is running.** `python tools/studio/brief.py` gives the current CPU and GPU stages, pending count, recent completions per hour, estimated finish when there is enough history, free disk, available telemetry, exceptions and log paths. It reads the same queue files as [the live page](http://127.0.0.1:8765/status), including independent batches. The web server can be off. Use `--limit 10` for a longer list or `python tools/studio/brief.py krakow klaipeda` for the local findings and saved notes on two scenes. A script alone never means its geometry is ready.
2. **Get notified.** `python tools/studio/brief.py --next 3 --timeout 1800` prints the initial summary and then only new completions or failures. It exits after three results, on the first failure (exit 1) or after 1,800 seconds (exit 2). Use `--follow` for a terminal left open, or append scene IDs to limit which new events count. It watches local queue file replacements using the optional `python -m pip install watchfiles`. Without it, a small timestamp check is used. No messages leave the checkout. Neither mode touches jobs or marks work reviewed.
3. **Keep a reference if needed.** The current app serves as the before view while a bake is on stage. Before replacing the app copy, `python tools/studio/compare.py --save bridges bonn ghent` preserves those two scenes in `build/studio/before/bridges`. Use a fresh name for each baseline. The folder uses the stage layout, including for cities in packs.
4. **Screen the exceptions.** `python tools/studio/screen.py --stage bonn ghent` runs or reuses the full acceptance checks. It checks required assets, camera and grid dimensions, triangles and indices, masks, size growth, per-camera lighting, framing, lost geometry, variant discrepancies and the existing edge, gap and paint checks. For a fast first look use `--quick`. For a fresh checkout, `python tools/studio/screen.py --app --assets all` checks the installed asset files without a C++ compiler, Blender or a bake. For the app after publication, pass `--app --against build/studio/before/bridges`. Use `--fresh` to repeat a full check after changing the checks themselves.
5. **Look at the artwork.** `python tools/studio/compare.py --name rivers bonn ghent` writes `build/studio/compare/rivers/index.html`, a contact sheet per four scenes and clickable full-resolution pairs. Open the HTML file directly. The left image is the reference. Use the arrow keys, Actual size and Escape. The standard views are portrait by day, landscape at evening, portrait at night and a tilted last tab. The first two reported spots with coordinates get enlarged crops at the reported pose where available. For a specific detail pass `--zoom bonn:wide:0.71:0.48`. After publishing use `--app --before bridges`. Use `--lights dawn,day,evening,dusk,night` for both cameras at every light, `--pixels 2400` for more detail or `--paintings` to compare the lighter renderer. These are static views. Check motion, the real app overlays and animated elements such as turbine rotors separately.
6. **Leave the handoff.** `python tools/studio/record.py bonn` reads the goal, change, remaining weakness and next step. `python tools/studio/record.py bonn --intent "Keep the bridge clear against the hills" --weakness "The far bank meets the pier at full tilt" --next "Check the last tab"` updates only those fields. The existing studio note supplies the change unless you give `--changes`. Use `--open` to find unresolved notes. These short entries travel in [records.jsonl](../../docs/scenes/records.jsonl). They do not change queue or publication status.

Full checks write the familiar board and text file and a structured verdict in `build/studio/screen/stage/ID.json`. App and saved copies get their own folders. `fail` means that an input or a check failed. `review` asks for a closer look. `clear` means no substantial issue was detected. The report retains small findings as notes. For instance, growth over both 64 kB and 3%, a triangle count change over 20%, or a skyline shift over 5.5% of the frame merits inspection. The comparison is with the prior version, so deliberate camera changes can trigger a warning. `--strict` gives review flags a nonzero exit too. Reports are invalidated when the files change. After compressing or repairing a model on the stage, repeat the check before publishing it.

Use the sheets to choose what to examine closely. Keep the normal review of the framing, architecture, lighting, free orbit, wireframe and motion in both orientations. A checker cannot tell whether the composition is good.

For a gap at a paving joint, fix the adjoining edges first. If two grids have different slopes or spacing, [city_details.py](../city_details.py) has a small `ground_patch` for dry ground. Use `festoon` for a sagging cord with pennants or custom hanging details. [Examples and limits](../HILLSIDE.md#local-city-details) explain the units, clearances and checks. Import the helper only in scenes that use it.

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
# 4. Check again and put it into the queue. Run one worker in its own terminal.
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
