// Kerahat vakitleri ve tavaf namazının beklemesi (0.30.0). React'sız; scripts/check-logic.ts dener.
// Süreler yaklaşıktır (Diyanet Din İşleri Yüksek Kurulu): güneş doğduktan sonra ve batmadan önce 40–50 dakika (burada
// 45), öğle vaktinden önce yaklaşık 10 dakika. Kaynakların adresleri data/travelPrayer.ts'te.
import { PLACES, placeDay, times, type DayTimes } from './prayer';

const MIN = 60e3;
const SUN = 45 * MIN;
const NOON = 10 * MIN;

const shift = (d: Date, ms: number) => new Date(d.getTime() + ms);
const within = (now: Date, from: Date, to: Date) => now >= from && now < to;

export type Kerahat = { id: 'sunrise' | 'noon' | 'sunset'; from: Date; to: Date };

export function kerahatTimes(t: DayTimes): Kerahat[] {
  return [
    { id: 'sunrise', from: t.sunrise, to: shift(t.sunrise, SUN) },
    { id: 'noon', from: shift(t.dhuhr, -NOON), to: t.dhuhr },
    { id: 'sunset', from: shift(t.maghrib, -SUN), to: t.maghrib },
  ];
}

export const kerahatNow = (t: DayTimes, now: Date) => kerahatTimes(t).find((k) => within(now, k.from, k.to)) ?? null;

/**
 * Tavaf namazı Hanefîlere göre şimdi kılınmıyorsa ne zaman kılınacağı: sabah namazından sonra güneş doğup kerahat
 * çıkınca, öğleden hemen önce öğle vakti girince, ikindi namazından sonra akşam olunca. Beklemek gerekmiyorsa null.
 */
export function tawafPrayerWait(t: DayTimes, now: Date): { when: 'morning' | 'noon' | 'afternoon'; until: Date } | null {
  if (within(now, t.fajr, shift(t.sunrise, SUN))) return { when: 'morning', until: shift(t.sunrise, SUN) };
  if (within(now, shift(t.dhuhr, -NOON), t.dhuhr)) return { when: 'noon', until: t.dhuhr };
  if (within(now, t.asr, t.maghrib)) return { when: 'afternoon', until: t.maghrib };
  return null;
}

/** Mescid-i Haram'da şu an tavafını bitiren için (Ümmü'l-Kurâ vakitleriyle) */
export const haramWait = (now: Date) =>
  tawafPrayerWait(times(PLACES.makkah.lat, PLACES.makkah.lng, 'UmmAlQura', placeDay(now, PLACES.makkah.tz)), now);
