# Flux landscapes

The dashboard uses an orthographic Blender camera. Cycles bakes the materials, shadows and reflections at five points in the day. On Android, OpenGL projects the two current lighting states onto the mesh, then animates the canopy, steam, cloth, water and rotors. The camera has a narrow range of movement because the textures only cover what Blender could see.

## Art direction

* Leave the top quarter relatively clear for the market picker and current price. Check the roof or ridge against the time pill and the top of the chart on a short phone.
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

* Both collections use a 21.009 × 44.7 m portrait camera. Energy scenes have a separate 34.56 × 30.72 m landscape composition. For tall landmarks, check the top of the structure on a 20∶9 display. Use the same vertical biases in the catalog and Android. A positive bias shows more sky. In portrait, also test at 3∶4. The still and the live renderer both anchor the height crop 30% from the top to leave the price over the sky.
* Cities use the same centre and geometry across orientations. Build the full 42.24 × 44.7 m area regardless of orientation. The portrait job bakes the union once and the 42.24 × 30.72 m landscape job saves the second Blender project, mesh and motion mask. The five 2304 × 2438 light maps cover both cameras. Android crops each map to 1146 × 2438 for portrait or 2304 × 1676 for landscape before uploading it to the GPU. The encoder simplifies the four unused corners outside both views. If a camera changes, check the margins in `simplify_city_corners` and the crop dimensions in `Hillside.kt`.
* The static pass uses 8-bit 4∶2∶0 AVIF. Energy scenes use 1222 × 2600 in portrait and 1728 × 1536 in landscape. The foreground uses WebP colour and one shared lossless matte for all five exposures. The packer stores the VP8X and ALPH chunks in `canopy.alpha`. Both runtimes insert them before the VP8 picture for native premultiplied decoding.
* The `FLX2` mesh has a four-byte signature, little-endian vertex and index counts, four 16-bit components per vertex, and unsigned 16-bit indices. The first three components are signed camera coordinates in millimetres. Use the fourth for the material ID or spillway flight time.

## Animated surfaces

* Keep vegetation and vapour in the foreground pass. Use the `Wind •` prefix on new moving meshes. Preserve static holdouts around stems, columns and vents. The canopy grid stores signed quarter-metre depths. The packer reserves −128 for transparent cells beyond the motion range. Leave the first 22% of portrait free for the crop.
* The exporter traces the first camera hit into a zlib-compressed 480 × 1024 mask per view. Water has value 255 and land uses 0. Spray strength runs from 0 to 108, feathered separately across the falling sheets and the impact pool. Sampling both ends of a ripple keeps shores and piers still. Spillway vertex IDs 100 through 164 encode the 65 flight-time samples on each strip. Cities use two channels in `motion.mask` so water and wind can coexist. Red stores water and green stores wind. Mark vegetation and flags with a `breeze` response, reserving 1 for cloth. Put the first flag vertex at the pole.
* Blender, the studio and Android read turbine locations and radii from `turbines.csv` in the Alpine, Wind and Offshore asset folders. Offshore has a separate table under `wide` and skips the foliage pass. Render the rotors in the thumbnail only. The live scene and preloaded stills supply their own blades.
* Check sunrise, noon, sunset and night. Inspect the connection between trunks and crowns, the hubs and blades, and the steam at the outlets. Verify that silhouettes stay aligned when blending exposures or tilting the camera.
