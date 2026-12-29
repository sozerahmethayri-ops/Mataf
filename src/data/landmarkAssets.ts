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

// Kalem ve suluboya çizimleri (0.29.0; 0.30.0'da 33 yapı): fotoğraflardan tools/pen/draw.py ile üretildi, kaynakları
// data/landmarkDrawings.ts'te. Hepsi gömülü: internetsiz de görünür (web'de yalnız gösterilen iner). `day` saydam zeminli
// gündüz, `night` boyalı gece (koyu temada her zaman), `ink` yalnız mürekkep çizgileri: önce kalem bunları çeker.
export type Drawing = { day: number; night: number; ink: number };
export const LANDMARK_DRAWINGS: Record<string, Drawing> = {
  haram: { day: require('../../assets/cizim/haram-d.webp'), night: require('../../assets/cizim/haram-n.webp'), ink: require('../../assets/cizim/haram-cizgi.webp') },
  nur: { day: require('../../assets/cizim/nur-d.webp'), night: require('../../assets/cizim/nur-n.webp'), ink: require('../../assets/cizim/nur-cizgi.webp') },
  nebevi: { day: require('../../assets/cizim/nebevi-d.webp'), night: require('../../assets/cizim/nebevi-n.webp'), ink: require('../../assets/cizim/nebevi-cizgi.webp') },
  kuba: { day: require('../../assets/cizim/kuba-d.webp'), night: require('../../assets/cizim/kuba-n.webp'), ink: require('../../assets/cizim/kuba-cizgi.webp') },
  kibleteyn: { day: require('../../assets/cizim/kibleteyn-d.webp'), night: require('../../assets/cizim/kibleteyn-n.webp'), ink: require('../../assets/cizim/kibleteyn-cizgi.webp') },
  ayasofya: { day: require('../../assets/cizim/ayasofya-d.webp'), night: require('../../assets/cizim/ayasofya-n.webp'), ink: require('../../assets/cizim/ayasofya-cizgi.webp') },
  sultanahmet: { day: require('../../assets/cizim/sultanahmet-d.webp'), night: require('../../assets/cizim/sultanahmet-n.webp'), ink: require('../../assets/cizim/sultanahmet-cizgi.webp') },
  suleymaniye: { day: require('../../assets/cizim/suleymaniye-d.webp'), night: require('../../assets/cizim/suleymaniye-n.webp'), ink: require('../../assets/cizim/suleymaniye-cizgi.webp') },
  camlica: { day: require('../../assets/cizim/camlica-d.webp'), night: require('../../assets/cizim/camlica-n.webp'), ink: require('../../assets/cizim/camlica-cizgi.webp') },
  hacibayram: { day: require('../../assets/cizim/hacibayram-d.webp'), night: require('../../assets/cizim/hacibayram-n.webp'), ink: require('../../assets/cizim/hacibayram-cizgi.webp') },
  eyup: { day: require('../../assets/cizim/eyup-d.webp'), night: require('../../assets/cizim/eyup-n.webp'), ink: require('../../assets/cizim/eyup-cizgi.webp') },
  'bursa-ulu': { day: require('../../assets/cizim/bursa-ulu-d.webp'), night: require('../../assets/cizim/bursa-ulu-n.webp'), ink: require('../../assets/cizim/bursa-ulu-cizgi.webp') },
  mevlana: { day: require('../../assets/cizim/mevlana-d.webp'), night: require('../../assets/cizim/mevlana-n.webp'), ink: require('../../assets/cizim/mevlana-cizgi.webp') },
  kocatepe: { day: require('../../assets/cizim/kocatepe-d.webp'), night: require('../../assets/cizim/kocatepe-n.webp'), ink: require('../../assets/cizim/kocatepe-cizgi.webp') },
  divrigi: { day: require('../../assets/cizim/divrigi-d.webp'), night: require('../../assets/cizim/divrigi-n.webp'), ink: require('../../assets/cizim/divrigi-cizgi.webp') },
  aksa: { day: require('../../assets/cizim/aksa-d.webp'), night: require('../../assets/cizim/aksa-n.webp'), ink: require('../../assets/cizim/aksa-cizgi.webp') },
  sahra: { day: require('../../assets/cizim/sahra-d.webp'), night: require('../../assets/cizim/sahra-n.webp'), ink: require('../../assets/cizim/sahra-cizgi.webp') },
  emevi: { day: require('../../assets/cizim/emevi-d.webp'), night: require('../../assets/cizim/emevi-n.webp'), ink: require('../../assets/cizim/emevi-cizgi.webp') },
  ezher: { day: require('../../assets/cizim/ezher-d.webp'), night: require('../../assets/cizim/ezher-n.webp'), ink: require('../../assets/cizim/ezher-cizgi.webp') },
  muhammedali: { day: require('../../assets/cizim/muhammedali-d.webp'), night: require('../../assets/cizim/muhammedali-n.webp'), ink: require('../../assets/cizim/muhammedali-cizgi.webp') },
  selimiye: { day: require('../../assets/cizim/selimiye-d.webp'), night: require('../../assets/cizim/selimiye-n.webp'), ink: require('../../assets/cizim/selimiye-cizgi.webp') },
  kurtuba: { day: require('../../assets/cizim/kurtuba-d.webp'), night: require('../../assets/cizim/kurtuba-n.webp'), ink: require('../../assets/cizim/kurtuba-cizgi.webp') },
  seyhzayed: { day: require('../../assets/cizim/seyhzayed-d.webp'), night: require('../../assets/cizim/seyhzayed-n.webp'), ink: require('../../assets/cizim/seyhzayed-cizgi.webp') },
  faysal: { day: require('../../assets/cizim/faysal-d.webp'), night: require('../../assets/cizim/faysal-n.webp'), ink: require('../../assets/cizim/faysal-cizgi.webp') },
  badsahi: { day: require('../../assets/cizim/badsahi-d.webp'), night: require('../../assets/cizim/badsahi-n.webp'), ink: require('../../assets/cizim/badsahi-cizgi.webp') },
  hasan2: { day: require('../../assets/cizim/hasan2-d.webp'), night: require('../../assets/cizim/hasan2-n.webp'), ink: require('../../assets/cizim/hasan2-cizgi.webp') },
  isfahan: { day: require('../../assets/cizim/isfahan-d.webp'), night: require('../../assets/cizim/isfahan-n.webp'), ink: require('../../assets/cizim/isfahan-cizgi.webp') },
  registan: { day: require('../../assets/cizim/registan-d.webp'), night: require('../../assets/cizim/registan-n.webp'), ink: require('../../assets/cizim/registan-cizgi.webp') },
  gazihusrev: { day: require('../../assets/cizim/gazihusrev-d.webp'), night: require('../../assets/cizim/gazihusrev-n.webp'), ink: require('../../assets/cizim/gazihusrev-cizgi.webp') },
  koln: { day: require('../../assets/cizim/koln-d.webp'), night: require('../../assets/cizim/koln-n.webp'), ink: require('../../assets/cizim/koln-cizgi.webp') },
  kulserif: { day: require('../../assets/cizim/kulserif-d.webp'), night: require('../../assets/cizim/kulserif-n.webp'), ink: require('../../assets/cizim/kulserif-cizgi.webp') },
  istiklal: { day: require('../../assets/cizim/istiklal-d.webp'), night: require('../../assets/cizim/istiklal-n.webp'), ink: require('../../assets/cizim/istiklal-cizgi.webp') },
  kayrevan: { day: require('../../assets/cizim/kayrevan-d.webp'), night: require('../../assets/cizim/kayrevan-n.webp'), ink: require('../../assets/cizim/kayrevan-cizgi.webp') },
  cenne: { day: require('../../assets/cizim/cenne-d.webp'), night: require('../../assets/cizim/cenne-n.webp'), ink: require('../../assets/cizim/cenne-cizgi.webp') },
};
