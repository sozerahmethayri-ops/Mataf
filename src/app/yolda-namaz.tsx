// Yolculukta namaz (0.30.0): yolcu kaç rekât kılar, Harem'de cenaze namazı nasıl kılınır, hangi vakitlerde namaz kılınmaz.
// ?bolum=cenaze ya da kerahat o bölümle açılır. İçerik ve Diyanet kaynakları data/travelPrayer.ts'te.
import { useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Linking, Text, View } from 'react-native';

import { DuaBlock } from '@/components/DuaBlock';
import { NotReviewed } from '@/components/GuideParts';
import { Icon } from '@/components/Icon';
import { KerahatTimes } from '@/components/KerahatTimes';
import { InkLine, InkView, Medal } from '@/components/ink';
import { Header, ListRow, Screen, SectionTitle, Segmented, T } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import {
  FARD, FUNERAL_DUA, FUNERAL_INTRO, FUNERAL_LATE, FUNERAL_LINKS, FUNERAL_STEPS, KERAHAT_LINKS, KERAHAT_POINTS, KERAHAT_RULE, TRAVEL_LINKS,
  TRAVEL_POINTS, TRAVEL_WHERE, type FatwaLink,
} from '@/data/travelPrayer';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { PLACES, shownDay } from '@/services/prayer';
import { usePrayerPlace } from '@/services/prayerPlace';
import { useNow } from '@/services/useNow';

const L = {
  title: { tr: 'Yolculukta namaz', en: 'Prayer on the journey', ar: 'الصلاة في السفر' },
  sub: { tr: 'Rekât sayısı, cenaze namazı, kerahat vakitleri', en: 'Number of rak‘ahs, funeral prayer, disliked times', ar: 'عدد الركعات وصلاة الجنازة وأوقات الكراهة' },
  rekat: { tr: 'Kaç rekât', en: 'Rak‘ahs', ar: 'الركعات' },
  cenaze: { tr: 'Cenaze', en: 'Funeral', ar: 'الجنازة' },
  kerahat: { tr: 'Kerahat', en: 'Disliked times', ar: 'الكراهة' },
  fard: { tr: 'Yolcunun kıldığı farzlar', en: 'The fard prayers of a traveller', ar: 'فرائض المسافر' },
  same: { tr: 'Sabah ve akşam değişmez.', en: 'Fajr and Maghrib do not change.', ar: 'الفجر والمغرب لا يتغيران.' },
  rak: { tr: 'rekât', en: 'rak‘ahs', ar: 'ركعات' },
  who: { tr: 'Bilmeniz gerekenler', en: 'What to know', ar: 'ما ينبغي معرفته' },
  how: { tr: 'Nasıl kılınır?', en: 'How it is performed', ar: 'كيف تُصلَّى؟' },
  late: { tr: 'Geç kaldıysanız', en: 'If you arrive late', ar: 'إن تأخرت' },
  today: { tr: 'Bugünün kerahat vakitleri', en: 'Today’s disliked times', ar: 'أوقات الكراهة اليوم' },
  tomorrow: { tr: 'Yarının kerahat vakitleri', en: 'Tomorrow’s disliked times', ar: 'أوقات الكراهة غدًا' },
  at: { tr: 'Yer: {p}', en: 'Place: {p}', ar: 'المكان: {p}' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
  source: { tr: 'Kaynak: Diyanet Din İşleri Yüksek Kurulu (Hanefî)', en: 'Source: Diyanet High Board of Religious Affairs (Hanafi)', ar: 'المصدر: المجلس الأعلى للشؤون الدينية في تركيا (المذهب الحنفي)' },
} satisfies Record<string, T3>;

type Part = 'rekat' | 'cenaze' | 'kerahat';

export default function TravelPrayer() {
  const { lang } = useI18n();
  const { bolum } = useLocalSearchParams<{ bolum?: string }>();
  const [part, setPart] = useState<Part>(bolum === 'cenaze' || bolum === 'kerahat' ? bolum : 'rekat');
  return (
    <Screen>
      <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
      <Segmented<Part> value={part} onChange={setPart} options={(['rekat', 'cenaze', 'kerahat'] as const).map((v) => ({ value: v, label: pick(L[v], lang) }))} />
      {part === 'rekat' ? <Rakahs /> : part === 'cenaze' ? <Funeral /> : <Disliked />}
      <NotReviewed />
    </Screen>
  );
}

function Rakahs() {
  const { t, lang } = useI18n();
  return (
    <>
      {TRAVEL_WHERE.map((w) => (
        <InkView key={w.icon} accessible style={{ flexDirection: 'row', gap: 12, padding: 14, borderRadius: 16, backgroundColor: C.surface }}>
          <Icon name={w.icon} size={24} color={C.accent} />
          <View style={{ flex: 1, gap: 4 }}>
            <Text style={T.h3}>{pick(w.title, lang)}</Text>
            <Text style={T.body}>{pick(w.text, lang)}</Text>
          </View>
        </InkView>
      ))}
      <SectionTitle>{pick(L.fard, lang)}</SectionTitle>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {FARD.map((f) => (
          <InkView key={f.key} accessible accessibilityLabel={`${t(`pray.${f.key}` as const).split(' · ').pop()}: ${f.n} ${pick(L.rak, lang)}`}
            style={{ flexGrow: 1, minWidth: fs(56), alignItems: 'center', paddingVertical: 10, paddingHorizontal: 4, borderRadius: 14, backgroundColor: C.card }}>
            <Text style={{ fontSize: fs(13), fontWeight: '600', color: C.ink2 }}>{t(`pray.${f.key}` as const).split(' · ').pop()}</Text>
            <Text style={{ fontSize: fs(24), fontWeight: '700', color: f.cut ? C.accent : C.ink }}>{f.n}</Text>
          </InkView>
        ))}
      </View>
      <Text style={T.muted}>{pick(L.same, lang)}</Text>
      <SectionTitle>{pick(L.who, lang)}</SectionTitle>
      <Points items={TRAVEL_POINTS} />
      <Sources links={TRAVEL_LINKS} />
    </>
  );
}

function Funeral() {
  const { lang } = useI18n();
  return (
    <>
      <Text style={T.body}>{pick(FUNERAL_INTRO, lang)}</Text>
      <SectionTitle>{pick(L.how, lang)}</SectionTitle>
      {FUNERAL_STEPS.map((x, i) => (
        <View key={x.title.tr} style={{ gap: 10 }}>
          <View style={{ flexDirection: 'row', gap: 12 }}>
            {i > 0 && <Medal label={String(i)} size={36} />}
            <View style={{ flex: 1, gap: 2 }}>
              <Text style={T.h3}>{pick(x.title, lang)}</Text>
              <Text style={T.body}>{pick(x.text, lang)}</Text>
            </View>
          </View>
          {x.dua && <DuaBlock d={FUNERAL_DUA} />}
        </View>
      ))}
      <SectionTitle>{pick(L.late, lang)}</SectionTitle>
      <Text style={T.body}>{pick(FUNERAL_LATE, lang)}</Text>
      <Sources links={FUNERAL_LINKS} />
    </>
  );
}

function Disliked() {
  const { lang } = useI18n();
  const { loc, method, label } = usePrayerPlace(lang);
  const [now] = useNow();
  const day = shownDay(loc.lat, loc.lng, method, now, loc.tz);
  const place = label === 'makkah' || label === 'madinah' ? pick(L[label as keyof typeof PLACES], lang) : label;
  return (
    <>
      <SectionTitle>{pick(day.tomorrow ? L.tomorrow : L.today, lang)}</SectionTitle>
      <KerahatTimes t={day.t} tz={loc.tz} now={now} />
      {!!place && <Text style={T.small}>{pick(L.at, lang).replace('{p}', place)}</Text>}
      <Text style={T.body}>{pick(KERAHAT_RULE, lang)}</Text>
      <SectionTitle>{pick(L.who, lang)}</SectionTitle>
      <Points items={KERAHAT_POINTS} />
      <Sources links={KERAHAT_LINKS} />
    </>
  );
}

function Points({ items }: { items: T3[] }) {
  const { lang } = useI18n();
  return (
    <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, paddingHorizontal: 14 }}>
      {items.map((p, i) => (
        <View key={p.tr} accessible style={{ paddingVertical: 12 }}>
          {i > 0 && <InkLine at="top" />}
          <Text style={T.body}>{pick(p, lang)}</Text>
        </View>
      ))}
    </InkView>
  );
}

function Sources({ links }: { links: FatwaLink[] }) {
  const { lang } = useI18n();
  return (
    <View>
      <Text style={T.small}>{pick(L.source, lang)}</Text>
      {links.map((x) => (
        <ListRow key={x.url} title={pick(x.title, lang)} onPress={() => Linking.openURL(x.url)} right={<Icon name="external" size={16} color={C.muted} />} />
      ))}
    </View>
  );
}
