// Hutbe (0.25.x, proje sahibinin isteği): resmî Cuma ve bayram hutbeleri uygulamanın içinde. Türkiye: Diyanet'in
// hutbeleri e-Devlet'te (PDF, Word, sesli; perşembe günleri yayımlanır). Telefonda uygulama içi tarayıcıda açılır,
// web'de yeni sekmede (sayfa çerçeve içinde açılmaya izin vermez). Canlı dinleyip çevirme (0.27.0): /hutbe-canli.
import { router } from 'expo-router';
import { useState, type ComponentType } from 'react';
import { ActivityIndicator, Linking, Platform, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView, useSafeAreaInsets } from 'react-native-safe-area-context';
import { WebView as RNWebView, type WebViewProps } from 'react-native-webview';

import { Icon } from '@/components/Icon';
import { Card, Header, IconBtn, T } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';

const WebView = RNWebView as unknown as ComponentType<WebViewProps>;
/** Resmî hutbe sayfası (e-Devlet, Diyanet İşleri Başkanlığı) */
const HUTBE_TR = 'https://www.turkiye.gov.tr/diyanet-isleri-cuma-ve-bayram-hutbeleri';

const L = {
  title: { tr: 'Hutbe', en: 'Sermon (khutbah)', ar: 'الخطبة' },
  sub: { tr: 'Cuma ve bayram hutbeleri', en: 'Friday and Eid sermons', ar: 'خطب الجمعة والعيد' },
  tr: { tr: 'Bu haftanın Cuma hutbesi (Türkiye)', en: 'This week\'s Friday sermon (Türkiye)', ar: 'خطبة الجمعة لهذا الأسبوع (تركيا)' },
  trSub: { tr: 'Diyanet İşleri Başkanlığı · e-Devlet: metin (PDF, Word) ve sesli hutbe. Perşembe günleri yayımlanır.', en: 'Presidency of Religious Affairs · e-Devlet: text (PDF, Word) and audio. Published on Thursdays.', ar: 'رئاسة الشؤون الدينية التركية · نص (PDF وWord) وصوت. يُنشر يوم الخميس.' },
  live: { tr: 'Hutbeyi dinle ve çevir', en: 'Listen and translate the sermon', ar: 'استمع إلى الخطبة وترجمها' },
  liveSub: { tr: 'Mikrofonla dinler, yazıya döker, telefonda çevirir: Arapça, Türkçe, İngilizce.', en: 'Listens with the microphone, transcribes and translates on the phone: Arabic, Turkish, English.', ar: 'يستمع بالميكروفون ويكتب ويترجم على الهاتف: العربية والتركية والإنجليزية.' },
  haram: { tr: 'Mescid-i Haram ve Mescid-i Nebevî', en: 'Masjid al-Haram and the Prophet\'s Mosque', ar: 'المسجد الحرام والمسجد النبوي' },
  haramSub: { tr: 'Harem\'lerde hutbe sırasında resmî tercüme hizmeti vardır: görevlilere ve mescitteki tercüme noktalarına sorun.', en: 'Official translation is offered during sermons at the two Holy Mosques: ask staff or the translation points.', ar: 'تتوفر ترجمة رسمية للخطبة في الحرمين: اسأل الموظفين أو نقاط الترجمة.' },
  back: { tr: 'Geri', en: 'Back', ar: 'رجوع' },
  open: { tr: 'Tarayıcıda aç', en: 'Open in browser', ar: 'افتح في المتصفح' },
} satisfies Record<string, ML>;

export default function HutbeScreen() {
  const { lang } = useI18n();
  const insets = useSafeAreaInsets();
  const [page, setPage] = useState<string | null>(null);
  const open = (url: string) => (Platform.OS === 'web' ? Linking.openURL(url) : setPage(url));

  if (page) {
    return (
      <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right', 'bottom']}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 12, paddingVertical: 6 }}>
          <IconBtn name="back" label={pick(L.back, lang)} size={44} onPress={() => setPage(null)} />
          <Text style={{ flex: 1, fontSize: fs(16), fontWeight: '700', color: C.ink }} numberOfLines={1}>{pick(L.tr, lang)}</Text>
          <IconBtn name="external" label={pick(L.open, lang)} size={44} onPress={() => Linking.openURL(page)} />
        </View>
        <WebView source={{ uri: page }} startInLoadingState renderLoading={() => <ActivityIndicator style={{ marginTop: 40 }} color={C.accent} />}
          setSupportMultipleWindows={false} style={{ flex: 1, backgroundColor: C.bg }} />
      </SafeAreaView>
    );
  }

  return (
    <ScrollView style={{ flex: 1, backgroundColor: C.bg }} contentContainerStyle={{ padding: 16, paddingTop: insets.top + 8, paddingBottom: insets.bottom + 32, gap: 12 }}>
      <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
      <Pressable onPress={() => open(HUTBE_TR)} accessibilityRole="button">
        <Card tint={C.accentSoft} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
          <Icon name="book" size={24} color={C.accent} />
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={T.h3}>{pick(L.tr, lang)}</Text>
            <Text style={T.small}>{pick(L.trSub, lang)}</Text>
          </View>
          <Icon name="chevron" size={18} color={C.muted} />
        </Card>
      </Pressable>
      <Card style={{ gap: 4 }}>
        <Text style={T.h3}>{pick(L.haram, lang)}</Text>
        <Text style={T.small}>{pick(L.haramSub, lang)}</Text>
      </Card>
      <Pressable onPress={() => router.push('/hutbe-canli')} accessibilityRole="button">
        <Card tint={C.accentSoft} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
          <Icon name="speaker" size={24} color={C.accent} />
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={T.h3}>{pick(L.live, lang)}</Text>
            <Text style={T.small}>{pick(L.liveSub, lang)}</Text>
          </View>
          <Icon name="chevron" size={18} color={C.muted} />
        </Card>
      </Pressable>
    </ScrollView>
  );
}
