// Hutbe (0.25.x, proje sahibinin isteği): resmî Cuma ve bayram hutbeleri uygulamanın içinde. Türkiye: Diyanet'in
// hutbeleri e-Devlet'te (PDF, Word, sesli; perşembe günleri yayımlanır). Telefonda uygulama içi tarayıcıda açılır,
// web'de yeni sekmede (sayfa çerçeve içinde açılmaya izin vermez). Canlı dinleyip çevirme (0.27.0): /hutbe-canli.
import { router } from 'expo-router';
import { useEffect, useRef, useState, type ComponentType, type Ref } from 'react';
import { ActivityIndicator, BackHandler, Linking, Platform, Pressable, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { WebView as RNWebView, type WebViewProps } from 'react-native-webview';

import { Icon, type IconName } from '@/components/Icon';
import { Btn, Card, Header, IconBtn, Screen, T } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';

type WebRef = { goBack: () => void };
const WebView = RNWebView as unknown as ComponentType<WebViewProps & { ref?: Ref<WebRef> }>;
/** Resmî hutbe sayfası (e-Devlet, Diyanet İşleri Başkanlığı) */
const HUTBE_TR = 'https://www.turkiye.gov.tr/diyanet-isleri-cuma-ve-bayram-hutbeleri';

const L = {
  title: { tr: 'Hutbe', en: 'Sermon (khutbah)', ar: 'الخطبة' },
  sub: { tr: 'Cuma ve bayram hutbeleri', en: 'Friday and Eid sermons', ar: 'خطب الجمعة والعيد' },
  tr: { tr: 'Bu haftanın Cuma hutbesi (Türkiye)', en: 'This week’s Friday sermon (Türkiye)', ar: 'خطبة الجمعة لهذا الأسبوع (تركيا)' },
  trSub: { tr: 'Diyanet İşleri Başkanlığı, e-Devlet: metin (PDF, Word) ve sesli hutbe. Perşembe günleri yayımlanır.', en: 'Diyanet (Türkiye), on the e-Devlet portal: text (PDF, Word) and audio. Published on Thursdays.', ar: 'رئاسة الشؤون الدينية التركية، بوابة الحكومة الإلكترونية: نص (PDF وWord) وصوت. تُنشر يوم الخميس.' },
  live: { tr: 'Hutbeyi dinle ve çevir', en: 'Listen to and translate the sermon', ar: 'استمع إلى الخطبة وترجمها' },
  liveSub: { tr: 'Mikrofonla dinler, yazıya döker, telefonda çevirir: Arapça, Türkçe, İngilizce.', en: 'Listens with the microphone, transcribes and translates on the phone: Arabic, Turkish, English.', ar: 'يستمع بالميكروفون ويكتب ويترجم على الهاتف: العربية والتركية والإنجليزية.' },
  haram: { tr: 'Mescid-i Haram ve Mescid-i Nebevî', en: 'Masjid al-Haram and Masjid an-Nabawi', ar: 'المسجد الحرام والمسجد النبوي' },
  haramSub: { tr: 'İki mescitte hutbe sırasında resmî tercüme hizmeti vardır: görevlilere ve tercüme noktalarına sorun.', en: 'Official translation is offered during sermons at both mosques: ask the staff or at the translation points.', ar: 'تتوفر ترجمة رسمية للخطبة في الحرمين: اسأل الموظفين أو نقاط الترجمة.' },
  open: { tr: 'Tarayıcıda aç', en: 'Open in browser', ar: 'افتح في المتصفح' },
  fail: { tr: 'Sayfa açılmadı. İnternet bağlantınızı denetleyip yeniden deneyin.', en: 'The page did not open. Check your internet connection and try again.', ar: 'لم تُفتح الصفحة. تحقق من اتصالك بالإنترنت وأعد المحاولة.' },
} satisfies Record<string, ML>;

const browse = (url: string) => { Linking.openURL(url).catch(() => undefined); };

export default function HutbeScreen() {
  const { t, lang } = useI18n();
  const [page, setPage] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  const web = useRef<WebRef>(null);
  const deep = useRef(false);

  // Telefonun geri tuşu önce sayfanın içinde geri gider, sonra sayfayı kapatır (önceden ekrandan çıkıyordu)
  useEffect(() => {
    if (!page) return;
    const sub = BackHandler.addEventListener('hardwareBackPress', () => {
      if (deep.current) web.current?.goBack();
      else setPage(null);
      return true;
    });
    return () => sub.remove();
  }, [page]);

  if (page) {
    return (
      <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right', 'bottom']}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 12, paddingVertical: 6 }}>
          <IconBtn name="back" label={t('common.back')} onPress={() => setPage(null)} />
          <Text style={{ flex: 1, fontSize: fs(16), fontWeight: '700', color: C.ink }} numberOfLines={1}>{pick(L.title, lang)}</Text>
          <IconBtn name="external" label={pick(L.open, lang)} onPress={() => browse(page)} />
        </View>
        <WebView key={tries} ref={web} source={{ uri: page }} startInLoadingState setSupportMultipleWindows={false} style={{ flex: 1, backgroundColor: C.bg }}
          onNavigationStateChange={(s) => { deep.current = s.canGoBack; }}
          renderLoading={() => <ActivityIndicator style={{ marginTop: 40 }} color={C.accent} />}
          renderError={() => (
            <View style={{ position: 'absolute', top: 0, bottom: 0, start: 0, end: 0, backgroundColor: C.bg, padding: 24, gap: 14 }}>
              <Text style={T.body}>{pick(L.fail, lang)}</Text>
              <Btn title={t('common.retry')} icon="refresh" onPress={() => { deep.current = false; setTries((n) => n + 1); }} />
            </View>
          )} />
      </SafeAreaView>
    );
  }

  return (
    <Screen>
      <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
      <Door icon="mic" title={pick(L.live, lang)} sub={pick(L.liveSub, lang)} onPress={() => router.push('/hutbe-canli')} />
      <Door icon="book" title={pick(L.tr, lang)} sub={pick(L.trSub, lang)} onPress={() => (Platform.OS === 'web' ? browse(HUTBE_TR) : setPage(HUTBE_TR))} />
      <Card style={{ gap: 4 }}>
        <Text style={T.h3}>{pick(L.haram, lang)}</Text>
        <Text style={T.muted}>{pick(L.haramSub, lang)}</Text>
      </Card>
    </Screen>
  );
}

function Door({ icon, title, sub, onPress }: { icon: IconName; title: string; sub: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" style={({ pressed }) => ({ opacity: pressed ? 0.8 : 1 })}>
      <Card tint={C.accentSoft} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
        <Icon name={icon} size={24} color={C.accent} />
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={T.h3}>{title}</Text>
          <Text style={T.muted}>{sub}</Text>
        </View>
        <Icon name="chevron" size={18} color={C.muted} />
      </Card>
    </Pressable>
  );
}
