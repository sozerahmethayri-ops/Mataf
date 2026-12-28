import { useEffect } from 'react';

/**
 * Web'de (iPhone) ekranın açık kalması. expo'nun `useKeepAwake`'i burada yetmiyor: kilit alınamadan ekrandan çıkılınca
 * yakalanmayan hata veriyor; tarayıcı arkaya geçince bıraktığı kilidi dönüşte yeniden almıyor, tavaf ortasında mesaja
 * bakıp dönenin ekranı kararıyordu. Safari dönüş anındaki isteği reddedebildiği için (WebKit 255363) kilit yoksa sonraki
 * dokunuşta bir daha istenir. Ana ekrana eklenen uygulamada iOS 18.4'ten önce kilit hiç çalışmaz (0.28.0).
 */
export function useAwake() {
  useEffect(() => {
    const api = navigator.wakeLock as WakeLock | undefined;
    if (!api) return;
    let alive = true;
    let asking = false;
    let lock: WakeLockSentinel | null = null;
    const drop = (x: WakeLockSentinel | null) => { x?.release().catch(() => undefined); };
    const hold = () => {
      if (asking || document.visibilityState !== 'visible' || (lock && !lock.released)) return;
      asking = true;
      api.request('screen')
        .then((x) => { if (alive) lock = x; else drop(x); })
        .catch(() => undefined)
        .finally(() => { asking = false; });
    };
    hold();
    const events = ['visibilitychange', 'touchend', 'click'] as const;
    for (const e of events) document.addEventListener(e, hold, { capture: true, passive: true });
    return () => {
      alive = false;
      for (const e of events) document.removeEventListener(e, hold, { capture: true });
      drop(lock);
    };
  }, []);
}
