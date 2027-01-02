// Medine rehberi: Mescid-i Nebevî'de ve şehirde ziyaret edilen yerler (data/cityGuides). Her satır uygulamanın içinde açılır;
// 0.28.0'a kadar şehirdeki yerler tarayıcıda harita sitesine gidiyordu.
import { Text } from 'react-native';

import { NotReviewed, SourceLink } from '@/components/GuideParts';
import { PlaceRows } from '@/components/PlaceRows';
import { Header, Screen, SectionTitle, T } from '@/components/ui';
import { MADINAH_FACTS, MADINAH_MOSQUE, MADINAH_VISITS, VISIT_LINK } from '@/data/cityGuides';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';

const L = {
  sub: { tr: 'Mescid-i Nebevî ve çevresi', en: 'The Prophet’s Mosque and around', ar: 'المسجد النبوي وما حوله' },
  mosque: { tr: 'Mescid-i Nebevî’de', en: 'In the Prophet’s Mosque', ar: 'في المسجد النبوي' },
  city: { tr: 'Medine’de ziyaret', en: 'Visits in Madinah', ar: 'زيارات في المدينة' },
  hours: { tr: 'Ziyaret saatleri ve kurallar değişebilir; sahadaki görevlileri dinleyin.', en: 'Visiting hours and rules can change; follow the staff on site.', ar: 'قد تتغير أوقات الزيارة وقواعدها؛ فاتبع تعليمات الموظفين في الموقع.' },
} satisfies Record<string, ML>;

export default function MadinahGuide() {
  const { t, lang } = useI18n();
  return (
    <Screen>
      <Header back title={t('guide.title')} subtitle={pick(L.sub, lang)} />
      <SectionTitle>{pick(L.mosque, lang)}</SectionTitle>
      <PlaceRows city="madinah" items={MADINAH_MOSQUE} />
      <PlaceRows city="madinah" items={MADINAH_FACTS} />
      <SectionTitle>{pick(L.city, lang)}</SectionTitle>
      <PlaceRows city="madinah" items={MADINAH_VISITS} />
      <Text style={T.small}>{pick(L.hours, lang)}</Text>
      <SourceLink url={VISIT_LINK} />
      <NotReviewed />
    </Screen>
  );
}
