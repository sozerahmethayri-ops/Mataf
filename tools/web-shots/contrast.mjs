// Ekrandaki yazıların zeminiyle kontrastını ekran görüntüsünün gerçek piksellerinden ölçer (crawl.mjs kullanır).
// Renk belirteçlerinin testi (check-logic.ts) tek tek çiftleri dener; bu, zemini unutulmuş pencereyi ve saydamlaştırılmış yazıyı da yakalar.
// Sınır WCAG AA: 4,5; büyük yazıda (24 px, kalınsa 18,6 px) ve simgede 3. Pasif düğmeler sayılmaz.

/** Tarayıcıda çalışır: görünen yazıların yeri, rengi ve üst öğelerden gelen saydamlığı */
function collect() {
  const out = [], seen = new Set();
  // Dokunmayı geçiren kutular da (haritanın ölçeği) altındakini örter: ölçüm süresince onlar da bulunsun
  const force = document.head.appendChild(Object.assign(document.createElement('style'), { textContent: ':root:root:root * { pointer-events: auto !important; }' }));
  const painted = (e) => {
    const s = getComputedStyle(e);
    return s.opacity !== '0' && (e instanceof SVGGeometryElement || e.tagName === 'IMG' || s.backgroundImage !== 'none' || !/^(transparent|rgba\(.*, 0\))$/.test(s.backgroundColor));
  };
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const node = walk.currentNode, el = node.parentElement;
    if (!node.textContent.trim() || !el || seen.has(el) || /^(SCRIPT|STYLE|NOSCRIPT)$/.test(el.tagName) || el.closest('[aria-disabled="true"]')) continue;
    seen.add(el);
    const css = getComputedStyle(el), range = document.createRange();
    range.selectNodeContents(node);
    const b = range.getClientRects()[0];
    if (css.visibility === 'hidden' || !b || b.width < 3 || b.height < 5 || b.left < 0 || b.top < 0 || b.right > innerWidth || b.bottom > innerHeight) continue;
    const svg = el.closest('svg');
    const own = (e) => el.contains(e) || e.contains(el) || (svg && svg === e.closest('svg'));
    // Ortasından ya da iki ucundan biri başka bir şeyin altında kalmış
    if (![0.1, 0.5, 0.9].every((k) => {
      const top = document.elementsFromPoint(b.left + b.width * k, b.top + b.height * k).find((e) => own(e) || painted(e));
      return top && own(top);
    })) continue;
    let alpha = 1;
    for (let p = el; p; p = p.parentElement) alpha *= Number(getComputedStyle(p).opacity);
    out.push({ text: node.textContent.trim().slice(0, 40), color: svg ? css.fill : css.color, alpha, size: parseFloat(css.fontSize), bold: Number(css.fontWeight) >= 700, box: [b.left, b.top, b.width, b.height] });
  }
  // Simgeler (Icon.tsx: 24'lük çizim alanı, tek renk)
  for (const svg of document.querySelectorAll('svg[viewBox="0 0 24 24"]')) {
    const b = svg.getBoundingClientRect(), shape = svg.querySelector('path, circle, rect, line, polyline');
    if (!shape || b.width < 10 || b.left < 0 || b.top < 0 || b.right > innerWidth || b.bottom > innerHeight || svg.closest('[aria-disabled="true"], [aria-hidden="true"], [style*="display: none"]')) continue;
    const top = document.elementsFromPoint(b.left + b.width / 2, b.top + b.height / 2).find((e) => svg.contains(e) || e.contains(svg) || painted(e));
    if (!top || !(svg.contains(top) || top.contains(svg))) continue;
    const css = getComputedStyle(shape);
    let alpha = 1;
    for (let p = svg; p; p = p.parentElement) alpha *= Number(getComputedStyle(p).opacity);
    const near = svg.closest('[aria-label]')?.getAttribute('aria-label') ?? svg.parentElement?.parentElement?.innerText ?? '';
    out.push({ text: `simge: ${near.trim().replace(/\s+/g, ' ').slice(0, 30)}`, color: css.stroke !== 'none' ? css.stroke : css.fill, alpha, icon: true, box: [b.left, b.top, b.width, b.height] });
  }
  force.remove();
  return out;
}

/** Tarayıcıda çalışır: yazının kapladığı kutuda en çok görülen renk zemindir */
async function measure({ png, items }) {
  const img = new Image();
  img.src = `data:image/png;base64,${png}`;
  await img.decode();
  const canvas = Object.assign(document.createElement('canvas'), { width: img.width, height: img.height });
  const g = canvas.getContext('2d', { willReadFrequently: true });
  g.drawImage(img, 0, 0);
  const lin = (v) => (v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
  const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const low = [];
  for (const it of items) {
    const c = (it.color.match(/[\d.]+/g) ?? []).map(Number);
    if (c.length < 3) continue;
    const [x, y, w, h] = it.box;
    const d = g.getImageData(Math.max(0, Math.floor(x - 1)), Math.floor(y), Math.ceil(w + 2), Math.ceil(h)).data;
    const bins = new Map();
    for (let i = 0; i < d.length; i += 4) {
      const key = (d[i] >> 4) * 256 + (d[i + 1] >> 4) * 16 + (d[i + 2] >> 4), v = bins.get(key) ?? [0, 0, 0, 0];
      v[0] += 1; v[1] += d[i]; v[2] += d[i + 1]; v[3] += d[i + 2];
      bins.set(key, v);
    }
    const [n, ...sum] = [...bins.values()].sort((p, q) => q[0] - p[0])[0];
    const bg = sum.map((v) => v / n), a = (c[3] ?? 1) * it.alpha;
    const l1 = lum(bg.map((v, i) => c[i] * a + v * (1 - a))), l2 = lum(bg);
    const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    if (ratio < (it.icon || it.size >= 24 || (it.bold && it.size >= 18.6) ? 3 : 4.5)) low.push(`${it.text} (${ratio.toFixed(2)})`);
  }
  return low;
}

/** Kontrastı yetersiz yazılar; `lab` aynı tarayıcıda boş bir sayfa */
export async function lowContrast(page, lab) {
  const items = await page.evaluate(collect);
  const png = (await page.screenshot({ scale: 'css' })).toString('base64');
  return lab.evaluate(measure, { png, items });
}
