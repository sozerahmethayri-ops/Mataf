// Ana sayfadaki kalem çizimlerinin hangi fotoğraftan uyarlandığı (0.29.0; 0.30.0'da 34 yapı). Çizim fotoğrafın lisansını
// taşır; çeken ve lisans çizimin altında, kaynağın bağlantısı yapının sayfasında yazar. `'day'`: landmarks.ts'teki gündüz
// fotoğrafı. Diğerleri başka fotoğraftan: Commons dosyası (`file`) ya da Flickr sayfası (`page`). Çizimler
// tools/pen/draw.py ile üretilir, dosyaları data/landmarkAssets.ts'te; kaynak ayrıntısı docs/VERI-KAYNAKLARI.md'de.
// `'model'`: uygun serbest fotoğrafı bulunamayan yapı (Edirne Selimiye), ölçülerinden kurulan kendi 3B modelimizden
// (tools/pen/selimiye.html); fotoğraf atfı yoktur, altında bunu söyler.
export type DrawingSource = { artist: string; license: string; licenseUrl: string } & ({ file: string; page?: undefined } | { page: string; file?: undefined });

const cc = (kind: 'by' | 'by-sa', v: string) => ({ license: `CC ${kind.toUpperCase()} ${v}`, licenseUrl: `https://creativecommons.org/licenses/${kind}/${v}` });
const flickr = (path: string, artist: string): DrawingSource => ({ page: `https://www.flickr.com/photos/${path}`, artist, ...cc('by', '2.0') });

export const DRAWN_FROM: Record<string, 'day' | 'model' | DrawingSource> = {
  haram: 'day', nur: 'day', nebevi: 'day', kuba: 'day', kibleteyn: 'day', ayasofya: 'day', sultanahmet: 'day', suleymaniye: 'day',
  camlica: 'day', hacibayram: 'day',
  selimiye: 'model',
  eyup: { file: 'Eyup Sultan Cami - panoramio.jpg', artist: 'Laima Gūtmane (simka…)', ...cc('by-sa', '3.0') },
  'bursa-ulu': { file: 'Ulucami,Bursa - panoramio.jpg', artist: 'HALUK COMERTEL', ...cc('by', '3.0') },
  mevlana: { file: 'Konya - Monastero di Mevlana - panoramio.jpg', artist: 'Geobia7', ...cc('by-sa', '3.0') },
  kocatepe: { file: 'Ankara-Kocatepe.jpg', artist: 'Hendrik Wieduwilt', ...cc('by', '3.0') },
  divrigi: { file: 'Divrigi Darussifa.JPG', artist: 'Mxcil', ...cc('by-sa', '3.0') },
  aksa: { file: 'Die Al-Aqsa Moschee am Tempelberg, Jerusalem - panoramio.jpg', artist: 'Martin Furtschegger', ...cc('by', '3.0') },
  sahra: { file: 'Al-Quds.jpg', artist: 'Heeculemdd', ...cc('by-sa', '4.0') },
  emevi: { file: 'Umayyad Mosque-Dome of the Treasury211099.jpg', artist: 'Roberta F.', ...cc('by-sa', '3.0') },
  ezher: flickr('fran001/2346945969', 'Francisco Anzola'),
  muhammedali: { file: 'صور تبرز جمال القاهرة 01.jpg', artist: 'IslamelsayedEldaramlly', ...cc('by-sa', '4.0') },
  kurtuba: flickr('cloudsoup/1093243539', 'david__jones'),
  seyhzayed: flickr('29388991@N08/14281040608', 'Dr. Norbert Heidenbluth'),
  faysal: { file: 'Faisal Mosque view from the western parking April 5 2015.jpg', artist: 'Saleembacit', ...cc('by-sa', '4.0') },
  badsahi: { file: 'Badshahi Mosque , Lahore.jpg', artist: 'Khizra Naseem', ...cc('by-sa', '3.0') },
  hasan2: flickr('davidstanleytravel/6858227563', 'David Stanley'),
  isfahan: flickr('juliamaudlin/14474999965', 'Julia Maudlin'),
  registan: flickr('dalbera/5630693152', 'Jean-Pierre Dalbéra'),
  gazihusrev: { file: 'Begova dzamija (1).jpg', artist: 'donchili', ...cc('by-sa', '2.0') },
  koln: { file: 'DITIB-Zentralmoschee Köln - April 2015-7493.jpg', artist: 'Raimond Spekking', ...cc('by-sa', '4.0') },
  kulserif: { file: 'Кул Шариф 2013 2.jpg', artist: 'Мазур Владимир', ...cc('by-sa', '4.0') },
  istiklal: flickr('anthonycramp/3085844073', 'Anthony Cramp'),
  kayrevan: { file: 'Kairouan Minaret (39733812671).jpg', artist: 'David Stanley', ...cc('by', '2.0') },
  cenne: { file: 'Grand Mosque, Djenne.jpg', artist: 'Juan Manuel Garcia', ...cc('by', '2.0') },
};
