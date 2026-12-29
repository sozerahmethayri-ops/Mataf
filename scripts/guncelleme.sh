#!/usr/bin/env bash
# Güncelleme denemesi (android-smoke.yml, betik: guncelleme.sh): yayındaki APK kurulur; dil, palet, namaz kaydı ve ayraç
# girilir; üstüne bu dalın APK'sı kurulur. İmza tutmalı, uygulama açılmalı, kayıtlar durmalı, karşılama ekranı çıkmamalı.
# Yayındaki APK telefonlar için (arm64) derlenir; emülatör onu çevirerek çalıştırır, bu yüzden beklemeler uzun.
set -u
APK="$1"
PKG=app.mataf.navigator
OLD=https://github.com/sozerahmethayri-ops/Mataf/releases/download/apk-latest/mataf.apk
mkdir -p smoke
say() { echo "$1" | tee -a smoke/status.txt; }
shot() { adb exec-out screencap -p > "smoke/screen-$1.png" || true; }
open() { adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://$1' $PKG" >/dev/null 2>&1; }
start() { adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; }
version() { adb shell dumpsys package "$PKG" | grep -oE 'version(Name=[0-9.]+|Code=[0-9]+)' | head -2 | tr '\n' ' '; }
ui() { adb exec-out uiautomator dump /dev/tty 2>/dev/null > smoke/ui.xml; }
nodes() { grep -oE "<node [^>]*(text|content-desc)=\"($1)\"[^>]*>" smoke/ui.xml; }
center() { grep -oE 'bounds="[^"]+"' | grep -oE '[0-9]+' | tr '\n' ' ' | awk 'NF>=4{print int(($1+$3)/2), int(($2+$4)/2)}'; }
SIZE=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); W=${SIZE%x*}; H=${SIZE#*x}
seek() { # $1 ad, $2 kaçıncı eşleşme: ekranda yoksa sayfayı aşağı kaydırarak arar
  local k at
  for k in 1 2 3 4 5 6 7 8; do
    ui; at=$(nodes "$1" | sed -n "${2:-1}p" | center)
    [ -n "$at" ] && { echo "$at"; return 0; }
    adb shell input swipe $(( W / 2 )) $(( H * 70 / 100 )) $(( W / 2 )) $(( H * 45 / 100 )) 400; sleep 2
  done
  return 1
}
tap() { local at; at=$(seek "$1" "${2:-1}") || { say "bulunamadı: $1"; return 1; }; adb shell input tap $at; }
finish() { # çökme satırları ve özet; ilk satırlar iş akışında uyarı olarak da görünür
  adb logcat -d > smoke/logcat.txt
  { cat smoke/status.txt; grep -n -A30 -E "Process: $PKG" smoke/logcat.txt; } > smoke/crash.txt
  exit 0
}

sleep 60
curl -sSLf -o /tmp/eski.apk "$OLD" || { say "yayındaki APK indirilemedi"; finish; }
say "eski sürümün kurulumu: $(adb install -g /tmp/eski.apk 2>&1 | tail -1)"
adb emu geo fix 39.82625 21.42295 || true
adb logcat -c
start; sleep 45; shot "90-eski-acilis"
open "hosgeldin?bitti=1"; sleep 10
open ayarlar; sleep 15
tap "Türkçe"; sleep 6
tap "Gül|Rose"; sleep 6; shot "91-eski-ayarlar"
# Dünün sabah namazı: tablodaki ikinci satır (ilki bugün)
open namaz-takibi; sleep 15
tap "[^\"]*, Sabah" 2; sleep 3
ui; say "eski sürüm: $(version)| dünün sabahı $(nodes "[^\"]*, Sabah" | sed -n 2p | grep -oE ' checked="[a-z]+"')"
shot "92-eski-takip"
# Kur'an'da kalınan yer kendiliğinden saklanır
open "kuran/18?a=10"; sleep 15; shot "93-eski-kuran"
adb shell input keyevent KEYCODE_HOME; sleep 6

say "güncelleme: $(adb install -r -g "$APK" 2>&1 | tail -1)"
adb logcat -c
start; sleep 20; shot "94-yeni-acilis"
ui; nodes "Başla|Start" >/dev/null && say "karşılama ekranı: yeniden çıktı" || say "karşılama ekranı: çıkmadı"
open namaz-takibi; sleep 8
seek "[^\"]*, Sabah" 2 >/dev/null
say "yeni sürüm: $(version)| dünün sabahı $(nodes "[^\"]*, Sabah" | sed -n 2p | grep -oE ' checked="[a-z]+"')"
shot "95-yeni-takip"
open ayarlar; sleep 6; seek "Gül" >/dev/null && say "dil: Türkçe kaldı" || say "dil: Türkçe değil"
shot "96-yeni-ayarlar"
open kuran; sleep 8; shot "97-yeni-kuran"
adb shell pidof "$PKG" >/dev/null && say "uygulama: açık" || say "uygulama: kapandı"
finish
