// Ulaşım: dünya genelinde yer arama, yürüme/araç rotası ve toplu taşıma.
// Saf TypeScript (React Native'e bağlı değil) — scripts/check-logic.ts sahte yanıtlarla test eder.
//
// Kaynaklar ve koşullar:
//  • Yer arama: Photon (photon.komoot.io, OpenStreetMap) — makul kullanım; yoğun kullanımda kendi sunucunuz.
//  • Yürüme / araç: FOSSGIS OSRM (routing.openstreetmap.de) — OpenStreetMap, ODbL.
//  • Toplu taşıma: Transitous (api.transitous.org, MOTIS 2; /api/v5). Koşullar: açık kaynak (MATAF: MIT) + ticari olmayan proje,
//    her istekte uygulama adı/sürümü/iletişim içeren User-Agent, transitous.org/sources bağlantısı,
//    günde ~720 /plan isteğini aşmamak. Bu yüzden yalnız EXPO_PUBLIC_TRANSITOUS_CONTACT tanımlıysa açılır.

export type LatLng = { lat: number; lng: number };
export type Fetcher = (url: string, init?: { headers?: Record<string, string>; signal?: AbortSignal }) => Promise<{ ok: boolean; status: number; json: () => Promise<unknown> }>;

/** `local`: yerel dildeki ad (ör. المسجد الحرام) — şoföre gösterilen kartta en büyük yazı. `cc`: ülke kodu ("TR"). */
export type Place = { id: string; name: string; sub: string; lat: number; lng: number; kind?: string; local?: string; cc?: string };

// ── Yer arama (Photon) ──
type PhotonFeature = { geometry: { coordinates: [number, number] }; properties: Record<string, string | number | undefined> };
type PhotonJson = { features?: PhotonFeature[] };
export function parsePhoton(json: PhotonJson): Place[] {
  const out: Place[] = [];
  for (const f of json.features ?? []) {
    const p = f.properties;
    const [lng, lat] = f.geometry?.coordinates ?? [];
    if (lat == null || lng == null) continue;
    const street = [p.street, p.housenumber].filter(Boolean).join(' ');
    const name = String(p.name ?? street ?? '') || street || String(p.city ?? '');
    if (!name) continue;
    const sub = [p.name ? street : '', p.district, p.city, p.state, p.country].filter((x) => x && x !== name).join(', ');
    out.push({ id: `${p.osm_type ?? ''}${p.osm_id ?? out.length}`, name, sub, lat, lng, kind: p.osm_value ? String(p.osm_value) : undefined, ...(p.countrycode ? { cc: String(p.countrycode) } : null) });
  }
  return out;
}
/** Photon dili: İngilizcede İngilizce ad; Türkçe ve Arapça desteklenmediği için yerel ad döner. */
const photonLang = (lang: string) => (['en', 'de', 'fr', 'it'].includes(lang) ? `&lang=${lang}` : '');
export function photonUrl(q: string, near: LatLng | null, lang: string) {
  const bias = near ? `&lat=${near.lat.toFixed(4)}&lon=${near.lng.toFixed(4)}` : '';
  return `https://photon.komoot.io/api/?q=${encodeURIComponent(q)}&limit=8${bias}${photonLang(lang)}`;
}

/** Yalnız yerleşim yerleri (şehir, ilçe, köy): vakit yeri araması */
export const photonCityUrl = (q: string, lang: string) => `https://photon.komoot.io/api/?q=${encodeURIComponent(q)}&limit=8&layer=city&layer=district&layer=locality${photonLang(lang)}`;

export const photonReverseUrl = (p: LatLng, lang: string) => `https://photon.komoot.io/reverse?lat=${p.lat.toFixed(6)}&lon=${p.lng.toFixed(6)}&limit=1${photonLang(lang)}`;
export const placeLine = (p: Place) => [p.name, p.sub].filter(Boolean).join(', ');

type PhoneAddress = Partial<Record<'name' | 'street' | 'streetNumber' | 'district' | 'city' | 'country', string | null>>;
/**
 * Telefonun verdiği adres tek satırda. Android `name` alanına çoğu zaman kapı numarasını ya da artı kodunu ("CRFG+5FQ")
 * yazar: numara iki kez, kod boşuna görünmesin (0.28.0).
 */
export function addressLine(a: PhoneAddress): string {
  const street = [a.street, a.streetNumber].filter(Boolean).join(' ');
  const again = [a.street, a.streetNumber, street, `${a.streetNumber} ${a.street}`].includes(a.name);
  const code = /^[2-9CFGHJMPQRVWX]{4,8}\+[2-9CFGHJMPQRVWX]{2,3}$/i.test(a.name ?? '');
  return [again || code ? '' : a.name, street, a.district, a.city, a.country].filter((x, i, all) => x && all.indexOf(x) === i).join(', ');
}

/** Latin dışı yazı (Arap, Kiril, Yunan, Çin…): Türkçe ve İngilizce arayüzü kullanan çoğu kişi okuyamaz */
export const otherScript = (s: string) => /[\u0370-\u1DFF\u2E80-\uFFEF]/.test(s);
/**
 * Photon'dan yer ya da adres. Türkçe ve İngilizce kullanıcı adı Latin harfleriyle okur; yerel yazıdaki adı `local`'de
 * kalır (şoför kartı). Photon Türkçe bilmediği için yerel ad döner: Mekke'de otel arayan Türkçe kullanıcıya sonuçlar
 * Arap harfleriyle geliyordu (0.28.0). İkinci istek yalnız gerekince gider.
 */
export async function photonPlaces(url: (lang: string) => string, lang: string, get: (url: string) => Promise<PhotonJson>): Promise<Place[]> {
  const raw = await get(url(lang));
  const first = parsePhoton(raw);
  if (lang === 'ar') return first;
  const en = lang === 'en';
  const again = en ? (raw.features ?? []).some((f) => f.properties.countrycode === 'SA') : first.some((p) => otherScript(p.name + p.sub));
  if (!again) return first;
  const second = new Map(parsePhoton(await get(url(en ? '' : 'en')).catch(() => ({}))).map((p) => [p.id, p]));
  return first.map((p) => {
    const mate = second.get(p.id);
    const native = en ? mate?.name : p.name;
    const name = !otherScript(p.name) ? p.name : mate && !otherScript(mate.name) ? mate.name : p.name;
    const sub = otherScript(p.sub) && mate ? mate.sub : p.sub;
    return { ...p, name, sub, ...(native && native !== name && otherScript(native) ? { local: native } : null) };
  });
}

/** Kuş uçuşu mesafe (m). */
export function meters(a: LatLng, b: LatLng) {
  const R = 6371000;
  const r = Math.PI / 180;
  const dLat = (b.lat - a.lat) * r;
  const dLng = (b.lng - a.lng) * r;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
}
/** Rota sunucusuna ulaşılamazsa kaba tahmin: yollar kuş uçuşundan ~%30 uzun. */
export function roughRoute(from: LatLng, to: LatLng, mode: 'foot' | 'car'): StreetRoute {
  const m = meters(from, to) * 1.3;
  return { coords: [from, to], meters: m, seconds: mode === 'foot' ? m / 1.25 : m / 8.3 + 120, approximate: true };
}

// ── Yürüme / araç (OSRM) ──
/** Adım adım yönlendirmenin bir adımı (OSRM manevrası); idx: rotanın koordinatlarında manevranın yeri */
export type NavStep = { type: string; modifier?: string; exit?: number; name: string; distance: number; loc: LatLng; idx: number };
export type StreetRoute = { coords: LatLng[]; meters: number; seconds: number; approximate: boolean; steps?: NavStep[] };
export function osrmUrl(from: LatLng, to: LatLng, profile: 'foot' | 'car') {
  return `https://routing.openstreetmap.de/routed-${profile}/route/v1/driving/${from.lng},${from.lat};${to.lng},${to.lat}?overview=full&geometries=geojson&steps=true`;
}
type OsrmStep = { distance: number; name?: string; maneuver: { type: string; modifier?: string; exit?: number; location: [number, number] } };
export function parseOsrm(json: { routes?: { distance: number; duration: number; geometry: { coordinates: [number, number][] }; legs?: { steps?: OsrmStep[] }[] }[] }): StreetRoute | null {
  const r = json.routes?.[0];
  if (!r) return null;
  const coords = r.geometry.coordinates.map(([lng, lat]) => ({ lat, lng }));
  // Her manevrayı rotadaki en yakın noktaya bağla (sırayla ilerleyerek: aynı yerden iki kez geçen rotada karışmasın)
  let from = 0;
  const steps: NavStep[] = (r.legs ?? []).flatMap((l) => l.steps ?? []).map((st) => {
    const loc = { lat: st.maneuver.location[1], lng: st.maneuver.location[0] };
    let best = from;
    let bd = Infinity;
    for (let i = from; i < coords.length; i++) {
      const d = meters(coords[i], loc);
      if (d < bd) { bd = d; best = i; }
      if (bd < 1) break;
    }
    from = best;
    return { type: st.maneuver.type, modifier: st.maneuver.modifier, exit: st.maneuver.exit, name: st.name ?? '', distance: st.distance, loc, idx: best };
  });
  return { coords, meters: r.distance, seconds: r.duration, approximate: false, ...(steps.length ? { steps } : null) };
}

// ── Toplu taşıma (Transitous / MOTIS 2) ──
export type LegKind = 'walk' | 'bus' | 'metro' | 'tram' | 'train' | 'ferry' | 'other';
export type TransitLeg = {
  kind: LegKind; mode: string; line: string; headsign?: string; agency?: string;
  from: { name: string; time: string }; to: { name: string; time: string };
  minutes: number; stops: number; meters?: number; color?: string; textColor?: string; coords: LatLng[];
};
export type Itinerary = {
  minutes: number; start: string; end: string; transfers: number; legs: TransitLeg[];
  /** Sefer saati yok, süre yaklaşık (çevrimdışı raylı sistem tarifi) */
  approx?: boolean;
  source?: 'osm' | 'transitous';
};

export function legKind(mode: string): LegKind {
  const m = mode.toUpperCase();
  if (m === 'WALK') return 'walk';
  if (m === 'BUS' || m === 'COACH') return 'bus';
  if (m === 'SUBWAY' || m === 'METRO') return 'metro';
  if (m === 'TRAM' || m === 'CABLE_CAR' || m === 'FUNICULAR') return 'tram';
  if (['RAIL', 'SUBURBAN', 'REGIONAL_RAIL', 'REGIONAL_FAST_RAIL', 'HIGHSPEED_RAIL', 'LONG_DISTANCE', 'NIGHT_RAIL'].includes(m)) return 'train';
  if (m === 'FERRY') return 'ferry';
  return 'other';
}

/** Google kodlu çoklu çizgi çözücü (MOTIS: precision 6 ya da 7). */
export function decodePolyline(str: string, precision = 6): LatLng[] {
  const f = 10 ** precision;
  const out: LatLng[] = [];
  let i = 0, lat = 0, lng = 0;
  while (i < str.length) {
    for (const which of [0, 1]) {
      let shift = 0, result = 0, b: number;
      do { b = str.charCodeAt(i++) - 63; result |= (b & 0x1f) << shift; shift += 5; } while (b >= 0x20 && i < str.length + 1);
      const d = result & 1 ? ~(result >> 1) : result >> 1;
      if (which === 0) lat += d; else lng += d;
    }
    out.push({ lat: lat / f, lng: lng / f });
  }
  return out;
}

type MotisPlace = { name: string; lat: number; lon: number };
type MotisLeg = {
  mode: string; startTime: string; endTime: string; duration: number; from: MotisPlace; to: MotisPlace;
  routeShortName?: string; displayName?: string; headsign?: string; agencyName?: string; routeColor?: string; routeTextColor?: string;
  distance?: number; intermediateStops?: unknown[]; legGeometry?: { points: string; precision: number };
};
type MotisItin = { duration: number; startTime: string; endTime: string; transfers: number; legs: MotisLeg[] };

export function parseMotis(json: { itineraries?: MotisItin[] }): Itinerary[] {
  const hex = (c?: string) => (c && /^[0-9a-f]{6}$/i.test(c) ? `#${c}` : undefined);
  return (json.itineraries ?? []).map((it) => ({
    minutes: Math.round(it.duration / 60),
    start: it.startTime,
    end: it.endTime,
    transfers: it.transfers,
    legs: it.legs.map((l) => ({
      kind: legKind(l.mode), mode: l.mode,
      line: l.routeShortName || l.displayName || '',
      headsign: l.headsign, agency: l.agencyName,
      from: { name: l.from.name, time: l.startTime }, to: { name: l.to.name, time: l.endTime },
      minutes: Math.max(1, Math.round(l.duration / 60)),
      stops: l.intermediateStops?.length ?? 0,
      meters: l.distance,
      color: hex(l.routeColor), textColor: hex(l.routeTextColor),
      coords: l.legGeometry ? decodePolyline(l.legGeometry.points, l.legGeometry.precision) : [{ lat: l.from.lat, lng: l.from.lon }, { lat: l.to.lat, lng: l.to.lon }],
    })),
  }));
}

export const TRANSITOUS = 'https://api.transitous.org';
export function transitUrl(from: LatLng, to: LatLng, time: Date, lang: string) {
  const p = (x: LatLng) => `${x.lat.toFixed(6)},${x.lng.toFixed(6)}`;
  return `${TRANSITOUS}/api/v5/plan?fromPlace=${p(from)}&toPlace=${p(to)}&time=${encodeURIComponent(time.toISOString())}&language=${lang}&detailedTransfers=false`;
}
export const transitUserAgent = (version: string, contact: string) => `MATAF/${version} (${contact})`;

export async function planTransit(from: LatLng, to: LatLng, opts: { time?: Date; lang: string; contact: string; version: string; fetcher?: Fetcher; timeoutMs?: number }): Promise<Itinerary[]> {
  const fetcher = opts.fetcher ?? (fetch as unknown as Fetcher);
  const ctrl = typeof AbortController !== 'undefined' ? new AbortController() : undefined;
  const timer = setTimeout(() => ctrl?.abort(), opts.timeoutMs ?? 15000);
  try {
    const res = await fetcher(transitUrl(from, to, opts.time ?? new Date(), opts.lang), {
      headers: { 'User-Agent': transitUserAgent(opts.version, opts.contact), Accept: 'application/json' }, signal: ctrl?.signal,
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return parseMotis((await res.json()) as { itineraries?: MotisItin[] });
  } finally {
    clearTimeout(timer);
  }
}

// ── Paylaşma ve taksi ──
export type Travel = 'walk' | 'transit' | 'car';
/** Paylaşılan konum bağlantısı: karşıdakinin telefonunda uygulama olmasa da açılır. */
export const mapLink = (p: LatLng) => `https://www.google.com/maps/search/?api=1&query=${p.lat.toFixed(6)},${p.lng.toFixed(6)}`;
/** Uber evrensel bağlantısı (uygulama yoksa web'de açılır). */
export function uberUrl(to: LatLng, name: string) {
  return `https://m.uber.com/ul/?action=setPickup&pickup=my_location&dropoff[latitude]=${to.lat}&dropoff[longitude]=${to.lng}&dropoff[nickname]=${encodeURIComponent(name)}`;
}
