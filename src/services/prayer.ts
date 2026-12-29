// Namaz vakitleri telefonda hesaplanır (adhan). İnternet gerekmez.
import { CalculationMethod, Coordinates, PolarCircleResolution, PrayerTimes, Qibla, type CalculationParameters } from 'adhan';

import { toHijri } from './hijri';

export type MethodId = 'UmmAlQura' | 'Turkey' | 'MuslimWorldLeague' | 'Egyptian' | 'Karachi' | 'NorthAmerica' | 'Dubai';
type ML = { tr: string; en: string; ar: string };

export const METHODS: { id: MethodId; label: ML; make: () => CalculationParameters }[] = [
  { id: 'UmmAlQura', label: { tr: 'Ümmü’l-Kurâ (Mekke)', en: 'Umm al-Qura (Makkah)', ar: 'أم القرى (مكة)' }, make: () => CalculationMethod.UmmAlQura() },
  { id: 'Turkey', label: { tr: 'Diyanet (Türkiye)', en: 'Diyanet (Türkiye)', ar: 'رئاسة الشؤون الدينية (تركيا)' }, make: () => CalculationMethod.Turkey() },
  { id: 'MuslimWorldLeague', label: { tr: 'Dünya İslam Birliği', en: 'Muslim World League', ar: 'رابطة العالم الإسلامي' }, make: () => CalculationMethod.MuslimWorldLeague() },
  { id: 'Egyptian', label: { tr: 'Mısır Genel Kurumu', en: 'Egyptian General Authority', ar: 'الهيئة المصرية العامة للمساحة' }, make: () => CalculationMethod.Egyptian() },
  { id: 'Karachi', label: { tr: 'Karaçi (Pakistan, Hindistan)', en: 'Karachi (Pakistan, India)', ar: 'كراتشي (باكستان والهند)' }, make: () => CalculationMethod.Karachi() },
  { id: 'NorthAmerica', label: { tr: 'ISNA (Kuzey Amerika)', en: 'ISNA (North America)', ar: 'إسنا (أمريكا الشمالية)' }, make: () => CalculationMethod.NorthAmerica() },
  { id: 'Dubai', label: { tr: 'Dubai', en: 'Dubai', ar: 'دبي' }, make: () => CalculationMethod.Dubai() },
];
export const methodLabel = (id: MethodId, lang: 'tr' | 'en' | 'ar') => METHODS.find((m) => m.id === id)?.label[lang] ?? id;

export const PLACES = {
  makkah: { lat: 21.4225, lng: 39.8262, tz: 'Asia/Riyadh' },
  madinah: { lat: 24.4672, lng: 39.6111, tz: 'Asia/Riyadh' },
};

export type PrayerKey = 'fajr' | 'sunrise' | 'dhuhr' | 'asr' | 'maghrib' | 'isha';
export const PRAYERS: PrayerKey[] = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha'];
export type DayTimes = Record<PrayerKey, Date>;

/**
 * `date`in (cihazın yerel gün/ay/yılı) vakitleri.
 * Ümmü'l-Kurâ takviminde yatsı akşamdan 90 dk, Ramazan'da 120 dk sonradır; kütüphane yalnız 90'ı bilir (adhan METHODS.md:
 * "add a +30 minute custom adjustment for Isha during Ramadan"). Güneşin hiç doğmadığı ya da batmadığı yerlerde vakitler,
 * oluştuğu en yakın enleme göre takdir edilir (Diyanet'in yaklaşımı); yoksa saat hesaplanamıyordu.
 */
export function times(lat: number, lng: number, method: MethodId, date = new Date()): DayTimes {
  const params = (METHODS.find((m) => m.id === method) ?? METHODS[0]).make();
  params.polarCircleResolution = PolarCircleResolution.AqrabBalad;
  if (method === 'UmmAlQura' && toHijri(date).m === 9) params.adjustments.isha += 30;
  const pt = new PrayerTimes(new Coordinates(lat, lng), date, params);
  return { fajr: pt.fajr, sunrise: pt.sunrise, dhuhr: pt.dhuhr, asr: pt.asr, maghrib: pt.maghrib, isha: pt.isha };
}

const dayAt = (now: Date, add: number) => new Date(now.getFullYear(), now.getMonth(), now.getDate() + add, 12);

/**
 * Sıradaki vakit. Yerin takvim günü telefonunkinden bir gün önce ya da sonra olabilir (Avustralya'da Mekke'ye bakmak),
 * bu yüzden dünden başlayarak ilk gelecek vakit aranır.
 */
export function nextPrayer(lat: number, lng: number, method: MethodId, now = new Date()): { key: PrayerKey; at: Date; prev: Date } {
  let prev: Date | null = null;
  for (let i = -1; i <= 3; i++) {
    const t = times(lat, lng, method, dayAt(now, i));
    for (const k of PRAYERS) {
      if (t[k] > now && prev) return { key: k, at: t[k], prev };
      prev = t[k];
    }
  }
  const t = times(lat, lng, method, dayAt(now, 1));
  return { key: 'fajr', at: t.fajr, prev: now };
}

/** Verilen saat dilimindeki takvim günü ("2027-01-04"); dilim yoksa telefonunki. */
export function civilDay(d: Date, tz?: string) {
  if (tz) {
    try {
      const p = dayFormat(tz).formatToParts(d);
      const g = (k: string) => p.find((x) => x.type === k)?.value ?? '';
      if (g('year')) return `${g('year')}-${g('month')}-${g('day')}`;
    } catch { /* dilim desteklenmiyor */ }
  }
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

/** O anın verilen saat dilimindeki günü, öğle saatiyle (hicrî gün ve haftanın günü bununla sorulur) */
export function placeDay(at: Date, tz?: string) {
  const [y, m, d] = civilDay(at, tz).split('-').map(Number);
  return new Date(y, m - 1, d, 12);
}

/** `day`in (cihazın gün/ay/yılı) verilen saat dilimindeki gece yarısı, ms. Dilim yoksa telefonunki. */
export function dayStart(day: Date, tz?: string) {
  const local = new Date(day.getFullYear(), day.getMonth(), day.getDate()).getTime();
  if (!tz) return local;
  const wall = Date.UTC(day.getFullYear(), day.getMonth(), day.getDate());
  try {
    // Dilimin farkı o anki duvar saatinden bulunur; ikinci adım yaz saati geçişini düzeltir
    const offset = (at: number) => {
      const [h, m] = fmtTime(new Date(at), tz).split(':').map(Number);
      const [y, mo, d] = civilDay(new Date(at), tz).split('-').map(Number);
      return Date.UTC(y, mo - 1, d, h, m) - Math.floor(at / 60000) * 60000;
    };
    const at = wall - offset(wall - offset(wall));
    return Number.isFinite(at) ? at : local;
  } catch {
    return local;
  }
}

/**
 * Ekranda gösterilecek günün vakitleri. Yatsı geçince yarının vakitleri döner; böylece vurgulanan
 * imsak ile geri sayımın saati aynı olur (küçük uygulama da böyle davranır). `date` o günün öğlesi (cihaz saatiyle),
 * `tomorrow` yerin takvimine göre yarın mı.
 */
export function shownDay(lat: number, lng: number, method: MethodId, now = new Date(), tz?: string) {
  const today = civilDay(now, tz);
  for (let i = -1; i <= 3; i++) {
    const date = dayAt(now, i);
    const t = times(lat, lng, method, date);
    if (t.isha > now) return { t, date, tomorrow: civilDay(date) > today };
  }
  const date = dayAt(now, 0);
  return { t: times(lat, lng, method, date), date, tomorrow: false };
}

export const qiblaDeg = (lat: number, lng: number) => Qibla(new Coordinates(lat, lng));

/** Telefonun saat dilimine göre yöntem */
export function guessMethod(): MethodId {
  let tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone ?? ''; } catch { /* yok */ }
  if (tz === 'Europe/Istanbul' || tz === 'Asia/Famagusta' || tz === 'Asia/Nicosia') return 'Turkey'; // Kıbrıs'ta da Diyanet'in vakitleri okunur
  if (tz === 'Asia/Riyadh' || tz === 'Asia/Aden' || tz === 'Asia/Qatar' || tz === 'Asia/Bahrain' || tz === 'Asia/Kuwait') return 'UmmAlQura';
  if (tz === 'Asia/Dubai' || tz === 'Asia/Muscat') return 'Dubai';
  if (tz.startsWith('America/')) return 'NorthAmerica';
  if (tz === 'Asia/Karachi' || tz === 'Asia/Kolkata' || tz === 'Asia/Dhaka') return 'Karachi';
  if (tz === 'Africa/Cairo') return 'Egyptian';
  return 'MuslimWorldLeague';
}

/** Elle seçilen şehrin ülkesinde yaygın yöntem (`cc`: "TR") */
export function countryMethod(cc: string): MethodId {
  if (cc === 'TR' || cc === 'CY') return 'Turkey';
  if (['SA', 'YE', 'QA', 'BH', 'KW'].includes(cc)) return 'UmmAlQura';
  if (cc === 'AE' || cc === 'OM') return 'Dubai';
  if (cc === 'US' || cc === 'CA') return 'NorthAmerica';
  if (['PK', 'IN', 'BD'].includes(cc)) return 'Karachi';
  return cc === 'EG' ? 'Egyptian' : 'MuslimWorldLeague';
}

/** Mekke ve Medine'nin 80 km çevresi: ezanlar Ümmü'l-Kurâ takvimiyle okunur. */
export function inHaramArea(lat: number, lng: number) {
  return Object.values(PLACES).some((p) => {
    const r = Math.PI / 180;
    const a = Math.sin(((p.lat - lat) * r) / 2) ** 2 + Math.cos(lat * r) * Math.cos(p.lat * r) * Math.sin(((p.lng - lng) * r) / 2) ** 2;
    return 6371 * 2 * Math.asin(Math.sqrt(a)) < 80;
  });
}
/** Seçilen yöntem; Mekke ve Medine'deyken hep Ümmü'l-Kurâ (Türkiye'de Diyanet'i seçip umreye giden, Harem'in ezanını görsün). */
export const methodAt = (lat: number, lng: number, chosen: MethodId): MethodId => (inHaramArea(lat, lng) ? 'UmmAlQura' : chosen);

const timeFormats = new Map<string, Intl.DateTimeFormat>();
const dayFormats = new Map<string, Intl.DateTimeFormat>();
function dayFormat(tz: string) {
  let f = dayFormats.get(tz);
  if (!f) {
    f = new Intl.DateTimeFormat('en-CA', { year: 'numeric', month: '2-digit', day: '2-digit', timeZone: tz });
    dayFormats.set(tz, f);
  }
  return f;
}

/** "05:12": her dilde 24 saat ve Batı rakamı. Dilim yoksa telefonun saati; Android'de Intl'in her çağrısı Java'ya gider, yalnız başka dilimde kullanılır */
export function fmtTime(d: Date, tz?: string) {
  if (Number.isNaN(d.getTime())) return '--:--';
  if (tz) {
    try {
      let f = timeFormats.get(tz);
      if (!f) {
        f = new Intl.DateTimeFormat('tr-TR', { hour: '2-digit', minute: '2-digit', timeZone: tz });
        timeFormats.set(tz, f);
      }
      return f.format(d);
    } catch { /* dilim desteklenmiyor */ }
  }
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
}

/** Uygulamanın saati telefonunkini tutmuyor: dilim uygulama açıkken değişmiş (`zone`: telefonun şimdiki dilimi, bkz. restart.ts) */
export const clockStale = (now: Date, zone: string) =>
  !!zone && (fmtTime(now, zone) !== fmtTime(now) || civilDay(now, zone) !== civilDay(now));
