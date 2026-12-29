// Uygun fotoğrafı bulunamayan yapının 3B modelinin görüntüsünü alır (0.30.0: Edirne Selimiye, selimiye.html); draw.py bu
// görüntüyü öbür yapıların fotoğrafı gibi çizime çevirir. Kullanım (depo kökünden, <iş> boş bir geçici klasör):
//   npm install --no-save --prefix <iş> three@0.170.0
//   node tools/pen/model.mjs selimiye <iş>/node_modules/three/build/three.module.js <iş>/foto
//   python3 -I tools/pen/draw.py <iş>/foto assets/cizim selimiye
import { Buffer } from 'node:buffer';
import { createReadStream, mkdirSync, writeFileSync } from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const [id, three, out] = process.argv.slice(2);
const files = { '/': [path.join(path.dirname(fileURLToPath(import.meta.url)), `${id}.html`), 'text/html'], '/three.module.js': [three, 'text/javascript'] };
const server = http.createServer((q, r) => {
  const f = files[q.url];
  if (!f) { r.writeHead(404).end(); return; }
  r.writeHead(200, { 'Content-Type': f[1] });
  createReadStream(f[0]).pipe(r);
}).listen(0, '127.0.0.1');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1372 } });
page.on('pageerror', (e) => console.error('hata:', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/`);
await page.waitForFunction(() => window.resim, null, { timeout: 120000 });
mkdirSync(out, { recursive: true });
writeFileSync(path.join(out, `${id}.jpg`), Buffer.from((await page.evaluate(() => window.resim)).split(',')[1], 'base64'));
await browser.close();
server.close();
console.log(path.join(out, `${id}.jpg`));
