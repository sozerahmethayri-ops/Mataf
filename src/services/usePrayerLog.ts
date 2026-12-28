// Namaz takibi kaydı ekranlar arasında ortak: ana sayfa kartı ve Namaz takibi ekranı aynı kopyayı görür.
// Her açılışta kayıt yeniden okunur (yedekten geri yüklemeden sonra da güncel kalsın).
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useCallback, useEffect, useState } from 'react';

import { pushLogWidget } from './logWidget';
import { LOG_KEY, isDone, prune, sanitize, toggle, type LogPrayer, type PrayerLog } from './prayerLog';
import { saveItem } from './storage';

/** '1' ise ana sayfadaki kart gizli */
export const LOG_HIDDEN_KEY = 'prayer:logHidden';

type State = { log: PrayerLog; hidden: boolean };
let state: State = { log: {}, hidden: false };
/** Kayıt en az bir kez okundu mu. Okunmadan yazılırsa eldeki boş kopya bütün geçmişin üstüne geçerdi (0.28.0). */
let loaded = false;
const listeners = new Set<(s: State) => void>();
const emit = (s: State) => {
  state = s;
  for (const fn of listeners) fn(s);
};

/** Kaydı yeniden okur; okunamazsa false (eldeki kopya kalır) */
async function reload(): Promise<boolean> {
  try {
    const pairs = await AsyncStorage.multiGet([LOG_KEY, LOG_HIDDEN_KEY]);
    const raw = pairs[0]?.[1];
    let log: PrayerLog = {};
    try {
      log = sanitize(raw ? JSON.parse(raw) : {});
    } catch {
      /* bozuk kayıt: boş başla */
    }
    loaded = true;
    emit({ log, hidden: pairs[1]?.[1] === '1' });
    return true;
  } catch {
    /* okunamadı: eldeki kalsın */
    return false;
  }
}

/**
 * Bildirimdeki "Kıldım" düğmesi: o vakti işaretler; işaretlediyse true. Zaten işaretliyse ya da kayıt okunamazsa
 * dokunmaz (eldeki kopya eksik olabilir, üstüne yazılmaz). Android'de uygulama kapalıyken de çalışır (prayedTask).
 */
export async function markPrayed(day: string, p: LogPrayer): Promise<boolean> {
  if (!(await reload())) return false;
  if (isDone(state.log, day, p)) return false;
  const log = prune(toggle(state.log, day, p), new Date());
  emit({ ...state, log });
  await saveItem(LOG_KEY, JSON.stringify(log));
  await pushLogWidget(log);
  return true;
}

export function usePrayerLog() {
  const [s, setS] = useState<State>(state);
  useEffect(() => {
    listeners.add(setS);
    reload();
    return () => {
      listeners.delete(setS);
    };
  }, []);
  const flip = useCallback(async (day: string, p: LogPrayer) => {
    if (!loaded && !(await reload())) return;
    const log = prune(toggle(state.log, day, p), new Date());
    emit({ ...state, log });
    void saveItem(LOG_KEY, JSON.stringify(log));
    // Ana ekran küçük uygulaması da hemen güncellensin (Android)
    pushLogWidget(log);
  }, []);
  const setHidden = useCallback((hidden: boolean) => {
    emit({ ...state, hidden });
    void saveItem(LOG_HIDDEN_KEY, hidden ? '1' : '0');
  }, []);
  return { log: s.log, hidden: s.hidden, flip, setHidden };
}
