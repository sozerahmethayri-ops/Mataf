// Sa'y için konum akışı: Mes'a'daysanız gerçek GPS (saniyede bir); değilseniz hiçbir şey kendiliğinden
// ilerlemez ('away'). Önizleme yürüyüşü yalnız kullanıcı açarsa ('demo'): Safâ ile Merve arasında gidip gelir.
import * as Location from 'expo-location';
import { useIsFocused } from 'expo-router';
import { useEffect, useRef, useState } from 'react';

import { toLocal } from '@/data/sites';
import { watchFix } from './location';
import { MASA_LENGTH, masaDistance, nearMasa, pointOnMasa, type SayFix } from './say';
import { steadyTick } from './steady';
import { feedSource, type FeedSource } from './tawaf';
import { voiceTick } from './voice';

const sourceOf = (f: SayFix): FeedSource => feedSource(f.acc, nearMasa(f.p), Math.max(0, masaDistance(f.p) - 120));

export function useSayFeed(opts: { walking: boolean; speed: number; forceDemo?: boolean; onFix: (f: SayFix) => void }) {
  const { walking, speed, forceDemo } = opts;
  const cb = useRef(opts.onFix);
  useEffect(() => { cb.current = opts.onFix; });
  const [denied, setDenied] = useState(false);
  const [gps, setGps] = useState<FeedSource>('wait');
  const source: FeedSource = forceDemo ? 'demo' : gps;

  const live = useIsFocused() || walking; // sayım bitince altta kalan ekran GPS'i açık tutmaz
  useEffect(() => (live ? watchFix({ accuracy: Location.Accuracy.BestForNavigation, timeInterval: 1000, distanceInterval: 0 }, (l) => {
    const f: SayFix = { p: toLocal('makkah', l.coords.latitude, l.coords.longitude), acc: l.coords.accuracy ?? 50, t: l.timestamp || Date.now() };
    const src = sourceOf(f);
    setGps(src);
    if (!forceDemo && src !== 'away') cb.current(f);
    // Ekran kapalıyken JS zamanlayıcıları durur: okumanın bekleme sınırlarını ve hizmetin bitişini konum ölçümü yürütür
    voiceTick();
    steadyTick(src !== 'away');
  }, setDenied, { steady: true }) : undefined), [forceDemo, live]);

  // Önizleme: Safâ'da başlar, 1,2 m/sn × hız çarpanıyla gidip gelir, uçlarda 4 sn durur
  const demo = useRef({ s: 4, dir: 1, wait: 0, t: 0 });
  useEffect(() => { if (source === 'demo') demo.current = { s: 4, dir: 1, wait: 0, t: 0 }; }, [source]);
  useEffect(() => {
    if (source !== 'demo') return;
    const id = setInterval(() => {
      const d = demo.current;
      d.t += 1000 * speed; // sayacın en kısa şavt süresi kuralı önizlemede de işlesin diye zaman da hızlanır
      if (walking) {
        if (d.wait > 0) d.wait -= 1;
        else {
          d.s += 1.2 * speed * d.dir;
          if (d.s >= MASA_LENGTH - 4) { d.s = MASA_LENGTH - 4; d.dir = -1; d.wait = 4; }
          if (d.s <= 4) { d.s = 4; d.dir = 1; d.wait = 4; }
        }
      }
      const q = pointOnMasa(d.s);
      const j = () => (Math.random() - 0.5) * 3;
      cb.current({ p: [q[0] + j(), q[1] + j()], acc: 6, t: d.t });
    }, 1000);
    return () => clearInterval(id);
  }, [source, walking, speed]);

  return { denied, source };
}
