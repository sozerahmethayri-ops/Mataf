// Ana sayfa: günün duası ya da günün hadisi. Kart bir gün önce ne gösterdiyse onu sürdürür; alttaki bağlantıyla ötekine
// geçilir. Dua, kaynaklı kütüphaneden (src/data/duas.ts) her gün sıradaki kısa dua; hadis, kırk kısa hadisten (src/data/hadiths.ts).
// Uzun dualar (Arapça metni 200 harften uzun) ana sayfaya alınmaz, Dualar ekranında durur.
import { router } from 'expo-router';
import { Pressable, Text, View } from 'react-native';

import { C, fs, fsAr, hs } from '@/constants/theme';
import { allTextDuas } from '@/data/duas';
import { refText } from '@/data/refs';
import { pick, useI18n } from '@/i18n';
import { reading } from '@/i18n/reading';
import { dailyIndex } from '@/services/daily';
import { dailyHadith } from '@/services/hadith';
import { shareText } from '@/services/share';
import { usePersisted } from '@/services/usePersisted';
import { InkView } from './ink';
import { IconBtn, T } from './ui';

type Lang = 'tr' | 'en' | 'ar';
const L = {
  dua: { tr: 'Günün duası', en: 'Du‘a of the day', ar: 'دعاء اليوم' },
  hadith: { tr: 'Günün hadisi', en: 'Hadith of the day', ar: 'حديث اليوم' },
  moreDua: { tr: 'Bu bölümün duaları', en: 'More from this section', ar: 'المزيد من هذا القسم' },
  moreHadith: { tr: 'Hadis ve dualar', en: 'Hadith and du‘as', ar: 'الحديث والأدعية' },
  shareDua: { tr: 'Duayı paylaş', en: 'Share the du‘a', ar: 'مشاركة الدعاء' },
  shareHadith: { tr: 'Hadisi paylaş', en: 'Share the hadith', ar: 'مشاركة الحديث' },
};
const SHORT = allTextDuas().filter((x) => x.d.ar.length <= 200);

export function DailyCard({ now, lg }: { now: Date; lg: Lang }) {
  const { t } = useI18n();
  const [{ show }, setPrefs] = usePersisted('home:daily', { show: 'dua' as 'dua' | 'hadith' });
  const hadith = show === 'hadith';
  const h = dailyHadith(now);
  const { d, cat } = SHORT[dailyIndex(now, SHORT.length)];
  // Arapça arayüzde anlam alanı boş olabilir: metnin kendisi yeterli
  const mean = hadith ? (lg === 'ar' ? '' : h[lg]) : pick(d.mean, lg);
  const when = !hadith && d.when ? pick(d.when, lg) : '';
  const latin = hadith ? '' : reading(d.tr, lg);
  const ar = hadith ? h.ar : d.ar;
  const source = refText(hadith ? h.ref : d.ref, lg);
  const share = () => shareText(t, [ar, latin, mean, `(${source})`].filter(Boolean).join('\n\n'));
  const link = (label: string, onPress: () => void) => (
    <Pressable onPress={onPress} accessibilityRole="button" hitSlop={4} style={({ pressed }) => ({ minHeight: 44, justifyContent: 'center', opacity: pressed ? 0.7 : 1 })}>
      <Text style={{ ...hs(14), color: C.accent }}>{label} ›</Text>
    </Pressable>
  );
  return (
    <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, padding: 14, paddingBottom: 6, gap: 8 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <View style={{ flex: 1, gap: 1 }}>
          <Text style={{ ...hs(15.5), color: C.ink }} accessibilityRole="header">{pick(hadith ? L.hadith : L.dua, lg)}</Text>
          {when ? <Text style={{ fontSize: fs(12.5), fontWeight: '600', color: C.accent }}>{when}</Text> : null}
        </View>
        <IconBtn name="share" label={pick(hadith ? L.shareHadith : L.shareDua, lg)} onPress={share} />
      </View>
      <Text style={[T.arabic, { fontSize: fsAr(22), lineHeight: fsAr(38) }]}>{ar}</Text>
      {!!latin && <Text style={{ fontSize: fs(13.5), fontStyle: 'italic', color: C.ink2, lineHeight: fs(19) }}>{latin}</Text>}
      {mean ? <Text style={T.body}>{mean}</Text> : null}
      <Text style={T.small}>{source}</Text>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', columnGap: 16, flexWrap: 'wrap' }}>
        {link(pick(hadith ? L.dua : L.hadith, lg), () => setPrefs({ show: hadith ? 'dua' : 'hadith' }))}
        {hadith ? link(pick(L.moreHadith, lg), () => router.push('/hadis-dua')) : link(pick(L.moreDua, lg), () => router.push({ pathname: '/dua/[kategori]', params: { kategori: cat } }))}
      </View>
    </InkView>
  );
}
