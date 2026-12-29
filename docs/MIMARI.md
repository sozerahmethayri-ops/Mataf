# Mimari ve kendini güncel tutma

## Katmanlar

| Katman | Dosyalar | Not |
|---|---|---|
| Ekranlar | `src/app/**` | Expo Router; sekmeler `(tabs)/` altında |
| 3D harita motoru | `src/scene/oblique.ts`, `osm3d.ts`, `kaaba.ts`, `makkah.ts`, `madinah.ts`, `src/components/HaramScene.tsx` | Metre cinsinden plan → eğik izdüşüm (yatay k px/m, derinlik k·0,58, yükseklik k·0,81). react-native-svg ile çizilir |
| Harita yerleşimi | `src/scene/layout.ts` | Kamera; Haram çekirdeğini, rotayı ve hedefi üst arayüz ile alt panel arasındaki boş alana sığdırır (`fitCamera`). Etiketler kapı işaretleriyle, hedefle ve Kâbe'yle çakışmayacak yere konur; yer yoksa gizlenir (`placeLabels`). Saat Kulesi kompleksi yarı saydam çizilir |
| Tavaf asistanı | `src/services/tawaf.ts`, `tawafFeed.ts`, `src/scene/tawafScene.ts`, `src/screens/Tawaf.tsx`, `src/data/tawaf.ts` | Kâbe geometrisi, bölgeler, şavt sayacı (medyan açı + sıçrama eleme + gürültüye göre pay), gerçek GPS/demo akışı, kullanıcının tarafından bakan 3D sahne |
| Ses | `src/services/voice.ts`, `useSpeech.ts`, `quranIndex.ts` | Âyet: kâri kaydı (cdn.islamic.network); dua ve yönlendirme: cihaz sesi (expo-speech); sıralı okuma kuyruğu, ekrandan çıkınca susar |
| Kur'an | `src/services/quran.ts`, `tafsir.ts`, `QuranPrefs.tsx`, `src/data/quranEditions.ts`, `surahs.ts` | Çok dilli meal/okunuş, âyet âyet ses, sesli meal, tefsir; sûre adları gömülü; tercihler cihazda |
| Dualar | `src/data/duas.ts`, `src/data/refs.ts`, `src/i18n/reading.ts`, `src/components/DuaBlock.tsx` | Metin kayıtları (hadis) + âyet kayıtları (API'den, seçili meal dilinde); kaynağın üç dili `refText`, İngilizce okunuş `reading` |
| En yakın cami | `src/services/mosques.ts` (saf, testli), `mosqueStore.ts`, `src/app/cami.tsx`, `src/components/MosqueMap.tsx` | Photon sorgusu (Overpass yalnız yedek; cami, mescit, çok inançlı ibadet odası), kademeli yarıçap, aynı caminin kayıtlarını birleştirme, çevrimdışı son sonuç, yön/mesafe, uygulama içi yol tarifi |
| Rota | `src/services/routing.ts` | Mescidin dış halkası üzerinden kısa yön + açık kapı seçimi. Konum başına tek arama yapılır, bütün kapılar sonucunu paylaşır (JS motoru telefonda yorumlayıcıdır: kapı başına arama ekranı saniyelerce kilitliyordu). Kapı `closed` / `exitOnly` ise atlanır; hakkında bilgi olmayan kapı açık sayılır |
| Kapı bildirimleri | `src/services/reports.ts`, `ReportsContext.tsx` | Yalnız bu telefonda (AsyncStorage, boş başlar) ya da Supabase (gerçek zamanlı) |
| İçerik | `quran.ts`, `hadith.ts`, `osm.ts`, `cache.ts` | Ağdan indirilir, cihazda saklanır, çevrimdışı çalışır |
| Kayıt | `storageCore.ts`, `storage.ts`, `usePersisted.ts` | Kişisel kayıt `saveItem` ile yazılır: depo dolarsa önce ağ önbelleği (`cache:*`) silinir, yazma yeniden denenir. Aynı anahtarı kullanan ekranlar aynı değeri görür |
| Dil yazımı | `src/i18n/format.ts`, `reading.ts` | Sayı, uzaklık, süre, tarih, yüzde üç dilde tek yerden; Arapça satırda Latin parça (`ltrText`, `rtlText`) |
| Namaz / kıble | `prayer.ts`, `location.ts` | adhan kütüphanesi; telefonda hesaplanır |

## Kapı durumu kuralları (`summarize`)

Ekranda yazan durum `shownStatus`, rotanın baktığı durum `summarize`: hakkında bilgi olmayan kapı ekranda **"Bilgi yok"**, rotada açık sayılır.

1. Resmî duyuru (son 12 saat) önceliklidir.
2. Ziyaretçi bildirimi **3 farklı kişi** aynı durumu bildirince görünür. Sunucu yokken kişinin kendi bildirimi yeter (yalnız onun telefonunda).
3. **2 saatten** eski bildirim düşer (uygulama her dakika yeniden hesaplar); her kişinin yalnız son bildirimi sayılır.
4. Resmî "kapalı" bilgisine rağmen ≥3 kişi "açıldı" derse açık gösterilir (resmî kaynak güncellenene kadar).
5. Bildirim için kapıya ≤150 m uzaklık istenir; konum yoksa "doğrulanmamış" işaretlenir.

`npm run check` bu kuralları ve kapı kapanınca yeniden rotalamayı test eder.

## Üç güncelleme hızı

| Hız | Veri | Nasıl |
|---|---|---|
| Saniyeler | Kapı bildirimleri, resmî kapanmalar | Supabase Realtime aboneliği; ayrıca 5 dakikada bir tam yenileme |
| Gün / hafta | Kur'an, hadis, şehir yerleri | `cachedJson` — süresi dolunca yeniden indirir, ağ yoksa son kaydı kullanır |
| Sürüm | Arayüz, kurallar, harita geometrisi, kapılar, hizmet noktaları | Yeni APK: uygulama 6 saatte bir `version.json`'a bakar, "İndir" şeridi çıkar. Web: `public/sw.js` yeni sürümü arkada indirir, sonraki açılışta geçer |

## Planlanan

- Resmî kurum API'si: kapanma ve rota verisi → `reports` tablosuna `official=true` yazan sunucu görevi.
- İç mekân: sütun kodu / QR ile konum düzeltme, Bluetooth işaretçileri, barometre ile kat tespiti; Canlı Görünüm (AR).
- Fotoğraf yükleme (Supabase Storage) — yüz bulanıklaştırma cihazda yapılmalı.
