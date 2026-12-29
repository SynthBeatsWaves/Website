#!/usr/bin/env bash
set -euo pipefail
python3 mobile/xcode.py
cd dist-local/iPhone
xcodebuild -project SBW.xcodeproj -target SBW -configuration Debug -sdk iphonesimulator CODE_SIGNING_ALLOWED=NO CONFIGURATION_BUILD_DIR="$PWD/Simulator" build
device=$(xcrun simctl list -j devices available | python3 -c 'import json,sys;print(next(d["udid"] for r,ds in sorted(json.load(sys.stdin)["devices"].items(),reverse=True) if ".iOS-" in r for d in ds if d["name"].startswith("iPhone")))')
xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" Simulator/SBW.app
xcrun simctl launch "$device" app.synthbeatswaves.player
sleep 16
xcrun simctl io "$device" screenshot ../../iPhone.png
xcrun simctl terminate "$device" app.synthbeatswaves.player
