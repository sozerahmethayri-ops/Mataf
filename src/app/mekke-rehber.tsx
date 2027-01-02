// Mekke rehberi (0.30.0): ziyaret edilen yerler; Mekke'deyken yeniden umre ve şehir dışına gidip dönmek (?bolum=umre). İçerik ve
// kaynakları data/cityGuides.ts'te.
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Text } from 'react-native';

import { FatwaSources, GuidePoints, NotReviewed, SourceLink } from '@/components/GuideParts';
import { PlaceRows } from '@/components/PlaceRows';
import { Btn, Header, Screen, SectionTitle, Segmented, T } from '@/components/ui';
import { AGAIN_LINKS, AGAIN_POINTS, IHRAM_PLACES, MAKKAH_VISITS, TRIP_POINTS, VISIT_LINK } from '@/data/cityGuides';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';

const L = {
  sub: { tr: 'Ziyaret yerleri ve yeniden umre', en: 'Places to visit and another umrah', ar: 'أماكن الزيارة وعمرة أخرى' },
  visits: { tr: 'Ziyaret yerleri', en: 'Places to visit', ar: 'أماكن الزيارة' },
  again: { tr: 'Yeniden umre', en: 'Another umrah', ar: 'عمرة أخرى' },
  extra: { tr: 'Buraları gezmek umrenin parçası değildir; gücünüz ve vaktiniz varsa gidin.', en: 'Visiting these places is not part of umrah; go if you have the strength and time.', ar: 'زيارة هذه الأماكن ليست من أعمال العمرة؛ فزرها إن كانت لديك القدرة والوقت.' },
  where: { tr: 'Nerede ihrama girilir?', en: 'Where to enter ihram', ar: 'من أين يُحرم؟' },
  know: { tr: 'Bilmeniz gerekenler', en: 'What to know', ar: 'ما ينبغي معرفته' },
  steps: { tr: 'Umre adımlarını aç', en: 'Open the umrah steps', ar: 'افتح خطوات العمرة' },
  trip: { tr: 'Şehir dışına gidip dönmek', en: 'Leaving Makkah and coming back', ar: 'الخروج من مكة والرجوع إليها' },
} satisfies Record<string, ML>;

type Part = 'ziyaret' | 'umre';

export default function MakkahGuide() {
  const { t, lang } = useI18n();
  const { bolum } = useLocalSearchParams<{ bolum?: string }>();
  const [part, setPart] = useState<Part>(bolum === 'umre' ? 'umre' : 'ziyaret');
  return (
    <Screen>
      <Header back title={t('guide.makkah')} subtitle={pick(L.sub, lang)} />
      <Segmented<Part> value={part} onChange={setPart} options={[{ value: 'ziyaret', label: pick(L.visits, lang) }, { value: 'umre', label: pick(L.again, lang) }]} />
      {part === 'ziyaret' ? (
        <>
          <Text style={T.body}>{pick(L.extra, lang)}</Text>
          <PlaceRows city="makkah" items={MAKKAH_VISITS} />
          <SourceLink url={VISIT_LINK} />
        </>
      ) : (
        <>
          <SectionTitle>{pick(L.where, lang)}</SectionTitle>
          <PlaceRows city="makkah" items={IHRAM_PLACES} />
          <SectionTitle>{pick(L.know, lang)}</SectionTitle>
          <GuidePoints items={AGAIN_POINTS} />
          <Btn title={pick(L.steps, lang)} icon="list" onPress={() => router.push('/umre')} />
          <SectionTitle>{pick(L.trip, lang)}</SectionTitle>
          <GuidePoints items={TRIP_POINTS} />
          <FatwaSources links={AGAIN_LINKS} />
        </>
      )}
      <NotReviewed />
    </Screen>
  );
}
