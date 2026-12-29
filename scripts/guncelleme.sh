#!/usr/bin/env bash
# Güncelleme denemesi (android-smoke.yml, betik: guncelleme.sh): uygulamayı telefonunda bulunduran kullanıcının yaşayacağı
# şey. Yayındaki APK'nın üstüne bu dalın APK'sı kurulabiliyor mu (imza, sürüm kodu); eski sürümde girilen dil, palet,
# namaz kaydı ve kutu güncellemeden sonra duruyor mu, karşılama ekranı yeniden çıkıyor mu.
# Yayındaki APK telefon işlemcisi (arm64) için derlenir ve emülatörde açılmaz; kayıtlar için aynı sürümün emülatör
# derlemesi (eski.apk, iş akışı main'den derler) kullanılır.
set -u
APK="$1"
OLD=eski.apk
PKG=app.mataf.navigator
mkdir -p smoke
say() { echo "$1" | tee -a smoke/status.txt; }
shot() { adb exec-out screencap -p > "smoke/screen-$1.png" || true; }
open() { adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://$1' $PKG" >/dev/null 2>&1; }
start() { adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; }
home() { adb shell input keyevent KEYCODE_HOME; }
# Başlatıcı kutuyu ilk ya da sonraki sayfaya koyar: ana ekranın ilk iki sayfası
pages() { home; sleep 3; home; sleep 3; shot "$1-1"; adb shell input swipe $(( W * 85 / 100 )) $(( H / 2 )) $(( W * 15 / 100 )) $(( H / 2 )) 250; sleep 3; shot "$1-2"; }
# Kutu eklendi mi: sağlayıcı kaydının yanında kurulu kutunun satırı da var
pinned() { [ "$(adb shell dumpsys appwidget | grep -c '\.PrayerWidgetProvider')" -ge 2 ]; }
version() { adb shell dumpsys package "$PKG" | grep -oE 'version(Name=[0-9.]+|Code=[0-9]+)' | head -2 | tr '\n' ' '; }
ui() { adb exec-out uiautomator dump /dev/tty 2>/dev/null > smoke/ui.xml; }
nodes() { grep -oE "<node [^>]*(text|content-desc)=\"($1)\"[^>]*>" smoke/ui.xml; }
center() { grep -oE 'bounds="[^"]+"' | grep -oE '[0-9]+' | tr '\n' ' ' | awk 'NF>=4{print int(($1+$3)/2), int(($2+$4)/2)}'; }
SIZE=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); W=${SIZE%x*}; H=${SIZE#*x}
seek() { # $1 ad, $2 kaçıncı eşleşme: ekranda yoksa sayfayı aşağı kaydırarak arar
  local at
  for _ in 1 2 3 4 5 6 7 8; do
    ui; at=$(nodes "$1" | sed -n "${2:-1}p" | center)
    [ -n "$at" ] && { echo "$at"; return 0; }
    adb shell input swipe $(( W / 2 )) $(( H * 70 / 100 )) $(( W / 2 )) $(( H * 45 / 100 )) 400; sleep 2
  done
  return 1
}
tap() { local at; at=$(seek "$1" "${2:-1}") || { say "bulunamadı: $1"; return 1; }; adb shell input tap $at; }
# Başlatıcının ekleme penceresi ara sıra öne gelmiyor, düğmesi de her zaman okunmuyor: en çok üç kez istenir, düğmenin
# olası yerlerine de dokunulur (smoke.sh'teki gibi)
pin() {
  local at p
  for _ in 1 2 3; do
    home; sleep 2; open "vakitler?widget=1"; sleep 8
    ui; at=$(nodes "Add to home screen|Add automatically|Add" | head -1 | center)
    [ -n "$at" ] && { adb shell input tap $at; sleep 5; }
    for p in "700 950" "850 930" "750 930"; do
      pinned && return 0
      adb shell input tap $(( W * ${p% *} / 1000 )) $(( H * ${p#* } / 1000 )); sleep 4
    done
    pinned && return 0
  done
  return 1
}
# Açılış ekranı (0.30.0, Android 12+): soğuk açılışta art arda görüntü alınır, zemini düz olanların rengi yazılır.
# Kâğıt dokulu uygulama ekranı ve ana ekranın duvar kâğıdı düz değildir, sayılmaz. İlk düz görüntü saklanır.
splash() { # $1 görüntünün adı
  adb shell am force-stop "$PKG"; home; sleep 4
  start &
  for i in $(seq 1 16); do adb exec-out screencap > "smoke/acilis-$i.bin" 2>/dev/null; done; wait
  python3 - "$1" <<'PY'
import struct, sys, zlib
seen = []
for i in range(1, 17):
    b = open('smoke/acilis-%d.bin' % i, 'rb').read()
    if len(b) < 16: continue
    w, h = struct.unpack('<II', b[:8]); p = b[len(b) - w * h * 4:]
    at = lambda x, y: tuple(p[(y * w + x) * 4:(y * w + x) * 4 + 3])
    points = {at(w * x // 100, h * y // 100) for x in (4, 96) for y in (12, 30, 50, 70, 88)}
    if len(points) != 1: continue
    c = '#%02X%02X%02X' % points.pop()
    if c in seen: continue
    seen.append(c)
    rows = b''.join(b'\0' + p[y * w * 4:(y + 1) * w * 4] for y in range(h))
    part = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    open('smoke/screen-%s-%d.png' % (sys.argv[1], len(seen)), 'wb').write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + part(b'IDAT', zlib.compress(rows)) + part(b'IEND', b''))
print(' '.join(seen) or 'görülmedi')
PY
  rm -f smoke/acilis-*.bin
}
# Dünün sabah namazı: haftalık tablodaki ikinci satır (ilki bugün)
FAJR='[^"]*, Sabah'
fajr() { seek "$FAJR" 2 >/dev/null; nodes "$FAJR" | sed -n 2p | grep -oE ' checked="[a-z]+"'; }

# Bekleyen ezan alarmları
ezanlar() { adb shell dumpsys alarm 2>/dev/null | awk '/Removal history:/{exit} /tag=.*expo.modules.notifications/{n++} END{print n+0}'; }
dilim() { adb shell cmd alarm set-timezone "$1" >/dev/null 2>&1; sleep 2; adb shell getprop persist.sys.timezone | tr -d '\r'; }

sleep 60
say "saat dilimi: $(dilim Asia/Riyadh)"
curl -sSLf -o yayindaki.apk https://github.com/sozerahmethayri-ops/Mataf/releases/download/apk-latest/mataf.apk
say "yayındaki APK'nın kurulumu: $(adb install -g yayindaki.apk 2>&1 | tail -1)"
say "üstüne bu dalın kurulumu: $(adb install -r -g "$APK" 2>&1 | tail -1)"
adb uninstall "$PKG" >/dev/null 2>&1

say "eski sürümün kurulumu: $(adb install -g "$OLD" 2>&1 | tail -1)"
adb emu geo fix 39.82625 21.42295 || true
adb logcat -c
start; sleep 20; shot "90-eski-acilis"
open "hosgeldin?bitti=1"; sleep 5
# Konum gelsin ki kutunun vakitleri yazılsın: harita GPS'i açar
open harita; sleep 10; adb emu geo fix 39.82625 21.42295 || true; sleep 20
open ayarlar; sleep 6
tap "Türkçe"; sleep 5
open ayarlar; sleep 6
tap "Gül|Rose"; sleep 5; shot "91-eski-ayarlar"
if pin; then say "kutu: eklendi"; else say "kutu: eklenemedi"; fi
open vakitler; sleep 10
open namaz-takibi; sleep 8
seek "$FAJR" 2 >/dev/null; tap "$FAJR" 2; sleep 3
say "eski sürüm: $(version)| dünün sabahı $(fajr)"
shot "92-eski-takip"
open bildirimler; sleep 6; tap "Ezan yaklaşınca bildir" 2; sleep 20; e0=$(ezanlar); shot "92b-eski-ezan"
pages "93-eski-ana-ekran"
adb logcat -d > smoke/logcat-eski.txt

adb logcat -c
say "güncelleme: $(adb install -r -g "$APK" 2>&1 | tail -1)"
# Uygulama açılmadan önce ana ekrandaki kutu ve ezan alarmları
sleep 15; pages "94-yeni-ana-ekran"; e1=$(ezanlar)
if pinned; then say "kutu: güncellemeden sonra duruyor"; else say "kutu: güncellemeden sonra yok"; fi
start; sleep 12; shot "95-yeni-acilis"
ui; if nodes "Hoş geldiniz|Welcome" >/dev/null; then say "karşılama ekranı: yeniden çıktı"; else say "karşılama ekranı: çıkmadı"; fi
open namaz-takibi; sleep 8
say "yeni sürüm: $(version)| dünün sabahı $(fajr)"
shot "96-yeni-takip"; e2=$(ezanlar)
open ayarlar; sleep 6
if seek "Gül" >/dev/null; then say "dil: Türkçe kaldı"; else say "dil: Türkçe değil"; fi
shot "97-yeni-ayarlar"
pages "98-acildiktan-sonra"
say "açılış ekranı (Gül): $(splash 99a-acilis-gul)"
sleep 10; open ayarlar; sleep 6; tap "Koyu"; sleep 4
say "açılış ekranı (Gül, uygulamada Koyu, telefon açık): $(splash 99b-acilis-koyu)"
sleep 10; open ayarlar; sleep 6; shot "99c-koyu"; tap "Sistem"; sleep 5; shot "99d-sistem"
say "açılış ekranı (yeniden Sistem): $(splash 99e-acilis-sistem)"
sleep 10
# Bildirim simgesinin rengi paletten: Gül'de #BE1357 ("Kıldım" yazısını Android 12+ kendi renginde yazar)
open "bildirimler?deneme=1"; sleep 12
say "bildirim rengi (Gül): $(adb shell dumpsys notification --noredact | grep "pkg=$PKG" | grep -oE 'color=0x[0-9a-f]+' | sort -u | tr '\n' ' ')"
adb shell cmd statusbar expand-notifications; sleep 3; shot "99f-bildirim"; adb shell cmd statusbar collapse
# Yedek dosyası: paylaşma penceresi açılmalı; Zümrüt paletli dosya Ayarlar'dan seçilip geri yüklenince uygulama yeniden
# açılır ve Zümrüt olur (kullanıcı eski telefonundan yenisine böyle geçer)
Y=mataf-yedek-2026-12-01.json
printf '%s' '{"app":"MATAF","version":"0.30.0","at":"2026-12-01T10:00:00.000Z","data":{"mataf.lang":"tr","theme:prefs":"{\"palette\":\"zumrut\",\"mode\":\"light\"}"}}' > "smoke/$Y"
adb push "smoke/$Y" /sdcard/Download/ >/dev/null
adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d "file:///sdcard/Download/$Y" >/dev/null
dokun() { local at; ui; at=$(nodes "$1" | tail -1 | center); [ -n "$at" ] && adb shell input tap $at; }
open ayarlar; sleep 6; tap "Yedekle[^\"]*"; sleep 6; shot "99i-yedek-paylas"; adb shell input keyevent KEYCODE_BACK; sleep 3
open ayarlar; sleep 6; tap "Yedekten geri yükle[^\"]*"; sleep 3; shot "99j-geri-yukle"; dokun "Yedekten geri yükle"; sleep 6
dokun "$Y" || { dokun "Show roots|Navigate up"; sleep 2; dokun "Downloads"; sleep 3; dokun "$Y"; }
sleep 6; shot "99k-yuklendi"
if dokun "Yeniden başlat"; then say "yedek dosyası: geri yüklendi"; else say "yedek dosyası: yüklenemedi"; fi
sleep 14; shot "99l-yedekten-sonra"
if adb shell pidof "$PKG" >/dev/null; then say "uygulama: açık"; else say "uygulama: kapandı"; fi
# Konum izni kapanırsa (0.30.0) ezanlar aynı yerde son bilinen yere göre sürer; telefon başka ülkeye geçince (saat dilimi
# değişir) eski yerin planı silinir. Zorla durdurmak alarmları da sildiği için ikinci adımda süreç yalnız kapatılır.
for x in FINE COARSE; do adb shell pm revoke "$PKG" "android.permission.ACCESS_${x}_LOCATION"; done
izinsiz() { # uygulamayı açar, konum sorusuna "verme" der, alarmları sayar
  local at
  start; sleep 8
  for _ in 1 2 3; do ui; at=$(nodes "Don.t allow|İzin verme" | head -1 | center); [ -n "$at" ] && { adb shell input tap $at; break; }; sleep 2; done
  sleep 25; ezanlar
}
adb shell am force-stop "$PKG"; sleep 2; e3=$(izinsiz); shot "99g-izinsiz"
home; for _ in $(seq 1 15); do adb shell am kill "$PKG"; sleep 4; adb shell pidof "$PKG" >/dev/null || break; done
adb shell pidof "$PKG" >/dev/null && k=hayır || k=evet
z=$(dilim Europe/Istanbul); e4=$(ezanlar); e5=$(izinsiz); shot "99h-baska-ulke"
say "ezan alarmı: eski sürümde ${e0:-yok}, güncellenince açılmadan $e1, açılınca $e2; konum izni kapalıyken $e3; süreç kapatıldı $k, $z diliminde açılmadan $e4, açılınca $e5"
adb logcat -d > smoke/logcat.txt
{ cat smoke/status.txt; grep -h -n -A30 -E "Process: $PKG" smoke/logcat-eski.txt smoke/logcat.txt; } > smoke/crash.txt
exit 0
