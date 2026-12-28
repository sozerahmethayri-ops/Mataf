// Medine rehberi: Mescid-i Nebevî'de ve şehirde ziyaret edilen yerler. Her satır uygulamanın içinde açılır (kapı ekranı,
// yapının hikâyesi ya da yol tarifi); 0.28.0'a kadar şehirdeki yerler tarayıcıda harita sitesine gidiyordu.
import { router } from 'expo-router';
import { Text, View } from 'react-native';

import { Icon, type IconName } from '@/components/Icon';
import { Header, ListRow, Screen, SectionTitle, T } from '@/components/ui';
import { C } from '@/constants/theme';
import { DESTINATIONS, toLatLng, type ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { goTo, type Goal } from '@/services/directions';
import { useCoarseLocation } from '@/services/location';

const L = {
  sub: { tr: 'Mescid-i Nebevî ve çevresi', en: 'The Prophet’s Mosque and around', ar: 'المسجد النبوي وما حوله' },
  mosque: { tr: 'Mescid-i Nebevî’de', en: 'In the Prophet’s Mosque', ar: 'في المسجد النبوي' },
  city: { tr: 'Medine’de ziyaret', en: 'Visits in Madinah', ar: 'زيارات في المدينة' },
  note: {
    tr: 'Dinî bilgiler henüz bir ilahiyatçı kontrolünden geçmedi. Ziyaret saatleri ve kurallar değişebilir; sahadaki görevlileri dinleyin.',
    en: 'The religious information has not yet been reviewed by a scholar. Visiting hours and rules can change; follow the staff on site.',
    ar: 'المعلومات الدينية لم يراجعها عالم بعد. وقد تتغير أوقات الزيارة وقواعدها؛ فاتبع تعليمات الموظفين في الموقع.',
  },
} satisfies Record<string, ML>;

const BAQI = toLatLng('madinah', DESTINATIONS.find((d) => d.id === 'baqi')!.pos);
/** Uhud şehitliğinin yanındaki Seyyidü'ş-Şühedâ Camii (Vikipedi: 24°30′12,66″K 39°36′45,78″D) */
const UHUD = { lat: 24.503517, lng: 39.612717 };

type Item = { title: ML; sub: ML; icon: IconName; gate?: string; to?: '/ravza'; landmark?: string; at?: { lat: number; lng: number } };
const MOSQUE: Item[] = [
  { icon: 'star', to: '/ravza', title: { tr: 'Ravza-i Mutahhara', en: 'The Noble Rawdah', ar: 'الروضة الشريفة' }, sub: { tr: 'Minber ile Hücre-i Saadet arası, yeşil halı', en: 'Between the minbar and the Sacred Chamber, green carpet', ar: 'بين المنبر والحجرة الشريفة، السجاد الأخضر' } },
  { icon: 'gate', gate: 'md-1', title: { tr: 'Bab-üs Selam · Kapı 1', en: 'Bab al-Salam · Gate 1', ar: 'باب السلام · باب 1' }, sub: { tr: 'Batı cephesi; selam ziyaretinin geleneksel başlangıcı', en: 'West side; the traditional start of the greeting visit', ar: 'الجهة الغربية؛ البداية المعتادة لزيارة السلام' } },
  { icon: 'gate', gate: 'md-41', title: { tr: 'Bab el-Bakî · Kapı 41', en: 'Bab al-Baqi · Gate 41', ar: 'باب البقيع · باب 41' }, sub: { tr: 'Hücre-i Saadet’e en yakın kapı', en: 'The gate nearest the Sacred Chamber', ar: 'أقرب باب إلى الحجرة الشريفة' } },
  { icon: 'gate', gate: 'md-21', title: { tr: 'Kral Fahd Kapısı · 21', en: 'King Fahd Gate · 21', ar: 'باب الملك فهد · 21' }, sub: { tr: 'Kuzeydeki ana giriş', en: 'Main entrance in the north', ar: 'المدخل الرئيسي في الشمال' } },
];
const FACTS: Item[] = [
  { icon: 'grid', title: { tr: 'Hücre-i Saadet ve Yeşil Kubbe', en: 'The Sacred Chamber and the Green Dome', ar: 'الحجرة الشريفة والقبة الخضراء' }, sub: { tr: 'Kubbe 1837’de yeşile boyandı', en: 'The dome was painted green in 1837', ar: 'طُليت القبة باللون الأخضر عام 1837م' } },
  { icon: 'sun', title: { tr: 'Avlu şemsiyeleri', en: 'Courtyard umbrellas', ar: 'مظلات الساحات' }, sub: { tr: '250 şemsiye, 143.000 m² gölge', en: '250 umbrellas, 143,000 m² of shade', ar: '250 مظلة، 143,000 م² من الظل' } },
];
const CITY: Item[] = [
  { icon: 'pin', at: { lat: BAQI.latitude, lng: BAQI.longitude }, title: { tr: 'Cennetü’l-Bakî', en: 'Jannat al-Baqi', ar: 'بقيع الغرقد' }, sub: { tr: 'Mescidin hemen doğusu', en: 'Just east of the mosque', ar: 'شرق المسجد مباشرةً' } },
  { icon: 'globe', landmark: 'kuba', title: { tr: 'Kuba Mescidi', en: 'Quba Mosque', ar: 'مسجد قباء' }, sub: { tr: 'İslam’da inşa edilen ilk mescit', en: 'The first mosque built in Islam', ar: 'أول مسجد بُني في الإسلام' } },
  { icon: 'globe', landmark: 'kibleteyn', title: { tr: 'Mescid-i Kıbleteyn', en: 'Masjid al-Qiblatayn', ar: 'مسجد القبلتين' }, sub: { tr: 'Kıblenin Kâbe’ye çevrildiği mescit', en: 'Where the qibla was turned to the Kaaba', ar: 'حيث حُوِّلت القبلة إلى الكعبة' } },
  { icon: 'pin', at: UHUD, title: { tr: 'Uhud ve şehitlik', en: 'Uhud and the martyrs', ar: 'أحد ومقبرة الشهداء' }, sub: { tr: 'Hz. Hamza ve Uhud şehitleri', en: 'Hamza and the martyrs of Uhud', ar: 'حمزة وشهداء أحد رضي الله عنهم' } },
];

export default function MadinahGuide() {
  const { t, lang } = useI18n();
  const { fix } = useCoarseLocation(false);
  const open = (x: Item) => {
    if (x.gate) router.push({ pathname: '/kapi/[id]', params: { id: x.gate } });
    else if (x.landmark) router.push({ pathname: '/yapi/[id]', params: { id: x.landmark } });
    else if (x.at) goTo({ ...x.at, name: pick(x.title, lang), local: x.title.ar } satisfies Goal, fix);
    else if (x.to) router.push(x.to);
  };
  const row = (x: Item, still?: boolean) => (
    <ListRow key={x.title.tr} title={pick(x.title, lang)} subtitle={pick(x.sub, lang)} onPress={still ? undefined : () => open(x)}
      left={<View style={{ width: 40, height: 40, borderRadius: 12, backgroundColor: C.accentTint, alignItems: 'center', justifyContent: 'center' }}><Icon name={x.icon} size={18} color={C.accent} /></View>}
      right={still ? undefined : <Icon name={x.at ? 'nav' : 'chevron'} size={16} color={C.muted} />} />
  );
  return (
    <Screen>
      <Header back title={t('guide.title')} subtitle={pick(L.sub, lang)} />
      <SectionTitle>{pick(L.mosque, lang)}</SectionTitle>
      {MOSQUE.map((x) => row(x))}
      {FACTS.map((x) => row(x, true))}
      <SectionTitle>{pick(L.city, lang)}</SectionTitle>
      {CITY.map((x) => row(x))}
      <Text style={T.small}>{pick(L.note, lang)}</Text>
    </Screen>
  );
}
