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

let abroad: City[] | null = null;
function world() {
  if (abroad) return abroad;
  const zones = CITY_ZONES.split('|');
  const countries = new Map(CITY_COUNTRIES.split('\n').map((l) => { const [cc, tr, en, ar] = l.split(';'); return [cc, ml(tr, en, ar)]; }));
  return (abroad = WORLD_CITIES.split('\n').map((l) => {
    const [cc, zone, lat, lng, tr, en, ar] = l.split(';'); // sonuncusu yerel ad, yalnız aramada
    return { name: ml(tr, en, ar), region: countries.get(cc), lat: Number(lat), lng: Number(lng), tz: zones[Number(zone)], cc };
  }));
}

/** Telefonun saat dilimindeki en kalabalık şehirler (en büyüğünün ülkesinden): arama yazılmadan gösterilir. Türkiye'de boş (iller listelenir) */
export function bigCities(tz: string, max = 12): City[] {
  if (tz === TR_ZONE) return [];
  const here = world().filter((c) => c.tz === tz);
  return here.filter((c) => c.cc === here[0].cc).slice(0, max);
}

const plain = (s: string) => fold(s).replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
/** Bütün listenin sade hâli, satır ve sütunları asıl listeyle aynı. Adları tek tek çevirmek Android'de saniyeler sürüyor */
const plainRows = (list: string) => fold(list).replace(/[ /(),–&،\u200c]+/g, ' ').replace(/ (?=[;\n])/g, '').split('\n').map((l) => l.split(';'));
/** `names`: bütün dillerdeki adları, ";ankara;أنقره;"; `region`: ilin ya da ülkenin adları, " almanya germany ألمانيا" */
type Entry = { city: City; names: string; region: string };
let index: { il: Entry[]; ilce: Entry[]; world: Entry[] } | null = null;
/** Arama kayıtları bir kez kurulur (~5000 yer); ekran, ilk harf beklemesin diye açılınca çağırır */
export function cityIndex() {
  if (index) return index;
  const il: Entry[] = [];
  const ilce: Entry[] = [];
  const rows = plainRows(TR_CITIES);
  let n = 0;
  for (const p of provinces()) {
    const [name, , , ar = ''] = rows[n++];
    il.push({ city: p.city, names: `;${name};${ar};`, region: '' });
    const region = ` ${name} ${ar}`;
    for (const city of p.towns) { const [tr, , , arab = ''] = rows[n++]; ilce.push({ city, names: `;${tr};${arab};`, region }); }
  }
  const countries = new Map(plainRows(CITY_COUNTRIES).map(([cc, ...names]) => [cc, ` ${names.join(' ')}`]));
  const abroadRows = plainRows(WORLD_CITIES);
  return (index = { il, ilce, world: world().map((city, i) => {
    const [cc, , , , ...names] = abroadRows[i];
    return { city, names: `;${names.join(';')};`, region: countries.get(cc) ?? '' };
  }) });
}

/** Sorguya uygunluk: 0 tam ad, 1 adın başı, 2 sözcük başı, 3 adın içinde, 4 ilin ya da ülkenin adı ("almanya"); -1 yok */
function ranker(q: string) {
  const start = `;${q}`;
  const full = `;${q};`;
  const word = ` ${q}`;
  const long = q.length > 2;
  return ({ names, region }: Entry) => {
    if (names.includes(q)) {
      if (names.includes(start)) return names.includes(full) ? 0 : 1;
      if (names.includes(word)) return 2;
      if (long) return 3;
    }
    return long && region.includes(word) ? 4 : -1;
  };
}

/**
 * İl, ilçe ya da şehir araması; üç dildeki ve yerel adıyla ("Köln", "Cologne"). "edremit van" gibi aramada sondaki
 * sözcükler ilin ya da ülkenin adıyla eşleşir; "istanbul" yazınca ilçeleri de gelir. Eşitlikte Türkiye önce (İngilizce ve Arapçada iller, dünya, ilçeler),
 * sonra nüfus.
 */
export function findCities(query: string, lang: Lang, max = 40): City[] {
  const q = plain(query);
  if (!q) return [];
  const e = cityIndex();
  const words = q.split(' ');
  const rank = ranker(q);
  // Sondaki 1, 2… sözcük ilin ya da ülkenin adı sayılınca kalan ad
  const splits = words.slice(1).map((_, i) => ({ rank: ranker(words.slice(0, -1 - i).join(' ')), rest: words.slice(-1 - i).map((w) => ` ${w}`) }));
  const out: { city: City; r: number }[] = [];
  for (const list of lang === 'tr' ? [e.il, e.ilce, e.world] : [e.il, e.world, e.ilce]) {
    for (const x of list) {
      let r = rank(x);
      for (let i = 0; r < 0 && i < splits.length; i++) if (splits[i].rest.every((w) => x.region.includes(w))) r = splits[i].rank(x);
      if (r >= 0) out.push({ city: x.city, r });
    }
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
  const same = all.filter((c) => c.cc === cc);
  const near = cc === 'TR' ? null : (same.length ? same : all).reduce((a, b) => (far(b, p) < far(a, p) ? b : a));
  const one = (s: string): ML => ({ tr: s, en: s, ar: s });
  const region = p.sub.split(', ').slice(-2).join(lang === 'ar' ? '، ' : ', ');
  return { name: one(p.name), ...(region ? { region: one(region) } : null), lat: p.lat, lng: p.lng, tz: near?.tz ?? TR_ZONE, cc: cc || (near?.cc ?? '') };
}

/** Tek satırda: "Kadıköy, İstanbul"; "Tunus, Tunus" yerine "Tunus" */
export const cityLabel = (c: City, lang: Lang) => [...new Set([c.name[lang], c.region?.[lang]].filter(Boolean))].join(lang === 'ar' ? '، ' : ', ');
export const sameCity = (a?: City | null, b?: City | null) => !!a && !!b && a.lat === b.lat && a.lng === b.lng;
