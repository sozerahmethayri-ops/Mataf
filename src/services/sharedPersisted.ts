// Ekranlar arasında ortak, cihazda saklanan küçük kayıtlar: ana sayfa kartı ile ayrıntı ekranı aynı değeri görür.
// usePersisted'dan farkı: kayıt nesne olmak zorunda değil ve okunurken temizlenir. Her açılışta kayıt yeniden okunur
// (yedekten geri yüklemeden sonra da güncel kalsın). Kullanım: const useX = sharedPersisted('anahtar', başlangıç, temizle);
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useCallback, useEffect, useState } from 'react';

import { saveItem } from './storage';

export function sharedPersisted<T>(key: string, initial: T, clean: (raw: unknown) => T) {
  let value = initial;
  let version = 0;
  const listeners = new Set<(v: T) => void>();
  const emit = (v: T) => {
    value = v;
    for (const fn of listeners) fn(v);
  };
  const reload = async () => {
    const before = version;
    try {
      const raw = await AsyncStorage.getItem(key);
      if (version !== before) return; // okurken değişti: yeni değer kalsın
      let v = initial;
      try {
        v = raw ? clean(JSON.parse(raw)) : initial;
      } catch {
        /* bozuk kayıt: başlangıç değeri */
      }
      emit(v);
    } catch {
      /* okunamadı: eldeki kalsın */
    }
  };
  return function useShared() {
    const [v, setV] = useState<T>(value);
    useEffect(() => {
      const on = (x: T) => setV(() => x);
      listeners.add(on);
      reload();
      return () => {
        listeners.delete(on);
      };
    }, []);
    const set = useCallback((next: T | ((prev: T) => T)) => {
      const n = typeof next === 'function' ? (next as (prev: T) => T)(value) : next;
      version++;
      emit(n);
      saveItem(key, JSON.stringify(n));
    }, []);
    return [v, set] as const;
  };
}
