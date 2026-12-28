// Bir yere yürüyüş rotası (OSRM). Otel, Yerlerim, Hac yerleri ve Aile ekranları paylaşır. Sunucuya ulaşılamazsa kuş uçuşu
// tahmin gösterilir ve yarım dakika sonra yeniden denenir; konum yaklaşık 100 m değişince yenilenir, o arada eski rota kalır.
import { useEffect, useState } from 'react';

import { getJson } from './cache';
import { osrmUrl, parseOsrm, roughRoute, type LatLng, type StreetRoute } from './transport';

const RETRY_MS = 30e3;

export function useWalkRoute(from: LatLng | null, to: LatLng | null): StreetRoute | null {
  const toKey = to ? `${to.lat.toFixed(5)},${to.lng.toFixed(5)}` : '';
  const key = from && to ? `${from.lat.toFixed(3)},${from.lng.toFixed(3)}>${toKey}` : '';
  const [got, setGot] = useState<{ toKey: string; r: StreetRoute } | null>(null);
  const [again, setAgain] = useState(0);
  useEffect(() => {
    if (!from || !to) return;
    let alive = true;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const a = { lat: from.lat, lng: from.lng };
    const b = { lat: to.lat, lng: to.lng };
    getJson<Parameters<typeof parseOsrm>[0]>(osrmUrl(a, b, 'foot')).then(parseOsrm).catch(() => null).then((r) => {
      if (!alive) return;
      setGot({ toKey, r: r ?? roughRoute(a, b, 'foot') });
      if (!r) timer = setTimeout(() => setAgain((n) => n + 1), RETRY_MS);
    });
    return () => { alive = false; clearTimeout(timer); };
  }, [key, again]); // eslint-disable-line react-hooks/exhaustive-deps
  return got && got.toKey === toKey ? got.r : null;
}
