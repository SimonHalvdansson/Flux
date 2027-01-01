# AGENTS.md

Flux is an Android app (Kotlin, Compose, Glance) that shows spot prices of the European electricity market in front of landscapes drawn in Blender.

## Where things are

| Folder | What is in it | Read first |
| --- | --- | --- |
| `app/` | The app, with the houses, the energy scenes and eight cities | [File Guide](#file-guide) |
| `scenes/` | All other cities, in packs that Google Play delivers when the user asks for them | [scenes/README.md](scenes/README.md) |
| `tools/` | One Blender script per scene (`scene_ID.py`), the bakers and the packers. `tools/studio/` has the helpers to check, bake and publish | [tools/HILLSIDE.md](tools/HILLSIDE.md), [tools/studio/README.md](tools/studio/README.md) |
| `viewer/` | The scene studio, a local web page with a gallery, a 3D view and the status of the work | [viewer/README.md](viewer/README.md) |
| `docs/scenes/` | State of the scene work, how to draw, directions and research per city, the log | [docs/scenes/README.md](docs/scenes/README.md) |
| `build/` | Working files, not in git. It holds the lossless renders, so never run `gradlew clean` or `git clean` | |

## Android CLI

Use the Android CLI from the repository root. Start with `android --version` and `android <command> --help` when checking syntax. Use `android docs` for Android guidance. The project skills live in `.agents/skills`, including `android-cli`, `migrate-xml-views-to-jetpack-compose`, `adaptive`, and `jetpack-compose-performance`. Use the relevant ones for the work at hand.

## Build Check

Use this from the repository root to do a Kotlin/Gradle compile check on Windows PowerShell:

```powershell
$env:JAVA_HOME='C:\Program Files\Android\Android Studio\jre'
$env:PATH="$env:JAVA_HOME\bin;$env:PATH"
./gradlew.bat assembleDebug
```

On a Mac:

```sh
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home" ANDROID_HOME=~/Library/Android/sdk
./gradlew assembleDebug
```

Notes:
- `java` is not reliably available on `PATH` in this environment, so set `JAVA_HOME` first.
- `assembleDebug` is the fast sanity check used here after UI/code changes.
- The APK has no optional cities in it and shows their previews only. `-Pscenes=dk_aarhus` puts the cities of a pack inside, `-Pscenes=all` puts in all of them (2.4 GB).
- `testDebugUnitTest` also checks the files, framing and packs of all scenes, in about a minute.
- For trivial, low-risk tweaks such as small text or spacing adjustments in an existing working view, `assembleDebug` can be skipped if the change is clearly isolated.

## Editing Notes
- After editing layout/resource files, run `assembleDebug` immediately. This catches XML/resource merger issues quickly.
- Exception: for trivial, isolated visual tweaks like a 1-2sp text-size change or a small width/padding adjustment, you do not need to run `assembleDebug`.

## Icon Guidelines

When adding or replacing app icons, use **Material Symbols**, not legacy Material Icons. Prefer the **Rounded** style and the official Android vector export. Match the repo's current default symbol settings unless there is a specific selected/filled state: Fill `0`, Weight `400`, Grade `0`, Optical Size `24`, 24dp size. Use source-aligned drawable names such as `ic_thumb_up.xml`, preserve the existing tint/alpha behavior for the target context, and avoid replacing custom branded/provider/badge assets with generic symbols.

Prefer fetching the official Android vector from Google's Material Symbols repository:

```
https://raw.githubusercontent.com/google/material-design-icons/master/symbols/android/<symbol_name>/materialsymbolsrounded/<symbol_name>_24px.xml
```

For selected or filled states, use the same path with `<symbol_name>_fill1_24px.xml` when that filled source asset is appropriate. If the raw Android vector is unavailable, use Google Fonts Material Symbols with the same settings above and export/download the Android vector; do not substitute a different icon family or style without checking with the user.

## Motion and navigation

- Give every new screen, overlay, sheet, and view state an intentional entrance and a matching exit. Keep outgoing content composed until the transition finishes. Animate the surface, controls, and content together, including glass and blur.
- Use the same return motion for close buttons, Back, and predictive back. Follow gesture progress, restore the open state on cancellation, and respect disabled animations. Check interrupted transitions and both directions before shipping.

## Device Verification

Do not run or control a connected Android device or emulator unless the user explicitly asks for device verification. When asked, use `adb devices` to confirm a device or emulator is online.

If `adb` is not on `PATH` on a Mac, use `~/Library/Android/sdk/platform-tools/adb`.

For authorized UI verification, build the debug APK and use the Android CLI for deployment, inspecting the Compose semantics tree, and screenshots. Substitute the confirmed emulator serial for `emulator-5554`. Keep ADB commands scoped to the same serial. Use ADB for touch input, logs, instrumentation, and as a fallback for a CLI operation the image cannot run.

```powershell
adb devices
android install --device=emulator-5554 app/build/outputs/apk/debug/app-debug.apk
adb -s emulator-5554 shell am start -W -n io.github.simonhalvdansson.flux/.MainActivity
android layout --device=emulator-5554
android screen capture --device=emulator-5554 -o build/flux-ui.png
```

A plain APK can't download cities, because Google Play only serves apps that were installed from there. [scenes/README.md](scenes/README.md#trying-the-downloads) shows how to try the downloads with bundletool.

## Blender scene review

Start with [the scene handoff](docs/scenes/README.md) and `python tools/studio/brief.py`. Check the current worker and any warnings before adding work. Give `brief.py` scene IDs for intent, previous changes, remaining weaknesses and next steps. Use `python tools/studio/brief.py --next 3` to wait for results without repeatedly printing full status or logs.

Follow [the studio workflow](tools/studio/README.md#review-a-batch). Preview and check the script, then queue it once. Use `python tools/studio/screen.py --stage ID` for automatic regression checks and `python tools/studio/compare.py ID` for paired views with full-resolution details. Inspect the art and the flagged areas in both cameras before publication. Update `python tools/studio/record.py ID` with the relevant fields. Keep the existing worker running. Windows can overlap CPU preparation and lighting. On a MacBook use the standard Metal worker.

Whenever a Blender landscape changes, regenerate both camera variants and the gallery image in the same pass. Register any new scene in `viewer/catalog.json` (`tools/register_scene.py` does that and the rest). To work without the queue, follow `viewer/README.md` to bake both Android renderers with `python tools/pack_landscapes.py --bake <scene-id>` followed by `python tools/pack_models.py --bake <scene-id>`, then run `python viewer/serve.py --export <scene-id>` from this directory. Use `--export all` for shared material, geometry, or exporter changes. It takes hours for all scenes. Packing the portrait assets also writes `viewer/thumbnails/<scene-id>.webp` from the evening render. Include it alongside scene changes. A city in a pack also needs its small previews: `python tools/pack_previews.py <scene-id>`. A fresh checkout has no models for the studio. It builds the view of a scene with Blender when you open it for the first time, in about 12 seconds.

Run `python viewer/serve.py` and open [the local scene studio](http://127.0.0.1:8765/). Check the thumbnail, reset framing, free orbit, wireframe, lighting at noon and night, and motion in both orientations. Keep generated Blender, GLB, and Three.js caches outside app resources and version control. Commit pictures only in their final form, since git keeps every version of them (5 to 10 MB per city). This workflow runs independently of the Android emulator.

## File Guide

- `app/src/main/java/io/github/simonhalvdansson/flux/`: Kotlin sources for Compose screens, renderers, widgets, and price logic.
- `app/src/main/assets/hillside/`: pictures, masks and 3D models of the scenes in the app. `python tools/scene_paths.py <scene-id>` prints the folder of any scene. Open their files with `Context.openScene(path)` from `SceneStore.kt`, never with `assets.open`, because most cities live in a pack.
- `app/src/main/assets/scene_packs.txt`: which pack holds which city. `app/src/main/assets/previews/`: their small pictures.
- `app/src/main/res/layout/`: launcher widget previews and loading layouts.
- `app/src/main/res/drawable/`: shapes, icons, and widget/app UI drawables.
- `app/src/main/res/values/`: strings, styles, colors, dimens.
- `app/src/main/AndroidManifest.xml`: app manifest, launcher activity, services, widget receivers.
- `app/build.gradle`: app module build config and dependencies.
- `build.gradle` and `settings.gradle`: top-level Gradle configuration. `scenes/pack.gradle` builds every pack.
- `docs/grid-fee-estimates.md`: where the estimates of the grid fees come from.
