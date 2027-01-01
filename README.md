<div align="center"> <img src="app/src/main/res/mipmap-xxxhdpi/ic_launcher_round.webp" alt="Flux" /> </div>

# Flux

This is a work-in-progress Android app whose main purpose is to provide a widget with current and future spotprices on the European electricity market. For data we use a <a href="https://github.com/SimonHalvdansson/Entsoe-Mirror">mirror of the ENTSOE</a> which I've set up in a separate repository.

## Building Flux

Flux requires Android 13 (API 33) for the interactive market globe used during setup and in European prices. Widgets use the system palette on Android 13 and the corresponding named colors on Android 14 and newer.

See [AGENTS.md](AGENTS.md) for Android setup and build commands. Flux shares its landscapes with [Elsewhere](https://github.com/SimonHalvdansson/Elsewhere). Both use [Diorama](https://github.com/SimonHalvdansson/Diorama) for rendering, artwork and [Play delivery](https://github.com/SimonHalvdansson/Diorama/tree/main/scenes).

Gradle reads [diorama.version](diorama.version) and uses a sibling checkout at that commit or fetches it automatically with Git. Allow about 2.3 GB for the initial transfer and 5 GB for the cached checkout. Use `./gradlew assembleDebug -PdioramaDir=../Diorama` to try a local version. See the [Diorama handoff](https://github.com/SimonHalvdansson/Diorama/tree/main/docs/scenes) to add scenes or collections.

In PowerShell, quote the local path argument as `'-PdioramaDir=../Diorama'` to keep it in one piece.

### Downloading cities

Debug and sideload APKs include offline previews. Tap **Download** in the city picker to see the size, then confirm to fetch one city from the pinned Diorama revision on GitHub. The app checks each file's length and SHA-256 before making it available offline. Build an optimized APK with `./gradlew :app:assembleSideload`. It uses the local debug signing key, which you need for subsequent updates.

The release bundle uses Google Play Asset Delivery. Set `-PdirectScenes=false` for local Play pack tests.
