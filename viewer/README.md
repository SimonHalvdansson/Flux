# Flux scene studio

From the repo root, run `python viewer/serve.py` and visit [127.0.0.1:8765](http://127.0.0.1:8765/). Python 3.10+ and a desktop browser with WebGL 2 are sufficient after export. The first run caches the pinned Three.js modules and their license from npm, checking the package integrity. The server binds to loopback and serves an explicit file list. Use `--port 8766` to choose another port.

On a fresh checkout, run `python viewer/serve.py --export all` once before starting the server. Blender 5.2 builds the geometry in memory from the procedural sources when a saved Blender file is missing. This takes a few minutes and reuses the committed lighting textures. To force a geometry rebuild from the scripts add `--from-scripts`.

The gallery uses the evening renders in `viewer/thumbnails`. Each preview links to a scene, e.g. [Wind farm](http://127.0.0.1:8765/#wind). Drag to orbit, right-drag or shift-drag to pan, scroll to zoom, and press R to restore the Blender camera. Space toggles motion, W toggles the mesh edges, and Escape returns to the gallery. The time slider uses the Blender timeline, in local scene hours. It does not infer a geographical market.

## Export an updated scene

The GLBs are local build artifacts. For changed models or lights, regenerate both camera variants and the bakes. Use Blender 5.2, FFmpeg, and PowerShell from the root. For the lighthouse, city, hydro plant, and wind farm, substitute `beacon`, `city`, `hydro`, or `wind`.

```powershell
$site = 'wind'
blender -b --factory-startup --python-exit-code 1 -P tools/landscapes.py -- 2600 40 $site export
blender -b --factory-startup --python-exit-code 1 -P tools/landscapes.py -- 1536 27 $site wide export
./tools/pack_hillside.ps1 -alternatives -variants $site
./tools/pack_hillside.ps1 -wide -variants $site
python viewer/serve.py --export $site
```

Alpine has its own entry point.

```powershell
blender -b --factory-startup --python-exit-code 1 -P tools/hillside.py -- 2600 44 save
blender -b build/hillside/Hillside.blend --python-exit-code 1 -P tools/export_hillside.py
blender -b --factory-startup --python-exit-code 1 -P tools/hillside.py -- 1536 27 wide save
blender -b build/hillside/wide/Hillside.blend --python-exit-code 1 -P tools/export_hillside.py
./tools/pack_hillside.ps1
./tools/pack_hillside.ps1 -wide -alpineOnly
python viewer/serve.py --export alpine
```

If both Blender files exist, rerun only the export command to refresh geometry. Use `python viewer/serve.py --export all` after a shared change. Pass `--blender "path/to/blender"` if necessary. The exporter writes a gzip-compressed binary glTF per camera into `build/review`. To keep the large files on a separate disk, put the absolute cache directory on one line in `viewer/.cache-path` before exporting. The exporter looks for the generated Blender files under `build` first, then in `sources/<scene-id>.blend` or `sources/<scene-id>-wide.blend` within that cache. Restart the server when changing this setting or the catalog. Ordinary exports only need a browser reload. Packing portrait assets refreshes the browser thumbnail automatically. Run `./tools/pack_hillside.ps1 -thumbnailsOnly` to regenerate the whole gallery from existing renders. Keep a few GB free during a fresh bake.

For a new landscape, add its identifier, name, and subtitle to `catalog.json`, implement the Blender builder and wide surroundings, and register the new identifier with the Android scene enum, assets, and packer. Follow the same folder layout and preserve the camera and five exposures.

## Fidelity

The exporter evaluates meshes with modifiers and batches triangles by Blender material. The viewer imports the original camera, sun colors, direction, energy, sky and practical light positions, and the material colors, roughness, metallic values, emission, and grain parameters. Baked light projects the five Cycles exposures through the matching camera with depth rejection. It fades into live WebGL lighting as you orbit. Turn it off to inspect the materials under the moving sun. Real-time noise, translucent foliage, glass, interior lights and water approximate the Blender node graphs. The distant sky and ridge cutouts and the open edges of the terrain are part of the original scene. The viewer keeps them visible when you orbit.

On opening the gallery the default camera follows the browser orientation. Portrait uses a 9∶20 phone crop and landscape uses the window aspect ratio within the tablet and phone range. The two camera variants have different surroundings. Switching between them reloads the corresponding geometry. Full-detail planting can take a few seconds to decode and wireframe uses extra GPU memory. Camera motion, water, vegetation, and turbine rotation run locally. No model files are sent to a remote service.
