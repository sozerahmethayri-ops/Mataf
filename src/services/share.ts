// Metin paylaşma: telefonun paylaşma penceresi. Paylaşmayı desteklemeyen tarayıcıda metin panoya kopyalanır ve bu
// söylenir (önceden düğme orada hiçbir şey yapmıyordu, 0.28.0).
import { Platform, Share } from 'react-native';

import type { Key } from '@/i18n/strings';
import { inform } from './dialog';

export async function shareText(t: (key: Key) => string, message: string) {
  if (Platform.OS === 'web' && typeof navigator !== 'undefined' && !navigator.share) {
    try {
      await navigator.clipboard.writeText(message);
      inform(t, t('common.copied'));
    } catch { /* pano izni yok: yapılacak bir şey yok */ }
    return;
  }
  await Share.share({ message }).catch(() => undefined); // vazgeçilince reddedilir
}
