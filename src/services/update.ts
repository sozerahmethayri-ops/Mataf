// Güncelleme uyarısı (yalnız Android, APK ile dağıtım): derleme iş akışı her APK ile birlikte apk-latest
// sürümüne version.json koyar. Uygulama en çok 6 saatte bir bakar; yeni sürüm varsa ana sayfada şerit çıkar.
// "Sonra" denirse o sürüm için bir daha gösterilmez.
import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';
import { useEffect, useState } from 'react';
import { Platform } from 'react-native';

import { getJson } from './cache';
import { saveItem } from './storage';
import { newer } from './version';

export const VERSION_URL = 'https://github.com/sozerahmethayri-ops/Mataf/releases/download/apk-latest/version.json';
export { newer };
export type UpdateInfo = { version: string; apk: string };
const K_LAST = 'update:last';
const K_INFO = 'update:info';
const K_DISMISSED = 'update:dismissed';

export const localVersion = () => Constants.expoConfig?.version ?? '0';

/** `force`: süreye bakmadan sunucuya sorar, ulaşılamazsa hata verir (Ayarlar'daki "Güncellemeleri denetle") */
export async function checkUpdate(force = false): Promise<UpdateInfo | null> {
  if (Platform.OS !== 'android') return null;
  let info: UpdateInfo | null = null;
  const last = Number((await AsyncStorage.getItem(K_LAST).catch(() => null)) || 0);
  if (force || Date.now() - last > 6 * 3600e3) {
    try {
      const j = await getJson<Partial<UpdateInfo>>(VERSION_URL, 15000, { 'Cache-Control': 'no-cache' });
      if (typeof j.version === 'string' && typeof j.apk === 'string') {
        info = { version: j.version, apk: j.apk };
        await saveItem(K_LAST, String(Date.now()));
        await saveItem(K_INFO, JSON.stringify(info));
      }
    } catch (e) {
      if (force) throw e;
    }
  }
  try {
    info ??= JSON.parse((await AsyncStorage.getItem(K_INFO)) ?? 'null') as UpdateInfo | null;
    if (!info || !newer(info.version, localVersion())) return null;
    return !force && (await AsyncStorage.getItem(K_DISMISSED)) === info.version ? null : info;
  } catch {
    return null;
  }
}

/** Ana sayfa şeridi için: [yeni sürüm ya da null, "sonra" (bu sürümü gizle)] */
export function useUpdate(): [UpdateInfo | null, () => void] {
  const [info, setInfo] = useState<UpdateInfo | null>(null);
  useEffect(() => {
    let alive = true;
    checkUpdate().then((u) => { if (alive) setInfo(u); });
    return () => { alive = false; };
  }, []);
  const later = () => {
    if (info) void saveItem(K_DISMISSED, info.version);
    setInfo(null);
  };
  return [info, later];
}
