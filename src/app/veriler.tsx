// Veri kaynakları ve gizlilik: her bilginin nereden geldiği, hangi bilginin telefondan çıktığı (0.30.0; yeni bir dış servis
// ya da kişisel kayıt eklenince PRIVACY de güncellenir). Kapı durumunun kartı, bildirimlerin canlı mı yoksa yalnız bu telefonda
// mı olduğunu açıkça yazar. (0.28.0'a kadar buradaki "Şimdi eşitle" kayıtlı Kur'an sayfalarını siliyordu; içerik zaten
// süresi dolunca kendiliğinden yenilenir, düğme yalnız kapı bildirimlerini tazeler.)
import { ActivityIndicator, Platform, Text, View } from 'react-native';

import { Icon, type IconName } from '@/components/Icon';
import { Btn, Card, Header, Screen, SectionTitle, T, ago } from '@/components/ui';
import { C, hs } from '@/constants/theme';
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
  privacy: { tr: 'Gizlilik', en: 'Privacy', ar: 'الخصوصية' },
  // Android'in kendi yedeği uygulamanın kayıtlarını da kapsar (plugins/withBackupRules.js)
  phoneBackup: { tr: 'Telefonunuzun Google yedeklemesi açıksa Android bu kayıtları da yedekler.', en: 'If your phone’s Google backup is on, Android backs these records up too.', ar: 'وإذا كان النسخ الاحتياطي من Google مفعّلًا في هاتفك فإن أندرويد ينسخ هذه السجلات أيضًا.' },
};

const PRIVACY: { icon: IconName; live?: boolean; text: { tr: string; en: string; ar: string } }[] = [
  { icon: 'lock', text: {
    tr: 'Üyelik, reklam ve izleme yok. Namaz kayıtlarınız, zikirleriniz ve kayıtlı yerleriniz telefonunuzda durur; uygulama bunları hiçbir yere göndermez.',
    en: 'No account, no ads, no tracking. Your prayer log, dhikr and saved places stay on your phone; the app does not send them anywhere.',
    ar: 'لا حساب ولا إعلانات ولا تتبّع. سجل صلواتك وأذكارك وأماكنك المحفوظة تبقى على هاتفك، ولا يرسلها التطبيق إلى أي جهة.',
  } },
  { icon: 'pin', text: {
    tr: 'Vakitler ve kıble telefonda hesaplanır. Harita, yakındaki yerler, adres ve yol tarifi için konumunuz harita servislerine gider (OpenFreeMap, Photon, OSRM, Transitous, telefonun adres servisi); adınız gitmez.',
    en: 'Prayer times and qibla are calculated on the phone. For the map, nearby places, addresses and directions, your location goes to map services (OpenFreeMap, Photon, OSRM, Transitous, the phone’s address service), without your name.',
    ar: 'تُحسب المواقيت والقبلة على الهاتف. أما الخريطة والأماكن القريبة والعناوين والاتجاهات فيُرسَل لها موقعك إلى خدمات الخرائط (OpenFreeMap وPhoton وOSRM وTransitous وخدمة العناوين في الهاتف) دون اسمك.',
  } },
  { icon: 'mic', text: {
    tr: 'Mikrofon yalnız canlı hutbe çevirisinde, siz başlatınca açılır. Konuşmayı telefonunuzun konuşma servisi (Android’de Google, iPhone’da Apple) yazıya çevirir; uygulama sesi ve yazıyı saklamaz.',
    en: 'The microphone opens only in live sermon translation, when you start it. Your phone’s speech service (Google on Android, Apple on iPhone) turns the speech into text; the app keeps neither the sound nor the text.',
    ar: 'لا يُفتح الميكروفون إلا في ترجمة الخطبة المباشرة وعندما تبدؤها أنت. تحوّل خدمة الكلام في هاتفك (Google على أندرويد وApple على آيفون) الكلام إلى نص، ولا يحتفظ التطبيق بالصوت ولا بالنص.',
  } },
  { icon: 'users', live: true, text: {
    tr: 'Kapı bildiriminizle birlikte yazdığınız ad, ülkeniz ve diliniz görünür. Aile konumunuzu yalnız grubunuz ve yalnız uygulama açıkken görür; geçmişi tutulmaz. Hata kayıtları adsız gönderilir.',
    en: 'Your gate report shows the name you typed, your country and language. Only your group sees your family location, and only while the app is open; no history is kept. Error reports are sent without your name.',
    ar: 'يظهر مع بلاغك عن الباب الاسم الذي كتبته وبلدك ولغتك. لا يرى موقعك العائلي إلا مجموعتك وفقط أثناء فتح التطبيق، ولا يُحفظ له سجل. وتُرسل تقارير الأعطال دون اسم.',
  } },
];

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
      <SectionTitle>{pick(L.privacy, lang)}</SectionTitle>
      {PRIVACY.filter((p) => !p.live || live).map((p) => (
        <View key={p.icon} style={{ flexDirection: 'row', gap: 12, paddingVertical: 6 }}>
          <Icon name={p.icon} color={C.accent} />
          <Text style={[T.body, { flex: 1 }]}>{pick(p.text, lang)}{p.icon === 'lock' && Platform.OS === 'android' ? ` ${pick(L.phoneBackup, lang)}` : ''}</Text>
        </View>
      ))}
      <SectionTitle>{pick(L.list, lang)}</SectionTitle>
      {SOURCES.map((s) => (
        <View key={s.id} style={{ gap: 2, paddingVertical: 6 }}>
          <Text style={{ ...hs(15), color: C.ink }}>{pick(s.title, lang)}</Text>
          <Text style={T.small}>{pick(s.meta, lang)}</Text>
        </View>
      ))}
    </Screen>
  );
}
