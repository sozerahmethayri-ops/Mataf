#!/usr/bin/env bash
# GEÇİCİ: mushafta sayfa çevirme denemesi. Seçenekler (mushaf?dn=): 0 şimdiki, 1 durum çubuğu hiç gizlenmez,
# 2 sayfa sarmalayıcısı basılabilir değil, 3 âyet basılabilir değil, 4 snapToInterval, 5 üst çubuk hiç gizlenmez
set -u
APK="$1"; PKG=app.mataf.navigator; mkdir -p smoke; : > smoke/status.txt
sleep 45
adb install -r -g "$APK" || { echo "kurulamadı" > smoke/crash.txt; exit 0; }
adb emu geo fix 39.82625 21.42295 || true
adb logcat -c; adb logcat -G 16M || true
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 12
adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://hosgeldin?bitti=1' $PKG" >/dev/null 2>&1; sleep 4
SIZE=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); W=${SIZE%x*}; H=${SIZE#*x}
open() { adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://$1' $PKG" >/dev/null 2>&1; }
shot() { adb exec-out screencap -p > "smoke/screen-$1.png" || true; }
note() { adb shell log -t ReactNativeJS "'[mushaf] ---- $1'"; echo "$1" >> smoke/status.txt; }
right() { adb shell input swipe $(( W * 15 / 100 )) "$1" $(( W * 85 / 100 )) "$1" "$2"; }
echo "ekran $SIZE, ölçek $(adb shell settings get global animator_duration_scale)" >> smoke/status.txt
for v in 0 1 2 3 4 5; do
  adb shell am force-stop "$PKG"; sleep 1
  open "mushaf?p=2&dn=$v"; sleep 9; shot "$v-a-acilis"
  # Üst çubuk açılıştan 6 sn sonra gizlenir; dokununca gelir
  adb shell input tap $(( W / 2 )) $(( H * 85 / 100 )); sleep 1; shot "$v-b-dokun"
  note "v$v üst çubuk açıkken 250 ms"; right $(( H / 2 )) 250; sleep 2; shot "$v-c-cubuk-acik"
  sleep 7
  note "v$v üst çubuk gizliyken 250 ms"; right $(( H / 2 )) 250; sleep 2; shot "$v-d-cubuk-gizli"
  note "v$v gizliyken 800 ms"; right $(( H / 2 )) 800; sleep 2; shot "$v-e-yavas"
  note "v$v gizliyken boş alandan"; right $(( H * 86 / 100 )) 250; sleep 2; shot "$v-f-bos"
done
adb shell settings put global animator_duration_scale 1
adb shell am force-stop "$PKG"; sleep 1; open "mushaf?p=2&dn=0"; sleep 11
note "v0 animasyon açık 250 ms"; right $(( H / 2 )) 250; sleep 2; shot "6-animasyonlu"
note "v0 animasyon açık 600 ms"; right $(( H / 2 )) 600; sleep 2; shot "7-animasyonlu-yavas"
adb logcat -d > smoke/logcat.txt
grep -F '[mushaf]' smoke/logcat.txt | sed 's/^\([^ ]* [^ ]*\) .*\[mushaf\]/\1/' >> smoke/status.txt
grep -n -A20 -E "Process: $PKG" smoke/logcat.txt > smoke/crash.txt || echo "çökme kaydı yok" > smoke/crash.txt
