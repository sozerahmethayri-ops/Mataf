// Namaz vakti yeri: "Konumum" (varsayılan; konum yoksa Mekke), Mekke, Medine ya da elle seçilen şehir (0.30.0, /vakit-yeri).
// Konumun adı (ilçe, şehir) cihazın adres çözücüsünden, olmazsa Photon'dan alınır ve saklanır. Mekke ve Medine'nin adı
// ağ gerekmeden arayüzün dilinde yazılır (telefonun dili başkaysa "Al Haram, Makkah" görünüyordu; 0.28.0).
// Hesaplama yöntemi Ayarlar'dan (services/method), seçilmediyse elle seçilen şehirde ülkesine göre; Mekke ve Medine
// çevresinde her zaman Ümmü'l-Kurâ (methodAt).
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Location from 'expo-location';
import { useEffect, useState } from 'react';
import { AppState } from 'react-native';

import { cityLabel, placeOutdated, type City } from './cities';
import { deviceZone } from './country';
import { cityNear, useCoarseLocation, type Fix } from './location';
import { useMethod } from './method';
import { PLACES, methodAt, type MethodId } from './prayer';
import type { Lang } from '@/i18n/strings';
import { saveItem } from './storage';
import { otherScript } from './transport';
import { uaHeaders } from './ua';
import { usePersisted } from './usePersisted';

export type PlaceId = 'auto' | 'makkah' | 'madinah' | 'city';
export type PrayerLoc = { lat: number; lng: number; tz?: string; here: boolean };
/** `city`: elle seçilen son şehir; başka yere geçilse de saklanır (bir dokunuşla dönülsün). `zone`: yer seçilirken telefonun saat dilimi */
type Saved = { place: PlaceId; city?: City; zone?: string };
export const PLACE_KEY = 'prayer:place';
const START: Saved = { place: 'auto' };

/** Ana sayfada seçili yer, React dışından (bildirim planı). Bozuk kayıtta "Konumum" */
export async function savedPlace(): Promise<Saved> {
  try {
    const v = { ...START, ...(JSON.parse((await AsyncStorage.getItem(PLACE_KEY)) ?? '{}') as Partial<Saved>) };
    return v.city && Number.isFinite(v.city.lat) && Number.isFinite(v.city.lng) ? v : { place: v.place === 'city' ? 'auto' : v.place };
  } catch {
    return START;
  }
}
/** Ana sayfada seçili yer, konum okunmadan: elle seçilen son şehir `city`de, vakitler ona göreyse `place` 'city' */
export function useSavedPlace() {
  const [st, setSt, ready] = usePersisted<Saved>(PLACE_KEY, START);
  return {
    ...st, ready,
    setPlace: (p: PlaceId) => setSt({ place: p, zone: deviceZone() }),
    setCity: (c: City) => setSt({ place: 'city', city: c, zone: deviceZone() }),
    /** Yolculukta "Böyle kalsın": aynı saat diliminde yeniden sorulmaz */
    keepPlace: () => setSt({ zone: deviceZone() }),
  };
}

/** Telefonun saat dilimi; uygulamaya dönünce yeniden okunur (uçaktan inince değişir) */
function usePhoneZone() {
  const [zone, setZone] = useState(deviceZone);
  useEffect(() => {
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') setZone(deviceZone()); });
    return () => sub.remove();
  }, []);
  return zone;
}

const nameKey = (f: Fix, lang: string) => `place:name:${f.lat.toFixed(2)},${f.lng.toFixed(2)}:${lang}`;
/** Kullanıcının okuyabildiği yazıda mı? Türkçe ve İngilizce arayüzde Arap harfli ad gösterilmez. */
const readable = (name: string, lang: string) => !!name && (lang === 'ar' || !otherScript(name));
const join = (lang: string, ...parts: (string | null | undefined)[]) => parts.filter(Boolean).filter((v, i, arr) => arr.indexOf(v) === i).join(lang === 'ar' ? '، ' : ', ');

async function findName(f: Fix, lang: string): Promise<string> {
  const key = nameKey(f, lang);
  const hit = await AsyncStorage.getItem(key).catch(() => null);
  if (hit && readable(hit, lang)) return hit;
  let name = '';
  try {
    const [a] = await Location.reverseGeocodeAsync({ latitude: f.lat, longitude: f.lng });
    if (a) name = join(lang, a.district || a.subregion, a.city || a.region);
  } catch { /* web ya da servis yok */ }
  // Photon Türkçe bilmez, yerel adı verir; okunmayan yazıdaysa İngilizcesi istenir
  for (const ask of lang === 'en' ? ['en'] : lang === 'ar' ? ['default'] : ['default', 'en']) {
    if (readable(name, lang)) break;
    try {
      // Ad için ~100 m yeter: tam konum sunucuya gönderilmez
      const r = await fetch(`https://photon.komoot.io/reverse?lat=${f.lat.toFixed(3)}&lon=${f.lng.toFixed(3)}&lang=${ask}`, { headers: uaHeaders() });
      const j = (await r.json()) as { features?: { properties: Record<string, string | undefined> }[] };
      const p = j.features?.[0]?.properties;
      if (p) name = join(lang, p.district || p.locality, p.city || p.county || p.state);
    } catch { /* çevrimdışı */ }
  }
  if (name) saveItem(key, name);
  return name;
}
// Ana sayfa, Vakitler ve kutu eşitlemesi aynı adı aynı anda ister: tek istek paylaşılır
const asking = new Map<string, Promise<string>>();
function placeName(f: Fix, lang: string) {
  const key = nameKey(f, lang);
  let p = asking.get(key);
  if (!p) asking.set(key, (p = findName(f, lang).finally(() => { asking.delete(key); })));
  return p;
}

/** `ask` false ise konum izni sorulmaz (kutu eşitlemesi; karşılama ekranı bitmeden Ana sayfa). */
export function usePrayerPlace(lang: string, ask = true) {
  const { ready, setPlace, setCity, keepPlace, ...st } = useSavedPlace();
  const phoneZone = usePhoneZone();
  const { fix, denied, off } = useCoarseLocation(ready && st.place === 'auto', ask);
  const city = st.place === 'city' ? st.city : undefined;
  const chosen = useMethod(city?.cc);
  const [named, setNamed] = useState({ key: '', name: '' });
  const key = fix ? nameKey(fix, lang) : '';
  const holy = fix ? cityNear(fix) : null;
  useEffect(() => {
    if (!fix || holy) return;
    let alive = true;
    placeName(fix, lang).then((name) => { if (alive) setNamed({ key, name }); }).catch(() => undefined);
    return () => { alive = false; };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps

  const here = st.place === 'auto' && !!fix;
  const loc: PrayerLoc = here ? { lat: fix!.lat, lng: fix!.lng, here: true }
    : city ? { lat: city.lat, lng: city.lng, tz: city.tz, here: false }
    : st.place === 'madinah' ? { ...PLACES.madinah, here: false } : { ...PLACES.makkah, here: false };
  const method: MethodId = here || city ? methodAt(loc.lat, loc.lng, chosen) : 'UmmAlQura';
  // Ad yalnız bu yere aitse (çevrimdışı şehir değişince eski şehrin adı yeni vakitlerin üstünde kalmasın)
  const label = here ? holy ?? (named.key === key ? named.name : '') : city ? cityLabel(city, lang as Lang) : st.place === 'madinah' ? 'madinah' : 'makkah';
  return {
    place: st.place, city: st.city, setPlace, setCity, keepPlace, loc, method, label,
    /** Elle seçilen yer yolculukta eskimiş olabilir (ana sayfa sorar) */
    outdated: st.place !== 'auto' && placeOutdated(st.zone, city?.tz ?? PLACES.makkah.tz, phoneZone),
    denied: st.place === 'auto' && denied && !fix, off, waiting: !ready || (st.place === 'auto' && !fix && !denied),
  };
}
