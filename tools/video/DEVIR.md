# İslam eserleri videoları: devir notu (08.12.2026)

Bu not, işi başka bir Claude oturumunda ya da hesabında sürdürmek için gerekenleri toplar. Önce `README.md`'yi (parçalar ve kullanım), sonra bunu oku.

## Nerede ne var

- **Kod:** `sozerahmethayri-ops/Mataf`, dal `claude/gracious-bell-2wa5xw`, klasör `tools/video/`.
- **Plan belgesi:** claude.ai'deki "MATAF İslam Eserleri: Video Prompt Hazinesi" (34 yapı, her yapı bir sekme; 04-09 sekmelerine doğrulanmış metin ve kaynak eklendi). Belge eski hesaptadır: yeni hesaba geçerken belgeyi açıp her sekmeyi dışa aktar (Markdown ya da Word) veya belgeyi yeni hesapla paylaş. Bağlantı: https://claude.ai/artifact/5oTQSKR91fDDbXTrPLVxd5
- **Çalışma verisi:** `devir_veri.zip` (proje sahibine ayrıca verildi). Açınca `VIDEO_WORK` klasörü olur: seslendirmeler (`vNN/audio/take1.mp3`, uzun videoda `k1/audio/part0-2.mp3`), kelime zamanları (`words.json`, `words_tight.json`), metinler (`script.txt`, `tts.txt`), kurgu dosyaları (`edl.json`, `timing.json`, `audio_layers.json`), uzun videonun yapay zekâ görselleri (`k1/ai/`), yazı tipleri (`fonts/`), deneme ve son çizim betikleri (`tools/`). Efekt sesleri (`v01/sfx`) ve önbellek (`sb_cache`) pakette yok, yeniden üretilir.
- **Bitmiş videolar** (proje sahibine gönderildi): Short 01 Kâbe (`v01/out/final.mp4`), 02 Mescid-i Nebevî, 03 Mescid-i Aksâ, Kâbe uzun video 1. bölüm (16:9; `kabe_bolum1.mp4`, `.srt`, `kapak.jpg`, `youtube.txt`), 04 Kubbetü's-Sahre, 05 Emevî Camii, 06 Kubâ Mescidi, 07 Nur Dağı ve Hira, 08 Eyüp Sultan, 09 Ayasofya, 10 Süleymaniye, 11 Sultanahmet, 12 Kurtuba Ulu Camii, 13 Mescid-i Kıbleteyn, 14 Selimiye, 15 Ezher.

## Durum

| No | Yapı | Seslendirme | Kod | Video |
|---|---|---|---|---|
| 01-06 | Kâbe, Nebevî, Aksâ, Kubbetü's-Sahre, Emevî, Kubâ | var | var | bitti |
| K1 | Kâbe uzun video 1. bölüm (16:9) | var | var | bitti |
| 07-13 | Hira, Eyüp Sultan, Ayasofya, Süleymaniye, Sultanahmet, Kurtuba, Kıbleteyn | var | var | bitti |
| 14 | Selimiye | var | var | bitti |
| 15 | Ezher | var | var | bitti |
| 16 | Bursa Ulu Camii | var | var | çiziliyor (`bursa_short16.mp4`) |
| 17 | Kayrevan Ulu Camii | var | var | sırada (`kayrevan_short17.mp4`) |
| 18 | Divriği Ulu Camii ve Dârüşşifâsı | var | var | sırada (`divrigi_short18.mp4`) |
| 19 | Registan | var | var | sırada (`registan_short19.mp4`) |
| 20+ | Belgedeki sırayla (20: İsfahan) | yok | yok | yok |
| K2 | Kâbe uzun video 2. bölüm | yok | yok | proje sahibinin onayı bekleniyor |

Belgeye doğrulanmış metni eklenmemiş sekmeler için metin `vNN/script.txt`'te, kaynak videonun sonundaki yazıda. Bursa Ulu Camii: Niğbolu sonrası "yirmi cami adağı" rivayeti TDV'de ("Ulucami", "Bayezid I", "Bursa", "Niğbolu") bulunamadı, videoya girmedi; minberdeki parça sayısı ve âyet sayısıyla bağ kurulan yorum da kullanılmadı.

Kayrevan: minberin ve mihrap çinilerinin tarihleri TDV maddesinde kesin geçmediği için videoya girmedi. Divriği: kapıdaki gölge oyunu ve "hiçbir motif aynı değil" sözü TDV'de yok, kullanılmadı (yerine "yirmi beş bölümden oluşan değişik tonoz ve kubbeli birimler"); UNESCO bilgisi ve Kültür Portalı bu oturumdan açılamadığı için doğrulanamadı, videoya girmedi. Turan Melek Hatun TDV'de "eşi" diye geçer ("Mengücüklüler" maddesinin bir yerinde "mahallî rivayete göre zevcesi").

Registan: minarelerin doğrultulması (1932), 1897 depremi, Tillâkârî'deki yaldızlı süsleme ve UNESCO bilgisi TDV maddelerinde ("Uluğ Bey Medresesi", "Şîrdâr Medresesi", "Uluğ Bey", "Semerkant Rasathânesi", "Semerkant") bulunamadı, videoya girmedi. Uluğ Bey'in ölümü anlatılmadı. Şîrdâr taçkapısındaki kaplanlar yalnız orta uzaklıktan, güneş yüzsüz düz daire.

## Proje sahibinin kuralları

- Short'larda yapay zekâ görseli ya da videosu yok: görüntü, hareket ve efekt sesi bu klasördeki kodla; dışarıdan yalnız seslendirme (ElevenLabs).
- Uzun (16:9) videolarda ElevenLabs'ten yalnız manzara ve nesne görseli; insan, Kâbe ve yazı yok; ekranda «Temsilî görsel».
- Peygamberler, sahabe, Ehl-i Beyt, melekler ve padişahlar çizilmez; kişiler gerekiyorsa nesneyle anlatılır (taş, anahtar, kapı). Kâbe, Kabr-i Saâdet ve Hira mağarasının içi hayalden çizilmez. Yapay Arapça yazı ve yazı taklidi yok (kitâbe, levha soyut). Çalgı ve müzik yok. Kaynak ekranda. Hanefî, Diyanet ölçüsü. Güncel siyaset yok; tartışmalı konuda yalnız tarih. Tavaf saat yönünün tersine. Rivayetler "rivayete göre" diye.
- Her bilgi TDV İslâm Ansiklopedisi maddesiyle doğrulanır: `curl -L https://islamansiklopedisi.org.tr/<madde>`; doğrulanamayan bilgi videoya girmez, belgeye not düşülür.
- Kapanış: soru ve "Yorumlara yazın". Anlatıcı her videoda aynı.

## Seslendirme (ElevenLabs)

- Ses: "Sinan - Deep & Clear Turkish Narrator", voice_id `Rn6ATQ4HFbyhBC6mze4Z`; model `eleven_v4`; `generations_count` 1. Bir üretim çağrısı yeniden denenmez (ikinci kez ücret alır).
- Tuval (flow): `TBgyprbf778qHnYBJbZ9`. Yeni hesapta ElevenLabs bağlayıcısı aynı ElevenLabs hesabına bağlanmalı.
- Maliyet ≈ 1 kredi/karakter (Short başına ≈ 1.000-1.250). Kelime zamanları için Scribe (`eleven_scribe_v1`, 0 kredi): üretimin node'u `connect_from` olarak verilir.
- Metin işaretleri: `{gösterilen|okunan}` (altyazıda rakam, seslendirmede yazı), kancadan sonra `[pause]`.
- Sıra: `script.txt` → `tts.txt` (işaretlerin okunan hali) → seslendirme → `take1.mp3` → Scribe → `words.json` → `python3 -I tighten.py take1.mp3 words.json narr.wav words_tight.json 0.42 0.72` → `build_vNN.py`.

## Çizim ve kurgu

```bash
export VIDEO_WORK=/yol/devir_veri          # fonts/, vNN/
cd tools/video
python3 -I sfx.py $VIDEO_WORK/v01/sfx      # efekt sesleri (bir kez)
python3 -I build_v07.py                    # v07/edl.json, timing.json, audio_layers.json
python3 render.py $VIDEO_WORK/v07/edl.json # 4 süreç; Short başına ≈ 30-45 dk
python3 -I mix.py $VIDEO_WORK/v07/audio_layers.json $VIDEO_WORK/v07/out/mix.wav
ffmpeg -y -i $VIDEO_WORK/v07/out/video_noaudio.mp4 -i $VIDEO_WORK/v07/out/mix.wav -map 0:v -map 1:a -c:v copy \
  -af "alimiter=limit=0.79:level=false" -c:a aac -b:a 192k -shortest -movflags +faststart $VIDEO_WORK/v07/out/hira_short07.mp4
```

- `tools/final_vNN.sh` (pakette) bu dört adımı sırayla yapar; dosya yolları eski oturumundur, `VIDEO_WORK`'e göre düzelt.
- Tek kare denemesi: `tools/vNN_frames.py` (pakette) seçilen anlardan kare ve tabaka (`vNN/test/sheet.jpg`) çizer.
- Hedef: 1080 × 1920, 30 fps; ses −14 LUFS, tepe ≈ −1,7 dB. Kalite denetimi: 4 sn'de bir kare tabakası (`ffmpeg -vf fps=1/4`) ve `ebur128`.
- Çıktı adları: `hira_short07.mp4`, `eyup_short08.mp4`, `ayasofya_short09.mp4`, `suleymaniye_short10.mp4`, `sultanahmet_short11.mp4`, `kurtuba_short12.mp4`, `kibleteyn_short13.mp4`, `selimiye_short14.mp4`, `ezher_short15.mp4`, `bursa_short16.mp4`, `kayrevan_short17.mp4`, `divrigi_short18.mp4`, `registan_short19.mp4`.
- Konteyner yeniden başlarsa çizim yarıda kalır: `tools/chain_resume.sh` (pakette; 15–19 için `chain_resume2.sh`) biten videoları atlar, yarım kalanı `render.py`'nin parçalarından sürdürür.
- Kuşbakışı (yüksek açılı) sahnelerde kubbeyi ağ modeliyle çiz (`sb/bursa.py` `_mesh_dome`); kameraya dönük siluet kubbe (`models.dome`) yukarıdan yassı görünür. İç mekânda kamera ayağa ya da duvara 6 m'den yakın durmasın; deneme karesinde önce bak.
- Ressam sıralamasında katman sabittir (önce katman, sonra nesne derinliği): yapının arkasında kalan ev, ağaç, kale, kameraya arkası dönük taçkapı, alçak kamerada çatı feneri ve arkada kalan minare duvardan önceki katmana alınmalı, yoksa duvarın üstüne boyanır (`sb/divrigi.py` `depth_layers`, `town`).
- Girintili yüzler (eyvan, kemerli nişler) kemer ağzına kırpılarak çizilir (`sb/registan.py` `CFace`, `RPainter`); dik yukarı bakan çekimde arka planı uzun tut (`scenes_v19.py` `reg_bd`, 3 × ekran yüksekliği), yoksa üstte siyah kalır. Uzakta ince çizgili doku (derz, kesik çizgi) titrer: düşük frekanslı, yumuşak kenarlı desen kullan.

## Commit kuralı

Türkçe, `araçlar:` önekiyle; `npm run typecheck`, `npm run lint`, `npm run check` temiz kalmalı (CLAUDE.md).
