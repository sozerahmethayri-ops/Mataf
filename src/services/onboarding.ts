// İlk açılış ekranı bir kez gösterilir. Eski sürümden gelen (zaten kullanmış) kullanıcıya gösterilmez.
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useEffect, useState } from 'react';

export const ONBOARD_KEY = 'onboard:v1';
const USED = ['theme:prefs', 'adhan:prefs', 'quran:bookmarks', 'zikir:log', 'kaza:state', 'prayer:place', 'mataf.method'];

async function check(): Promise<boolean> {
  try {
    if ((await AsyncStorage.getItem(ONBOARD_KEY)) === '1') return false;
    const old = await AsyncStorage.multiGet(USED);
    if (old.some(([, v]) => v != null)) {
      await AsyncStorage.setItem(ONBOARD_KEY, '1');
      return false;
    }
    return true;
  } catch {
    return false;
  }
}

let need: Promise<boolean> | null = null;
/** Karşılama ekranı gösterilecek mi? Uygulama açıkken bir kez bakılır. */
export const needsOnboarding = () => (need ??= check());

let finish: () => void = () => undefined;
const finished = new Promise<void>((resolve) => { finish = resolve; });

export function setOnboarded() {
  finish();
  return AsyncStorage.setItem(ONBOARD_KEY, '1').catch(() => undefined);
}

/**
 * Karşılama bitti mi (ya da hiç gerekmiyor mu)? Ana sayfa konum iznini bundan sonra ister: önceden sistemin izin
 * penceresi, neden istendiğini anlatan karşılama ekranından önce çıkıyordu.
 */
export function useOnboarded() {
  const [done, setDone] = useState(false);
  useEffect(() => {
    let alive = true;
    needsOnboarding().then((n) => (n ? finished : undefined)).then(() => { if (alive) setDone(true); });
    return () => { alive = false; };
  }, []);
  return done;
}
