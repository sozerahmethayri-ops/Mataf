// Vakit yeri olarak seçilebilen şehirler: Türkiye'nin 81 ili ve ilçeleri, dünyanın büyük şehirleri (src/data/cities.ts,
// internetsiz). Listede olmayan yer Photon'la aranır. React'sız; scripts/check-logic.ts dener.
import { CITY_COUNTRIES, CITY_ZONES, TR_CITIES, WORLD_CITIES } from '@/data/cities';
import type { Lang } from '@/i18n/strings';
import { fold } from './quranNav';
import type { Place } from './transport';

type ML = Record<Lang, string>;
export type City = {
  name: ML;
  /** İlçenin ili, yabancı şehrin ülkesi; ilde ve ülkesi yazılmayan yerde yok */
  region?: ML;
  lat: number;
  lng: number;
  tz: string;
  /** Ülke kodu ("TR"); bilinmiyorsa boş. Hesap yöntemi buna göre (`countryMethod`) */
  cc: string;
};
export type Province = { city: City; towns: City[] };

const TR_ZONE = 'Europe/Istanbul';
const ml = (tr: string, en = '', ar = ''): ML => ({ tr, en: en || tr.replace(/İ/g, 'I'), ar: ar || en || tr });

let turkish: Province[] | null = null;
/** İller ve ilçeleri, alfabe sırasında */
export function provinces(): Province[] {
  if (turkish) return turkish;
  const out: Province[] = [];
  for (const line of TR_CITIES.split('\n')) {
    const town = line[0] === '-';
    const [name, lat, lng, ar] = (town ? line.slice(1) : line).split(';');
    const city: City = { name: ml(name, '', ar), lat: Number(lat), lng: Number(lng), tz: TR_ZONE, cc: 'TR' };
    const last = out[out.length - 1];
    if (town) last.towns.push({ ...city, region: last.city.name }); else out.push({ city, towns: [] });
  }
  return (turkish = out);
}

let abroad: { city: City; native: string }[] | null = null;
function world() {
  if (abroad) return abroad;
  const zones = CITY_ZONES.split('|');
  const countries = new Map(CITY_COUNTRIES.split('\n').map((l) => { const [cc, tr, en, ar] = l.split(';'); return [cc, ml(tr, en, ar)]; }));
  return (abroad = WORLD_CITIES.split('\n').map((l) => {
    const [cc, zone, lat, lng, tr, en, ar, native = ''] = l.split(';');
    return { city: { name: ml(tr, en, ar), region: countries.get(cc), lat: Number(lat), lng: Number(lng), tz: zones[Number(zone)], cc }, native };
  }));
}

/** Telefonun saat dilimindeki en kalabalık şehirler (en büyüğünün ülkesinden): arama yazılmadan gösterilir. Türkiye'de boş (iller listelenir) */
export function bigCities(tz: string, max = 12): City[] {
  if (tz === TR_ZONE) return [];
  const here = world().filter((e) => e.city.tz === tz);
  return here.filter((e) => e.city.cc === here[0].city.cc).slice(0, max).map((e) => e.city);
}

const plain = (s: string) => fold(s).replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
type Entry = { city: City; keys: string[]; region: string };
let index: { il: Entry[]; ilce: Entry[]; world: Entry[] } | null = null;
/** Arama kayıtları ilk aramada bir kez kurulur (~5000 yer) */
function entries() {
  if (index) return index;
  const entry = (city: City, native = ''): Entry => ({
    city,
    keys: [...new Set([city.name.tr, city.name.en, city.name.ar, native].filter(Boolean).map(plain))],
    region: city.region ? ` ${plain(`${city.region.tr} ${city.region.en} ${city.region.ar}`)}` : '',
  });
  const all = provinces();
  return (index = { il: all.map((p) => entry(p.city)), ilce: all.flatMap((p) => p.towns.map((c) => entry(c))), world: world().map((e) => entry(e.city, e.native)) });
}

/** 0 tam ad, 1 adın başı, 2 sözcük başı, 3 adın içinde, 4 ilin ya da ülkenin adı ("almanya"); -1 yok */
function rank(e: Entry, q: string) {
  let best = -1;
  for (const k of e.keys) {
    const r = k === q ? 0 : k.startsWith(q) ? 1 : k.includes(` ${q}`) ? 2 : q.length > 2 && k.includes(q) ? 3 : -1;
    if (r >= 0 && (best < 0 || r < best)) best = r;
  }
  return best < 0 && q.length > 2 && e.region.includes(` ${q}`) ? 4 : best;
}

/**
 * İl, ilçe ya da şehir araması; üç dildeki ve yerel adıyla ("Köln", "Cologne"). "edremit van" gibi aramada sondaki
 * sözcükler ilin ya da ülkenin adıyla eşleşir; "istanbul" yazınca ilçeleri de gelir. Eşitlikte Türkiye önce (İngilizce ve Arapçada iller, dünya, ilçeler),
 * sonra nüfus.
 */
export function findCities(query: string, lang: Lang, max = 40): City[] {
  const q = plain(query);
  if (!q) return [];
  const e = entries();
  const words = q.split(' ');
  const out: { city: City; r: number }[] = [];
  for (const x of lang === 'tr' ? [...e.il, ...e.ilce, ...e.world] : [...e.il, ...e.world, ...e.ilce]) {
    let r = rank(x, q);
    for (let n = words.length - 1; r < 0 && n > 0; n--) {
      if (words.slice(n).every((w) => x.region.includes(` ${w}`))) r = rank(x, words.slice(0, n).join(' '));
    }
    if (r >= 0) out.push({ city: x.city, r });
  }
  out.sort((a, b) => a.r - b.r);
  // Ad tutunca içinde geçenler gürültü: "ankara" yazana Lenkeran çıkıyordu
  return out.filter((x) => x.r !== 3 || out[0].r > 1).slice(0, max).map((x) => x.city);
}

/**
 * Elle seçilen yer yolculukta eskidi mi: telefon, yer seçildiğinden beri başka saat dilimine geçti ve seçilen yer o dilimde
 * değil. Evde Üsküdar'ı seçip Mekke'ye gidenin vakitleri ve ezanları İstanbul'a göre kalırdı. Uzaktaki bir şehri bilerek
 * seçene (Almanya'da oturup memleketine bakan) sorulmaz: telefonun dilimi seçimden sonra değişmemiştir.
 */
export const placeOutdated = (chosenIn: string | undefined, placeTz: string, phone: string) =>
  !!chosenIn && !!phone && phone !== chosenIn && phone !== placeTz;

type LatLng = { lat: number; lng: number };
const far = (a: LatLng, b: LatLng) => {
  const x = (((b.lng - a.lng + 540) % 360) - 180) * Math.cos((((a.lat + b.lat) / 2) * Math.PI) / 180);
  return x * x + (b.lat - a.lat) ** 2;
};
/** Photon'dan gelen yer. Saat dilimini Photon bilmez: aynı ülkenin listedeki en yakın şehrinden alınır */
export function cityFromPlace(p: Place, lang: Lang): City {
  const cc = p.cc ?? '';
  const all = world();
  const same = all.filter((e) => e.city.cc === cc);
  const near = cc === 'TR' ? null : (same.length ? same : all).reduce((a, b) => (far(b.city, p) < far(a.city, p) ? b : a)).city;
  const one = (s: string): ML => ({ tr: s, en: s, ar: s });
  const region = p.sub.split(', ').slice(-2).join(lang === 'ar' ? '، ' : ', ');
  return { name: one(p.name), ...(region ? { region: one(region) } : null), lat: p.lat, lng: p.lng, tz: near?.tz ?? TR_ZONE, cc: cc || (near?.cc ?? '') };
}

/** Tek satırda: "Kadıköy, İstanbul"; "Tunus, Tunus" yerine "Tunus" */
export const cityLabel = (c: City, lang: Lang) => [...new Set([c.name[lang], c.region?.[lang]].filter(Boolean))].join(lang === 'ar' ? '، ' : ', ');
export const sameCity = (a?: City | null, b?: City | null) => !!a && !!b && a.lat === b.lat && a.lng === b.lng;
