// Ramazan: imsakiyenin günleri, vakit kartının iftar ve sahur sözü. React'sız; scripts/check-logic.ts dener.
// Günler Ümmü'l-Kurâ takvimindendir (services/hijri); ülkenin ilanı bir gün farklı olabilir, gösteren ekran bunu söyler.
import { toHijri, upcomingSpecials } from './hijri';
import type { PrayerKey } from './prayer';

const RAMADAN = 9;
const plusDays = (d: Date, n: number) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n, 12);

export const isRamadan = (day: Date) => toHijri(day).m === RAMADAN;

/** İçinde bulunulan ya da sıradaki Ramazan'ın günleri (29 ya da 30) */
export function ramadanDays(from: Date): Date[] {
  const h = toHijri(from);
  let start = plusDays(from, 1 - h.d); // ayın ilk günü
  // Aylar 29 ya da 30 gün: arada kalan aylar 29'ar gün atlanır, kalanı tek tek
  if (h.m !== RAMADAN) for (start = plusDays(start, ((RAMADAN - h.m + 12) % 12) * 29); !isRamadan(start); ) start = plusDays(start, 1);
  const out: Date[] = [];
  for (let d = start; isRamadan(d); d = plusDays(d, 1)) out.push(d);
  return out;
}

/** `from`dan başlayarak `n` gün */
export const nextDays = (from: Date, n: number) => Array.from({ length: n }, (_, i) => plusDays(from, i));

/** Günlere düşen kandil ve bayramların adları; kandil, gecesinin başladığı akşamın gününde (Diyanet takvimi gibi) */
export function marksOn(days: Date[]) {
  const out = new Map<string, { tr: string; en: string; ar: string }[]>();
  for (const x of upcomingSpecials(days[0], 99, days.length)) {
    if (x.inDays >= days.length) continue;
    const key = x.date.toDateString();
    out.set(key, [...(out.get(key) ?? []), x.s.name]);
  }
  return out;
}

/** Ramazan'da vakit kartının sözü: sıradaki vakit akşamsa iftar, imsaksa sahurun bitimi. `day`: o vaktin günü */
export function fastWord(next: PrayerKey, day: Date): 'iftar' | 'suhoor' | null {
  if ((next !== 'maghrib' && next !== 'fajr') || !isRamadan(day)) return null;
  return next === 'maghrib' ? 'iftar' : 'suhoor';
}

/** Oruçluyken iftara kalan dakika; Ramazan değilse, iftardan sonra ve sıradaki vakit zaten akşamken null */
export function minutesToIftar(now: Date, day: Date, t: Record<PrayerKey, Date>): number | null {
  if (now < t.fajr || now >= t.asr || !isRamadan(day)) return null;
  return Math.round((t.maghrib.getTime() - now.getTime()) / 60e3);
}
