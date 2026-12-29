# MATAF — Claude Code çalışma rehberi

Projenin kararları ve çalışma kuralları burada; bir karar değişince bu dosyayı güncelle. Kullanıcıya dönük değişiklik günlüğü README.md'nin başında.

## Amaç ve kullanıcı
- MATAF: Mescid-i Haram ve Mescid-i Nebevî'de yol bulma, hac ve umre rehberi, günlük ibadet yardımcısı (namaz vakti, ezan bildirimi, kıble, Kur'an, dua, zikir). Android uygulaması (APK) ve iPhone için web sürümü.
- Hedef kullanıcı: Türkiye'den hac ve umreye giden, çoğu teknolojiye uzak, yaşlı olabilen ziyaretçi; kalabalıkta ve zayıf internetle. İkincil: Türkiye'de ve dünyada günlük kullanıcı (vakit, kıble, en yakın cami, toplu taşıma).
- Diller: Türkçe (ana), İngilizce, Arapça (sağdan sola). Fıkıh: Hanefî, Diyanet kaynaklı.
- Ürün ilkesi: sade, büyük yazı, tek dokunuş; internetsiz ve sunucusuz da çalışır (Supabase isteğe bağlı). Bağlılık özelliklerinde suçlama, yarış ve sıralama yok; veri telefonda.
- Proje sahibiyle çalışma: Türkçe ve kısa yaz. Sahibi "onay beklemeden eksikleri tamamla, uygulamayı sade ve kullanıcı dostu yap" dedi: küçük, geri alınabilir işleri sormadan yap, bitince kısaca özetle.
- Lisans: MIT (Transitous koşulu). Veriler kendi lisansında (OpenStreetMap: ODbL, atıf zorunlu).

## Teknoloji yığını
- Expo SDK 58, React Native 0.88, React 19.3, TypeScript 6.0; Expo Router (`typedRoutes`), React Compiler açık (`app.json` → `experiments`).
- CNG: `android/` ve `ios/` depoda yok; yerel ayar `app.json`, `app.config.js`, `plugins/` ile. Paket eklerken `npx expo install`. Expo API'leri her SDK'da değişir: yazmadan önce SDK 58 belgesine bak (https://docs.expo.dev/versions/v58.0.0/, düzeltmeler için https://docs.expo.dev/llms.txt).
- Başlıca kütüphaneler:
  - Namaz vakti `adhan`; güneş ve ay `suncalc`.
  - Çizim `react-native-svg` (3D Harem sahnesi, gökyüzü, simgeler); animasyon RN `Animated` (yerel sürücü) ve `react-native-reanimated`.
  - Harita: `react-native-webview` içinde MapLibre GL JS 5.24.1 (uygulamaya gömülü: `assets/maplibre`, `tools/maplibre/build.mjs`, `services/mapLib`; yedek unpkg/jsdelivr) + OpenFreeMap karoları; web'de aynı sayfa iframe'de (`OnlineMap.web.tsx`); açılmazsa `PlainMap` (kaydırılır, iki parmakla ve +/− ile yakınlaşır). `react-native-maps` yalnız `GOOGLE_MAPS_API_KEY` verilirse.
  - `expo-notifications` (ezan), `expo-task-manager` (bildirimdeki "Kıldım" arka planda), `expo-audio` ve `expo-speech` (ses), `expo-location`.
  - Yerel modüller (Kotlin, yalnız Android): `modules/mataf-translate` (canlı hutbe çevirisi: Google ML Kit Translate, telefonda; konuşma tanıma `expo-speech-recognition`) ve `modules/mataf-adhan` (kullanıcının ezan kaydı bildirim sesi).
  - Ana ekran kutuları: `expo-widgets` + `@expo/ui` (Android Glance), `patch-package` yamasıyla.
  - Kayıt `@react-native-async-storage/async-storage`; sunucu `@supabase/supabase-js`.
- Dış servisler: Photon (adres ve yer arama), OSRM (yürüme ve araç rotası), Transitous/MOTIS (toplu taşıma), api.alquran.cloud ve cdn.islamic.network (Kur'an metni ve sesi), OpenFreeMap (karo), Overpass (yalnız yedek), Supabase.
- Ortam değişkenleri (`.env.example`): `EXPO_PUBLIC_SUPABASE_URL`, `EXPO_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `EXPO_PUBLIC_TRANSITOUS_CONTACT`, `EXPO_PUBLIC_TRANSITOUS_WEB` (web'de Transitous), `GOOGLE_MAPS_API_KEY`, `WEB_BASE_URL` (Pages alt klasörü `/Mataf`). İş akışları bunları GitHub secrets'tan okur (`SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `GOOGLE_MAPS_API_KEY`; henüz girilmedi).
- Yazı tipi: başlıklar kalem hattında (0.29.0: Charm, Arapçada Aref Ruqaa; OFL, `assets/fonts/MatafKalem.ttf`, `MatafRika.ttf`), uzun metin ve sayılar sistem yazı tipinde. Kur'an metni için seçilebilir hatlar (varsayılan Medine Mushafı, `assets/fonts/MatafMadina.ttf`, OFL; ayrıca Amiri Quran, Scheherazade New, Noto Naskh Arabic, Lateef); lisans ve ekleme kuralı `dini-icerik` skillinde. Diyanet'in mushaf hattı ve KFGQPC yazıları serbest lisanslı değil, izinsiz kullanılmaz.

## Komutlar
- `npm install`: postinstall `patches/expo-widgets+58.0.29.patch`'i uygular.
- Her değişiklikten sonra üçü de temiz olmalı: `npm run typecheck`, `npm run lint`, `npm run check` (497 test, her satır `OK`). CI typecheck ve check çalıştırır.
- `npx expo start`: Expo Go'da kutular, özel ezan sesleri ve tam zamanlı alarm yok; yerel davranışı APK ya da duman testinde gör.
- Web görüntüsü: `web-goruntu` skilli (`npx expo export -p web`, `tools/web-shots/shoot.py` + spec).
- Emülatör duman testi (~35 dk), yayındaki sürümün üstüne güncelleme denemesi ve yayındaki APK'nın açılış denemesi: `duman-testi` skilli. Tek komut, arka planda: `python3 -I .claude/skills/duman-testi/scripts/smoke_check.py --start main` (başlatır, bekler, ölçütleri denetler, görüntüleri birleştirir).
- Supabase şeması: `tools/supabase-test/` (yerel Postgres 16'da şema iki kez, sonra yetki denemeleri; `docs/SUPABASE.md`).
- OSM verisi: `gh workflow run osm-fetch.yml -R sozerahmethayri-ops/Mataf --ref main -f query='…'`. Sonuç "osm-data" sürümünde `out.json`; `scripts/*.py` uygulama verisine çevirir. Sorgular `scripts/osm-3d.md`'de.

## Proje skilleri (`.claude/skills/`)
İlgili işe başlamadan önce skilli yükle; ayrıntılı adımlar ve kurallar orada.
- `surum-cikar`: kullanıcıya görünen değişiklik bitince; sürüm numarası (`bump_version.py`), README, commit, gönderim, iş akışları, `version.json`.
- `duman-testi`: yerel davranış (kutu, bildirim, alarm, yama, izin, derin bağlantı, yazı tipi) değişince; bitti ölçütleri orada.
- `kutu-gelistir`: `src/widgets/`, kutu verisi (`widgetProps`, `widgetSync`) ya da expo-widgets yaması.
- `metin-ekle`: kullanıcıya görünen her metin (tr/en/ar, Türkçe yazım, sağdan sola).
- `web-goruntu`: arayüz değişikliğini görmek; Arapça, tema ve palet denetimi.
- `dini-icerik`: âyet, meal, dua, hadis, rehber adımı, vakit ve takvim hesabı, Kur'an hattı.
- `arayuz-tasarim`: yeni ekran, renk, tema, palet, yazı boyu, düzen, ana sayfa, harita ya da kutu görünümü.
- Expo eklentisi de açık (`expo:*`): SDK yükseltmesinde `expo-upgrade`, `@expo/ui` için `expo-ui`, yerel modül için `expo-module`. Sürüme özel Expo belgesi Expo bağlayıcısıyla aranır (`search_documentation`).

## Kod haritası
| Yer | İçerik |
|---|---|
| `src/app/` | Rotalar. `(tabs)/`: `s1`, `s2` (yuva), `index` (Ana sayfa), `s4` (yuva), `menu`; yuvalarda Ayarlar'da seçilen bölüm (`screens/TabSlot`, `services/tabs`). Diğerleri yığın ekranı; dosya adı yoldur (`harita`, `kuran`, `ulasim` her zaman kendi bölümü; `rota` uygulama içi navigasyon, `yapi/[id]` ve `yapilar` İslam eserleri, `nuzul`, `hac-umre`, `vakitler`, `mushaf`, `umre`, `hac`, `tavaf`, …) |
| `src/screens/` | Birden çok rotanın paylaştığı ekran gövdeleri: `HomePrayer`, `PrayerTimes`, `MapScreen` (+ `NearbyMap`: "Konumum" görünümü), `Transport`, `Kible`, `HacUmre`, `TabSlot`, `Tawaf`, `Zikir`, `Menu`, `QuranList`, `HadithScreen` |
| `src/components/` | `ink.tsx` (kalem çizimi parçaları: kâğıt, mürekkep kutu, seçim lekesi, cetvel), `ui.tsx` (Screen, Header, Card, Btn, Chip, Segmented, ListRow, SelectRow, ToggleRow, StatusPill, `a11y`, `T` yazı stilleri), `Icon.tsx`, haritalar (`OnlineMap` + `onlineMapHtml.ts`, `PlainMap`, `TransportMap`, `CityMap`, `MosqueMap`), `MapControls` (bütün haritaların düğmeleri), `HaramScene`, `HomeHero` (ana sayfanın üstü: eser çizimi, fotoğraf ya da gökyüzü) + `PenDraw` (kalemle açılma), `SkyScene` + `sceneArt`, `Sheet` (alttan pencere), `NeedLocation`, `DuaBlock`, `CounterParts` ve `GuideParts` (sayaç ve rehber parçaları), `DailyCard` (günün duası ya da hadisi), `DialogHost` (onay ve bilgi penceresi), `WidgetPinRow`, `AdhanHost` |
| `src/services/` | Mantık ve bağlamlar; React'sız olanlar testli: `prayer`, `adhanPlan`, `adhanNotify`, `ownAdhan` (kendi ezan kaydı), `prayerFeed` (iPhone için vakit takvimi), `prayedTask`, `location`, `steady` + `useSteadyCount` (ekran kapalıyken sayım), `transport`, `navigation` (uygulama içi yol tarifi), `landmarks` (ana sayfadaki İslam eseri), `ink` (mürekkep çizgisi üretimi), `headFont`, `railRouter`, `transitText`, `routing`, `tabs`, `mapLib`, `reports`, `tawaf`, `say`, `hac`, `kaza`, `voice` (dua ve rehber sesi) + `guideVoice`, `useRecitation` + `recite` (Kur'an dinleme), `soundPlayer`, `oneSound`, `offline` + `offlineJob`, `country` (acil numaraları), `placeSearch`, `askLocation`, `dialog`, `storageCore` (dolu depoda kişisel kayıt önce), `widgetProps`, `widgetSync`, `update`, `errorLog`, `ThemeContext`, … |
| `src/scene/` | Kendi 3D motorumuz: eğik izdüşüm (`oblique.ts`), Mekke ve Medine sahneleri, Kâbe modeli, tavaf sahnesi |
| `src/data/` | Gömülü veri: kapılar, dualar, umre ve hac adımları, tren, erişim, `osm/` (3D binalar, hac yerleri, hizmet noktaları), günün hadisleri (`hadiths`), çizimlerin kaynağı (`landmarkDrawings`), kaynak adları (`refs`), sûre ve Buhârî bölüm adları, `istanbulRail.json`, `makkahBus.json` |
| `src/widgets/` | Ana ekran kutuları ve kalıcı vakit bildirimi (`PrayerNotification`; her biri `'widget'` yönergeli, ayrı JS ortamı) |
| `src/i18n/` | `strings.ts` (ortak metinler, `t('…')`), `format.ts` (sayı, uzaklık, süre, tarih), `reading.ts` (okunuşun İngilizce yazımı), dil seçimi ve RTL |
| `src/constants/theme.ts` | Renkler, paletler, yazı ölçeği, aralıklar |
| `scripts/` | `check-logic.ts` (testler), `smoke.sh`, `guncelleme.sh`, `yayindaki.sh` (emülatör), OSM dönüştürücüleri (`ist_rail.py`, `ist_ferry.py`, `makkah_bus.py`, `hac_sites.py`, `services_osm.py`, `osm3d_encode.py`), `make-sounds.py` |
| `modules/` | Yerel Expo modülleri (web'de ve Expo Go'da `null`): `mataf-translate` (ML Kit çeviri; `isReady`, `prepare`, `translate`), `mataf-adhan` (`createChannel`: ses dosyasıyla bildirim kanalı) |
| `tools/` | `web-shots/` (web ekran görüntüsü; `crawl.mjs` bütün ekranları hata, taşma, dil ve kontrast için tarar, `press.mjs` her düğmeye basıp hata arar, `webkit.mjs` iPhone'un motorunda tarar, `android.mjs` yalnız Android'de görünen parçaları açar), `web-offline/` (web sürümünü yayına hazırlar: açılış sayfası, internetsiz açılma `public/sw.js`), `maplibre/` (gömülü harita sayfası), `icon/` (simge: three.js ile işlenmiş Kâbe), `pen/` (fotoğraftan çizim, kâğıt dokusu, başlık yazıları, açılış resmi), `fonts/` (Kur'an hattı, web için WOFF2), `supabase-test/` (RLS kurallarını yerel Postgres'te deneme) |
| `supabase/schema.sql`, `docs/` | Veritabanı şeması; `MIMARI.md` (katmanlar, kapı durumu kuralları), `SUPABASE.md` (kurulum), `VERI-KAYNAKLARI.md` (her verinin kaynağı ve lisansı), `OZELLIKLER.md` (özellik envanteri ve dosya yerleri) |
| `.github/workflows/` | `android-apk`, `ci`, `web-pages` (main'e her gönderimde; web ayda bir de kendiliğinden, vakit takvimi yenilensin); `android-smoke`, `osm-fetch` (elle); `supabase-keepalive` (3 günde bir) |

Platforma özel dosyalar: `X.web.tsx`, `X.android.ts`, `X.types.ts`. Giriş `index.ts`: önce `expo-router/entry`, sonra uygulama kapalıyken de tanımlı olması gereken arka plan görevi (`services/prayedTask`).

## Kodlama kuralları
- **Metin:** Kullanıcıya görünen her yazının `tr`, `en`, `ar` karşılığı olur: ekrana özel `const L = { anahtar: { tr, en, ar } }` + `pick(L.anahtar, lg)`, ortak olanlar `src/i18n/strings.ts` + `t('…')` (üç sözlük aynı anahtar ve `{değişken}`leri taşır, test var). Arapçada düzen sağdan sola döner. Ayrıntı: `metin-ekle` skilli.
- **Türkçe yazım:** Kısa, gündelik dil; eki cins isim taşır, özel ad yalın kalır ("Yenikapı istasyonunda inin", "{p} vaktine kalan"); sayı birimiyle ("≈ 27 dk").
- **Tema:** Renkleri `C` nesnesinden çizim anında oku (tema değişince `applyTheme` aynı nesneyi günceller, ekranlar yeniden kurulur); modül düzeyinde renkten türeyen stil varsa `onThemeChange` ile yenile. Yazı boyutu `fs(n)`, Arapça `fsAr(n)`, ortak stiller `T`. Ayrıntı: `arayuz-tasarim` skilli.
- **Kayıt:** `usePersisted(anahtar, başlangıç)` ya da `saveItem` (`services/storage`). Var olan anahtar adları kalıcıdır (`theme:prefs`, `adhan:prefs`, `mataf.city`, `mataf.lang`, `mataf.hotel.<şehir>`, `prayer:log`, `prayer:logHidden`, `quran:plan`, `zikir:goal`, `home:daily`, `trip:checklist`, `widget:logCtx` …); adı değişirse kullanıcının kaydı kaybolur.
- **React Compiler (lint):** Çizimde `ref.current` okunmaz. Effect içinde `setState` yerine türetilmiş değer ya da `setTimeout(…, 0)`. `Animated.Value` için `useState(() => new Animated.Value(0))`.
- **Kutular (`src/widgets/`):** Ayrı Hermes ortamında çalışır: dosya dışındaki değerlere erişmez, `?.`, `??`, yayma ve `for…of` yok; Glance satırda en çok 10 çocuk çizer, sığmayanı sıkıştırır. Kod yazmadan önce `kutu-gelistir` skilli; görünümü duman testinin görüntüsünde gör.
- **expo-widgets yaması** (`patches/expo-widgets+58.0.29.patch`): sabitleme, dokununca açma, 30 dk yenileme, vakit alarmları (`scheduleWidgetTicks`), canlı geri sayım (`countdownTo` → Chronometer), `env.width/height`, kalıcı bildirime ayrı grup (0.25.2), yeniden başlatınca geri gelme (`WidgetsBootReceiver`, 0.28.0). Yeniden üretme: `node_modules`'te düzenle, `npx patch-package expo-widgets` (`kutu-gelistir`).
- **Arka plan görevi:** `TaskManager.defineTask` giriş dosyasından (`index.ts`) yüklenen modülde, modül düzeyinde çağrılır. Ekran ya da `_layout` içinde tanımlanan görev uygulama kapalıyken bulunmaz; expo-task-manager bulamadığı görevin kaydını siler. Görev sonucu beklenir (kutu yazımı dahil); yoksa görünmeden açılan JS iş bitmeden kapanır.
- **Ses:** Yeni ses kaynağı başlarken `takeSound` çağırır (aynı anda tek ses). Kur'an dinleme `useRecitation`, dua ve yönlendirme `voice.ts` ile; ekrana doğrudan `expo-audio` ya da `expo-speech` koyma (nedenleri mimari karar 20).
- **SVG yazısı:** `SvgText`'e tek dize ver (`` {`≈${x}`} ``): Android'de her çocuk ayrı ortalanır, üst üste biner.
- **Simgeler:** `Icon.tsx`'teki yol tablosu; olmayan adı tür denetimi yakalar, yeni simgeyi tabloya ekle.
- **Onay ve uyarı:** `services/dialog.ts` (`confirm`, `inform`), kökteki `DialogHost` açar. RN `Alert` web'de (iPhone) hiçbir şey yapmaz, Android'de sistemin gri kutusuyla açılır.
- **Ağ:** Her istek uygulamayı tanıtan User-Agent taşır. Yer ve cami araması Photon'la (Overpass yalnız yedek). Transitous koşulları: açık kaynak, ticari değil, iletişimli User-Agent, ekranda `transitous.org/sources` bağlantısı; günde ~720 `/plan` isteği aşılırsa onlarla konuşulur. Mekke ve Medine'nin 90 km çevresinde Transitous'a istek gitmez (Suudi Arabistan verisi yok).
- **Test:** Mantığı React'sız `src/services/*.ts` dosyasına koy, `scripts/check-logic.ts`'e `ok(koşul, 'açıklama')` ekle.
- **Dinî içerik:** Hanefî, Diyanet kaynaklı; her adım ve duanın yanında kaynağı yazar; rehber ekranlarında "henüz bir ilahiyatçı kontrolünden geçmedi" notu durur; âyet, hadis ve dua metni yalnız kaynağa ya da hocanın düzeltmesine göre değişir. Âyet metinleri API'den gelir (gömülü değil); hadis duaları `src/data/duas.ts`'te. Ayrıntı: `dini-icerik` skilli.
- Yorumlar Türkçe, tanımlayıcılar İngilizce.

## Sürüm çıkarma
`main`'e her gönderim APK'yı ve web'i yeniden yayınlar; kullanıcıya görünen her değişiklik sürüm alır (yalnız belge, test ya da araç değişikliği almaz; commit `belgeler:`/`araçlar:` ile başlar). Adımlar `surum-cikar` skillinde: üç denetim; `python3 -I .claude/skills/surum-cikar/scripts/bump_version.py X.Y.Z` (package.json, package-lock.json, app.json version ve versionCode +1, README "Durum", CLAUDE.md sürüm satırları); README günlüğüne madde; Türkçe commit, ilk satır `X.Y.Z: kısa özet`, altında madde madde ne ve neden; `main`'e gönder; CI, APK ve web yeşil, `version.json` yeni sürüm (uygulama 6 saatte bir bakar, "İndir" şeridi çıkarır); yerel davranış değiştiyse `duman-testi` (bitti ölçütleri orada).

## Tasarım kuralları
Ayrıntı (renk tablosu, paletler, yazı ölçeği, aralıklar, hazır parçalar, ana sayfa, harita, kutular): `arayuz-tasarim` skilli. Özü:
- El yazması defter görünümü (0.29.0): parşömen kâğıt, mürekkep kutular, fosforlu seçim, kalem hattıyla başlık. Kutu ve düğme `InkView`/`InkPressable` ile; ekranın kök kabına zemin rengi verilmez.
- Kullanıcının seçtiği vurgu paleti (Kiremit varsayılan, Zümrüt, Gece mavisi, Altın, Gül) ekranın her yerinde. Renk `C`'den okunur; her renk çifti açık ve koyuda WCAG AA.
- Anlamlar sabit: kırmızı + X kapalı, amber kısıtlı, deniz yeşili açık, turuncu rota, mavi yalnız "siz".
- Sade: büyük yazı (`T`, `hs`, `fs`, `fsAr`), dokunma alanı en az 44 px, ekranda bir ana eylem, hazır parçalar (`ui.tsx`); şablon (yapay zeka) görünümünden kaçın.

## Mimari kararlar
1. **Hesap telefonda:** namaz vakti (Suudi saat dilimlerinde Ümmü'l-Kurâ, Türkiye'de Diyanet; Mekke ve Medine'nin 80 km çevresinde seçime bakmadan Ümmü'l-Kurâ, `methodAt`), kıble, güneş ve ay, toplu taşıma tarifi. İnternetsiz ve sunucusuz çalışsın diye.
2. **Önbellek ve çevrimdışı:** ağdan gelen içerik `cachedJson` ile cihazda; ağ yoksa son kayıt. Çevrimdışı paket (`/cevrimdisi`): Mekke ve Medine harita karoları, stil, yazı tipleri, Kur'an baskıları, dua sesleri; yalnız telefonda. Web sürümü bir kez açıldıktan sonra internetsiz açılır (`public/sw.js`, 0.28.0); kodu tek parça iner (`app.json` expo-router `asyncRoutes.web: false`, 0.29.0): SDK 58'in ekran ekran indirmesinde zayıf ağda boş sayfa görünüyor, bir kez inemeyen ekran uygulama kapanana dek açılmıyordu. Depo dolunca önce ağ önbelleği silinir, kişisel kayıt yazılır; Android'de sınır 64 MB (`plugins/withAsyncStorageSize.js`).
3. **Harita:** Google yerine MapLibre + OpenFreeMap (anahtarsız, ücretsiz), WebView içinde (web'de iframe); kütüphane uygulamaya gömülü, CDN'e bağlı değil (bazı ağlar unpkg/jsdelivr'i açmıyor; 0.24.0). Açılmazsa sade harita. Harita sekmesi Mekke/Medine'nin 30 km dışında "Konumum" görünümüyle açılır (bulunulan yer + yakındaki camiler); Mekke ve Medine üstteki seçiciden; seçili şehir bulunulan şehri izler (0.28.0). Haremlerin 3D görünümü kendi SVG motorumuzla, gömülü OSM "Simple 3D Buildings" verisinden; Ebrâcü'l-Beyt (Saat Kulesi) soluk çizilir, göz Kâbe'ye gitsin.
4. **Overpass yerine Photon:** Overpass kullanıcının ağından açılmıyor; uygulama içi arama Photon'la, veri çıkarımı `osm-fetch.yml` ile GitHub'da.
5. **Sunucu isteğe bağlı:** Supabase yoksa kapı bildirimleri yalnız o telefonda, aile konumu önizleme. Hakkında bildirim olmayan kapı ekranda "Bilgi yok", rotada açık sayılır (0.28.0). Yetki RLS'de (`supabase/schema.sql`). Kapı durumu kuralları (resmî duyuru önce, 3 farklı kişi, 2 saat, kapıya ≤150 m) `docs/MIMARI.md`'de.
6. **Tema:** tek değiştirilebilir `C` nesnesi; tema değişince yalnız ekranlar yeniden kurulur (`ScreenRemount`). Kök gezgini yeniden kurmak çöküyordu (0.6.0).
7. **Dağıtım:** mağaza yok. APK GitHub Releases'te ("apk-latest"; hata ayıklama anahtarıyla imzalı, yan yükleme için), iPhone için GitHub Pages web sürümü. R8 küçültme kapalı (WorkManager/Room açılışta çöküyordu). Gradle'a 6 GB bellek (`plugins/withGradleMemory.js`; D8 bellek hatası).
8. **Bildirim planı:** Android'de 14 gün (en çok 220), iOS'ta 7 gün (en çok 60; sistem sınırı 64); önce hatırlatmalar (mübarek gün, hac), kalan yere ezanlar; plan bitmeden "uygulamayı bir kez açın" hatırlatması. Tam zamanlı alarm Android 13+'ta `USE_EXACT_ALARM` ile sormadan açık (0.28.0); Android 12'de kapatılırsa uyarı ve "İzni aç". Vakit bildirimindeki "Kıldım" Android'de uygulamayı açmaz: expo-notifications düğmeye dokununca arka plan görevini çalıştırır (uygulama kapalıysa JS görünmeden yüklenir), görev vakti işler, bildirimi kapatır, kutuyu yeniler. Görev kurulamazsa düğme uygulamayı açar ve AdhanHost işler (0.20.0). Kendi ezan kaydı (0.30.0, Android): ön plan servisi değil, kaydın kendi bildirim kanalının sesi; sesi sistem çalar, dokununca keser, sessiz kipte çalmaz. Dosyanın okuma izni telefon yeniden başlayınca düşer, uygulama her kalktığında yenilenir (`MatafAdhanPackage.kt`).
9. **Kutu yenileme:** sıradaki vakti kutu her çizimde `Date.now()` ile kendisi bulur (30 günlük veri). Uygulama 30 günün anlarını `scheduleWidgetTicks` ile verir; yerel kod saklar, sıradaki 24'ünü AlarmManager'a kurar, her alarmda ve telefon yeniden başlayınca listeden yeniden kurar (0.28.0: haftalarca açılmasa da sürer); ayrıca 30 dk'da bir yenileme. Aynı alarm kalıcı vakit bildirimini de yeniden çizer (0.23.0, yama: `ExpoWidgetsAppWidgetProvider`); bildirim de sıradaki vakti kendisi bulur. Eşitleme kökte (`components/WidgetSyncHost.android.tsx`, 0.25.1): uygulama hangi ekrandan açılırsa açılsın kutular ve kalıcı bildirim yazılır .
10. **Toplu taşıma:** Transitous'ta olmayan yerler için OSM'den çevrimdışı ağ (İstanbul raylı sistem ve sık vapurlar, Mekke otobüsü) ve RAPTOR benzeri tarif (`railRouter.ts`). Sefer saati yok; süre ortalama hız ve bekleme süresinden, ekranda "≈". Transitous sonuçları aynı listeye süreye göre girer. Medine'de veri yok; ekran araç seçeneğini önerir.
11. **Yatsıdan sonra yarın:** ekranlar ve kutular yarının vakitlerini gösterir (`shownDay`); vurgulanan imsak geri sayımla aynı olsun diye.
12. **İç mekân:** çizilmiş iç mekân modelleri kaldırıldı (gerçek görüntü yok). Hedef: Canlı Görünüm (AR) ve resmî veri (alharamain.gov.sa akıllı harita, sütun kodları). Resmî planlar izinsiz kopyalanmaz.
13. **Gizlilik:** aile konumu yalnız uygulama açıkken paylaşılır, geçmiş tutulmaz. Fotoğraflarda yüz bulanıklaştırma cihazda yapılacak. Kişisel veri URL'ye konmaz.
14. **Veriden bilinçli sapmalar:** OSM'de turuncu işaretli kubbeler mermer tonunda; Yeşil Kubbe kasnak + sivri kubbe (~26 m); Medine çatısındaki 27 sürgülü kubbe çizilmez (yerleri bilinmiyor). Ana kapılar: Mekke 1, 79, 62, 45, 100 (Genel Kurum'un 2025 duyurusu); Medine 1, 41, 37, 20–22, 7–9, 33–35. Diğer kapılar OSM'den (0.23.0); OSM'nin Mekke kuzeyindeki 30–41 numaraları resmî duyuruyla çeliştiği için alınmadı. Rota ana kapıyı tercih eder (diğeri ancak 120 m'den fazla kısaysa).
15. **Doğrulama üç katlı:** saf mantık testleri (Node), web ekran görüntüsü (Playwright), emülatör duman testi (API 34). Gerçek cihaz denemesi henüz yapılmadı.
16. **Alt sekmeler değiştirilebilir (0.25.0):** 1., 2. ve 4. sekme yuvadır (`s1`, `s2`, `s4`); bölüm `theme:prefs.tabs`'ta, Ana sayfa ve Menü sabit. Bölümlerin yığın rotaları (`/harita`, `/kuran`, `/ulasim`, …) her zaman o bölümü açar, böylece eski bağlantılar kırılmaz; Menü bölüm sekmedeyse sekmeye gider.
17. **Navigasyon uygulamanın içinde (0.25.0):** telefonun harita uygulamasına yönlendirme yok (proje sahibinin isteği); yürüme ve araçta OSRM adımları, toplu taşımada seçilen tarifin bacakları (`/rota`). Uber ve şoföre gösterme kartı kalır.
18. **Ana sayfada yakındaki İslam eseri (0.26.0, 0.29.0):** varsayılan, eserin kalem ve suluboya çizimi (`tools/pen/draw.py` ile fotoğraftan; Edirne Selimiye'ninki uygun serbest fotoğraf bulunamadığı için ölçülerinden kurulan kendi 3B modelimizden, `tools/pen/model.mjs`; uygulamaya gömülü, 34 yapının hepsi; gündüz, gece ve açılışta kalemin çektiği `-cizgi` dosyası; koyu temada hep gece çizimi); çizimi yoksa altın çerçeveli fotoğrafı. Fotoğraflar Wikimedia Commons'tan (yalnız serbest lisans, GFDL yok), bilgiler Wikidata'dan (CC0). Çizim uyarlamadır: fotoğrafın lisansını taşır; çeken ve lisans ikisinde de ekranda yazar. Çizimin kaynağı çoğu yapıda uygulamadaki fotoğraf değildir (`src/data/landmarkDrawings.ts`). Mekke ve Medine fotoğrafları gömülü, diğerleri ağdan ve diskte saklanır; gelmezse gökyüzü.
19. **Canlı hutbe çevirisi (0.27.0):** mikrofon yalnız "Dinlemeye başla"ya basınca açılır; tanıma telefonun konuşma hizmetiyle (Android'de Google; internet ister, yoksa telefondaki dil modeliyle denenir), çeviri telefonda ML Kit'le (dil modeli bir kez iner, ~30 MB). Ses ve yazı kaydedilmez. Hazır paket yerine kendi yerel modülümüz: `@react-native-ml-kit/translate-text` üretimde kullanılmamasını söylüyor.
20. **Ses (0.28.0):** Android'de ekran kapalıyken çalmak için medya hizmeti gerekir (`setActiveForLockScreen`, `doNotMixPersistent`, `keepAudioSessionActive`); yoksa sistem birkaç dakikada durdurur. Arka planda JS zamanlayıcıları durduğu için âyet sırası yalnız çaların olaylarıyla ilerler. iPhone'da ses ve konuşma yalnız dokunuşla açılır, izin `<audio>` öğesine aittir: web'de tek öğe kullanılır ve ilk dokunuşta açılır (`soundPlayer.web.ts`). `expo-speech` Android'de bölgeli dil kodunu ("ar-SA") tanımayıp telefonun diline geçiyor: orada yalnız "ar" verilir.
21. **Kalem çizimi görünümü (0.29.0, proje sahibinin isteği, videodaki tarz):** çizgi ve leke resim değil, tohumlu yol üretimiyle (`services/ink.ts`) çizilir: her boyda keskin, palete uyar, paket büyümez. Kâğıt dokusu yarı saydamdır, `C.bg` üstüne biner. Gövde yazısı, saatler ve Kur'an metni kalem hattına geçmez (okunaklılık); başlık hattı Ayarlar'dan kapanır (`theme:prefs.plainHead`). Uygulama simgesinin tarzı ve ana ekran kutularının düzeni değişmedi, kutular yalnız yeni palet renklerini alır. Simge aynı sahneden yeniden işlendi: Kâbe ayna görüntüsüydü, kapı yanlış köşenin yanında duruyordu.
22. **Paletler (0.30.0, proje sahibi "renkler garip görünüyor" dedi):** beş palet OKLCH'de yeniden kuruldu; kâğıt, çizgi, yazı ve harita zemini paletin ton açısında, gri ya da çamurlu ara ton yok. Ana düğmenin zemini `fill`, renkli yazı `accent`: ikisi ayrı belirteç (açık Altın'da düğme sarı, yazı koyu hardal).
23. **Ekran kapalıyken sayım (0.30.0, Android):** tavaf ve sa'y sürerken konum türünde ön plan hizmeti (`expo-location/next`); uygulama öndeyken başladığı için arka plan konum izni istemez. Ekran kapanınca JS zamanlayıcıları durur: seslerin beklemesini ve hizmetin kapanışını konum ölçümü yürütür (`steadyTick`, `voiceTick`). Bitince, sayaç yerinden 15 dk uzak kalınınca ya da 4 saatte kapanır. Bu arayüz SDK 58'de deneme sürümünde: expo-location yükseltilince `steady.android.ts`'e bak.
24. **iPhone'da vakit hatırlatması (0.30.0):** web bildirimi sunucu ister; yerine Takvim aboneliği (`webcal://`, `takvim/*.ics`). Yalnız Mekke ve Medine: başka ilde il merkezinin vakti ilçede iftarı erken duyurabilir.

## Tamamlanan özellikler (0.30.0)
Envanter, dosya yerleri ve özellik başına kararlar `docs/OZELLIKLER.md`'de; bir özelliğe dokunmadan önce oradaki maddesine bak, değişince güncelle. Sürüm sırasıyla kullanıcıya dönük ayrıntı README.md'nin başında. Gruplar: ana sayfa ve vakitler; namaz takibi, hatim, cuma, zikir (bağlılık); bildirimler ve "Kıldım"; ana ekran kutuları (Android); Harem haritası (3D/2D) ve navigasyon; hac ve umre; ulaşım (yürüme, araç, toplu taşıma, tren); yer (cami, şehir, otel, acil, aile); Kur'an okuma (mushaf, tecvid, hatlar, sayfa numaraları); ibadet içerikleri; genel (dil, tema, çevrimdışı, yedek, güncelleme, web).

## Şu anki durum
- Sürüm 0.30.0 (versionCode 43) `claude/modest-davinci-wns5ad` dalında, `main`'e alınmadı; yayında 0.27.0 var. APK: https://github.com/sozerahmethayri-ops/Mataf/releases/download/apk-latest/mataf.apk; web: https://sozerahmethayri-ops.github.io/Mataf/.
- Doğrulandı (0.29.0, 29.12.2026, dalda):
  - Mantık: 474 test. Supabase şeması ve yetkileri yerel Postgres 16'da (0.28.0; o zamandan beri değişmedi).
  - Web: 57 ekran üç dilde, açık ve koyu temada, beş palette, 320 px'te ve en büyük yazıyla, telefonun kendi yazı büyütmesi 1,3 ve 1,5 katken; üç dilde bütün düğmelere basıldı; yayındaki düzenle ağ kesikken 57 ekran açılıyor; 0.27.0'ın kayıtları eksiksiz okunuyor. Safari'nin motorunda (WebKit 2.44) ve iOS 15.4 düzeyindeki işlevlerle de temiz.
  - Emülatör (API 34): çökme yok; beş kutu ve sayaçları; 24 vakit alarmı sormadan tam zamanlı, zorla durdurulup açılınca ve telefon yeniden başlayınca geri geliyor; "Kıldım" uygulama kapalıyken işliyor; Kur'an ekran kapalıyken okunuyor; kalemle açılma, telefonu izleyen koyu tema, Arapçada yeniden açılış; mushafta sayfa çevirme; telefon yazısı 1,3 katken ekranlar; Mekke otobüs tarifi (7A). Canlı hutbede dil modeli iniyor ve dinleme başlıyor; Google hesabı olmadığı için tanıma sonucu görülmedi.
  - Güncelleme (emülatör): dalın APK'sı yayındaki 0.27.0'ın üstüne kuruluyor (aynı imza); 0.27.0'da girilen dil, palet, namaz kaydı ve ana ekran kutusu duruyor (kutu uygulama açılmadan da vakitleri gösteriyor), karşılama ekranı yeniden çıkmıyor. Yayındaki 0.27.0'ın telefon (arm64) derlemesi emülatörde açılıyor.
  - Hız yalnız benzetimle (JIT'siz Node, altı kat yavaşlatılmış Chromium): Mekke rotası konum başına ~50 ms, harita ~0,6 sn'de açılıyor.
- Doğrulanmadı: gerçek telefon, Mekke ve Medine'de saha, Samsung ve Xiaomi başlatıcıları.
- Proje sahibinden beklenenler: Supabase URL ve Publishable key (GitHub secrets'a), sahada deneme, hoca kontrolü (gözden geçirme belgesi: https://claude.ai/artifact/BZSU1wpF6vLspLDwDCGiGc), dağıtım izni olan bir ezan kaydı.
- Sürüm sürüm ayrıntılı notlar: claude.ai'deki "MATAF uygulama" projesinde `eksikler-ve-yol-haritasi.md`.

## Yapılacaklar (öncelik sırasıyla)
1. Saha denemesi: kapı numaralarının tabelayla karşılaştırılması (özellikle Mekke kuzeyi 30–41), kalıcı vakit bildirimi; haritanın akıcılığı ve Suudi mobil ağında açılış süresi; tavaf ve sa'y sayacı (zemin, 1. kat, çatı; Android'de ekran kapalı, telefon cepteyken de); Arafat ve Mina sınır denetimi; kutular Samsung ve Xiaomi'de; bildirimlerin pil tasarrufunda gelmesi; kendi ezan kaydının Samsung ve Xiaomi'de sonuna dek okunması; iPhone'da vakit takviminin eklenmesi; Mekke otobüs sürelerinin Makkah Bus uygulamasıyla karşılaştırılması; çevrimdışı paketin boyutu ve süresi.
2. Supabase'i bağla (canlı kapı bildirimleri, aile konumu): `docs/SUPABASE.md`.
3. Dinî metinleri hocanın düzeltmeleriyle güncelle (tecvid kuralları sayfası ve secde notu dahil). Diyanet'in mushaf hattı/sayfaları için Diyanet'ten (Mushafları İnceleme ve Kıraat Kurulu) izin: izin gelirse hat olarak eklenir.
4. Kaynak ya da izin bekleyen istekler: kelime kelime Türkçe meal (açık lisanslı kaynak yok; quran.com/Quran Foundation API'si anahtar istiyor ya da Diyanet izni); Türk kâriler (Fatih Çolak, İsmail Biçer, İsmail Coşar ve “Osman Hoca”, tam adı sorulacak: kayıtların izni).
5. Ezan sesi: uygulamayla dağıtılabilecek izinli kayıt (kullanıcının kendi kaydı 0.30.0'da uygulama kapalıyken de okunuyor).
6. Toplu taşıma: Medine otobüs verisi (29.12.2026: OSM'de hiç hat yok); sefer saatli veri (GTFS); kullanıcı artarsa kendi MOTIS sunucusu.
7. Kur'an dışı tavaf ve sa'y dualarına kâri kaydı (şimdi cihaz sesi okuyor).
8. En yakın cami: Cuma camisi ve kadınlar bölümü bilgisi.
9. Herkesin gördüğü harita işaretleri; resmî kapı duyurusu (alharamain.gov.sa API'si); hesap doğrulama ve güven puanı.
10. Aile konumu arka planda (arka plan konum izni, ön plan servisi).
11. Fotoğraf yükleme ve cihazda yüz bulanıklaştırma; iç mekân konumu ve AR.
12. Kur'an ayraçları ve zikir defterinin cihazlar arası eşitlenmesi.
13. Mağaza: Play Store için kendi imza anahtarı ve konum türündeki ön plan hizmeti için beyan (tavaf sayacı); iPhone için Apple Developer hesabı ve TestFlight; iOS kutuları (şimdilik yalnız Android).
14. Acil numaralarını ve temsilcilik telefonlarını her sürümde yeniden kontrol et (son: 28.12.2026, Cidde Başkonsolosluğu iletişim sayfası ve duyuruları, NCSO haberleri; uygulamadakilerle aynı. 911 Mekke, Medine, Riyad ve Doğu Bölgesi'nde).

## Bilinen hatalar ve sınırlar
- `USE_EXACT_ALARM` yan yüklemede sorunsuz; Play Store bunu yalnız alarm ve takvim uygulamalarına kabul ediyor, mağazaya çıkarken koşulu yeniden oku.
- Mekke'nin kuzeyindeki 30–41 numaralı kapılar haritada yok (OSM numarası resmî duyuruyla çelişiyor); sahada tabelayla doğrulanmalı.
- Kutuların görünüm sınırları (sayaç vakitten sonra eksiye düşer, Pixel'de geniş kutu 5×3) `kutu-gelistir`, duman testinin bilinen aksaklıkları `duman-testi` skillinde.
- Toplu taşıma süreleri yaklaşık (sefer saati yok). Transitous'un günlük sınırı ~720 istek. Medine'de veri yok. OSM'de durağı işlenmemiş yeni hatlar çıkmaz.
- Hicrî tarih ve hac günleri Ümmü'l-Kurâ takviminden; Suudi Arabistan'ın ilanıyla bir gün kayabilir.
- Mushaf sayfalarında âyetler Medine Mushafı'nın sayfasındadır ama satır kırılımları yazıya ve büyütmeye göre değişir (15 satır sabit değil); uzun sayfalar kendi içinde kayar.
- Bildirimdeki "Kıldım" yalnız Android'de uygulamayı açmadan işler; duman testinde deneme bildirimiyle (vakit işlenmeden) denendi, gerçek vakit bildirimiyle ve pil tasarrufu kipinde telefonda bakılmalı. Web: ezan bildirimi ve kutu yok, pusula kısıtlı, bulut oturumunda karolar gelmez (web görüntülerinde harita yalnız zemin ve işaretlerle çizilir); Arapçada sekmeler arasında kaydırarak geçiş kapalı (kaydırıcı yön bilmiyor, düğmeler çalışır).
- Supabase bağlanana dek kapı bildirimleri yalnız o telefonda kalır, aile konumu örnek üyelerle önizlemedir.
- APK hata ayıklama anahtarıyla imzalı; Play Store'a yüklenemez.
- Harem 3D modeli ve hizmet noktaları OSM kadar doğru; tuvaletlerin kadın/erkek ayrımı sahada bakılmadı, mescit içindeki zemzem noktaları bilinmiyor (gösterilmiyor).
- Tecvid renkleri alquran.cloud `quran-tajweed` işaretlemesine dayanır (`[kural[metin]`). 28.12.2026'da gerçek metinle denendi (5 sayfa, 54 âyet: tanınmayan işaret yok); ayrıştırıcı tanımadığını renksiz bırakır.
- GitHub'da kullanılmayan `probe`, `smoke-run`, `widget-test` (0.22.0) ve `surum-023` (0.23.0; ikisi de `main`'e tek commit olarak alındı) dalları duruyor (ayrıca `hutbe-ceviri`, 0.27.0); bulut oturumundan silinemedi, elle silinebilir.
- Kur'an dinlerken kulaklığın ya da bildirimin duraklat düğmesine iki âyet arasındaki yarım saniyede basılırsa düğme boşa gider, yeniden basmak gerekir (her âyet ayrı ses dosyası).
- Canlı hutbe çevirisi (0.27.0) gerçek telefonda ve camide denenmedi (emülatörde ses yok); Arapça hutbede tanıma ve çevirinin doğruluğu sahada görülmeli. Android 12 ve öncesinde sürekli dinleme yok, her cümleden sonra yeniden başlar (kısa boşluk kaçabilir). Konuşma tanıma için telefonda Google uygulaması ya da "Konuşma Hizmetleri" gerekir.
- İslam eserlerinin fotoğrafı (ana sayfada "Fotoğraf" seçilince ve eserin kendi sayfasında; Mekke ve Medine dışında) ağdan gelir; Commons bir kopyayı ilk kez üretirken 429 dönebilir, o zaman ve internet yokken ana sayfada gökyüzü çizimi görünür. Hikâyeler hoca kontrolünden geçmedi.
- Uygulama içi navigasyon (0.25.0) gerçek cihazda ve sahada denenmedi; bulut oturumundan rota sunucusu açılmadığı için web görüntüsünde kuş uçuşu yedeği görüldü. Sesli yönlendirme cihazın metin okuma sesiyle.

## Ortam notları
- Bulut ortamı "Mataf": ağ sınırlı (paket kayıtları + `mcp.expo.dev`); kurulum betiği `npm ci` çalıştırır. Expo erişim anahtarı yok: `eas` komutları burada çalışmaz (proje sahibi anahtar vermedi, 28.11.2026).
- Kullanıcının ağından Overpass açılmıyor; OSM sorgusu `osm-fetch.yml` ile GitHub'da çalışır.
- Bulut oturumunda `gh` GraphQL çalışmıyordu: `gh workflow run` için `--ref main` ver, sürüm dosyalarını `curl -L https://github.com/sozerahmethayri-ops/Mataf/releases/download/<etiket>/<dosya>` ile indir.
