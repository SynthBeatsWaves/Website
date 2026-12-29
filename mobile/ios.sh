#!/usr/bin/env bash
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
app="$work/Payload/SBW.app"
mkdir -p "$app"
python3 build.py
python3 mobile/bundle.py "$app/library"
xcrun --sdk iphoneos swiftc -swift-version 5 -parse-as-library -O -target arm64-apple-ios16.0 -sdk "$(xcrun --sdk iphoneos --show-sdk-path)" mobile/Player.swift -o "$app/SBW"
sips -z 120 120 assets/player-192.png --out "$app/Icon@2x.png"
sips -z 180 180 assets/player-192.png --out "$app/Icon@3x.png"
python3 - "$app" <<'PY'
import sys,plistlib
from pathlib import Path
p=dict(CFBundleIdentifier="app.synthbeatswaves.player",CFBundleName="SBW",CFBundleDisplayName="SBW Player",CFBundleExecutable="SBW",CFBundleVersion="1",CFBundleShortVersionString="1.0",CFBundlePackageType="APPL",MinimumOSVersion="16.0",UIDeviceFamily=[1],UIBackgroundModes=["audio"],CFBundleSupportedPlatforms=["iPhoneOS"],LSRequiresIPhoneOS=True,UILaunchScreen={},CFBundleIcons={"CFBundlePrimaryIcon":{"CFBundleIconFiles":["Icon"]}})
Path(sys.argv[1],"Info.plist").write_bytes(plistlib.dumps(p))
PY
plutil -lint "$app/Info.plist"
file "$app/SBW"
dest="$PWD/SBW-unsigned.ipa"
(cd "$work" && zip -qr "$dest" Payload)
unzip -tq "$dest"
