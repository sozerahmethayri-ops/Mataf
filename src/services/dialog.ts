// Onay ve bilgi pencereleri. Telefonda yerel pencere (Alert) açılır. Web'de (iPhone sürümü) react-native-web'in
// Alert.alert'i hiçbir şey yapmaz: silme, gruptan ayrılma ve yedek geri yükleme iPhone'da çalışmıyordu; orada
// kökteki components/DialogHost penceresi açılır (0.28.0).
import { Alert, Platform } from 'react-native';

import type { Key } from '@/i18n/strings';

export type DialogButton = { text: string; onPress?: () => void; style?: 'cancel' | 'destructive' };
export type DialogRequest = { title: string; message?: string; buttons: DialogButton[] };
type Translate = (key: Key) => string;

let host: ((d: DialogRequest) => void) | null = null;
/** Web penceresi kendini burada kaydeder. */
export function setDialogHost(fn: ((d: DialogRequest) => void) | null) {
  host = fn;
}

export function showDialog(title: string, message: string | undefined, buttons: DialogButton[]) {
  if (Platform.OS === 'web') host?.({ title, message, buttons });
  else Alert.alert(title, message, buttons, { cancelable: true });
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
