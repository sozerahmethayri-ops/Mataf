// Konum ve pusula. Üç yol: canlı konum (harita, yol tarifi), hafif konum (namaz vakti, kıble) ve yön.
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Location from 'expo-location';
import { useIsFocused } from 'expo-router';
import { useEffect, useState, useSyncExternalStore } from 'react';
import { AppState, Linking, Platform } from 'react-native';

import { DEMO_START, dist, toLocal, type City, type Pt } from '@/data/sites';
import { deviceZone, placeStillHere } from './country';
import { CAN_STEADY, watchSteady } from './steady';
import { saveItem } from './storage';

/** `at`: ölçümün zamanı (yalnız canlı konumda) */
export type Fix = { lat: number; lng: number; accuracy?: number | null; at?: number };

/** İzin: var, yok ya da henüz sorulmadı (`ask` değilse sorulmaz). */
async function permission(ask: boolean): Promise<'yes' | 'no' | 'unasked'> {
  try {
    const cur = await Location.getForegroundPermissionsAsync();
    if (cur.granted) return 'yes';
    if (!ask) return cur.status === Location.PermissionStatus.DENIED ? 'no' : 'unasked';
    return (await Location.requestForegroundPermissionsAsync()).granted ? 'yes' : 'no';
  } catch {
    // Eski Safari izin durumunu bildirmez: konum doğrudan istenir, tarayıcı o anda sorar
    return Platform.OS === 'web' ? (ask ? 'yes' : 'unasked') : 'no';
  }
}

/** Konum izni verilmiş mi (sormadan) */
export const locationAllowed = async () => (await permission(false)) === 'yes';

/**
 * Canlı konum aboneliği (harita, yol tarifi, tavaf ve sa'y sayacı, aile konumu). İzni ister; verilmezse `denied(true)` der,
 * sonradan verilince kendiliğinden başlar. Dönen işlev aboneliği kapatır; konum beklenirken kapatılsa da açık kalmaz
 * (önceden kapanan ekranın GPS'i açık kalıp pil harcıyordu, 0.28.0). `last`: telefonun az önceki konumuyla başlanır;
 * `steady`: Android'de ekran kapalıyken de sürebilen akış (tavaf ve sa'y sayacı, `services/steady`).
 */
export function watchFix(options: Location.LocationOptions, got: (l: Location.LocationObject) => void, denied: (no: boolean) => void, { last = false, steady = false } = {}): () => void {
  let sub: { remove: () => void } | undefined;
  let alive = true;
  let busy = false;
  const on = (l: Location.LocationObject) => { if (alive) got(l); };
  const start = async (ask: boolean) => {
    if (busy || sub) return;
    busy = true;
    try {
      const p = await permission(ask);
      if (!alive || p === 'unasked') return;
      denied(p === 'no');
      if (p === 'no') return;
      // İlk GPS ölçümü kapalı alanda uzun sürebilir
      const known = last && Platform.OS !== 'web' ? await Location.getLastKnownPositionAsync({ maxAge: 2 * 60e3, requiredAccuracy: 150 }).catch(() => null) : null;
      if (known) on(known);
      const s = steady && CAN_STEADY ? watchSteady(on) : await Location.watchPositionAsync(options, on);
      if (alive) sub = s; else s.remove();
    } catch {
      if (alive) denied(true);
    } finally {
      busy = false;
    }
  };
  start(true);
  // İzni telefonun ayarlarından açıp dönünce konum kendiliğinden başlasın
  const app = AppState.addEventListener('change', (st) => { if (st === 'active') start(false); });
  // Web'de izin penceresi uygulamayı arka plana almaz: "Konuma izin ver" ile alınan ilk konum burada yakalanır
  const off = subscribe(() => { if (coarse.fix && !coarse.denied) start(false); });
  return () => { alive = false; app.remove(); off(); sub?.remove(); };
}

/**
 * Ön plan konum izni + canlı konum. İzin yoksa `null` döner. GPS yalnız ekran öndeyken açıktır: arkada kalan sekme
 * (Harita, Ulaşım) ya da altta kalan ekran pili tüketmez; son konum ekranda kalır (0.28.0).
 */
export function useLocation(enabled = true) {
  const [fix, setFix] = useState<Fix | null>(null);
  const [denied, setDenied] = useState(false);
  const on = useIsFocused() && enabled;
  useEffect(() => {
    if (!on) return;
    return watchFix({ accuracy: Location.Accuracy.BestForNavigation, distanceInterval: 2, timeInterval: 2000 },
      (l) => setFix({ lat: l.coords.latitude, lng: l.coords.longitude, accuracy: l.coords.accuracy, at: l.timestamp }), setDenied, { last: true });
  }, [on]);
  return { fix, denied };
}

// ── Hafif konum: bütün ekranlar ve kutu eşitlemesi tek okumayı paylaşır ──
type Coarse = {
  fix: Fix | null;
  /** Konum alınamıyor: izin yok ya da (`off`) telefonun konumu kapalı */
  denied: boolean;
  off: boolean;
};
/** Son bilinen yer (yaklaşık 100 m'ye yuvarlı, yalnız bu telefonda): açılışta ve konum alınamayınca vakitler Mekke'ye düşmesin.
 * Telefon başka saat dilimine geçtiyse sayılmaz: konum izni kapalı umreci ezanı evindeki yere göre duymasın (0.30.0). */
const LAST_KEY = 'place:last';
/** Bundan kısa oynamalar yok sayılır: vakti değiştirmez, kutuları ve bildirimleri boşuna yeniler. Kâbe'nin yakınında
 * birkaç metre bile kıbleyi döndürdüğü için sınır orada küçülür (kıble en çok ~1° kayar). */
const MOVE_M = 250;
const KAABA: Fix = { lat: 21.4225, lng: 39.8262 };
let coarse: Coarse = { fix: null, denied: false, off: false };
const subs = new Set<() => void>();
const subscribe = (fn: () => void) => { subs.add(fn); return () => { subs.delete(fn); }; };
const snapshot = () => coarse;
function put(next: Partial<Coarse>) {
  coarse = { ...coarse, ...next };
  for (const fn of [...subs]) fn();
}

function metres(a: Fix, b: Fix) {
  const r = Math.PI / 180;
  const h = Math.sin(((b.lat - a.lat) * r) / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(((b.lng - a.lng) * r) / 2) ** 2;
  return 2 * 6371e3 * Math.asin(Math.sqrt(h));
}

function take(l: Location.LocationObject) {
  const fix: Fix = { lat: l.coords.latitude, lng: l.coords.longitude, accuracy: l.coords.accuracy };
  if (coarse.fix && metres(coarse.fix, fix) < Math.min(MOVE_M, metres(fix, KAABA) * 0.02)) {
    if (coarse.denied || coarse.off) put({ denied: false, off: false });
    return;
  }
  put({ fix, denied: false, off: false });
  saveItem(LAST_KEY, JSON.stringify({ lat: Math.round(fix.lat * 1e3) / 1e3, lng: Math.round(fix.lng * 1e3) / 1e3, zone: deviceZone() }));
}

async function readLast(): Promise<Fix | null> {
  try {
    const v = JSON.parse((await AsyncStorage.getItem(LAST_KEY)) ?? 'null') as (Fix & { zone?: string }) | null;
    return v && Number.isFinite(v.lat) && Number.isFinite(v.lng) && placeStillHere(v, deviceZone()) ? { lat: v.lat, lng: v.lng } : null;
  } catch {
    return null; // kayıt yok ya da bozuk
  }
}
async function loadLast() {
  if (coarse.fix) return;
  const last = await readLast();
  if (last && !coarse.fix) put({ fix: last });
}

/** Sözü en çok `ms` bekler: kapalı alanda konum isteği dakikalarca cevapsız kalabiliyor. */
export const within = <T>(p: Promise<T>, ms: number) => Promise.race([p, new Promise<never>((_, no) => { setTimeout(() => no(new Error('timeout')), ms); })]);

async function read(ask: boolean): Promise<Fix | null> {
  let p = await permission(false);
  if (p !== 'no') await loadLast(); // son bilinen yer hemen görünsün; izin penceresini beklemesin
  if (p !== 'yes' && ask) p = await permission(true);
  if (p === 'no') {
    put({ fix: null, denied: true, off: false });
    return null;
  }
  if (p === 'unasked') return coarse.fix;
  const last = await Location.getLastKnownPositionAsync().catch(() => null);
  if (last) take(last);
  try {
    take(await within(Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced }), 25000));
  } catch {
    // Telefonun konumu kapalı ya da sinyal yok: eldeki yer kalır, hiç yoksa ekran nedenini yazar
    if (!coarse.fix) {
      const on = await Location.hasServicesEnabledAsync().catch(() => true);
      put({ denied: true, off: !on });
    }
  }
  return coarse.fix;
}

let running: { ask: boolean; done: Promise<Fix | null> } | null = null;
let readAt = 0;
/** Konumu tazeler ve son değeri döner. Aynı anda tek okuma yapılır. */
export function refreshCoarse(ask: boolean): Promise<Fix | null> {
  if (running) return ask && !running.ask ? running.done.then(() => refreshCoarse(true)) : running.done;
  const done = read(ask).catch(() => coarse.fix).finally(() => { running = null; readAt = Date.now(); });
  running = { ask, done };
  return done;
}

/**
 * Eldeki yer, bekletmeden (bildirim planı): bu açılışta okunan, yoksa kayıtlı ya da telefonun son bildiği yer. Konum izni
 * sonradan kapatıldıysa kayıtlı yerle sürer: ezan bildirimleri sessizce kesilmesin (ekranlar "izin yok" der).
 */
export async function knownPlace(): Promise<Fix | null> {
  if (coarse.fix) return coarse.fix;
  if ((await permission(false)) !== 'yes') return readLast();
  await loadLast();
  const last = await Location.getLastKnownPositionAsync().catch(() => null);
  if (last) take(last);
  return coarse.fix;
}

/**
 * Ana sayfadaki "Konum izni yok" yazısına dokununca: yeniden sorar; sistem artık sormuyorsa ayarları açar.
 * 'no': konum yine alınamadı (web'de tarayıcı bir daha sormaz; ekran nasıl açılacağını anlatır).
 */
export async function fixLocation(): Promise<'ok' | 'settings' | 'no'> {
  if (Platform.OS !== 'web') {
    const p = await Location.getForegroundPermissionsAsync().catch(() => null);
    if (p && !p.granted && !p.canAskAgain) { await Linking.openSettings().catch(() => undefined); return 'settings'; }
    if (p?.granted && Platform.OS === 'android' && !(await Location.hasServicesEnabledAsync().catch(() => true))) {
      await Location.enableNetworkProviderAsync().catch(() => undefined); // sistemin "konumu aç" penceresi
    }
  }
  return (await refreshCoarse(true)) ? 'ok' : 'no';
}

/**
 * Hafif konum: açılışta (son bilinen, sonra dengeli doğruluk), 10 dakikada bir ve uygulama öne gelince.
 * `ask` false ise izin sorulmaz; yalnız verilmişse okunur.
 */
export function useCoarseLocation(enabled = true, ask = true) {
  const c = useSyncExternalStore(subscribe, snapshot, snapshot);
  useEffect(() => {
    if (!enabled) return;
    if (!coarse.fix || Date.now() - readAt > 60e3) refreshCoarse(ask);
    const id = setInterval(() => { if (Date.now() - readAt > 9 * 60e3) refreshCoarse(false); }, 10 * 60e3);
    const app = AppState.addEventListener('change', (s) => {
      if (s === 'active' && (coarse.denied || Date.now() - readAt > 2 * 60e3)) refreshCoarse(false);
    });
    return () => { clearInterval(id); app.remove(); };
  }, [enabled, ask]);
  return c;
}

/** Kâbe'ye / Mescid-i Nebevî'ye büyük daire uzaklığı (km). */
export function kmTo(city: City, fix: Fix) {
  const [lat2, lng2] = city === 'makkah' ? [21.4225, 39.8262] : [24.4672, 39.6111];
  const r = Math.PI / 180;
  const a = Math.sin(((lat2 - fix.lat) * r) / 2) ** 2 + Math.cos(fix.lat * r) * Math.cos(lat2 * r) * Math.sin(((lng2 - fix.lng) * r) / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(a));
}

/** Bulunduğunuz mukaddes şehir (30 km çevresi); başka yerdeyseniz null. */
export const cityNear = (fix: Fix): City | null => (kmTo('makkah', fix) < 30 ? 'makkah' : kmTo('madinah', fix) < 30 ? 'madinah' : null);

/** Kullanıcının mescide göre yerel konumu; 2 km'den uzaksa demo konum kullanılır. */
export function localPosition(city: City, fix: Fix | null): { pos: Pt; demo: boolean } {
  if (fix) {
    const p = toLocal(city, fix.lat, fix.lng);
    if (dist(p, [0, 0]) < 2000) return { pos: p, demo: false };
  }
  return { pos: DEMO_START[city], demo: true };
}

// ── Pusula ──
type WebOrientation = DeviceOrientationEvent & { webkitCompassHeading?: number };
type AskOrientation = { requestPermission?: () => Promise<string> };
const askOrientation = () => (Platform.OS === 'web' && typeof DeviceOrientationEvent !== 'undefined' ? (DeviceOrientationEvent as unknown as AskOrientation).requestPermission : undefined);
let webCompass = false;
/** iPhone'da (Safari) pusula izni yalnız dokunuşla istenebilir: ekran "Pusulayı aç" düğmesi gösterir. */
export const compassNeedsTap = () => !webCompass && !!askOrientation();
export async function askCompass(): Promise<boolean> {
  try {
    webCompass = (await askOrientation()?.call(DeviceOrientationEvent)) === 'granted';
  } catch {
    webCompass = false;
  }
  return webCompass;
}

/** Tarayıcıda pusula: iPhone'da webkitCompassHeading, Android'de mutlak yön olayı. */
function watchWebHeading(on: (deg: number) => void) {
  if (typeof window === 'undefined') return () => undefined;
  const type = 'ondeviceorientationabsolute' in window ? 'deviceorientationabsolute' : 'deviceorientation';
  const h = (ev: Event) => {
    const e = ev as WebOrientation;
    const raw = typeof e.webkitCompassHeading === 'number' ? e.webkitCompassHeading : e.absolute && e.alpha != null ? 360 - e.alpha : null;
    if (raw == null || Number.isNaN(raw)) return;
    on((raw + (window.screen?.orientation?.angle ?? 0) + 360) % 360);
  };
  window.addEventListener(type, h);
  return () => window.removeEventListener(type, h);
}

/**
 * Pusula yönü (°): titremesin diye düşük geçirgen süzgeçle yumuşatılır (açı sarması dikkate alınır),
 * 0,8°'den küçük değişimler yok sayılır ve ekran en çok ~15 kez/sn güncellenir. Gerçek kuzey bir kez
 * geçerli gelirse hep o kullanılır (gerçek/manyetik arasında gidip gelmek sapma kadar sıçratıyordu).
 * `again` değişince yeniden başlar (web'de izin verildikten sonra).
 */
export function useHeading(enabled = true, again = 0) {
  const [heading, setHeading] = useState<number | null>(null);
  useEffect(() => {
    if (!enabled) return;
    let stop: (() => void) | undefined;
    let alive = true;
    let smooth: number | null = null;
    let shown: number | null = null;
    let useTrue = false;
    let lastEmit = 0;
    const feed = (raw: number) => {
      if (smooth == null) smooth = raw;
      else {
        const d = ((raw - smooth + 540) % 360) - 180;
        smooth = (smooth + d * (Math.abs(d) > 30 ? 0.5 : 0.18) + 360) % 360;
      }
      const now = Date.now();
      const delta = shown == null ? 999 : Math.abs(((smooth - shown + 540) % 360) - 180);
      if (delta < 0.8 || now - lastEmit < 66) return;
      lastEmit = now;
      shown = smooth;
      setHeading(Math.round(smooth * 10) / 10);
    };
    if (Platform.OS === 'web') stop = watchWebHeading(feed);
    else {
      (async () => {
        if ((await permission(true)) !== 'yes' || !alive) return;
        const s = await Location.watchHeadingAsync((h) => {
          if (h.trueHeading >= 0) useTrue = true;
          const raw = useTrue ? (h.trueHeading >= 0 ? h.trueHeading : null) : h.magHeading;
          if (raw != null && !Number.isNaN(raw)) feed(raw);
        });
        if (alive) stop = () => s.remove(); else s.remove();
      })().catch(() => undefined);
    }
    return () => { alive = false; stop?.(); };
  }, [enabled, again]);
  return heading;
}
