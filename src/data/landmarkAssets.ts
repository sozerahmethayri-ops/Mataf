// Mekke ve Medine'deki yapıların fotoğrafları uygulamaya gömülü (0.26.0): hacı ve umrecinin interneti zayıf olabilir,
// ana sayfa ilk açılışta da fotoğrafla gelsin. 960 px, JPEG; kaynak ve lisans data/landmarks.ts'te (Mescid-i Haram'ın
// gece fotoğrafının üst ve alt koyu şeritleri kırpıldı). Anahtar: `${id}-d` gündüz, `${id}-n` gece.
export const LANDMARK_ASSETS: Record<string, number> = {
  'haram-d': require('../../assets/landmarks/haram-d.jpg'),
  'haram-n': require('../../assets/landmarks/haram-n.jpg'),
  'nur-d': require('../../assets/landmarks/nur-d.jpg'),
  'nebevi-d': require('../../assets/landmarks/nebevi-d.jpg'),
  'nebevi-n': require('../../assets/landmarks/nebevi-n.jpg'),
  'kuba-d': require('../../assets/landmarks/kuba-d.jpg'),
  'kibleteyn-d': require('../../assets/landmarks/kibleteyn-d.jpg'),
};

// Kalem ve suluboya çizimleri (0.29.0): fotoğraflardan tools/pen/draw.py ile üretildi, aynı lisansı taşır; ekranda çeken
// yazar. Zeminleri saydamdır (uygulamanın kâğıdı görünür). Çizimi olmayan yapıda çerçeveli fotoğraf gösterilir.
export const LANDMARK_DRAWINGS: Record<string, number> = {
  'haram-d': require('../../assets/cizim/haram-d.webp'),
  'haram-n': require('../../assets/cizim/haram-n.webp'),
  'nur-d': require('../../assets/cizim/nur-d.webp'),
  'nebevi-d': require('../../assets/cizim/nebevi-d.webp'),
  'nebevi-n': require('../../assets/cizim/nebevi-n.webp'),
  'kuba-d': require('../../assets/cizim/kuba-d.webp'),
  'kibleteyn-d': require('../../assets/cizim/kibleteyn-d.webp'),
  'ayasofya-d': require('../../assets/cizim/ayasofya-d.webp'),
  'ayasofya-n': require('../../assets/cizim/ayasofya-n.webp'),
  'sultanahmet-d': require('../../assets/cizim/sultanahmet-d.webp'),
  'sultanahmet-n': require('../../assets/cizim/sultanahmet-n.webp'),
  'suleymaniye-d': require('../../assets/cizim/suleymaniye-d.webp'),
};
/** Aynı çizimlerin yalnız mürekkep çizgileri: ana sayfa açılırken önce kalem bunları çeker, sonra boyalı resim belirir */
export const LANDMARK_SKETCHES: Record<string, number> = {
  'haram-d': require('../../assets/cizim/haram-d-cizgi.webp'),
  'haram-n': require('../../assets/cizim/haram-n-cizgi.webp'),
  'nur-d': require('../../assets/cizim/nur-d-cizgi.webp'),
  'nebevi-d': require('../../assets/cizim/nebevi-d-cizgi.webp'),
  'nebevi-n': require('../../assets/cizim/nebevi-n-cizgi.webp'),
  'kuba-d': require('../../assets/cizim/kuba-d-cizgi.webp'),
  'kibleteyn-d': require('../../assets/cizim/kibleteyn-d-cizgi.webp'),
  'ayasofya-d': require('../../assets/cizim/ayasofya-d-cizgi.webp'),
  'ayasofya-n': require('../../assets/cizim/ayasofya-n-cizgi.webp'),
  'sultanahmet-d': require('../../assets/cizim/sultanahmet-d-cizgi.webp'),
  'sultanahmet-n': require('../../assets/cizim/sultanahmet-n-cizgi.webp'),
  'suleymaniye-d': require('../../assets/cizim/suleymaniye-d-cizgi.webp'),
};
/** Koyu temada çizimin altına gelen eski kâğıt lekesi; gece çizimi olmayan yapının üstüne gelen lacivert boya */
export const DRAWING_GROUND = require('../../assets/cizim/zemin.webp') as number;
export const DRAWING_NIGHT = require('../../assets/cizim/gece.webp') as number;
