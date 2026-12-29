#!/usr/bin/env bash
# İnternetsiz ve yavaş ağda ilk kullanım (android-smoke.yml, betik: internetsiz.sh): uygulama uçak kipinde ilk kez açılır,
# ağ isteyen ekranlar gezilir; sonra ağ 57 kbit'e düşürülür (kalabalık Harem). Her ekran ya içeriğini ya da ne olduğunu
# anlatan bir cümle göstermeli: boş sayfa, dönüp duran simge ya da "bulunamadı" (aranamadıysa) olmamalı. En son çevrimdışı
# paketin hepsi iner ve uçak kipinde harita, sûre ve mushaf paketten açılmalı. Görüntülere bakılır.
set -u
APK="$1"
PKG=app.mataf.navigator
mkdir -p smoke
say() { echo "$1" | tee -a smoke/status.txt; }
shot() { adb exec-out screencap -p > "smoke/screen-$1.png" || true; }
open() { adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://$1' $PKG" >/dev/null 2>&1; }
alive() { adb shell pidof "$PKG" >/dev/null || say "kapandı: $1"; }
ui() { adb exec-out uiautomator dump /dev/tty 2>/dev/null > smoke/ui.xml; }
tap() { # yazı ya da erişilebilirlik adı
  local at
  ui; at=$(grep -oE "<node [^>]*(text|content-desc)=\"($1)\"[^>]*>" smoke/ui.xml | head -1 | grep -oE 'bounds="[^"]+"' | grep -oE '[0-9]+' | tr '\n' ' ' | awk 'NF>=4{print int(($1+$3)/2), int(($2+$4)/2)}')
  [ -n "$at" ] && adb shell input tap $at || say "bulunamadı: $1"
}
gez() { # $1 görüntü öneki, $2 bekleme, sonra rotalar
  local on=$1 sn=$2 i=0 r
  shift 2
  for r in "$@"; do
    i=$((i + 1)); open "$r"; sleep "$sn"
    shot "$on-$(printf %02d $i)-$(echo "$r" | cut -d'?' -f1 | tr '/' '-')"; alive "$r"
  done
}
sleep 60
say "kurulum: $(adb install -r -g "$APK" 2>&1 | tail -1)"
adb emu geo fix 39.82625 21.42295 || true
adb shell cmd connectivity airplane-mode enable; sleep 5
say "uçak kipi: $(adb shell cmd connectivity airplane-mode | tr -d '\r')"
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 14; shot "10-karsilama"
open "hosgeldin?bitti=1"; sleep 12; shot "11-ana"
open ayarlar; sleep 6; tap "Türkçe"; sleep 6
gez 12 9 / vakitler kible harita "kuran/18" mushaf cami sehir ulasim otel acil "yapi/sultanahmet" "hadis/1" tefsir hutbe cevrimdisi navigasyon grup
open "vakit-yeri"; sleep 5; tap "İl, ilçe ya da şehir|City or town"; sleep 1; adb shell input text "zzqx"; sleep 6; shot "13-sehir-yok"
open ulasim; sleep 5; tap "Nereye[^\"]*|Where[^\"]*"; sleep 1; adb shell input text "jamarat"; sleep 6; shot "14-ulasim-ara"

adb emu network speed gprs || true
adb emu network delay gprs || true
adb shell cmd connectivity airplane-mode disable; sleep 20
say "uçak kipi: $(adb shell cmd connectivity airplane-mode | tr -d '\r'), ağ $(adb emu network status 2>/dev/null | grep -i speed | tr -d '\r' | tr '\n' ' ')"
adb shell am force-stop "$PKG"; open "/"; sleep 12; shot "15-yavas-ana"
gez 16 20 cami "kuran/2" sehir ulasim "hadis/2"
sleep 40; open cami; sleep 5; shot "17-yavas-cami-sonra"; open "kuran/2"; sleep 5; shot "18-yavas-kuran-sonra"

# Çevrimdışı paket: hızlı ağda hepsi indirilir (en çok 14 dk), sonra yine uçak kipi
adb emu network speed full || true
adb emu network delay none || true
open cevrimdisi; sleep 8; shot "20-paket-once"; tap "Hepsini indir[^\"]*|Download all[^\"]*"; t0=$(date +%s); sleep 10; shot "21-paket-iniyor"
for _ in $(seq 1 50); do
  ui; grep -qE '(text|content-desc)="(İniyor…|Sırada)[^"]*"' smoke/ui.xml || break
  [ $(( $(date +%s) - t0 )) -gt 840 ] && break
  sleep 12
done
say "paket: $(( $(date +%s) - t0 )) sn; $(grep -oE '(text|content-desc)="(İndirildi|İnemedi)[^"]*"' smoke/ui.xml | cut -d'"' -f2 | sort -u | tr '\n' ';')"
shot "22-paket-sonra"
adb shell cmd connectivity airplane-mode enable; sleep 5; adb shell am force-stop "$PKG"
gez 23 12 / cami sehir ulasim otel "kuran/2" "kuran/36" mushaf
if adb shell pidof "$PKG" >/dev/null; then say "uygulama: açık"; else say "uygulama: kapandı"; fi
adb logcat -d > smoke/logcat.txt
{ cat smoke/status.txt; grep -n -A30 -E "Process: $PKG" smoke/logcat.txt; grep -n "ReactNativeJS" smoke/logcat.txt | grep -iE "error|exception" | head -20; } > smoke/crash.txt
exit 0
