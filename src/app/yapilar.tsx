// İslam eserleri listesi (0.26.0): ülke ülke, size uzaklığıyla; ülkeler en yakın yapısına göre sıralı. Satıra
// dokununca yapının hikâyesi açılır. Küçük resim yapının kalem çizimi (gömülü, internetsiz de görünür); çizimi olmayanda ve
// ana sayfa için fotoğraf seçilmişse küçük fotoğraf (Mekke ve Medine'de gömülü, diğerleri ağdan, cihazda saklanır).
import { Image } from 'expo-image';
import { router } from 'expo-router';
import { useMemo } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Icon } from '@/components/Icon';
import { InkPressable } from '@/components/ink';
import { Header, Screen, T } from '@/components/ui';
import { C, hs, isDark } from '@/constants/theme';
import { LANDMARK_ASSETS, LANDMARK_DRAWINGS } from '@/data/landmarkAssets';
import { COUNTRIES } from '@/data/landmarks';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { groupByCountry, thumbUrl } from '@/services/landmarks';
import { usePrayerPlace } from '@/services/prayerPlace';
import { useTheme } from '@/services/ThemeContext';
import { uaHeaders } from '@/services/ua';

const L = {
  title: { tr: 'İslam eserleri', en: 'Islamic landmarks', ar: 'معالم إسلامية' },
  sub: { tr: 'Ana sayfada size yakın olan görünür', en: 'The home screen shows the one nearest to you', ar: 'تعرض الصفحة الرئيسية أقربها إليك' },
  credit: { tr: 'Çizimler ve fotoğraflar: Wikimedia Commons ve Flickr’daki serbest lisanslı fotoğraflardan (her yapının sayfasında çeken ve lisans); Edirne Selimiye’nin çizimi kendi modelimizden. Bilgiler: Wikidata (CC0) ve genel kaynaklar.', en: 'Drawings and photos: from freely licensed photos on Wikimedia Commons and Flickr (photographer and licence on each page); the drawing of Selimiye in Edirne is from our own model. Facts: Wikidata (CC0) and general sources.', ar: 'الرسوم والصور: من صور حرة الترخيص على ويكيميديا كومنز وفليكر (المصور والترخيص في صفحة كل معلم)، ورسم جامع السليمية في أدرنة من نموذجنا الخاص. المعلومات: ويكي بيانات (CC0) ومصادر عامة.' },
} satisfies Record<string, ML>;

export default function Yapilar() {
  const { lang: lg } = useI18n();
  const { loc } = usePrayerPlace(lg);
  const { prefs } = useTheme();
  const pen = (prefs.hero ?? 'pen') !== 'photo', night = isDark();
  const groups = useMemo(() => groupByCountry(loc), [loc]);
  return (
    <Screen>
      <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)} />
      {groups.map((g) => (
        <View key={g.country} style={{ gap: 6 }}>
          <Text style={[T.section, { marginTop: 6 }]}>{pick(COUNTRIES[g.country], lg)}</Text>
          {g.items.map(({ lm, km }) => (
            <InkPressable key={lm.id} onPress={() => router.push({ pathname: '/yapi/[id]', params: { id: lm.id } })} accessibilityRole="button"
              style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 72, padding: 8, borderRadius: 16, backgroundColor: C.surface, opacity: pressed ? 0.8 : 1 })}>
              {pen && LANDMARK_DRAWINGS[lm.id] ? (
                <Image source={LANDMARK_DRAWINGS[lm.id][night ? 'night' : 'day']} contentFit="cover" style={{ width: 84, height: 60 }} accessible={false} />
              ) : (
                // Fotoğraf gelene dek (ya da hiç gelmezse) boş kutu yerine simge
                <View style={{ width: pen ? 84 : 66, height: 56, borderWidth: 1.5, borderColor: C.rule, backgroundColor: C.border, alignItems: 'center', justifyContent: 'center' }}>
                  <Icon name="camera" size={20} color={C.muted} />
                  <Image source={LANDMARK_ASSETS[`${lm.id}-d`] ?? { uri: thumbUrl(lm.day), headers: uaHeaders() }} cachePolicy="disk" contentFit="cover"
                    style={StyleSheet.absoluteFill} accessible={false} />
                </View>
              )}
              <View style={{ flex: 1 }}>
                <Text style={{ ...hs(16), color: C.ink }}>{pick(lm.name, lg)}</Text>
                <Text style={T.muted}>{`${pick(lm.city, lg)} · ${distance(km * 1000, lg)}`}</Text>
              </View>
              <Icon name="chevron" size={16} color={C.muted} />
            </InkPressable>
          ))}
        </View>
      ))}
      <Text style={[T.small, { marginTop: 8 }]}>{pick(L.credit, lg)}</Text>
    </Screen>
  );
}
