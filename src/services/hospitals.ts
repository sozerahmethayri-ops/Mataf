// Acil durum ekranının hastaneleri: telefondaki kayıtlı liste (Harem çevresindeki sağlık noktaları; hac günlerinde Mina
// ve Arafat hastaneleri) internet yokken de görünür, internet varsa Photon'dan gelenlerle birleşir. Mina ve Arafat
// hastaneleri yalnız hacda açıktır: başka zamanda listelenmez. React'sız; scripts/check-logic.ts dener.
import { HAC_PLACES } from '../data/osm/hacSites';
import { SERVICES } from '../data/services';
import { toLatLng, type ML } from '../data/sites';
import type { Lang } from '../i18n/strings';
import { meters, type LatLng, type Place } from './transport';

export type Hospital = LatLng & { id: string; name: string; /** Arapça adı (şoföre gösterilen kart) */ local: string; sub: string; d: number };

/** Kayıtlı liste bundan uzaktakini göstermez (Mekke'de değilken Mekke hastanesi yazmasın) */
const REACH_M = 30_000;
const SAME_M = 150;

type Saved = LatLng & { id: string; name: ML };
const HARAM: Saved[] = SERVICES.filter((s) => s.kind === 'aid').map((s) => {
  const p = toLatLng(s.city, s.pos);
  return { id: s.id, name: s.name, lat: p.latitude, lng: p.longitude };
});
const HAJJ: Saved[] = HAC_PLACES.filter((p) => p.kind === 'hospital');

export function savedHospitals(here: LatLng, lang: Lang, hajjDays: boolean): Hospital[] {
  return [...HARAM, ...(hajjDays ? HAJJ : [])]
    .map((p) => ({ id: p.id, lat: p.lat, lng: p.lng, name: p.name[lang], local: p.name.ar, sub: '', d: meters(here, p) }))
    .filter((p) => p.d < REACH_M)
    .sort((a, b) => a.d - b.d);
}

/** Yerin okunabilir adı: yerel adı Latin harfliyse (ya da arayüz Arapçaysa) o, değilse İngilizcesi */
const readable = (local: string, en: string | undefined, lang: Lang) => (lang === 'ar' || !en || /[A-Za-z]/.test(local) ? local : en);

/** `local`: yerel adlarla arama sonucu, `en`: aynı aramanın İngilizcesi */
export function mergeHospitals(here: LatLng, lang: Lang, local: Place[], en: Place[], saved: Hospital[], max = 6): Hospital[] {
  const names = new Map(en.map((p) => [p.id, p]));
  const online = local.map((p) => {
    const e = names.get(p.id);
    return { id: p.id, lat: p.lat, lng: p.lng, name: readable(p.name, e?.name, lang), local: p.name, sub: readable(p.sub, e?.sub, lang), d: meters(here, p) };
  });
  // Aynı yer iki listede de varsa kayıtlı olan (üç dilde adı var) kalır
  return [...saved, ...online.filter((p) => !saved.some((s) => meters(s, p) < SAME_M))].sort((a, b) => a.d - b.d).slice(0, max);
}
