// Web ve iOS: kullanıcının ezan kaydı bildirim sesi olamaz (iOS'ta bildirim sesi en çok 30 sn). Android'deki karşılığı:
// ownAdhan.android.ts.
import type { NotifPrefs } from './adhanPlan';

/** Uygulama kapalıyken de ezanın tamamı okunabiliyor mu */
export const ownAdhanSupported = false;

export async function ownAdhanChannel(_prefs: NotifPrefs, _name: string): Promise<string | null> {
  return null;
}
