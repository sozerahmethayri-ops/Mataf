// İslam eserleri (0.26.0): ana sayfada hangi yapının, hangi fotoğrafının (gündüz/gece) gösterileceği, uzaklığa göre
// sıralama ve fotoğraf atfı. Yakında (60 km) yapı varsa onlardan biri, yoksa en yakın altı yapıdan biri gösterilir;
// seçim her gün değişir (aynı gün hep aynı). Güneş ufkun 3° altına inince gece fotoğrafı olanlardan biri seçilir
// (Mekke'de gece hep Mescid-i Haram); hiçbirinin gece fotoğrafı yoksa gündüz fotoğrafı karartılır.
// React'sız; scripts/check-logic.ts'te test edilir.
import { COUNTRIES, LANDMARKS, type CountryCode, type Landmark, type LandmarkPhoto } from '../data/landmarks';
import { dailyIndex } from './daily';
import { meters, type LatLng } from './transport';

type Lang = 'tr' | 'en' | 'ar';

/** Bu uzaklığın içindeki yapılar "yakın" sayılır (km) */
export const NEAR_KM = 60;
/** Yakında yapı yoksa en yakın kaç yapı arasından seçilir */
export const REGION_COUNT = 6;
/** Güneş bundan alçaksa gece fotoğrafı (derece) */
export const NIGHT_ALT = -3;

export const landmarkById = (id?: string | null) => LANDMARKS.find((l) => l.id === id) ?? null;

/** Yapılar, konuma uzaklığa göre (km) */
export function byDistance(p: LatLng): { lm: Landmark; km: number }[] {
  return LANDMARKS.map((lm) => ({ lm, km: meters(p, lm) / 1000 })).sort((a, b) => a.km - b.km);
}

/** Ana sayfada bugün gösterilecek yapı; gece ise gece fotoğrafı olanlar arasından (varsa) */
export function landmarkFor(p: LatLng, day: Date, night = false): Landmark {
  const all = byDistance(p);
  const near = all.filter((x) => x.km <= NEAR_KM);
  const pool = near.length ? near : all.slice(0, REGION_COUNT);
  const lit = night ? pool.filter((x) => x.lm.night) : [];
  const from = lit.length ? lit : pool;
  return from[dailyIndex(day, from.length)].lm;
}

export type Shot = { photo: LandmarkPhoto; key: string; night: boolean; dim: boolean };

/** Güneşin yüksekliğine göre fotoğraf: gece fotoğrafı varsa o; yoksa gündüz fotoğrafı karartılarak */
export function shotFor(lm: Landmark, sunAlt: number): Shot {
  const night = sunAlt < NIGHT_ALT;
  if (night && lm.night) return { photo: lm.night, key: `${lm.id}-n`, night: true, dim: false };
  return { photo: lm.day, key: `${lm.id}-d`, night, dim: night };
}

/** Listedeki küçük resim: aynı dosyanın 250 px kopyası (Commons'un standart genişliklerinden) */
export const thumbUrl = (p: LandmarkPhoto) => p.url.replace('/960px-', '/250px-');

/** Commons'taki dosya sayfası */
export const commonsPage = (file: string) => `https://commons.wikimedia.org/wiki/File:${encodeURIComponent(file.replace(/ /g, '_'))}`;

/** Fotoğraf atfı: "Foto: Arild Vågen · CC BY-SA 3.0"; çeken bilinmiyorsa Commons */
export function creditText(p: LandmarkPhoto, lang: Lang): string {
  const word = { tr: 'Foto', en: 'Photo', ar: 'تصوير' }[lang];
  const lic = /^public domain/i.test(p.license) ? { tr: 'kamu malı', en: 'public domain', ar: 'ملكية عامة' }[lang] : p.license;
  return p.artist ? `${word}: ${p.artist} · ${lic}` : `${word}: Wikimedia Commons · ${lic}`;
}

/** Uzaklık yazısı: "3,4 km", "1.240 km" */
export function kmText(km: number, lang: Lang): string {
  if (km < 1) return `${Math.max(50, Math.round((km * 1000) / 50) * 50)} m`;
  const n = km < 10 ? Math.round(km * 10) / 10 : Math.round(km);
  return `${n.toLocaleString(lang === 'tr' ? 'tr-TR' : 'en-US')} km`;
}

/** Ülkelere göre gruplanmış liste: ülkeler en yakın yapılarına göre, yapılar ülke içinde uzaklığa göre */
export function groupByCountry(p: LatLng): { country: CountryCode; items: { lm: Landmark; km: number }[] }[] {
  const out: { country: CountryCode; items: { lm: Landmark; km: number }[] }[] = [];
  for (const x of byDistance(p)) {
    const g = out.find((o) => o.country === x.lm.country);
    if (g) g.items.push(x);
    else out.push({ country: x.lm.country, items: [x] });
  }
  return out;
}

export { COUNTRIES };
