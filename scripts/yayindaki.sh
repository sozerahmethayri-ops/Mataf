#!/usr/bin/env bash
# Kullanıcının indireceği APK (telefon işlemcisi arm64 için) açılıyor mu: android-smoke.yml, betik: yayindaki.sh,
# derle: hayir (~5 dk). Emülatör arm64 kodunu çevirerek çalıştırır; React Native'in SoLoader'ı ise kitaplıkları APK'nın
# lib/x86_64 bölümünde arayıp bulamaz ("couldn't find DSO to load: libreactnative.so"; gerçek telefonda olmaz). Bu yüzden
# kitaplıklar APK'dan çıkarılıp uygulamanın lib/arm64 klasörüne konur.
set -u
PKG=app.mataf.navigator
mkdir -p smoke arm
say() { echo "$1" | tee -a smoke/status.txt; }
shot() { adb exec-out screencap -p > "smoke/screen-$1.png" || true; }
open() { adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://$1' $PKG" >/dev/null 2>&1; }
curl -sSLf -o arm/mataf.apk https://github.com/sozerahmethayri-ops/Mataf/releases/download/apk-latest/mataf.apk || { say "APK indirilemedi"; cp smoke/status.txt smoke/crash.txt; exit 0; }
unzip -qo arm/mataf.apk 'lib/arm64-v8a/*' -d arm
sleep 60
say "kurulum: $(adb install -g arm/mataf.apk 2>&1 | tail -1)"
adb root >/dev/null; sleep 5; adb wait-for-device
dir=$(adb shell pm path "$PKG" | tr -d '\r' | sed 's/^package://; s#/base.apk$##')
adb shell mkdir -p "$dir/lib/arm64"
adb push arm/lib/arm64-v8a/. "$dir/lib/arm64/" >/dev/null
adb shell "chmod -R 755 '$dir/lib'; restorecon -R '$dir/lib'"
adb emu geo fix 39.82625 21.42295 || true
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 45; shot "80-karsilama"
say "sürüm: $(adb shell dumpsys package "$PKG" | grep -oE 'version(Name=[0-9.]+|Code=[0-9]+)' | head -2 | tr '\n' ' ')"
open "hosgeldin?bitti=1"; sleep 20; shot "81-ana"
open vakitler; sleep 20; shot "82-vakitler"
open harita; sleep 40; shot "83-harita"
open "kuran/18"; sleep 25; shot "84-kuran"
if adb shell pidof "$PKG" >/dev/null; then say "uygulama: açık"; else say "uygulama: kapandı"; fi
adb logcat -d -b all > smoke/logcat.txt
{ cat smoke/status.txt; grep -A30 -E "FATAL EXCEPTION|Fatal signal|Abort message" smoke/logcat.txt | grep -E "AndroidRuntime|DEBUG|libc" | head -40; } > smoke/crash.txt
exit 0
