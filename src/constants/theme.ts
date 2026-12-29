// MATAF görsel dili: açık / koyu tema ve renk paletleri.
// `C` tek bir değiştirilebilir nesnedir: applyTheme() değerlerini günceller, ThemeProvider uygulamayı yeniden çizer.
// Kontrastlar scripts/check-logic.ts'te WCAG AA'ya göre test edilir.

export type ThemeMode = 'light' | 'dark' | 'system';
export type PaletteId = 'kabe' | 'zumrut' | 'gece' | 'altin' | 'gul';

// Kalem çizimi (0.29.0, proje sahibinin isteği): parşömen zemin, koyu kahve mürekkep, kırmızı ve yeşil kalem, altın cetvel,
// fosforlu sarı. Renkler "Kalemin İzinden" videosunun karelerinden ölçüldü, yazı okunaklı kalsın diye koyulaştırıldı.
const LIGHT = {
  bg: '#F8EDD7', // parşömen (üstüne kâğıt dokusu biner: components/ink.tsx, Paper)
  card: '#FDF6E7', // kart, düğme ve pencere: zeminden açık bir yaprak
  surface: '#F0E2C6',
  border: '#E2D0AC',
  borderStrong: '#C9B188',
  ink: '#2C2118',
  ink2: '#46382B',
  muted: '#675440',
  onInk: '#FFF9EE', // koyu (ink) zemin üstündeki yazı
  onStatus: '#FFFFFF', // dolu durum rengi (closed, open, limited, user) üstündeki yazı ve simge
  overlay: 'rgba(253,246,231,0.94)', // harita etiketleri
  closed: '#AE2115',
  closedTint: '#F9DFD3',
  limited: '#8A3E0C',
  limitedFill: '#F5A524',
  limitedTint: '#F8E3B4',
  open: '#0D6A62',
  openTint: '#DDEBDD',
  user: '#1F57D6',
  userTint: '#E3E8F4',
  green: '#1F6B45', // dolu düğme ve işaretler; üstündeki yazı beyaz
  greenText: '#1F6B45', // yeşil yazı ve simge: koyu temada dolgu yeşili zeminde sönük kalıyordu (4,5'in altında)
  greenDark: '#174F34',
  greenTint: '#E2EBD2',
  gold: '#A87414',
  mapGround: '#F0E7D5',
  // ── Kalem takımı ──
  line: '#4A3828', // kutu ve düğmelerin mürekkep çizgisi
  lineSoft: '#B79C72', // ayırıcı çizgiler, seçilmemiş düğmeler
  mark: '#F8D66E', // seçili öğenin fosforlu lekesi (üstündeki yazı `ink`)
  ring: '#1F5F43', // seçili öğenin çevresindeki halka, tik
  rule: '#DDA63A', // altın cetvel ve rozet
  navy: '#21406E', // cetvelin lacivert teli, rozetin halkası
  rubric: '#A8442C', // cetvelin kırmızı teli
};
type Base = typeof LIGHT;

// Koyu tema: koyu kâğıtta krem ve altın mürekkep
const DARK: Base = {
  bg: '#1B1510',
  card: '#251D16',
  surface: '#2B2219',
  border: '#3A2E23',
  borderStrong: '#574634',
  ink: '#F5EBDA',
  ink2: '#E0D2BC',
  muted: '#B8A78E',
  onInk: '#1B1510',
  onStatus: '#1B1510', // koyu temada durum renkleri açık tondadır: beyaz yazı okunmuyordu
  overlay: 'rgba(37,29,22,0.94)',
  closed: '#FF8A80',
  closedTint: '#3F1B16',
  limited: '#F7C55A',
  limitedFill: '#F5A524',
  limitedTint: '#38290E',
  open: '#4FD1BB',
  openTint: '#12302A',
  user: '#7AA7FF',
  userTint: '#1A2740',
  green: '#2A8550',
  greenText: '#5CC98A',
  greenDark: '#1E5A38',
  greenTint: '#1A2B1C',
  gold: '#D9B440',
  mapGround: '#1D1A17',
  line: '#BFA985',
  lineSoft: '#6E5A43',
  mark: '#5A4513',
  ring: '#7CCBA0',
  rule: '#B98B33',
  navy: '#6D8FC6',
  rubric: '#C4674F',
};

type Accent = { route: string; accent: string; onAccent: string; accentTint: string; accentSoft: string };
// Her palet yalnız vurgu rengini değil, kâğıdın, yüzeyin, çizgilerin, yazının ve fosforlu kalemin tonunu da taşır
// (0.15.0): Zümrüt'te kâğıt yeşile, Gece mavisi'nde maviye çalar. Kiremit LIGHT/DARK'ı kullanır.
type Tone = Accent & Partial<Base>;
export const PALETTES: Record<PaletteId, { name: { tr: string; en: string; ar: string }; light: Tone; dark: Tone }> = {
  kabe: {
    name: { tr: 'Kiremit', en: 'Terracotta', ar: 'طوبي' },
    light: { route: '#F26A1B', accent: '#9A3B26', onAccent: '#FFF9EE', accentTint: '#F6D9C2', accentSoft: '#FAE8D3' },
    dark: { route: '#F68A47', accent: '#F0916A', onAccent: '#260F06', accentTint: '#43231A', accentSoft: '#321D15' },
  },
  zumrut: {
    name: { tr: 'Zümrüt', en: 'Emerald', ar: 'زمردي' },
    light: { route: '#10B981', accent: '#0B6B4B', onAccent: '#FFFFFF', accentTint: '#D5E8CF', accentSoft: '#E6EED6',
      bg: '#F4F2DC', card: '#FBFAEC', surface: '#E6EACD', border: '#D6DDB8', borderStrong: '#B4C194', ink: '#16261C', ink2: '#2E4337', muted: '#4A5F50', overlay: 'rgba(251,250,236,0.94)',
      line: '#33493A', lineSoft: '#A3B187', mark: '#CBE6A8', ring: '#0B6B4B' },
    dark: { route: '#34D399', accent: '#45D3A0', onAccent: '#052E1F', accentTint: '#123226', accentSoft: '#0F271D',
      bg: '#111812', card: '#18221B', surface: '#1D2A21', border: '#28382D', borderStrong: '#3D5444', ink: '#ECF3E8', ink2: '#D2DFD0', muted: '#A1B5A2', onInk: '#111812', onStatus: '#111812', overlay: 'rgba(24,34,27,0.94)',
      line: '#A8BC9E', lineSoft: '#4E6552', mark: '#2E5230', ring: '#7FE0B5' },
  },
  gece: {
    name: { tr: 'Gece mavisi', en: 'Midnight', ar: 'أزرق ليلي' },
    light: { route: '#6366F1', accent: '#34379A', onAccent: '#FFFFFF', accentTint: '#DDDDF0', accentSoft: '#EAE8EE',
      bg: '#F4EFE2', card: '#FBF8F0', surface: '#E5E2E0', border: '#D5D1D3', borderStrong: '#B4B2C2', ink: '#171C33', ink2: '#313853', muted: '#525873', overlay: 'rgba(251,248,240,0.94)',
      line: '#2F3657', lineSoft: '#A5A3B4', mark: '#CFD6F5', ring: '#34379A' },
    dark: { route: '#818CF8', accent: '#A9B0FF', onAccent: '#14123A', accentTint: '#24244C', accentSoft: '#1C1D3C',
      bg: '#111423', card: '#191D31', surface: '#1F243A', border: '#2B3150', borderStrong: '#444C70', ink: '#EFEFF6', ink2: '#D6D9E8', muted: '#A6ABC4', onInk: '#111423', onStatus: '#111423', overlay: 'rgba(25,29,49,0.94)',
      line: '#AEB4D2', lineSoft: '#525A80', mark: '#353B77', ring: '#B9C0FF' },
  },
  altin: {
    name: { tr: 'Altın', en: 'Gold', ar: 'ذهبي' },
    light: { route: '#D49A12', accent: '#7A5000', onAccent: '#FFFFFF', accentTint: '#F3DFA6', accentSoft: '#F8EAC2',
      bg: '#FAF0D0', card: '#FEF8E4', surface: '#F2E4B8', border: '#E3D298', borderStrong: '#CCB46C', ink: '#2A2210', ink2: '#4A3F25', muted: '#665731', overlay: 'rgba(254,248,228,0.94)',
      line: '#58461A', lineSoft: '#BCA25A', mark: '#F6D257', ring: '#7A5000' },
    dark: { route: '#E8B931', accent: '#EBC048', onAccent: '#2A1E00', accentTint: '#3A2E10', accentSoft: '#2B230E',
      bg: '#17130A', card: '#211B10', surface: '#292113', border: '#3A2F1B', borderStrong: '#5B4B2A', ink: '#F7F1E3', ink2: '#E5DCC6', muted: '#BBAE8D', onInk: '#17130A', onStatus: '#17130A', overlay: 'rgba(33,27,16,0.94)',
      line: '#C9B37C', lineSoft: '#6F5E37', mark: '#5C4710', ring: '#F0CB60' },
  },
  gul: {
    name: { tr: 'Gül', en: 'Rose', ar: 'وردي' },
    light: { route: '#E11D74', accent: '#AD1B58', onAccent: '#FFFFFF', accentTint: '#F6D3D6', accentSoft: '#FAE4E0',
      bg: '#FAEEE3', card: '#FEF8F1', surface: '#F4E0D8', border: '#E8CEC6', borderStrong: '#D3ABA8', ink: '#2D1820', ink2: '#4B3039', muted: '#6E4E58', overlay: 'rgba(254,248,241,0.94)',
      line: '#5B3340', lineSoft: '#C79E9C', mark: '#F8C6CF', ring: '#AD1B58' },
    dark: { route: '#F472B6', accent: '#F58BB8', onAccent: '#3A0820', accentTint: '#411B2D', accentSoft: '#301521',
      bg: '#1A1114', card: '#25191E', surface: '#2C1D24', border: '#3D2932', borderStrong: '#5C404C', ink: '#F8EEF0', ink2: '#E8D6DB', muted: '#BFA3AC', onInk: '#1A1114', onStatus: '#1A1114', overlay: 'rgba(37,25,30,0.94)',
      line: '#CDA9B4', lineSoft: '#70505B', mark: '#6A2A44', ring: '#F7A6C8' },
  },
};

export type Colors = Base & Accent;
/** Etkin renkler. Bileşenler çizim sırasında okur; tema değişince ThemeProvider yeniden çizdirir. */
export const C: Colors = { ...LIGHT, ...PALETTES.kabe.light };

export const R = { sm: 10, md: 14, lg: 18, xl: 24, pill: 999 } as const;
export const S = { xs: 4, sm: 8, md: 12, lg: 16, xl: 20, xxl: 24 } as const;

export const shadow = {
  shadowColor: '#4A3424',
  shadowOpacity: 0.14,
  shadowRadius: 10,
  shadowOffset: { width: 0, height: 3 },
  elevation: 4,
};

// ── Yazı ölçeği (Ayarlar → Görünüm): fs(n) temel boyutu ölçekler; değişince ekranlar yeniden kurulur ──
let textScale = 1;
let arabicScale = 1;
/** Telefonun kendi yazı boyutu ayarı (Android "Yazı tipi boyutu", iPhone "Metin Puntosu"); web'de 1 */
let phoneScale = 1;
export const getPhoneScale = () => phoneScale;
/** Yazı boyutu: temel piksel değerini kullanıcının seçtiği ölçekle çarpar. */
export const fs = (n: number) => Math.round(n * textScale * 2) / 2;
/** Arapça (Kur'an, dua) yazı boyutu: ayrı ölçek. */
export const fsAr = (n: number) => Math.round(n * arabicScale * 2) / 2;
/**
 * `fs(n)`'nin ekranda görünen boyu. React Native yazıyı telefonun yazı ayarıyla bir kez daha büyütür: yazıya yer ayıran
 * genişlik ve yükseklik hesabı bununla yapılır (stildeki `fontSize`'a verilmez).
 */
export const fsShown = (n: number) => fs(n) * phoneScale;
/** Dar kaptaki yazı: ekranda en çok `max` px görünür */
export const fsMax = (n: number, max: number) => Math.min(fs(n), max / phoneScale);
/** Yazı ölçeği, telefonunki dahil (1 = normal, 1,35 = çok büyük); düzeni büyük yazıya göre değiştirmek için */
export const getTextScale = () => textScale * phoneScale;
export function applyTextScale(text: number, arabic: number, phone = 1) {
  textScale = text;
  arabicScale = arabic;
  phoneScale = phone;
  for (const fn of listeners) fn();
}

// ── Başlık yazısı: kalem hattı (0.29.0) ──
// Başlıklar, düğmeler ve liste adları elle yazılmış gibi: Türkçe ve İngilizcede Charm, Arapçada Aref Ruqaa (rik'a). Uzun
// metin, sayı ve küçük yazı sistem yazısında kalır (yaşlı göz için okunaklı). Yazıyı services/headFont.ts yükler.
export type HeadFont = {
  family: string;
  /** Hat sistem yazısından küçük görünür: aynı büyüklükte dursun diye boy bununla çarpılır */
  k: number;
  /** Satır yüksekliği (boyun katı): kuyruklar ve uzun harfler kesilmesin */
  lh: number;
  /** Kuyruklar yazının kutusundan taşar; Android taşanı keser (g, j, y, p yarım kalıyordu), web'de gerekmez */
  overflow?: 'visible';
};
let head: HeadFont | null = null;
export const headFont = () => head;
export function applyHeadFont(f: HeadFont | null) {
  if (head?.family === f?.family) return;
  head = f;
  for (const fn of listeners) fn();
}
/**
 * Başlık stili; `n` sistem yazısındaki karşılığıdır (`T.h2` = 18). Hat yüklenmediyse kalın sistem yazısı. Hat tek
 * kalınlıktadır: üstüne `fontWeight` verme, telefon yapay kalınlaştırır.
 */
export const hs = (n: number) => (head
  ? { fontFamily: head.family, fontSize: fs(n * head.k), lineHeight: Math.round(fs(n * head.k) * head.lh), fontWeight: '400' as const, letterSpacing: 0, ...(head.overflow && { overflow: head.overflow }) }
  : { fontSize: fs(n), lineHeight: Math.round(fs(n) * 1.3), fontWeight: '700' as const, letterSpacing: 0 });

let darkNow = false;
export const isDark = () => darkNow;
const listeners = new Set<() => void>();
/** Modül düzeyinde renkten türetilen değerler (ör. stil tabloları) tema değişince yenilensin. */
export function onThemeChange(fn: () => void) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

export function colorsFor(dark: boolean, palette: PaletteId): Colors {
  return { ...(dark ? DARK : LIGHT), ...PALETTES[palette][dark ? 'dark' : 'light'] };
}

export function applyTheme(dark: boolean, palette: PaletteId) {
  Object.assign(C, colorsFor(dark, palette));
  darkNow = dark;
  shadow.shadowColor = dark ? '#000000' : '#4A3424';
  shadow.shadowOpacity = dark ? 0.45 : 0.14;
  for (const fn of listeners) fn();
}

/** "Hareketleri azalt" açık mı: bağlama erişmeyen kalem süsleri (components/ink) buradan okur; ThemeContext yazar */
let still = false;
export const applyMotion = (reduce: boolean) => { still = reduce; };
export const isStill = () => still;

// ── 3D sahne: gece tonları ──
// Sahne renkleri açık temaya göre tanımlıdır; koyu temada parlaklık sıkıştırılır (beyaz → orta gri,
// siyah Kâbe koyu kalır), renk tonu korunur.
const cache = new Map<string, string>();
export function nightColor(c: string | undefined): string | undefined {
  if (!c || c === 'none' || !darkNow) return c;
  const hit = cache.get(c);
  if (hit) return hit;
  let r: number, g: number, b: number, a = 1;
  const m = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(c);
  const rg = /^rgba?\(([^)]+)\)$/i.exec(c);
  if (m) {
    const h = m[1].length === 3 ? m[1].split('').map((x) => x + x).join('') : m[1];
    r = parseInt(h.slice(0, 2), 16); g = parseInt(h.slice(2, 4), 16); b = parseInt(h.slice(4, 6), 16);
  } else if (rg) {
    const p = rg[1].split(',').map((x) => parseFloat(x));
    [r, g, b] = p; a = p[3] ?? 1;
  } else return c;
  // RGB → HSL
  const rn = r / 255, gn = g / 255, bn = b / 255;
  const max = Math.max(rn, gn, bn), min = Math.min(rn, gn, bn);
  let h = 0, s = 0;
  const l = (max + min) / 2;
  if (max !== min) {
    const d = max - min;
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
    h = max === rn ? (gn - bn) / d + (gn < bn ? 6 : 0) : max === gn ? (bn - rn) / d + 2 : (rn - gn) / d + 4;
    h /= 6;
  }
  // Gece: parlaklık sıkıştırılır ama sahne solmasın (beyaz → açık gri-mavi, renkler canlı kalır)
  const l2 = 0.13 + l * 0.52;
  // Açık bej/mermer tonlar gece zeytin-altın gibi çamurlaşmasın: açık renklerde doygunluğu biraz düşür
  const s2 = Math.min(1, s * Math.max(0.45, 1 - 1.4 * Math.max(0, l - 0.6)) * 1.1);
  // HSL → RGB
  const q = l2 < 0.5 ? l2 * (1 + s2) : l2 + s2 - l2 * s2;
  const p = 2 * l2 - q;
  const f = (t: number) => {
    t = (t + 1) % 1;
    if (t < 1 / 6) return p + (q - p) * 6 * t;
    if (t < 1 / 2) return q;
    if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
    return p;
  };
  const to = (x: number) => Math.round(x * 255);
  const out = s2 === 0 ? [l2, l2, l2] : [f(h + 1 / 3), f(h), f(h - 1 / 3)];
  const res = a < 1 ? `rgba(${to(out[0])},${to(out[1])},${to(out[2])},${a})` : `#${out.map((x) => to(x).toString(16).padStart(2, '0')).join('')}`;
  cache.set(c, res);
  return res;
}
/** Tema değişince sahne renk önbelleğini temizle. */
onThemeChange(() => cache.clear());

/** İki #rrggbb rengi karıştırır (t=0 → a, t=1 → b). */
export function mix(a: string, b: string, t: number) {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const [x, y] = [p(a), p(b)];
  return `#${x.map((v, i) => Math.round(v + (y[i] - v) * t).toString(16).padStart(2, '0')).join('')}`;
}
/** Kategori rozeti: açık temada verilen ton, koyuda aynı rengin açık ön planı + koyu zemini. */
export const tone = (fg: string, bg: string) => (darkNow ? { fg: mix(fg, '#FFFFFF', 0.45), bg: mix(fg, C.bg, 0.8) } : { fg, bg });

// ── WCAG kontrast (testlerde kullanılır) ──
export function contrast(a: string, b: string) {
  const lum = (hex: string) => {
    const h = hex.replace('#', '');
    const [r, g, bl] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * bl;
  };
  const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m);
  return (x + 0.05) / (y + 0.05);
}
