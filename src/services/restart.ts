import { reloadAppAsync } from 'expo';
import { AppState, Platform } from 'react-native';

import { deviceZone } from './country';
import { clockStale } from './prayer';

/** Uygulamayı yeniden başlatır: Arapça seçilince yön, yedek geri yüklenince kayıtlar ancak böyle tazelenir. */
export function restartApp() {
  if (Platform.OS === 'web') window.location.reload();
  else reloadAppAsync('mataf').catch(() => undefined);
}

// Uçaktan inince telefonun saat dilimi değişir, açık kalan uygulamanınki değişmez: Hermes dilimi açılışta okuyup saklar,
// React Native de haber vermez (hermes-interfaces.h, resetTimezoneCache). Almanya'dan gelen, Mekke'nin vakitlerini iki saat
// geri okurdu. Uygulamaya dönünce saat tutmuyorsa yeniden açılır; Türkiye ile Suudi Arabistan'ın saati aynıdır, orada gerekmez.
const born = deviceZone();
AppState.addEventListener('change', (s) => {
  if (s !== 'active') return;
  const zone = deviceZone();
  if (zone !== born && clockStale(new Date(), zone)) restartApp();
});
