import { reloadAppAsync } from 'expo';
import { Platform } from 'react-native';

/** Uygulamayı yeniden başlatır: Arapça seçilince yön, yedek geri yüklenince kayıtlar ancak böyle tazelenir. */
export function restartApp() {
  if (Platform.OS === 'web') window.location.reload();
  else reloadAppAsync('mataf').catch(() => undefined);
}
