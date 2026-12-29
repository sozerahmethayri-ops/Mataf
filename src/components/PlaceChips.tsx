// Vakitler nereye göre: Konumum, Mekke, Medine, elle seçilen şehir ve "Başka şehir" (→ /vakit-yeri). Ana sayfa, Vakitler
// ve Ezan bildirimleri aynı düğmeleri kullanır.
import { router } from 'expo-router';
import { View } from 'react-native';

import { pick, useI18n } from '@/i18n';
import type { City } from '@/services/cities';
import type { PlaceId } from '@/services/prayerPlace';
import { Chip } from './ui';

const L = {
  auto: { tr: 'Konumum', en: 'My location', ar: 'موقعي' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
  choose: { tr: 'Şehir seç', en: 'Choose a city', ar: 'اختر مدينة' },
  other: { tr: 'Başka şehir', en: 'Another city', ar: 'مدينة أخرى' },
};

/** `city`: elle seçilen son şehir (seçili olmasa da durur, bir dokunuşla dönülür); `forNotif`: seçim bildirimler için de geçerli */
export function PlaceChips({ value, city, onPick, onOther, forNotif }: { value: PlaceId; city?: City; onPick: (p: PlaceId) => void; onOther?: () => void; forNotif?: boolean }) {
  const { lang } = useI18n();
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
      {(['auto', 'makkah', 'madinah'] as const).map((p) => <Chip key={p} tight label={pick(L[p], lang)} active={p === value} onPress={() => onPick(p)} />)}
      {city && <Chip tight label={city.name[lang]} active={value === 'city'} onPress={() => onPick('city')} />}
      <Chip tight label={pick(city ? L.other : L.choose, lang)} onPress={() => { onOther?.(); router.push(forNotif ? '/vakit-yeri?bildirim=1' : '/vakit-yeri'); }} />
    </View>
  );
}
