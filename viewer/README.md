# Flux scene studio

Run the studio from the repository root. The studio builds each missing 3D view with Blender the first time you open it and caches it for later visits. That takes about 12 seconds per view. `python viewer/serve.py --export all` prepares every view in advance, which takes hours.

```sh
python viewer/serve.py
```

Open [the gallery](http://127.0.0.1:8765/) and choose Houses, Energy or Cities. Each place has a direct link, such as [Wind farm](http://127.0.0.1:8765/#wind) or [Stockholm](http://127.0.0.1:8765/#stockholm). Use Python 3.10 or later, Blender 5.3 for export, and a browser with WebGL 2 and AVIF support. The first server run caches the pinned Three.js modules and license from npm after verifying the package integrity. The server binds to loopback and serves an explicit file list. Use `--port 8766` to change ports.

## Follow the work

After pulling updated scenes on a machine with older Blender files, use `python viewer/serve.py --from-scripts`. The studio rebuilds missing views and views older than their packaged camera mesh from the current scripts. The other working files stay in place.

The [icon studies](http://127.0.0.1:8765/icons) compare 60 launcher designs at different sizes and mask shapes. The heart saves a shortlist in this browser. Open a design to compare small sizes, cycle with the arrow keys or save its unmasked SVG.

The [second collection](http://127.0.0.1:8765/icons#new) groups 40 designs by visual direction. Each group links to [eight references](http://127.0.0.1:8765/icons#sources) selected from the public Y Combinator directory. A direct link can select one group, such as [miniature landscapes](http://127.0.0.1:8765/icons#new/scenes). Only the references view loads external logo thumbnails. Designs, saved choices and SVG downloads work offline with the local server.

Open [the status page](http://127.0.0.1:8765/status), also linked from the gallery, to see what is rendering, waiting, being drawn or recently finished, and which cities come next. It merges `catalog.json`, `drafts/`, `roadmap.json`, `progress.json` and the render queue in `build/queue/state.json` every few seconds. The last three may be missing. Set a scene’s state with `python tools/scene_queue.py note review bonn --text "Check the bridge"`. The states are `planned`, `drawing`, `ready`, `review`, `live`, `revising` and `held`. While the queue has a scene, the queue decides its state. A finished render stays in review until a newer note says otherwise or the picture in the app changes. Only the catalog makes a scene live. The [scene guide](../docs/scenes/README.md) says what is open, which small flaws are known and how a scene gets from the script into the app.

For independent batches, one reporter can call `scene_queue.report_batch` every few seconds with the ordered `pending` IDs, a `running` object (`id`, `stage`, Unix `started` time), overlapping `encoding` IDs and their optional `activity` (from `render_progress.describe`), and the completed `done` rows in the usual queue format. This writes only `build/queue/render-status.json`. The studio prefers the regular queue whenever it has jobs, ignores external work in progress after 60 seconds without an update and retains completed results. No second render worker is needed.

Publication dates use the live notes recorded by the release tool. Pulling the collection onto another machine changes thumbnail file timestamps, so those only serve as the fallback for releases without a dated live note.

## Review a scene

* Check the evening thumbnail and **Reset** in both orientations. Start in **Portrait** on the **Standard** lens. Turn on **Dashboard** to see a 9∶20 phone with sample prices, a time picker, a chart and navigation. Check that landmarks fit between the price and chart. In the Android scene picker, **Frame** puts the real dashboard over the scene, using the current window size and cached prices. Hold to hide the dashboard, pinch to zoom, drag to reposition, then tap the checkmark to use the scene.
* Try **Wide**, **Standard** and **Close**. The lens selector returns to the chosen framing after free orbit. Landscape follows the window within the tablet and phone range. The studio uses the same perspective lens, crop and scene biases as Flux. The app also supports pinch zoom and drag within the available image, and saves those adjustments locally.
* Use the time slider to inspect noon, night, and transitions between the five Cycles exposures. The clock follows the Blender timeline in local scene hours. Check moving edges around the water, glass, blades, foliage and vapour. Watch the bus cross Tower Bridge in London and the train cross the Spree in Berlin. Check that the Offshore wind boat stays moored while the sea moves. In Wave energy, the three articulated converters and the marker buoy should rise and fall with the swell. Pause and resume in both orientations.
* Drag to orbit, right-drag or shift-drag to pan, and scroll to zoom. **R** restores the camera, **Space** toggles motion, **W** toggles the wireframe, and **Escape** returns to the collection.
* Baked light projects Cycles lighting through the matching camera with depth rejection. As you orbit it fades to live WebGL lighting. Turn it off to inspect the model directly. The live materials approximate Blender’s node graphs. Terrain edges and distant sky cutouts can be visible away from the designed camera. Wireframe requires additional GPU memory.

## Rebuild changed artwork

For a model, material or lighting change, use the ID from [the catalog](catalog.json). Install NumPy and Pillow 11.3 or newer with AVIF and WebP support for packing. The same commands handle houses, energy scenes and cities.

```sh
python tools/pack_landscapes.py --bake geothermal
python tools/pack_models.py --bake geothermal
python viewer/serve.py --export geothermal
```

The first command runs Blender for both cameras, packs the lightweight Android assets and writes `viewer/thumbnails/geothermal.webp` from the evening render. The second uses the same saved geometry to bake the Android 3D model and its surface textures. The last command updates the studio’s review models. Pass several IDs to the packers to process several scenes. Omit `--bake` to repack existing renders. Use `--thumbnails-only` with `pack_landscapes.py` to refresh only the gallery. The [art guide](../tools/HILLSIDE.md) covers previews, lighting, the two app renderers and asset formats.

After a shared change, rebuild all affected scenes and use `python viewer/serve.py --export all`. If only the studio exporter changed, the export command is sufficient. With a missing Blender file it builds the geometry from the procedural sources and reuses the packaged light maps. Add `--from-scripts` to force that path. All three commands accept `--blender` followed by the executable path.

## Local files

The exporter evaluates modifiers, batches triangles by material and writes a quantized, xz-compressed GLB for each camera to `build/review`. Keep Blender projects, intermediate renders, Three.js and GLBs outside Android resources and version control. To place the review cache on a separate disk, put the absolute directory on one line in `viewer/.cache-path`. Blender files under `build` take priority over `sources/<scene-id>.blend` and `sources/<scene-id>-wide.blend` in that cache. Restart the server after changing the cache path. Reload the page after a catalog change or an ordinary export. If Blender is outside the search path, start the server with `python viewer/serve.py --blender PATH`. Cached views work without Blender.

For a new scene, add its ID, name, description, collection, reference distance in metres (`perspectiveDistance`) and optional framing, water or vehicle metadata to `catalog.json`. Implement its Blender builder and register its Android enum value, string and motion settings. Choose the shared model source or a separate wide model in `tools/model_layers.py` and mirror that choice in `AppearancePreferences.Scene`. The asset tests check both cameras, material tags and catalog order.
