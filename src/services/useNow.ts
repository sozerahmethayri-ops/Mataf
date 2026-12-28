// Ekranın "şimdi"si: belirli aralıkla ve uygulama öne gelince yenilenir (arka planda zamanlayıcılar durur; önceden
// uygulamaya dönünce eski saat 20–30 sn daha görünüyordu).
import { useCallback, useEffect, useState } from 'react';
import { AppState } from 'react-native';

export function useNow(every = 30000) {
  const [now, setNow] = useState(() => new Date());
  const tick = useCallback(() => setNow(new Date()), []);
  useEffect(() => {
    const id = setInterval(tick, every);
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') tick(); });
    return () => { clearInterval(id); sub.remove(); };
  }, [every, tick]);
  return [now, tick] as const;
}

/** Tam o anda bir kez çağırır (ör. vakit girince): geri sayım sıradaki vakte hemen geçsin, 00:00:00'da beklemesin. */
export function useAt(at: number, fn: () => void) {
  useEffect(() => {
    const ms = at - Date.now();
    if (!(ms > -1000 && ms < 2 ** 31 - 1)) return;
    const id = setTimeout(fn, Math.max(0, ms) + 60);
    return () => clearTimeout(id);
  }, [at, fn]);
}
