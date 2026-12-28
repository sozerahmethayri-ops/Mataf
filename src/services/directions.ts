// Yol tarifine geçiş: yakındaysanız doğrudan yürüyüş navigasyonu (/rota), uzaktaysanız ya da konum yoksa Ulaşım
// (yürüme, toplu taşıma, araç seçimi). `local`: yerin Arapça adı, şoföre gösterilen kartta büyük yazılır.
import { router } from 'expo-router';

import { setNavTarget } from './navStore';
import { meters, type LatLng } from './transport';

export type Goal = LatLng & { name: string; local?: string };
const NEAR_M = 2500;
const ll = (p: LatLng) => `${p.lat.toFixed(6)},${p.lng.toFixed(6)}`;

export function goTo(p: Goal, from?: LatLng | null) {
  if (from && meters(from, p) < NEAR_M) router.push({ pathname: '/rota', params: { to: ll(p), name: p.name, mode: 'walk' } });
  else router.push({ pathname: '/ulasim', params: { to: ll(p), name: p.name, ...(p.local ? { local: p.local } : null) } });
}

/** Kişisel hedef (otel, kayıtlı yer, aile üyesi): yeri ve adı adres satırına yazılmaz (web'de geçmişe ve sunucuya gitmesin). */
export function goToPrivate(p: Goal, mode: 'walk' | 'car' | 'transit' = 'walk') {
  setNavTarget({ lat: p.lat, lng: p.lng, name: p.name });
  router.push({ pathname: '/rota', params: { mode } });
}
