// MATAF görsel dili: açık / koyu tema ve renk paletleri.
// `C` tek bir değiştirilebilir nesnedir: applyTheme() değerlerini günceller, ThemeProvider uygulamayı yeniden çizer.
// Kontrastlar scripts/check-logic.ts'te WCAG AA'ya göre test edilir.

export type ThemeMode = 'light' | 'dark' | 'system';
export type PaletteId = 'kabe' | 'zumrut' | 'gece' | 'altin' | 'gul';

// Kalem çizimi (0.29.0, proje sahibinin isteği): sıcak krem kâğıt, koyu kahve mürekkep, kırmızı ve yeşil kalem, altın cetvel,
// fosforlu sarı. Renkler "Kalemin İzinden" videosunun karelerinden ölçüldü. Bütün paletler OKLCH ile, aynı açıklık
// basamaklarında kuruldu (kâğıt 0,96; kart 0,99; vurgu 0,42–0,52): tonlar değişse de okunaklılık aynı kalır, hiçbiri griye
// ya da çamura kaçmaz. Yeni ton eklerken ya da değiştirirken aynı basamakta kal (0.30.0).
const LIGHT = {
  bg: '#FBF0D5', // kâğıt: videodaki sıcak krem (üstüne kâğıt dokusu biner: components/ink.tsx, Paper)
  card: '#FFFAEE', // kart, düğme ve pencere: zeminden açık bir yaprak
  surface: '#F4E5C1',
  border: '#E7D4AB',
  borderStrong: '#CFB17C',
  ink: '#2C2018',
  ink2: '#48362B',
  muted: '#6A513C',
  onInk: '#FFFAEE', // koyu (ink) zemin üstündeki yazı
  onStatus: '#FFFFFF', // dolu durum rengi (closed, open, limited, user) üstündeki yazı ve simge
  overlay: 'rgba(255,250,238,0.94)', // harita etiketleri
  closed: '#B71630', // kapalı: nar kırmızısı, vurgunun kiremidinden ayrılsın
  closedTint: '#FFDDDB',
  alarm: '#B71630', // acil durum ve silme düğmesinin zemini: iki temada da dolu kırmızı (koyudaki `closed` yazı içindir, dolguda soluk pembe duruyordu)
  onAlarm: '#FFFFFF',
  limited: '#8A4603',
  limitedFill: '#F5A524',
  limitedTint: '#FFE7B0',
  open: '#026962',
  openTint: '#CEF3EA',
  user: '#1F57D6',
  userTint: '#DAE7FE',
  green: '#166E3A', // dolu düğme ve işaretler; üstündeki yazı beyaz
  greenText: '#146736', // yeşil yazı ve simge: koyu temada dolgu yeşili zeminde sönük kalıyordu (4,5'in altında)
  greenDark: '#0A502B',
  greenTint: '#D7F5D7',
  gold: '#996A06',
  mapGround: '#F4E9CF', // haritanın zemini; yol ve bina tonları bundan türer (scene/context, onlineMapHtml)
  // ── Kalem takımı ──
  line: '#503627', // kutu ve düğmelerin mürekkep çizgisi
  lineSoft: '#C6A46A', // ayırıcı çizgiler, seçilmemiş düğmeler
  mark: '#F9D869', // seçili öğenin fosforlu lekesi (üstündeki yazı `ink`)
  ring: '#11653E', // seçili öğenin çevresindeki halka, tik
  rule: '#E8B346', // altın cetvel ve rozet
  navy: '#1A3E84', // cetvelin dış teli, rozetin halkası (Kiremit'te lacivert)
  rubric: '#B53E23', // cetvelin iç teli (Kiremit'te kırmızı)
};
type Base = typeof LIGHT;

// Koyu tema: koyu kâğıtta krem ve altın mürekkep
const DARK: Base = {
  bg: '#1F130D',
  card: '#2E1C15',
  surface: '#39251A',
  border: '#483023',
  borderStrong: '#6D4D37',
  ink: '#F4ECDD',
  ink2: '#E1D4BF',
  muted: '#B9A68C',
  onInk: '#1F130D',
  onStatus: '#1F130D', // koyu temada durum renkleri açık tondadır: beyaz yazı okunmuyordu
  overlay: 'rgba(46,28,21,0.94)',
  closed: '#FF8F88',
  closedTint: '#4D1C1C',
  alarm: '#CE2A41',
  onAlarm: '#FFFFFF',
  limited: '#F9CB62',
  limitedFill: '#F5A524',
  limitedTint: '#402C05',
  open: '#55D8C2',
  openTint: '#083731',
  user: '#82ACFF',
  userTint: '#1E2F54',
  green: '#28864B',
  greenText: '#63D394',
  greenDark: '#145C34',
  greenTint: '#183720',
  gold: '#E0B43E',
  mapGround: '#251812',
  line: '#CDAF82',
  lineSoft: '#76543A',
  mark: '#7E5104',
  ring: '#EFC558',
  rule: '#D4A444',
  navy: '#5F80BC',
  rubric: '#D05F45',
};

/** `accent` yazı ve simge rengi; `fill` ana düğme ve dolu öğenin zemini, üstündeki yazı `onAccent` (Altın'da düğme altın, yazı koyu) */
type Accent = { route: string; accent: string; fill: string; onAccent: string; accentTint: string; accentSoft: string };
// Her palet yalnız vurgu rengini değil, kâğıdın, yüzeyin, çizgilerin, cetvelin, yazının ve fosforlu kalemin tonunu da
// taşır (0.15.0): eski yazmalardaki boyalı kâğıtlar gibi Zümrüt'te açık yeşil, Gece mavisi'nde açık mavi, Gül'de açık pembe
// kâğıt. Kiremit LIGHT/DARK'ı kullanır.
type Tone = Accent & Partial<Base>;
export const PALETTES: Record<PaletteId, { name: { tr: string; en: string; ar: string }; light: Tone; dark: Tone }> = {
  kabe: {
    name: { tr: 'Kiremit', en: 'Terracotta', ar: 'طوبي' },
    light: { route: '#F46601', accent: '#AA351A', fill: '#AD361B', onAccent: '#FFFAED', accentTint: '#FFDCCA', accentSoft: '#FFEADE' },
    dark: { route: '#FC8C45', accent: '#FC956D', fill: '#FC956D', onAccent: '#2E110A', accentTint: '#55281A', accentSoft: '#402218' },
  },
  zumrut: {
    name: { tr: 'Zümrüt', en: 'Emerald', ar: 'زمردي' },
    light: { route: '#01B879', accent: '#006940', fill: '#006D42', onAccent: '#FFFFFF', accentTint: '#C8EFCE', accentSoft: '#DFF4DE',
      bg: '#EDF6E4', card: '#F9FDF5', surface: '#DBEED2', border: '#C5E1BF', borderStrong: '#92C398', ink: '#11271C', ink2: '#264133', muted: '#3F5F4C', mapGround: '#E4F0DA', overlay: 'rgba(249,253,245,0.94)',
      line: '#1C4732', lineSoft: '#86BA8D', mark: '#A9EEA1', ring: '#006940', rule: '#E8B346', navy: '#004933', rubric: '#29975E' },
    dark: { route: '#3FD996', accent: '#52DB9C', fill: '#4AD496', onAccent: '#002115', accentTint: '#00442C', accentSoft: '#053624',
      bg: '#041B12', card: '#08271B', surface: '#0C3123', border: '#153E2D', borderStrong: '#2E6148', ink: '#E8F2E6', ink2: '#CCDDCC', muted: '#98B59F', onInk: '#041B12', onStatus: '#041B12', mapGround: '#092017', overlay: 'rgba(8,39,27,0.94)',
      line: '#95C59E', lineSoft: '#356A4F', mark: '#17673E', ring: '#80EBB0', rule: '#D4A444', navy: '#339A83', rubric: '#47935A' },
  },
  gece: {
    name: { tr: 'Gece mavisi', en: 'Midnight', ar: 'أزرق ليلي' },
    light: { route: '#676CF4', accent: '#253DAD', fill: '#253DAD', onAccent: '#FFFFFF', accentTint: '#D3DFFF', accentSoft: '#E2EBFF',
      bg: '#EDF3FE', card: '#FAFBFF', surface: '#DCE6FB', border: '#C9D6F2', borderStrong: '#9FB2E1', ink: '#181F3E', ink2: '#2E375F', muted: '#4B567A', mapGround: '#E5ECFA', overlay: 'rgba(250,251,255,0.94)',
      line: '#2C3C7C', lineSoft: '#94AADD', mark: '#BBD4FF', ring: '#253DAD', rule: '#E8B346', navy: '#1A2D7F', rubric: '#487CDE' },
    dark: { route: '#8992FF', accent: '#9EB8FF', fill: '#8BAAFF', onAccent: '#091039', accentTint: '#253477', accentSoft: '#1E2A5D',
      bg: '#0D142F', card: '#151E42', surface: '#1D2851', border: '#273464', borderStrong: '#425490', ink: '#EAEEF9', ink2: '#D2D9EC', muted: '#A1ADCF', onInk: '#0D142F', onStatus: '#0D142F', mapGround: '#121A34', overlay: 'rgba(21,30,66,0.94)',
      line: '#A0B2E8', lineSoft: '#495C9C', mark: '#334DB0', ring: '#B4CFFF', rule: '#D4A444', navy: '#547CD3', rubric: '#73A0E2' },
  },
  altin: {
    name: { tr: 'Altın', en: 'Gold', ar: 'ذهبي' },
    light: { route: '#E48E00', accent: '#894A00', fill: '#F1B620', onAccent: '#321C04', accentTint: '#F9E093', accentSoft: '#FCEDB6',
      bg: '#FFF4CA', card: '#FFFCEC', surface: '#FBE8A7', border: '#F1D88B', borderStrong: '#DBB658', ink: '#2E2210', ink2: '#4D391E', muted: '#6E5329', mapGround: '#F8ECBD', overlay: 'rgba(255,252,236,0.94)',
      line: '#6B430D', lineSoft: '#D1AA4D', mark: '#FBDC43', ring: '#A05B01', rule: '#ECAF23', navy: '#723E06', rubric: '#D27900' },
    dark: { route: '#F3B01D', accent: '#F3C443', fill: '#F0BC31', onAccent: '#2D1B00', accentTint: '#513800', accentSoft: '#402D02',
      bg: '#1E1405', card: '#2B1F07', surface: '#372809', border: '#463410', borderStrong: '#6C521E', ink: '#F6EED8', ink2: '#E3D7B6', muted: '#BDAA81', onInk: '#1E1405', onStatus: '#1E1405', mapGround: '#241A07', overlay: 'rgba(43,31,7,0.94)',
      line: '#D7B66D', lineSoft: '#775922', mark: '#7E5600', ring: '#F8D14F', rule: '#DEAC37', navy: '#AA732B', rubric: '#CF7B26' },
  },
  gul: {
    name: { tr: 'Gül', en: 'Rose', ar: 'وردي' },
    light: { route: '#E6126D', accent: '#BE1357', fill: '#C31259', onAccent: '#FFFFFF', accentTint: '#FFD3D9', accentSoft: '#FFE4E7',
      bg: '#FEEEEE', card: '#FFFAFA', surface: '#FDE0E2', border: '#F3CCD1', borderStrong: '#E2A4AE', ink: '#341922', ink2: '#532F3B', muted: '#754B58', mapGround: '#FAE6E6', overlay: 'rgba(255,250,250,0.94)',
      line: '#742B40', lineSoft: '#E298A5', mark: '#FFC4D0', ring: '#BE1357', rule: '#E8B346', navy: '#75183D', rubric: '#E44F72' },
    dark: { route: '#FF68A0', accent: '#FF93B2', fill: '#FF87AB', onAccent: '#320819', accentTint: '#631C38', accentSoft: '#4C1A2E',
      bg: '#220F17', card: '#321722', surface: '#3F1E2B', border: '#502938', borderStrong: '#7A4356', ink: '#F7EBEE', ink2: '#EAD2D8', muted: '#CAA1AC', onInk: '#220F17', onStatus: '#220F17', mapGround: '#29141D', overlay: 'rgba(50,23,34,0.94)',
      line: '#E8A5B4', lineSoft: '#85495F', mark: '#962B53', ring: '#FFB7C6', rule: '#D4A444', navy: '#AB5B8A', rubric: '#E1627C' },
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

// ── 3D sahne tonları ──
// Sahne renkleri beyaz mermere göre tanımlıdır. Açık temada paletin yaprak beyazıyla (`card`) çarpılır: nötr beyaz, renkli
// kâğıdın üstünde griye kaçıyordu. Koyu temada ışık gece çizimlerindeki gibidir (tools/pen/draw.py): aydınlık taş ılık lamba
// ışığında, gölge çivit mavisinde; kendi rengi olan yer (yeşil kubbe, altın alem) rengini, siyah Kâbe koyuluğunu korur.
const cache = new Map<string, string>();
const ramp = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** HSL (açı, 0–1, 0–1) → RGB (0–1) */
function hsl(h: number, s: number, l: number) {
  const f = (n: number) => { const k = (n + h / 30) % 12; return l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1)); };
  return [f(0), f(8), f(4)];
}
export function sceneColor(c: string | undefined): string | undefined {
  if (!c || c === 'none') return c;
  const hit = cache.get(c);
  if (hit) return hit;
  const m = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(c), rg = /^rgba?\(([^)]+)\)$/i.exec(c);
  let rgb: number[], a = 1;
  if (m) {
    const h = m[1].length === 3 ? m[1].replace(/./g, '$&$&') : m[1];
    rgb = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  } else if (rg) {
    const p = rg[1].split(',').map(parseFloat);
    rgb = p.slice(0, 3).map((v) => v / 255); a = p[3] ?? 1;
  } else return c;
  let out: number[];
  if (!darkNow) out = rgb.map((v, i) => (v * parseInt(C.card.slice(1 + i * 2, 3 + i * 2), 16)) / 255);
  else {
    const [r, g, b] = rgb, max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min, l = (max + min) / 2;
    const h = !d ? 0 : 60 * (max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4);
    const s = !d ? 0 : d / (1 - Math.abs(2 * l - 1));
    const own = hsl(h, Math.min(1, s * 1.05), 0.13 + l * 0.5);
    // Beyaz mermer (tavaf alanı) en aydınlık yer; avlu, çatı ve duvar sırayla bir ton koyu
    const lamp = hsl(38, 0.32, 0.1 + l * 0.5 + 0.16 * ramp(0.9, 1, l)), shade = hsl(228, 0.24, 0.1 + l * 0.52), warm = ramp(0.5, 0.9, l), kept = ramp(0.1, 0.3, d);
    out = own.map((v, i) => { const stone = shade[i] + (lamp[i] - shade[i]) * warm; return stone + (v - stone) * kept; });
  }
  const to = out.map((v) => Math.round(Math.max(0, Math.min(1, v)) * 255));
  const res = a < 1 ? `rgba(${to.join(',')},${a})` : `#${to.map((v) => v.toString(16).padStart(2, '0')).join('')}`;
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
