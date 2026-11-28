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
