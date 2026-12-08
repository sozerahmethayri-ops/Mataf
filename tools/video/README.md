# MATAF İslam eserleri videoları: çizim ve kurgu motoru

YouTube Short (9:16) ve uzun videoları (16:9) baştan sona kendi kodumuzla üretir. Dışarıdan anlatıcı sesi (ElevenLabs) alınır; görsel, hareket ve efekt sesleri bu klasördeki kodla yapılır. Short'larda yapay zekâ görseli ya da videosu kullanılmaz (proje sahibinin 29.11.2026 kararı). Uzun videolarda (16:9) ElevenLabs'ten az sayıda görsel alınabilir (proje sahibinin aynı günkü izni): yalnız manzara ve nesne; insan, Kâbe ve yazı yok, ekranda «Temsilî görsel» notu. Öncelik sırası, sahne künyeleri ve yapım kuralları claude.ai'deki "MATAF İslam Eserleri: Video Prompt Hazinesi" belgesinde.

## Parçalar

| Dosya | İş |
|---|---|
| `sb/geo.py` | 3B izdüşüm: kamera, ressam sıralaması, kesme düzlemi (su), ayna (yansıma), piksel başına doku, kubbe/silindir için hızlı gölgeleme |
| `sb/paint.py` | Suluboya: gürültü, bulanıklaştırma, yıkama, mürekkep, boyalı gökyüzü ve dağ, yağmur, hale; kare sonrası suluboya (titrek kenar, kenarda koyulaşma, pigment, granülasyon) |
| `sb/models.py` | Kâbe (uygulamanın tavaf modeliyle aynı ölçü: 12,86 × 11,03 m, 13,1 m, eksen 151°), örtü, 1614 taşlık diziliş, Hicr, şâzervân, oluk, Osmanlı revakı, kubbe, minare, kandil direkleri, ev, zemin |
| `scenes_v01.py` | Short 01'in on bir sahnesi (sel, yıkılma, fetva, tahta perde, harita, söküm ve yapım, ilk temeller, Kureyş, İbn Zübeyr, 1614 taş, bugün); boyut `SB_SIZE` ortam değişkeninden (Short 1080x1920, uzun 1920x1080) |
| `scenes_v02.py`, `scenes_v03.py`, `sb/medina.py`, `sb/aqsa.py` | Short 02 (Mescid-i Nebevî) ve Short 03 (Mescid-i Aksâ) |
| `scenes_v04.py`, `scenes_v05.py`, `sb/damascus.py` | Short 04 (Kubbetü's-Sahre: soyut mozaik kuşak, plan ve kesit) ve Short 05 (Emevî Camii: Roma kuleleri, minareler) |
| `scenes_v06.py`, `sb/kuba.py` | Short 06 (Kubâ Mescidi): köy (hurma, kuyu, kule-ev), taş taş temel ve duvar, yedi sütunlu gölgelik, Osmanlı ve 1985 yapıları, Medine–Kubâ haritası, soyut kuşak ve 1.400 m sayacı |
| `scenes_k1.py` | Kâbe uzun dizisi 1. bölüm (16:9, 34 sahne): pahalı 3B kareler bir kez 1,25 kat büyük çizilip saklanır, sahnede yavaş kaydırma ve etiket; planlar, kartlar, haritalar, Kâbe'nin içi yalnız plan. Önce `python3 scenes_k1.py prep` |
| `sfx.py` | Efekt sesleri: gürültü, filtre ve zarfla (yağmur, gök gürültüsü, su, yıkılma, rüzgâr, kuş, tahta, keski, kâğıt, ateş, sözsüz uğultu, taş konması, kuyu suyu). Çalgı yok; `python3 -I sfx.py klasör ad…` yalnız adı verilenleri yazar |
| `coast.py`, `data/coast_v01.json` | Harita kıyıları: Natural Earth 1:50m (kamu malı), world-atlas paketinden bölgeye kırpılmış |
| `build_v01.py` (`_v02` … `_v19`) | Kelime zamanlarından kurgu planı (EDL): sahne sınırları, altyazı, tarih kartları, ses katmanları (`audio_layers.json`) |
| `build_k1.py` | Uzun video: üç parçalı seslendirmeyi birleştirir, sahne ve ipucu zamanları (`timing.json`), YouTube altyazısı (SRT, görüntüye basılmaz), EDL, ses katmanları. Metin `k1/script.txt`, `{gösterilen|okunan}` ile sayılar altyazıda rakam, seslendirmede yazı |
| `scenes_v07.py`, `sb/hira.py` | Short 07 (Nur Dağı ve Hira): radyal ağlı dağ yükseltisi (sivri zirve, mağara önünde dar düzlük, sarnıç sekisi), kaya blokları (mağara yalnız dıştan), Osmanlı sarnıcı kalıntısı, yıldızlı gece ve hilal, Mekke haritası ve tavaf, azık natürmortu |
| `scenes_v08.py`, `sb/eyup.py` | Short 08 (Eyüp Sultan): III. Selim'in camisi ve Fâtih'in ilk camisi, türbe ve çini duvar, iki eski minare, Haliç, çınar ve selviler; kara surları, yelkenliler, sade kabir, rivayetteki dört sütunlu kubbe ve kandil, otağ çadırları; Medine'de kerpiç ev; seferler haritası; kılıç ve yastık |
| `scenes_v09.py`, `sb/ayasofya.py` | Short 09 (Ayasofya): gerçek 3B kubbe ağı (doğu yarısı çöker, yüksekliği değişir), yarım kubbeler, timpan duvarları, baskı kuleleri, payandalar, dört minare ve ilk ahşap minare, yanan bazilika; mimar ve sütun haritaları, 537/562 kubbe kesiti, fırtına ve çatlaklar, soyut levha (7,5 m) |
| `scenes_v10.py`, `sb/suleymaniye.py` | Short 10 (Süleymaniye): cami (27,40 m kubbe, yarım kubbeler, ağırlık kuleleri), 28 kubbeli avlu, on şerefeli dört minare, açılan taçkapı ve anahtar, külliye (medreseler, şifâhane, imaret, hamam, arasta), türbeler, Sinan'ın türbesi ve sebili, is odası kesiti |
| `scenes_v11.py`, `sb/sultanahmet.py` | Short 11 (Sultanahmet Camii): ana kubbe, dört yarım kubbe ve eksedralar, ağırlık kuleleri, 30 kubbeli avlu, altı minare, soyut çini yüzeyi, Mescid-i Haram sahnesi, külliye ve türbe; Ayasofya'yla karşılıklı meydan |
| `scenes_v12.py`, `sb/kurtuba.py` | Short 12 (Kurtuba Ulu Camii): dört genişleme evresi (786, 848, 961, 987), çift katlı at nalı kemerler, maksûre kubbeleri, Dımaşk'tan Endülüs'e harita, XVI. yüzyılda ortasına yapılan katedral yalnız kütle olarak |
| `scenes_v13.py`, `sb/kibleteyn.py` | Short 13 (Mescid-i Kıbleteyn): Benî Selime'nin ilk mescidi (Kudüs yönünde gölgelik), kıblenin dönüşü (namazın ortasında 2 + 2 rekât, oklar), Ömer b. Abdülazîz ve Kanûnî dönemi yapıları, 1987 yapısı (iki kubbe, iki minare), Medine–Kudüs–Mekke haritası |
| `scenes_v14.py`, `sb/selimiye.py` | Short 14 (Selimiye): 31,30 m kubbe ve sekiz ayak, ağırlık kuleleri, 70,89 m üç şerefeli dört minare ve üç merdiven, müezzin mahfili, avlu, medreseler ve arasta; Edirne ovası ve Tunca |
| `scenes_v15.py`, `sb/ezher.py` | Short 15 (Ezher Camii): Fâtımî çekirdek ve evreleri, revaklı avlu, Kayıtbay ve Gavri minareleri (çifte merdiven kesiti), Kethüdâ genişlemesi (elli mermer sütun), kapılar, mihrap ve minber; ders halkaları kişisiz (boş kürsü ve rahleler, ışık noktaları) |
| `scenes_v16.py`, `sb/bursa.py` | Short 16 (Bursa Ulu Camii): yirmi kubbeli salon ve on iki ayak, tepesi açık kubbe ve onikigen havuz (içeriden), soyut levhalar, kündekârî minber (2B; parçalar ayrılıp geçer), güdük minare ve tamamlanması, bedesten, hamam ve medrese, 1855 depremi; arkada Uludağ. Kuşbakışında kubbeler ağ modeliyle (`_mesh_dome`): kameraya dönük siluet kubbe (`models.dome`) yukarıdan yassı görünür |
| `scenes_v17.py`, `sb/kayrevan.py` | Short 17 (Kayrevan Ulu Camii): ordugâh çadırları, ilk cami ve hükümet konağı, yıkılıp yeniden yapılışlar, korunan mihrap, 836 yapımı, payandalı duvarlar, 19 m'lik alt kısmı 724'ten kalan üç katlı kare minare, on yedi nefli harim (kesit), lüster çinili mihrap, avlu kuyuları ve güneş saati; Kuzey Afrika ve Endülüs haritaları |
| `scenes_v18.py`, `sb/divrigi.py` | Short 18 (Divriği Ulu Camii ve Dârüşşifâsı): aynı duvarı paylaşan cami ve hastane, dört taçkapı kabartmalı yüzeylerle (`Relief`: önceden hesaplanan albedo ve normal dokusu, önbellekte; kuzey kapısında iri madalyon ve palmetler, batıda dokuma deseni, doğan ve çift başlı kartal, doğuda mukarnas yaşmak, dârüşşifâda iç içe silmeli sivri kemer), beş nef ve yirmi beş ayrı örtü (aşağıdan plan), on iki dilimli kubbe ve kırık piramit külah, abanoz minber, soyut kartuş, kitâbe tarihleri, örtülü avlu, sekizgen havuz ve aydınlık feneri; arkada kale tepesi ve dağlar |
| `scenes_v19.py`, `sb/registan.py` | Short 19 (Registan): üç medrese (Uluğ Bey, Şîrdâr, Tillâkârî) taçkapı, eyvan, avlu, kubbe ve minareleriyle; girintili yüzler kemer ağzına kırpılır (`CFace`, `RPainter`), minare ve kubbeler dokulu dönel şeritler (`rev_face`); bannâî, sekiz köşeli yıldız ve zikzak çinileri, Şîrdâr'ın kaplan ve güneş tasviri (yalnız orta uzaklıktan, güneş yüzsüz), pazar tezgâhları ve halılar, kişisiz ders halkası, Uluğ Bey rasathânesi ve meridyen yayı (tepede kesit), depo dönemi, harap hâl ve iskeleyle onarım; Orta Asya haritası (`data/coast_v19.json`) |
| `tighten.py` | Seslendirmedeki uzun duraklamaları (≥ 0,42 sn) kısaltır, kelime zamanlarını yeni sese eşler (Short 06'dan beri) |
| `mix.py` | Ses karışımı: seslendirme ve efektler numpy ile yerleştirilir, sonra −14 LUFS (ffmpeg `amix` anlatımı erken kesiyordu) |
| `render.py` | Kareleri çizer (4 süreç), kâğıt dokusu, kartlar ve altyazıyla ffmpeg'e verir. 300 karelik parçalar halinde kodlar: süreç yarıda kesilirse aynı komut biten parçaları atlayıp kalandan sürer (parça klasörü kurgu ve sahne kodu değişince yenilenir) |

## Kullanım

```bash
export VIDEO_WORK=~/video-work     # fonts/, v01/audio (seslendirme ve kelime zamanları)
python3 -I sfx.py $VIDEO_WORK/v01/sfx
python3 build_v01.py               # v01/edl.json ve v01/audio_layers.json
python3 render.py $VIDEO_WORK/v01/edl.json
python3 -I mix.py $VIDEO_WORK/v01/audio_layers.json $VIDEO_WORK/v01/out/mix.wav
```

Görüntü ve ses `ffmpeg -i video_noaudio.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af alimiter=limit=0.79:level=false -c:a aac -b:a 192k` ile birleşir (AAC'de tepe −1,5 dB altında kalsın diye sınırlayıcı). Tek sahneyi denemek için `scenes_v01.SCENES['flood'](t, süre)` bir kare (0..1 kayan noktalı dizi) döndürür. Pahalı arka planlar `VIDEO_WORK/sb_cache`'te saklanır.

Yazı tipleri npm'den: `npm pack @expo-google-fonts/lora @expo-google-fonts/nunito @expo-google-fonts/amiri` (OFL). Kıyı verisi: `npm pack world-atlas@2.0.2`, sonra `python3 -I coast.py land-50m.json data/coast_v01.json 14 56 6 50`.

## Kurallar

- Kâbe uygulamanın modelinden çizilir: kuzeyden bakınca kapı soldaki (kuzeydoğu) yüzde Hacerülesved köşesine yakın, Hatîm sağda. Tavaf yukarıdan bakınca saat yönünün tersine.
- Kâbe'nin içi hiçbir karede görünmez: yıkım ve yapım sahneleri göz hizasından, önde tahta çitle; yükselen yapılar çatısıyla birlikte (dolu kütle) çizilir.
- Peygamberler, sahabe, Ehl-i Beyt ve melekler çizilmez; insanlar yalnız uzaktan, yüzsüz küçük figür.
- Ekrandaki bütün yazılar gerçek yazı tipiyle; kuşak ve kapı süslemesi soyuttur, yazı taklidi yok.
- Çalgı ve müzik yok; ortam ve geçiş sesleri `sfx.py`'den.
- Kredi: seslendirme ≈ 1 kredi/karakter (eleven_v4); Seedream 5 Lite görseli (2K) ≈ 212 kredi. Bir üretim çağrısı yeniden denenmez (ikinci çağrı ikinci kez ücret alır).
- Uzun videonun son kartında kaynaklar ve «henüz bir ilahiyatçı kontrolünden geçmedi» notu durur.
