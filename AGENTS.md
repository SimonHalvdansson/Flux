# AGENTS.md

Flux is an Android app (Kotlin, Compose, Glance) that shows spot prices of the European electricity market in front of landscapes drawn in Blender.

## Where things are

| Folder | What is in it | Read first |
| --- | --- | --- |
| `app/` | Android client, price logic, widgets and dashboard | [File guide](#file-guide) |
| `tools/` | Flux-specific artwork, launcher and data tools | [App](app/) |
| `viewer/` | Flux launcher icon studies, optionally mounted by the Diorama studio | [Studio](https://github.com/SimonHalvdansson/Diorama/tree/main/viewer) |
| `gradle/diorama.gradle` | Shared landscape dependency pinned in [diorama.version](diorama.version) | [Diorama](https://github.com/SimonHalvdansson/Diorama) |
| `build/` | Local working files, including large caches | Never run `gradlew clean` or `git clean` |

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

Debug, debugFast and sideload APKs can download one city at a time from the pinned Diorama commit on GitHub. Use `-PdirectScenes=false` for local Play tests. Release uses only Play packs. Keep the Games pack out of Flux. [Diorama’s pack guide](https://github.com/SimonHalvdansson/Diorama/blob/main/scenes/README.md#trying-the-downloads) shows how to try the downloads with bundletool.

## Landscape dependency

All scene art, metadata, Blender work, delivery packs, the Android renderer and the local studio now live in [Diorama](https://github.com/SimonHalvdansson/Diorama). Start scene work with its [contributor guide](https://github.com/SimonHalvdansson/Diorama/blob/main/AGENTS.md) and [handoff](https://github.com/SimonHalvdansson/Diorama/tree/main/docs/scenes). Run `python viewer/serve.py --from-scripts --icons ../Flux/viewer` from the sibling Diorama checkout for the [gallery](http://127.0.0.1:8765/), [status](http://127.0.0.1:8765/status), [review](http://127.0.0.1:8765/review) and optional Flux icon studies. Do not clean either working directory.

Gradle uses a matching sibling checkout or fetches the commit from `diorama.version` once into the Gradle user home. Use `-PdioramaDir=../Diorama` to test local edits. Publish Diorama first, then update the full SHA here. Keep the resolver in sync with [Elsewhere](https://github.com/SimonHalvdansson/Elsewhere). Do not copy scenes into Flux. Run `assembleDebug testDebugUnitTest` after a pin change and verify the release bundle after changing packs.

## File Guide

- `app/src/main/java/io/github/simonhalvdansson/flux/`: Kotlin sources for Compose screens, renderers, widgets, and price logic.
- Open shared assets through Diorama's `Context.openScene(path)` and use `SceneStore` to check availability. Most cities live in on-demand packs.
- `app/src/main/res/layout/`: launcher widget previews and loading layouts.
- `app/src/main/res/drawable/`: shapes, icons, and widget/app UI drawables.
- `app/src/main/res/values/`: strings, styles, colors, dimens.
- `app/src/main/AndroidManifest.xml`: app manifest, launcher activity, services, widget receivers.
- `app/build.gradle`: app module build config and dependencies.
- `build.gradle` and `settings.gradle`: top-level Gradle configuration.
- `docs/grid-fee-estimates.md`: where the estimates of the grid fees come from.
