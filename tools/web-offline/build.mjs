// Web sürümünü yayına hazırlar: açılış sayfası (splash.mjs), uygulama gibi açılma (PWA) etiketleri, internetsiz açılma
// (sw.js), sayfa yenilemede yönlendirme (404.html) ve iPhone için vakit takvimleri (takvim/*.ics). `npx expo export -p web`
// çıktısında çalışır.
// Kullanım: npx tsx tools/web-offline/build.mjs <dist klasörü> [alt klasör, ör. /Mataf]
import { createHash } from 'node:crypto';
import { copyFileSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';

import { FEED_PLACES, feedFile, prayerFeed } from '../../src/services/prayerFeed.ts';
import { splash } from './splash.mjs';

const [dist, base = ''] = process.argv.slice(2);
if (!dist) {
  console.error('kullanım: npx tsx tools/web-offline/build.mjs <dist klasörü> [alt klasör]');
  process.exit(1);
}
const root = `${base.replace(/\/$/, '')}/`;
const walk = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)]));

const page = join(dist, 'index.html');
const html = readFileSync(page, 'utf8');
const ROOT = '<div id="root"></div>';
if (!html.includes('</head>') || !html.includes(ROOT) || html.includes('rel="manifest"')) throw new Error('index.html beklenen biçimde değil');
// Alt klasör dışa aktarırken de verilmeli (WEB_BASE_URL); yoksa kod bulunamaz, sayfa boş kalır
if (!html.includes(`src="${root}_expo/`)) throw new Error(`kodun adresi ${root} ile başlamıyor: dışa aktarırken WEB_BASE_URL=${base} ver`);
const font = walk(dist).map((f) => relative(dist, f).split(sep).join('/')).find((f) => /\/MatafKalem\.[^/]*woff2$/.test(f));
if (!font) throw new Error('başlık hattı dist içinde yok');
const start = splash(root + font);
writeFileSync(page, html.replace(/<noscript>[^]*?<\/noscript>/, '<noscript>Tarayıcıda JavaScript kapalı. / JavaScript is turned off. / جافا سكريبت معطّل.</noscript>')
  .replace(ROOT, () => `<div id="root">${start.root}</div>${start.script}`).replace('</head>', () => [
  start.head,
  `<link rel="manifest" href="${root}manifest.json">`,
  '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="MATAF">',
  `<link rel="apple-touch-icon" href="${root}icon-180.png">`,
  `<script>if('serviceWorker' in navigator)addEventListener('load',function(){navigator.serviceWorker.register('${root}sw.js').catch(function(){})})
// iPhone'da ana ekrandan açılınca: yer azalınca kayıtlar silinmesin
if(navigator.standalone&&navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(function(){})</script></head>`,
].join('')));
copyFileSync(page, join(dist, '404.html'));
writeFileSync(join(dist, '.nojekyll'), '');

// Vakit takvimleri: dünden başlayarak 13 ay. Yayın her ay kendiliğinden yenilenir (web-pages.yml), abone olan telefon yenisini alır.
const start0 = new Date(Date.now() - 86400e3);
mkdirSync(join(dist, 'takvim'), { recursive: true });
for (const place of FEED_PLACES) for (const lang of ['tr', 'en', 'ar']) writeFileSync(join(dist, feedFile(place, lang)), prayerFeed(place, lang, start0, 396));

// Baştan inenler: sayfa, bütün kodlar, varsayılan Kur'an hattı, başlık hatları, kâğıt dokusu, harita kütüphanesi. Diğer
// yazı tipleri, çizimler, fotoğraflar ve sesler ilk kullanımda saklanır (ilk açılışta gereksiz veri harcanmasın).
const first = (f) => f === 'index.html' || f === 'manifest.json' || f === 'favicon.ico' || f.startsWith('_expo/') || /\/(MatafMadina|MatafKalem|MatafRika|paper-|maplibre-gl)[^/]*$/.test(f);
const files = walk(dist).map((f) => relative(dist, f).split(sep).join('/')).filter(first).sort();
if (!files.some((f) => f.includes('MatafMadina')) || !files.some((f) => f.includes('maplibre-gl')) || !files.some((f) => f.endsWith('.js'))) throw new Error('beklenen dosyalar dist içinde yok');
const hash = createHash('sha256');
for (const f of files) hash.update(f).update(readFileSync(join(dist, f)));
const version = hash.digest('hex').slice(0, 12);

const swPath = join(dist, 'sw.js');
const sw = readFileSync(swPath, 'utf8');
const out = sw.replace("const VERSION = 'dev';", `const VERSION = '${version}';`).replace('const FILES = [];', `const FILES = ${JSON.stringify(files.map((f) => root + f))};`);
if (out === sw || out.includes("'dev'") || out.includes('FILES = [];')) throw new Error('sw.js doldurulamadı');
writeFileSync(swPath, out);
const bytes = files.reduce((n, f) => n + readFileSync(join(dist, f)).length, 0);
console.log(`internetsiz açılma: ${files.length} dosya, ${(bytes / 1048576).toFixed(1)} MB (sıkıştırılmamış), sürüm ${version}`);
