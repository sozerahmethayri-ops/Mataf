// Cihaz kaydına yazma. Kişisel kayıtlar (ayraç, namaz kaydı, zikir, ayarlar) ve ağ önbelleği buradan yazılır;
// yer dolarsa eski önbellek silinip yeniden denenir (storageCore).
import AsyncStorage from '@react-native-async-storage/async-storage';

import { saveWith } from './storageCore';

export { CACHE_PREFIX } from './storageCore';

/** Hata vermez; yazılamadıysa false döner. */
export const saveItem = (key: string, value: string) => saveWith(AsyncStorage as never, key, value);
