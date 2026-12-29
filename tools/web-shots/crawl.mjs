// Web sürümünün bütün ekranlarını tek oturumda gezer ve göze kaçan hataları listeler (görüntü almaz).
//
// Kullanım (dışa aktarılmış klasörle; 60 ekran yaklaşık 45 saniye):
//   npx expo export -p web --output-dir /tmp/web
//   node tools/web-shots/crawl.mjs /tmp/web [dil=tr] [genişlik=390] [yazı=1] [bağlantı noktası=8780] [yalnız=düzenli ifade] [tema=light]
// Tema: light ya da dark; istenirse paletle (dark:gece).
// Ekran listesi src/app'ten çıkar; yeni bir `[değişken]` yolu için SAMPLE'a örnek ekle.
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
//   SOLUK  yazının zeminiyle kontrastı WCAG AA'nın altında; ekrandaki piksellerden ölçülür (contrast.mjs), yanında oranı
//   DİL    Arapça arayüzde Latin, İngilizce arayüzde Türkçe harfli yazı (özel adlar olabilir)
import fs from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import path from 'node:path';
import { lowContrast } from './contrast.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const [WEB, LANG = 'tr', WIDTH = '390', TEXT = '1', PORT = '8780', ONLY = '', THEME = 'light'] = process.argv.slice(2);
const APP = path.join(import.meta.dirname, '../../src/app');
const SAMPLE = { 'kapi/[id]': 'kapi/mk-79', 'kuran/[sure]': 'kuran/2', 'dua/[kategori]': 'dua/tavaf', 'hadis/[kitap]': 'hadis/1', 'yapi/[id]': 'yapi/haram' };

const files = fs.readdirSync(APP, { recursive: true }).map(String).filter((f) => f.endsWith('.tsx') && !/(^|\/)[_+]/.test(f));
const routes = files.map((f) => {
  const r = f.replace(/\.tsx$/, '').replace(/\([^)]*\)\//g, '').replace(/(^|\/)index$/, '');
  if (r.includes('[') && !SAMPLE[r]) throw new Error(`SAMPLE'a örnek ekleyin: ${r}`);
  return `/${SAMPLE[r] ?? r}`;
}).filter((r) => new RegExp(ONLY).test(r)).sort();

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  let f = path.join(WEB, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(WEB, 'index.html');
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] ?? 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
}).listen(Number(PORT));

/** Tarayıcıda çalışır: görünen yazıları ve düğmeleri ölçer. */
function inspect() {
  const shown = (el) => {
    const b = el.getBoundingClientRect();
    return b.width > 0 && b.height > 0 && getComputedStyle(el).visibility !== 'hidden' && !el.closest('[aria-hidden="true"], [style*="display: none"]');
  };
  const slides = (el) => {
    for (let p = el.parentElement; p; p = p.parentElement) if (/auto|scroll/.test(getComputedStyle(p).overflowX) && p.scrollWidth > p.clientWidth + 1) return true;
    return false;
  };
  const leaves = [...document.querySelectorAll('#root div, #root span')].filter((e) => !e.childElementCount && e.textContent.trim().length > 1 && shown(e));
  const pin = (el) => { const b = el.closest('[role="button"]'); return !!b && getComputedStyle(b).position === 'absolute'; };
  const brief = (list) => [...new Set(list.map((e) => (e.getAttribute('aria-label') || e.textContent).trim().replace(/\s+/g, ' ').slice(0, 46)))];
  const out = leaves.filter((e) => { const b = e.getBoundingClientRect(); return (b.right > innerWidth + 2 || b.left < -2) && !slides(e) && !pin(e) && !e.closest('svg'); });
  const cut = [...document.querySelectorAll('#root [dir="auto"]')].filter((e) => {
    if (!e.textContent.trim() || !shown(e)) return false;
    const s = getComputedStyle(e);
    return s.overflow === 'hidden' && s.position !== 'absolute' && (e.scrollWidth > e.clientWidth || e.scrollHeight > e.clientHeight + 4);
  });
  const range = document.createRange();
  const split = leaves.filter((e) => {
    const n = [...e.childNodes].find((x) => x.nodeType === 3);
    if (!n) return false;
    for (const m of n.data.matchAll(/[^\s\-–—/·.,:;…]{3,}/g)) {
      range.setStart(n, m.index);
      range.setEnd(n, m.index + m[0].length);
      const tops = [...range.getClientRects()].map((b) => b.top);
      if (tops.length > 1 && Math.max(...tops) - Math.min(...tops) > 4) return true;
    }
    return false;
  });
  const small = [...document.querySelectorAll('#root [role="button"], #root [role="switch"], #root [role="tab"], #root [role="radio"], #root [role="checkbox"]')]
    .filter((e) => { const b = e.getBoundingClientRect(); return shown(e) && !pin(e) && !e.closest('[inert]') && (b.height < 43 || b.width < 43); });
  const byState = '[role="radio"], [role="checkbox"], [role="switch"]';
  const mute = [...document.querySelectorAll(byState)].filter((e) => shown(e) && !e.hasAttribute('aria-checked') && e.tagName !== 'INPUT');
  const field = [...document.querySelectorAll('#root input, #root textarea')].filter((e) => shown(e) && e.type !== 'checkbox' && parseFloat(getComputedStyle(e).fontSize) < 16);
  return { mute: brief(mute), field: field.map((e) => e.getAttribute('aria-label') || e.placeholder || 'adsız'), count: leaves.length, out: brief(out), cut: brief(cut), split: brief(split), small: brief(small), texts: [...new Set(leaves.map((e) => e.textContent.trim()))] };
}

const browser = await chromium.launch({ args: ['--no-sandbox'], ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : null) });
const context = await browser.newContext({ viewport: { width: Number(WIDTH), height: 844 }, hasTouch: true, permissions: ['geolocation'], geolocation: { latitude: 21.42295, longitude: 39.82625, accuracy: 8 } });
const [mode, palette = 'kabe'] = THEME.split(':');
const theme = { mode, palette, text: Number(TEXT), arabic: 1, home: 'vakit', map3d: true, reduceMotion: true, haptics: true, swipeTabs: true, widget: 'dark', widgetClear: 40 };
await context.addInitScript(`if (!sessionStorage.getItem('ready')) {
  sessionStorage.setItem('ready', '1');
  localStorage.setItem('mataf.lang', '${LANG}');
  localStorage.setItem('theme:prefs', ${JSON.stringify(JSON.stringify(theme))});
}`);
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
