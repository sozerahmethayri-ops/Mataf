// Namaz vakti hesaplama yöntemi (Ayarlar). Tek yerde durur: Ayarlar'da değişince Ana sayfa, Vakitler, kutular ve
// bildirimler aynı anda yeni yönteme geçer (önceden uygulama yeniden açılana dek eskisi kalıyordu).
// Seçilmediyse tahmin edilir (Türkiye → Diyanet): elle seçilen şehirde ülkesinden, yoksa telefonun saat diliminden.
// Kayıt düz metin: mataf.method = "Turkey".
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useEffect, useState } from 'react';

import { METHODS, countryMethod, guessMethod, type MethodId } from './prayer';
import { saveItem } from './storage';

const KEY = 'mataf.method';
let chosen: MethodId | null = null;
const subs = new Set<(m: MethodId) => void>();
const valid = (m: string | null): m is MethodId => METHODS.some((x) => x.id === m);
const guess = (country?: string) => (country ? countryMethod(country) : guessMethod());

async function saved(): Promise<MethodId | null> {
  if (chosen) return chosen;
  const raw = await AsyncStorage.getItem(KEY).catch(() => null);
  return valid(raw) ? raw : null;
}
/** `country`: elle seçilen şehrin ülke kodu */
export const getMethod = async (country?: string): Promise<MethodId> => (await saved()) ?? guess(country);

export function setMethod(m: MethodId) {
  chosen = m;
  for (const fn of [...subs]) fn(m);
  return saveItem(KEY, m);
}

export function useMethod(country?: string): MethodId {
  const [m, setM] = useState<MethodId | null>(() => chosen);
  useEffect(() => {
    let alive = true;
    subs.add(setM);
    saved().then((x) => alive && setM(x)).catch(() => undefined);
    return () => { alive = false; subs.delete(setM); };
  }, []);
  return m ?? guess(country);
}
