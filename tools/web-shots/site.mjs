// crawl.mjs ve press.mjs'in ortak parçaları: ekran listesi, dışa aktarılmış klasörü sunan küçük sunucu, başlangıç kaydı.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const APP = path.join(import.meta.dirname, '../../src/app');
const SAMPLE = { 'kapi/[id]': 'kapi/mk-79', 'kuran/[sure]': 'kuran/2', 'dua/[kategori]': 'dua/tavaf', 'hadis/[kitap]': 'hadis/1', 'yapi/[id]': 'yapi/haram' };
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };

/** Bütün ekranların yolu, src/app'ten; yeni bir `[değişken]` yolu için SAMPLE'a örnek ekle */
export const appRoutes = () => fs.readdirSync(APP, { recursive: true }).map(String).filter((f) => f.endsWith('.tsx') && !/(^|\/)[_+]/.test(f)).map((f) => {
  const r = f.replace(/\.tsx$/, '').replace(/\([^)]*\)\//g, '').replace(/(^|\/)index$/, '');
  if (r.includes('[') && !SAMPLE[r]) throw new Error(`SAMPLE'a örnek ekleyin: ${r}`);
  return `/${SAMPLE[r] ?? r}`;
}).sort();

/** `head` verilirse index.html'in başına eklenir (WebKit'te sayfadan önce çalışacak betiğin tek yolu) */
export const serve = (web, port, head = '') => http.createServer((req, res) => {
  let f = path.join(web, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(web, 'index.html');
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] ?? 'application/octet-stream' });
  if (head && f.endsWith('index.html')) res.end(fs.readFileSync(f, 'utf8').replace('<head>', `<head><script>${head}</script>`));
  else fs.createReadStream(f).pipe(res);
}).listen(Number(port));

/** Mekke */
export const PLACE = { latitude: 21.42295, longitude: 39.82625, accuracy: 8 };

/** Sayfadan önce çalışan betik: dil ve görünüm ayarı; tema: light ya da dark, istenirse paletle (dark:gece) */
export const setup = ({ lang, text = 1, theme = 'light' }) => {
  const [mode, palette = 'kabe'] = theme.split(':');
  const prefs = { mode, palette, text: Number(text), arabic: 1, home: 'vakit', map3d: true, reduceMotion: true, haptics: true, swipeTabs: true, widget: 'dark', widgetClear: 40 };
  return `if (location.protocol === 'http:' && !sessionStorage.getItem('ready')) {
    sessionStorage.setItem('ready', '1');
    localStorage.setItem('mataf.lang', '${lang}');
    localStorage.setItem('theme:prefs', ${JSON.stringify(JSON.stringify(prefs))});
  }`;
};

/** Mekke'de duran telefon */
export async function phone(browser, { lang, width, text, theme }) {
  const context = await browser.newContext({ viewport: { width: Number(width), height: 844 }, hasTouch: true, permissions: ['geolocation'], geolocation: PLACE });
  await context.addInitScript(setup({ lang, text, theme }));
  return context;
}
