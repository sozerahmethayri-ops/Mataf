// Telefonda çeviri (Android, ML Kit). Expo Go'da ve web'de yok: null döner, ekran çeviriyi gizler.
import { NativeModule, requireOptionalNativeModule } from 'expo';

declare class MatafTranslateModule extends NativeModule<Record<string, never>> {
  /** İki dilin modeli de telefonda mı */
  isReady(from: string, to: string): Promise<boolean>;
  /** Eksik modeli indir (her dil ~30 MB, bir kez) */
  prepare(from: string, to: string, wifiOnly: boolean): Promise<boolean>;
  translate(text: string, from: string, to: string): Promise<string>;
}

export default requireOptionalNativeModule<MatafTranslateModule>('MatafTranslate');
