// İslam eserleri listesi (0.26.0): ülke ülke, size uzaklığıyla; ülkeler en yakın yapısına göre sıralı. Satıra
// dokununca yapının hikâyesi açılır. Küçük fotoğraflar Mekke ve Medine'de gömülü, diğerleri ağdan (cihazda saklanır).
import { Image } from 'expo-image';
import { router } from 'expo-router';
import { useMemo } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { Icon } from '@/components/Icon';
import { Header, Screen, T } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { LANDMARK_ASSETS } from '@/data/landmarkAssets';
import { COUNTRIES } from '@/data/landmarks';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { groupByCountry, thumbUrl } from '@/services/landmarks';
import { usePrayerPlace } from '@/services/prayerPlace';
import { uaHeaders } from '@/services/ua';

const L = {
  title: { tr: 'İslam eserleri', en: 'Islamic landmarks', ar: 'معالم إسلامية' },
  sub: { tr: 'Ana sayfada yakınınızdaki yapının fotoğrafı çıkar', en: 'The home screen shows the one nearest to you', ar: 'تعرض الصفحة الرئيسية أقربها إليك' },
  credit: { tr: 'Fotoğraflar: Wikimedia Commons (her yapının sayfasında çeken ve lisans). Bilgiler: Wikidata (CC0) ve genel kaynaklar.', en: 'Photos: Wikimedia Commons (photographer and licence on each page). Facts: Wikidata (CC0) and general sources.', ar: 'الصور: ويكيميديا كومنز (المصور والترخيص في صفحة كل معلم). المعلومات: ويكي بيانات (CC0) ومصادر عامة.' },
} satisfies Record<string, ML>;

export default function Yapilar() {
  const { lang: lg } = useI18n();
  const { loc } = usePrayerPlace(lg);
  const groups = useMemo(() => groupByCountry(loc), [loc]);
  return (
    <Screen>
      <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)} />
      {groups.map((g) => (
        <View key={g.country} style={{ gap: 6 }}>
          <Text style={[T.section, { marginTop: 6 }]}>{pick(COUNTRIES[g.country], lg)}</Text>
          {g.items.map(({ lm, km }) => (
            <Pressable key={lm.id} onPress={() => router.push({ pathname: '/yapi/[id]', params: { id: lm.id } })} accessibilityRole="button"
              style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 72, padding: 8, borderRadius: 16, backgroundColor: C.surface, opacity: pressed ? 0.8 : 1 })}>
              {/* Fotoğraf gelene dek (ya da hiç gelmezse) boş kutu yerine simge */}
              <View style={{ width: 64, height: 56, borderRadius: 10, overflow: 'hidden', backgroundColor: C.border, alignItems: 'center', justifyContent: 'center' }}>
                <Icon name="camera" size={20} color={C.muted} />
                <Image source={LANDMARK_ASSETS[`${lm.id}-d`] ?? { uri: thumbUrl(lm.day), headers: uaHeaders() }} cachePolicy="disk" contentFit="cover"
                  style={StyleSheet.absoluteFill} accessible={false} />
              </View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: fs(15.5), fontWeight: '700', color: C.ink }} numberOfLines={2}>{pick(lm.name, lg)}</Text>
                <Text style={T.muted}>{`${pick(lm.city, lg)} · ${distance(km * 1000, lg)}`}</Text>
              </View>
              <Icon name="chevron" size={16} color={C.muted} />
            </Pressable>
          ))}
        </View>
      ))}
      <Text style={[T.small, { marginTop: 8 }]}>{pick(L.credit, lg)}</Text>
    </Screen>
  );
}
