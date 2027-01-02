# Veri kaynakları ve doğruluk

## Yayımlanmış ölçülerden alınanlar

- **Kâbe:** 12,86 × 11,03 m taban, 13,1 m yükseklik (Wikipedia).
- **Osmanlı revakı:** dış ölçü 192 × 132 m (Archnet).
- **Mes'a:** 394 m uzunluk, 40 m genişlik, 4 kat (İki Kutsal Mescid İşleri Genel Kurumu). Safa, Kâbe'nin ≈150 m güneydoğusunda.
- **Saat Kulesi:** 601 m. **Mescid-i Haram minareleri:** en yüksek 139 m.
- **Mescid-i Nebevî:** bina ≈ 98.500 m², avlular 235.000 m² (Saudipedia); zemin kat 12,55 m; 18 m çaplı 27 sürgülü kubbe; yeni minareler ≈105 m; 250 şemsiye, 143.000 m² gölge.
- **Ravza:** ziyaret saatleri Suudi Basın Ajansı, 20 Ekim 2026 duyurusu; Nusuk izni, içeride 20 dk, yeni izin 365 gün sonra. 28.12.2026'da haberlerle yeniden karşılaştırıldı, değişiklik yok.
- **Yeşil Kubbe:** 1837'de yeşile boyandı (TDV İslâm Ansiklopedisi, “Hücre-i Saâdet”).

## OpenStreetMap'ten alınanlar (© OpenStreetMap katkıcıları, ODbL)

- **3D binalar:** Mescid-i Haram'ın dış hattı ve Mataf avlusu, Mes'a, Kral Abdullah genişlemesi, 13 minare,
  kubbeler ve Ebrâcü'l-Beyt (Saat Kulesi, 601 m); Mescid-i Nebevî'nin dış hattı, 10 minare (6 × 104 m, 4 × 70 m),
  Yeşil Kubbe'nin yeri ve çapı, çevredeki yapılar ve Cennetü'l-Bakî sınırı. Ayrıntı: `scripts/osm-3d.md`.
- **Hizmet noktaları:** Harem çevresindeki tuvalet, abdest yeri, asansör, sağlık ve yardım noktaları (`src/data/osm/services.ts`,
  28.12.2026, `scripts/services_osm.py`). Kadın/erkek ayrımı OSM etiketinden; sahada tabelayla karşılaştırılmadı. OSM'de
  Mekke için zemzem noktası yok; mescitlerin içindeki zemzem noktaları bilinmediği için uygulamada yer almaz.
- **Şehir listesi (0.30.0, `src/data/cities.ts`):** vakit yeri olarak elle seçilen 81 il, 922 ilçe ve dünyadan yaklaşık
  4000 şehir; adlar, nüfus ve yer OSM'den (29.12.2026, sorgular `scripts/osm-3d.md`). Üretim `scripts/cities.mjs`. Ülke
  adları telefonun kendi listesinden değil, Unicode CLDR'dan (Unicode License v3) gömülü. Saat dilimi üretirken
  `@photostructure/tz-lookup` paketinden (CC0) alınır; paket uygulamaya girmez. Ekranın altında "© OpenStreetMap katkıcıları" yazar.
- **Uhud (Seyyidü'ş-Şühedâ Camii):** 24°30′12,66″K 39°36′45,78″D (Vikipedi). Medine'deki diğer ziyaret yerleri OSM'den.
- **Yürüme rotası:** gerçek dış hatların çevresinden en kısa yol (görünürlük ağı).

### Kapılar ve şehir dokusu (0.23.0)

- **Ana kapı numaraları:** Mekke'de 1 Kral Abdülaziz, 45 Fetih, 62 Umre, 79 Kral Fahd, 100 Kral Abdullah. Kaynak: Genel Kurum'un (Mescid-i Haram ve Mescid-i Nebevî İşleri) 2025 duyurusu. Medine'de büyük kapı grupları: 1 Selam, 7–9 Kral Suud, 20–22 Kral Fahd, 33–35 Kral Abdülaziz, 37 Mekke, 41 Bakî.
- **Diğer kapılar:** OpenStreetMap'teki giriş noktaları ve numaraları (tabela kayıtları), 28.11.2026. Mekke'de 124 numaralı kapı alındı. Medine'de 16 kapı grubu alındı; kadınlar girişleri adlarından işaretlendi. Üretim betiği `scripts/gates_osm.ts`.
- **Alınmayanlar:** Mekke'nin kuzeyindeki 30–41 aralığı alınmadı. OSM'de Fetih Kapısı 30, Umre Kapısı 40 numaralı; Genel Kurum ise 45 ve 62 diyor. Tabela sahada doğrulanınca eklenecek.
- **Şehir dokusu:** Mescitlerin 1,3 km çevresindeki bina tabanları ve tünel olmayan yollar, OSM, 28.11.2026. Üretim betiği `scripts/osm_context.py`.

## Tahmin / örnek olanlar (değiştirilmeli)

- Yeşil Kubbe'nin yüksekliği (≈26 m, fotoğraflara göre), Medine'deki şemsiyelerin dizilişi, yüksekliği OSM'de olmayan otellerin yüksekliği.
- Mescit merkez koordinatları (`ANCHORS`) yaklaşıktır.

## Gerçek veriye geçiş

1. **Resmî kaynak:** İki Kutsal Mescid İşleri Genel Kurumu'nun akıllı haritası (950+ ilgi noktası, 650+ QR, canlı kapanma/rota). Veri paylaşımı veya lisans görüşmesi gerekir. Web: alharamain.gov.sa
2. **OpenStreetMap:** 3D bina parçaları ve girişler (ODbL) — kullanılıyor; güncelleme adımları `scripts/osm-3d.md`.
3. **Sütun kod tabelaları** (350 adet; renk + numara + harf): iç mekânda konum düzeltme için.
4. **3D model:** Google Photorealistic 3D Tiles (Mekke/Medine kapsamı ayrıca kontrol edilmeli) veya lisanslı modeller.
5. **Mescid-i Nebevî resmî 360° tur:** vr.qurancomplex.gov.sa/msq/ (Kral Fahd Mushaf-ı Şerif Basım Kompleksi). Uygulama içine gömmek için izin gerekir.

## Çalışma anında kullanılan servisler

| Servis | Amaç | Lisans / not |
|---|---|---|
| api.alquran.cloud | Kur'an metni + meal | Arapça metin Tanzil; meal hakları sahiplerine aittir |
| api.alquran.cloud (`quran-tajweed`) | Tecvidli renkli Kur'an | Tanzil metni, tecvid işaretlemesi alquran.cloud |
| cdn.islamic.network/quran/audio | Ayet ayet tilavet ve sesli meal (alquran.cloud) | Kayıt hakları kâri/yayıncılara aittir |
| cdn.jsdelivr.net/gh/spa5k/tafsir_api (yedek raw.githubusercontent.com) | Tefsir (30+ dil) | Depo MIT; tefsir metinlerinin hakları yayıncılarına aittir |
| cdn.jsdelivr.net/gh/fawazahmed0/hadith-api (yedek raw.githubusercontent.com) | Sahîh-i Buhârî; bölüm adları gömülü (`src/data/bukhari.ts`: Arapçası API'den, Türkçesi kendi çevirimiz) | Açık veri |
| photon.komoot.io | Şehir yerleri (otel, yemek, eczane, durak, taksi, hastane) ve en yakın cami — OSM etiketine göre ters arama; konum adı | © OpenStreetMap katkıcıları, ODbL — atıf zorunlu; adil kullanım, uygulama kendini `User-Agent` ile tanıtır |
| overpass-api.de, overpass.kumi.systems, overpass.private.coffee | En yakın cami için yedek (Photon yanıt vermezse) | ODbL; bazı ağlarda Overpass sunucularına hiç ulaşılamıyor — bu yüzden ilk tercih Photon |
| Suudi Arabistan acil numaraları (911 birleşik hat Mekke, Medine, Riyad, Doğu Bölgesi; 997, 998, 999, 993) | Acil durum ekranı (uygulamaya gömülü) | Kamuya açık bilgi; 28.12.2026'da kontrol edildi (Saudi Gazette'in NCSO haberleri, wego.com); her sürümde yeniden bakılmalı |
| 112 | Acil durum ekranı, Suudi Arabistan dışında (`services/country.ts`; ülke konumdan, konum yoksa telefonun saat diliminden bulunur) | Türkiye ve Avrupa Birliği'nde ortak acil numara (Avrupa Komisyonu); başka ülkelerde ekran yerel numarayı sormayı da söyler |
| T.C. Cidde Başkonsolosluğu (cidde-bk.mfa.gov.tr) | Acil durum: başkonsolosluk santrali, acil hattı, Mekke Din Hizmetleri Ataşeliği, Konsolosluk Çağrı Merkezi | Resmî site (jeddah-cg.mfa.gov.tr); 28.12.2026'da kontrol edildi |
| photon.komoot.io (amenity:hospital/clinic) | Acil durum: en yakın hastaneler; internet yokken uygulamaya gömülü liste (`services/hospitals.ts`: Harem çevresi, hac günlerinde Mina ve Arafat; OSM) | ODbL |
| tiles.openfreemap.org | Uygulama içi online harita (vektör karolar, liberty/dark stilleri) | Ücretsiz, anahtarsız; © OpenMapTiles © OpenStreetMap — haritanın köşesinde atıf |
| maplibre-gl 5.24.1 (uygulamaya gömülü: `assets/maplibre/maplibre-gl-5.24.1.html`, `tools/maplibre/build.mjs`; yedek unpkg.com / cdn.jsdelivr.net) | Harita çizim kütüphanesi (WebView içinde, web'de iframe) | BSD-3-Clause (lisans dosyanın başında); 0.24.0'dan beri CDN yalnız yedek |
| mapbox-gl-rtl-text 0.3.0 (aynı dosyaya gömülü) | Haritadaki Arapça adların bitişik ve doğru sırada yazılması | BSD-2-Clause ve ICU lisansı (`assets/maplibre/LICENSE-rtl-text.md`) |
| Natural Earth ülke sınırı (Suudi Arabistan, sadeleştirilmiş; `services/country.ts`) | Konumdan ülkeyi internetsiz bulma | Kamu malı |
| www.turkiye.gov.tr/diyanet-isleri-cuma-ve-bayram-hutbeleri | Cuma ve bayram hutbeleri (Hutbe ekranı, uygulama içi tarayıcı) | Diyanet İşleri Başkanlığı'nın resmî yayını, e-Devlet'te; metin uygulamaya kopyalanmaz, sayfa olduğu gibi açılır |
| Telefonun konuşma hizmeti (Android: Google uygulaması / Konuşma Hizmetleri; web: tarayıcının Web Speech API'si) | Canlı hutbe çevirisinde konuşmayı yazıya dökme (`expo-speech-recognition`, MIT) | Ses o hizmete gider (Google'ın koşulları); uygulama ses ve yazı saklamaz. Telefonda dil modeli varsa internetsiz |
| Google ML Kit Translate (`com.google.mlkit:translate`, `modules/mataf-translate`) | Canlı hutbe çevirisinde çeviri | Telefonda çalışır, metin dışarı gitmez; dil modeli ilk kullanımda Google'dan iner (~30 MB). ML Kit koşulları: developers.google.com/ml-kit/terms |
| routing.openstreetmap.de | Yaya ve araç rotası; 0.25.0'dan beri adımlarıyla (`steps=true`: uygulama içi navigasyonun talimatları) | FOSSGIS kullanım koşulları; yoğun kullanımda kendi OSRM sunucunuzu kurun |
| Çevrimdışı paket: tiles.openfreemap.org (planet TileJSON, vektör karolar z0–14, liberty/dark stilleri, yazı tipleri, simgeler) | Mekke/Medine haritası internetsiz | © OpenMapTiles © OpenStreetMap; karolar telefona bir kez indirilir (Mekke ~130, Medine ~80 karo) |
| Çevrimdışı paket: api.alquran.cloud/v1/quran/<baskı> | Kur'an metni ve seçili mealler internetsiz | Arapça metin Tanzil; meal hakları sahiplerine aittir |
| Çevrimdışı paket: cdn.islamic.network/quran/audio | Dua kütüphanesindeki Kur'an ayetlerinin sesleri | Kayıt hakları kâri/yayıncılara aittir |
| Kaza takibi | Hesap telefonda yapılır, veri gönderilmez | Bilgi notları: Diyanet İşleri Başkanlığı (kaza namazı ve oruç) |
| Ana ekran küçük uygulaması (expo-widgets, Android) | Vakitler telefonda hesaplanıp küçük uygulamaya yazılır | Ağ kullanmaz |
| Hac rehberi ve şeytan taşlama | Fıkhî bilgiler ve vakitler | Diyanet İşleri Başkanlığı, Hac İlmihali (Hanefî); Diyanet Fetva Kurulu (Akabe cemresi, izdiham); TDV İslâm Ansiklopedisi “Cemre”, “Vakfe”; Buhârî 1549, 1751; Tirmizî 3585 |
| Hac yerleri (`src/data/osm/hacSites.ts`) | Arafat ve Mina alanı, Harem sınırı, cemreler, mescitler, istasyonlar, hastaneler | © OpenStreetMap katkıcıları, ODbL 1.0 (26 Kasım 2026, `scripts/hac_sites.py`); Harem sınırı ilişkisinin kaynağı: Hadrân es-Sübeytî ve Suûd es-Sübeytî, A‘lâm ve hudûdü’l-Harem (2012). Sınırlar yaklaşıktır |
| Güneş ve ayın konumu, ay evresi | Resimli gökyüzü sahnesi, Vakitler ayrıntısı | suncalc 2 (V. Agafonkin, BSD-2), telefonda hesap |
| Haremeyn treni (`src/data/train.ts`) | İstasyon yerleri; yaklaşık süreler | © OpenStreetMap katkıcıları, ODbL (26 Kasım 2026); süreler Suudi Basın Ajansı haberleri (Mayıs 2026); bilet ve sefer: sar.hhr.sa |
| İstanbul raylı sistem (`src/data/istanbulRail.json`) | M1A–M11, T1–T6, Marmaray (B1), B2, füniküler hatları ve istasyonları; çevrimdışı tarif | © OpenStreetMap katkıcıları, ODbL (26 Kasım 2026; `scripts/ist_rail.py`). Sefer saati yok: süreler ortalama hız ve bekleme süresinden yaklaşık |
| İstanbul vapurları (aynı dosya) | Sık işleyen 7 hat: Eminönü–Kadıköy, Karaköy–Kadıköy, Beşiktaş–Kadıköy, Kabataş–Kadıköy, Beşiktaş–Üsküdar, Kabataş–Üsküdar, Karaköy–Eminönü–Üsküdar | © OpenStreetMap katkıcıları, ODbL (29 Aralık 2026; `scripts/ist_ferry.py`). Sefer saati yok: ~9 deniz mili ve 8–15 dk ortalama bekleme varsayılır; fırtınada, siste ve gece çalışmayabilir (ekranda yazar, yanında vapursuz yol da gösterilir) |
| Mekke otobüsleri (`src/data/makkahBus.json`) | Makkah Bus (حافلات مكة) 12 hat (1–12, 7A), 392 durak, Arapça ve İngilizce adlar; çevrimdışı tarif | © OpenStreetMap katkıcıları, ODbL (26 Kasım 2026; `scripts/makkah_bus.py`). Sefer saati yok: durakta bekleme 5–7 dk (Saudipedia), ortalama 20 km/sa varsayılır. Canlı varış saatleri Makkah Bus uygulamasında |
| Otobüs ve diğer şehirlerin toplu taşıması | Ulaşım → Toplu taşıma | Transitous (MOTIS, açık GTFS); koşul: açık kaynak (MIT) ve ticari olmayan kullanım, User-Agent'ta depo adresi, kaynak listesine bağlantı. Türkiye: İETT otobüsleri, Ankara, İzmir, Konya ve başka şehirler, TCDD; Suudi Arabistan için veri yok (Mekke ve Medine çevresinde istek gönderilmez) |
| Hac günlerinin tarihi | Ümmü’l-Kurâ takvimi (cihazda, Intl) | Suudi Arabistan’ın ilanıyla bir gün kayabilir |
| Supabase (isteğe bağlı) | Canlı kapı bildirimleri ve aile/grup konumu | Kendi projeniz (`docs/SUPABASE.md`); konum geçmişi tutulmaz |

## Tavaf asistanı ve dualar

- Kâbe ölçüleri: 12,86 × 11,03 × 13,1 m. Uzun eksen pusulada ~151° (Kanopus doğuşu / yaz gündönümü hizası); köşe yönleri buna göre hesaplanır. Kapı, Hatîm ve Makam-ı İbrâhîm konumları yaklaşıktır.
- Fıkıh: Diyanet İşleri Başkanlığı Hac İlmihali (istilam, Rükn-i Yemânî, remel/ıztıba, tavaf namazı). Başlangıçtaki yeşil ışıklar: Suudi Hac ve Umre Bakanlığı (haj.gov.sa).
- Tavaf hadisleri sunnah.com ile karşılaştırıldı: Buhârî 1604 (remel), 1609 (iki Yemânî rükün), 1613 (tekbir), 1637 (Zemzem); Ebû Dâvûd 1892 (iki rükün arası dua); Müslim 1218 (Makam, iki rekât, sa'y).
- Dua kütüphanesindeki hadis numaraları sunnah.com numaralandırmasıdır. Yayından önce bir ilahiyatçıya kontrol ettirin.
- Günün hadisi (0.30.0, `src/data/hadiths.ts`): Buhârî'den 31, Müslim'den 9 kısa hadis. Arapça metin npm `hadith` 1.3.0 paketinden (MIT, sunnah.com numaraları) aynen; `sahih-al-bukhari` ve `sahih-muslim` paketleriyle karşılaştırıldı, 39'u harfi harfine aynı (Buhârî 12'de yalnız sorunun başı farklı). Uzun hadislerin yalnız ilgili cümlesi alındı. Türkçe ve İngilizce anlamlar bu Arapçadan kendi çevirimiz.
- Yolculukta namaz, cenaze namazı, kerahat vakitleri (0.30.0, `src/data/travelPrayer.ts`, `src/services/kerahat.ts`): Diyanet Din İşleri Yüksek Kurulu fetvaları ve TDV İslâm Ansiklopedisi (“Vakit”, “Rek‘at”, “Vitir”, “Cenaze”, “Sefer”); bağlantılar kayıtlarda ve ekranın altında. Fetvada güneş doğduktan sonra ve batmadan önce 40–50 dakika yazar, uygulama 45 alır; öğleden önce 10 dakika. Cenaze duası İbn Mâce, 1498 (Arapçası npm `hadith` paketinden aynen). Geç kalanın imamı beklemesi ve ölünün cinsiyeti bilinmeyince niyet ikincil kaynaktan (islamveihsan.com, sorularlaislamiyet.com). **Kaynağı bulunamayan, uygulamaya yazılmayan:** tavaf namazı kerahate denk gelince sa'yin tavaf namazından önce yapılıp yapılamayacağı; hocaya sorulacak.
- Mekke ve Medine rehberleri (0.30.0, `src/data/cityGuides.ts`): yeniden umre, Harem sınırının içinde ihrama girmek, bayram günlerinde umre, Ten'îm, Cidde ve Tâif'ten dönüş Diyanet Din İşleri Yüksek Kurulu'nun cevaplarından (bağlantılar kayıtta ve ekranın altında); Medine'den dönüşte Zülhuleyfe, TDV İslâm Ansiklopedisi “Zülhuleyfe” ve Diyanet'in umre yolcusu rehberinden; Ten'îm ile Ci'râne'nin fazilet sırası TDV “Ten‘îm”, “Ci‘râne” ve “Hil”den. Saçı zaten kazınmış olanın tıraş aletini başında gezdirmesi için Diyanet'te karşılık bulunamadı; ikincil kaynaktan (sorularlaislamiyet.com), hocaya sorulacak. Ziyaret yerleri: Diyanet'in hac ve umre eğitim sayfası (https://hacumreegitim.hac.gov.tr/ziyaret-yerleri) ve TDV (“Cennetü'l-Muallâ”, “Mescid-i Cin”, “Sevr Mağarası”, “Hira”, “Hudeybiye Antlaşması”, “Mesâcid-i Seb‘a”, “Namazgâh”, “İmam”). Koordinatlar OpenStreetMap'ten, 29.12.2026 (ODbL).
- Ravza'da randevusuz izin (0.30.0, `ravza.tsx`): Nusuk'taki “Instant Track” (المسار الفوري), Suudi basınının haberlerinden (el-Vatan, Ukaz, Gulf News, Saudi Gazette); Nusuk'un kendi belgesi görülmedi.
- Cihaz sesi (metin okuma) bir hafız tilaveti değildir; ayetler her zaman kâri kaydıyla çalınır, bağlantı yoksa cihaz sesine düşer.

## Uygulamaya gömülü yazı tipleri

Başlıklar (0.29.0; `tools/pen/fonts.py` ile yalnız gereken harflere küçültüldü, değiştirilmiş sürüm oldukları belli olsun diye adları değişti; dinî metinde kullanılmaz):

| Yazı tipi | Paket | Lisans |
|---|---|---|
| MatafKalem: Charm Bold (© Cadson Demak); Türkçe ve İngilizce başlıklar, kısa çizgisi daraltıldı | `assets/fonts/MatafKalem.ttf` (+ `MatafKalem-OFL.txt`) | SIL Open Font License 1.1 |
| MatafRika: Aref Ruqaa Bold (© Aref Ruqaa Project Authors); Arapça başlıklar, Latin harfleri çıkarıldı (ğ, İ, ş'si yok) | `assets/fonts/MatafRika.ttf` (+ `MatafRika-OFL.txt`) | SIL Open Font License 1.1 |

Web sürümü üç gömülü yazının sıkıştırılmış hâlini (`.woff2`, `tools/fonts/web.py`) kullanır; yazı aynıdır.

Kur'an metni:

| Yazı tipi | Paket | Lisans |
|---|---|---|
| MATAF Madina: DigitalKhatt New Madina'nın değiştirilmiş sürümü (© Amine Anane, Tarteel Inc.; github.com/DigitalKhatt/madinafont) | `assets/fonts/MatafMadina.ttf` (+ `MatafMadina-OFL.txt`) | SIL Open Font License 1.1 |
| Amiri Quran (Khaled Hosny) | `@expo-google-fonts/amiri-quran` | SIL Open Font License 1.1 |
| Scheherazade New (SIL International) | `@expo-google-fonts/scheherazade-new` | SIL Open Font License 1.1 |
| Noto Naskh Arabic (Google) | `@expo-google-fonts/noto-naskh-arabic` | SIL Open Font License 1.1 |
| Lateef (SIL International) | `@expo-google-fonts/lateef` | SIL Open Font License 1.1 |

Seçim ölçütü: Uthmani metnin bütün Kur'an işaretlerini (U+06D6–U+06ED, ﴿﴾, ۩) çizmesi; fontTools ile ölçüldü. Reem Kufi, Aref Ruqaa ve Noto Nastaliq Urdu 19–23 işaret eksik olduğu için alınmadı. OFL yazı tiplerinin yazılımla dağıtılmasına izin verir; paket yazıları değiştirilmeden kullanılır. MATAF Madina (0.22.0, varsayılan): Medine mushafı hattı; değişken CFF2 dosyası Android'de güvenli olsun diye varsayılan örneğiyle sabit TrueType'a çevrildi, kelime arası 0,10 em'den 0,26 em'e açıldı (sade dizgide kelimeler yapışıyordu), ad değişti; üretim `tools/fonts/digitalkhatt_ttf.py`, lisans dosyası yanında. Kur'an metninde kullanılan işaretlerden yalnız U+06EA ve U+06EB (Kur'an'da birer yer) yok; telefon onları yedek yazıyla çizer. Diyanet'in mushaf yazısı ve King Fahd (KFGQPC) yazıları serbest lisanslı değil (yazılı izin gerekir); kullanılmadı.

## Mushaf sayfa numaraları

Medine Mushafı (Hafs) düzeni, 604 sayfa: her sayfanın ilk âyeti `src/data/quranPages.ts`'te. Kaynak: [quran-meta](https://github.com/quran-center/quran-meta) 7.0.0 (MIT, Huseyn Guliyev). Paketin kodu çalıştırılmadan dosyasından okundu; bilinen sayfalarla denetlendi (Bakara 1 = s. 2, Bakara 142 = s. 22, Kehf 45 = s. 298, Nebe 1 = s. 582, İhlâs 1 = s. 604). Türkiye baskılarının (ör. Hafız Osman hattı) sayfa düzeni bundan farklı olabilir.

Nüzul sırası (0.25.0, `src/data/nuzul.ts`): Kahire 1924 mushafının geleneksel sırası, aynı quran-meta 7.0.0 üzerinden (Tanzil ile aynı); ilk 86 sûre Mekkî, son 28 Medenî. Birkaç sûrenin Mekkî/Medenî oluşu tartışmalıdır (ekranda yazılı). Dönemler ve "İlk vahiy" kartı proje sahibinin video belgesinden; olay kaynağı Buhârî, Bed'ü'l-vahy 3–4 ve Müslim, Îmân 252 (160). Henüz bir ilahiyatçı kontrolünden geçmedi.

## İslam eserleri (ana sayfa çizimi 0.29.0 ve 0.30.0, fotoğrafı 0.26.0)

34 yapı, 50 fotoğraf (`src/data/landmarks.ts`). Ana sayfanın üstünde yakındaki yapının fotoğrafı (60 km içinde; yoksa en yakın altı yapıdan biri, her gün değişir; güneş batınca gece fotoğrafı olanlardan biri), dokununca hikâyesi (`/yapi/[id]`), liste `/yapilar`.

- **Çizimler:** 34 yapının hepsi (0.30.0) kendi betiğimizle üretildi (`tools/pen/draw.py`: kenar çizgisi ve suluboya süzgeçleri, yapay zeka yok; `assets/cizim/`, her yapı için gündüz `-d`, gece `-n` ve kalemin çektiği çizgiler `-cizgi`; 102 WebP, 5 MB). Çizim uyarlamadır: kaynak fotoğrafın lisansıyla (CC BY-SA olanlar aynı lisansla) paylaşılır; ana sayfada "Çizim · fotoğraf: çeken · lisans" yazar, kaynağın sayfası ve lisans bağlantısı yapı ekranındadır.
- **Çizimlerin kaynağı** (`src/data/landmarkDrawings.ts`, `DRAWN_FROM`): 10 yapıda uygulamadaki gündüz fotoğrafı, 23 yapıda başka bir serbest fotoğraf (16 Wikimedia Commons, 7 Flickr; CC BY 2.0/3.0, CC BY-SA 2.0/3.0/4.0). Bu 23 dosya Commons'tan otomatik indirilemediği için (429, robot kuralı) iki açık fotoğraf veri kümesinden alındı: Google Landmarks v2 (Commons fotoğrafları, her birinin çekeni ve lisansıyla) ve Open Images (Flickr, CC BY 2.0). Edirne Selimiye Camii'nin uygun fotoğrafı bu kümelerde yok: çizimi, yayımlanmış ölçülerinden kurduğumuz 3B modelden yapıldı (`tools/pen/selimiye.html`, `model.mjs`; fotoğraf kullanılmadı, atıf gerekmez, altında "Çizim · MATAF, yapının ölçülerinden" yazar). Ölçüler: kubbe çapı 31,25–31,30 m ve sekiz paye ([TDV İslâm Ansiklopedisi](https://islamansiklopedisi.org.tr/selimiye-camii-ve-kulliyesi--edirne)), kubbe yüksekliği 43,28 m, üçer şerefeli dört minare 70,89 m ve 3,80 m çap ([Edirne Vergi Dairesi Başkanlığı kültür yayını](https://edirnevdb.gib.gov.tr/kultur/pdf/selimiye.pdf)); kubbenin yüksekliğini bazı kaynaklar 42,25–42,5 m verir. Pencere dizileri ve bahçe yaklaşıktır.
- **Fotoğraflar:** Wikimedia Commons. Her kayıtta dosya adı, çeken, lisans ve lisans bağlantısı yazılı; ana sayfada ve yapı ekranında atıf görünür ("Foto: çeken · lisans"), yapı ekranında lisansa ve Commons sayfasına bağlantı var. Lisanslar: CC BY 2.0/4.0, CC BY-SA 2.0/2.5/3.0/4.0, CC0, kamu malı, Free Art License. GFDL'li fotoğraf alınmadı (tam lisans metnini dağıtmayı ister); test bunu denetler.
- **Adresler:** upload.wikimedia.org'daki 960 px kopyalar (listede 250 px). Commons'un standart genişlikleri dışındaki boylar (ör. 330 px) ve thumb.wikimedia.org istenmez; ilk kez üretilen kopya 429 dönebilir, uygulama o sırada gökyüzü çizimini gösterir. Her istek uygulamanın User-Agent'ını taşır (telefonda).
- **Uygulamaya gömülü:** Mekke ve Medine'deki 7 fotoğraf (`assets/landmarks/`, 960 px JPEG, ~1,2 MB; `src/data/landmarkAssets.ts`): Mescid-i Haram (gündüz, gece; gece fotoğrafının üst ve alt koyu şeritleri kırpıldı), Nur Dağı, Mescid-i Nebevî (gündüz, gece), Kuba, Kıbleteyn. Diğerleri bir kez indirilince cihazda saklanır (expo-image disk önbelleği).
- **Bilgiler:** konum, yapım yılı, mimar Wikidata'dan (CC0; öğe kimliği kayıtta). Wikidata'daki şu yanlışlar alınmadı: Gazi Hüsrev Bey Camii'nin mimarı (Sinan değil, tartışmalı), Kuba'nın mimarı (El-Vakîl yalnız 1986 yenilemesi), Mevlânâ'nın yılı (1926 müze kuruluşu; türbe 1274), Köln'ün mimarı (Paul Böhm). Hikâyeler genel kaynaklardan kısa yazıldı; âyet numaraları (Âl-i İmrân 96, Bakara 127 ve 144, Tevbe 108, İsrâ 1) ve hadisler (Buhârî 1189, 1195; Tirmizî 324, sunnah.com numaraları) metnin içinde. Hoca kontrolünden geçmedi (ekranda not var).
- **Yeni yapı eklemek:** Commons'ta serbest lisanslı (GFDL'siz), en az 960 px genişlikte, yapıyı dışarıdan gösteren bir fotoğraf seç; imageinfo'dan `Artist`, `LicenseShortName`, `LicenseUrl` al; 960 px kopyanın açıldığını dene; `landmarks.ts`'e üç dilde ad, şehir ve hikâye ile ekle; `npm run check`.

