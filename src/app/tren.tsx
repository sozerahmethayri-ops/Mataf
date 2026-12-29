// Haremeyn Hızlı Treni: beş istasyon haritada ve listede (uzaklık, yol tarifi), yaklaşık süreler, bilet ve bagaj
// bilgisi; sefer saatleri ve bilet için resmî siteye bağlantı.
import { useMemo, useState } from 'react';
import { Linking, Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Icon } from '@/components/Icon';
import { OnlineMap } from '@/components/OnlineMap';
import type { PlainPin } from '@/components/PlainMap';
import { GoldEdges, InkLine, InkPressable, InkView } from '@/components/ink';
import { Btn, Card, Header, SectionTitle, T, a11y } from '@/components/ui';
import { C, fs, hs } from '@/constants/theme';
import { HHR_LINKS, HHR_STATIONS, HHR_TIMES, HHR_TIPS } from '@/data/train';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { goTo } from '@/services/directions';
import { useCoarseLocation } from '@/services/location';
import { meters } from '@/services/transport';

const L = {
  title: { tr: 'Haremeyn treni', en: 'Haramain train', ar: 'قطار الحرمين' },
  sub: { tr: 'Mekke – Cidde – Medine hızlı treni', en: 'Makkah – Jeddah – Madinah high-speed rail', ar: 'قطار مكة – جدة – المدينة السريع' },
  station: { tr: 'Tren istasyonu', en: 'Train station', ar: 'محطة قطار الحرمين' },
  times: { tr: 'Yaklaşık süreler', en: 'Approximate times', ar: 'المدد التقريبية' },
  stations: { tr: 'İstasyonlar', en: 'Stations', ar: 'المحطات' },
  tips: { tr: 'Bilet ve bagaj', en: 'Tickets and luggage', ar: 'التذاكر والأمتعة' },
  timetable: { tr: 'Sefer saatleri', en: 'Timetable', ar: 'مواعيد الرحلات' },
  book: { tr: 'Bilet al', en: 'Buy ticket', ar: 'احجز' },
  nearest: { tr: 'size en yakın', en: 'nearest to you', ar: 'الأقرب إليك' },
  route: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  src: { tr: 'İstasyon yerleri: © OpenStreetMap katkıcıları. Süreler: Suudi Basın Ajansı (Mayıs 2026). Sefer ve ücretler değişebilir; resmî siteye bakın.', en: 'Station locations: © OpenStreetMap contributors. Times: Saudi Press Agency (May 2026). Services and fares change; check the official site.', ar: 'مواقع المحطات: © مساهمو OpenStreetMap. المدد: وكالة الأنباء السعودية (مايو 2026). قد تتغير الرحلات والأسعار؛ راجع الموقع الرسمي.' },
};

export default function TrainScreen() {
  const { lang: lg } = useI18n();
  const insets = useSafeAreaInsets();
  const { fix } = useCoarseLocation(true, false); // yalnız "size en yakın" için: izin sorulmaz
  const here = useMemo(() => (fix ? { lat: fix.lat, lng: fix.lng } : null), [fix]);
  const [sel, setSel] = useState<string | null>(null);
  // Hattın iki ucu hep adıyla görünür (yalnız büyük iğnenin adı yazılır): haritada beş adsız nokta duruyordu
  const pins: PlainPin[] = HHR_STATIONS.map((s) => ({ id: s.id, lat: s.lat, lng: s.lng, color: C.accent, label: pick(s.name, lg), big: s.id === sel || s.id === 'makkah' || s.id === 'madinah' }));
  const line = { coords: HHR_STATIONS.map((s) => ({ lat: s.lat, lng: s.lng })), color: C.accent, dashed: true, width: 3 };
  const nearest = here ? [...HHR_STATIONS].sort((a, b) => meters(here, a) - meters(here, b))[0] : null;

  return (
    <View style={{ flex: 1 }}>
      <View style={{ paddingTop: insets.top, paddingHorizontal: 16, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)} />
      </View>
      <View style={{ height: 230 }}>
        <OnlineMap pins={pins} lines={[line]} user={here} selectedId={sel ?? undefined} onPin={(id) => setSel(id === sel ? null : id)}
          fitTo={HHR_STATIONS.map((s) => ({ lat: s.lat, lng: s.lng }))} fitKey={sel ?? 'all'} center={{ lat: 22.9, lng: 39.4 }}
          padding={{ top: 30, bottom: 30, left: 40, right: 40 }} />
        <GoldEdges />
      </View>
      <ScrollView contentContainerStyle={{ padding: 16, gap: 12, paddingBottom: insets.bottom + 24 }}>
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Btn title={pick(L.timetable, lg)} icon="clock" kind="secondary" style={{ flex: 1 }} onPress={() => Linking.openURL(HHR_LINKS.timetable)} />
          <Btn title={pick(L.book, lg)} icon="nav" style={{ flex: 1 }} onPress={() => Linking.openURL(HHR_LINKS.book)} />
        </View>

        <SectionTitle>{pick(L.times, lg)}</SectionTitle>
        <Card style={{ gap: 0, paddingVertical: 4 }}>
          {HHR_TIMES.map((x, i) => (
            <View key={i} style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', columnGap: 10, paddingVertical: 10 }}>
              {i > 0 && <InkLine at="top" />}
              <Text style={{ ...hs(15), color: C.ink }}>{pick(x.from, lg)} ↔ {pick(x.to, lg)}</Text>
              <Text style={{ fontSize: fs(14), color: C.accent, fontWeight: '700' }}>{pick(x.time, lg)}</Text>
            </View>
          ))}
        </Card>

        <SectionTitle>{pick(L.stations, lg)}</SectionTitle>
        {HHR_STATIONS.map((s) => {
          const on = s.id === sel;
          return (
            <InkView key={s.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 4, paddingHorizontal: 10, borderRadius: 14, backgroundColor: on ? C.accentSoft : 'transparent' }}>
              <Icon name="train" size={20} color={C.accent} />
              <Pressable onPress={() => setSel(on ? null : s.id)} {...a11y('button', { selected: on })} style={{ flex: 1, minHeight: 48, justifyContent: 'center' }}>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'baseline', columnGap: 8 }}>
                  <Text style={{ ...hs(15), color: C.ink }}>{pick(s.name, lg)}</Text>
                  {nearest?.id === s.id && <Text style={{ fontSize: fs(12.5), fontWeight: '700', color: C.accent }}>{pick(L.nearest, lg)}</Text>}
                </View>
                {(s.note || here) && <Text style={T.small}>{[s.note && pick(s.note, lg), here && distance(meters(here, s), lg)].filter(Boolean).join(' · ')}</Text>}
              </Pressable>
              <InkPressable onPress={() => goTo({ lat: s.lat, lng: s.lng, name: `${pick(L.title, lg)}: ${pick(s.name, lg)}`, local: `${L.station.ar} ${s.name.ar}` }, here)} accessibilityRole="button" accessibilityLabel={`${pick(L.route, lg)}: ${pick(s.name, lg)}`}
                style={{ minHeight: 44, paddingHorizontal: 14, borderRadius: 22, backgroundColor: C.surface, justifyContent: 'center' }}>
                <Text style={{ ...hs(14), color: C.accent }}>{pick(L.route, lg)}</Text>
              </InkPressable>
            </InkView>
          );
        })}

        <SectionTitle>{pick(L.tips, lg)}</SectionTitle>
        <View style={{ gap: 8 }}>
          {HHR_TIPS.map((x, i) => (
            <View key={i} style={{ flexDirection: 'row', gap: 10 }}>
              <Text style={{ fontSize: fs(14), color: C.accent }}>•</Text>
              <Text style={[T.body, { flex: 1 }]}>{pick(x, lg)}</Text>
            </View>
          ))}
        </View>
        <Text style={[T.small, { marginTop: 8 }]}>{pick(L.src, lg)}</Text>
      </ScrollView>
    </View>
  );
}
