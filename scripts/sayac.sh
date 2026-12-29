#!/usr/bin/env bash
# Tek seferlik deneme: tavaf ve sa'y sayacı ekran kapalıyken sayıyor mu (android-smoke.yml, betik: sayac.sh).
set -u
PKG=app.mataf.navigator
mkdir -p smoke
say() { echo "$1" | tee -a smoke/status.txt; }
shot() { adb exec-out screencap -p > "smoke/screen-$1.png" || true; }
open() { adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://$1' $PKG" >/dev/null 2>&1; }
ui() { adb exec-out uiautomator dump /dev/tty 2>/dev/null > smoke/ui.xml; }
centerOf() {
  ui; local b
  b=$(grep -oE "<node [^>]*(text|content-desc)=\"($1)\"[^>]*bounds=\"\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]\"" smoke/ui.xml | head -1 | grep -oE 'bounds="[^"]+"' | grep -oE '[0-9]+' | tr '\n' ' ')
  [ -n "$b" ] || return 1
  set -- $b; echo "$(( ($1 + $3) / 2 )) $(( ($2 + $4) / 2 ))"
}
seekText() {
  local k from=70 to=40
  for k in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
    centerOf "$1" && return 0
    [ "$k" = 7 ] && { from=40; to=70; }
    adb shell input swipe $(( W / 2 )) $(( H * from / 100 )) $(( W / 2 )) $(( H * to / 100 )) 300; sleep 1
  done
  return 1
}
# Kâbe çevresinde 40 m yarıçapta: $1'den $2 dereceye, adım başına 8° (Hacerü'l-Esved hizası 0)
tur() {
  python3 - "$1" "$2" > smoke/yol.txt <<'PY'
import math, sys
a, b = float(sys.argv[1]), float(sys.argv[2])
while a <= b:
    t = math.radians(110.38 - a)
    lat = 21.4225165 + 40 * math.cos(t) / 111320
    print('%.7f %.7f' % (39.826182 + 40 * math.sin(t) / (111320 * math.cos(math.radians(21.4225165))), lat))
    a += 8
PY
  yuru
}
# Safâ'dan Merve'ye $1 m'den $2 m'ye, adım başına 4 m
mesa() {
  python3 - "$1" "$2" > smoke/yol.txt <<'PY'
import math, sys
a, b = float(sys.argv[1]), float(sys.argv[2])
L = math.hypot(-30, -390); ux, uy = -30 / L, -390 / L
s = 4 if b > a else -4
while (a <= b) if s > 0 else (a >= b):
    x, y = 118 + ux * a, 84 + uy * a
    print('%.7f %.7f' % (39.826182 + x / (111320 * math.cos(math.radians(21.4225165))), 21.4225165 - y / 111320))
    a += s
PY
  yuru
}
yuru() { local lng lat; while read -r lng lat; do adb emu geo fix "$lng" "$lat" >/dev/null 2>&1 </dev/null; sleep 0.9; done < smoke/yol.txt; }
hizmet() { adb shell dumpsys activity services "$PKG" | tr -d '\r' | grep -A25 LocationForegroundService | grep -c 'isForeground=true' || true; }
yazi() { adb shell dumpsys notification --noredact | tr -d '\r' | awk '/NotificationRecord\(.*expo.location.next/{f=1} f&&/android.title=|android.text=/{print} /android.text=/{if(f)exit}' | sed 's/^ *//' | tr '\n' ' '; }
uyu() { adb shell dumpsys battery unplug; adb shell input keyevent KEYCODE_SLEEP; sleep 1; adb shell dumpsys power | grep -oE 'mWakefulness=[A-Za-z]+' | head -1; }
uyan() { adb shell input keyevent KEYCODE_WAKEUP; sleep 2; shot "$1-kilit"; adb shell wm dismiss-keyguard; sleep 3; adb shell dumpsys battery reset; shot "$1"; }
sleep 60
say "kurulum: $(adb install -r -g "$1" 2>&1 | tail -1)"
adb emu geo fix 39.8265 21.42215 || true
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 14
open "hosgeldin?bitti=1"; sleep 4
SIZE=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); W=${SIZE%x*}; H=${SIZE#*x}
tur -60 -52
open tavaf; sleep 9; shot 01-tavaf
if at=$(seekText "Tavafa başla|Start tawaf|ابدأ الطواف"); then adb shell input tap $at; else say "başla düğmesi bulunamadı"; fi
sleep 5; shot 02-basladi
say "başlayınca: hizmet $(hizmet), $(yazi)"
t0=$(adb shell "date '+%m-%d %H:%M:%S.000'" | tr -d '\r')
say "uyku: $(uyu)"
tur -52 750
say "iki şavt sonra (ekran kapalı $(adb shell dumpsys power | grep -oE 'mWakefulness=[A-Za-z]+' | head -1 | tr -d '\r')): $(yazi)"
adb shell dumpsys deviceidle force-idle light | tr -d '\r' >> smoke/status.txt
tur 758 1480
say "dört şavt sonra (light idle): $(yazi)"
adb shell dumpsys deviceidle unforce >/dev/null
uyan 03-dort
{ echo "# ses istekleri $t0"; adb logcat -d -T "$t0" | grep -iE 'synthesis|synthesize|audiofocus|requestAudioFocus' | head -80; } > smoke/tts.txt
say "ekran kapalıyken cihaz sesi isteği: $(grep -ciE 'synth' smoke/tts.txt)"
say "uyku: $(uyu)"
tur 1488 2570
say "yedi şavt sonra: hizmet $(hizmet), $(yazi)"
for k in 1 2 3 4 5 6 7 8 9; do tur 2570 2690; h=$(hizmet); [ "$h" = 0 ] && break; done
say "son sözlerden sonra ($k × ~17 sn): hizmet $h"
uyan 04-bitti
# Sa'y: hemen ardından
mesa -4 2
open say; sleep 9
if at=$(seekText "Sa’ye başla|Start sa‘y|ابدأ السعي"); then adb shell input tap $at; else say "sa'y başla düğmesi bulunamadı"; fi
sleep 5; shot 05-say
say "sa'y başlayınca: hizmet $(hizmet), $(yazi)"
say "uyku: $(uyu)"
mesa 0 392
say "bir şavt sonra: $(yazi)"
mesa 392 150
uyan 06-say
adb shell input keyevent KEYCODE_BACK; sleep 3; adb shell input keyevent KEYCODE_BACK; sleep 3
say "ekrandan çıkınca: hizmet $(hizmet)"
shot 07-cikis
if adb shell pidof "$PKG" >/dev/null; then say "uygulama: açık"; else say "uygulama: kapandı"; fi
adb logcat -d -b all > smoke/logcat.txt
grep -E "sayaç|ExpoLocation|LocationForeground|ForegroundService" smoke/logcat.txt | grep -iE "mataf|sayaç|ExpoLocation|LocationForeground" | head -80 > smoke/konum.txt || true
[ -s smoke/konum.txt ] || echo "boş" > smoke/konum.txt
{ cat smoke/status.txt; grep -A30 -E "FATAL EXCEPTION|Fatal signal|Abort message" smoke/logcat.txt | grep -E "AndroidRuntime|DEBUG|libc" | head -40; } > smoke/crash.txt
exit 0
