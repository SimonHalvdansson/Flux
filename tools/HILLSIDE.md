# Flux landscapes

The dashboard uses an orthographic Blender camera. Cycles bakes the materials, shadows and reflections at five points in the day. On Android, OpenGL projects the two current lighting states onto the mesh, then animates the canopy, water and rotors. The camera has a narrow range of movement because the textures only cover what Blender could see.

## Art direction

* Leave the top quarter relatively clear for the market picker and current price. Check the roof or ridge against the time pill and the top of the chart on a short phone.
* Put the main subject around the centre. Continue roads, planting or water to the lower edge and leave space for the opening move.
* Give each place its own skyline, sun position, distant colour and plants. The site table and `ridge` in `hillside.py` isolate these choices from the random seed for the foreground.
* Keep glass, concrete, metals and vegetation separate. Build small details into the Cycles scene. Export only geometry that affects parallax, visibility or animation.
* Keep the camera and objects registered across the five exposures. Advance the sky and lighting only. If a distant feature has no depth mesh, keep it fixed relative to the horizon.
* Keep the first 22% of the canopy texture empty for the crop in the packer. Inspect the combined lighting and foliage passes at full size, especially around thin branches.

## Rebuilding a scene

Run from the repository root with Blender 5.2 and FFmpeg on PATH. The first two numbers are frame height and Cycles samples. A quick preview uses fewer samples and omits `export`.

```powershell
blender -b --factory-startup --python-exit-code 1 -P tools/landscapes.py -- 1140 16 hydro
blender -b --factory-startup --python-exit-code 1 -P tools/landscapes.py -- 2600 44 hydro export
./tools/pack_hillside.ps1 -alternatives -variants hydro
```

Substitute `city`, `beacon` or `wind` for the other sites. To repack all four, omit `-variants hydro`. The original solar house has a separate entry point.

```powershell
blender -b --factory-startup --python-exit-code 1 -P tools/hillside.py -- 2600 44 save
blender -b build/hillside/Hillside.blend --python-exit-code 1 -P tools/export_hillside.py
./tools/pack_hillside.ps1
```

Generated projects, previews and intermediate files live under `build`. Pack the new meshes, masks and textures together. Never mix renders from different camera positions.

## Animated surfaces

* The fourth vertex component is the material ID. Values 100 through 164 encode 65 samples of travel time on each spillway strip. Keep the number of rows aligned with the exporter and the vertex shader.
* For waterfront sites the exporter traces camera rays against the solid geometry to produce a 480 × 1024 single-channel shoreline mask. `Fjord` is open water (255), foam and spillways use 108, and dry land uses 0. The shader checks both the original and displaced sample to keep the shoreline still.
* The turbine hubs are in `app/src/main/assets/hillside/wind/turbines.csv`. Blender and Android share the centres and blade radii.
* Compare the full render with the live scene at sunrise, noon, sunset and night. Verify that the parallax preserves the connection between trunks and crowns, the hubs stay attached, and the transition between lighting states keeps fine edges aligned.

## Wide compositions and browser review

The portrait camera covers 21.009 by 44.7 metres. The wide camera covers 34.56 by 30.72 metres and keeps an uncropped plant pass. Add `wide` to the Blender arguments for the second camera, and use `./tools/pack_hillside.ps1 -wide` to pack all wide layers. Follow [the viewer workflow](../viewer/README.md) to rebuild the local GLBs and check both framings after each edit.

