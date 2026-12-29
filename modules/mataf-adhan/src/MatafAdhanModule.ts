import { NativeModule, requireOptionalNativeModule } from 'expo';

declare class MatafAdhanModule extends NativeModule<Record<string, never>> {
  /**
   * Sesi `sound` (content:// adresi) olan bildirim kanalını kurar. Kanal zaten varsa sesi değişmez (Android kuralı),
   * bu yüzden her kaydın kanalı ayrıdır. Kanal bu sesi taşıyorsa true.
   */
  createChannel(id: string, name: string, sound: string): Promise<boolean>;
}

export default requireOptionalNativeModule<MatafAdhanModule>('MatafAdhan');
