// Telefonla arama. Numara kullanıcının yazdığı gibi gelebilir ("+966 12 …", Arap klavyesinde "٩١١"): boşluk ve tire
// atılır, rakamlar çevrilir. Önceden Arap rakamıyla yazılan yakının numarası boş aranıyordu (0.28.0).
import { Linking } from 'react-native';

import { latinDigits } from '@/i18n/format';

export const callPhone = (n: string) => Linking.openURL(`tel:${latinDigits(n).replace(/[^\d+]/g, '')}`).catch(() => undefined);
