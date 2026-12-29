/** Tarayıcıda çalışır (Chromium ve WebKit): görünen yazıları ve düğmeleri ölçer. Bulguların anlamı crawl.mjs'in başında. */
export function inspect() {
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
      // WebKit, satır başındaki kelimeye önceki satırın sonunda sıfır genişlikte bir kutu daha verir
      const tops = [...range.getClientRects()].filter((b) => b.width > 0.5).map((b) => b.top);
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
