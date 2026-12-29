// Android: kullanıcının seçtiği ezan kaydı "vakit girdi" bildiriminin sesi olur (modules/mataf-adhan). Sesi sistem çalar:
// uygulama kapalıyken de ezanın tamamı okunur, bildirime dokununca kesilir, telefon sessizdeyse okunmaz (0.30.0).
import { File } from 'expo-file-system';
import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';

import MatafAdhan from '../../modules/mataf-adhan';
import { OWN_CHANNEL, ownChannelId, type NotifPrefs } from './adhanPlan';

/** Uygulama kapalıyken de ezanın tamamı okunabiliyor mu (Expo Go'da ve Android 7'de hayır) */
export const ownAdhanSupported = !!MatafAdhan && Number(Platform.Version) >= 26;

/**
 * Kaydın kanalını kurar ve kimliğini verir; kayıt yoksa, "Vakit girince ezanı oku" kapalıysa ya da kanal kurulamazsa
 * null (seçilen kısa ses çalar). Eski kayıtların kanalları silinir, telefonun ayarlarında birikmesin.
 */
export async function ownAdhanChannel(prefs: NotifPrefs, name: string): Promise<string | null> {
  if (!MatafAdhan || !ownAdhanSupported) return null;
  let id: string | null = null;
  if (prefs.playAdhan && prefs.adhanUri) {
    try {
      const file = new File(prefs.adhanUri);
      const wanted = ownChannelId(prefs.adhanUri);
      if (file.exists && (await MatafAdhan.createChannel(wanted, name, file.contentUri))) id = wanted;
    } catch { /* kayıt okunamıyor: kısa ses */ }
  }
  const all = await Notifications.getNotificationChannelsAsync().catch(() => []);
  for (const c of all) if (c.id.startsWith(OWN_CHANNEL) && c.id !== id) await Notifications.deleteNotificationChannelAsync(c.id).catch(() => undefined);
  return id;
}
