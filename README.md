# SynthBeatsWaves • Website and archive

A static, multi-page site for the SBW music community and label. It is separate from the XALPHYN personal site. The original homepage key art and each of the 17 square vector covers are visual assets; the animated projected waveform does not play sound. Reduced-motion visitors get the still artwork. Players are opt-in, with no autoplay.

## Review locally

Requires Python 3.11+ and optionally Git. From the repository root:

```sh
python3 build.py
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000. Don't open index.html directly from the ZIP; internal links expect an HTTP server. After building, you can serve `dist/` on any static HTTP server.

## Publish from GitHub to Netlify

1. Unzip the project. In the intended SynthBeatsWaves GitHub repository, add the contents of the project folder at the root (the same level as `build.py` and `netlify.toml`). Don't replace an existing branch or repo if it contains other work.
2. In Netlify, import that repository and select the intended branch. `netlify.toml` sets the build command (`python3 build.py`) and publish directory (`dist`).
3. Open the production deploy on mobile and desktop. Netlify’s production URL is used for canonical URLs and the sitemap; set `SITE_URL` only if an explicit canonical custom domain is needed.
4. Before publishing the audio downloads, check the archive usage wording and your rights to offer the uploaded files. Replace the headline usage wording if there are track-specific exceptions. Add the remaining audio per the instructions below. Video links and collaborator profiles can be updated independently.

This package does not push any commits or publish to Netlify by itself.

## Update the archive

- `data/catalog.json`: 17 tracks and 27 video editions. Alternate versions use the same track page and are not marked slowed. The YouTube, Instagram and Threads links are the supplied edition-specific URLs. Dates, video duration and view counts are publication metadata; view counts are a snapshot, not live rankings. Near-midnight archive dates are shown in Pakistan local time where noted (OASIS December 26, 2025; Dreamy Souls first posted July 17, 2026; announced for July 18). 4K means labeled by the publisher, not an independent measurement.
- `data/editorial.json`: About documentary, articles and the three individual profiles. The profile photos and the official SBW logo are the exact assets supplied by XALPHYN. Third-party creator photos and linked video visuals are not covered by the site's audio reuse policy.
- `audio/`: user-provided audio files, preserved byte-for-byte. The files uploaded under .mp3 filenames were verified as AAC in an M4A container and packaged with the correct extension without transcoding. To add the remaining audio, save the source file as `audio/<YouTube video ID>.mp3` or `audio/<YouTube video ID>.m4a`, according to its real format, and add a matching entry in `data/audio-info.json` for the exact runtime/bitrate. Run the build again. No video ripping or music reconstruction is used as a fallback.
- `add_audio.py`: optional batch importer for exact catalog titles. On a machine with Python and ffprobe, run `python3 add_audio.py /path/to/audio-files/*.mp3`; the importer checks the real format and avoids overwriting an existing edition.
- `assets/` and `build.py`: visual styles, animation and templates. Track covers are generated as SVG during the build. Edit the source, not the generated `dist/`.
- `/contact/` points to official community channels. It intentionally doesn't collect or store inquiries.

The personal XALPHYN website isn't changed by this project. Cross-links go to existing public pages.

## Audio status at handoff

All 27 editions include their supplied audio. Source files are bundled once, not duplicated in the ZIP. The build produces the static website in `dist/`.
