# City packs

Flux has 347 scenes, 2.4 GB in all. A bundle may hold 500 MB in the app itself, so most cities are optional: the app ships a small preview of them, and Google Play delivers the pictures and 3D models when the user asks for a city (Play Asset Delivery, on demand).

* **In the app:** the 8 houses, the 13 energy scenes and 8 cities (Stockholm, Oslo, Copenhagen, Amsterdam, Paris, London, Berlin, Helsinki).
* **From Google Play:** the other 318 cities in 92 packs. A pack holds 1 to 5 neighbouring cities and is 7 to 34 MB large.

[`app/src/main/assets/scene_packs.txt`](../app/src/main/assets/scene_packs.txt) is the only list. `settings.gradle` makes a module of every line, the app looks up there where a scene lives, and so do all Python tools through [`tools/scene_paths.py`](../tools/scene_paths.py). A scene that is not listed is part of the app.

```
app/src/main/assets/hillside/ID/                 scenes in the app (alpine: the folder hillside itself)
app/src/main/assets/previews/ID.avif, ID-night.avif    small pictures of every optional city, 90 KB together
scenes/PACK/src/main/assets/hillside/ID/         scenes in a pack
scenes/pack.gradle                               the build script of all packs
```

## What the user sees

1. The gallery shows an optional city with its preview and a button "Download · 20 MB". The index of cities has two parts, "On this phone" and "From Google Play".
2. A panel names the size and the other cities of the pack, and asks. Nothing is fetched before that.
3. The panel shows the progress. It can be hidden, and the download can be cancelled. Google Play may wait for Wi-Fi; the user can let it go on over mobile data.
4. The preview fades into the full scene. "Use scene" and "Frame" appear, and a bin that removes the pack again, unless one of its cities is on the dashboard.

After an update of the app, or on a new phone with a restored backup, the pack of the chosen city can be missing. The dashboard then shows the preview and fetches the pack again, without asking a second time, but only over an unmetered network. It tries whenever the app is opened.

The code is in [`SceneStore.kt`](../app/src/main/java/io/github/simonhalvdansson/flux/SceneStore.kt) (where files are, downloads), [`SceneDelivery.kt`](../app/src/main/java/io/github/simonhalvdansson/flux/SceneDelivery.kt) (button and panel) and [`SceneGallery.kt`](../app/src/main/java/io/github/simonhalvdansson/flux/SceneGallery.kt). Open every file of a scene with `Context.openScene(path)`, never with `assets.open`.

## Adding, moving and changing scenes

```sh
python tools/scene_paths.py                        # all packs with their scenes and sizes
python tools/scene_paths.py aarhus                 # the folder of one scene
python tools/scene_paths.py --move bergen no_west  # to another pack, a new one is created if needed
python tools/scene_paths.py --move bergen app      # into the app
python tools/scene_paths.py --sync                 # after editing the table by hand
python tools/pack_previews.py bergen               # after its pictures changed, or when it became optional
python tools/pack_previews.py --prune              # drop previews of scenes that are now in the app
```

`tools/register_scene.py` puts a new scene straight into the pack given with `--pack NAME`, see [`tools/HILLSIDE.md`](../tools/HILLSIDE.md).

For each new city, add its scene ID, price area and centre coordinates to [scene-cities.csv](../app/src/main/assets/globe/scene-cities.csv). Keep the largest city first in each area. The picker previews that city the first time someone opens Cities without a saved city. **Find a nearby city** asks for approximate location on demand and compares it with the centres on the phone, up to 100 km away. It never changes the price area or downloads a pack. `CitySuggestionsTest` checks coverage.

Keep in mind:

* Google Play takes at most **100 packs** in one bundle. Put new cities into the pack of their region first.
* A pack arrives as a whole. Stay below about 40 MB, or a single city becomes a long wait.
* Moving a scene to another pack makes users who had it download it again.
* Keep the base app small. Each included scene costs 2 to 12 MB on every phone. The [31 December release APK](../docs/scenes/log.md#24-scenes-revisited) measured 256.44 MB on disk. The energy scenes use 101 MB, the houses 74 MB, the 8 cities 49 MB and the previews 28 MB. Play download sizes vary by device.

`ScenePacksTest` checks the table, the folders, the previews and these limits.

## Building

```sh
./gradlew :app:bundleRelease                     # the bundle for Google Play, with all packs
./gradlew :app:bundleDebug -Ppacks=dk_aarhus     # quick: a bundle with one pack
./gradlew :app:assembleDebug                     # an APK without packs: optional cities only show their preview
./gradlew :app:assembleDebug -Pscenes=dk_aarhus,no_bergen   # an APK with the cities of these packs inside
./gradlew :app:assembleDebug -Pscenes=all        # everything in one APK, 2.4 GB
```

Set `JAVA_HOME` and `ANDROID_HOME` first, as in [AGENTS.md](../AGENTS.md#build-check). The APK with everything is the simplest way to see all cities on a phone without Google Play. It takes about two minutes to build and one to install.

Android Studio takes the same options in its settings, under *Build, Execution, Deployment › Compiler › Command-line Options*, for example `-Pscenes=dk_aarhus`. Take them out again before a release, or the cities end up in the app itself.

A signed bundle with all packs takes about two minutes, 10 GB of free disk and almost 5 GB of memory, because the Android plugin holds the whole bundle in memory while it signs it. That is why `gradle.properties` gives Gradle 6 GB. If `signReleaseBundle` stops with "Java heap space" or doesn't come to an end, a smaller `org.gradle.jvmargs` in `~/.gradle/gradle.properties` is the likely reason.

After folders have moved, a build in an old checkout can stop with "Duplicate resources". Run `./gradlew :app:mergeDebugAssets --rerun` once. A debug APK can also keep gaps from an earlier build with other packs, which makes it hundreds of MB too large. `./gradlew :app:packageDebug --rerun` writes it anew, with about 330 MB.

## Trying the downloads

A plain APK can't download anything, because Google Play only serves apps it knows. [bundletool](https://developer.android.com/tools/bundletool) can stand in for it:

```sh
./gradlew :app:bundleDebug -Ppacks=dk_aarhus,gr_heraklion
bundletool build-apks --local-testing --connected-device \
    --bundle=app/build/outputs/bundle/debug/app-debug.aab --output=flux.apks --overwrite \
    --ks=$HOME/.android/debug.keystore --ks-pass=pass:android --ks-key-alias=androiddebugkey
bundletool install-apks --apks=flux.apks
```

The app then fetches its packs from a folder on the phone. This shows the whole path, but a download takes only a second, there is never a wait for Wi-Fi, and packs outside the bundle fail with a general error. The real thing needs an upload: [internal app sharing](https://support.google.com/googleplay/android-developer/answer/9303479) or an internal test track.

## Before a release

* Test one download from an internal track, also over mobile data and with an update from the version before.
* The library brings a foreground service of the type `dataSync` that unpacks downloads. The Play Console asks what it is for: "Unpacks city scenes that the user has chosen to download".
* Upload the bundle, not an APK. With all packs it is about 2.4 GB, so the upload takes a while.
* Android Studio writes the signed bundle to `app/release`, which git ignores. GitHub refuses files above 100 MB.
* Limits as of December 2026: 500 MB for the app itself, 1.5 GB per pack, 30 GB for all packs on demand, 100 packs ([Play Console Help](https://support.google.com/googleplay/android-developer/answer/9859372)).
