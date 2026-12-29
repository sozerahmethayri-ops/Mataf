// Acil numaralar hangi ülkeye göre gösterilsin: önce konum, konum yoksa telefonun saat dilimi. Yalnız saat dilimine
// bakılınca umreye giden ve saati İstanbul'da kalan telefon Mekke'de 112 gösteriyordu; Almanya'daki kullanıcı da Suudi
// numaralarını (0.28.0). İnternetsiz ve React'sız; scripts/check-logic.ts dener.
import { insidePoly } from './hac';
import type { LatLng } from './transport';

export type Country = 'sa' | 'tr' | 'other';

/**
 * Suudi Arabistan'ın sade sınırı (enlem, boylam): Natural Earth 1:110m (kamu malı). Kızıldeniz ve Körfez kıyısı ~25 km
 * dışarı alındı (Cidde sahili, Cizan, Hobar içeride kalsın); Bahreyn, Katar, Kuveyt, BAE ve Ürdün dışarıdadır.
 */
const SAUDI: [number, number][] = [
  [16.3, 42.6], [16.7, 42.3], [17.08, 42.05], [17.47, 41.97], [17.83, 41.45], [18.67, 40.92], [19.49, 40.64], [20.17, 39.95], [20.34, 39.5],
  [21.29, 38.84], [21.99, 38.72], [22.58, 38.77], [23.69, 38.19], [24.08, 37.72], [24.29, 37.18], [24.86, 36.85], [25.6, 36.63], [25.83, 36.34],
  [26.57, 35.95], [27.38, 35.34], [27.9, 35], [27.9, 34.55], [28.61, 34.7], [28.96, 34.75], [29.36, 34.93], [29.2, 36.07], [29.51, 36.5],
  [29.87, 36.74], [30, 37.5], [30.34, 37.67], [30.51, 38], [31.51, 37], [32.01, 39], [32.16, 39.2], [31.89, 40.4], [31.19, 41.89], [29.18, 44.71],
  [29.1, 46.57], [29, 47.46], [28.53, 47.71], [28.55, 48.55], [27.75, 49.05], [27.5, 49.55], [27.2, 49.75], [26.8, 50.3], [26.28, 50.32],
  [25.94, 50.25], [25.61, 50.3], [25.33, 50.6], [25, 50.66], [24.75, 50.81], [24.56, 51.11], [24.63, 51.39], [24.25, 51.58], [24.01, 51.62],
  [23, 52], [22.5, 55.01], [22.71, 55.21], [22, 55.67], [20, 55], [19, 52], [18.62, 49.12], [18.17, 48.18], [17.12, 47.47], [16.95, 47],
  [17.28, 46.75], [17.23, 46.37], [17.33, 45.4], [17.43, 45.22], [17.41, 44.06], [17.32, 43.79], [17.58, 43.38], [17.09, 43.12], [16.67, 43.22],
];
/** Türkiye'nin kutusuna komşu ülkelerin kenarları da girer: telefonun saati oraya aitse Türkiye sayılmaz */
const TR_BOX = { south: 35.8, north: 42.15, west: 25.6, east: 44.85 };
const TR_NEIGHBOURS = ['Athens', 'Sofia', 'Damascus', 'Baghdad', 'Tbilisi', 'Yerevan', 'Tehran', 'Baku', 'Nicosia', 'Famagusta', 'Beirut'];

export function countryAt(p: LatLng | null, tz: string): Country {
  if (!p) return tz === 'Asia/Riyadh' ? 'sa' : tz === 'Europe/Istanbul' ? 'tr' : 'other';
  if (insidePoly(p, SAUDI)) return 'sa';
  const box = p.lat > TR_BOX.south && p.lat < TR_BOX.north && p.lng > TR_BOX.west && p.lng < TR_BOX.east;
  return box && !TR_NEIGHBOURS.some((c) => tz.endsWith(`/${c}`)) ? 'tr' : 'other';
}

/**
 * Kayıtlı konum hâlâ geçerli mi: telefon, konum yazıldığından beri (`zone`) başka saat dilimine geçtiyse yolculuktadır.
 * Dilimi yazılmamış eski kayıtta ülkeye bakılır; telefonun dilimi okunamıyorsa kayıt geçerlidir.
 */
export function placeStillHere(p: LatLng & { zone?: string }, phone: string) {
  if (!phone) return true;
  return p.zone ? p.zone === phone : countryAt(p, phone) === countryAt(null, phone);
}

export function deviceZone() {
  try { return Intl.DateTimeFormat().resolvedOptions().timeZone ?? ''; } catch { return ''; }
}
