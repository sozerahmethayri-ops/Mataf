import { useKeepAwake } from 'expo-keep-awake';

/** Ekran açıkken telefon kararmasın (sayaç, okuma, yol tarifi). Web'deki (iPhone) karşılığı: useAwake.web.ts */
export function useAwake() {
  // Uygulama kapanırken kilidi bırakamamak hata kaydına düşmesin
  useKeepAwake(undefined, { suppressDeactivateWarnings: true });
}
