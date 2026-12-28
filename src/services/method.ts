// Namaz vakti hesaplama yöntemi (Ayarlar). Tek yerde durur: Ayarlar'da değişince Ana sayfa, Vakitler, kutular ve
// bildirimler aynı anda yeni yönteme geçer (önceden uygulama yeniden açılana dek eskisi kalıyordu).
// Seçilmediyse saat dilimine göre tahmin edilir (Türkiye → Diyanet). Kayıt düz metin: mataf.method = "Turkey".
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useEffect, useState } from 'react';

import { METHODS, guessMethod, type MethodId } from './prayer';
import { saveItem } from './storage';

const KEY = 'mataf.method';
let chosen: MethodId | null = null;
const subs = new Set<(m: MethodId) => void>();
const valid = (m: string | null): m is MethodId => METHODS.some((x) => x.id === m);

export async function getMethod(): Promise<MethodId> {
  if (chosen) return chosen;
  const raw = await AsyncStorage.getItem(KEY).catch(() => null);
  return valid(raw) ? raw : guessMethod();
}

export function setMethod(m: MethodId) {
  chosen = m;
  for (const fn of [...subs]) fn(m);
  return saveItem(KEY, m);
}

export function useMethod(): MethodId {
  const [m, setM] = useState<MethodId>(() => chosen ?? guessMethod());
  useEffect(() => {
    let alive = true;
    subs.add(setM);
    getMethod().then((x) => alive && setM(x)).catch(() => undefined);
    return () => { alive = false; subs.delete(setM); };
  }, []);
  return m;
}
