// Veri kaynakları: her bilginin nereden geldiği. Kapı durumunun kartı, bildirimlerin canlı mı yoksa yalnız bu telefonda
// mı olduğunu açıkça yazar. (0.28.0'a kadar buradaki "Şimdi eşitle" kayıtlı Kur'an sayfalarını siliyordu; içerik zaten
// süresi dolunca kendiliğinden yenilenir, düğme yalnız kapı bildirimlerini tazeler.)
import { ActivityIndicator, Text, View } from 'react-native';

import { Btn, Card, Header, Screen, SectionTitle, T, ago } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { SOURCES } from '@/data/content';
import { pick, useI18n } from '@/i18n';
import { useReports } from '@/services/ReportsContext';

const L = {
  reports: { tr: 'Kapı durumları', en: 'Gate status', ar: 'حالة الأبواب' },
  live: { tr: 'Ziyaretçi bildirimleri canlı geliyor.', en: 'Visitor reports arrive live.', ar: 'تصل بلاغات الزوار مباشرةً.' },
  local: {
    tr: 'Canlı bağlantı henüz yok: yalnız kendi bildirimleriniz görünür ve bu telefonda kalır.',
    en: 'No live connection yet: you see only your own reports, and they stay on this phone.',
    ar: 'لا اتصال مباشر بعد: تظهر بلاغاتك أنت فقط وتبقى على هذا الهاتف.',
  },
  failed: { tr: 'Bildirimlere ulaşılamadı. İnterneti kontrol edin.', en: 'Could not load the reports. Check your connection.', ar: 'تعذّر تحميل البلاغات. تحقق من الاتصال بالإنترنت.' },
  official: {
    tr: 'Resmî kapı duyuruları (Genel Kurum’un akıllı haritası) henüz bağlı değil; veri izni bekleniyor.',
    en: 'Official gate announcements (the Authority’s smart map) are not connected yet; data permission is pending.',
    ar: 'إعلانات الأبواب الرسمية (الخريطة الذكية للهيئة العامة) غير مرتبطة بعد؛ في انتظار الإذن باستخدام البيانات.',
  },
  rules: {
    tr: 'Kural: resmî bilgi ziyaretçi bildirimlerinden önce gelir. Bir bildirim 3 farklı kişi onaylayınca görünür, 2 saat içinde yeniden onaylanmazsa kalkar.',
    en: 'Rule: official information comes before visitor reports. A report appears once 3 different people confirm it and is removed after 2 hours without a new confirmation.',
    ar: 'القاعدة: المعلومة الرسمية مقدَّمة على بلاغات الزوار. يظهر البلاغ بعد تأكيد 3 أشخاص مختلفين، ويُحذف إن لم يُؤكَّد مجددًا خلال ساعتين.',
  },
  rulesLocal: { tr: 'Bildiriminiz 2 saat sonra kendiliğinden kalkar.', en: 'Your report is removed by itself after 2 hours.', ar: 'يُحذف بلاغك تلقائيًا بعد ساعتين.' },
  list: { tr: 'Kaynaklar', en: 'Sources', ar: 'المصادر' },
};

export default function DataSources() {
  const { t, lang } = useI18n();
  const { backend, refresh, loading, lastSync, error } = useReports();
  const live = backend === 'supabase';
  return (
    <Screen>
      <Header back title={t('data.title')} subtitle={t('data.sub')} />
      <Card tint={live && !error ? C.openTint : C.surface}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
          <Text style={[T.h2, { flex: 1 }]}>{pick(L.reports, lang)}</Text>
          {live && loading ? <ActivityIndicator color={C.accent} /> : null}
        </View>
        <Text style={T.body}>{pick(live ? (error ? L.failed : L.live) : L.local, lang)}</Text>
        {live && lastSync ? <Text style={T.small}>{t('data.last', { t: ago(lastSync, t, lang) })}</Text> : null}
        <Text style={T.small}>{pick(live ? L.rules : L.rulesLocal, lang)}</Text>
        <Text style={T.small}>{pick(L.official, lang)}</Text>
        {live && <Btn title={t('data.sync')} icon="refresh" kind="secondary" onPress={() => { refresh(); }} disabled={loading} />}
      </Card>
      <SectionTitle>{pick(L.list, lang)}</SectionTitle>
      {SOURCES.map((s) => (
        <View key={s.id} style={{ gap: 2, paddingVertical: 6 }}>
          <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{pick(s.title, lang)}</Text>
          <Text style={T.small}>{pick(s.meta, lang)}</Text>
        </View>
      ))}
    </Screen>
  );
}
