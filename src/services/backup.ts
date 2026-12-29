// Yedekleme: uygulamanın cihazda tuttuğu kişisel veriler (zikir defteri, kaza, ayraçlar, otel, sağlık kartı,
// ayarlar…) tek bir JSON dosyasına yazılır ve paylaşılır; geri yüklerken aynı dosya seçilir.
// Ağ önbelleği (cache:*) ve yarım kalan tavaf/sa'y oturumları yedeğe girmez.
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as DocumentPicker from 'expo-document-picker';
import { File, Paths } from 'expo-file-system';
import * as Sharing from 'expo-sharing';
import { Platform, Share } from 'react-native';

import { applyDirection } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { SKIP, forThisPhone, parseBackup, type Backup } from './backupFormat';
import { saveItem } from './storage';

export async function buildBackup(version: string): Promise<Backup> {
  const keys = (await AsyncStorage.getAllKeys()).filter((k) => !SKIP(k));
  const pairs = await AsyncStorage.multiGet(keys);
  const data: Record<string, string> = {};
  for (const [k, v] of pairs) if (v != null) data[k] = v;
  return { app: 'MATAF', version, at: new Date().toISOString(), data };
}

/**
 * Web'de paylaşma penceresi (iPhone: "Dosyalar'a Kaydet", WhatsApp…). Ana ekrana eklenen uygulamada indirme bağlantısı ya
 * hiçbir şey yapmıyor ya da geri dönüşü olmayan bir ekran açıyor (WebKit 275288, 290847). Bilgisayarda ve dosya
 * paylaşamayan tarayıcıda null: dosya iner. Kullanıcı vazgeçerse false.
 */
async function shareInBrowser(json: string, name: string): Promise<boolean | null> {
  if (!navigator.canShare || navigator.maxTouchPoints < 2) return null;
  const files = [new globalThis.File([json], name, { type: 'application/json' })];
  if (!navigator.canShare({ files })) return null;
  try {
    await navigator.share({ files });
    return true;
  } catch (e) {
    return (e as Error).name === 'AbortError' ? false : null;
  }
}

/** Yedeği dosya olarak paylaşır; paylaşamayan tarayıcıda indirir (`downloaded`: yazılan kayıt sayısı). `done`: kullanıcı vazgeçmedi. */
export async function exportBackup(version: string): Promise<{ done: boolean; downloaded?: number }> {
  const b = await buildBackup(version);
  const json = JSON.stringify(b);
  const name = `mataf-yedek-${b.at.slice(0, 10)}.json`;
  if (Platform.OS === 'web') {
    const shared = await shareInBrowser(json, name);
    if (shared !== null) return { done: shared };
    const url = URL.createObjectURL(new Blob([json], { type: 'application/json' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 60e3); // Safari dosyayı tıklamadan sonra okur: hemen silinirse inmiyor (WebKit 211234)
    return { done: true, downloaded: Object.keys(b.data).length };
  }
  const f = new File(Paths.cache, name);
  if (f.exists) f.delete();
  f.create();
  f.write(json);
  if (await Sharing.isAvailableAsync()) await Sharing.shareAsync(f.uri, { mimeType: 'application/json', dialogTitle: name, UTI: 'public.json' });
  else await Share.share({ message: json });
  return { done: true };
}

/** Dosya seçtirip geri yükler; seçilmezse null. Var olan aynı adlı kayıtların üzerine yazar. `lost`: yer kalmadığı için yazılamayan kayıt. */
export async function importBackup(): Promise<{ count: number; lost: number; at: string } | null> {
  const r = await DocumentPicker.getDocumentAsync({ type: ['application/json', 'text/plain', '*/*'], copyToCacheDirectory: true, multiple: false });
  if (r.canceled || !r.assets?.[0]) return null;
  const uri = r.assets[0].uri;
  const text = Platform.OS === 'web' ? await (await fetch(uri)).text() : await new File(uri).text();
  const b = parseBackup(text);
  let count = 0;
  let lost = 0;
  for (const [k, v] of Object.entries(b.data)) {
    if (SKIP(k)) continue;
    if (await saveItem(k, forThisPhone(k, v))) count++; else lost++;
  }
  if (b.data['mataf.lang']) applyDirection(b.data['mataf.lang'] as Lang);
  return { count, lost, at: b.at };
}
