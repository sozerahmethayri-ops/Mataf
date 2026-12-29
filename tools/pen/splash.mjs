// Açılış ekranının resmi: Kâbe, uygulamadaki mürekkep çizgisiyle (src/services/ink.ts) ve suluboya lekesiyle.
// Kuşakta yazı yoktur (uydurma hat yazılmaz), baklava dizisi vardır. Saydam zemin: arkadaki parşömen rengi app.json'da.
// Koyu telefonda koyu mürekkep görünmesin diye çizim bir parşömen lekesinin üstünde durur (splash-icon-dark.png).
// Kullanım: npx tsx tools/pen/splash.mjs   (Playwright'ın Chromium'u gerekir)
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { inkStroke, rng, smooth } from '../../src/services/ink.ts';

const { chromium } = createRequire(import.meta.url)('playwright');
const SIZE = 800;

// Köşeler (512'lik çizimde): ön yüz A B E D, yan yüz B C F E. Çizim sonunda sağı sola çevrilir (aşağıda, `scale(-1 1)`):
// kapıya bakınca Hacerülesved köşesi soldadır ve kapı ona yakındır; öne gelen köşe odur
const A = [106, 112], B = [318, 104], C = [410, 114], D = [109, 366], E = [314, 397], F = [406, 348];
const mix = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
const front = (u, v) => mix(mix(A, B, u), mix(D, E, u), v);
const side = (u, v) => mix(mix(B, C, u), mix(E, F, u), v);

let seed = 11;
/** Elde çekilmiş düz çizgi: hafifçe titrer, ucu köşeyi `over` kadar geçer */
function pen(p, q, w, { over = 5, amp = 1.1, color = '#2C2118', op = 1 } = {}) {
  const rnd = rng((seed += 7));
  const len = Math.hypot(q[0] - p[0], q[1] - p[1]);
  const dx = (q[0] - p[0]) / len, dy = (q[1] - p[1]) / len;
  const a = [p[0] - dx * over * rnd(), p[1] - dy * over * rnd()], b = [q[0] + dx * over * rnd(), q[1] + dy * over * rnd()];
  const n = Math.max(3, Math.round(len / 22));
  const pts = Array.from({ length: n + 1 }, (_, i) => { const m = mix(a, b, i / n), k = (rnd() - 0.5) * 2 * amp; return [m[0] - dy * k, m[1] + dx * k]; });
  return `<path d="${inkStroke(pts, w, seed, 18)}" fill="${color}" opacity="${op}"/>`;
}
/** Suluboya lekesi: kenarı dalgalı, çizgiden biraz içeride kalan dolgu */
function wash(corners, color, { op = 1, rough = 2.2, inset = 1.5, gap = 14 } = {}) {
  const rnd = rng((seed += 13));
  const c = corners.reduce((s, p) => [s[0] + p[0] / corners.length, s[1] + p[1] / corners.length], [0, 0]);
  const pts = [];
  corners.forEach((p, i) => {
    const q = corners[(i + 1) % corners.length], n = Math.max(2, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / gap));
    for (let j = 0; j < n; j++) {
      const m = mix(p, q, j / n), d = Math.hypot(c[0] - m[0], c[1] - m[1]) || 1, k = inset + rnd() * rough;
      pts.push([m[0] + ((c[0] - m[0]) / d) * k, m[1] + ((c[1] - m[1]) / d) * k]);
    }
  });
  return `<path d="${smooth(pts, true)}" fill="${color}" opacity="${op}"/>`;
}
/** Yüzün üstünde fırça izleri: örtünün kıvrımı */
function strokes(face, n, color, op) {
  const rnd = rng((seed += 17));
  return Array.from({ length: n }, () => {
    const u = 0.03 + rnd() * 0.94, v = rnd() * 0.75, l = 0.12 + rnd() * 0.3;
    return pen(face(u, v), face(u + (rnd() - 0.5) * 0.01, Math.min(0.985, v + l)), 1.6 + rnd() * 3.4, { over: 0, amp: 0.7, color, op: op * (0.5 + rnd() * 0.5) });
  }).join('');
}

const BAND = [0.285, 0.37], DOOR = [0.63, 0.8, 0.55, 0.985];
const quad = (f, u0, u1, v0, v1) => [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)];
const band = (f, n) => {
  const [v0, v1] = BAND, m = (v0 + v1) / 2, h = (v1 - v0) * 0.3;
  const gems = Array.from({ length: n }, (_, i) => { const u = (i + 0.5) / n, w = 0.36 / n; return `<path d="M${f(u - w, m)}L${f(u, m - h)}L${f(u + w, m)}L${f(u, m + h)}Z" fill="none" stroke="#5A3A0C" stroke-width="1.5" stroke-linejoin="round"/>`; }).join('');
  return wash(quad(f, 0.004, 0.996, v0, v1), '#DDA63A', { rough: 1, inset: 0.4 }) + wash(quad(f, 0.05, 0.6, v0 + 0.012, m), '#F3CF72', { op: 0.55, rough: 1.4 }) + gems
    + pen(f(0, v0), f(1, v0), 1.7, { over: 2, amp: 0.6, color: '#5A3A0C' }) + pen(f(0, v1), f(1, v1), 1.7, { over: 2, amp: 0.6, color: '#5A3A0C' });
};
const door = () => {
  const [u0, u1, v0] = DOOR, v1 = 0.86, g = 0.018;
  const rows = 4, step = (v1 - v0 - g) / rows;
  const panels = Array.from({ length: rows }, (_, i) => quad(front, u0 + g, u1 - g, v0 + g + step * i, v0 + step * (i + 1))).map((q) => q.map((p, i) => pen(p, q[(i + 1) % 4], 1.2, { over: 0, amp: 0.4, color: '#5A3A0C' })).join('')).join('');
  const q = quad(front, u0, u1, v0, v1);
  return wash(q, '#DDA63A', { rough: 1, inset: 0 }) + wash(quad(front, u0 + 0.02, u0 + 0.1, v0 + 0.03, v1 - 0.03), '#F3CF72', { op: 0.6, rough: 1.5 }) + panels + q.map((p, i) => pen(p, q[(i + 1) % 4], 2, { over: 2, amp: 0.5 })).join('');
};
// Kâbe'nin dibindeki mermer basamak (şâzervân)
const low = (p, d) => [p[0], p[1] + d];
const step = [[D[0] - 5, D[1] + 1], [E[0], E[1] + 2], [F[0] + 6, F[1] + 1], low([F[0] + 6, F[1]], 9), low(E, 12), low([D[0] - 5, D[1]], 9)];

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${SIZE}" height="${SIZE}" viewBox="0 0 512 512"><g transform="translate(512 0) scale(-1 1)">
${wash([[54, 372], [150, 344], [420, 336], [470, 372], [430, 404], [330, 432], [180, 420], [84, 402]], '#D9BE8C', { op: 0.42, rough: 9 })}
${wash([[318, 412], [410, 362], [468, 372], [440, 396], [360, 424]], '#8C6B42', { op: 0.3, rough: 6 })}
${wash(step, '#FFF9EC', { rough: 0.8, inset: 0 })}
${wash([A, B, E, D], '#2A231D', { inset: 0.8 })}${strokes(front, 26, '#4B3F33', 0.5)}${strokes(front, 12, '#15110D', 0.6)}
${wash([B, C, F, E], '#1D1814', { inset: 0.8 })}${strokes(side, 9, '#3A3027', 0.5)}
${band(front, 11)}${band(side, 6)}${door()}
${[[step[0], step[1]], [step[1], step[2]], [step[5], step[4]], [step[4], step[3]], [step[0], step[5]], [step[2], step[3]]].map(([p, q]) => pen(p, q, 1.6, { over: 3 })).join('')}
${[[A, B], [B, C], [A, D], [C, F], [D, E], [E, F]].map(([p, q]) => pen(p, q, 3, { over: 9 }) + pen(p, q, 1.3, { over: 13, amp: 2.4, op: 0.75 })).join('')}
${pen(B, E, 1.6, { over: 0, color: '#6B5A48' })}
${[[62, 420, 150, 428], [196, 440, 300, 446], [356, 438, 452, 416], [44, 396, 84, 402]].map(([a, b, c, d]) => pen([a, b], [c, d], 1.4, { over: 0, amp: 1.6, color: '#8C6B42', op: 0.8 })).join('')}
</g></svg>`.replace(/M(\d[\d.]*),(\d[\d.]*)/g, 'M$1 $2').replace(/L(\d[\d.]*),(\d[\d.]*)/g, 'L$1 $2');

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: SIZE, height: SIZE } });
const render = async (body, path) => {
  await page.setContent(`<body style="margin:0;background:transparent">${body}</body>`);
  return page.screenshot({ path, omitBackground: true });
};
// Android 12+ açılış simgesini daire biçiminde keser (512'de yarıçap ~245): leke bunun içinde kalır
const round = (r, squash) => Array.from({ length: 9 }, (_, i) => [258 + r * Math.cos((i / 9) * Math.PI * 2), 262 + r * squash * Math.sin((i / 9) * Math.PI * 2)]);
const blot = wash(round(240, 0.92), '#D9C08C', { rough: 20, inset: -6, gap: 90 }) + wash(round(232, 0.9), '#F0E0BC', { rough: 22, inset: 2, gap: 90 });
await render(svg.replace(/(<svg[^>]*>)([^]*)(<\/svg>)/, `$1${blot}<g transform="translate(36 38) scale(0.86)">$2</g>$3`), 'assets/images/splash-icon-dark.png');
const png = await render(svg, 'assets/images/splash-icon.png');
// Küçük kopya: web'in açılış sayfası (tools/web-offline/splash.mjs) ve karşılama ekranı (src/app/hosgeldin.tsx). Lekesi web içindir
const webp = await page.evaluate(async (src) => {
  const img = new Image();
  img.src = src;
  await img.decode();
  const c = document.createElement('canvas');
  c.width = c.height = 320;
  const g = c.getContext('2d');
  g.imageSmoothingQuality = 'high';
  g.drawImage(img, 0, 0, 320, 320);
  return c.toDataURL('image/webp', 0.82).split(',')[1];
}, `data:image/png;base64,${png.toString('base64')}`);
writeFileSync('assets/images/kabe.webp', Buffer.from(webp, 'base64'));
writeFileSync('tools/web-offline/leke.svg', `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">${blot}</svg>\n`);
await browser.close();
