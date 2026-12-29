import { NativeModule, requireOptionalNativeModule } from 'expo';

declare class MatafSplashModule extends NativeModule<Record<string, never>> {
  /**
   * Bir sonraki açılışın rengi: `palette` plugins/withPaletteSplash'taki adlardan (olmayan ad app.json'daki temadır),
   * `mode` `system`, `light` ya da `dark`. İkisini de Android saklar. Android 12'den eski telefonda false.
   */
  setSplash(palette: string, mode: string): Promise<boolean>;
}

export default requireOptionalNativeModule<MatafSplashModule>('MatafSplash');
