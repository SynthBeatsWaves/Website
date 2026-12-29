#!/usr/bin/env bash
set -euo pipefail
sdk="$ANDROID_HOME/cmdline-tools/latest/bin"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
export ANDROID_AVD_HOME="$HOME/.android/avd"
mkdir -p "$ANDROID_AVD_HOME"
image="system-images;android-35;google_apis;x86_64"
"$sdk/sdkmanager" "$image" "emulator"
printf "no\n" | "$sdk/avdmanager" create avd -n sbw -k "$image" --force
find "$HOME/.android" -name sbw.ini
emulator -list-avds
if [[ ! -w /dev/kvm && -c /dev/kvm ]]; then
 echo "KERNEL==\"kvm\", OWNER=\"$(id -un)\", MODE=\"0660\"" | sudo tee /etc/udev/rules.d/99-sbw-ci-kvm.rules
 sudo udevadm control --reload-rules
 sudo udevadm trigger --name-match=kvm
 sudo udevadm settle
fi
"$ANDROID_HOME/emulator/emulator" -avd sbw -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader > "$RUNNER_TEMP/emu.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true; tail -20 "$RUNNER_TEMP/emu.log"' EXIT
for i in {1..100}; do
  kill -0 "$pid" || exit 1
  if [[ "$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" == 1 ]];then break;fi
  sleep 3
done
adb shell wm size 720x1440
adb shell wm density 280
adb shell input keyevent 82
adb install SBW.apk
adb shell am start -W app.synthbeatswaves.player/.Player
sleep 7
snap(){
 adb exec-out screencap -p > "$1.png"
 for attempt in 1 2 3 4; do
  adb shell rm -f /sdcard/tree.xml
  adb shell uiautomator dump /sdcard/tree.xml || continue
  adb exec-out cat /sdcard/tree.xml > "$1.xml"
  if grep -q 'android.widget.Button' "$1.xml"; then
    adb exec-out screencap -p > "$1.png"
    return
  fi
  sleep 2
 done
 echo "WebView accessibility tree unavailable on $1" >&2
 return 1
}
snap library
adb logcat -d | grep -E 'CONSOLE|AndroidRuntime|synthbeatswaves.player' | tail -25 || true
tap(){
 coords=$(python3 - "$1" "$2" <<'PY'
import re,sys,xml.etree.ElementTree as ET
for el in ET.parse(sys.argv[1]+'.xml').iter('node'):
 if sys.argv[2] in [el.get('text'),el.get('content-desc')]:
    a,b,c,d=map(int,re.findall(r'[0-9]+',el.get('bounds')))
    print((a+c)//2,(b+d)//2);break
else:raise SystemExit('control missing: '+sys.argv[2])
PY
)
 adb shell input tap $coords
 sleep 3
}
tap library Play
snap playing
grep -q 'Pause' playing.xml
tap playing 'Visualizer ↗'
sleep 12
adb logcat -d | grep -E 'CONSOLE|AndroidRuntime|Choreographer|chromium|ANR in' | tail -15 || true
snap spectrum
grep -qE 'Pause motion|Animate' spectrum.xml
adb shell input keyevent 4
sleep 1
tap playing People
snap community
grep -q MetsuVR community.xml
tap community Wiki
snap articles
tap articles Music
snap music
tap music 'Options for Dreamy Souls'
snap options
grep -q 'Save a copy to Files' options.xml
