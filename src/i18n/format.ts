// Sayı, uzaklık, süre, yüzde, tarih ve saat yazımı: üç dilde tek yerden (0.28.0). Önceden her ekranın kendi işlevi vardı;
// İngilizcede "1,2 km", Arapçada "بعد 8 يوم" ve Hint-Arap rakamlı saat görünüyordu. React'sız: scripts/check-logic.ts dener.
import type { Lang } from './strings';

/** Arapça arayüzde rakamlar Batı rakamıdır (Kur'an ekranlarının sayfa ve âyet numaraları dışında), takvim miladî. */
export const LOCALE: Record<Lang, string> = { tr: 'tr-TR', en: 'en-GB', ar: 'ar-u-ca-gregory-nu-latn' };

// Intl biçimleyicisi kurmak telefonda pahalı (Hermes): aynı biçim bir kez kurulur
const dates = new Map<string, Intl.DateTimeFormat>();
const nums = new Map<string, Intl.NumberFormat>();

export function dateText(d: Date | number, lang: Lang, o: Intl.DateTimeFormatOptions): string {
  const key = `${lang}~${JSON.stringify(o)}`;
  let f = dates.get(key);
  if (!f) dates.set(key, (f = new Intl.DateTimeFormat(LOCALE[lang], o)));
  return f.format(d);
}

/** Saat: "14:05" (her dilde 24 saat, namaz vakitleriyle aynı) */
export const clockText = (d: Date | number) => { const x = new Date(d); return `${String(x.getHours()).padStart(2, '0')}:${String(x.getMinutes()).padStart(2, '0')}`; };

/** Binlik ayırıcılı sayı: "1.240" / "1,240" */
export function num(n: number, lang: Lang): string {
  let f = nums.get(lang);
  if (!f) nums.set(lang, (f = new Intl.NumberFormat(LOCALE[lang], { maximumFractionDigits: 1 })));
  return f.format(n);
}

/** Yüzde: Türkçede "%12", İngilizcede "12%", Arapçada "12٪" */
export const percent = (n: number, lang: Lang) => (lang === 'tr' ? `%${Math.round(n)}` : `${Math.round(n)}${lang === 'ar' ? '٪' : '%'}`);

/** Uzaklık (metreden): "40 m", "850 m", "1,3 km", "2.407 km". Sayı ile birimi satır sonunda ayrılmaz. */
export function distance(m: number, lang: Lang): string {
  const [unitM, unitKm] = lang === 'ar' ? ['م', 'كم'] : ['m', 'km'];
  if (m < 995) return `${m < 100 ? Math.max(5, Math.round(m / 5) * 5) : Math.round(m / 10) * 10}\u00a0${unitM}`;
  const km = m / 1000;
  return `${num(km < 9.95 ? Math.round(km * 10) / 10 : Math.round(km), lang)}\u00a0${unitKm}`;
}

// ── Sayılan adlar ──
/** tr: tek biçim; en: [tekil, çoğul]; ar: [1, 2, 3–10, 11 ve üstü] (1 ve 2'de sayı yazılmaz) */
type Forms = { tr: string; en: [string, string]; ar: [string, string, string, string] };
const UNITS = {
  day: { tr: 'gün', en: ['day', 'days'], ar: ['يوم واحد', 'يومان', 'أيام', 'يومًا'] },
  hour: { tr: 'saat', en: ['hour', 'hours'], ar: ['ساعة', 'ساعتان', 'ساعات', 'ساعة'] },
  minute: { tr: 'dk', en: ['min', 'min'], ar: ['دقيقة', 'دقيقتان', 'دقائق', 'دقيقة'] },
  ayah: { tr: 'âyet', en: ['verse', 'verses'], ar: ['آية واحدة', 'آيتان', 'آيات', 'آية'] },
  page: { tr: 'sayfa', en: ['page', 'pages'], ar: ['صفحة واحدة', 'صفحتان', 'صفحات', 'صفحة'] },
  stop: { tr: 'durak', en: ['stop', 'stops'], ar: ['محطة واحدة', 'محطتان', 'محطات', 'محطة'] },
  prayer: { tr: 'vakit', en: ['prayer', 'prayers'], ar: ['صلاة واحدة', 'صلاتان', 'صلوات', 'صلاة'] },
  time: { tr: 'kez', en: ['time', 'times'], ar: ['مرة واحدة', 'مرتان', 'مرات', 'مرة'] },
  dua: { tr: 'dua', en: ['du‘a', 'du‘as'], ar: ['دعاء واحد', 'دعاءان', 'أدعية', 'دعاءً'] },
  hadith: { tr: 'hadis', en: ['hadith', 'hadiths'], ar: ['حديث واحد', 'حديثان', 'أحاديث', 'حديثًا'] },
  record: { tr: 'kayıt', en: ['record', 'records'], ar: ['سجل واحد', 'سجلان', 'سجلات', 'سجلًا'] },
  gate: { tr: 'kapı', en: ['gate', 'gates'], ar: ['باب واحد', 'بابان', 'أبواب', 'بابًا'] },
  transfer: { tr: 'aktarma', en: ['transfer', 'transfers'], ar: ['تبديل واحد', 'تبديلان', 'تبديلات', 'تبديلًا'] },
  metre: { tr: 'metre', en: ['metre', 'metres'], ar: ['متر واحد', 'متران', 'أمتار', 'مترًا'] },
  kilometre: { tr: 'kilometre', en: ['kilometre', 'kilometres'], ar: ['كيلومتر واحد', 'كيلومتران', 'كيلومترات', 'كيلومترًا'] },
  place: { tr: 'yer', en: ['place', 'places'], ar: ['مكان واحد', 'مكانان', 'أماكن', 'مكانًا'] },
  confirm: { tr: 'onay', en: ['confirmation', 'confirmations'], ar: ['تأكيد واحد', 'تأكيدان', 'تأكيدات', 'تأكيدًا'] },
} satisfies Record<string, Forms>;
export type Unit = keyof typeof UNITS;

/** Arapça sayı kuralı: 1 → tekil, 2 → ikil, 3–10 (ve 103–110) → çoğul, 11–99 → tekil (tenvinli), 100 ve katları → tekil yalın */
function arabic(n: number, f: Forms['ar']) {
  if (n === 1) return f[0];
  if (n === 2) return f[1];
  const r = n % 100;
  const word = !Number.isInteger(n) || (n >= 100 && r < 3) ? f[3].replace(/ًا?$/, '') : r >= 3 && r <= 10 ? f[2] : f[3];
  return `${num(n, 'ar')} ${word}`;
}

/** "3 gün" / "3 days" / "3 أيام" */
export function count(n: number, unit: Unit, lang: Lang): string {
  const f: Forms = UNITS[unit];
  const s = lang === 'ar' ? arabic(n, f.ar) : `${num(n, lang)} ${lang === 'en' ? f.en[n === 1 ? 0 : 1] : f.tr}`;
  return unit === 'minute' ? s.replace(' ', '\u00a0') : s;
}

/** Kaç gün sonra: "bugün", "yarın", "3 gün sonra" */
export function inDays(n: number, lang: Lang): string {
  if (n <= 0) return { tr: 'bugün', en: 'today', ar: 'اليوم' }[lang];
  if (n === 1) return { tr: 'yarın', en: 'tomorrow', ar: 'غدًا' }[lang];
  return { tr: `${n} gün sonra`, en: `in ${n} days`, ar: n === 2 ? 'بعد يومين' : `بعد ${count(n, 'day', 'ar')}` }[lang];
}

/** Süre: "12 dk", "1 sa 5 dk" */
export function duration(min: number, lang: Lang): string {
  const m = Math.max(0, Math.round(min));
  if (m < 60) return count(m, 'minute', lang);
  const h = Math.floor(m / 60);
  const r = m % 60;
  const hours = lang === 'ar' ? count(h, 'hour', 'ar') : `${h}\u00a0${lang === 'en' ? 'h' : 'sa'}`;
  return r ? `${hours} ${lang === 'ar' ? 'و' : ''}${count(r, 'minute', lang)}` : hours;
}

/** Sesli okunan uzaklık: "150 metre", "1,3 kilometre" */
export const distanceWords = (m: number, lang: Lang) => (m < 995 ? count(Math.max(5, Math.round(m / (m < 100 ? 5 : 10)) * (m < 100 ? 5 : 10)), 'metre', lang) : count(Math.round(m / 100) / 10, 'kilometre', lang));

/** Cümle başı için ilk harfi büyütür (Türkçe i/İ kuralıyla) */
export const capital = (s: string, lang: Lang) => s.charAt(0).toLocaleUpperCase(lang) + s.slice(1);

const ARABIC = /[\u0600-\u06FF]/;
const LATIN_FIRST = /^[^A-Za-z\u00C0-\u024F\u0600-\u06FF\u200E\u200F]*[A-Za-z\u00C0-\u024F]/;
/**
 * Latin harfle başlayan Arapça yazının başına görünmez yön işareti (RLM) koyar: telefon ve tarayıcı satırın yönünü ilk
 * harften anlar, "OpenStreetMap؛ وأرقام…" ve "GPS جيد" soldan sağa diziliyordu. Arapça harf yoksa yazı aynen döner.
 */
export const rtlText = (s: string) => (ARABIC.test(s) && LATIN_FIRST.test(s) ? `\u200F${s}` : s);

/** Sırası bozulmaması gereken yazı (enlem–boylam, telefon, eksi sayı): görünmez yalıtma işaretleri arasında, Arapça satırda ters dizilmez. */
export const ltrText = (s: string) => `\u2066${s}\u2069`;

/** "02:00 – 05:12"; Arapçada "من 02:00 إلى 05:12": tire sağdan sola okunurken hangi saatin önce geldiği anlaşılmıyordu */
export const fromTo = (a: string, b: string, lang: Lang) => (lang === 'ar' ? `من ${a} إلى ${b}` : `${a} – ${b}`);

/** Enlem ve boylam: "21.42250, 39.82620" */
export const coords = (p: { lat: number; lng: number }) => ltrText(`${p.lat.toFixed(5)}, ${p.lng.toFixed(5)}`);

/** Kullanıcının yazdığı sayı: Arap ve Fars klavyesinin rakamları (٠–٩, ۰–۹) 0–9 olur; yoksa sayı ve telefon boş kalıyordu. */
export const latinDigits = (s: string) => s.replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x660)).replace(/[۰-۹]/g, (d) => String(d.charCodeAt(0) - 0x6f0));
