// Uygulama genelinde hata ekranı (Expo Router ErrorBoundary): beyaz/kırmızı çökme yerine sade bir sayfa.
// Sağlayıcıların dışında çizilir (dil bağlamı yok): kayıtlı dili kendisi okur, yalnız düz React Native bileşenleri kullanır.
import AsyncStorage from '@react-native-async-storage/async-storage';
import { router, type ErrorBoundaryProps } from 'expo-router';
import { useEffect, useState } from 'react';
import { Platform, ScrollView, Share, Text, View } from 'react-native';

import { InkPressable, PaperView } from './ink';
import { C, fs, hs } from '@/constants/theme';
import type { Lang } from '@/i18n/strings';
import { appVersion, errorReport, logError } from '@/services/errorLog';

const L: Record<Lang, { title: string; text: string; retry: string; home: string; share: string; copied: string }> = {
  tr: { title: 'Bir şeyler ters gitti', text: 'Bu ekran açılırken bir hata oldu. Tekrar deneyebilir ya da ana sayfaya dönebilirsiniz. Hatayı bize gönderirseniz düzeltiriz.', retry: 'Tekrar dene', home: 'Ana sayfa', share: 'Hatayı paylaş', copied: 'Hata metni kopyalandı' },
  en: { title: 'Something went wrong', text: 'An error occurred while opening this screen. You can try again or go back to the home screen. Send us the error and we will fix it.', retry: 'Try again', home: 'Home', share: 'Share the error', copied: 'Error text copied' },
  ar: { title: 'حدث خطأ ما', text: 'حدث خطأ أثناء فتح هذه الشاشة. يمكنك المحاولة مرة أخرى أو العودة إلى الصفحة الرئيسية. أرسل إلينا الخطأ لنصلحه.', retry: 'أعد المحاولة', home: 'الرئيسية', share: 'مشاركة الخطأ', copied: 'نُسخ نص الخطأ' },
};

export function ErrorScreen({ error, retry }: ErrorBoundaryProps) {
  const [lang, setLang] = useState<Lang>('tr');
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    logError(error, 'ekran').catch(() => undefined);
    AsyncStorage.getItem('mataf.lang').then((v) => { if (v === 'tr' || v === 'en' || v === 'ar') setLang(v); }).catch(() => undefined);
  }, [error]);
  const l = L[lang];
  const share = async () => {
    const message = await errorReport({ at: new Date().toISOString(), msg: `${error.name}: ${error.message}`, stack: error.stack, v: appVersion(), p: Platform.OS });
    if (Platform.OS === 'web' && !navigator.share) {
      await navigator.clipboard.writeText(message);
      setCopied(true);
    } else await Share.share({ message });
  };
  const btn = (label: string, onPress: () => void, primary = false) => (
    <InkPressable onPress={onPress} accessibilityRole="button"
      style={({ pressed }) => ({ minHeight: 48, borderRadius: 24, paddingHorizontal: 16, alignItems: 'center', justifyContent: 'center', backgroundColor: primary ? C.accent : C.surface, opacity: pressed ? 0.85 : 1 })}>
      <Text style={{ ...hs(15), color: primary ? C.onAccent : C.ink }}>{label}</Text>
    </InkPressable>
  );
  return (
    <PaperView>
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ flexGrow: 1, justifyContent: 'center', padding: 28, gap: 14 }}>
      <View style={{ gap: 8 }}>
        <Text style={{ ...hs(24), color: C.ink }} accessibilityRole="header">{l.title}</Text>
        <Text style={{ fontSize: fs(15), color: C.ink2, lineHeight: fs(22) }}>{l.text}</Text>
      </View>
      <Text style={{ fontSize: 12, color: C.muted, fontFamily: 'monospace', writingDirection: 'ltr' }} numberOfLines={3}>{error.message}</Text>
      {btn(l.retry, () => { retry(); }, true)}
      {btn(l.home, () => { try { router.replace('/'); } catch { retry(); } })}
      {btn(copied ? l.copied : l.share, () => { share().catch(() => undefined); })}
    </ScrollView>
    </PaperView>
  );
}
