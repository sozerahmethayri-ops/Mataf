#!/usr/bin/env bash
# Yayındaki APK (telefonlar için, arm64) emülatörde açılıyor mu (android-smoke.yml, betik: yayindaki.sh, derle: hayir).
# Emülatör arm64 kodunu çevirerek çalıştırır; çökerse nedeni crash.txt ve logcat.txt'te.
set -u
PKG=app.mataf.navigator
mkdir -p smoke
curl -sSLf -o /tmp/yayindaki.apk https://github.com/sozerahmethayri-ops/Mataf/releases/download/apk-latest/mataf.apk || { echo "indirilemedi" > smoke/crash.txt; exit 0; }
sleep 60
echo "kurulum: $(adb install -g /tmp/yayindaki.apk 2>&1 | tail -1)" | tee smoke/status.txt
adb shell getprop ro.product.cpu.abilist >> smoke/status.txt
adb logcat -c
for n in 1 2; do
  adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 40
  adb exec-out screencap -p > "smoke/screen-yayindaki-$n.png" || true
  adb shell pidof "$PKG" >/dev/null && echo "açılış $n: açık" >> smoke/status.txt || echo "açılış $n: kapandı" >> smoke/status.txt
done
adb logcat -d -b all > smoke/logcat.txt
{ cat smoke/status.txt; grep -E "FATAL EXCEPTION|UnsatisfiedLink|Abort message|signal [0-9]+ |Fatal signal|Caused by|#0[0-9] pc|ndk_translation|berberis" smoke/logcat.txt | head -40; } > smoke/crash.txt
exit 0
