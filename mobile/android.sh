#!/usr/bin/env bash
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
tools="$ANDROID_HOME/build-tools/35.0.0"
jar="$ANDROID_HOME/platforms/android-35/android.jar"
mkdir -p "$work/res/drawable-nodpi" "$work/classes"
cp assets/player-192.png "$work/res/drawable-nodpi/icon.png"
python3 mobile/bundle.py "$work/assets"
"$tools/aapt2" compile --dir "$work/res" -o "$work/resources.zip"
"$tools/aapt2" link -o "$work/base.apk" --manifest mobile/AndroidManifest.xml -I "$jar" -A "$work/assets" -0 mp3 -0 m4a "$work/resources.zip"
javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$jar" -d "$work/classes" mobile/Player.java
"$tools/d8" --lib "$jar" --min-api 26 --output "$work" "$work"/classes/app/synthbeatswaves/player/*.class
(cd "$work" && zip -q base.apk classes.dex)
"$tools/zipalign" -f 4 "$work/base.apk" "$work/app.apk"
# A temporary development signature only. Production builds require a persistent publisher key.
keytool -genkeypair -keystore "$work/preview.p12" -storepass android -keypass android -alias preview -keyalg RSA -keysize 2048 -validity 3650 -dname "CN=SBW Preview"
"$tools/apksigner" sign --ks "$work/preview.p12" --ks-pass pass:android --out SBW.apk "$work/app.apk"
"$tools/apksigner" verify --verbose --print-certs SBW.apk
"$tools/aapt2" dump badging SBW.apk | head -20 || true
python3 - <<'PY'
import zipfile
z=zipfile.ZipFile("SBW.apk")
songs=[x for x in z.infolist() if x.filename.startswith('assets/audio/') and x.filename.endswith(('.mp3','.m4a'))]
assert len(songs)==27 and all(x.compress_type==0 for x in songs)
assert 'assets/index.html' in z.namelist() and z.testzip() is None
PY
