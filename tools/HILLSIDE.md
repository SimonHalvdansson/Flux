# Flux landscapes

All scenes use perspective cameras. Cycles bakes materials, shadows and reflections at five points in the day. The Android renderer projects the two current exposures onto a grid of surface depths and animates the foreground, water, vehicles and rotors. It limits camera travel to the visible surfaces in those images. The [scene studio](../viewer/README.md) has the full geometry for orbiting and inspecting other angles.

## Art direction

* Start in portrait. Keep the important silhouette between the time pill and the price chart, roughly 33–60% from the top of a tall phone. Use **Dashboard** in the studio to check that gap, then inspect the live dashboard with **Frame** in the scene picker. Check shorter screens too.
* Put the main subject around the centre. Continue roads, planting or water to the lower edge and leave space for the opening move.
* Give each place its own skyline, sun position, distant colour and plants. The site table and `ridge` in `hillside.py` isolate these choices from the random seed for the foreground.
* Keep glass, concrete, metals and vegetation separate. Build small details into the Cycles scene. Export only geometry that affects parallax, visibility or animation.
* Keep the camera and objects registered across the five exposures. Advance the sky and lighting only. If a distant feature has no depth mesh, keep it fixed relative to the horizon.
* Inspect the combined lighting and foliage passes at full size, especially around thin branches.

## Rebuilding a scene

Use Blender 5.2 or 5.3 and Python with Pillow 11.3 or newer built with AVIF and WebP support. Work from the repository root. The two numbers in the preview commands set image height and Cycles samples. Append `metal` on Apple silicon for GPU rendering.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/landscapes.py -- 1140 12 hydro
blender -b --factory-startup --python-exit-code 1 -P tools/landscapes.py -- 900 12 hydro wide
blender -b --factory-startup --python-exit-code 1 -P tools/hillside.py -- 1140 12 evening
```

Use the [catalog](../viewer/catalog.json) ID for a non-Alpine preview. The last example is Alpine’s separate preview entry point. For a production build, use the following workflow for any scene.

```sh
python tools/pack_landscapes.py --bake hydro
python viewer/serve.py --export hydro
```

The packer renders both cameras at production settings, downsamples with bicubic filtering, and writes the mobile files and the evening gallery thumbnail. It supports multiple IDs. To encode completed renders again, omit `--bake`. The PowerShell wrapper uses the same Python encoder. Keep generated projects, previews and intermediate files under `build`. Pack all layers together from the same camera and geometry. Run `python viewer/serve.py --export all` after a shared change, then follow the [studio review](../viewer/README.md).

## Cameras and lighting

* Model objects at a consistent scale within the scene. Move the eye or change the lens to adjust perspective. Keep paving, water, shorelines and plantings continuous to the edges of the widest view. If you use `aim_camera`, make sure the sky still covers both cameras.
* The reference plane is at `perspectiveDistance` metres along the optical axis. Portrait covers 21.009 × 44.7 m on that plane. Energy scenes have a separate 34.56 × 30.72 m landscape composition. Multiply both dimensions by 1.08 for the full field of view. Blender uses vertical sensor fit. The vertical angle is twice the arctangent of half the resulting height divided by the reference distance. To try another distance, add e.g. `focus=100` to the Blender preview command before editing the catalog.
* **Wide** shows the full field that fits the display. **Standard** enlarges this by 1.18× in portrait or 1.12× in landscape. **Close** uses 1.36× or 1.24×. Pinch to zoom and drag to reposition. Holding the screen temporarily hides the price and chart. Each scene shares the lens between orientations and remembers their offsets separately. The frame editor saves with the checkmark and discards changes on Back.
* Keep portrait and landscape biases in sync between `viewer/catalog.json` and `AppearancePreferences.Scene`. Positive bias shows more sky. Portrait bias fades out at Wide. On shorter portrait screens the image crop favours the sky by 14% of the available margin. Test at 9∶20 and 3∶4, and check tall structures and spinning blades on a 21∶9 landscape display.
* Cities use the same centre and geometry across orientations. Build the full 42.24 × 44.7 m area regardless of orientation. The portrait job bakes the union once and the 42.24 × 30.72 m landscape job saves the second Blender project, mesh and motion mask. The five 2304 × 2438 light maps cover both cameras. Android crops each map to 1146 × 2438 for portrait or 2304 × 1676 for landscape before uploading it to the GPU. The encoder simplifies the four unused corners outside both views. If a camera changes, check the margins in `simplify_city_corners` and the crop dimensions in `Hillside.kt`.
* The static pass uses 8-bit 4∶2∶0 AVIF. Energy scenes use 1222 × 2600 in portrait and 1728 × 1536 in landscape. The foreground uses WebP colour and one shared lossless matte for all five exposures. The packer stores the VP8X and ALPH chunks in `canopy.alpha`. Both runtimes insert them before the VP8 picture for native premultiplied decoding.
* `villa.mesh` starts with the 40-byte little-endian header `<4sHH8f`. It holds the `FLX4` signature, cell counts, full span and height, reference distance, eye position (right, forward, up), then cosine and sine of the downward pitch. Each grid point stores an unsigned 16-bit value. The lower 15 bits give the first visible surface's forward depth in 2 cm units, with 500 m for clear sky. The high bit marks glass and photovoltaic surfaces. The grid runs left-to-right from the top, including both edges, with 112 × 232 cells in portrait and 216 × 156 in landscape. Android reconstructs the rays and indices and merges redundant clear sky rows.

## Animated surfaces

* Use the `Wind •` prefix for vegetation and vapour in energy scenes. Preserve static holdouts around stems, columns and vents. Keep the top 22% of the portrait render free of foreground so the encoder can crop it. The packed `canopy.mesh` starts with two little-endian unsigned 16-bit cell counts followed by one 16-bit depth per grid point in 2 cm units. Zero marks empty cells.
* The exporter traces the first camera hit into a 480 × 1024 mask per view. The packer compresses it with zlib. In `water.mask`, 255 means wet and 0 means dry. Sampling both ends of a ripple keeps shores and piers still. Hydropower reserves 1–108 for feathered spray strength. Its second channel stores flight time along the spillway sheets in 1–254 and uses 255 for foam.
* Cities use `motion.mask`. Red stores water and green stores wind. Give vegetation and flags a `breeze` response, reserving 1 for cloth. Put the first flag vertex at the pole. In London and Berlin, blue hides traffic behind bridge towers, railings and other foreground objects. In Paris, it locates the visible Eiffel Tower lights. The exporter tests the actual pin positions for occlusion because the bulbs are smaller than one mask texel.
* London, Berlin and Offshore wind have a separate vehicle pass. Set `vehicle` in the catalog and update `Scene.hasVehicle` when adding a route. Keep the vehicle out of the static exposures. Render its five transparent `actor_*.webp` images with matching light and a common crop. The packed `actor.path` record (`<4s14f`) holds the `FLXA` signature, three camera-space positions (start, rest, end, each with positive forward depth), period in seconds, and the left, top, width and height of the crop relative to the resting contact point on the reference plane. Cities share the portrait images and path with the landscape view. Check the loop seam, occlusion, wake contact, and the resting pose with motion off.
* Blender, the studio and Android read turbine locations and radii from `turbines.csv` in the Alpine, Wind and Offshore asset folders. Offshore has a separate table under `wide` and skips the foliage pass. Render the rotors in the thumbnail only. The live scene and preloaded stills supply their own blades.
* Check sunrise, noon, sunset and night. Inspect the connection between trunks and crowns, the hubs and blades, and the steam at the outlets. Verify that silhouettes stay aligned when blending exposures or tilting the camera.
