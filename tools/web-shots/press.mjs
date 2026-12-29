// Her ekranda görünen bütün düğme, sekme, şık ve anahtarlara basar; yakalanmayan hata, konsol hatası ya da boş kalan
// ekran arar. Açılan pencerenin düğmeleri de sıraya girer; yalnız sayısı değişen düğmelerin (kapı iğneleri) birine basılır.
//
// Kullanım (dört parçayı aynı anda çalıştır, her biri en çok ~80 sn; "süre doldu" yazan parçada kalan ekranlar için `ters`):
//   for i in 0 1 2 3; do node tools/web-shots/press.mjs /tmp/web tr $i/4 & done; wait
//   node tools/web-shots/press.mjs <klasör> [dil=tr] [parça=0/1] [tema=light] [genişlik=390] [ters]
import { once } from 'node:events';
import { createRequire } from 'node:module';

import { appRoutes, phone, serve } from './site.mjs';

const { chromium } = createRequire(import.meta.url)('playwright');
const [WEB, LANG = 'tr', SHARE = '0/1', THEME = 'light', WIDTH = '390', ORDER = ''] = process.argv.slice(2);
const [part, total] = SHARE.split('/').map(Number);
const routes = appRoutes().filter((_, i) => i % total === part);
if (ORDER) routes.reverse();

const server = serve(WEB, 0); // boş bir bağlantı noktası: aynı parça başka dilde ya da ters sırayla aynı anda çalışabilsin
await once(server, 'listening');
const PORT = server.address().port;
const browser = await chromium.launch({ args: ['--no-sandbox'], ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : null) });
const context = await phone(browser, { lang: LANG, width: WIDTH, theme: THEME });
await context.addInitScript(() => { window.open = () => null; }); // dış bağlantı ve telefon numarası açılmasın
const page = await context.newPage();
await page.route((u) => u.hostname !== 'localhost', (r) => r.abort());
const found = new Set();
let where = '', presses = 0;
page.on('pageerror', (e) => found.add(`${where}  HATA ${String(e).slice(0, 200)}`));
page.on('console', (m) => { if (m.type() === 'error' && !/ERR_|Failed to load|net::|status of|Not allowed to launch/.test(m.text())) found.add(`${where}  HATA ${m.text().slice(0, 200)}`); });

/** Tarayıcıda çalışır: basılabilir öğelerin adları; `label` verilirse o öğeye basar */
function buttons(label) {
  const list = [...document.querySelectorAll(['button', 'link', 'tab', 'radio', 'checkbox', 'switch'].map((r) => `[role="${r}"]`).join())].filter((e) => {
    const b = e.getBoundingClientRect();
    return b.width > 0 && b.height > 0 && getComputedStyle(e).visibility !== 'hidden' && e.getAttribute('aria-disabled') !== 'true' && !e.closest('[inert], [aria-hidden="true"], [style*="display: none"]');
  }).map((e) => ({ e, name: `${e.getAttribute('role')}: ${(e.getAttribute('aria-label') || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 50)}` }));
  if (!label) return list.map((x) => x.name);
  const hit = list.find((x) => x.name === label)?.e;
  if (!hit || (hit.tagName === 'A' && !hit.getAttribute('href')?.startsWith('/'))) return false;
  hit.click();
  return true;
}
// Ekran değişirken sayfa bağlamı bir an kaybolabilir: yeniden sor
const ask = async (f, arg) => {
  for (let i = 0; ; i++) try { return await page.evaluate(f, arg); } catch (e) { if (i > 3) throw e; await page.waitForTimeout(300); }
};
const open = async (route) => {
  await page.goto(`http://localhost:${PORT}${route}`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => document.querySelector('#root')?.innerText.length > 5, null, { timeout: 15000 }).catch(() => found.add(`${where}  BOŞ`));
  await page.waitForTimeout(350);
};
const kind = (name) => name.replace(/[0-9٠-٩:.,]+/g, '#');

const end = Date.now() + 75000;
for (const route of routes) {
  if (Date.now() >= end) { console.log(`süre doldu, bakılmayan: ${routes.slice(routes.indexOf(route)).join(' ')}`); break; }
  where = route;
  await open(route);
  const seen = new Set();
  for (let turn = 0; turn < 60; turn++) {
    const next = (await ask(buttons)).find((n) => !seen.has(kind(n)));
    if (!next) break;
    seen.add(kind(next));
    where = `${route} › ${next}`;
    const before = page.url();
    if (!(await ask(buttons, next))) continue;
    presses++;
    await page.waitForTimeout(100);
    if (!(await ask(() => document.querySelector('#root')?.innerText.trim().length ?? 0))) found.add(`${where}  BOŞ`);
    if (page.url() === before) continue;
    await page.waitForTimeout(120);
    await page.goBack({ waitUntil: 'commit', timeout: 1500 }).catch(() => undefined);
    await page.waitForTimeout(140);
    if (page.url() !== before) await open(route);
  }
}
await browser.close();
server.close();
console.log(`${LANG}, ${THEME}, parça ${SHARE}: ${routes.length} ekran, ${presses} dokunuş, ${found.size} bulgu`);
for (const x of found) console.log(`  ${x}`);
