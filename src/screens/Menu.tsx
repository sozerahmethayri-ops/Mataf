// Menü: uygulamadaki bütün ekranlar tek yerde, gruplu.
import { router } from 'expo-router';
import { useState } from 'react';
import { Linking, Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Icon, type IconName } from '@/components/Icon';
import { InkLine, InkPressable, InkView } from '@/components/ink';
import { SearchBox } from '@/components/ui';
import { C, fs, hs } from '@/constants/theme';
import { RAWDAH } from '@/data/content';
import { pick, useI18n } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { fold } from '@/services/quranNav';
import { shareApp } from '@/services/shareApp';
import { resolveTabPath } from '@/services/tabs';
import { useTheme } from '@/services/ThemeContext';

const L = {
  title: { tr: 'Menü', en: 'Menu', ar: 'القائمة' },
  sos: { tr: 'Acil durum', en: 'Emergency', ar: 'الطوارئ' },
  search: { tr: 'Menüde ara', en: 'Search the menu', ar: 'ابحث في القائمة' },
  none: { tr: 'Menüde böyle bir bölüm yok. Başka bir sözcük deneyin.', en: 'Nothing in the menu matches. Try another word.', ar: 'لا يوجد قسم بهذا الاسم. جرّب كلمة أخرى.' },
};
// sos: kırmızı yazılır (Acil durum); öbürlerinin simgesi tek renk (renkli simge zeminleri şablon gibi duruyordu, 0.13.5)
type Item = { icon: IconName; title: { tr: string; en: string; ar: string }; to?: string; url?: string; sos?: boolean };
// Sade menü: her ekran bir kez, grup başına en çok sekiz satır; başka ekranlardan açılanlar (kapı bildir, Ravza 360°, okuma
// ayarları, veri kaynakları, yol tarifi, ezan bildirimleri, ana sayfa fotoğrafından açılan İslam eserleri) yalnız aramada çıkar.
const GROUPS: { title: { tr: string; en: string; ar: string }; items: Item[] }[] = [
  {
    title: { tr: 'İbadet', en: 'Worship', ar: 'العبادة' },
    items: [
      { icon: 'clock', title: { tr: 'Namaz vakitleri', en: 'Prayer times', ar: 'مواقيت الصلاة' }, to: '/vakitler' },
      { icon: 'check', title: { tr: 'Namaz takibi', en: 'Prayer tracker', ar: 'متابعة الصلاة' }, to: '/namaz-takibi' },
      { icon: 'book', title: { tr: 'Kur’an-ı Kerîm', en: 'The Quran', ar: 'القرآن الكريم' }, to: '/kuran' },
      { icon: 'bookmark', title: { tr: 'Hatim planı', en: 'Khatm plan', ar: 'خطة الختمة' }, to: '/hatim' },
      { icon: 'compass', title: { tr: 'Kıble', en: 'Qibla', ar: 'القبلة' }, to: '/kible' },
      { icon: 'beads', title: { tr: 'Zikirmatik', en: 'Dhikr counter', ar: 'المسبحة' }, to: '/zikir' },
      { icon: 'moon', title: { tr: 'Hadis ve dualar', en: 'Hadith and du‘as', ar: 'الحديث والدعاء' }, to: '/hadis-dua' },
      { icon: 'speaker', title: { tr: 'Cuma hutbesi', en: 'Friday sermon', ar: 'خطبة الجمعة' }, to: '/hutbe' },
      { icon: 'counter', title: { tr: 'Kaza takibi', en: 'Missed prayers', ar: 'قضاء الصلوات' }, to: '/kaza' },
    ],
  },
  {
    title: { tr: 'Umre ve hac', en: 'Umrah and Hajj', ar: 'العمرة والحج' },
    items: [
      { icon: 'list', title: { tr: 'Umre rehberi', en: 'Umrah guide', ar: 'دليل العمرة' }, to: '/umre' },
      { icon: 'sun', title: { tr: 'Hac rehberi', en: 'Hajj guide', ar: 'دليل الحج' }, to: '/hac' },
      { icon: 'kaaba', title: { tr: 'Tavaf', en: 'Tawaf', ar: 'الطواف' }, to: '/tavaf' },
      { icon: 'walk', title: { tr: 'Sa’y', en: 'Sa‘y', ar: 'السعي' }, to: '/say' },
      { icon: 'flag', title: { tr: 'Şeytan taşlama', en: 'Jamarat', ar: 'رمي الجمرات' }, to: '/cemerat' },
      { icon: 'map', title: { tr: 'Hac yerleri', en: 'Hajj sites', ar: 'المشاعر' }, to: '/hac-harita' },
      { icon: 'sujud', title: { tr: 'Yolculukta namaz', en: 'Prayer on the journey', ar: 'الصلاة في السفر' }, to: '/yolda-namaz' },
    ],
  },
  {
    title: { tr: 'Mekke ve Medine', en: 'Makkah and Madinah', ar: 'مكة والمدينة' },
    items: [
      { icon: 'map', title: { tr: 'Harem haritası', en: 'Haram map', ar: 'خريطة الحرم' }, to: '/harita' },
      { icon: 'gate', title: { tr: 'Kapılar', en: 'Gates', ar: 'الأبواب' }, to: '/kapilar' },
      { icon: 'search', title: { tr: 'Mescitte ara', en: 'Find in the mosque', ar: 'ابحث في المسجد' }, to: '/arama' },
      { icon: 'star', title: { tr: 'Ravza', en: 'Rawdah', ar: 'الروضة' }, to: '/ravza' },
      { icon: 'list', title: { tr: 'Mekke rehberi', en: 'Makkah guide', ar: 'دليل مكة' }, to: '/mekke-rehber' },
      { icon: 'list', title: { tr: 'Medine rehberi', en: 'Madinah guide', ar: 'دليل المدينة' }, to: '/medine-rehber' },
      { icon: 'hospital', title: { tr: 'Çevredeki yerler', en: 'Places nearby', ar: 'الأماكن القريبة' }, to: '/sehir' },
    ],
  },
  {
    title: { tr: 'Yolculuk', en: 'On the way', ar: 'في الطريق' },
    items: [
      { icon: 'pin', title: { tr: 'En yakın cami', en: 'Nearest mosque', ar: 'أقرب مسجد' }, to: '/cami' },
      { icon: 'hotel', title: { tr: 'Otelime dön', en: 'Back to hotel', ar: 'العودة إلى الفندق' }, to: '/otel' },
      { icon: 'users', title: { tr: 'Aile ve grup', en: 'Family & group', ar: 'العائلة والمجموعة' }, to: '/grup' },
      { icon: 'bus', title: { tr: 'Ulaşım', en: 'Transport', ar: 'التنقل' }, to: '/ulasim' },
      { icon: 'pin', title: { tr: 'Yerlerim (çadır, buluşma)', en: 'My places (tent, meeting point)', ar: 'أماكني (الخيمة، نقطة اللقاء)' }, to: '/yerlerim' },
      { icon: 'list', title: { tr: 'Hazırlık listesi', en: 'Packing list', ar: 'قائمة التجهيز' }, to: '/hazirlik' },
      { icon: 'text', title: { tr: 'Arapça ifadeler', en: 'Arabic phrases', ar: 'عبارات عربية' }, to: '/arapca' },
      { icon: 'settings', title: { tr: 'Ayarlar', en: 'Settings', ar: 'الإعدادات' }, to: '/ayarlar' },
    ],
  },
];

// Yalnız aramada görünenler (ek anahtar sözcüklerle)
const EXTRA: Item[] = [
  { icon: 'kaaba', title: { tr: 'Yeniden umre (Ten’îm, Hz. Âişe Mescidi)', en: 'Another umrah (Tan‘im, Aisha Mosque)', ar: 'عمرة أخرى (التنعيم، مسجد السيدة عائشة)' }, to: '/mekke-rehber?bolum=umre' },
  { icon: 'pin', title: { tr: 'Mekke’de ziyaret yerleri (Hira, Sevr, Cennetü’l-Muallâ)', en: 'Places to visit in Makkah (Hira, Thawr, al-Mu‘alla)', ar: 'أماكن الزيارة في مكة (حراء، ثور، المعلاة)' }, to: '/mekke-rehber' },
  { icon: 'pin', title: { tr: 'Medine’de ziyaret yerleri (Kuba, Uhud, Yedi Mescitler)', en: 'Places to visit in Madinah (Quba, Uhud, Seven Mosques)', ar: 'أماكن الزيارة في المدينة (قباء، أحد، المساجد السبعة)' }, to: '/medine-rehber' },
  { icon: 'sujud', title: { tr: 'Cenaze namazı', en: 'Funeral prayer (janazah)', ar: 'صلاة الجنازة' }, to: '/yolda-namaz?bolum=cenaze' },
  { icon: 'sujud', title: { tr: 'Seferîlik (kaç rekât kılınır)', en: 'Shortening prayers (qasr)', ar: 'قصر الصلاة' }, to: '/yolda-namaz' },
  { icon: 'clock', title: { tr: 'Kerahat vakitleri', en: 'Disliked times for prayer', ar: 'أوقات الكراهة' }, to: '/yolda-namaz?bolum=kerahat' },
  { icon: 'moon', title: { tr: 'Ramazan imsakiyesi (iftar ve sahur saatleri)', en: 'Ramadan timetable (iftar and suhoor times)', ar: 'إمساكية رمضان (الإفطار والسحور)' }, to: '/imsakiye?ramazan=1' },
  { icon: 'list', title: { tr: '30 günlük vakit çizelgesi', en: '30-day prayer timetable', ar: 'جدول المواقيت لثلاثين يومًا' }, to: '/imsakiye' },
  { icon: 'pin', title: { tr: 'Vakit yeri (şehir ve ilçe seçimi)', en: 'Place for prayer times (choose a city)', ar: 'مكان المواقيت (اختيار المدينة)' }, to: '/vakit-yeri' },
  { icon: 'bell', title: { tr: 'Ezan bildirimleri', en: 'Adhan notifications', ar: 'إشعارات الأذان' }, to: '/bildirimler' },
  { icon: 'alert', title: { tr: 'Kapı bildir', en: 'Report a gate', ar: 'الإبلاغ عن باب' }, to: '/bildir' },
  { icon: 'tour', title: { tr: 'Ravza 360°', en: 'Rawdah 360°', ar: 'الروضة 360°' }, url: RAWDAH.tourUrl },
  { icon: 'text', title: { tr: 'Kur’an okuma ayarları', en: 'Quran reading settings', ar: 'إعدادات القراءة' }, to: '/kuran-ayarlar' },
  { icon: 'text', title: { tr: 'Tecvid kuralları (renkli Kur’an)', en: 'Tajweed rules (coloured Quran)', ar: 'أحكام التجويد (المصحف الملوّن)' }, to: '/tecvid' },
  { icon: 'layers', title: { tr: 'İnternetsiz paket (çevrimdışı)', en: 'Offline pack (no internet)', ar: 'الحزمة دون اتصال' }, to: '/cevrimdisi' },
  { icon: 'data', title: { tr: 'Veri kaynakları ve gizlilik', en: 'Data sources and privacy', ar: 'مصادر البيانات والخصوصية' }, to: '/veriler' },
  { icon: 'globe', title: { tr: 'İslam eserleri (çizim ve fotoğraflar)', en: 'Islamic landmarks (drawings and photos)', ar: 'معالم إسلامية (رسوم وصور)' }, to: '/yapilar' },
  { icon: 'nav', title: { tr: 'Yol tarifi (mescit içi)', en: 'Directions (in the mosque)', ar: 'الاتجاهات (داخل المسجد)' }, to: '/navigasyon' },
  { icon: 'train', title: { tr: 'Haremeyn treni (Mekke–Cidde–Medine)', en: 'Haramain train (Makkah–Jeddah–Madinah)', ar: 'قطار الحرمين (مكة – جدة – المدينة)' }, to: '/tren' },
  { icon: 'wheel', title: { tr: 'Tekerlekli sandalye, golf arabası (yaşlı ve engelli)', en: 'Wheelchairs and golf carts (elderly, disabled)', ar: 'الكراسي المتحركة وعربات الغولف (كبار السن وذوو الإعاقة)' }, to: '/erisim' },
  { icon: 'share', title: { tr: 'Uygulamayı paylaş (arkadaşlarına gönder)', en: 'Share the app (send to friends)', ar: 'شارك التطبيق (أرسله إلى أصدقائك)' }, to: 'share:app' },
  { icon: 'sos', title: { tr: 'Acil durum', en: 'Emergency', ar: 'الطوارئ' }, to: '/acil', sos: true },
  { icon: 'palette', title: { tr: 'Tema, renk, yazı boyutu', en: 'Theme, colours, text size', ar: 'المظهر والألوان وحجم الخط' }, to: '/ayarlar' },
];
const ALL: Item[] = [...GROUPS.flatMap((g) => g.items), ...EXTRA];

export default function Menu() {
  const { prefs: theme } = useTheme();
  const { t, lang: lg } = useI18n();
  const insets = useSafeAreaInsets();
  const [q, setQ] = useState('');
  const fq = fold(q.trim());
  const found = fq ? ALL.filter((it) => [it.title.tr, it.title.en, it.title.ar].some((x) => fold(x).includes(fq))) : null;
  // Harita, Kur'an ve Ulaşım alt sekmedeyse o sekmeye, değilse kendi ekranına (0.25.0: sekmeler değiştirilebilir)
  const open = (it: Item) => (it.url ? Linking.openURL(it.url) : it.to === 'share:app' ? shareApp(t, lg) : router.push(resolveTabPath(it.to ?? '/', theme.tabs) as never));
  return (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingTop: insets.top + 12, paddingHorizontal: 16, paddingBottom: 28, gap: 18 }} keyboardShouldPersistTaps="handled">
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <Text style={{ ...hs(25), flexGrow: 1, color: C.ink }} accessibilityRole="header">{pick(L.title, lg)}</Text>
        <InkPressable onPress={() => router.push('/acil')} accessibilityRole="button"
          style={({ pressed }) => ({ flexShrink: 1, flexDirection: 'row', alignItems: 'center', gap: 6, minHeight: 44, paddingHorizontal: 16, borderRadius: 22, backgroundColor: C.alarm, opacity: pressed ? 0.85 : 1 })}>
          <Icon name="sos" size={16} color={C.onAlarm} />
          <Text style={{ ...hs(15), flexShrink: 1, color: C.onAlarm }}>{pick(L.sos, lg)}</Text>
        </InkPressable>
      </View>
      <SearchBox value={q} onChange={setQ} placeholder={pick(L.search, lg)} />
      {found ? (
        found.length === 0
          ? <Text style={{ fontSize: fs(14), color: C.muted, paddingVertical: 8 }}>{pick(L.none, lg)}</Text>
          : <InkView style={listBox()}>{found.map((it, i) => <Row key={it.title.tr} it={it} lg={lg} first={i === 0} onPress={() => open(it)} />)}</InkView>
      ) : GROUPS.map((g) => (
        <View key={g.title.tr} style={{ gap: 8 }}>
          <Text style={{ ...hs(15.5), color: C.accent }} accessibilityRole="header">{pick(g.title, lg)}</Text>
          <InkView style={listBox()}>{g.items.map((it, i) => <Row key={it.title.tr} it={it} lg={lg} first={i === 0} onPress={() => open(it)} />)}</InkView>
        </View>
      ))}
    </ScrollView>
  );
}

// Grup kutusu: Vakitler listesiyle aynı kalem çerçevesi (renk çizim anında okunur; tema değişebilir)
const listBox = () => ({ borderWidth: 1, borderColor: C.border, borderRadius: 18, paddingHorizontal: 14 });

/** Menü satırı: simge, ad, ok; dokunma alanı 52 px. */
function Row({ it, lg, first, onPress }: { it: Item; lg: Lang; first: boolean; onPress: () => void }) {
  return (
    <Pressable accessibilityRole="button" onPress={onPress}
      style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 14, minHeight: 52, paddingVertical: 6, opacity: pressed ? 0.7 : 1 })}>
      {!first && <InkLine at="top" />}
      <Icon name={it.icon} size={20} color={it.sos ? C.closed : C.accent} />
      <Text style={{ ...hs(15.5), flex: 1, color: it.sos ? C.closed : C.ink }}>{pick(it.title, lg)}</Text>
      <Icon name="chevron" size={16} color={C.muted} />
    </Pressable>
  );
}
