// Yaşlı ve engelli ziyaretçiler: Mescid-i Haram'da ücretsiz tekerlekli sandalye, golf arabası ve itici ile sandalye,
// otelden alma; resmî rezervasyon platformuna ve kapı listesine bağlantı.
import { router } from 'expo-router';
import { Linking, Text, View } from 'react-native';

import { Icon } from '@/components/Icon';
import { InkView } from '@/components/ink';
import { Btn, Card, Header, Screen, T } from '@/components/ui';
import { C } from '@/constants/theme';
import { ACCESS_CARDS, ACCESS_NOTE, ACCESS_SITE } from '@/data/access';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';

const L = {
  title: { tr: 'Tekerlekli sandalye ve araba', en: 'Wheelchairs and carts', ar: 'الكراسي المتحركة والعربات' },
  sub: { tr: 'Mescid-i Haram · yaşlı ve engelli ziyaretçiler', en: 'Masjid al-Haram · elderly and disabled visitors', ar: 'المسجد الحرام · كبار السن وذوو الإعاقة' },
  book: { tr: 'Rezervasyon (resmî site)', en: 'Book (official site)', ar: 'الحجز (الموقع الرسمي)' },
  gates: { tr: 'Kapılar', en: 'Gates', ar: 'الأبواب' },
} satisfies Record<string, ML>;

export default function AccessScreen() {
  const { lang } = useI18n();
  return (
    <Screen>
      <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
      <Btn title={pick(L.book, lang)} icon="external" onPress={() => { Linking.openURL(ACCESS_SITE).catch(() => undefined); }} />
      <Btn title={pick(L.gates, lang)} icon="gate" kind="secondary" onPress={() => router.push('/kapilar')} />
      {ACCESS_CARDS.map((c) => (
        <Card key={c.title.tr} style={{ gap: 8 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
            <InkView style={{ width: 34, height: 34, borderRadius: 17, backgroundColor: C.accentSoft, alignItems: 'center', justifyContent: 'center' }}>
              <Icon name={c.icon} size={18} color={C.accent} />
            </InkView>
            <Text style={[T.h3, { flex: 1 }]} accessibilityRole="header">{pick(c.title, lang)}</Text>
          </View>
          <Text style={T.body}>{pick(c.text, lang)}</Text>
        </Card>
      ))}
      <Text style={T.muted}>{pick(ACCESS_NOTE, lang)}</Text>
    </Screen>
  );
}
