// İslam eserleri (0.26.0): ana sayfada hangi yapının, hangi fotoğrafının (gündüz/gece) gösterileceği, uzaklığa göre
// sıralama ve fotoğraf atfı. Yakında (60 km) yapı varsa onlardan biri, yoksa en yakın altı yapıdan biri gösterilir;
// seçim her gün değişir (aynı gün hep aynı). Güneş ufkun 3° altına inince gece fotoğrafı olanlardan biri seçilir
// (Mekke'de gece hep Mescid-i Haram); hiçbirinin gece fotoğrafı yoksa gündüz fotoğrafı karartılır. Kalem çizimi
// görünümünde her çizimin gecesi de vardır: yapı gün boyu aynı kalır.
// React'sız; scripts/check-logic.ts'te test edilir.
import { DRAWN_FROM, type DrawingSource } from '../data/landmarkDrawings';
import { LANDMARKS, type CountryCode, type Landmark, type LandmarkPhoto } from '../data/landmarks';
import { dailyIndex } from './daily';
import type { Lang } from '../i18n/strings';
import { meters, type LatLng } from './transport';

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

/**
 * Ana sayfada bugün gösterilecek yapı; gece ise gece fotoğrafı olanlar arasından (varsa). `drawn` verilirse (kalem
 * çizimi görünümü) geceye bakılmaz, önce çizimi olanlar; yakında çizimi olan yoksa yine yakındaki yapı.
 */
export function landmarkFor(p: LatLng, day: Date, night = false, drawn?: (id: string) => boolean): Landmark {
  const all = byDistance(p);
  const near = all.filter((x) => x.km <= NEAR_KM);
  const zone = near.length ? near : all.slice(0, REGION_COUNT);
  const inked = drawn ? zone.filter((x) => drawn(x.lm.id)) : [];
  const lit = night ? zone.filter((x) => x.lm.night) : [];
  const from = inked.length ? inked : lit.length ? lit : zone;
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
  return `${word}: ${p.artist || 'Wikimedia Commons'} · ${licenseText(p, lang)}`;
}
const licenseText = (p: { license: string }, lang: Lang) => (/^public domain/i.test(p.license) ? { tr: 'kamu malı', en: 'public domain', ar: 'ملكية عامة' }[lang] : p.license);

/** Çizimin uyarlandığı fotoğraf; çizimi olmayan ya da kendi 3B modelimizden çizilen yapıda null */
export function drawingSource(lm: Landmark): DrawingSource | null {
  const from = DRAWN_FROM[lm.id];
  return from === 'day' ? lm.day : from === 'model' ? null : from ?? null;
}
/** Kaynak fotoğrafın sayfası (Commons ya da Flickr) */
export const sourcePage = (s: DrawingSource) => s.page ?? commonsPage(s.file!);

/** Çizimin atfı: hangi fotoğraftan uyarlandığı ve lisansı (CC lisansları değişikliğin belirtilmesini ister) */
export function drawingCredit(p: { artist: string; license: string }, lang: Lang): string {
  const word = { tr: 'Çizim · fotoğraf', en: 'Drawing after a photo by', ar: 'رسم عن صورة' }[lang];
  return `${word}${lang === 'en' ? '' : ':'} ${p.artist || 'Wikimedia Commons'} · ${licenseText(p, lang)}`;
}

/** Çizimin altındaki satır: fotoğraf atfı ya da kendi modelimizden çizildiği; çizimi olmayan yapıda null */
export function drawingLine(lm: Landmark, lang: Lang): string | null {
  const from = drawingSource(lm);
  if (from) return drawingCredit(from, lang);
  return DRAWN_FROM[lm.id] === 'model' ? { tr: 'Çizim · MATAF, yapının ölçülerinden', en: 'Drawing by MATAF, from the building’s measurements', ar: 'رسم من MATAF وفق قياسات المبنى' }[lang] : null;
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
