// Tavaf asistanı için konum akışı: Mescid-i Haram'daysanız gerçek GPS (saniyede bir); değilseniz hiçbir şey
// kendiliğinden ilerlemez ('away'). Önizleme yürüyüşü yalnız kullanıcı açarsa ('demo').
// Ölçümler doğrudan geri çağrıya verilir; ekran durumu orada günceller (efekt içinde senkron setState yok).
import * as Location from 'expo-location';
import { useIsFocused } from 'expo-router';
import { useEffect, useRef, useState } from 'react';

import { toLocal } from '@/data/sites';
import { watchFix } from './location';
import { steadyTick } from './steady';
import { feedSource, pointAt, type FeedSource, type Fix } from './tawaf';
import { voiceTick } from './voice';

export const DEMO_RADIUS = 24;

/** Mescid-i Haram'da mıyız? (Kâbe'ye 300 m'den yakın) */
const sourceOf = (f: Fix): FeedSource => {
  const r = Math.hypot(f.p[0], f.p[1]);
  return feedSource(f.acc, r < 300, Math.max(0, r - 300));
};

/**
 * Mescid-i Haram'daysanız gerçek GPS ölçümleri, değilseniz demo yürüyüş geri çağrıya verilir.
 * `walking`: demo yürüyüşü ilerlesin mi (hazırlıkta yerinde durur).
 */
export function useTawafFeed(opts: { walking: boolean; speed: number; forceDemo?: boolean; onFix: (f: Fix) => void }) {
  const { walking, speed, forceDemo } = opts;
  const cb = useRef(opts.onFix);
  useEffect(() => { cb.current = opts.onFix; });
  const [denied, setDenied] = useState(false);
  const [gps, setGps] = useState<FeedSource>('wait');
  const source: FeedSource = forceDemo ? 'demo' : gps;

  // Gerçek GPS: her zaman dinlenir (Mescid'de olup olmadığımızı anlamak için de gerekir)
  const live = useIsFocused() || walking; // sayım bitince altta kalan ekran GPS'i açık tutmaz
  useEffect(() => (live ? watchFix({ accuracy: Location.Accuracy.BestForNavigation, timeInterval: 1000, distanceInterval: 0 }, (l) => {
    const f: Fix = { p: toLocal('makkah', l.coords.latitude, l.coords.longitude), acc: l.coords.accuracy ?? 50, t: l.timestamp || Date.now() };
    const src = sourceOf(f);
    setGps(src);
    if (!forceDemo && src !== 'away') cb.current(f);
    // Ekran kapalıyken JS zamanlayıcıları durur: okumanın bekleme sınırlarını ve hizmetin bitişini konum ölçümü yürütür
    voiceTick();
    steadyTick(src !== 'away');
  }, setDenied, { steady: true }) : undefined), [forceDemo, live]);

  // Demo: Kâbe çevresinde 24 m yarıçapta, saatin tersine 0,8 m/sn yürüyüş (hız çarpanıyla)
  const demoDeg = useRef(-38);
  useEffect(() => { if (source === 'demo') demoDeg.current = -38; }, [source]); // her önizleme çizginin az gerisinden başlar
  useEffect(() => {
    if (source !== 'demo') return;
    const id = setInterval(() => {
      if (walking) demoDeg.current += ((0.8 * speed) / DEMO_RADIUS) * (180 / Math.PI);
      const jitter = () => (Math.random() - 0.5) * 2.4;
      const q = pointAt(demoDeg.current, DEMO_RADIUS);
      cb.current({ p: [q[0] + jitter(), q[1] + jitter()], acc: 6, t: Date.now() });
    }, 1000);
    return () => clearInterval(id);
  }, [source, walking, speed]);

  return { denied, source };
}
