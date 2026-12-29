// Web sürümünün bütün ekranlarını tek oturumda gezer ve göze kaçan hataları listeler (görüntü almaz).
//
// Kullanım (dışa aktarılmış klasörle; 60 ekran yaklaşık 45 saniye):
//   npx expo export -p web --output-dir /tmp/web
//   node tools/web-shots/crawl.mjs /tmp/web [dil=tr] [genişlik=390] [yazı=1] [bağlantı noktası=8780] [yalnız=düzenli ifade] [tema=light]
// Tema: light ya da dark; istenirse paletle (dark:gece).
// Ekran listesi src/app'ten çıkar (site.mjs).
//
// Bulgular:
//   HATA   yakalanmayan JS hatası ya da konsol hatası (önceki ekrandan çıkarken de olabilir)
//   BOŞ    ekranda hiç yazı yok
//   TAŞAN  yazı ekranın kenarından çıkıyor (yana kaydırılan şeritler ve haritadaki iğneler sayılmaz)
//   KESİK  yazı kutusuna sığmıyor ("…" ile biten ya da alttan kesilen)
//   BÖLÜK  kelime harf arasından bölünüp alt satıra inmiş ("Mümtehi/ne"); Android de sığmayan kelimeyi böyle böler
//   KÜÇÜK  dokunma alanı 44 pikselden küçük (haritadaki iğneler sayılmaz)
//   ALAN   yazı alanının yazısı 16 pikselden küçük: iPhone dokununca sayfayı yakınlaştırır (`inputFs`)
//   SESSİZ şık, onay kutusu ya da anahtarın durumu ekran okuyucuya gitmiyor (`accessibilityState` yerine `a11y`)
//   SOLUK  yazının ya da simgenin zeminiyle kontrastı WCAG AA'nın altında; ekrandaki piksellerden ölçülür (contrast.mjs), yanında oranı
//   DİL    Arapça arayüzde Latin, İngilizce arayüzde Türkçe harfli yazı (özel adlar olabilir)
import { createRequire } from 'node:module';

import { lowContrast } from './contrast.mjs';
import { inspect } from './inspect.mjs';
import { appRoutes, phone, serve } from './site.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const [WEB, LANG = 'tr', WIDTH = '390', TEXT = '1', PORT = '8780', ONLY = '', THEME = 'light'] = process.argv.slice(2);
const routes = appRoutes().filter((r) => new RegExp(ONLY).test(r));
const server = serve(WEB, PORT);

const browser = await chromium.launch({ args: ['--no-sandbox'], ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : null) });
const context = await phone(browser, { lang: LANG, width: WIDTH, text: TEXT, theme: THEME });
const page = await context.newPage(), lab = await browser.newPage();
const found = new Map();
let current = '/';
const note = (kind, text) => { const k = `${current}|${kind}`; found.set(k, [...new Set([...(found.get(k) ?? []), text])]); };
page.on('pageerror', (e) => note('HATA', String(e).slice(0, 160)));
page.on('console', (m) => { if (m.type() === 'error' && !/ERR_|Failed to load|net::|status of/.test(m.text())) note('HATA', m.text().slice(0, 160)); });
await page.route((u) => u.hostname !== 'localhost', (r) => r.abort());
await page.goto(`http://localhost:${PORT}/vakitler`, { waitUntil: 'domcontentloaded' });
await page.waitForFunction(() => document.querySelector('#root')?.innerText.length > 20, null, { timeout: 20000 });
for (const route of routes) {
  current = route;
  await page.evaluate((r) => { history.pushState(null, '', r); dispatchEvent(new PopStateEvent('popstate')); }, route);
  await page.waitForFunction(() => [...document.querySelectorAll('#root [dir="auto"]')].some((e) => e.offsetParent && !e.closest('[aria-hidden="true"], [style*="display: none"]')), null, { timeout: 4000 }).catch(() => undefined);
  await page.waitForTimeout(450);
  const o = await page.evaluate(inspect);
  if (!o.count) note('BOŞ', 'yazı yok');
  for (const x of o.out) note('TAŞAN', x);
  for (const x of o.cut) note('KESİK', x);
  for (const x of o.split) note('BÖLÜK', x);
  for (const x of o.small) note('KÜÇÜK', x);
  for (const x of o.mute) note('SESSİZ', x);
  for (const x of o.field) note('ALAN', x);
  for (const x of await lowContrast(page, lab)) note('SOLUK', x);
  const foreign = LANG === 'ar' ? (t) => /[A-Za-zÀ-ž]{4,}/.test(t) && !/[\u0600-\u06ff]/.test(t) : LANG === 'en' ? (t) => /[ğışĞİŞ]/.test(t) : () => false;
  for (const x of o.texts.filter(foreign)) note('DİL', x.slice(0, 46));
}
await browser.close();
server.close();
console.log(`${LANG}, ${WIDTH} px, yazı ${TEXT}, ${THEME}: ${routes.length} ekran, ${found.size} bulgu`);
for (const [k, list] of found) console.log(`  ${k.replace('|', '  ')}: ${list.slice(0, 8).join(' | ')}${list.length > 8 ? ` … (${list.length})` : ''}`);
