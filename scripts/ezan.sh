#!/usr/bin/env bash
# Tek seferlik deneme: kullanıcının ezan kaydı uygulama kapalıyken baştan sona okunuyor mu (android-smoke.yml, betik: ezan.sh).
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
tapText() { local c; c=$(centerOf "$1") || return 1; adb shell input tap $c; }
seekText() {
  local k from=70 to=40
  for k in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18; do
    centerOf "$1" && return 0
    [ "$k" = 10 ] && { from=40; to=70; }
    adb shell input swipe $(( W / 2 )) $(( H * from / 100 )) $(( W / 2 )) $(( H * to / 100 )) 300; sleep 1
  done
  return 1
}
calan() { adb shell dumpsys audio | tr -d '\r' | grep 'state:started' | grep -q 'usage=USAGE_NOTIFICATION'; }
# Bildirim sesi kaç saniye çaldı (başlaması için en çok $1 sn bekler)
dinle() {
  local t0 now ilk= son=
  t0=$(date +%s)
  while :; do
    now=$(( $(date +%s) - t0 ))
    if calan; then [ -n "$ilk" ] || ilk=$now; son=$now; elif [ -n "$ilk" ]; then break; fi
    { [ -z "$ilk" ] && [ $now -ge "$1" ]; } && break
    [ $now -ge $(( $1 + 90 )) ] && break
    sleep 1
  done
  [ -n "$ilk" ] && echo "$(( son - ilk )) sn çaldı (başlayana dek $ilk sn)" || echo "hiç çalmadı"
}
kanal() { adb shell dumpsys notification | tr -d '\r' | grep -F 'ezan-kendi' | grep -oE "ezan-kendi-[^',]*|mImportance=[0-9]|mSound=[^,]*" | sort -u | head -6 | tr '\n' ' '; }
# Kurulan plan: kütüphanenin kayıt dosyasındaki istekler ve bekleyen alarmlar
STORE=/data/data/$PKG/shared_prefs/expo.modules.notifications.SharedPreferencesNotificationsStore.xml
plan() { adb shell cat "$STORE" 2>/dev/null | grep -oE 'notification_request-[^"]*' | sed 's/notification_request-//' | sort > smoke/plan.txt
  adb shell dumpsys alarm | tr -d '\r' | awk '/Removal history:/{exit} /tag=.*expo.modules.notifications/{n++} END{print n+0}' > smoke/alarm-sayi.txt
  echo "kayıtlı $(wc -l < smoke/plan.txt), alarm $(cat smoke/alarm-sayi.txt), ilk: $(head -4 smoke/plan.txt | tr '\n' ' ')"; }
# Ekrandaki sonuç yazısı (en çok 45 sn beklenir)
sonuc() { local k t; for k in $(seq 1 15); do ui; t=$(grep -oE 'text="(All set|Could not be set|Notifications are not|The notifications could)[^"]*"' smoke/ui.xml | head -1); [ -n "$t" ] && { echo "$t (~$(( k * 3 )) sn)"; return; }; sleep 1; done; echo "yazı yok: $(grep -oE 'text="Setting up[^"]*"' smoke/ui.xml | head -1)"; }
kayitlar() { adb logcat -d -b all | grep -E "expo-notifications|ReactNativeJS|NotificationPlayer|RingtonePlayer|notification_enqueue|SecurityException|am_proc_start.*mataf|am_kill.*mataf|Location(Manager|Provider)|expo.modules.loc|AndroidRuntime" | grep -v "Skipping profile" | cut -c1-300 | tail -1500 > "smoke/log-$1.txt"; }
sonraki() { # telefonun saatine göre Mekke'de sıradaki vakit: ad ve an
  node -e '
const {CalculationMethod:M,Coordinates:C,PrayerTimes:P}=require("adhan");const n=Math.max(Number(process.argv[1]),Number(process.argv[2]))*1000,c=new C(21.4225,39.8262);
for(let i=0;i<3;i++){const t=new P(c,new Date(n+i*864e5),M.UmmAlQura());for(const k of ["fajr","dhuhr","asr","maghrib","isha"])if(t[k]-n>9e5){console.log(k,Math.floor(t[k]/1000));process.exit()}}' "$(adb shell date +%s | tr -d '\r')" "$son"
}
oldur() { local i; for i in $(seq 1 20); do adb shell am kill "$PKG"; sleep 1; adb shell pidof "$PKG" >/dev/null || { echo evet; return; }; sleep 4; done; echo hayır; }
son=0 # son denenen vakit: yeniden başlatınca saat geri döner, aynı vaktin bildirimi bir daha gelmez
vakit() { # $1: görüntü adı
  local v; v=$(sonraki); set -- "$1" $v; son=$3
  say "$1: sıradaki vakit $2, uygulama kapandı $(oldur)"
  adb shell date -u "@$(( $3 - 60 ))" >/dev/null; sleep 20 # atlanan "10 dk kaldı" bildirimi kısa sesiyle hemen gelir
  say "$1: bildirim sesi $(dinle 120)"
  adb shell cmd statusbar expand-notifications; sleep 3; shot "$1"; adb shell cmd statusbar collapse
  say "$1: $(plan)"; kayitlar "$1"
}
sleep 60
python3 - <<'PY'
import math, struct, wave
w = wave.open('smoke/ezan-deneme.wav', 'wb'); w.setparams((1, 2, 8000, 0, 'NONE', ''))
w.writeframes(b''.join(struct.pack('<h', int(9000 * math.sin(2 * math.pi * 330 * i / 8000))) for i in range(45 * 8000))); w.close()
PY
adb root >/dev/null; sleep 4; adb wait-for-device
adb shell settings put global auto_time 0
adb push smoke/ezan-deneme.wav /sdcard/Download/ >/dev/null
adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Download/ezan-deneme.wav >/dev/null
say "kurulum: $(adb install -r -g "$1" 2>&1 | tail -1)"
adb emu geo fix 39.8262 21.4225 || true
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 14
open "hosgeldin?bitti=1"; sleep 4
SIZE=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); W=${SIZE%x*}; H=${SIZE#*x}
adb emu geo fix 39.8262 21.4225 || true
open bildirimler; sleep 6
tapText "Ezan yaklaşınca bildir|Notify before adhan" || say "bildirim anahtarı bulunamadı"
say "açınca: $(sonuc)"; shot 01-acik; say "plan (konumla): $(plan)"
adb shell dumpsys location | tr -d '\r' | grep -E "last location|Location\[" | head -5 > smoke/konum.txt
tapText "Mekke|Makkah"; sleep 3; say "Mekke seçince: $(sonuc)"; shot 01b-mekke; say "plan (Mekke): $(plan)"
kayitlar 01-ayar
if at=$(seekText "Ezan kaydı seç|Choose adhan recording"); then adb shell input tap $at; else say "kayıt seç düğmesi bulunamadı"; fi
sleep 6; shot 02-secici
if ! tapText "ezan-deneme.wav|ezan-deneme"; then
  tapText "Show roots|Navigate up"; sleep 2; tapText "Downloads"; sleep 3; shot 02b-indirilenler
  tapText "ezan-deneme.wav|ezan-deneme" || say "dosya seçilemedi"
fi
sleep 7; shot 03-secildi
say "kanal: $(kanal)"
say "kayıt seçilince: $(plan)"
# Deneme bildirimi: uygulama arka planda
open "bildirimler?deneme=1"; sleep 2; adb shell input keyevent KEYCODE_HOME
say "deneme (arka planda): $(dinle 20)"
adb shell cmd statusbar expand-notifications; sleep 3; shot 04-deneme; adb shell cmd statusbar collapse; sleep 1
# Panel indirilince ses kesilmeli
open "bildirimler?deneme=1"; sleep 2; adb shell input keyevent KEYCODE_HOME; sleep 9
a=$(calan && echo evet || echo hayır); adb shell cmd statusbar expand-notifications; sleep 3; b=$(calan && echo evet || echo hayır)
say "panel inmeden çalıyor: $a, indikten sonra: $b"
adb shell cmd statusbar collapse; sleep 1
# Uygulama öndeyken: bildirim sessiz, ezanı uygulama çalar (Durdur çubuğu)
open "bildirimler?deneme=1"; sleep 10; shot 05-onde
say "öndeyken: bildirim sesi $(calan && echo evet || echo hayır), uygulamanın sesi $(adb shell dumpsys audio | grep 'state:started' | grep -c 'USAGE_MEDIA')"
tapText "Durdur|Stop"; adb shell input keyevent KEYCODE_HOME; sleep 2
vakit 06-vakit
# Yeniden başlatınca: dosya izni düşer, uygulama açılmadan yenilenmeli
id0=$(adb shell cat /proc/sys/kernel/random/boot_id | tr -d '\r')
timeout 30 adb reboot || true; sleep 20
for i in $(seq 1 40); do
  id1=$(timeout 10 adb shell cat /proc/sys/kernel/random/boot_id 2>/dev/null | tr -d '\r')
  [ -n "$id1" ] && [ "$id1" != "$id0" ] && [ "$(timeout 10 adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break
  sleep 5
done
sleep 45; adb root >/dev/null; sleep 4; adb wait-for-device; adb shell settings put global auto_time 0
adb shell input keyevent 82; sleep 2
vakit 07-yeniden-baslatma
if adb shell pidof "$PKG" >/dev/null; then say "uygulama süreci: var"; else say "uygulama süreci: yok"; fi
adb logcat -d -b all > smoke/logcat.txt; cp smoke/logcat.txt smoke/logcat-tam.txt; tail -20000 smoke/logcat-tam.txt > smoke/logcat.txt; rm -f smoke/logcat-tam.txt
grep -E "NotificationPlayer|RingtonePlayer|Replacing content|FileSystemFileProvider|SecurityException" smoke/logcat.txt | head -80 > smoke/ses.txt || true
[ -s smoke/ses.txt ] || echo "boş" > smoke/ses.txt
{ cat smoke/status.txt; grep -A30 -E "FATAL EXCEPTION|Fatal signal|Abort message" smoke/logcat.txt | grep -E "AndroidRuntime|DEBUG|libc" | head -40; } > smoke/crash.txt
rm -f smoke/ezan-deneme.wav
exit 0
