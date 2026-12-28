// Var olmayan adres (eski ya da yanlış bağlantı): Expo Router'ın İngilizce, siyah sayfası yerine.
import { router } from 'expo-router';
import { Text } from 'react-native';

import { Btn, Header, Screen, T } from '@/components/ui';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';

const L = {
  title: { tr: 'Sayfa bulunamadı', en: 'Page not found', ar: 'الصفحة غير موجودة' },
  text: { tr: 'Bağlantı eski ya da yanlış olabilir.', en: 'The link may be old or wrong.', ar: 'قد يكون الرابط قديمًا أو غير صحيح.' },
  home: { tr: 'Ana sayfa', en: 'Home', ar: 'الصفحة الرئيسية' },
} satisfies Record<string, ML>;

export default function NotFound() {
  const { lang } = useI18n();
  return (
    <Screen>
      <Header back title={pick(L.title, lang)} />
      <Text style={T.body}>{pick(L.text, lang)}</Text>
      <Btn title={pick(L.home, lang)} icon="home" onPress={() => router.replace('/')} />
    </Screen>
  );
}
