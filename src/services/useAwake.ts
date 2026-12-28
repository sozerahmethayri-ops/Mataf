import { activateKeepAwakeAsync, deactivateKeepAwake } from 'expo-keep-awake';
import { useEffect, useId } from 'react';
import { AppState, Platform } from 'react-native';

/**
 * Ekran açıkken telefon kararmasın (sayaç, okuma, yol tarifi). expo-keep-awake'in kendi kancası web'de (iPhone)
 * iki yerde yetmiyordu: kilit alınamadan ekrandan çıkılınca yakalanmayan hata veriyor; tarayıcı arkaya geçince kilidi
 * bıraktığı hâlde geri dönülünce yeniden almıyor, tavaf ortasında mesaja bakıp dönenin ekranı kararıyordu (0.28.0).
 */
export function useAwake() {
  const tag = useId();
  useEffect(() => {
    let alive = true;
    const off = () => { deactivateKeepAwake(tag).catch(() => undefined); };
    const on = () => { activateKeepAwakeAsync(tag).then(() => { if (!alive) off(); }).catch(() => undefined); };
    on();
    const sub = Platform.OS === 'web' ? AppState.addEventListener('change', (s) => { if (s === 'active') on(); }) : null;
    return () => { alive = false; sub?.remove(); off(); };
  }, [tag]);
}
