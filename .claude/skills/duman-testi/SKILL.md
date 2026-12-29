---
name: duman-testi
description: MATAF'ın Android emülatör duman testini (android-smoke.yml, scripts/smoke.sh) başlatır, bitmesini bekler, smoke-latest sonuçlarını indirip bitti ölçütlerini denetler ve ekran görüntülerini tek sayfada birleştirir. Kutular (widget), ezan bildirimi ve "Kıldım", vakit alarmları, expo-widgets yaması, izin, derin bağlantı, yazı tipi ya da başka yerel (native) davranış değiştiğinde; bir deneme dalını main'e almadan önce ya da sürüm çıkardıktan sonra; "duman testi", "smoke test", "emülatörde dene", "telefonda nasıl görünüyor" denince bu skilli kullan.
---

# Duman testi (Android emülatör)

GitHub Actions'ta API 34 emülatörü kurulur, APK yüklenir, `scripts/smoke.sh` uygulamayı gezer: sekmeler, 25 ekran, beş kutunun eklenmesi, vakit alarmları, mushafta sayfa çevirme, ekran kapalıyken Kur'an dinleme ve tavaf sayacı, Arapça ses, aç/kapat satırı, telefonun büyük yazı ayarı, Arapçaya geçiş, bildirimdeki "Kıldım", kalıcı bildirim geniş ekranda, kullanıcının ezan kaydı, en sonda telefonu yeniden başlatma. Bir tur yaklaşık 30–35 dakika sürer. Sonuçlar "smoke-latest" sürüm sayfasına yüklenir (`smoke.zip`: bütün görüntüler ve günlükler; ayrıca `status.txt`, `crash.txt`); her tur öncekinin üstüne yazar. O sayfadaki tek tek `screen-*.png` dosyaları 29.12.2026'dan kalma, bayattır.

Gerçek telefon denemesi henüz yok; yerel davranışın tek kanıtı bu test. Bu yüzden kutu, bildirim, alarm, yama, izin ya da derin bağlantı değiştiyse "bitti" demeden önce çalıştır.

## Çalıştırma

Tek komut başlatır, bekler ve denetler. Arka planda çalıştır (Bash `run_in_background`); bitince bildirim gelir, ön planda bekleme:

```bash
python3 -I .claude/skills/duman-testi/scripts/smoke_check.py --start main
```

- Deneme dalında: `--start <dal>`. Önce dalı gönder (`git push origin <dal>`); test GitHub'daki son commit'i dener.
- Güncelleme denemesi (`main`'e almadan önce, ~35 dk): `--start <dal> --betik guncelleme.sh`. Yayındaki APK'nın üstüne dalın APK'sı kurulur (imza); sonra yayındaki sürümün emülatör derlemesinde dil, palet, namaz kaydı ve kutu eklenip aynısı yapılır. Özette her kurulum `Success`, iki sürümde de `dünün sabahı  checked="true"`, `kutu: güncellemeden sonra duruyor`, `dil: Türkçe kaldı`, `karşılama ekranı: çıkmadı`, `yedek dosyası: geri yüklendi` (ardından ana sayfa Zümrüt), `uygulama: açık` olmalı; `ezan alarmı` satırında alarmlar güncelleyince, açılınca ve konum izni kapalıyken durmalı, telefon başka ülkenin saat diliminde açılınca 0'a inmeli; palet ve kutu görüntülerde (`hepsi.png`). Açılış ekranı satırları seçilen paletin kâğıdını yazar: `(Gül): #FEEEEE`, `(Gül, uygulamada Koyu, telefon açık): #220F17`, `(yeniden Sistem): #FEEEEE`; yanında başka renk (`#FFFFFF`, `#000000`) varsa açılışta parlama var demektir. `bildirim rengi (Gül)`: `color=0xffbe1357` (paletin `accent`'i; "Kıldım" yazısı Android 12+'da sistemin renginde kalır).
- Yayındaki APK açılıyor mu (yayından sonra, derlemesiz, ~5 dk): `--start main --betik yayindaki.sh`. Tur emülatör için ayrı derlenir; kullanıcının indirdiği telefon (arm64) derlemesini yalnız bu betik açar. Özette `kurulum: Success`, yeni sürüm ve `uygulama: açık` olmalı.
- İnternetsiz ve yavaş ağda ilk kullanım (~30 dk; ağ isteyen bir ekran değişince): `--start <dal> --betik internetsiz.sh`. Uygulama uçak kipinde ilk kez açılır, sonra ağ 57 kbit'e düşürülür, en son çevrimdışı paketin hepsi inip uçak kipinde denenir (`paket: S sn; İndirildi …` üç parça da; `İnemedi` olmamalı). `hepsi.png`'de her ekran ya içeriğini ya da ne olduğunu anlatan bir cümle göstermeli; boş sayfa, bitmeyen dönen simge ya da aranamadığı halde "bulunamadı" hatadır.
- Başlamış bir tur için: `--run <run_id>`. Yalnız son sonuçları yeniden denetlemek için seçeneksiz çalıştır.
- Çıktı klasörü `--out` ile değişir (varsayılan `$TMPDIR/duman-testi`). Kullanıcıya gösterilecek görüntüler için scratchpad klasörünü ver.

Betik `smoke.zip`'i indirip çıktı klasörüne açar, bu turdan olduğunu tarihiyle doğrular. Her ölçüt için `OK` ya da `HATA` yazar ve kutu, Kur'an, Kıldım görüntülerinden birleşik resimler üretir. Çıkış kodları: 0 temiz, 1 ölçüt tutmadı, 2 iş akışı başarısız ya da sonuç bulunamadı.

Elle yapmak gerekirse:

```bash
gh api -X POST repos/sozerahmethayri-ops/Mataf/actions/workflows/android-smoke.yml/dispatches -f ref=main
curl -sSL -o status.txt https://github.com/sozerahmethayri-ops/Mataf/releases/download/smoke-latest/status.txt
```

## Bitti ölçütleri

- `crash.txt` "çökme kaydı yok" ile başlar.
- `status.txt`'te beş kutu satırı da eklendi gösterir: `widget`, `NextPrayerWidget`, `PrayerListWidget`, `PrayerStripWidget`, `PrayerLogWidget`. Değer `1` ya da `dokunma x y` olabilir, `0` olmamalı.
- `vakit alarmı: 24 (farklı an: 24)`
- `tam zamanlı alarm: 24`: alarmlar izin sorulmadan tam zamanlı (`USE_EXACT_ALARM`, 0.28.0).
- `arapça: uygulama açık evet, düzen sağdan-sola`: Arapça seçilince uygulama kendini yeniden açtı ve yön döndü (0.28.0).
- `mushaf: 2 3 4 3` ve `mushaf (Arapça): 2 3 4 3`: görünen sayfanın numarası; iki sayfa ileri, bir sayfa geri (0.28.0).
- `dinleme: PLAYING, ekran kapalı evet, PLAYING, sıradaki âyete geçti evet, hizmet 1, duraklat PAUSED, sürdür PLAYING, durunca hizmet 0`: sûre ekran kapalıyken ve pilde okunmaya devam etti, medya düğmesi durdurup sürdürdü (0.28.0). Bekleme 75 sn; `DINLE_SN` ile uzatılır.
- `arapça ses: … başka dilde 0`: "Dinlet" Arapça metni telefonun kendi diliyle okutmadı (0.28.0). İstek sayısı 0 ise 49 numaralı görüntüde "Telefonda Arapça ses yok" satırı olmalı; ayrıntı `tts.txt`'te.
- `sayaç: hizmet 1, ekran kapalı evet, yazı … tamamlandı, dönünce hizmet 0`: yedinci şavt ekran kapalıyken sayıldı, kilit ekranı bittiğini yazdı, uygulamaya dönünce konum hizmeti kapandı (0.30.0). Emülatörde konumu `adb emu geo fix` yürütür. Şavt, çizgi ~40° geçilince tamamlanır (gürültü payı ve beş ölçümün medyanı): yazıyı çizgide okuyan betik bir şavt eksik görür.
- `ezan kaydı: plan N, seçildi evet, arka planda S sn, panel açılınca sustu evet`: ezan bildirimleri açılınca plan telefona alarm olarak yazıldı (N ≥ 70: 14 gün, günde beş vakit), kullanıcının kaydı (45 sn'lik deneme sesi) uygulama arkadayken sonuna dek okundu (S ≥ 35) ve bildirim paneli açılınca kesildi (0.30.0).
- `bildirim izni: açıkken N ezan; kapatılınca 0 ezan, uyarı var, kutu 0; izin verince N ezan, uyarı yok, kutu 1`: bildirim izni telefondan kapatılınca ana sayfa uyardı; uyarıdan izin verilince ezanlar ve paneldeki vakit kutusu uygulama yeniden açılmadan döndü (0.30.0).
- `yeniden başlatınca ezan alarmı: N`: telefon yeniden başlayınca plan uygulama açılmadan geri geldi (0.30.0). `yeniden başlatınca bildirim rengi`: paneldeki vakit kutusunun simgesi önce ve sonra aynı renkte.
- `onay penceresi: açıldı evet, vazgeçince duruyor evet, onaylayınca işledi evet`: silme ve sıfırlama soruları uygulamanın kendi penceresinde açılıyor, düğmeleri doğru işliyor (0.30.0).
- `aç/kapat satırı: önce true, dokununca false, yeniden true`: Ayarlar'daki Titreşim satırının yazısına dokununca anahtar değişti (0.28.0).
- `zorla durdurulup açılınca vakit alarmı: 24`: Android'in "Zorla durdur"u alarmları siler; uygulama açılınca hepsi yeniden kuruldu (0.29.0).
- `yeniden başlatma: açıldı evet, kalıcı bildirim 1, vakit alarmı 24`: telefon yeniden başlayınca bildirim ve alarmlar uygulama açılmadan geri geldi (0.28.0). `açıldı hayır` emülatörün dönmediğini gösterir; testi yeniden çalıştır.
- `şehir: seçildi evet (S sn), ezan N, şehre göre N (aynı anda az), saat dilimi Asia/Riyadh olunca soru var, konuma dönünce N (aynı anda ≈ N)` (0.30.0): arama sonucu birkaç saniyede geldi (S ≤ 8; betiğin ekranı okuması dahil), Üsküdar elle seçilince ezan alarmları o şehre göre yeniden kuruldu; telefon başka saat dilimine geçince ana sayfa sordu, "Konumuma geç" eski planı geri getirdi.
- `saat dilimi: açık uygulama 1 kez yeniden açıldı` (0.30.0): telefonun saat dilimi değişince açık kalan uygulama vakitleri yeni saatle yazmak için kendini yeniden açtı; 90e görüntüsünde vakitler telefonun yeni saatine uymalı. 2 ve üstü döngü demektir.
- `telefonun yedeği: alındı evet, silip kurunca kayıtlar geldi evet, internetsiz paket yedekte hayır` (0.30.0): paketin yerine 40 MB'lık dosya konup yerel yedek hizmetiyle yedek alınır, uygulama silinip yeniden kurulur. `alındı hayır` ise `yedek.txt`'te hangi klasörün 25 MB'ı aştığına bak.
- `ramazan: telefonun günü 2027-02-10, sahur açılmadan N alarm, açılınca N + 20'den çok` (0.30.0): telefonun saati Ramazan'a alınır; "Sahura uyandır" ayın kalan her günü için alarm kurdu.
- `kıldım: süreç kapatıldı evet, bildirim önce 1, düğme 1, sonra 0, görev 1` (kalıcı vakit bildirimi ve sistemin grup özeti `ranker_group` bu sayıma girmez) — süreç kutu yenilemesi sürerken kapanmayabilir: betik `am kill`'i 15 kez dener
- `kalıcı bildirim: 1`: bildirim panelindeki vakit kutusu (0.23.0)
- `dokununca öndeki` satırında `app.mataf.navigator` geçer: kutuya dokununca uygulama açılır.
- `sistem teması: parlaklık A, telefon koyuyken B, yeniden açıkken C`: "Sistem" seçiliyken uygulama telefonun koyu temasını izledi; B, A'dan en az 60 düşük, C yeniden A'ya yakın (0.29.0).
- `ayarlar teması: parlaklık A, koyu seçilince B, yeniden açıkta C`: uygulama açıkken tema değişince kâğıt zemin de değişti; B, A'nın %40'ından az, C, A'ya yakın (0.29.0).
- `akıcılık <ekran>: …` (kuran, menu, ayarlar, tecvid, mushaf; 0.29.0): ölçüt değil, bilgi. Üç kaydırmada çizilen kare, takılan kare ve kare süreleri; emülatör ekran kartını yazılımla taklit ettiği için yalnız önceki turla karşılaştır.
- Hiçbir satırda `NOT RUNNING after …` yok.
- Değişen ekranın görüntüsü gözle doğru. Ölçütler geçse de görüntülere mutlaka bak: kutu düzeni, kesilen yazı ve boş çizim yalnız görüntüde görünür.

## Görüntüler

Emülatör ekranı 320×640 dp; gerçek telefonlar daha geniş olduğu için yazılar burada daha erken kesilir. Adlar `screen-<no>-<ad>.png`:

| No | Ekran |
|---|---|
| 01 | ilk açılış (Hoş geldiniz); `01b-ana-kalem`, `01c-ana` hemen ardından ana sayfa (ilk konum gelene dek "Konum alınıyor…" yazabilir; çizim 76'da) |
| 68–69 | telefon koyu temadayken uygulama; koyu açılış ekranı |
| 02a–02c | Ulaşım haritasının açılışı (10/25/45 sn) |
| 02–06 | alt sekmeler; 07–08 kaydırarak sekme geçişi |
| 11 | Kur'an okuma (Kehf, hatim ayracı): hat ve âyet işaretleri burada görünür |
| 12–35 | sırayla zikir, vakitler, kıble, cami, şehir, ulaşım, tavaf, umre, hac, cemerat, hac-harita, grup, sa'y, otel, acil, kaza, çevrimdışı, navigasyon, ayarlar, hadis-dua, bildirimler, yerlerim, tren, erişim (`-2` ve `-kaydir` ekleri ikinci görüntü) |
| 30–33, 66–67 | koyu tema, Zümrüt paleti, açık tema, harita teması; koyu temada tavaf ve ana sayfa |
| 36–37 | Mekke otobüs tarifi ve adımları |
| 38–39 | mushaf: açılış, çevirmelerden sonra 3. sayfa |
| 49 | Arapça ifadede "Dinlet"ten sonra (Arapça ses yoksa uyarı satırı) |
| 52 | Kur'an'ın "Görünüm" penceresi (alttan açılır; yazı ve düğmeler ekrana sığmalı) |
| 53–57, 64–65 | Arapça: ayarlar, vakitler, harita, Kur'an, mushaf (64), ana sayfa (65); 57 Türkçeye dönüş |
| 58–59 | sûre dinlerken alt çubuk; ekran açılınca bildirim panelindeki okuma denetimi |
| 50–51 | canlı hutbe çevirisi: ekran ve "Dinlemeye başla"dan sonra (emülatörde konuşma hizmeti olmayabilir; ölçüt çökmemesi) |
| 40–43 | kutu ekleme onayı, ana ekran, kutuya dokununca |
| 44–47 | kare, uzun, tek satır, namaz takibi kutuları eklendikten sonra |
| 48-ana-ekran-0…4 | bütün kutular eklendikten sonra ana ekranın sayfaları |
| 60–61 | "Kıldım" bildirimi ve dokunduktan sonra; aynı panelde kalıcı vakit bildirimi (dar ekranda üçerli iki satır) |
| 34 | Ayarlar'da aç/kapat satırı |
| 70–75 | telefonun yazı boyutu "en büyük" (1,3): ana sayfa, vakitler, namaz takibi, sûre, ayarlar, harita; hiçbir yazı kesilmemeli |
| 76 | soğuk açılışta ana sayfa çiziminin kalemle açılması: arka arkaya 16 kare (birleşik `kalem.png`); önce kalemle çekilen mürekkep çizgileri, sonra yayılan boya görünmeli, son kareler tamam |
| 62 | yeniden başlatmadan sonra bildirim paneli |
| 88 | yedekten dönen uygulamanın açılışı: Türkçe ana sayfa, seçilen palet; karşılama ekranı çıkmaz |
| 63 | kalıcı bildirim 360 ve 411 dp genişlikte (ekran geçici büyütülür): kapalı görünümde "… vaktine kalan" ve tam sayaç |
| 78a–79 | tavaf sayacı: başlayınca (sayaç ekranın başında), altı şavt işaretli, ekran kapalıyken bittikten sonra (birleşik `sayac.png`) |
| 85–87 | gerçek karolarla sokak haritası: koyu temada cami, Arapça ve Türkçe şehir (birleşik `sokak.png`, 15, 16 ve 25 ile): zemin paletin kâğıdı, yer adları okunur ve uygulamanın dilinde ("Mekke") |
| 83–84 | Onay penceresi; yazı alanı ve imleci (birleşik `pencere.png`) |
| 90a–f | Şehir seçimi: arama, bildirim paneli, ana sayfa ve ana ekran kutusu şehrin adıyla; saat dilimi değişince soru, konuma dönünce (birleşik `sehir.png`) |
| 91a–c | Ramazan'da ana sayfa (iftara kalan), imsakiye, sahur açılınca (birleşik `ramazan.png`) |
| 80–82, 89a–c | Bildirimler: ezan açılınca, kayıt seçilince; ezan okunurken bildirim paneli; izin kapalıyken ana sayfadaki uyarı, sistemin sorusu, izin verilince ana sayfa (birleşik `ezan.png`) |
| 77 | başlatıcının uygulama listesinde simge (01 ve 13 ile birlikte `ilk.png`) |

`logcat.txt`, `media.txt` (medya oturumu), `tts.txt` (cihaz sesi istekleri), `widget-log.txt` (Glance/kutu günlüğü), `alarm.txt`, `alarm-all.txt`, `alarm-sections.txt` (AlarmManager dökümü) `yedek.txt` (telefon yedeği adımı: klasör boyları ve yedek hizmetinin yanıtı) ve `map-log.txt` de `smoke.zip`'te.

## Bilinen aksaklıklar

- **`widget eklendi: 0`:** Başlatıcının ekleme penceresi bazen arkada kalıyor. Bu kod hatası değil, otomasyon aksaklığı; testi yeniden çalıştır. O kutunun kodu son başarılı turdan beri değişmediyse bunu not et.
- **Ana ekran tuşu:** Kutunun konduğu sayfayı her zaman açmıyor. 44–47 boş görünürse `48-ana-ekran-*` sayfalarına bak; `logcat.txt`'te `AddWorkspaceItemsTask` satırı kutunun konduğu sayfayı (`screen=`) gösterir.
- **`vakit alarmı: 34`:** Çözüldü (0.23.0). Fazlalık, `dumpsys alarm`ın "Removal history" bölümündeki iptal edilmiş eski alarmlarmış; sayım artık o bölümden önce durur. Yine 24'ü aşarsa `alarm-all.txt`'te aynı vakte kurulmuş ikinci bekleyen alarmı (`origWhen`) ara.
- **Kısa kaydırma boşa gider:** `input swipe` 250 ms sürünce ve ekran o sırada 100–190 ms takılınca (ilk çizim) aradaki hareket hiç gönderilmez, liste geri döner. 28.12.2026'da mushafta görüldü: 24 kaydırmadan yalnız biri, takılmanın 192 ms olduğu, tutmadı. Gerçek parmakta olmaz. Sayfa çeviren kaydırmayı 600 ms ver.
- **Yarım kalan tur:** `status.txt` yalnız `running` içeriyorsa tur yarıda kesilmiştir; iş akışının günlüğüne bak (`gh api repos/sozerahmethayri-ops/Mataf/actions/runs/<id>/jobs`, sonra `…/actions/jobs/<iş>/logs`).

## Sonucu kaydetme

Temiz turdan sonra CLAUDE.md "Şu anki durum → Doğrulandı" satırına bu turda ilk kez görülen şeyi ekle (ör. "0.22.0'da sayaç saniye saniye işliyor"). Proje sahibine kısa yaz: çökme yok, beş kutu, alarm 24/24, Kıldım, görüntüde ne görüldü. Kullanıcının görmesi gereken birleşik resmi `SendUserFile` ile gönder.

## Akışa adım eklemek

Adımlar `scripts/smoke.sh`'te:
- Yardımcılar: `open "rota?param"` (derin bağlantı `mataf://…`), `step "NN-ad" bekleme_sn` (görüntü alır, uygulama ölmüşse `NOT RUNNING` yazar), `shot "ad"`, `tap x y` (binde birlik konum), `tapText "Metin|Diğer"` (uiautomator ile bul, dokun; metin düğmenin erişilebilirlik adı da olabilir), `centerOf "Metin"` (ortasının konumunu yazar), `seekText "Metin"` (sayfayı aşağı, sonra yukarı kaydırarak arar).
- Bildirim panelini `panel` ile aç: emülatörde ilk istek yarıda kalabiliyor.
- Yeni ekran görüntüsüne boş bir numara ver. `status.txt`'e yazdığın yeni ölçütü bu skilldeki listeye ve `smoke_check.py`'ye de ekle.
- Tek bir davranışı denemek için bütün turu bekleme: `scripts/` altına kısa bir betik yaz, dala gönder, `gh api -X POST …/dispatches -f ref=<dal> -f 'inputs[betik]=<betik>.sh'` ile çalıştır (~15 dk, çoğu APK derlemesi); iş bitince betiği sil.
- Her saniye değişen ekranda (ana sayfa, vakitler: geri sayım) uiautomator hiç okuyamaz ("could not get idle state"): orada yazı arama. Binde birlik konumla dokun ya da öğeyi renginden bul (`smoke.sh` → `uyari`).
