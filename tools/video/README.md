# MATAF İslam eserleri videoları: kurgu motoru

YouTube Short (9:16) ve uzun videoları (16:9) hikâye kitabı görsellerinden kurguya hazır MP4'e çevirir. Prompt hazinesi, öncelik sırası ve yapım kuralları claude.ai'deki "MATAF İslam Eserleri: Video Prompt Hazinesi" belgesinde.

## Hat

1. Araştırma: TDV İslâm Ansiklopedisi, Diyanet meali (alquran.cloud `tr.diyanet`), UNESCO. Her bilgi belgedeki yapı sekmesine kaynağıyla yazılır.
2. Görseller: ElevenLabs flow'unda Seedream 5.5 (9:16 2K = 1536×2720), sahne başına dört seçenek. Mimari denetim: Kâbe'de kapı Hacerülesved köşesine yakın, Hatîm karşı yanda olmalı.
3. Seslendirme: ElevenLabs `eleven_v4`, ses "Sinan – Deep & Clear Turkish Narrator". Kelime zamanları için `eleven_scribe_v1` (ücretsiz).
4. Hareket: kamera ve hava katmanları `render.py` içinde; doğal hareket gereken sahne Kling 2.5 Turbo ile (5 sn ≈ 2.100 kredi).
5. Kurgu: `build_v01.py` kelime zamanlarından sahne geçişlerini, altyazıyı, tarih kartlarını ve ses karışımını (−14 LUFS) üretir; `render.py` görüntüyü çizer.

## Kullanım

```bash
export VIDEO_WORK=~/video-work   # fonts/, v01/img, v01/audio, v01/kling_s01
python3 -I build_v01.py           # edl.json ve audio_cmd.json
python3 -I render.py $VIDEO_WORK/v01/edl.json
```

Yazı tipleri npm'den: `npm pack @expo-google-fonts/lora @expo-google-fonts/nunito @expo-google-fonts/amiri` (OFL). İndirme için ortamda `elevenlabsusercontent.com` izinli olmalı.

## Kurallar

- Peygamberler, sahabe, Ehl-i Beyt ve melekler çizilmez; ekrandaki bütün yazılar kurguda gerçek yazı tipiyle eklenir, yapay zekâ görsele yazı yazmaz.
- Çalgı yok; ortam sesi ve geçiş sesleri.
- Kredi: ElevenLabs planı ayda 10.000 kredi; 66 sn'lik ilk Short ≈ 9.600 kredi tuttu.
