#!/usr/bin/env bash
# Emülatörde APK'yı kurar, açar, ekranları gezer ve günlükleri toplar (android-smoke.yml).
# Konum Harem'e (Kâbe'nin ~40 m kuzeyi) ayarlanır; ekranlar mataf:// bağlantılarıyla açılır,
# sekmeler arası kaydırma ve alt çubuk da denenir. Her adımdan sonra uygulama hâlâ açık mı bakılır.
set -u
APK="$1"
PKG=app.mataf.navigator
mkdir -p smoke
# Yeni açılan emülatörde Google Play hizmetleri ilk dakikalarda güncellenip yeniden başlıyor; önce otursun
sleep 60
adb install -r -g "$APK" || { echo "kurulamadı" > smoke/crash.txt; exit 0; }
adb emu geo fix 39.82625 21.42295 || true
# Uygulama telefonun "animasyonları kaldır" ayarına uyar, emülatörde bu ayar açık geliyor: kalem çizimi denensin diye kapatılır
adb shell settings put global transition_animation_scale 1
adb logcat -c
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1
sleep 12
adb emu geo fix 39.82625 21.42295 || true
adb exec-out screencap -p > "smoke/screen-01-acilis.png" || true
echo "running" > smoke/status.txt

alive() { adb shell pidof "$PKG" >/dev/null; }
shot() { adb exec-out screencap -p > "smoke/screen-$1.png" || true; }
step() { # $1 ad, $2 bekleme
  sleep "$2"; shot "$1"
  if ! alive; then echo "NOT RUNNING after $1" >> smoke/status.txt; return 1; fi
}
open() { adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://$1' $PKG" >/dev/null 2>&1; }

# İlk açılış ekranı ("Hoş geldiniz") görüntüsü 01'de; derin bağlantıyla kapat ki sekme dokunuşları ana sayfaya düşsün
adb shell "am start -W -a android.intent.action.VIEW -d 'mataf://hosgeldin?bitti=1' $PKG" >/dev/null 2>&1
# Ana sayfa (0.29.0): çizim kalemle açılırken ve bitince
sleep 1; shot "01b-ana-kalem"; sleep 3; shot "01c-ana"
SIZE=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1)
W=${SIZE%x*}; H=${SIZE#*x}
Y=$(( H * 950 / 1000 ))
tap() { adb shell input tap $(( W * $1 / 1000 )) $(( H * $2 / 1000 )); }
ui() { adb exec-out uiautomator dump /dev/tty 2>/dev/null > smoke/ui.xml; }
centerOf() { # $1: yazı ya da erişilebilirlik adı (grep -E); ekrandaysa ortası "x y"
  ui
  local b
  b=$(grep -oE "<node [^>]*(text|content-desc)=\"($1)\"[^>]*bounds=\"\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]\"" smoke/ui.xml | head -1 | grep -oE 'bounds="[^"]+"' | grep -oE '[0-9]+' | tr '\n' ' ')
  [ -n "$b" ] || return 1
  set -- $b
  echo "$(( ($1 + $3) / 2 )) $(( ($2 + $4) / 2 ))"
}
tapText() { # bulursa ortasına dokunur
  local c
  c=$(centerOf "$1") || return 1
  adb shell input tap $c
}
seekText() { # ekranda yoksa sayfayı önce aşağı, sonra yukarı kaydırarak arar; ortasını yazar (parmak hep alt yarıda: üstte sabit harita olabilir)
  local k from=70 to=40
  for k in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do
    centerOf "$1" && return 0
    [ "$k" = 7 ] && { from=70; to=92; }
    adb shell input swipe $(( W / 2 )) $(( H * from / 100 )) $(( W / 2 )) $(( H * to / 100 )) 300; sleep 1
  done
  return 1
}

panel() { # bildirim panelini açar; emülatörde ilk istek ara sıra yarıda kalıyor (29.12.2026), en çok üç kez denenir
  local i
  for i in 1 2 3; do
    adb shell cmd statusbar expand-notifications; sleep 3
    adb shell dumpsys window 2>/dev/null | grep -q 'mCurrentFocus=.*NotificationShade' && return 0
  done
  return 1
}

# "Sistem" teması telefonun koyu temasını izlemeli (0.29.0): ekranın ortalama parlaklığı (0–255). Koyu açılış ekranı da burada
bright() {
  adb exec-out screencap > smoke/ham.bin 2>/dev/null
  python3 -c "
import struct
b = open('smoke/ham.bin', 'rb').read()
w, h = struct.unpack('<II', b[:8])
p = b[len(b) - w * h * 4:]
s = [p[i] + p[i + 1] + p[i + 2] for i in range(0, len(p) - 4, 4 * 997)]
print(round(sum(s) / len(s) / 3))" 2>/dev/null || echo yok
  rm -f smoke/ham.bin
}
b0=$(bright)
adb shell cmd uimode night yes >/dev/null; sleep 5; shot "68-sistem-koyu"; b1=$(bright)
adb shell am force-stop "$PKG"
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 0.6; shot "69-acilis-koyu"; sleep 9
adb shell cmd uimode night no >/dev/null; sleep 5; b2=$(bright)
echo "sistem teması: parlaklık $b0, telefon koyuyken $b1, yeniden açıkken $b2" >> smoke/status.txt

# Önce Ulaşım sekmesi: sekme sayfasındaki online harita ne kadar sürede açılıyor?
adb shell input tap $(( W * 700 / 1000 )) $Y
step "02a-ulasim-10" 10
step "02b-ulasim-25" 15
step "02c-ulasim-45" 20
adb shell input tap $(( W * 500 / 1000 )) $Y
sleep 3

# Alt çubuk: Harita, Kur'an, Ana sayfa (orta), Ulaşım, Menü
n=1
for f in 100 300 700 900 500; do
  n=$((n + 1))
  adb shell input tap $(( W * f / 1000 )) $Y
  step "0$n-sekme-$f" 8 || break
done
# Kaydırarak sekme değiştirme (Ana sayfa → Kur'an → Ana sayfa)
adb shell input swipe $(( W * 15 / 100 )) $(( H / 2 )) $(( W * 85 / 100 )) $(( H / 2 )) 250
step "07-kaydir-kuran" 5
adb shell input swipe $(( W * 85 / 100 )) $(( H / 2 )) $(( W * 15 / 100 )) $(( H / 2 )) 250
step "08-kaydir-ana" 4

i=10
for r in "kuran/18?b=hatim&a=10" zikir vakitler kible cami sehir ulasim tavaf umre hac cemerat "hac-harita?yer=arafat" grup say otel acil kaza cevrimdisi navigasyon ayarlar hadis-dua bildirimler yerlerim tren erisim; do
  i=$((i + 1))
  open "$r"
  name=$(echo "$r" | cut -d'?' -f1 | tr '/' '-')
  case "$r" in cami|sehir|ulasim|otel|acil|yerlerim|tren) wait=14 ;; *) wait=7 ;; esac
  step "$i-$name" $wait || break
  if [ "$r" = ulasim ]; then
    # Haritayı biraz kaydır: içerik ancak dokununca mı beliriyor?
    adb shell input swipe $(( W / 2 )) $(( H * 30 / 100 )) $(( W / 2 - 60 )) $(( H * 25 / 100 )) 300
    step "$i-$name-kaydir" 6 || break
  fi
  case "$r" in cami|sehir|ulasim) step "$i-$name-2" 14 || break ;; esac
done

# Ana ekran küçük uygulaması: Vakitler ekranındaki "ana ekrana ekle" satırına dokun, başlatıcının onayını ver,
# ana ekranın görüntüsünü al (küçük uygulama çiziliyor mu?)
widgetAdded() { [ "$(adb shell dumpsys appwidget | grep -c '\.PrayerWidgetProvider')" -ge 2 ]; }
# mataf://vakitler?widget=1 başlatıcının onay penceresini açar. RN ekranı sürekli güncellendiği için
# uiautomator çoğu zaman "idle state" alamıyor; o zaman düğmeyi olası yerlerinde dener.
open "vakitler?widget=1"; sleep 6; shot "40-widget-onay"
added=0
if tapText "Add to home screen|ADD TO HOME SCREEN|Add automatically|ADD AUTOMATICALLY|Add|ADD|Ekle|EKLE|Ana ekrana ekle"; then
  sleep 4; widgetAdded && added=1
fi
if [ $added = 0 ]; then
  # Pencereyi bir kez açık tut; uygulamayı yeniden açmak pencereyi arkaya iter (dokunma boşa gider)
  for p in "700 950" "850 930" "750 930" "850 960" "750 960" "650 950" "850 900" "700 880"; do
    tap $p; sleep 4
    if widgetAdded; then added="dokunma $p"; break; fi
  done
fi
# Başlatıcının penceresi ara sıra hiç öne gelmiyor: bir kez daha iste
if [ "$added" = 0 ]; then
  adb shell input keyevent KEYCODE_HOME; sleep 2
  open "vakitler?widget=1"; sleep 8
  if tapText "Add to home screen|ADD TO HOME SCREEN|Add automatically|ADD AUTOMATICALLY|Add|ADD|Ekle|EKLE|Ana ekrana ekle"; then sleep 4; widgetAdded && added="ikinci deneme"; fi
  if [ "$added" = 0 ]; then
    for p in "700 950" "850 930" "750 930"; do tap $p; sleep 4; if widgetAdded; then added="ikinci deneme, dokunma $p"; break; fi; done
  fi
fi
echo "widget eklendi: $added" >> smoke/status.txt
sleep 3
adb shell input keyevent KEYCODE_HOME; sleep 6; shot "41-widget-ana-ekran"
# Dokununca uygulama açılıyor mu? (orta boy kutu sayfanın üst yarısında) Başlatıcı kutuyu ara sıra ilk sayfaya değil
# sonrakine koyuyor: sayfa sayfa denenir
for p in 0 1 2; do
  adb shell input keyevent KEYCODE_HOME; sleep 2
  for k in $(seq 1 $p); do adb shell input swipe $(( W * 85 / 100 )) $(( H / 2 )) $(( W * 15 / 100 )) $(( H / 2 )) 250; sleep 2; done
  tap 500 300; sleep 5
  top=$(adb shell dumpsys activity activities | grep -E "mResumedActivity|topResumedActivity" | head -2 | tr -d '\r')
  case "$top" in *"$PKG"*) break ;; esac
done
echo "dokununca öndeki: $top" >> smoke/status.txt
shot "43-widget-dokun"
# Diğer boylar: küçük (2×2), liste (2×3), şerit (4×1). Başlatıcı her birini yer bulduğu sayfaya koyar
# ve Ana ekran tuşu o sayfayı açar; her eklemeden sonra o sayfanın görüntüsü alınır.
n=44
for wname in NextPrayerWidget PrayerListWidget PrayerStripWidget PrayerLogWidget; do
  open "vakitler?widget=$wname"; sleep 6
  ok2=0
  if tapText "Add to home screen|ADD TO HOME SCREEN|Add automatically|ADD AUTOMATICALLY|Add|ADD|Ekle|EKLE|Ana ekrana ekle"; then sleep 4; fi
  [ "$(adb shell dumpsys appwidget | grep -c "\.${wname}Provider")" -ge 2 ] && ok2=1
  if [ $ok2 = 0 ]; then
    for p in "700 950" "850 930" "750 930" "850 960" "650 950"; do
      tap $p; sleep 4
      if [ "$(adb shell dumpsys appwidget | grep -c "\.${wname}Provider")" -ge 2 ]; then ok2="dokunma $p"; break; fi
    done
  fi
  echo "$wname eklendi: $ok2" >> smoke/status.txt
  adb shell input keyevent KEYCODE_HOME; sleep 6; shot "$n-widget-$wname"; n=$((n + 1))
done
# Başlatıcı Ana ekran tuşunda her zaman kutunun konduğu sayfayı açmıyor: ilk sayfadan başlayıp sayfaları tek tek çek
adb shell input keyevent KEYCODE_HOME; sleep 2; adb shell input keyevent KEYCODE_HOME; sleep 3
shot "48-ana-ekran-0"
for p in 1 2 3 4; do
  adb shell input swipe $(( W * 85 / 100 )) $(( H / 2 )) $(( W * 15 / 100 )) $(( H / 2 )) 250; sleep 4
  shot "48-ana-ekran-$p"
done
adb shell dumpsys appwidget > smoke/widget.txt 2>&1 || true
# Vakit anında yenileme: uygulama sonraki vakitler için alarm kurdu mu?
adb shell dumpsys alarm > smoke/alarm-all.txt 2>/dev/null || true
grep -B2 -A4 "expo.modules.widgets.TICK" smoke/alarm-all.txt | head -60 > smoke/alarm.txt || true
# Yalnız bekleyen alarmlar (her biri bir "tag=" satırı); dumpsys'in istatistik satırları da TICK içerdiği için düz sayım 24'ü aşabiliyordu
# "farklı an": aynı vakte iki alarm (sızan eski PendingIntent) var mı? 0.21.0'da toplam 34 çıktı, 24 bekleniyordu
# "Removal history" bölümü iptal edilen (yeniden kurulurken silinen) alarmları da listeler: yalnız ondan öncekiler sayılır
tk_all=$(awk '/Removal history:/{exit} index($0, "tag=*alarm*:expo.modules.widgets.TICK"){n++} END{print n+0}' smoke/alarm-all.txt)
tk_uniq=$(grep -A1 -F 'tag=*alarm*:expo.modules.widgets.TICK' smoke/alarm-all.txt | grep -oE 'origWhen=[0-9-]+ [0-9:.]+' | sort -u | wc -l | tr -d ' ')
echo "vakit alarmı: $tk_all (farklı an: $tk_uniq)" >> smoke/status.txt
# Tam zamanlı alarm izni (0.28.0, USE_EXACT_ALARM): kullanıcıya sorulmadan açık gelmeli; dumpsys nedenini yazar
echo "tam zamanlı alarm: $(awk '/Removal history:/{exit} index($0, "tag=*alarm*:expo.modules.widgets.TICK"){t=3} t>0{if(/exactAllowReason=/)n++; t--} END{print n+0}' smoke/alarm-all.txt)" >> smoke/status.txt
grep -nE '^ *[A-Z][A-Za-z -]+:( [0-9(]|$)' smoke/alarm-all.txt | grep -iE 'pending|past-due|alarms' | head -20 > smoke/alarm-sections.txt || true
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 6

# Mekke otobüs tarifi (çevrimdışı Makkah Bus ağı): konum Haremeyn treni istasyonu, hedef Harem.
# Uygulama yeniden açılır ki konum taze okunsun; sonra konum Harem'e döner.
adb emu geo fix 39.7896 21.4164 || true; sleep 3
adb shell am force-stop "$PKG"; sleep 1
open "ulasim?to=21.4225,39.8262&name=Harem"; step "36-otobus-tarifi" 14
adb shell input swipe $(( W / 2 )) $(( H * 70 / 100 )) $(( W / 2 )) $(( H * 35 / 100 )) 400; step "37-otobus-adimlar" 3
adb emu geo fix 39.82625 21.42295 || true; sleep 2

# Mushaf sayfa sayfa (0.22.0): 2. sayfa açılır; parmak soldan sağa kayınca sonraki sayfa (3) gelmeli. Görünen sayfa
# ekranın altındaki numaradan okunur: iki sayfa ileri, bir sayfa geri.
pageNow() { ui; grep -oE 'content-desc="(Sayfa|Page|صفحة) [0-9]+"' smoke/ui.xml | head -1 | grep -oE '[0-9]+'; }
# 250 ms'lik kaydırmada emülatör ilk çizimde 100–190 ms takılınca "input swipe" aradaki hareketi hiç göndermiyor, sayfa
# geri dönüyordu (gerçek parmakta olmaz: hareketler birikip sonra işlenir). Bu yüzden 600 ms.
turn() { # $1: ileri (soldan sağa) ya da geri
  local a=15 b=85; [ "$1" = geri ] && { a=85; b=15; }
  adb shell input swipe $(( W * a / 100 )) $(( H / 2 )) $(( W * b / 100 )) $(( H / 2 )) 600; sleep 4
}
turns() { local p; p=$(pageNow); turn ileri; p="$p $(pageNow)"; turn ileri; p="$p $(pageNow)"; turn geri; echo "$p $(pageNow)"; }
open "mushaf?p=2"; step "38-mushaf-2" 10
echo "mushaf: $(turns)" >> smoke/status.txt
step "39-mushaf-cevir" 1

# Kur'an dinleme (0.28.0): ekran kapanınca okuma sürmeli ve sıradaki âyetlere geçmeli; kulaklık ya da bildirimdeki
# düğme duraklatıp sürdürmeli, Durdur bildirimi kaldırmalı. Okunan âyet medya oturumunun adında yazar ("Kehf 3").
# Pilde sayılır (dumpsys battery unplug) ki sistem arka plan kısıtlarını uygulasın.
media() { adb shell dumpsys media_session | grep -A40 "package=$PKG" | tr -d '\r'; }
verse() { media | grep -oE 'description=[^,]*' | head -1 | grep -oE '[0-9]+$'; }
playState() { media | grep -oE 'state=([A-Z]{4,}|[0-9])' | head -1 | cut -d= -f2 | sed 's/^3$/PLAYING/; s/^2$/PAUSED/'; }
# İki âyet arasında çalar yarım saniye durur: tek ölçüm o ana denk gelip STOPPED okuyor, düğme de boşa gidiyordu
playing() { local s k; for k in 1 2 3 4 5 6; do s=$(playState); [ "$s" = PLAYING ] && break; sleep 0.7; done; echo "$s"; }
midVerse() { local a k; a=$(verse); for k in $(seq 1 40); do [ "$(verse)" != "$a" ] && break; sleep 0.5; done; sleep 1.5; }
listening() { adb shell dumpsys activity services "$PKG" | grep -A25 AudioControlsService | grep -c 'isForeground=true' || true; }
open "kuran/18"; sleep 8
v0=yok; v1=yok; s0=yok; s1=yok; s2=yok; s3=yok; fg=0; off=hayır
if tapText "Sûreyi dinle|Play surah|استمع إلى السورة"; then
  sleep 8; v0=$(verse); s0=$(playing); shot "58-kuran-dinle"
  adb shell dumpsys battery unplug; adb shell input keyevent KEYCODE_SLEEP; sleep "${DINLE_SN:-75}"
  adb shell dumpsys power | grep -qE 'mWakefulness=(Asleep|Dozing)' && off=evet
  v1=$(verse); s1=$(playing); fg=$(listening); media > smoke/media.txt
  adb shell input keyevent KEYCODE_WAKEUP; sleep 1; adb shell wm dismiss-keyguard; sleep 2; adb shell dumpsys battery reset
  panel; shot "59-kuran-bildirim"; adb shell cmd statusbar collapse; sleep 1
  midVerse; adb shell input keyevent KEYCODE_MEDIA_PAUSE; sleep 2; s2=$(playState)
  adb shell input keyevent KEYCODE_MEDIA_PLAY; sleep 3; s3=$(playing)
  tapText "Durdur|Stop|إيقاف"; sleep 3
fi
ileri=hayır; [ "${v1:-0}" -gt "${v0:-0}" ] 2>/dev/null && ileri=evet
echo "dinleme: ${s0:-yok}, ekran kapalı $off, ${s1:-yok}, sıradaki âyete geçti $ileri, hizmet $fg, duraklat ${s2:-yok}, sürdür ${s3:-yok}, durunca hizmet $(listening) (âyet ${v0:-yok}, sonra ${v1:-yok})" >> smoke/status.txt

# Arapça okuma (0.28.0): "Dinlet" telefonun Arapça sesini istemeli, telefonun kendi dilini değil. Emülatörde Arapça ses
# yoksa ekranda "Telefonda Arapça ses yok" satırı çıkar; ikisi de geçerli, Arapça metnin başka dille okunması değil.
open "arapca"; sleep 6
t0=$(adb shell "date '+%m-%d %H:%M:%S.000'" | tr -d '\r') # tırnaklar içeride: adb bağımsız değişkenleri boşlukla birleştirir
if tapText "Dinlet|Play|استمع"; then sleep 7; shot "49-arapca-dinlet"; fi
# İlk satır başlık: boş dosyayı sürüm sayfası kabul etmiyor, yükleme adımı düşüyordu
{ echo "# Dinlet: $t0"; adb logcat -d -T "$t0" | grep -iE 'synthesis|synthesize|tts' | head -60; } > smoke/tts.txt || true
echo "arapça ses: Arapça istek $(grep -ciE 'locale (ara|ar)\b' smoke/tts.txt), başka dilde $(grep -iE 'request for locale' smoke/tts.txt | grep -civE 'locale (ara|ar)\b')" >> smoke/status.txt

# Canlı hutbe çevirisi (0.27.0): mikrofon izni verilir, ekran açılır, dinleme başlar ve durur. Emülatörde konuşma
# hizmeti olmayabilir (ekranda uyarı çıkar); ölçüt çökmemesi.
adb shell pm grant "$PKG" android.permission.RECORD_AUDIO 2>/dev/null || true
open "hutbe-canli"; step "50-hutbe-canli" 6
if tapText "Dinlemeye başla|Start listening|ابدأ الاستماع"; then step "51-hutbe-dinle" 10; tapText "Durdur|Stop|إيقاف" || true; sleep 2; fi

# Kur'an'ın alttan açılan penceresi (0.28.0): "Görünüm" düğmesi; pencere ekrana sığmalı, geri tuşu kapatmalı
open "kuran/18"; sleep 8
if tapText "Görünüm ve yazı boyu|View and text size|طريقة العرض وحجم الخط"; then step "52-kuran-gorunum" 3; adb shell input keyevent KEYCODE_BACK; sleep 2; fi

# Tema değiştirme (koyu/açık) sonrası uygulama açık kalmalı, kâğıt zemin de değişmeli: Ayarlar'da adıyla bulunup dokunulur
open ayarlar; sleep 5; t0=$(bright)
tapText "Koyu|Dark" || tap 500 230; step "30-tema-koyu" 4; t1=$(bright)
tapText "Zümrüt|Emerald" || tap 545 380; step "31-palet-zumrut" 4
tapText "Açık|Light" || tap 200 230; step "32-tema-acik" 4; t2=$(bright)
echo "ayarlar teması: parlaklık $t0, koyu seçilince $t1, yeniden açıkta $t2" >> smoke/status.txt
open harita; step "33-harita-tema" 8
open ayarlar; sleep 5
tapText "Koyu|Dark" || tap 500 230; sleep 3
open tavaf; step "66-tavaf-koyu" 7
# Gerçek karolarla sokak haritası (0.30.0): renkler palette, yer adları okunur ve uygulamanın dilinde
open cami; step "85-cami-koyu" 14
open "/"; step "67-ana-koyu" 6
open ayarlar; sleep 5
tapText "Açık|Light" || tap 200 230; sleep 3

# Tavaf sayacı ekran kapalıyken (0.30.0): "Hizadayım" denir, altı şavt düğmeyle işaretlenir, ekran kapanır, konum Kâbe'nin çevresinde bir tur
# yürütülür (40 m yarıçap, Hacerü'l-Esved hizası 0°, adım başına 8°). Yedinci şavt ekran kapalıyken sayılmalı, kilit
# ekranının yazısı "tamamlandı" olmalı, uygulamaya dönünce konum hizmeti kapanmalı.
walk() { # $1'den $2 dereceye
  python3 -c "
import math
for a in range($1, $2 + 1, 8):
    t = math.radians(110.38 - a)
    print('%.7f %.7f' % (39.826182 + 40 * math.sin(t) / (111320 * math.cos(math.radians(21.4225165))), 21.4225165 + 40 * math.cos(t) / 111320))" |
  while read -r lng lat; do adb emu geo fix "$lng" "$lat" >/dev/null 2>&1 </dev/null; sleep 0.9; done
}
counting() { adb shell dumpsys activity services "$PKG" | grep -A25 LocationForegroundService | grep -c 'isForeground=true' || true; }
countNote() { adb shell dumpsys notification --noredact | tr -d '\r' | awk '/NotificationRecord\(.*expo.location.next/{f=1} f&&/android.title=/{print; exit}' | sed 's/^[^(]*(//; s/)$//'; }
plusOne="\+1 · (Şavtı tamamladım|Round completed|أتممت الشوط)"
h0=yok; h1=yok; off=hayır; note=yok
walk -60 -52
open tavaf; sleep 8
if at=$(seekText "Tavafa başla|Start tawaf|ابدأ الطواف"); then
  adb shell input tap $at; sleep 4; h0=$(counting); shot "78a-sayac-basladi"
  # +1 düğmesi sayım başlayınca gelir
  at=$(seekText "Hizadayım, başlat|I’m at the line, start|أنا عند الخط، ابدأ") && { adb shell input tap $at; sleep 3; }
  if at=$(seekText "$plusOne"); then
    for k in 1 2 3 4 5 6; do adb shell input tap $at; sleep 2; p=$(centerOf "$plusOne") && at=$p; done
  fi
  shot "78-sayac-alti"
  adb shell dumpsys battery unplug; adb shell input keyevent KEYCODE_SLEEP; sleep 1
  walk -52 400
  adb shell dumpsys power | grep -qE 'mWakefulness=(Asleep|Dozing)' && off=evet
  note=$(countNote)
  adb shell input keyevent KEYCODE_WAKEUP; sleep 1; adb shell wm dismiss-keyguard; sleep 4; adb shell dumpsys battery reset
  h1=$(counting); shot "79-sayac-bitti"
fi
echo "sayaç: hizmet $h0, ekran kapalı $off, yazı ${note:-yok}, dönünce hizmet $h1" >> smoke/status.txt
adb emu geo fix 39.82625 21.42295 || true; sleep 2

# Ana sayfadaki çizim açılışta bir kez kalemle çizilir, sonra boyanır (0.29.0, 2,6 sn): konum kayıtlıyken soğuk açılış; kareler
# telefonun içinde arka arkaya alınır. Zorla durdurmak vakit alarmlarını da siler: açılınca yeniden kurulmalı (aşağıda sayılır)
adb shell am force-stop "$PKG"; sleep 1
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
adb shell 'for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16; do screencap -p /data/local/tmp/kalem-$i.png; sleep 0.3; done'
for k in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16; do adb pull "/data/local/tmp/kalem-$k.png" "smoke/screen-76-kalem-$k.png" >/dev/null 2>&1 || true; done

# Kaydırma akıcılığı (0.29.0): kalemle çizilen satırlar listeyi ağırlaştırmamalı. Emülatörün ekran kartı yazılımla
# çalıştığı için sayılar yalnız kendi aralarında ve sonraki turlarla karşılaştırılır.
for r in kuran menu ayarlar tecvid mushaf; do
  open "$r"; sleep 6
  adb shell dumpsys gfxinfo "$PKG" reset >/dev/null 2>&1
  for k in 1 2 3; do
    if [ "$r" = mushaf ]; then turn ileri; else adb shell input swipe $(( W / 2 )) $(( H * 75 / 100 )) $(( W / 2 )) $(( H * 25 / 100 )) 400; sleep 1; fi
  done
  echo "akıcılık $r: $(adb shell dumpsys gfxinfo "$PKG" | grep -E 'Total frames|Janky frames:|50th percentile|90th percentile' | head -4 | sed 's/^ *//' | tr -d '\r' | tr '\n' ' ')" >> smoke/status.txt
done

ticks() { adb shell dumpsys alarm 2>/dev/null | awk '/Removal history:/{exit} index($0, "tag=*alarm*:expo.modules.widgets.TICK"){n++} END{print n+0}'; }
echo "zorla durdurulup açılınca vakit alarmı: $(ticks)" >> smoke/status.txt

# Aç/kapat satırı (0.28.0): küçük anahtara değil satırın yazısına dokununca değişmeli, ikinci dokunuş geri almalı
haptics="(Titreşim|Haptics)[^\"]*"
switchOn() { ui; grep -oE "<node [^>]*content-desc=\"$haptics\"[^>]*>" smoke/ui.xml | head -1 | grep -oE ' checked="(true|false)"' | grep -oE 'true|false'; }
c0=yok; c1=yok; c2=yok
open ayarlar; sleep 5
if at=$(seekText "$haptics"); then
  c0=$(switchOn); adb shell input tap $(( W * 25 / 100 )) "${at#* }"; sleep 2
  c1=$(switchOn); adb shell input tap $(( W * 25 / 100 )) "${at#* }"; sleep 2
  c2=$(switchOn); shot "34-ac-kapat"
fi
echo "aç/kapat satırı: önce ${c0:-yok}, dokununca ${c1:-yok}, yeniden ${c2:-yok}" >> smoke/status.txt

# Onay penceresi (0.30.0): sistemin gri kutusu değil uygulamanınki. "Vazgeç" bir şeyi değiştirmemeli, "Temizle" işlemeli
temizle="İşaretleri temizle|Clear all ticks"
p1=hayır; p2=hayır; p3=hayır
open hazirlik; sleep 5
tapText "Pasaport[^\"]*|Passport[^\"]*"; sleep 1
if at=$(seekText "$temizle"); then
  adb shell input tap $at; sleep 2; shot "83-onay-penceresi"
  centerOf "Vazgeç|Cancel" >/dev/null && p1=evet
  tapText "Vazgeç|Cancel"; sleep 2; centerOf "$temizle" >/dev/null && p2=evet
  adb shell input tap $at; sleep 2; tapText "Temizle|Clear"; sleep 2; centerOf "$temizle" >/dev/null || p3=evet
fi
echo "onay penceresi: açıldı $p1, vazgeçince duruyor $p2, onaylayınca işledi $p3" >> smoke/status.txt
# Yazı alanı: imleç ve tutamak paletin renginde
open arama; sleep 4; adb shell input text "kible"; sleep 3; shot "84-arama"
adb shell input keyevent KEYCODE_BACK; sleep 1

# Telefonun kendi yazı boyutu (0.29.0): uygulama açıkken "en büyük" (1,3) yapılır. Geri sayım, başlık ve satırlar
# kesilmemeli (görüntüde bakılır); web'deki karşılığı tools/web-shots/phone-font.mjs
open "/"; sleep 4
adb shell settings put system font_scale 1.3; sleep 8; step "70-buyuk-yazi-ana" 1
open vakitler; step "71-buyuk-yazi-vakitler" 5
open namaz-takibi; step "72-buyuk-yazi-takip" 5
open "kuran/60"; step "73-buyuk-yazi-kuran" 8
open ayarlar; step "74-buyuk-yazi-ayarlar" 5
open harita; step "75-buyuk-yazi-harita" 8
adb shell settings put system font_scale 1.0; sleep 6

# Dil Arapça olunca uygulama kendini yeniden başlatır ve düzen sağdan sola döner (0.28.0). Yön, dil seçicideki
# "Türkçe"nin yerinden anlaşılır: soldan sağa düzende solda, sağdan sola düzende sağda durur.
ar=hayır; yon=bilinmiyor
open ayarlar; sleep 5
if at=$(seekText "العربية"); then
  adb shell input tap $at; sleep 15
  alive && ar=evet
  shot "65-arapca-ana"
  open ayarlar; sleep 5
  if at=$(seekText "Türkçe"); then [ "${at% *}" -gt $(( W / 2 )) ] && yon=sağdan-sola || yon=soldan-sağa; fi
  shot "53-arapca-ayarlar"
  open "vakitler"; step "54-arapca-vakitler" 6
  open "harita"; step "55-arapca-harita" 9
  open sehir; step "86-sehir-arapca" 14
  open "kuran/18"; step "56-arapca-kuran" 8
  # Sağdan sola düzende de mushafın yönü değişmez
  open "mushaf?p=2"; sleep 9; echo "mushaf (Arapça): $(turns)" >> smoke/status.txt; shot "64-arapca-mushaf"
  open ayarlar; sleep 5
  if at=$(seekText "Türkçe"); then adb shell input tap $at; sleep 15; fi
  step "57-turkceye-donus" 1
  open sehir; step "87-sehir-turkce" 14
fi
echo "arapça: uygulama açık $ar, düzen $yon" >> smoke/status.txt

# "Kıldım" uygulama kapalıyken (0.20.0): deneme bildirimi kurulur, uygulama arka planda kapatılır, bildirimdeki
# düğmeye dokunulur. Arka plan görevi (expo-task-manager JS'i görünmeden yükler) bildirimi kapatmalı; deneme
# bildiriminde vakit olmadığı için namaz işlenmez. Sayılan: uygulamanın ekrandaki bildirimleri.
# Kalıcı vakit bildirimi (0.23.0) sayılmaz: etiketi expo_widgets_notification:PrayerNotification
# Sistemin otomatik grup özeti (ranker_group) de sayılmaz: kalıcı bildirimle deneme bildirimi birlikteyken oluşur
notifs() { adb shell dumpsys notification | grep -E "NotificationRecord\(.*pkg=$PKG" | grep -v -e expo_widgets_notification -e ranker_group -e mataf-vakit | wc -l | tr -d ' '; }
ongoing() { adb shell dumpsys notification | grep -cE "NotificationRecord\(.*pkg=$PKG.*expo_widgets_notification:PrayerNotification" || true; }
echo "kalıcı bildirim: $(ongoing)" >> smoke/status.txt
open "bildirimler?deneme=1"; sleep 5
adb shell input keyevent KEYCODE_HOME; sleep 2
# Arka planda kutu yenilemesi sürerken (0.25.1'den beri eşitleme kökte; tema değişince kutular hemen yenilenir)
# Android am kill'i reddeder: süreç kapanana dek birkaç kez dene
# (kutu oturumları ~1 dk açık kalabiliyor: 75 sn'ye dek dener)
killed=hayır
for i in $(seq 1 15); do adb shell am kill "$PKG"; sleep 1; if ! alive; then killed=evet; break; fi; sleep 4; done
k1=0
for s in 1 2 3 4 5 6; do k1=$(notifs); [ "$k1" -ge 1 ] && break; sleep 5; done
panel; shot "60-kildim-bildirim"
kt=0; tapText "Kıldım|I prayed|صلّيت" && kt=1
# Android uygulamanın iki bildirimini (ezan + kalıcı vakit) "MATAF 2" diye toplayabilir: grubu açıp yeniden dene
if [ $kt = 0 ]; then tapText "MATAF" && sleep 2 && tapText "Kıldım|I prayed|صلّيت" && kt=1; fi
sleep 12
k2=$(notifs)
echo "kıldım: süreç kapatıldı $killed, bildirim önce $k1, düğme $kt, sonra $k2, görev $(adb logcat -d | grep -c 'arka planda işlendi')" >> smoke/status.txt
shot "61-kildim-sonra"
adb shell cmd statusbar collapse || true

# Kalıcı bildirim geniş ekranda (0.28.0): emülatör 320 dp, telefonların çoğu 360–411 dp. Ekran geçici büyütülür;
# bildirim yeni ene göre yazılmalı ("… vaktine kalan"), sayaç hiçbirinde kesilmemeli
for g in 360x720 411x823; do
  adb shell wm size "$g"; sleep 3
  open "vakitler"; sleep 10
  adb shell input keyevent KEYCODE_HOME; sleep 2
  panel; shot "63-bildirim-${g%x*}"
  adb shell cmd statusbar collapse || true; sleep 1
done
# Eski ene dönünce bildirim yeniden yazılsın: aşağıdaki yeniden başlatma görüntüsü dar düzeni göstersin
adb shell wm size reset; sleep 2
open "vakitler"; sleep 10; adb shell input keyevent KEYCODE_HOME; sleep 2

# Kendi ezan kaydı (0.30.0): Bildirimler ekranında ezan açılır, telefondaki 45 sn'lik deneme sesi seçilir. Ezan planı sistemde
# alarm olarak durmalı; uygulama arka plandayken deneme bildirimi kaydı sonuna dek çalmalı, bildirim paneli açılınca susmalı.
ezanlar() { adb shell dumpsys alarm 2>/dev/null | awk '/Removal history:/{exit} /tag=.*expo.modules.notifications/{n++} END{print n+0}'; }
calan() { adb shell dumpsys audio | tr -d '\r' | grep 'state:started' | grep -q 'usage=USAGE_NOTIFICATION'; }
dinle() { # bildirim sesinin kaç saniye çaldığını yazar; başlaması için en çok $1 sn bekler
  local t0 now ilk= son=
  t0=$(date +%s)
  while :; do
    now=$(( $(date +%s) - t0 ))
    if calan; then [ -n "$ilk" ] || ilk=$now; son=$now; elif [ -n "$ilk" ]; then break; fi
    { [ -z "$ilk" ] && [ $now -ge "$1" ]; } && break
    [ $now -ge $(( $1 + 60 )) ] && break
    sleep 1
  done
  [ -n "$ilk" ] && echo $(( son - ilk )) || echo 0
}
python3 -c "
import math, struct, wave
w = wave.open('smoke/ezan-deneme.wav', 'wb'); w.setparams((1, 2, 8000, 0, 'NONE', ''))
w.writeframes(b''.join(struct.pack('<h', int(9000 * math.sin(2 * math.pi * 330 * i / 8000))) for i in range(45 * 8000))); w.close()"
adb push smoke/ezan-deneme.wav /sdcard/Download/ >/dev/null; rm -f smoke/ezan-deneme.wav
adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Download/ezan-deneme.wav >/dev/null
es=hayır; en=0; ek=hayır
open bildirimler; sleep 6
tapText "Ezan yaklaşınca bildir|Notify before adhan"; sleep 20; ep=$(ezanlar)
# Emülatörün son bilinen konumu silinmiş olabilir; uygulama o zaman plan kurmaz, "Mekke'yi seçin" der
[ "$ep" -gt 0 ] || { tapText "Mekke|Makkah"; sleep 10; ep=$(ezanlar); }
shot "80-ezan-acik"
if at=$(seekText "Ezan kaydı seç|Choose adhan recording"); then
  adb shell input tap $at; sleep 6
  tapText "ezan-deneme.wav|ezan-deneme" || { tapText "Show roots|Navigate up"; sleep 2; tapText "Downloads"; sleep 3; tapText "ezan-deneme.wav|ezan-deneme"; }
  sleep 15; shot "81-ezan-kaydi"
  adb shell dumpsys notification | grep -q 'ezan-kendi-' && es=evet
  open "bildirimler?deneme=1"; sleep 2; adb shell input keyevent KEYCODE_HOME; en=$(dinle 20)
  open "bildirimler?deneme=1"; sleep 2; adb shell input keyevent KEYCODE_HOME; sleep 9
  if calan; then panel; calan || ek=evet; shot "82-ezan-bildirimi"; adb shell cmd statusbar collapse || true; fi
fi
echo "ezan kaydı: plan $ep, seçildi $es, arka planda $en sn, panel açılınca sustu $ek" >> smoke/status.txt

# Bildirim izni sonradan kapanırsa (0.30.0; yeni telefon, uzun süre açılmayan uygulama): ana sayfa uyarmalı, "İzin ver" sormalı;
# izin gelince ezanlar ve paneldeki vakit kutusu hemen dönmeli, uyarı kalkmalı. Ana sayfada geri sayım her saniye değiştiği için
# uiautomator orada okuyamaz ("could not get idle state"): uyarı renginden bulunur (açık temada #FFE7B0); ekrandaysa ortası "x y"
renkte() { # $1 renk (RRGGBB), $2 satırın en az yüzde kaçı: o renkteki en üst şeridin ortası "x y"
  adb exec-out screencap > smoke/ham.bin 2>/dev/null
  python3 -c "
import struct, sys
b = open('smoke/ham.bin', 'rb').read()
w, h = struct.unpack('<II', b[:8])
p = b[len(b) - w * h * 4:]
tint = bytes.fromhex(sys.argv[1])
hits = lambda y: [x for x in range(0, w, 4) if all(abs(p[(y * w + x) * 4 + k] - c) < 4 for k, c in enumerate(tint))]
ys = []
for y in range(h):
    if len(hits(y)) > w / 4 * int(sys.argv[2]) / 100: ys.append(y)
    elif len(ys) > 20: break
    else: ys = []
if len(ys) > 20:
    x = hits(ys[len(ys) // 2])
    print((x[0] + x[-1]) // 2, (ys[0] + ys[-1]) // 2)" "$1" "$2"
  rm -f smoke/ham.bin
}
uyari() { renkte FFE7B0 40; }
i0=yok; i1=yok; a0=$(ezanlar)
adb shell pm revoke "$PKG" android.permission.POST_NOTIFICATIONS || true; adb shell am force-stop "$PKG"; sleep 3
open "/"; sleep 14; shot "89a-izin-uyarisi"; a1=$(ezanlar); k1=$(ongoing)
if at=$(uyari) && [ -n "$at" ]; then
  i0=var; adb shell input tap $at; sleep 5; shot "89b-izin-sorusu"
  for i in 1 2 3; do tapText "Allow|İzin ver" && break; sleep 3; done
  sleep 14; [ -n "$(uyari)" ] && i1=var
  shot "89c-izin-verildi"
fi
echo "bildirim izni: açıkken $a0 ezan; kapatılınca $a1 ezan, uyarı $i0, kutu $k1; izin verince $(ezanlar) ezan, uyarı $i1, kutu $(ongoing)" >> smoke/status.txt
adb shell pm grant "$PKG" android.permission.POST_NOTIFICATIONS || true

# Yer elle seçilince (0.30.0): ezan alarmları seçilen şehre göre yeniden kurulmalı, vakit kutusu ve ana ekran kutusu şehrin adını
# yazmalı. Sonra telefon başka saat dilimine geçer (yolculuk): açık kalan uygulama kendini bir kez yeniden açmalı (Hermes eski
# dilimin saatini saklar, services/restart.ts), ana sayfa "Konumuma geç" diye sormalı, dokununca eski plan dönmeli.
anlar() { # bekleyen ezan alarmlarının anları (ms), sıralı
  adb shell dumpsys alarm 2>/dev/null | tr -d '\r' | awk '/Removal history:/{exit} index($0, "Alarm{") && match($0, /origWhen [0-9]+/){w = substr($0, RSTART + 9, RLENGTH - 9)} /tag=.*expo.modules.notifications/{print w}' | sort -u
}
ayni() { comm -12 "$1" "$2" | wc -l | tr -d ' '; }
satir() { wc -l < "$1" | tr -d ' '; }
dilim() { adb shell cmd alarm set-timezone "$1" >/dev/null 2>&1; sleep 2; adb shell getprop persist.sys.timezone | tr -d '\r'; }
acilis() { adb logcat -d -s ReactNativeJS:I | grep -c 'Running "main"'; }
z0=$(adb shell getprop persist.sys.timezone | tr -d '\r'); as=hayır; an=yok; soru=yok
anlar > smoke/ezan-mekke.txt
open "vakit-yeri?bildirim=1"; sleep 6
# İlk harfte arama listesi kuruluyor: sonucun kaç saniyede geldiği de yazılır (bir ekran okuması ~3 sn)
tapText "İl, ilçe ya da şehir|City or town"; sleep 1; adb shell input text "uskudar"; t0=$(date +%s)
for i in 1 2 3 4 5 6 7 8; do at=$(centerOf "Üsküdar[^\"]*") && { an=$(( $(date +%s) - t0 )); break; }; sleep 1; done
shot "90a-sehir-ara"
[ -n "$at" ] && adb shell input tap $at && as=evet
sleep 25
anlar > smoke/ezan-uskudar.txt
panel; shot "90b-sehir-bildirim"; adb shell cmd statusbar collapse || true
open "/"; sleep 8; shot "90c-sehir-ana"
adb shell input keyevent KEYCODE_HOME; sleep 4; shot "90d-sehir-kutu"
j0=$(acilis); z1=$(dilim Asia/Riyadh); open "/"; sleep 20; shot "90e-saat-dilimi"; j1=$(acilis)
# "Konumuma geç" düğmesi renginden bulunur: turda Zümrüt seçili, düğmenin zemini paletin `fill`i (constants/theme.ts). Düğme
# satırın yarısı; yazının geçtiği sıralarda renk satırın beşte birine iniyor
if at=$(renkte 006D42 12) && [ -n "$at" ]; then soru=var; adb shell input tap $at; sleep 25; fi
shot "90f-konumuma-gec"; anlar > smoke/ezan-donus.txt
echo "saat dilimi: açık uygulama $((j1 - j0)) kez yeniden açıldı" >> smoke/status.txt
echo "şehir: seçildi $as ($an sn), ezan $(satir smoke/ezan-mekke.txt), şehre göre $(satir smoke/ezan-uskudar.txt) (aynı anda $(ayni smoke/ezan-mekke.txt smoke/ezan-uskudar.txt)), saat dilimi $z1 olunca soru $soru, konuma dönünce $(satir smoke/ezan-donus.txt) (aynı anda $(ayni smoke/ezan-mekke.txt smoke/ezan-donus.txt))" >> smoke/status.txt
dilim "${z0:-GMT}" >/dev/null

# Uygulama simgesi başlatıcının uygulama listesinde
adb shell input swipe $(( W / 2 )) $(( H * 85 / 100 )) $(( W / 2 )) $(( H * 25 / 100 )) 300; sleep 3; shot "77-uygulamalar"
adb shell input keyevent KEYCODE_HOME; sleep 1

adb logcat -d > smoke/logcat.txt

# Telefon yeniden başlayınca (0.28.0): sistem vakit alarmlarını ve bildirimleri siler; uygulama açılmadan geri gelmeli.
# En sonda durur: emülatör geri gelmezse buraya kadarki sonuçlar kaybolmaz.
bootId() { timeout 10 adb shell cat /proc/sys/kernel/random/boot_id 2>/dev/null | tr -d '\r'; }
# Kalıcı bildirimin simge rengi (paletten); yeniden başlatınca app.json'daki Kiremit'e dönmemeli
tone() { adb shell dumpsys notification | grep -E "NotificationRecord\(.*pkg=$PKG.*expo_widgets_notification:PrayerNotification" | grep -oE 'color=0x[0-9a-f]+' | head -1; }
id0=$(bootId); boot=hayır; bn=0; bt=0; be=0; bc0=$(tone); bc1=
timeout 30 adb reboot || true
sleep 20
for i in $(seq 1 40); do
  id1=$(bootId)
  if [ -n "$id1" ] && [ "$id1" != "$id0" ] && [ "$(timeout 10 adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ]; then boot=evet; break; fi
  sleep 5
done
if [ $boot = evet ]; then
  sleep 10; adb shell input keyevent 82 || true
  for i in $(seq 1 24); do bn=$(ongoing); [ "${bn:-0}" -ge 1 ] && break; sleep 5; done
  bt=$(ticks); bc1=$(tone)
  # Ezan alarmlarını expo-notifications kurar; sistem açılış haberini uygulamalara sırayla dağıttığı için birkaç on saniye sürebilir
  for i in $(seq 1 24); do be=$(ezanlar); [ "${be:-0}" -ge $(( ${ep:-0} > 4 ? ep - 3 : 1 )) ] && break; sleep 5; done
  panel; shot "62-yeniden-baslatma"
  adb shell cmd statusbar collapse || true
  adb logcat -d > smoke/logcat-boot.txt
fi
echo "yeniden başlatma: açıldı $boot, kalıcı bildirim $bn, vakit alarmı $bt" >> smoke/status.txt
echo "yeniden başlatınca ezan alarmı: $be" >> smoke/status.txt
echo "yeniden başlatınca bildirim rengi: önce ${bc0:-yok}, sonra ${bc1:-yok}" >> smoke/status.txt
[ -f smoke/logcat-boot.txt ] || echo "yeniden başlatma günlüğü yok" > smoke/logcat-boot.txt

# Telefonun kendi yedeği (0.30.0): Android, verisi 25 MB'ı aşan uygulamayı hiç yedeklemez. İnternetsiz paketin yerine 40 MB'lık
# dosya konur, emülatörün yerel yedek hizmetiyle yedek alınır, uygulama silinip yeniden kurulur: dil ve ayarlar gelmeli, paket gelmemeli.
yd=hayır; yg=hayır; yp=bilinmiyor
if [ $boot = evet ]; then
  K=/data/data/$PKG/files
  adb root >/dev/null; sleep 4; timeout 60 adb wait-for-device
  adb shell "mkdir -p $K/offline; head -c 40000000 /dev/urandom > $K/offline/deneme; chown -R \$(stat -c %u:%g $K) $K/offline; restorecon -RD $K/offline"
  adb shell "ls -l $K/offline; du -k -d 2 /data/data/$PKG" > smoke/yedek.txt 2>&1
  adb shell bmgr enable true >> smoke/yedek.txt 2>&1
  adb shell bmgr transport com.android.localtransport/.LocalTransport >> smoke/yedek.txt 2>&1
  adb shell settings put secure backup_local_transport_parameters is_encrypted=true
  timeout 120 adb shell bmgr backupnow "$PKG" >> smoke/yedek.txt 2>&1
  grep -q "Package $PKG with result: Success" smoke/yedek.txt && yd=evet
  adb uninstall "$PKG" >> smoke/yedek.txt 2>&1; sleep 2
  adb install -g "$APK" >> smoke/yedek.txt 2>&1; sleep 5
  adb shell "ls $K/offline/deneme" >/dev/null 2>&1 && yp=evet || yp=hayır
  adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 15
  shot "88-yedekten-sonra"
  # Kayıt gelmediyse uygulama emülatörün dilinde (İngilizce) ve karşılama ekranıyla açılır
  for i in 1 2 3; do open ayarlar; sleep 6; centerOf "Ayarlar" >/dev/null && { yg=evet; break; }; done
  adb logcat -d > smoke/logcat-yedek.txt
fi
[ -f smoke/logcat-yedek.txt ] || echo "yedek günlüğü yok" > smoke/logcat-yedek.txt
echo "telefonun yedeği: alındı $yd, silip kurunca kayıtlar geldi $yg, internetsiz paket yedekte $yp" >> smoke/status.txt

# Ramazan (0.30.0): telefonun saati 3 Ramazan 1448'e (10 Şubat 2027, Mekke'de 18.00) alınır. Ana sayfa iftara kalan süreyi
# yazmalı; "Sahura uyandır" ayın kalan her günü için alarm kurmalı. Saat değiştiği için en sonda.
r0=0; r1=0; rt=
if [ $boot = evet ]; then
  adb shell settings put global auto_time 0; adb shell date -u 021015002027.00 >/dev/null 2>&1; sleep 5
  rt=$(adb shell date -u +%Y-%m-%d | tr -d '\r')
  adb shell am force-stop "$PKG"
  for x in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant "$PKG" "android.permission.$x"; done
  open "/"; sleep 25; shot "91a-ramazan-ana"
  open imsakiye; sleep 8; r0=$(ezanlar); shot "91b-imsakiye"
  # Çizelge bugünün satırıyla açılır, anahtar en üstte
  for i in 1 2 3; do adb shell input swipe $(( W / 2 )) $(( H * 45 / 100 )) $(( W / 2 )) $(( H * 92 / 100 )) 200; sleep 1; done
  if at=$(centerOf "Sahura uyandır[^\"]*|Wake me for suhoor[^\"]*"); then adb shell input tap $(( W * 30 / 100 )) "${at#* }"; sleep 25; fi
  r1=$(ezanlar); shot "91c-sahur"
fi
echo "ramazan: telefonun günü ${rt:-yok}, sahur açılmadan $r0 alarm, açılınca $r1" >> smoke/status.txt

grep -iE "expo.?widgets|glance|PrayerWidget|appwidget" smoke/logcat.txt | head -150 > smoke/widget-log.txt || true
# Yalnız uygulamamızın çökmeleri (Google Play hizmetleri gibi sistem süreçleri hariç) + uygulamanın neden kapatıldığı
{ grep -h -n -B1 -A40 -E "Process: $PKG" smoke/logcat.txt smoke/logcat-boot.txt smoke/logcat-yedek.txt; grep -n -A20 -E "ReactNativeJS.*(Error|Exception)|JavascriptException" smoke/logcat.txt; grep -n -E "Killing [0-9]+:$PKG|$PKG.*has died|DeadSystemException" smoke/logcat.txt | grep -v -E "due to from pid|kill background|permissions revoked" | head -20; } > smoke/crash.txt
# ("due to from pid": otobüs tarifi adımında betiğin bilerek yaptığı force-stop; "kill background": Kıldım adımındaki
# am kill; "permissions revoked": izin adımındaki pm revoke. Üçü de çökme değil)
[ -s smoke/crash.txt ] || echo "çökme kaydı yok" > smoke/crash.txt
grep -E "ReactNativeJS|chromium" smoke/logcat.txt | grep -iE "maplibre|webgl|harita|map error|ssl" | head -60 > smoke/map-log.txt || true
[ -s smoke/map-log.txt ] || echo "harita günlüğü boş" > smoke/map-log.txt
cat smoke/status.txt >> smoke/crash.txt
