// Kalem çizimi (0.29.0): düz çizgi, kutu, halka ve simgeleri elle çizilmiş gibi gösteren çizgi üreteci.
// Bir çizgi tek kalınlıkta değildir: kalemin basıncı gibi yer yer incelir, hafifçe titrer, kapandığı yerde ucu taşar.
// Aynı tohum (seed) her zaman aynı çizgiyi verir; ekran yeniden çizilince çizgi oynamaz.
// React'sız; scripts/check-logic.ts'te test edilir. Çizen bileşenler: components/ink.tsx.

export type Pt = readonly [number, number];

/** 0–1 arası tohumlu rastgele sayı üreteci (mulberry32) */
export function rng(seed: number) {
  let a = (seed | 0) + 0x6d2b79f5;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
/** Yazıdan tohum (useId, simge adı) */
export function hash(s: string) {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
}

/** Yumuşak titreme: `step` pikselde bir yeni değer, arası kosinüsle; sonuç −1…1 */
function wobble(rnd: () => number, len: number, step: number) {
  const n = Math.max(2, Math.ceil(len / step) + 2);
  const v = Array.from({ length: n }, () => rnd() * 2 - 1);
  return (s: number) => {
    const x = Math.max(0, Math.min(n - 1.001, s / step));
    const i = Math.floor(x);
    const t = (1 - Math.cos((x - i) * Math.PI)) / 2;
    return v[i] * (1 - t) + v[i + 1] * t;
  };
}

const f1 = (n: number) => { const r = Math.round(n * 10) / 10; return Object.is(r, -0) ? '0' : String(r); };
const xy = (p: Pt) => `${f1(p[0])} ${f1(p[1])}`;

/** Noktalardan geçen yumuşak eğri: aradaki noktalar denetim, orta noktalar uç olur */
export function smooth(pts: readonly Pt[], closed = false): string {
  const n = pts.length;
  if (n < 2) return '';
  if (n === 2) return `M${xy(pts[0])}L${xy(pts[1])}`;
  const mid = (a: Pt, b: Pt): Pt => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  if (closed) {
    let d = `M${xy(mid(pts[n - 1], pts[0]))}`;
    for (let i = 0; i < n; i++) d += `Q${xy(pts[i])} ${xy(mid(pts[i], pts[(i + 1) % n]))}`;
    return `${d}Z`;
  }
  let d = `M${xy(pts[0])}`;
  for (let i = 1; i < n - 2; i++) d += `Q${xy(pts[i])} ${xy(mid(pts[i], pts[i + 1]))}`;
  return `${d}Q${xy(pts[n - 2])} ${xy(pts[n - 1])}`;
}

const lengths = (pts: readonly Pt[]) => {
  const s = [0];
  for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return s;
};

/**
 * Mürekkep çizgisi: noktaları izleyen, kalınlığı basınca göre değişen dolu şekil. `width` ortalama kalınlık (px),
 * `taper` uçlarda incelme payı (px).
 */
export function inkStroke(pts: readonly Pt[], width: number, seed = 1, taper = 14): string {
  if (pts.length < 2) return '';
  const s = lengths(pts);
  const total = s[s.length - 1] || 1;
  const press = wobble(rng(seed ^ 0x5bd1), total, 46);
  const tp = Math.min(taper, total / 3);
  const a: Pt[] = [];
  const b: Pt[] = [];
  for (let i = 0; i < pts.length; i++) {
    const p = pts[Math.max(0, i - 1)], q = pts[Math.min(pts.length - 1, i + 1)];
    const dx = q[0] - p[0], dy = q[1] - p[1];
    const l = Math.hypot(dx, dy) || 1;
    const end = Math.min(1, (0.22 + Math.min(s[i], total - s[i]) / (tp || 1)));
    const h = (width / 2) * (1 + 0.42 * press(s[i])) * end;
    a.push([pts[i][0] - (dy / l) * h, pts[i][1] + (dx / l) * h]);
    b.push([pts[i][0] + (dy / l) * h, pts[i][1] - (dx / l) * h]);
  }
  return smooth([...a, ...b.reverse()], true);
}

type RectOpts = {
  /** Titreme genliği (px) */
  amp?: number;
  /** Kenardan içeri pay (px) */
  inset?: number;
  /** Kapanışta taşma (px); 0 ise tam kapanır */
  over?: number;
};

/** Köşeleri yuvarlak kutunun çevresi: sol üstten başlar, saat yönünde döner; `over` kadar başlangıcı geçer */
export function rectPoints(w: number, h: number, r: number, seed: number, { amp = 0.9, inset = 1.5, over = 0 }: RectOpts = {}): Pt[] {
  const rnd = rng(seed);
  const x0 = inset, y0 = inset, x1 = Math.max(inset + 1, w - inset), y1 = Math.max(inset + 1, h - inset);
  const rr = Math.max(0, Math.min(r - inset / 2, (x1 - x0) / 2, (y1 - y0) / 2));
  const base: { p: Pt; n: Pt }[] = [];
  const side = (ax: number, ay: number, bx: number, by: number, n: Pt) => {
    const len = Math.hypot(bx - ax, by - ay);
    const k = Math.max(1, Math.round(len / 30));
    for (let i = 0; i < k; i++) base.push({ p: [ax + ((bx - ax) * i) / k, ay + ((by - ay) * i) / k], n });
  };
  const corner = (cx: number, cy: number, a0: number) => {
    const k = rr < 3 ? 1 : Math.max(2, Math.round((rr * Math.PI) / 2 / 7)); // yaklaşık 7 pikselde bir nokta
    for (let i = 0; i < k; i++) {
      const a = a0 + ((Math.PI / 2) * i) / k;
      base.push({ p: [cx + rr * Math.cos(a), cy + rr * Math.sin(a)], n: [Math.cos(a), Math.sin(a)] });
    }
  };
  side(x0 + rr, y0, x1 - rr, y0, [0, -1]);
  corner(x1 - rr, y0 + rr, -Math.PI / 2);
  side(x1, y0 + rr, x1, y1 - rr, [1, 0]);
  corner(x1 - rr, y1 - rr, 0);
  side(x1 - rr, y1, x0 + rr, y1, [0, 1]);
  corner(x0 + rr, y1 - rr, Math.PI / 2);
  side(x0, y1 - rr, x0, y0 + rr, [-1, 0]);
  corner(x0 + rr, y0 + rr, Math.PI);
  const s = lengths(base.map((b) => b.p));
  const total = s[s.length - 1] + 30;
  const slow = wobble(rnd, total, 90), quick = wobble(rnd, total, 26);
  // Titreme içeri doğru: çizgi kutunun dışına taşıp kesilmesin
  const at = (i: number, extra = 0): Pt => {
    const { p, n } = base[i];
    const d = -amp * (0.55 + 0.75 * slow(s[i]) + 0.25 * quick(s[i])) - extra;
    return [p[0] + n[0] * d, p[1] + n[1] * d];
  };
  const out = base.map((_, i) => at(i));
  if (over > 0) {
    out.push(at(0, amp * 0.9));
    for (let i = 1; i < base.length && s[i] <= over; i++) out.push(at(i, amp * (0.9 + s[i] / over)));
  }
  return out;
}

/** Elle çizilmiş oval (seçili öğenin çevresi): ucu başlangıcının üstünden geçer. `n` büyüdükçe köşelere yaklaşır */
export function ovalPoints(w: number, h: number, seed: number, { inset = 2.5, n = 2.5, turns = 1.06 }: { inset?: number; n?: number; turns?: number } = {}): Pt[] {
  const rnd = rng(seed);
  const cx = w / 2, cy = h / 2;
  const a = Math.max(2, w / 2 - inset), b = Math.max(2, h / 2 - inset);
  const k = Math.max(18, Math.min(44, Math.round((a + b) / 5)));
  const wob = wobble(rnd, k * turns, 5);
  const start = Math.PI * (1.08 + rnd() * 0.12);
  const out: Pt[] = [];
  for (let i = 0; i <= Math.round(k * turns); i++) {
    const t = start + (i / k) * Math.PI * 2;
    const c = Math.cos(t), s = Math.sin(t);
    // Elin kayması pikselle sınırlı: geniş kutuda orana göre daralan halka yazının üstünden geçiyordu
    const near = (r: number) => r - Math.max(0, Math.min(0.045 * r, 2) * wob(i) + (Math.min(0.05 * r, 2.5) * i) / k);
    out.push([cx + Math.sign(c) * Math.abs(c) ** (2 / n) * near(a), cy + Math.sign(s) * Math.abs(s) ** (2 / n) * near(b)]);
  }
  return out;
}

/** Fosforlu kalem lekesi: kenarları dalgalı dolu yama */
export function markPath(w: number, h: number, seed: number, r = h * 0.42): string {
  const base = rectPoints(w, h, Math.min(r, h / 2), seed, { amp: 0, inset: 1.5 });
  const rnd = rng(seed ^ 0x77);
  const cx = w / 2, cy = h / 2;
  const dense: Pt[] = [];
  for (let i = 0; i < base.length; i++) {
    const p = base[i], q = base[(i + 1) % base.length];
    const k = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / 11));
    for (let j = 0; j < k; j++) dense.push([p[0] + ((q[0] - p[0]) * j) / k, p[1] + ((q[1] - p[1]) * j) / k]);
  }
  return smooth(dense.map(([x, y], i): Pt => {
    const dx = cx - x, dy = cy - y, l = Math.hypot(dx, dy) || 1;
    const d = (i % 2 ? 0.2 : 1.5) + rnd() * 1.4;
    return [x + (dx / l) * d, y + (dy / l) * d];
  }), true);
}

/** Dolgu lekesi: çizginin biraz içinde, ondan bağımsız titreyen kapalı şekil (boya çizgiyle tam örtüşmez) */
export const washPath = (w: number, h: number, r: number, seed: number, inset = 2) => smooth(rectPoints(w, h, r, seed ^ 0x2f, { amp: 0.8, inset }), true);

/** Kutunun mürekkep çerçevesi */
export const framePath = (w: number, h: number, r: number, seed: number, width = 1.3) =>
  inkStroke(rectPoints(w, h, r, seed, { amp: 0.8, inset: 1 + width / 2, over: Math.min(26, w / 6) }), width, seed);

/** Seçili öğenin çevresindeki halka */
export const ringPath = (w: number, h: number, seed: number, width = 1.9) => inkStroke(ovalPoints(w, h, seed, { inset: width + 1, n: h > 50 ? 3.8 : 2.5 }), width, seed, 22);

/** Kalem tiki (24 birimlik kutuda) */
export const TICK = inkStroke([[3.2, 12.6], [5.2, 14.2], [7.2, 16.4], [8.9, 19], [10.2, 16.4], [12.6, 12], [15.8, 7.6], [18.6, 4.8], [21.2, 2.8]], 2.5, 5, 7);
/** Kalem çarpısı (24 birimlik kutuda) */
export const CROSS = inkStroke([[5, 5.4], [9.4, 9.2], [14.2, 14], [19, 19.2]], 2.4, 9, 5) + inkStroke([[19.2, 4.8], [14.6, 9.6], [9.8, 14.2], [4.8, 19]], 2.4, 4, 5);

/** Ayırıcı çizgi: 300 birim genişlikte, 4 yükseklikte; yalnız yana doğru esnetilir */
export const LINES: readonly string[] = [1, 2, 3, 4].map((k) => {
  const rnd = rng(k * 97);
  const w = wobble(rnd, 300, 62);
  return inkStroke(Array.from({ length: 13 }, (_, i): Pt => [i * 25, 2 + w(i * 25) * 0.7]), 1.05, k * 31, 40);
});

// ── SVG yolunu elde çizilmiş hâle getirme (simgeler) ──

type Cmd = { c: string; a: number[] };
const ARGS: Record<string, number> = { M: 2, L: 2, H: 1, V: 1, C: 6, S: 4, Q: 4, T: 2, A: 7, Z: 0 };

/** SVG yol dizesini komutlara ayırır; "a2 2 0 0 0 1.7 3h17" gibi sıkışık yazımı da okur */
export function parsePath(d: string): Cmd[] {
  const out: Cmd[] = [];
  let i = 0;
  const skip = () => { while (i < d.length && /[\s,]/.test(d[i])) i++; };
  const num = () => { skip(); const m = /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?/i.exec(d.slice(i, i + 24)); if (!m) return null; i += m[0].length; return Number(m[0]); };
  const flag = () => { skip(); const f = d[i]; if (f !== '0' && f !== '1') return null; i++; return Number(f); };
  let c = '';
  while (true) {
    skip();
    if (i >= d.length) return out;
    if (/[a-z]/i.test(d[i])) c = d[i++];
    else if (c === 'M') c = 'L';
    else if (c === 'm') c = 'l';
    const n = ARGS[c.toUpperCase()];
    if (n === undefined) throw new Error(`Bilinmeyen yol komutu: ${c}`);
    const a: number[] = [];
    for (let k = 0; k < n; k++) {
      const v = n === 7 && (k === 3 || k === 4) ? flag() : num();
      if (v === null) throw new Error(`Eksik sayı: ${d.slice(Math.max(0, i - 12), i + 6)}`);
      a.push(v);
    }
    out.push({ c, a });
  }
}

/** Yolu alt yollara ayrılmış noktalara çevirir (eğriler `step` birimde bir örneklenir) */
export function samplePath(d: string, step = 2): { pts: Pt[]; closed: boolean }[] {
  const out: { pts: Pt[]; closed: boolean }[] = [];
  let cur: { pts: Pt[]; closed: boolean } | null = null;
  let x = 0, y = 0, sx = 0, sy = 0, px = 0, py = 0, prev = '';
  const go = (nx: number, ny: number) => { if (!cur) out.push((cur = { pts: [[x, y]], closed: false })); cur.pts.push([nx, ny]); x = nx; y = ny; };
  const line = (nx: number, ny: number) => {
    const ox = x, oy = y;
    const k = Math.max(1, Math.round(Math.hypot(nx - ox, ny - oy) / (step * 2)));
    for (let j = 1; j <= k; j++) go(ox + ((nx - ox) * j) / k, oy + ((ny - oy) * j) / k);
  };
  const curve = (at: (t: number) => Pt, size: number) => {
    const k = Math.max(2, Math.round(size / step));
    for (let j = 1; j <= k; j++) { const p = at(j / k); go(p[0], p[1]); }
  };
  for (const { c, a } of parsePath(d)) {
    const up = c.toUpperCase();
    const rel = c !== up;
    const ox = x, oy = y;
    const X = (v: number) => (rel ? ox + v : v), Y = (v: number) => (rel ? oy + v : v);
    if (up === 'M') { cur = null; x = X(a[0]); y = Y(a[1]); sx = x; sy = y; }
    else if (up === 'Z') { if (cur) { if (Math.hypot(x - sx, y - sy) > 0.05) line(sx, sy); (cur as { closed: boolean }).closed = true; } cur = null; x = sx; y = sy; }
    else if (up === 'L') line(X(a[0]), Y(a[1]));
    else if (up === 'H') line(X(a[0]), y);
    else if (up === 'V') line(x, Y(a[0]));
    else if (up === 'C' || up === 'S') {
      const s = up === 'S';
      const c1: Pt = s ? (/[CS]/.test(prev) ? [2 * ox - px, 2 * oy - py] : [ox, oy]) : [X(a[0]), Y(a[1])];
      const o = s ? 0 : 2;
      const c2: Pt = [X(a[o]), Y(a[o + 1])], e: Pt = [X(a[o + 2]), Y(a[o + 3])];
      const size = Math.hypot(c1[0] - ox, c1[1] - oy) + Math.hypot(c2[0] - c1[0], c2[1] - c1[1]) + Math.hypot(e[0] - c2[0], e[1] - c2[1]);
      curve((t) => { const u = 1 - t; const m = (i: 0 | 1, q: number) => u * u * u * q + 3 * u * u * t * c1[i] + 3 * u * t * t * c2[i] + t * t * t * e[i]; return [m(0, ox), m(1, oy)]; }, size);
      px = c2[0]; py = c2[1];
    } else if (up === 'Q' || up === 'T') {
      const c1: Pt = up === 'T' ? (/[QT]/.test(prev) ? [2 * ox - px, 2 * oy - py] : [ox, oy]) : [X(a[0]), Y(a[1])];
      const o = up === 'T' ? 0 : 2;
      const e: Pt = [X(a[o]), Y(a[o + 1])];
      curve((t) => { const u = 1 - t; const m = (i: 0 | 1, q: number) => u * u * q + 2 * u * t * c1[i] + t * t * e[i]; return [m(0, ox), m(1, oy)]; }, Math.hypot(c1[0] - ox, c1[1] - oy) + Math.hypot(e[0] - c1[0], e[1] - c1[1]));
      px = c1[0]; py = c1[1];
    } else if (up === 'A') {
      const [rx0, ry0, rot, large, sweep] = a;
      const ex = X(a[5]), ey = Y(a[6]);
      const ph = (rot * Math.PI) / 180, cp = Math.cos(ph), sp = Math.sin(ph);
      const mx = (cp * (ox - ex)) / 2 + (sp * (oy - ey)) / 2, my = (-sp * (ox - ex)) / 2 + (cp * (oy - ey)) / 2;
      const grow = Math.sqrt(Math.max(1, (mx / rx0) ** 2 + (my / ry0) ** 2));
      const rx = Math.abs(rx0) * grow, ry = Math.abs(ry0) * grow;
      const den = (rx * my) ** 2 + (ry * mx) ** 2;
      const co = (large === sweep ? -1 : 1) * Math.sqrt(Math.max(0, ((rx * ry) ** 2 - den) / (den || 1)));
      const cxp = (co * rx * my) / ry, cyp = (-co * ry * mx) / rx;
      const cx = cp * cxp - sp * cyp + (ox + ex) / 2, cy = sp * cxp + cp * cyp + (oy + ey) / 2;
      const a0 = Math.atan2((my - cyp) / ry, (mx - cxp) / rx);
      let da = Math.atan2((-my - cyp) / ry, (-mx - cxp) / rx) - a0;
      if (sweep && da < 0) da += Math.PI * 2;
      if (!sweep && da > 0) da -= Math.PI * 2;
      curve((t) => { const g = a0 + da * t; const ux = rx * Math.cos(g), uy = ry * Math.sin(g); return [cx + cp * ux - sp * uy, cy + sp * ux + cp * uy]; }, Math.abs(da) * Math.max(rx, ry));
    }
    prev = up;
  }
  return out;
}

/** Bir SVG yolunu elde çizilmiş gibi titretir; kısa çizgiler ve noktalar bozulmaz */
export function roughPath(d: string, amp = 0.32, seed = 1): string {
  const rnd = rng(seed);
  return samplePath(d).map(({ pts, closed }) => {
    const s = lengths(pts);
    const total = s[s.length - 1];
    if (total < 1.5) return `M${xy(pts[0])}L${xy(pts[pts.length - 1])}`;
    const wx = wobble(rnd, total + 8, 5.5), wy = wobble(rnd, total + 8, 5.5);
    const k = Math.min(1, total / 9) * amp;
    // Köşeler köşe kalsın: yön sert dönüyorsa eğri değil düz geçilir
    const q = pts.map((p, i): Pt => [p[0] + wx(s[i]) * k, p[1] + wy(s[i]) * k]);
    if (closed) q[q.length - 1] = [q[0][0] + (rnd() - 0.5) * k, q[0][1] + (rnd() - 0.5) * k];
    let out = `M${xy2(q[0])}`;
    for (let i = 1; i < q.length; i++) {
      const last = i === q.length - 1;
      const sharp = last || turn(pts[i - 1], pts[i], pts[i + 1]) > 0.6;
      if (sharp) out += `L${xy2(q[i])}`;
      else { const m: Pt = [(q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2]; out += `Q${xy2(q[i])} ${xy2(m)}`; }
    }
    return out;
  }).join('');
}
const f2 = (n: number) => { const r = Math.round(n * 100) / 100; return Object.is(r, -0) ? '0' : String(r); };
const xy2 = (p: Pt) => `${f2(p[0])} ${f2(p[1])}`;
/** İki parça arasındaki dönüş (radyan) */
function turn(a: Pt, b: Pt, c: Pt) {
  const d = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]);
  return Math.abs(Math.atan2(Math.sin(d), Math.cos(d)));
}
