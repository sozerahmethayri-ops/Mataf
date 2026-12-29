import { useEffect, useRef, useState } from 'react';
import { AppState } from 'react-native';

import { CAN_STEADY, noteSteady, startSteady, stopSteady, type SteadyNote } from './steady';

/** Uygulama şu an görünüyor mu. Görünmüyorken saniyelik ölçümler ekrana yazılmaz: pil harcar, açılınca hepsi birden çizilir. */
export const isSeen = () => AppState.currentState === 'active';

/**
 * Tavaf ve sa'y: Android'de sayım ekran kapalıyken de sürer. `on`: sayım sürüyor ve kullanıcı sayaç yerinde; `note`:
 * bildirimin yazısı; `show`: uygulama yeniden görününce son durumu ekrana yazar. Döner: ekran kapatılabilir mi.
 */
export function useSteadyCount(on: boolean, note: SteadyNote, show: () => void): boolean {
  const [me] = useState(() => ({}));
  const [ok, setOk] = useState(false);
  const cb = useRef({ note, show });
  useEffect(() => { cb.current = { note, show }; });
  const { title, body } = note;
  useEffect(() => { noteSteady(me, { title, body }); }, [me, title, body]);
  useEffect(() => {
    const sub = AppState.addEventListener('change', (st) => { if (st === 'active') cb.current.show(); });
    return () => sub.remove();
  }, []);
  useEffect(() => {
    if (!CAN_STEADY || !on) return;
    let alive = true;
    const start = () => { startSteady(me, cb.current.note).then((x) => { if (alive) setOk(x); }); };
    start();
    // Hizmet arka planda kendiliğinden kapandıysa uygulamaya dönünce yeniden başlar
    const sub = AppState.addEventListener('change', (st) => { if (st === 'active') start(); });
    return () => { alive = false; sub.remove(); stopSteady(me); };
  }, [me, on]);
  return ok && on;
}
