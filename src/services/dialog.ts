// Onay ve bilgi pencereleri: kökteki components/DialogHost açar. Web'de (iPhone sürümü) react-native-web'in Alert'i
// hiçbir şey yapmaz (silme, gruptan ayrılma ve geri yükleme çalışmıyordu; 0.28.0). Android'de Alert sistemin gri
// kutusu ve turkuaz, küçük düğmeleriyle açılıyor, uygulamanın rengine ve yazı boyuna uymuyordu (0.30.0). Yerel
// pencere yalnız DialogHost'un olmadığı yerde (iOS uygulaması) kalır.
import { Alert, Platform } from 'react-native';

import type { Key } from '@/i18n/strings';

export type DialogButton = { text: string; onPress?: () => void; style?: 'cancel' | 'destructive' };
export type DialogRequest = { title: string; message?: string; buttons: DialogButton[] };
type Translate = (key: Key) => string;

let host: ((d: DialogRequest) => void) | null = null;
/** DialogHost kendini burada kaydeder. */
export function setDialogHost(fn: ((d: DialogRequest) => void) | null) {
  host = fn;
}

export function showDialog(title: string, message: string | undefined, buttons: DialogButton[]) {
  if (host) host({ title, message, buttons });
  else if (Platform.OS !== 'web') Alert.alert(title, message, buttons, { cancelable: true });
}

/** Bilgi: tek düğme ("Tamam") */
export const inform = (t: Translate, title: string, message?: string) => showDialog(title, message, [{ text: t('common.ok') }]);

/** Onay: "Vazgeç" ve eylem düğmesi (ör. "Sil"). `danger` geri alınamayan işlerde kırmızı. */
export function confirm(t: Translate, title: string, opts: { message?: string; yes: string; danger?: boolean; onYes: () => void }) {
  showDialog(title, opts.message, [
    { text: t('common.cancel'), style: 'cancel' },
    { text: opts.yes, style: opts.danger ? 'destructive' : undefined, onPress: opts.onYes },
  ]);
}
