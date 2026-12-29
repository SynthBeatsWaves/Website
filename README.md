# SynthBeatsWaves

The official site of the independent music label and community founded by XALPHYN. The 2025–26 collection includes 17 titles, 27 recordings, original video links, credits, three profiles, sixteen articles, a scroll-driven history, a poster gallery and a searchable wiki.

## Run locally

Use Python 3.11 or newer. Building and verifying use only the standard library.

```sh
python3 build.py
python3 scripts/verify.py
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000/ over HTTP. Links and media use root-relative paths. Node is optional for checking syntax with `node --check assets/site.js` and `node --check assets/visualizer.js`.

## Publishing

Netlify reads `netlify.toml`, builds from the repository and serves `dist/`. Production links use `SITE_URL`, Netlify’s `URL` or https://synthbeatswaves.netlify.app in that order. Keep the homepage verification tag in `build.py` when changing templates. The build writes the sitemap, robots file and structured metadata. Branch and deploy previews carry a noindex directive. Revert the release commit to return to the previous version.

## Editing

- Update `data/catalog.json` to add a track, a recording, or platform links. Each version has independent video links and an original YouTube upload date. The local archive date uses Pakistan time. View counts are snapshots. Video resolution labels come from the uploads.
- Add square WebP covers to `assets/squares/<YouTube ID>.webp`. The original vector art is still available under `artwork/track-covers/`. The site uses the supplied logo and profile pictures. It pairs adapted reel covers with new artwork.
- Import only audio supplied for this catalog. The optional importer `python3 add_audio.py /path/to/new-file.mp3` requires ffprobe and a matching edition in the catalog. The audio folder and `data/audio-info.json` use each edition’s YouTube ID as a key. File extensions reflect the original container. A numbered version is a separate recording.
- Run `python3 scripts/waveforms.py` after changing audio to update the seek waveforms. This optional offline step requires FFmpeg and NumPy. A missing waveform uses a simple progress bar. No decoding tool runs in the Netlify build.
- Add vertical art to `assets/posters/<YouTube ID>.webp`. Four named exceptions are mapped in `build.py`. The gallery distinguishes site artwork from supplied reel posters.
- Edit history, articles and member profiles in `data/editorial.json`. Credit XALPHYN as artist and SynthBeatsWaves as the label. The policy in `/usage/` applies to the downloadable audio. Artwork, photographs and third-party video visuals have separate rights.
- Shared HTML lives in `build.py` with SVG interface glyphs in `symbols.py`. The player stays mounted during local navigation. Every route is also a standalone HTML page. The play controls require JavaScript. Audio starts on request. The visualizer uses Web Audio and a perspective-projected mesh. It honors reduced motion and has a manual pause control.
- Space Grotesk, DM Sans and DM Mono are self-hosted. See the included OFL licenses in `assets/fonts/`.

After edits, rebuild and run the checks before pushing. The checks verify links within the site, downloadable audio against the original files, cross-platform URLs against the supplied catalog, and page metadata. They do not contact external platforms.


The startup animation uses the supplied logo in `assets/sbw-original.webp`. The generator puts `intro.html` and `intro.js` before the page content. The animation plays once per tab, skips anchored links and reduced-motion visits, and can be replayed from the footer. The deadline releases the page even if the artwork stalls.

## SBW Player

Open [the player](https://synthbeatswaves.netlify.app/app/) over HTTPS or use localhost for development. Install from Chrome on Android or use Share → Add to Home Screen in Safari on iPhone. Open the installed app online once and use the download arrows inside it. A check mark indicates a complete saved recording. The options menu also offers a separate file download.

The service worker caches the site, including the wiki and profiles, when the player first opens. The build hashes the shell contents to trigger updates. Explicitly saved audio stays in a separate cache across updates. Keep audio URLs stable and assign a new URL if a recording changes. The browser can evict offline data. Favorites and listening history are local to the app or browser on this device.

For a release check, save an MP3 and M4A, close the app, disconnect the device and open it again. Verify playback, seeking, next track, the visualizer and community links. Reconnect and remove one offline copy using its check mark. Confirm that it is still available for streaming.

## Standalone mobile editions

The Android APK and unsigned iPhone build share a bundled interface under `mobile/ui/`. They play through Android MediaPlayer and iOS AVPlayer respectively. All 27 audio files, cover art, edition notes, profiles and articles ship locally. Video links, outbound sources and the explicit streaming option require a connection. The app does not open the website to boot. Each native player passes timing updates to a local spectrum renderer. Run `python3 mobile/spectrum.py` with NumPy and FFmpeg after changing any audio.

Use the mobile build workflow, or run these commands from the repository root after building the site.

- Android 8 and up — JDK 17+, SDK platform 35 and build tools 35.0.0. Set ANDROID_HOME and run `bash mobile/android.sh`. Each run uses an ephemeral preview certificate. Preserve a publisher key privately before distributing updatable builds. A fresh test build with a different certificate cannot update an earlier installation in place.
- iOS 16 and up — On macOS with Xcode, run `bash mobile/ios.sh`. The resulting arm64 package needs a signing identity and provisioning before installation. For development, run `python3 mobile/xcode.py` on macOS, then open `dist-local/iPhone/SBW.xcodeproj`. Select the SBW target in Signing & Capabilities and choose your development team. Use an available bundle identifier if needed. Select a connected iPhone and press Run. The project includes the bundled library, usage of background audio and both icon sizes.

The website visualizer reads the playback spectrum directly via Web Audio. In the native builds the spectrum is precomputed at 16 frames per second. Saved file copies are exported through each platform’s document picker. Keep the app build and coverage checks out of the public web root.
