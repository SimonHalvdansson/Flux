# Flux Blender scenes · pause and resume guide

**Paused at the user's request on 22 December 2026. Wait for explicit permission to resume before running any bake, preview, export, comparison renderer or queue.** The commands below are for a later session. The user asked to finish only the renders already running, prepare this handoff, then pause.

The original request was to review every 3D scene in the app, improve low-resolution textures, implausible angles and other visible problems, and limit APK growth. The user plans a separate compression pass later. Preserve the existing style, dashboard framing and motion.

[Queue state](#queue-state) · [Scene ledger](#scene-ledger) · [Verification](#verification-record) · [Commands](#resume-workflow) · [Athens](#athens-proposal) · [Nantes](#nantes-audit) · [Local scripts](#local-scripts-and-evidence) · [Next steps](#recommended-order-when-the-user-resumes)

## Read this first

| Area | State at the pause |
| --- | --- |
| Repository | `/Users/simon/Documents/GitHub/Flux`, branch `main`, starting HEAD `0bc683383851cec5eda0a505bb44101c71c46493`. Work is in the working tree. No commit, push or PR. |
| Catalog | All 111 scenes received a visual review and packed-model attention. All 119 `live/mesh.bin` files differ from HEAD. A changed mesh alone does **not** imply a new Blender bake. |
| Fully rebuilt | **29** scenes have both Android renderers, two camera variants, an updated evening thumbnail, studio exports and visual verification. These files are in the app tree. Varna was last. |
| Authored, awaiting delivery | **33** additional scenes have source edits in `tools/`. Bilbao and Florence have saved production work. The other 31 await full bakes. Their app assets still depict the previous design with any applicable mesh repairs. |
| Remaining | **49** scenes have received packed-model work without an installed custom source revision. Athens has a substantial uninstalled proposal. Nantes has a geometry audit. Prioritize further edits by visible need. |
| Workspace size | 2,098 app scene files total 720,063,153 bytes, up 13,578,624 bytes (+1.92%) from 706,484,529. This is the uncompressed asset delta. The last built debug APK predates Plovdiv, Varna and several repairs. |
| Review material | `build/iteration/review.html` is the local before/after slider for all 111 scenes. It depends on adjacent `old/`, `test/` and `review-thumbs/`. It represents the app tree, so Bilbao, Florence and uninstalled proposals are absent from its rebuilt count. |
| Instructions | Read [AGENTS.md](../AGENTS.md), [the art guide](../tools/HILLSIDE.md) and [the studio guide](../viewer/README.md). No Android device or emulator was used or authorized. |

**Protect the local work.** Avoid `gradlew clean`, `git clean` and deleting `build/`. Keep `build/iteration`, `build/mobile`, `build/hillside`, `build/models` and `build/review`. These contain local-only working files. The generated blends, renders and GLBs stay out of version control and Android resources. If moving to a different machine, transfer the working tree including the five new Python files, then copy these ignored folders separately if possible. The [Athens appendix](#athens-source-recovery) preserves the largest uninstalled edit if those folders are lost.

Use `git status --short` before editing. The app tree and `viewer/thumbnails` are the accepted outputs. `build/iteration/stage` mirrors the repository paths for draft packs. Calling `publish.py` below copies files locally into the repository. Nothing in this workflow uploads artwork.

## What was running when the user stopped the queue

The request arrived at 10:22:39 UTC. **All three active Blender jobs and both existing encoders finished.** No new render started and no staged output was copied to the app after the request. At 10:36 UTC the process check showed no remaining render, packer, automatic queue or local studio server. Both queue stop files remain in place.

### Florence · keep the completed portrait

The active landscape portrait job ran for 600 seconds and wrote all five `hill_*.png` exposures in `build/mobile/florence`, together with `florence.blend`, `villa.mesh` and `motion.mask`. `build/iteration/florence-landscapes-portrait.log` ends in `Blender quit`. Its existing encoder completed the seven portrait files and evening thumbnail under `build/iteration/stage` at 10:26:22 UTC. The next wrapper invocation logged `User pause requested. No new Blender invocation started.` in `florence-landscapes-wide.log`. The reported failure for that stage and nonzero batch exit are intentional. The queue stopped before Genoa.

The seven staged files total 2,375,518 bytes. The five 2,304 × 2,438 AVIFs and the 58,252-byte 500 × 686 WebP decoded successfully. The portrait grid has an FLX4 header. Visual acceptance is pending.

After the user resumes work, **start with the wide camera only**. A city has one portrait master containing both crops. The separate wide step supplies its own camera grid and masks. Check for the portrait files first, then run each command only after the previous one succeeds.

```sh
I=build/iteration
S=$I/stage
ls "$S/app/src/main/assets/hillside/florence" "$S/viewer/thumbnails/florence.webp"
python tools/pack_landscapes.py --bake florence --camera wide --destination "$S"
python tools/pack_models.py --bake florence --destination "$S"
python viewer/serve.py --export florence
```

Follow [the staged review](#review-and-accept-a-staged-scene) for Florence. If the portrait encoding alone was lost, `python tools/pack_landscapes.py florence --camera portrait --destination "$S"` repacks the saved PNGs. A change to Florence geometry or lighting requires both camera bakes again.

### Bilbao · keep the full CPU bake

The separate CPU worker used eight low-priority threads. Both camera landscape bakes and the thumbnail finished at 09:14:11 UTC after 2,855 seconds. The environment and all five surface exposures ran as one live-model job. Check `build/iteration/bilbao-landscapes-cpu.log`, `build/iteration/bilbao-models-cpu.log`, `build/iteration/batch-processor-bilbao.log`, `build/mobile/bilbao/` and `build/models/bilbao/`. The outer log ends at `models-cpu start`. The supervisor was suspended to prevent a studio export, then terminated after the encoder exited. Exit 137 belongs to that supervisor.

The final live file was written at 10:35:41 UTC. The inner log records `Baked dusk`, `Blender quit`, all five AVIF sizes and `336 recovered colour samples`. **All 15 app files are staged** (6,820,644 bytes) with a separate 54,734-byte 500 × 686 thumbnail. All ten AVIFs and the thumbnail decoded successfully. Both camera grids have FLX4 headers. The final 1,339,310-byte FLM3 mesh decompressed to the expected length with 322,646 vertices, 152,533 opaque triangles, 14,146 transparent triangles and five matching 2,048 × 3,568 atlases. These are file checks. Visual review and local acceptance are still pending.

After permission, run `python viewer/serve.py --export bilbao` and the staged review for Bilbao. Check the titanium panels and their sharp folded returns, glass, La Salve bridge approaches, tyre contacts, waterline and tree edges. The earlier preview is in `build/iteration/bilbao-modelproof/`. Only if the six `live` files need to be re-encoded and the full model cache still exists, use `python tools/pack_models.py bilbao --destination build/iteration/stage` without `--bake`.

### Athens · one preview pass finished

The active evening **environment** preview ended after the flowers pass and `Blender quit` in `athens-modelproof.log`. The shell that would have started the next surface pass was stopped. The new environment is in `build/iteration/athens-modelproof/`. **Its `charts.npz`, `model_evening.png`, `packed/`, `wide*.png` and `phone*.png` still belong to the previous version.** The old complete proof is safely copied in `athens-beforesocle/`. The older `athens-modelproof-surfaces.log` also belongs to that earlier version. Do not combine the two by running the pack step alone.

All 23 evening environment files listed in `view.json` are present. The surface image, chart data and four comparison frames still match the old proof byte for byte. Use [the Athens instructions](#athens-proposal) for the next preview. No production Athens bake was running.

### Queue state

- `build/iteration/pause-pipeline` and `build/iteration/pause-processor` are deliberate stop files. Leave them in place. The normal single-site commands in this guide do not use them.
- `build/iteration/notify_blender` now also checks the GPU flag between stages. The unmodified wrapper is saved as `notify_blender.unpaused`. `pipeline.py` originally checked its flag only between scenes. The processor checks only before a site. Do not assume a stop file interrupts a Blender process already running.
- The previous automatic command contains already accepted scenes. **Never replay its old argument list.** If the user later authorizes queuing, review the desired queue first, move the corresponding stop file aside deliberately and give the helper only new scene IDs. The helper is optional. The normal commands below are safer for partially completed sites.
- The loopback server started for this review was stopped. A later `python viewer/serve.py` will restart it. The studio can invoke Blender on cache misses.
- The time-stamped log `build/iteration/notes.md` has extensive earlier measurements. It is an informal scratch log with superseded instructions, historical queues, session numbers and references to in-memory helpers. This document supersedes its queue and resumption advice. Use the actual shell commands here.


## Scene ledger

Use the exact IDs in [viewer/catalog.json](../viewer/catalog.json). The source is `tools/scene_ID.py` except Alpine. The byte changes below compare each scene’s files in the current app tree with `build/iteration/baseline.json`. They exclude the gallery and cache. “Faces” counts approved missing Blender faces restored to the older packed mesh. “Leaf mask” means a separate opacity repair was accepted. The last column tracks those extra repairs only. Every row already has a changed packed mesh.

### Rebuilt and accepted · 29

Both camera outputs, the five lighting conditions, real-time geometry and thumbnail have been checked. The staged versions and published files matched at handoff, excluding unchanged turbine metadata that the packers do not write. Preserve these results when tackling the remaining work.

| ID | Main changes | App bytes Δ | Extra repairs |
| --- | --- | ---: | --- |
| `alpine` | 5.5° solar array on supports, terrace footings, steps and stone finish. The builder lives in tools/hillside.py. | +510,488 | — |
| `amsterdam` | Continuous sett paving, clearer architecture and canal mooring lines that clear the quay and cabin. | +525,592 | 12 faces |
| `beacon` | Jetty alignment and stringers, shore steps, bollard-mounted life ring, fitted flagstone path. Keep existing foliage. | −283,046 | — |
| `bielefeld` | Castle approach, causeway, threshold and stonework on the slope, revised trees and roof detail. | +955,795 | — |
| `biogas` | Digester shapes and pipe branches, continuous header, safe openings at stair and platform railings. | +491,009 | — |
| `city` | Pedestrian route, bench turnout, crossing and edging, including how they meet the ground. | +534,171 | — |
| `dresden` | Bridge lamp bays and roundels face the Elbe. Corrected rail lengths and detailed greenery. | +499,402 | 1 faces |
| `essen` | Mine track bends, sleeper spacing, tub wheel contact and foliage. | +528,402 | — |
| `gas` | Cooling bank apron follows the rock, with concrete bays, joints, handrails and platform access. | +766,002 | leaf mask |
| `geothermal` | Steam lines meet separators squarely, generator hall and beds turn together, with improved platform clearance. | +323,209 | — |
| `gothenburg` | Tram wheel, rail and overhead alignment, hip seams, glazing and continuous quay surfaces. | +489,056 | 1 faces |
| `hague` | Pond masonry and wet course, dormer sills, slate roofs and shoreline details. | +266,654 | — |
| `helsinki` | Harbour tramway clearance, continuous tracks and quayside setts, pilot boat. Forty Senate Square risers repaired in the packed set. | +373,580 | 66 faces, risers |
| `hydro` | Dam piers and gate geometry, waterfall timing, mask and live shader agree on the transformed drop. | −46,661 | — |
| `hydrogen` | Ladder and tank clearance, brackets and supported platforms, stair and door alignment. | +20,233 | — |
| `krakow` | Skylights sit in pitched lead frames with recessed glazing. Adjusted dormers and plant detail. | +620,943 | — |
| `leipzig` | Separate lots and steeple clearances, a deeper skyline, clearer roof and window forms. | +498,355 | 1 faces |
| `lisbon` | Terraced street grades, roof courses, tram rails and collector contact, bridge and hillside planting. | +927,297 | — |
| `lodz` | Street lindens and mill facade. Reinstated the brick backing behind the windows during the second geometry audit. | +354,297 | 24 faces, leaf mask |
| `malaga` | Wall-walk joins and towers, curved masonry courses and fitted district roofs. | +742,274 | 1 faces, leaf mask |
| `milan` | Continuous arcade roofs and returns, paired flues, dormers, lighting and window trim. | +509,486 | — |
| `plovdiv` | Staggered terrace boards fitted to the theatre curve, aligned paving and parallel kerbs through Hisar Kapia. | +441,988 | leaf mask |
| `toulouse` | Fountain paving and inlays, riverside masonry and more detailed trees. | +462,851 | — |
| `turin` | Roof courses follow the pitch, district grid clearance and tram contacts. Also checked night snow in free orbit. | +424,068 | leaf mask |
| `varna` | Gold dome seams and caps, trolley wires and wheels, hill terraces and garden paving. Final pack prioritizes the crossing and fountain. | +1,095,803 | — |
| `vilnius` | Street plots and projecting roofs, stairwell lights, benches and planters. | +705,985 | — |
| `wave` | Foredeck and stairs follow the shell, stiles attach to the deck. Inspected converter and buoy motion. | −491,325 | — |
| `wuppertal` | Station, gable and roof alignment and improved foliage. | +461,168 | — |
| `zagreb` | St Mark’s patterned roof, funicular rails and terminal, promenade cut and terrace levels. | +581,418 | — |

### Edited source awaiting delivery · 33

Start by validating Bilbao and completing Florence. The rest are in the previous intended order. This list is a record, **not an active queue**. A “proof” means `build/iteration/ID-modelproof/phone0.png` exists locally, sometimes from an earlier design iteration. Other previews and geometry logs are in `build/iteration/`. A blank proof column says nothing about whether an earlier inspection occurred.

| ID | Work already in source and what to inspect | Local packed proof | Extra repairs on current app version |
| --- | --- | --- | --- |
| `bilbao` | Staged on CPU. Curved titanium shading, panel laps, bridge slopes, vehicles, glazing, tree clearance and river edges. | yes | — |
| `florence` | Portrait staged. Bell lip, clapper, straps and axle supports, villa and hill clearances. Reuse the saved portrait. | — | — |
| `genoa` | Sloping boat, seats and launching timbers, awning supports, bedded rock and coastal block spacing. | — | — |
| `rotterdam` | Erasmus Bridge cable sleeves and anchors, glazing reveals, approach and continuous Boompjes walk. | — | — |
| `valencia` | Compass rose, rib and pendant positions, smooth architectural shells, palm and reflection allocation. | — | — |
| `lyon` | Cable ferrules, pitched dormers with valleys and cheeks, eaves, river reflections. | — | — |
| `vienna` | Gallery hips and villa attics, palace paving, roses, box hedges and tree placement. | — | — |
| `zurich` | Common quay datum for landings and steps, launch hull and strakes, Limmat reflections. | yes | — |
| `edinburgh` | Mitred sandstone tenements and roofs, pitched dormers, Castle Rock and Grassmarket paving. | yes | — |
| `madrid` | Manzana boundaries, traffic and pedestrian clearances, rooftop garden, corrugations and boulevard surface. | yes | — |
| `berlin` | Moving train and rail contacts across the bridge, tree lanes, riverside paving and reflections. Check the full animation. | yes | — |
| `poznan` | Fixed a dormer coordinate that overwrote a building position. Rebuilt diagonal street plots, terraces, planted slopes and pantiles. | — | — |
| `dortmund` | Stadium stays and pylon connections follow the roof. Check all 24 attachment points, crowds and cycle path. | — | — |
| `nice` | Continuous dome and ribs, beach, breakers and promenade, tree and shore detail. | yes | — |
| `seville` | Radial clay roof joints and eaves, stair and bridge profiles, people, garden, carriage and wheel contact. | yes | — |
| `bratislava` | Tower and chancel roof clearances, different street and quay bearings, planted slope and trail. | yes | — |
| `brno` | Curved track, garden and old-town grids, roof clearances and tiling of the circular plaza. | yes | — |
| `aarhus` | Wedge treads, outside rails and ramp landing, terraces and museum forecourt, planted plots. | yes | — |
| `bucharest` | Lead dome and ribs, portico and shops, curved road, traffic, trees and Athenaeum paving. | yes | — |
| `prague` | Connected arch landing and stairs, quay wall, townhouses, bridge, paving and vegetation allocation. | yes | — |
| `hanover` | Sloped dormer sills and valleys, path along the lake, bridge levels, reflections and tree clearances. | yes | — |
| `marseille` | Curved sails, stays and moorings, sloping foundations, promenade clearance, port and hillside. | yes | — |
| `antwerp` | Station vault springs from piers, aligned glazing and dormers, tram lines, shops and street trees. | yes | — |
| `lublin` | Clock hands, street corners, paving inlays, fountain strips and groves. | yes | — |
| `sintra` | Palace and bastion foundations against fine and mobile terrain, path feet, rock shelves, slope and forest resolution. | yes | — |
| `belgrade` | Patinated dome and roof detail, path contact, far bank and water extent. Check for a second horizon at tilt. | yes | — |
| `frankfurt` | Reserved cathedral and tower plots, bridge bearings, piers, river embankments, promenade and pedestrian paths. | yes | — |
| `bremen` | Clock, roofs and dormers around the bend, skylights, lamp and porch alignment, market paving. | yes | — |
| `warsaw` | Street infill, foundations, dormers and paving. Preserve tree crowns across depth slices. Avoid the old alpha trial. | yes | — |
| `novisad` | Separate bridge approaches and landings, terrain and tree levels, water terminated inside the wooded ridge. | yes | — |
| `espoo` | Rounded granite shoulders, revised tree distribution, grounded bench and paths. Keep the 1,360-row chart budget. | yes | leaf mask |
| `oslo` | Folded opera roof, glass fins and diagonal coping, quay courses, office clearances. Keep the smaller 1,536-row proof setting. | yes | — |
| `barcelona` | Graded streets, planting, flat and pitched terracotta, rooftops, harbour and true-depth beach, piers and sea. | yes | 48 faces, leaf mask |

For Barcelona the final source and instrumented proposal matched byte for byte in the two geometry JSON files under `proposed/` and `proposed/match/`. The plan check found no overlapping footprints among 1,268 blocks and no flagged problems on 1,012 rooftop parcels. It also checked 92 foot contacts, 464 tyre contacts, 1,125 trees and 120 lamps. Inspect `barcelona-coast.jpg` and `barcelona-modelproof/wide2.png` for the corrected shoreline. Barcelona’s layers, tree rows, ground bands and density settings are **already installed**. Warsaw, Novi Sad, Espoo and Oslo were also promoted from `proposed/`. Do not copy their old scratch sources back over the edited files.

### Reviewed with existing light maps · 49

These have app-side improvements without an installed custom Blender source change. A new source edit still needs both bakes. Some can stay as they are if the existing repairs look good. Athens and Nantes are documented below.

| ID | Catalog name | App bytes Δ | Extra repairs |
| --- | --- | ---: | --- |
| `alicante` | Alicante | +3,167 | 34 faces, leaf mask |
| `athens` | Athens | −15,068 | 11 faces, leaf mask |
| `azulejo` | Azulejo house | −918 | leaf mask |
| `bochum` | Bochum | +3,847 | 10 faces, leaf mask |
| `bologna` | Bologna | +615 | 24 faces, leaf mask |
| `budapest` | Budapest | +7,474 | 131 faces |
| `bydgoszcz` | Bydgoszcz | +160 | 14 faces, leaf mask |
| `coal` | Coal plant | −13,438 | leaf mask |
| `cologne` | Cologne | +7,108 | 57 faces, leaf mask |
| `copenhagen` | Copenhagen | +4,777 | 1 faces |
| `cordoba` | Córdoba | +3,220 | 71 faces, leaf mask |
| `csp` | Concentrated solar | +6,313 | 289 faces |
| `duisburg` | Duisburg | +2,415 | 18 faces |
| `dusseldorf` | Düsseldorf | +6,204 | 8 faces |
| `gaia` | Vila Nova de Gaia | +4,332 | 44 faces |
| `gdansk` | Gdańsk | +2,770 | 34 faces |
| `hamburg` | Hamburg | +4,927 | 221 faces |
| `loch` | Highland cottage | −497 | 1 faces |
| `london` | London | +6,871 | 28 faces |
| `lund` | Lund | +4,171 | 4 faces |
| `malmo` | Malmö | +5,040 | 26 faces, leaf mask |
| `montpellier` | Montpellier | +6,961 | 8 faces |
| `munich` | Munich | +6,235 | 21 faces |
| `murcia` | Murcia | +7,122 | 37 faces, leaf mask |
| `nantes` | Nantes | +10 | 3 faces, leaf mask |
| `naples` | Naples | +5,897 | 52 faces |
| `nuclear` | Nuclear power plant | −1,028 | leaf mask |
| `nuremberg` | Nuremberg | +2,721 | 16 faces |
| `offshore` | Offshore wind | +595 | — |
| `oil` | Offshore oil platform | −284 | 8 faces |
| `palermo` | Palermo | +7,239 | 39 faces |
| `palma` | Palma | +8,606 | 76 faces, leaf mask |
| `paris` | Paris | +27,838 | 1602 faces |
| `polder` | Floating house | −2,474 | leaf mask |
| `riga` | Riga | +4,683 | 16 faces |
| `rome` | Rome | +3,467 | 2 faces |
| `sofia` | Sofia | −3,546 | 24 faces, leaf mask |
| `solar` | Solar farm + BESS | +7,927 | 49 faces |
| `stockholm` | Stockholm | +7,966 | 18 faces |
| `stuttgart` | Stuttgart | +5,702 | 88 faces |
| `szczecin` | Szczecin | +6,902 | 14 faces |
| `tallinn` | Tallinn | +1,890 | 10 faces |
| `trondheim` | Trondheim | +915 | 27 faces, leaf mask |
| `tuscany` | Tuscan farmhouse | −1,359 | 6 faces |
| `utrecht` | Utrecht | +5,899 | 49 faces |
| `vineyard` | Vineyard house | +1,327 | 3 faces |
| `wind` | Wind farm | −4,749 | — |
| `wroclaw` | Wrocław | +5,782 | 38 faces |
| `zaragoza` | Zaragoza | +4,340 | 36 faces |

The 54 scenes initially reviewed in the studio as packed repairs include all of these 49 plus Warsaw, Novi Sad, Espoo, Oslo and Barcelona. Those five have since received new custom source work. They need a fresh studio pass with the final bakes. For uninstalled work beyond Athens and Nantes, the largest remaining signals in the earlier quality ranking were Munich, Murcia, Palermo, Sofia, Bydgoszcz, Utrecht, Riga, Bologna, Lund and Gdańsk. Confirm with the images. The ranking is historical and includes scenes that have since been edited.


## How the working tree fits together

These changes form a single asset pipeline. In a later commit include the new source files as well as the modified tracked files. At this checkpoint the new Python files are `tools/city_plots.py`, `tools/surface_samples.py`, `tools/test_city_plots.py`, `tools/test_pack_models.py` and `tools/test_surface_charts.py`. Omitting either production module breaks imports.

### Geometry and materials

- `tools/landscapes.py` loads `tools/scene_ID.py` into a shared Blender namespace. `tools/hillside.py` contains the Alpine builder, camera and timeline helpers, and `TreeSpan`. `TreeSpan.finish()` records which leaf and branch faces form a tree so depth slicing can keep them together. `country_homes.Frame.finish_crown` handles merged tree batches, including Barcelona.
- `tools/city_plots.py` supplies `fit_plot`, rotated rectangular reservations through `Plots`, pruning near walls, and a shared tramway alignment for paving, rails, wires and supports. The placement helpers take camera-local metres. `city_house` and `fit_plot` use radians. `fit_plot` needs the deviation relative to the street axis. `country_homes.Frame.child` takes degrees. Mixed bearing conventions were a source of skewed or displaced details.
- `tools/city_kit.py` and `tools/city_districts.py` support more consistent masonry, continuous paving joints, roof courses, trim, skylights, dormers and material details. `tools/civic.py` has ground-aware pedestrian placement and vehicle contact helpers. `tools/country_homes.py` includes the revised street lindens. Keep seed and random draw order stable when comparing designs.
- `tools/model_layers.py` determines which surfaces keep architecture UVs, which use projected ground, water or other layers, and how tree rows split. `ROCKS` assumes closed, consistently wound geometry. A layer change requires fresh matching environment and surface passes. `tools/bake_models.py` implements the captures, tree group handling and site-specific chart budgets. `tools/HILLSIDE.md` documents these choices.

### Mobile textures and mesh repairs

- `tools/surface_charts.py` spends texture space on exposed surfaces in the designed camera range. It preserves source coordinates and smooth corner normals, adjusts for foreshortening, honors material `bake_density`, and selects visible points on tiny faces. A ray hitting the face being tested no longer incorrectly culls that face. This last fix matters on angled roofs and twisted quads. It landed after several early bakes, which is why there was a second geometry audit.
- `tools/pack_models.py` allocates a fixed-size atlas among detailed architecture, ground, water, sky, plants and other layers. `GROUND_BANDS` splits projected ground in metres from the image centre, positive right and down. `SCENE_DENSITY`, `GARDEN_TREES`, `TREE_ROWS` and the per-site chart budget trade background resolution for visible detail. Overlapping gutters, sky edges, crown continuity and water motion all need checking at maximum tilt. The packer also suppresses low-level bake noise before encoding and preserves small architectural features. Leave the broader compression pass for later.
- `tools/surface_samples.py` checks the quantized packed model against matching lightweight reference images across all five lights. It can realign chart insets and reuse existing atlas samples for incorrectly dark static details, with checks for real shadow and foliage. A separate optional foliage repair changes shared alpha. Normal production packing already runs sample recovery when matching reference images are present. `--recover-samples` and `--recover-foliage` modify existing destination meshes in place. Do not blanket-apply either to this working tree.
- The accepted one-off repairs used actual geometry, matched references, all lighting states and before/after checks. The archived proofs include changes that differ from a fresh bake. Do not reapply the old byte patches, reuse their source hashes, or assume the same UVs after a fresh pack. Leave accepted files alone unless a scene changes or a visible regression is confirmed.

### Runtime, studio and tests

- `tools/export_hillside.py` and `app/src/main/java/io/github/simonhalvdansson/flux/ModelShaders.kt` agree on the hydropower waterfall. The dam is scaled by 0.715 around the −1.62 m waterline. The lightweight mask uses the local spillway transform. The shader uses the scaled lip and drop so the fall starts at its lip. Preserve the Kotlin constants with the updated hydropower assets.
- `SceneAssetsTest.kt` and `ModelRendererTest.kt` under `app/src/test/java/io/github/simonhalvdansson/flux/` check the revised Alpine panel geometry and waterfall mask and live geometry. The Python and Blender tests cover packing, plot and track geometry, surfaces, coverage, chart layout and visibility.
- `viewer/export.py` and `viewer/app.js` preserve the actual emission and lamp timelines during orbit, use a smoother handover from baked to live lighting, and correct sky and night appearance. Older caches use fallback behavior. The studio renders the exported high-detail GLB with projected lighting and live WebGL fallback. It does not execute the Android GLES renderer. The mobile mesh checks below are a separate part of the review.

## Verification record

| Check | Result and limit |
| --- | --- |
| Initial review | All 111 thumbnails, wide daylight references, portrait evening models and landscape models at large tilt were reviewed. Baseline images are in `build/iteration/old/` and the sheets and CSVs remain nearby. The automated street survey covers all 90 city IDs, with limited coverage for custom geometry. |
| Legacy UV trial | An early chart alignment trial compared 1,110 view and light combinations. Mean absolute RGB error on affected pixels fell from 12.04 to 11.18. Essen's old night candidate was withheld, then Essen was fully rebuilt. Later bakes supersede these trial results. |
| Original backups | Checked all 2,209 original scene and thumbnail Git blobs against `initial/` where backed up and the unchanged working file elsewhere. All matched the starting revision. There are 727 sparse backups, comprising 698 scene files and 29 thumbnails. |
| App assets at pause | 698 changed app asset files and 29 changed thumbnails. Read and decompressed all 119 FLM3 files, checked the expected stream length and index counts, and checked the atlas limit of 2,048 × 3,584. Maximum total triangles in one current model was 315,058. The 29 accepted staged sets matched the repository outputs byte for byte for every file the packers write. |
| Scene studio | The 29 accepted scenes passed thumbnail and visual inspection in both orientations, with reset, framing, dashboard composition, noon, midnight, motion, free orbit and wireframe. The 54 packed-repair scenes also had a studio pass in their earlier state. All 222 camera caches were exported from scripts, most recently in `studio-emission-all.log`. Later shared and local edits mean that a final fresh all-scene export is still needed. |
| Repair evidence | Reintroduced 3,316 missing faces in 44 older scenes plus 106 faces in seven early rebuilds. The 3,422 total is the sum of approved entries in the `patches/` comparisons. Foliage repair was accepted on 24 scenes covering 26 meshes. The second trim pass also included glazing and preserving shadows beneath leaves. |
| Quantitative comparison | At the **27-rebuild** checkpoint, 219 of 222 camera comparisons improved on the daylight dark-pixel diagnostic. Count fell from 2,191,686 to 1,332,759 (39.19%). The three small increases were Geothermal wide (+13), Wind wide (+12) and Wind portrait (+9). In the 27 rebuilt scenes mean projected sampling improved 25.65% for architecture, 12.42% for ground and 11.32% for foliage. The measurements in `quality-beacon.log` are historical diagnostics. Inspect the latest artwork visually. |
| Tests already run | Latest recorded Python checks passed 20 packing tests and 10 city plot tests. Two Blender visibility tests passed. The last targeted Gradle run passed all 17 tests, 9 in `ModelRendererTest` and 8 in `SceneAssetsTest`, with zero skipped. `build/iteration/gradle-beacon.log` shows `BUILD SUCCESSFUL`. Rerun after outstanding bakes and later source edits. |
| Size already measured | Debug APK went from 752,460,887 to 762,459,836 bytes, up 9,998,949 (+1.33%) at the 27-scene build. The current uncompressed asset delta at the top of this document is newer. A fresh APK measurement is still needed. No final compression pass, full Android unit suite, release build or on-device verification was performed for this checkpoint. |

The dark-pixel diagnostic counts model luminance below 21 against reference luminance above 72 on the visible surface mask. It also picks up true shadow, reflections and small differences in placement. Never replace a genuine shadow just to improve the score. Inspect the largest patches. In particular, keep the old Warsaw foliage candidate out of the app because it cuts a hole through a crown. The lighthouse candidate worsened portrait night and dusk. Varna’s optional test cleared 5,733 texels and improved the aggregate, but some night and dusk results worsened. It was left out. A proposed Polder face was also held back for night quality. Lund retained the shade veto for three long trims under trees.


### Integrity checks without rendering

These are the saved directories as of 10:36 UTC. The two stage rows exclude their thumbnails. These digests let a successor verify a copy on another machine and skip completed bakes. A later intentional edit will change the corresponding digest.

| Directory relative to repository | Files | Bytes | SHA-256 of relative paths and file digests |
| --- | ---: | ---: | --- |
| `app/src/main/assets/hillside` | 2,098 | 720,063,153 | `ee622b20a6fa408e0211990cf6bb64fae4ddbe854e76acc56d202c53614b480f` |
| `viewer/thumbnails` | 111 | 5,532,750 | `5157eebd48da0fcb03007b9c5a74cc33aa5bcc61edbc6ad9446b386e4f8e4fb7` |
| `build/iteration/stage/app/src/main/assets/hillside/florence` | 7 | 2,375,518 | `a15b3d097e5f6b1bef3d3740a2cd3bd84b7e512e40d2a802c708490a434f2ce7` |
| `build/iteration/stage/app/src/main/assets/hillside/bilbao` | 15 | 6,820,644 | `840014c510f6f0463d25f7a79bcf04df5348a45a38dd3d1632109f6a5c224236` |

The staged WebPs in `build/iteration/stage/viewer/thumbnails/` have ordinary SHA-256 file hashes. Florence is `1772ee0925b95bc9276cb344be7a0e45b7e3499c24e675fc8570729816e5ef5f` and Bilbao is `ebeefc9702e07469a36fa6159ddfc79ad0d7274db67e258fd95f286fb301a280`.

```sh
python - <<'PY'
from pathlib import Path
import hashlib

for name in ("app/src/main/assets/hillside", "viewer/thumbnails",
             "build/iteration/stage/app/src/main/assets/hillside/florence",
             "build/iteration/stage/app/src/main/assets/hillside/bilbao"):
    root = Path(name)
    files = sorted(p for p in root.rglob("*") if p.is_file())
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.relative_to(root).as_posix().encode() + b"\x00")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    print(name, len(files), sum(p.stat().st_size for p in files), digest.hexdigest())
PY
shasum -a 256 build/iteration/stage/viewer/thumbnails/{florence,bilbao}.webp
```

## Resume workflow

The following sequences assume the user has asked to resume. Run from the repository root in zsh. Inspect existing work first, including untracked files. Keep the 29 accepted scenes intact.

### Environment and storage

This machine used Blender 5.3.1 on Apple Silicon with Cycles Metal. Python was Miniconda Python 3.13 with NumPy, Pillow 11.3 including AVIF and WebP support, SciPy and Shapely 2.1. The studio needs WebGL 2 and AVIF support. On this Mac the restricted shell needed escalation for Metal, loopback serving and Gradle cache access. Check the log for `Cycles GPU` or an intentional CPU path. Use the repository Android CLI skill if doing Android work, and the in-app browser skill for studio verification.

```sh
pwd
git status --short --branch
df -h .
du -sh build/iteration build/mobile build/models build/review
blender --version
python -c 'from PIL import features; import numpy, scipy, shapely; print(features.check("avif"), features.check("webp"))'
```

Free disk space was roughly 11–12 GiB near the pause. The comparison and scratch directory was about 8 GiB, the saved mobile scenes 7.5 GiB, live working files 2.8 GiB and review cache 4.5 GiB. Keep an eye on available space during long jobs. Some intermediate PNG passes for accepted scenes were already removed after byte comparison. Their published artwork and source blends remain. Do not expect every completed set to repack from cached PNGs.

`python build/iteration/reclaim.py approved` reports potentially reclaimable PNGs without deleting them. Inspect that script and the candidate list before any cleanup. It checks matching staged and accepted files, timestamps and task-owned paths. Do not run its deletion mode as part of this pause. Keep unfinished Florence, Bilbao, Athens and all original references. An external cache path is supported via `viewer/.cache-path` for studio assets only. See `tools/scene_cache.py` for precedence.

### Production bakes from edited source

For an untouched pending site such as Genoa, use the standard packers in order. The explicit destination keeps the result separate from the current app until review. The studio export writes a local cache even when the Android assets remain staged. Check the return status and the end of the log after each step.

```sh
I=build/iteration
S=$I/stage
id=genoa
python -u tools/pack_landscapes.py --bake "$id" --destination "$S" > "$I/$id-landscapes.log" 2>&1
python -u tools/pack_models.py --bake "$id" --destination "$S" > "$I/$id-models.log" 2>&1
python viewer/serve.py --export "$id" > "$I/$id-export.log" 2>&1
```

These default to both cameras. For Florence and Bilbao follow their individual instructions first. The ordinary commands from `viewer/README.md` without `--destination` write directly into the app. Use staging for this work while the old and new artwork coexist. There is no new catalog entry.

- `pack_landscapes.py` saves source projects, FLX4 camera grids, lightweight images and masks. Portrait also produces the WebP thumbnail. Cities use one 2,304 × 2,438 master for both crops with separate camera data. The wide city job can be only a few seconds. Houses and energy sets have independent lightweight exposures. Preserve all five named files including dawn and dusk.
- `pack_models.py` starts one Blender process for the environment and another for surfaces per model, then encodes the FLM3 geometry, shared coverage and five AVIF atlases. Repacking requires matching camera headers. The meshes and atlases belong together. A proof skips production steps such as multi-light tile sorting and halos. It cannot replace production files.
- `tools/model_layers.py` lists `TWO_SETS` for wind, oil, coal, gas, biogas, solar, CSP and geothermal. They need both `live/` and `wide/live/`. `WIDE_SET` uses the wide authored project as the single live source for other non-city scenes. Most cities share a single live model using both frusta. Alpine is special and stores its files directly in `app/src/main/assets/hillside/`, with saved projects under `build/hillside/`. Keep the turbine CSVs untouched.
- The model packer reuses saved blends. `build/mobile/ID/ID.blend` and `build/mobile/ID/wide/ID.blend` take priority over archived blends. Staging applies to the destination files, while the actual saved projects and light passes use shared paths. **Do not run two jobs for the same scene.** A stale blend can match a camera header and still contain old geometry.
- For an encode or atlas-placement change only, omit `--bake` from the relevant command after checking all matching PNGs and `charts.npz` are present. For geometry, materials, lighting or a layer split, do both full bakes. A quick standard evening check is `python tools/pack_models.py --bake --proof "$id"` after the matching projects exist. That uses `build/models/proofs/`. The special proposal workflow below is separate.
- Typical individual city production jobs have taken roughly 20–35 minutes on Metal. Lisbon took about 47 minutes. The background CPU alternative took around two hours per site on this machine. Actual times vary by site. Account for encoder and export time in addition to the Blender log.

### Review and accept a staged scene

With the ignored local helpers available and `id` set to one complete staged scene, run the following. They run the local software model checker and create comparison images. Do not run these during the pause.

```sh
I=build/iteration
id=bilbao
python "$I/finalview.py" "$id"
python "$I/metrics.py" new "$id" > "$I/$id-metrics.log"
cp "$I/test.csv" "$I/$id-test.csv"
grep -h "^$id," "$I/all.csv" "$I/$id-test.csv"
```

1. Inspect `test/ID-wide-all.jpg` and `test/ID-all.jpg` under `build/iteration`. The rows compare the matching lightweight reference and live model, with the third landscape row at large camera movement. Inspect `test/ID-wide-day.png`, `test/ID-wide-far-day.png` and `test/ID-evening.png` against `old/` at full resolution. Look at roofs, rail joints, stair edges, lamps, feet, glazing, tree cutouts and land/water seams. Inspect the new thumbnail in `stage/viewer/thumbnails/`.
2. Check `ID-test.csv` for regressions in `gap`, `darkflat`, `blackchart`, `under`, triangle count and sampling rates. Consider scene importance and visual appearance. `metrics.py new` overwrites `test.csv`. Save each result immediately. Running `metrics.py` without `new` can overwrite `all.csv`.
3. Only after visual approval, copy the set to the working tree and refresh the local comparison page.

```sh
python build/iteration/publish.py "$id"
python build/iteration/review_build.py
```

`publish.py` checks that the current and staged file names match, excludes turbine CSVs, requires a comparison board, saves the first overwritten bytes under `initial/` and atomically replaces each changed regular file. It does not roll back an entire scene if interrupted. Check the output. Never rerun `publish.py samples`. The original bulk migration is already complete.

4. The studio reads reference lighting from the app tree. After local acceptance and export, start `python viewer/serve.py` and open [the studio](http://127.0.0.1:8765/). Reload after exports. Check the evening thumbnail, reset framing, Wide, Standard and Close, the portrait dashboard between the price and chart, noon and midnight, paused and playing motion, free orbit and wireframe in **both** orientations. Reset again. Confirm the transition away from baked light and any site-specific animation. A narrow studio viewport hides the visible triangle counter. Wait for the loading message to disappear and check the actual image. Do not rely on fixed pixel coordinates or the triangle text always being visible.
5. The comparison page treats a generated `ID-all.jpg` as rebuilt, even if a candidate was never accepted. Keep test boards for rejected trials in a separate folder. Validate publication using the actual files and thumbnail.
6. If the scratch review tools are missing, the two repository packers and studio still work. Compare the staged file list with `app/src/main/assets/hillside/ID/`, retain prior copies, update only corresponding files and the one thumbnail, and inspect both renderers with the available checks. Do not place `.blend`, GLB, Three.js or working PNGs into app assets.

### Final checks after the pending work

A shared geometry or exporter change calls for `python viewer/serve.py --export all`. For this work use `--from-scripts` as well to bypass stale saved blends for untouched sites. This regenerates both studio camera caches for all 111 sites. It does not regenerate the Android assets. Complete the targeted Android bakes first so the studio projects the correct lighting.

```sh
python viewer/serve.py --export all --from-scripts
python tools/test_city_plots.py
python tools/test_pack_models.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_surface_charts.py
git diff --check
```

On this Mac the Gradle wrapper lacks its executable bit. Invoke it with the shell. The explicit repeat of the packaging task avoids measuring an older APK. Use the two targeted suites first, then the full unit suite.

```sh
android --version
export ANDROID_HOME="/Users/simon/Library/Android/sdk"
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
export PATH="$JAVA_HOME/bin:$PATH"
/bin/sh ./gradlew :app:packageDebug --rerun assembleDebug :app:testDebugUnitTest --rerun --tests "*SceneAssetsTest" --tests "*ModelRendererTest"
/bin/sh ./gradlew :app:testDebugUnitTest --rerun
python build/iteration/apk.py
```

`apk.py` checks packaged paths and uncompressed lengths against the working tree and reports deltas against `apk-baseline.json`. Run it only against a fresh APK. It will correctly flag the older APK present at this pause. If needed, use `android <command> --help` before unfamiliar CLI syntax. Do not run or control a phone or emulator unless the user explicitly requests device verification. If authorized later, first check `adb devices` and follow the CLI workflow in AGENTS.md.


## Work in progress outside tools

### Athens proposal

The only up-to-date working source is `build/iteration/proposed/scene_athens.py`. `tools/scene_athens.py` is still at HEAD. The current app has the earlier mesh repairs only. Do not rerun `athens_tune.py`, `athens_step.py` or `athens_socle.py` over the latest file. Those scripts generated earlier revisions. `athens_v1.txt` predates the final pedestrian, lamp and vine corrections.

The proposal replaces four separated flights in Plaka with 183 shared cross-sections following the curved street, fitted kerbs and occasional landings. Pedestrian groups sit across the middle of treads. BVH sampling adjusts each pair of feet. Buildings and tavernas reserve rotated plots, trees are grouped and repositioned, and the wall repairs project less from the Acropolis. It adds paving and clearer mortar. Before the final plinth edit, all 87 pedestrians had both feet on the measured surface, with 421 houses, 378 trees and no unintended footprint hits in the obstacle check. The 30 taverna/terracotta overlaps are planter pots on raised terraces.

The last complete preview showed dashed black lines under the Parthenon and dark specks above Odeon arches. The newest source uses `marble_steps` to expose only the tread, with separate risers at the Parthenon and Propylaia. The newest layer override puts the Odeon arcade into the projected ground pass. This last experiment remains **unverified**. Check the stage openings and side walls at full tilt. If they smear or show through, separate the arcade again and retain the useful steps. Inspect the temple base, shadow edges, columns, city in the distance and the transition between the stairs and theatre.

**First action for this local proposal after permission.** Provided the source and overrides are unchanged, reuse the finished environment. Run only the matching preview surfaces process, followed by the scratch packer. These exact commands resolve paths relative to the repository root.

```sh
I=build/iteration
P=$I/proposed
blender -b --factory-startup --python-exit-code 1 \
  -P "$I/proposed_run.py" -P "$P/atlas.py" -P "$I/modelproof_surfaces.py" \
  -- 3657 50 athens metal review > "$I/athens-modelproof-surfaces.log" 2>&1
python "$P/pack.py" athens
```

Check the process exit and the `Baked evening` line before packing. Compare `athens-modelproof/{wide0,wide2,phone0,phone2}.png` with `athens-beforesocle/`. The 0 frames are the base position and the 2 frames are the far tab with tilt. If the geometry or layer assignment has changed since the stop, rerun the environment **first** using the same Blender command with `modelproof_bl.py` in place of `modelproof_surfaces.py` and a separate log. The scratch proof uses a full-resolution projection grid with reduced samples and just the evening light. It is not a production input.

Repeat the geometry audit on the newest revision before accepting it.

```sh
I=build/iteration
P=$I/proposed
blender -b --factory-startup --python-exit-code 1 \
  -P "$P/athens_streets.py" -P "$P/footprint.py" -P "$P/athens_bl.py" \
  -- 1536 27 athens review wide
python "$P/streets.py" athens
python "$P/athens.py"
python "$P/athens_obstacles.py"
```

If approved, compare the proposed file against the tracked base first. Promote only the Athens source and the Athens-specific settings from `proposed/atlas.py`. The scratch module also overrides earlier scenes. Do not install that entire module. These are the latest intended settings.

| Target | Athens addition |
| --- | --- |
| `tools/model_layers.py`, `ROCKS` | `'athens': ('Acropolis • limestone outcrops', 'Acropolis • limestone fragments')`. Both use closed rock rings. |
| `tools/model_layers.py`, `layer(site,ob)` | For Athens return `'land'` for `Plaka • stairway`, `Acropolis • south curtain`, `Odeon • marble cavea`, `Odeon • orchestra approach`, `Odeon • south terrace` and, provisionally, `Odeon • stage arcade`. Use the existing suffix-stripped name. |
| `tools/pack_models.py`, `GROUND_BANDS` | `'athens': (4.1, ((-13.7, 12.4), (23, 76, 23), 1), ((-5.1, 5.1), (25, 66, 25), 1))` |
| `tools/pack_models.py`, `GARDEN_TREES` | `'athens': (21., 18.5, 1.037, 30, 51)` |

The previous completed proof used no arcade override, ground bands `(2.7, ((-16.7,14.8),(26,62,26),1), ((-5.7,5.7),(27,62,27),1))` and tree settings `(21.,19.5,1.046,34,58)`. After installation, run the ordinary tracked-source geometry checks, compare the two `athens-geometry.json` files, then use both official bakes and the studio workflow.

### Nantes audit

`build/iteration/proposed/scene_nantes.py` is an untouched copy of `tools/scene_nantes.py`. No Nantes source adjustment has been applied. The earlier published mesh has three restored faces, a foliage fix and sample corrections. The current detailed plan is in `build/iteration/proposed/nantes.py`, `nantes-props.json`, `nantes-geometry.json` and `streets/nantes.json`. Run `python build/iteration/proposed/nantes.py` to read it without regenerating the geometry.

- The ordinary kit audit saw 315 houses, 80 walkers, four significant building collisions and three walkers below the battlement surface. The custom audit added the half-timbered buildings and street furniture. It reported 328 building footprints, 184 trees and 85 candidate contacts. Of these, 69 were house/house, 11 house/tree and five other contacts. Check the actual geometry and elevation before interpreting every small plan intersection as a defect.
- The largest overlap is Rue Prémion.008 against Cours Saint-Pierre.064 near camera-local (21.74, 27.67). Two more involve Bouffay • pans de bois.003 at castle-local (−24.12, −42.38) overlapping the row behind. Reserve corner buildings and the cafe terraces before infill, use `fit_plot` at frontage turns and keep roof overhangs inside the lot. The left group of striped awnings deserves a close look.
- A bench at local (−16.37, −29.87) shares space with a trunk. A lamp at (−22.62, −37.86) is inside a timber house. Other checks found a lamp/tree contact, a doubled tree and a cafe visitor at the edge of a terrace. Add `TreeSpan` to the custom lime batches if the tilt test shows crown splitting.
- The towers at the end of the rampart have overlapping top surfaces. Check `drum`, the cap and floor around `Tours des Jacobins et du Port`. The three visitors are about 0.049–0.077 m below the visible surface. Align their feet and inspect the bridge, square and garden walkers. The current general helper can take a per-person `ground` sampler.
- For visual improvements try stone courses around the round tower walls and along the rampart, slate courses, bridge masonry and paving. The existing bond projects local X+Y. A cylindrical material can use an angular coordinate with an integer count of stones per revolution, following the examples in `scene_malaga.py` and `scene_bielefeld.py`. Check the seams, windows and tower shadows in both cameras. These material changes have yet to be tested.

After edits to the scratch Nantes copy, refresh the plan with `blender -b --factory-startup --python-exit-code 1 -P build/iteration/proposed/nantes_streets.py -P build/iteration/proposed/footprint.py -- 1536 27 nantes review wide`, then run `python build/iteration/proposed/streets.py nantes` and `python build/iteration/proposed/nantes.py`. Keep the coordinate conversion in `site` and `street`. The castle has its own bearing of 27.1° and origin (−1.367, 1.643).


## Local scripts and evidence

All paths in this table are under `build/iteration/` unless noted. They are ignored by Git. They are practical aids, and some operate on the app tree or overwrite baselines. Read each script before rerunning it. No previous chat helper, browser handle or command session ID is required.

| Files | Purpose and cautions |
| --- | --- |
| `notes.md`, `batch-one.log`, `batch-two.log`, `batch-three.log`, `batch-four.log`, `batch-processor-*.log` | Chronological evidence, including deliberate queue retirements. The accepted list above takes priority over an old batch result. |
| `initial/`, `old/`, `baseline.json`, `apk-baseline.json`, `baseline-quality.csv`, `all.csv` | First overwritten copies, initial comparison frames, asset lengths and initial diagnostics. `initial/` is a sparse backup. Untouched files are in the original Git revision. Do not execute `overview.py` or `live.py` as standalone baseline generators here. |
| `stage/`, `test/`, `review.html`, `review-template.html`, `review_build.py` | Staged app and gallery files, preview boards and offline comparison. In the slider use daylight landscape, portrait evening and far landscape. `ID-comparison.jpg` files provide 34 selected close-ups, including Hamburg, Helsinki, Zagreb, Plovdiv and Varna. Some early crops predate the final repairs. |
| `build.py`, `pipeline.py`, `notify_blender`, `processor.py`, `processor_blender`, `processor_models.py` | Sequential staging driver, GPU pipeline overlapping encoding with the next scene, and CPU driver. Only the pipeline and processor have explicit queue stop flags. `build.py` also understands `ID/models` and `ID/export`. It can continue after a failure, so read per-stage logs. Prefer single commands for recovery. |
| `live.py`, `check.cpp`, `check_oslo.cpp`, `check.dylib`, `osloreview.dylib` | Approximate FLM3 software projection, depth and material-tag checks. The two native libraries are local macOS binaries. `live.py` loads both, including Oslo’s special curtain-wall treatment. This checker omits some animated shader effects and halos. |
| `finalview.py`, `metrics.py`, `publish.py`, `apk.py` | Staged proof boards, diagnostics, protected per-file acceptance and APK accounting. `publish.py` writes the working tree. `metrics.py` can overwrite baseline CSVs. |
| `quality.py`, `quality/`, `quality-report.csv`, `quality-beacon.log`, `followup.py` | Hash-cached daylight comparison for all 222 views. After resumption `python build/iteration/quality.py all` refreshes missing or changed comparisons. `followup.py` uses a hard-coded older subset, so filter out anything already delivered. |
| `skycut.py`, `horizons.csv`, `horizons/`, `discrepancies.py`, `discrepancies/`, `nearby.py` | Tilt limits, skyline and black or bright patches. `nearby.py` expects the before and after mesh to use the same atlas. It is unsuitable for a changed atlas. |
| `streets_run.py`, `streets_bl.py`, `streets.py`, `streets/`, `footprint_check.py`, `plans.py` | Extract standard kit geometry, wheel and pedestrian contacts, rotated footprints, and overlaps. `streets_run.py all` skips existing site JSON. Rerun a single ID after changes. Custom builders, hand-placed structures, roofs, awnings and intentional overlaps need separate checks. |
| `ID_bl.py`, `ID.py`, `ID-geometry.json`, `proposed/` | Scene-specific contact and projection checks. For Barcelona use `proposed/barc.py` and `proposed/barc_terrace.py` on the saved data. For Oslo use `proposed/oslo_offices.py` and `proposed/oslo_facades.py`. Early edit generators in `proposed/` can overwrite more recent versions. |
| `proposed_run.py`, `proposed/atlas.py`, `proposed/pack.py`, `modelproof_bl.py`, `modelproof_surfaces.py`, `modelproof.py` | The proposal launcher substitutes a scratch scene into the project builder. The overrides are active only for that test. Two separate Blender processes isolate the environment and UV surface passes. The software packer creates four preview images. Existing `ID-modelproof/` folders are experimental previews. |
| `verified.py`, `verifiedproof.py`, `verifiedpub.py`, `verified-*.csv`, `daypub.py`, `steps_tweak.py`, `steppub.py` | UV-only trim, daylight and Helsinki stair experiments. Approval scripts check origin hashes and matching geometry. Preserve the accepted working tree. No need to rerun earlier trials. |
| `fogcheck.py`, `fogproof.py`, `fogpub.py`, `foliage/`, `fogcheck-*.csv`, `fogproof/` | Stage a leaf-alpha proposal against the currently installed model and compare five lights and both cameras. For a fresh site run `python build/iteration/fogcheck.py ID`, then `python build/iteration/fogproof.py ID`. Inspect the sheet and all ten records. `fogpub.py` changes assets and refreshes saved views. Repeated CSVs for the same ID can duplicate records and break the ten-row check. Separate historical runs before testing a new bake. |
| `retained_run.py`, `retained_saved.py`, `retained_bl.py`, `retained/`, `patches.py`, `patch_more.py`, `patchcheck.py`, `patchproof.py`, `patchpub.py` | Historical visibility and missing-face checks. The saved version reads authored blends. The other reconstructs city geometry from source. Existing results include 81 ten-view CSVs in `patches/`. The helpers skip some existing files. Old buffers and origin hashes are invalid after any new bake. New bakes already include the self-visibility fix. |
| `reclaim.py` | Dry-run space accounting for completed scenes. Only use after checking the matching stage, export log and accepted assets. |

Rebuild the diagnostic libraries if they are missing on a compatible Mac. The commands compile the local C++ sources and write only the scratch libraries.

```sh
I=build/iteration
clang++ -std=c++17 -O3 -dynamiclib "$I/check.cpp" -o "$I/check.dylib"
clang++ -std=c++17 -O3 -dynamiclib "$I/check_oslo.cpp" -o "$I/osloreview.dylib"
```

For an ordinary edited city, the following geometry-only checks are useful after resumption. Use the site-specific commands above for the Athens and Nantes proposals.

```sh
I=build/iteration
id=genoa
blender -b --factory-startup --python-exit-code 1 \
  -P "$I/streets_bl.py" -P "$I/footprint_check.py" -- 1536 27 "$id" review wide
python "$I/streets.py" "$id"
python "$I/plans.py" "$id"
```

## Recommended order when the user resumes

1. Confirm the working tree and the two staged sets. Start with Bilbao’s export and acceptance checks. Finish Florence from the wide camera. Neither scene has been copied into app assets.
2. Finish the second Athens proof using the saved environment, inspect it and decide whether to promote the source. Pick up Nantes from its existing plan audit.
3. Process the other 31 edited sites with each scene’s matching pair of bakes, thumbnail and exports. Keep the queue explicit. Monitor disk space and actual APK growth at intervals. Keep output files together and check the ledger before declaring a site complete.
4. Revisit the remaining high-priority packed-only scenes as warranted by the visuals. Compare against original frames on disk. Maintain quality where a small UV fix already solves the issue.
5. Export the entire studio from current scripts after shared changes, review the final views, run the tests and measure the final APK. Report the scope of actual verification and any remaining differences. Leave the distinct compression pass to the user’s schedule.

## Athens source recovery

The scratch copy is preferred. The folded patch below is a transport backup for the uninstalled geometry proposal. It applies to `tools/scene_athens.py` at the starting revision. The additional layer and packer settings are listed in [Athens proposal](#athens-proposal). The patch is included only for recovery. Do not apply it on top of the existing proposal.

| File | SHA-256 |
| --- | --- |
| Tracked Athens base | `a80f90ce7fb43dd6218b3adda46ff26be4a392d03bffe2f80cada60ed9144740` |
| Latest candidate | `508635ccc33d9deeb2f8978d69d2d86461c47b9d53c88086ba9cc98e6bb306c0` |
| Local `proposed/atlas.py` at pause | `3c619b07e8cc91ff4d3a6ffd86dfcdc83beee92e6f6ad4a83dec232a81a90a47` |

If the local candidate is gone, run the following from the root with an unchanged base. The recovery patch was tested in a temporary directory and reproduced the exact candidate bytes. Confirm the candidate hash before using it. Recovery of the code alone does not recreate any preview images.

```sh
mkdir -p build/iteration/proposed
awk '/^~~~diff$/{copy=1; next} /^~~~$/{copy=0} copy' docs/blender-scene-handoff.md > build/iteration/athens-recovery.patch
patch -o build/iteration/proposed/scene_athens.py tools/scene_athens.py < build/iteration/athens-recovery.patch
shasum -a 256 build/iteration/proposed/scene_athens.py
```

<details>
<summary>Athens proposal relative to the unchanged scene builder</summary>

~~~diff
--- a/tools/scene_athens.py
+++ b/tools/scene_athens.py
@@ -10,8 +10,10 @@
 from mathutils.bvhtree import BVHTree
 from random import Random
 from city_districts import District
+from city_kit import city_paving
+from city_plots import Plots
 from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
-from hillside import aim_camera, color, foliage, key, lighting, moments
+from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

 incline=9.37
 distance=251
@@ -52,6 +54,9 @@
     brick=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
     brick.inputs['Brick Width'].default_value=w
     brick.inputs['Row Height'].default_value=h
+    # Slightly recessed joints remain legible on the distant curtain.
+    if name in ('Acropolis wall','Poros','Old mortar','Ashlar'):
+        brick.inputs['Mortar Size'].default_value=min(.012,.062*h)
     return m


@@ -68,7 +73,8 @@
 surface('Heathered slope','92934e',.926,texture=('54552b',(.604,.423,.895),.061))
 surface('Myrtle','729037',.911,texture=('384615',(.948,.937,1.172),.046))
 surface('Sunlit path','e0c59e',.722,texture=('ac8567',(4.06,3.74,3.651),.047))
-surface('Traditional cobbles','cabead',.714,texture=('907c6d',(4.31,4.16,4.91),.029))
+city_paving(surface('Traditional cobbles','cabead',.714,
+                    texture=('907c6d',(4.31,4.16,4.91),.029)),.449,.29)
 limestone('Naos','e6cca4','bc8f65',1.81,.748)
 limestone('Acropolis wall','c59d7b','9c7358',.446,.211)
 limestone('Poros','e9c8a2','ad885d',.511,.243)
@@ -108,12 +114,25 @@
     p.block(x,y,z+.982*h,2.201*r,2.201*r,.038*h,m)


-p=city_parts()
-for j in range(3):
-    w=32.268-.697*j
-    L=70.894-.697*j
-    p.block(0,0,.158+j*.354,L,w,.374,'Old marble' if j==0 else 'Pentelic marble')
-p.block(0,0,-.322,71.241,32.746,.77,'Naos')
+def marble_steps(p,base,width,depth,rise,along,across,stones):
+    # Only the exposed tread receives light. Mapping the entire top of
+    # a buried block made its shadow bleed into the outer edge.
+    for i,stone in enumerate(stones):
+        z=base+rise*i
+        w=width-along*i
+        L=depth-across*i
+        if i+1==len(stones):
+            p.block(0,0,z+rise*.5,w,L,rise,stone)
+        else:
+            rings(p,[[(u*a*.5,v*b*.5,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
+                     for h,a,b in ((z,w,L),(z+rise,w,L),(z+rise,w-along,L-across))],
+                  stone,caps=False)
+
+
+p=city_parts()
+marble_steps(p,-.009,70.894,32.268,.354,.697,.697,
+             ['Old marble','Pentelic marble','Pentelic marble'])
+p.block(0,0,-.339,71.241,32.746,.66,'Naos')
 temple(p,'Parthenon • crepidoma')
 long=spacing(17)
 short=spacing(8)
@@ -255,9 +274,11 @@
             slab(t,t+min(.683/L,.153),4.352,summit-.084,.602,.169,'Acropolis wall')
         for j in range(round(L)):
             u=quarry.uniform(.08,.751)
-            z=quarry.uniform(5.691,7.831)
-            slab(u,min(.949,u+quarry.uniform(.39,1.55)/L),z,z+quarry.uniform(.116,.407),
-                 .096,.096,quarry.choice(['Poros','Old mortar','Ashlar']))
+            z=summit-.271-round(quarry.uniform(2.,11.))*.211
+            end=min(.949,u+quarry.uniform(.513,1.414)/L)
+            t=quarry.uniform(.056,.067)
+            stone=quarry.choice(['Poros','Old mortar','Ashlar'])
+            slab(u,end,z,z+.201,t,t,stone)
 p.draw('Acropolis • south curtain',0,0,0)

 # A closed skirt of stratified stone follows the entire circuit, including
@@ -405,8 +426,7 @@
 p.block(0,0,4.879,8.398,5.689,.176,'Pale repair')
 temple(p,'Athena Nike',-86.714,22.398,.021)
 p=city_parts()
-for j in range(4):
-    p.block(0,0,j*.247,20.81-.542*j,21.816-.435*j,.289,'Old marble')
+marble_steps(p,-.1025,20.81,21.816,.247,.542,.435,['Old marble']*4)
 for j in range(6):
     for s in (-1,1):
         y=(j-2.5)*3.379+(.674 if j>=3 else -.674)
@@ -642,6 +662,9 @@
     mist.finish(p,0,0,0)


+sites=Plots()
+
+
 def roofs_on(a,b,d,w0,H,belt):
     x=a
     while x<b-w0*.781:
@@ -649,10 +672,15 @@
         L=w0*town.uniform(.694,.903)
         h=H*town.uniform(.743,1.294)
         style=town.choice(['hip','flat','hip','gable','flat'])
-        belt.house(x+w*.5,d+town.uniform(-.267,.249),-.05,w,L,h,round(h/(w0*.281)),
-                   town.choice(walls),'Whitewash' if style=='flat' else town.choice(roofs),
-                   town.uniform(-.182,.281),style=style,rise=.179*w0,
-                   bays=max(2,round(w/.823)),chimneys=0)
+        X,D=x+w*.5,d+town.uniform(-.267,.249)
+        wall=town.choice(walls)
+        roof='Whitewash' if style=='flat' else town.choice(roofs)
+        rot=town.uniform(-.182,.281)
+        # Leave space for cornices, even where an end building is turned.
+        fit=min(1.,(w+.116)/(w*cos(rot)+L*abs(sin(rot))))
+        sites.reserve(X,D,w*fit+.166,L*fit+.166,rot,fixed=True)
+        belt.house(X,D,-.05,w*fit,L*fit,h,round(h/(w0*.281)),wall,roof,
+                   rot,style=style,rise=.179*w0,bays=max(2,round(w/.823)),chimneys=0)
         x+=w+town.uniform(.312,.733)


@@ -703,8 +731,24 @@
             crowns.face([foot,shoulder-v,end,shoulder+v],wood.choice((green,tip,body)))


+def plant(x,d,z,r):
+    # Leave space at the roots. In the dense districts a tree sometimes
+    # needs to shift slightly along its verge to clear a corner building.
+    for offset in (0.,.33,.68,1.03,1.41,1.83):
+        for i in range(12 if offset else 1):
+            a=pi*.5+i*pi/6
+            u,v=x+offset*cos(a),d+offset*sin(a)
+            if sites.reserve(u,v,2*r+.131,2*r+.131):
+                return u,v,z+grade(v)-grade(d)
+
+
 def olive(x,d,z,h,spread=1,detail=False):
     r=h*.053
+    point=plant(x,d,z,r)
+    if point is None:
+        return
+    x,d,z=point
+    span=TreeSpan(x,d,z,crowns,branches)
     base=Vector((x,d,z-.111))
     fork=base+Vector((wood.uniform(-.09,.078),-.03,.314))*h
     branches.tube(base,fork,r,'Bark',.629*r,n=6)
@@ -720,9 +764,15 @@
         branches.tube(joint,end,r*.251,'Bark',r*.093,n=4)
         rr=wood.uniform(.141,.216)*h
         spray(xyz(*end),rr*spread,.711*rr,shade,detail)
+    span.finish()


 def cypress(x,d,z,h,spread=1):
+    point=plant(x,d,z,.023*h*spread)
+    if point is None:
+        return
+    x,d,z=point
+    span=TreeSpan(x,d,z,crowns,branches)
     shade=wood.choice([(0,1,4),(0,2,4),(1,4,5),(0,1,8),(1,3,13)])
     r=wood.uniform(.066,.104)*h*spread
     branches.vertical(x,d,z-.127,z+.824*h,.214*r,'Bark',.071*r,n=5)
@@ -745,6 +795,7 @@
             edge=v*.49
             crowns.face([core,core+edge+up*h*.047,tip,core-edge+up*h*.047],
                         wood.choice((tone,tone,shade[2])))
+    span.finish()


 # The sacred olive is west of the Erechtheion. Narrow cypresses frame
@@ -804,11 +855,11 @@
 p.draw('Acropolis • flag',*flag,.078)['breeze']=1.

 palette=['304173','524b46','bc5446','ecad31','726856','fff0d3','d8534e','5486af']
-walk=[(*site(u,v,.062),n) for u,v,n in [(-38.341,-12.911,2),(-42.78,1.535,1),
+walk=[(*site(u,v,.007/scale),n) for u,v,n in [(-38.341,-12.911,2),(-42.78,1.535,1),
       (-38.7,8.313,3),(-18.529,-18.682,1),(11.524,-18.693,2),(33.415,-18.821,3),
       (-53.711,16.358,3),(-51.147,-10.314,1),(-70.717,2.191,2),(-62.135,-6.751,3)]]
 strollers('Visitors • upper terrace',7822,walk,palette,.379)
-walk=[(*amphitheatre(x,y,.148),n) for x,y,n in [(-4.432,-2.488,2),(-1.811,-3.132,1),
+walk=[(*amphitheatre(x,y,.1375),n) for x,y,n in [(-4.432,-2.488,2),(-1.811,-3.132,1),
       (.159,-2.772,2),(2.131,-2.623,2),(5.13,-3.182,3)]]
 strollers('Visitors • Odeon',7828,walk,palette,.372)

@@ -954,6 +1005,7 @@


 def villa(x,d,w,L,h,a,paint=None,detail=False,levels=2,balcony=False):
+    sites.reserve(x,d,w+.214,L+.214,a,fixed=True)
     m=paint or lane.choice(walls)
     wood=lane.choice(shutters)
     r=lane.uniform(.114,.203)*L
@@ -991,18 +1043,38 @@


 grid_mesh('Road bed',24,300,roadway,'Traditional cobbles')
-for i in range(61):
-    d=-23.841-i*1.812
+# Each step shares its cross-section with the next one. Independent
+# rectangular flights opened gaps on the outside of the bends.
+def cross_section(d):
+    x=street(d)
     a=corner(d)
-    x=street(d)
-    Z=grade(d)+.091
-    p=city_parts()
-    p.block(0,0,.009,3.017,1.883,.09,'Plaster')
-    for s in (-1,1):
-        p.block(s*1.537,0,.04,.153,1.916,.121,'Cut limestone')
+    return [move(x,d,a,u,0) for u in (-1.609,-1.471,1.471,1.609)]
+
+
+p=city_parts()
+start=-22.935
+going=.604
+upper=cross_section(start)
+for i in range(183):
+    d=start-(i+1)*going
+    lower=cross_section(d)
+    # A two-tread landing at the entrances to the little cross streets.
+    centre_d=d+going*{10:0.,11:1.}.get(i%12,.5)
+    z=grade(centre_d)+.171
     for j in range(3):
-        p.block(0,(1-j)*.586,.032-j*.021,2.941,.59,.139,'Traditional cobbles')
-    p.draw('Plaka • stairway',x,d,Z,a)
+        rim=[lower[j],lower[j+1],upper[j+1],upper[j]]
+        top=z if j==1 else z+.041
+        rings(p,[[(x,y,h) for x,y in rim] for h in (z-.174,top)],
+              'Traditional cobbles' if j==1 else 'Cut limestone')
+    upper=lower
+p.draw('Plaka • stairway',0,0,0)
+treads=BVHTree.FromPolygons(p.vs,p.fs)
+
+
+def tread_height(x,d,level):
+    hit=treads.ray_cast((x,d,1.),(0,0,-1.))[0]
+    return hit.z if hit is not None else level
+

 for x,d,w,L,h,a,m in [
         (5.417,-14.426,4.726,3.432,3.277,-.376,'Lemon stucco'),
@@ -1053,6 +1125,7 @@
             if i==0 and abs(X)<17.841:
                 villa(X,e,W,depth,h1,rot,detail=j%4==2,balcony=j%3==1)
             else:
+                sites.reserve(X,e,W+.174,depth+.174,rot,fixed=True)
                 blocks.house(X,e,grade(e)-.215,W,depth,h1,round(h1/1.583),
                              lane.choice(walls),lane.choice(roofs),rot,
                              style='hip',bays=round(W/1.473),rise=depth*.168,
@@ -1072,6 +1145,7 @@
 limestone('Cloisonné','ead2a5','bc8d67',.317,.147)
 chapel=(10.587,-11.163)
 chapel_turn=radians(-17.63)
+sites.reserve(*chapel,4.35,4.98,chapel_turn,fixed=True)
 p=city_parts()
 p.block(0,0,.967,4.137,4.723,2.026,'Cloisonné')
 p.block(0,0,1.89,4.312,4.932,.188,'Athenian brick')
@@ -1268,16 +1342,16 @@

 for x,d,z,t,w,h,m in [
         (3.695,-15.826,.028,-.376,2.219,3.188,3),
-        (6.524,-21.662,.017,.296,3.126,3.719,0),
+        (7.633,-21.732,.017,.296,3.126,3.719,0),
         (2.624,-26.102,-.031,.176,2.361,2.471,3),
         (13.247,-22.163,.016,.179,1.717,2.663,6),
-        (-14.394,-25.076,-.068,-.203,3.141,2.776,0),
-        (-11.318,-24.386,.043,.484,1.313,2.084,9),
+        (-14.394,-25.416,-.068,-.203,3.141,2.776,0),
+        (-11.021,-24.671,-.022,.484,1.313,2.084,9),
         (-15.612,-20.712,.042,-.184,2.221,3.129,3)]:
     trellis(x,d,z,t,w,h,m)
 for i,(x,d,w,L,h,t,s) in enumerate(frontages):
     if i%5 in (2,4): continue
-    u=w*.252*-s
+    u=w*.209*-s
     X,D=move(x,d,t,u,-L*.5-.327)
     trellis(X,D,grade(D)+.054,t,w*.518,h*vine.uniform(.816,1.079),vine.choice([0,0,3,3,6,9]))

@@ -1319,6 +1393,7 @@
     X=street(d)
     x=X+s*2.883
     z=grade(d)+.177
+    sites.reserve(x,d,2.38,5.04,a,fixed=True)
     p=city_parts()
     p.block(0,0,-.181,2.229,4.922,.361,'Old mortar')
     p.block(0,0,-.031,2.271,4.973,.087,'Plaster')
@@ -1379,11 +1454,13 @@
 group('21  •  The evening walk')
 people=[]
 for i in range(28):
-    d=bistro.uniform(-115,-25)
-    x=street(d)+bistro.uniform(-1.196,1.197)
+    # Place the group across the middle of a tread. Even three abreast
+    # fit between the two risers as the street turns.
+    d=start-(int((start-bistro.uniform(-115,-25))/going)+.5)*going
+    x,d=move(street(d),d,corner(d),bistro.uniform(-1.086,1.087),0)
     u=grade(d)+.171
     people.append((x,d,u,bistro.choice([1,2,2,3])))
-strollers('Plaka • evening walk',6682,people,palette,.563)
+strollers('Plaka • evening walk',6682,people,palette,.563,ground=tread_height)


 def lantern(x,d,h=1.738):
@@ -1402,11 +1479,13 @@
     x=street(d)
     if i%5==0:
         lantern(x+1.811,d)
-        lantern(x-1.791,d)
+        if i!=10:  # Here the taverna opens directly onto the steps.
+            lantern(x-1.791,d)
     else:
-        lantern(x+(-1)**i*1.739,d)
+        side=-1 if i==4 else (-1)**i
+        lantern(x+side*1.739,d)
 for x,d in [(13.715,-17.147),(-11.148,-24.218),(1.193,-24.414),(-13.127,-21.411),
-            (-17.771,-14.117),(7.447,-17.139),(12.771,-26.634),(-2.716,-24.61)]:
+            (-17.771,-14.117),(7.447,-17.139),(13.672,-27.227),(-3.52,-24.61)]:
     lantern(x,d,1.484)

 for i,(x,d,w,L,h,t,s) in enumerate(frontages):
~~~

</details>
