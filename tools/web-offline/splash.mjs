// Web sürümünün (iPhone) açılış sayfası (0.29.0): kodlar inene kadar boş beyaz sayfa yerine kâğıt, Kâbe çizimi ve ne
// olduğunu söyleyen tek satır. Uygulama ilk çiziminde #root'un içini temizler, bu sayfa kendiliğinden gider. Renkler
// kullanıcının paletinden ve temasından, dil uygulamadaki kuralla (src/i18n: seçim, yoksa telefonun dili, o da yoksa
// İngilizce). Sayfa kodlardan önce çalıştığı için eski tarayıcıların da bildiği sözdizimiyle yazılır.
import { readFileSync } from 'node:fs';

import { PALETTES, colorsFor } from '../../src/constants/theme.ts';

const TEXT = {
  tr: ['Açılıyor…', 'İlk açılışta uygulama iniyor; internet yavaşsa biraz sürer. Sonraki açılışlarda internet gerekmez.', 'Uygulama açılamadı. İnternetinizi denetleyip yeniden deneyin.', 'Tekrar dene'],
  en: ['Opening…', 'The app downloads the first time, which takes a while on a slow connection. After that it opens without internet.', 'Could not open the app. Check your internet and try again.', 'Retry'],
  ar: ['جارٍ الفتح…', 'يُنزَّل التطبيق عند الفتح لأول مرة، ويستغرق ذلك بعض الوقت إن كان الإنترنت بطيئًا. بعدها يُفتح دون إنترنت.', 'تعذّر فتح التطبيق. تحقّق من الإنترنت ثم أعد المحاولة.', 'أعد المحاولة'],
};
/** Bu süreden sonra ilk açılışın neden uzadığı yazılır (ms) */
const SLOW = 7000;

const CSS = `
body{background:var(--bg,#FBF0D5)}
#acilis{margin:auto;padding:24px;max-width:320px;display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center;font:17px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink,#2C2018)}
#acilis i{width:200px;height:200px}
#acilis img{width:200px;height:200px;display:block}
.koyu #acilis i{background:url(LEKE) center/contain no-repeat}
.koyu #acilis img{transform:scale(.86)}
#acilis b{font:400 44px/1.2 MatafAcilis,system-ui,sans-serif}
#acilis button{margin-top:10px;min-height:50px;padding:8px 28px;border:0;border-radius:25px;font:600 17px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--accent,#AD361B);color:var(--on,#FFFAED)}
#acilis button[hidden]{display:none}`;

/** Sayfanın içindeki betik: rengi ve dili seçer, uzayan ya da başarısız açılışı yazar */
function boot(colors, text, slow) {
  var prefs = {}, lang = null, root = document.documentElement;
  try { prefs = JSON.parse(localStorage.getItem('theme:prefs')) || {}; lang = localStorage.getItem('mataf.lang'); } catch (e) { /* kayıt kapalı */ }
  if (!text[lang]) { lang = (navigator.language || 'tr').slice(0, 2).toLowerCase(); if (!text[lang]) lang = 'en'; }
  var dark = prefs.mode === 'dark' || (prefs.mode !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches);
  var c = (colors[prefs.palette] || colors.kabe)[dark ? 1 : 0];
  root.lang = lang;
  root.dir = lang === 'ar' ? 'rtl' : 'ltr';
  ['bg', 'ink', 'accent', 'on'].forEach(function (k, i) { root.style.setProperty('--' + k, c[i]); });
  var bar = document.createElement('meta'); // iPhone'un durum ve adres çubuğu; uygulama açılınca ThemeContext günceller
  bar.name = 'theme-color';
  bar.content = c[0];
  document.head.appendChild(bar);
  if (dark) root.classList.add('koyu'); // koyu mürekkep görünsün diye çizimin altına parşömen lekesi
  var by = function (id) { return document.getElementById(id); };
  var line = by('acilis-yazi'), again = by('acilis-tekrar');
  line.textContent = text[lang][0];
  again.textContent = text[lang][3];
  var known = navigator.serviceWorker && navigator.serviceWorker.controller;
  var late = setTimeout(function () { if (!known) line.textContent = text[lang][1]; }, slow);
  var fail = function (e) {
    var el = e.target;
    if (!by('acilis') || (el && el.tagName && el.tagName !== 'SCRIPT')) return;
    clearTimeout(late);
    line.textContent = text[lang][2];
    again.hidden = false;
  };
  addEventListener('error', fail, true);
}

/** `font`: başlık hattının adresi (uygulama da aynı dosyayı kullanır, iki kez inmez) */
export function splash(font) {
  const colors = Object.fromEntries(Object.keys(PALETTES).map((id) => [id, [false, true].map((dark) => {
    const c = colorsFor(dark, id);
    return [c.bg, c.ink, c.fill, c.onAccent];
  })]));
  const inline = (type, name) => `data:${type};base64,${readFileSync(new URL(name, import.meta.url)).toString('base64')}`;
  return {
    head: `<style id="acilis-css">@font-face{font-family:MatafAcilis;src:url(${font});font-display:swap}${CSS.replace(/\n/g, '').replace('LEKE', () => inline('image/svg+xml', './leke.svg'))}</style>`,
    root: `<div id="acilis" role="status"><i><img alt="" src="${inline('image/webp', '../../assets/images/kabe.webp')}"></i><b>MATAF</b><span id="acilis-yazi"></span><button id="acilis-tekrar" type="button" hidden onclick="location.reload()"></button></div>`,
    script: `<script>(${boot.toString()})(${JSON.stringify(colors)},${JSON.stringify(TEXT)},${SLOW})</script>`,
  };
}
