// crawl.mjs'in taraması iPhone'un tarayıcı motorunda (WebKit; Linux sürümü WebKitGTK) ve her ekranın görüntüsü.
// Safari'nin kendisi değildir: ses okuma, pusula ve yüklü yazılar farklıdır; düzen, çizim ve JS hatası için bakılır.
//
// Kurulum (bir kez, ~30 sn):
//   V=2.44.0-2; apt-get update && apt-get install -y --no-install-recommends --allow-downgrades xvfb webkit2gtk-driver=$V \
//     libwebkit2gtk-4.1-0=$V libjavascriptcoregtk-4.1-0=$V libwebkitgtk-6.0-4=$V libjavascriptcoregtk-6.0-1=$V
//   2.44 (Safari 17.4 dolayı) bilerek: 2.52'nin Linux çizimi Arapça noktaları ve harekeleri satır çizgisine indiriyor.
// Kullanım (parçaları aynı anda çalıştır, her biri ~30 sn):
//   for i in 0 1 2; do node tools/web-shots/webkit.mjs /tmp/web /tmp/wk tr 390 1 light $i/3 & done; wait
//   node tools/web-shots/webkit.mjs <klasör> <görüntü klasörü> [dil=tr] [genişlik=390] [yazı=1] [tema=light] [parça=0/1] [yalnız=düzenli ifade]
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

import { inspect } from './inspect.mjs';
import { appRoutes, PLACE, serve, setup } from './site.mjs';

const [WEB, OUT, LANG = 'tr', WIDTH = '390', TEXT = '1', THEME = 'light', SHARE = '0/1', ONLY = ''] = process.argv.slice(2);
const [part, total] = SHARE.split('/').map(Number);
const HEIGHT = 844, PORT = 8950 + part, DRIVER = 4600 + part, DISPLAY = `:${90 + part}`;
const MINI = '/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser';
const routes = appRoutes().filter((r) => new RegExp(ONLY).test(r)).filter((_, i) => i % total === part);
const nap = (ms) => new Promise((r) => { setTimeout(r, ms); });

// Hatalar sayfada toplanır (WebDriver konsolu vermez); WebKitGTK'da konum izni penceresi açılmadığı için konum da burada
const HEAD = `${setup({ lang: LANG, text: TEXT, theme: THEME })}
  window.__errs = [];
  addEventListener('error', (e) => { if (e.message) __errs.push(e.message); }, true);
  addEventListener('unhandledrejection', (e) => __errs.push(String(e.reason && e.reason.message || e.reason)));
  const log = console.error; console.error = (...a) => { __errs.push(a.map(String).join(' ')); log(...a); };
  const here = { coords: ${JSON.stringify(PLACE)}, get timestamp() { return Date.now(); } };
  const tell = (ok) => { setTimeout(() => ok(here), 20); return 1; };
  Object.defineProperty(navigator, 'geolocation', { value: { getCurrentPosition: tell, watchPosition: tell, clearWatch() {} } });`;

const home = fs.mkdtempSync(path.join(os.tmpdir(), 'webkit-'));
fs.mkdirSync(`${home}/.config/gtk-3.0`, { recursive: true });
// Araç çubuğu pencereyi telefondan geniş tutmasın
fs.writeFileSync(`${home}/.config/gtk-3.0/gtk.css`, 'toolbar, toolbar *, entry, button { min-width: 0; min-height: 0; padding: 0; margin: 0; border-width: 0; font-size: 1px; }');
fs.mkdirSync(OUT, { recursive: true });
const env = { ...process.env, DISPLAY, HOME: home, XDG_CONFIG_HOME: `${home}/.config`, GDK_BACKEND: 'x11', LIBGL_ALWAYS_SOFTWARE: '1', NO_AT_BRIDGE: '1' };
const jobs = [spawn('Xvfb', [DISPLAY, '-screen', '0', `${Number(WIDTH) + 200}x${HEIGHT + 400}x24`, '-nolisten', 'tcp'], { stdio: 'ignore' })];
await nap(600);
jobs.push(spawn('WebKitWebDriver', [`--port=${DRIVER}`], { env, stdio: 'ignore' }));
const server = serve(WEB, PORT, HEAD);

const call = async (method, at, body) => {
  const r = await fetch(`http://127.0.0.1:${DRIVER}${at}`, { method, body: body && JSON.stringify(body), signal: AbortSignal.timeout(25000) });
  const { value } = await r.json();
  if (value?.error) throw new Error(`${at.split('/').slice(3).join('/')}: ${value.error} ${value.message}`);
  return value;
};
const until = async (f, ms) => { for (const end = Date.now() + ms; Date.now() < end; await nap(120)) { const v = await f().catch(() => null); if (v) return v; } return null; };
const found = new Map();
const note = (route, kind, text) => { const k = `${route}  ${kind}`; found.set(k, [...new Set([...(found.get(k) ?? []), text])]); };

let session = '';
try {
  if (!await until(() => call('GET', '/status'), 6000)) throw new Error('WebKitWebDriver açılmadı; kurulum dosyanın başında');
  // Dışarıya istek gitmez: vekil kapalı bir kapı, yalnız localhost doğrudan
  const args = ['--automation', '--proxy=http://127.0.0.1:9', '--ignore-host=localhost'];
  const s = await call('POST', '/session', { capabilities: { alwaysMatch: { browserName: 'MiniBrowser', pageLoadStrategy: 'none', 'webkitgtk:browserOptions': { binary: MINI, args } } } });
  session = `/session/${s.sessionId}`;
  const js = (f, ...a) => call('POST', `${session}/execute/sync`, { script: `return (${f})(...arguments)`, args: a });
  await call('POST', `${session}/url`, { url: `http://localhost:${PORT}/vakitler` });
  let ask = [Number(WIDTH), HEIGHT];
  for (let i = 0; i < 2; i++) {
    await call('POST', `${session}/window/rect`, { width: ask[0], height: ask[1] });
    await nap(300);
    const got = await js(() => [innerWidth, innerHeight]);
    ask = [ask[0] + Number(WIDTH) - got[0], ask[1] + HEIGHT - got[1]];
  }
  if (!await until(() => js(() => document.querySelector('#root')?.innerText.length > 20), 20000)) throw new Error('uygulama açılmadı');
  for (const route of routes) {
    await js((r) => { history.pushState(null, '', r); dispatchEvent(new PopStateEvent('popstate')); }, route);
    await until(() => js(() => [...document.querySelectorAll('#root [dir="auto"]')].some((e) => e.offsetParent && !e.closest('[aria-hidden="true"], [style*="display: none"]'))), 4000);
    await nap(500);
    const o = await js(inspect);
    if (!o.count) note(route, 'BOŞ', 'yazı yok');
    for (const [kind, list] of Object.entries({ TAŞAN: o.out, KESİK: o.cut, BÖLÜK: o.split, KÜÇÜK: o.small, SESSİZ: o.mute, ALAN: o.field })) for (const x of list) note(route, kind, x);
    for (const e of await js(() => window.__errs.splice(0))) if (!/Load failed|Failed to load|access control|Could not connect|status of|SpeechSynthesis/.test(e)) note(route, 'HATA', e.slice(0, 200));
    fs.writeFileSync(path.join(OUT, `${route.slice(1).replace(/\W+/g, '_') || 'ana'}.png`), await call('GET', `${session}/screenshot`), 'base64');
  }
  console.log(`WebKit ${s.capabilities.browserVersion}, ${LANG}, ${await js(() => innerWidth)} px, yazı ${TEXT}, ${THEME}, parça ${SHARE}: ${routes.length} ekran, ${found.size} bulgu`);
  for (const [k, list] of found) console.log(`  ${k}: ${list.slice(0, 8).join(' | ')}${list.length > 8 ? ` … (${list.length})` : ''}`);
} catch (e) {
  console.log(`HATA (parça ${SHARE}): ${e.message}`);
  process.exitCode = 1;
} finally {
  if (session) await call('DELETE', session).catch(() => undefined);
  for (const j of jobs.reverse()) j.kill();
  server.close();
  server.closeAllConnections();
  fs.rmSync(home, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
