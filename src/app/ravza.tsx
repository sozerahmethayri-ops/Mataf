// Ravza: Nusuk izni, resmî 360° tur, ziyaret saatleri ve adımlar. Saatler Suudi Basın Ajansı'nın duyurusundan, uygulamaya
// gömülü; değişince uygulama sürümüyle güncellenir (ekranda tarihi yazar).
import { Linking, Text, View } from 'react-native';

import { Icon } from '@/components/Icon';
import { InkView, Medal } from '@/components/ink';
import { Btn, Card, Header, Screen, SectionTitle, T } from '@/components/ui';
import { C, hs } from '@/constants/theme';
import { RAWDAH, type Slot } from '@/data/content';
import { refText } from '@/data/refs';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { count, fromTo, num } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';

const L = {
  permit: { tr: 'Randevu ve izin', en: 'Appointment and permit', ar: 'الموعد والتصريح' },
  need: { tr: 'Ravza’ya yalnız Nusuk izniyle girilir.', en: 'You can enter the Rawdah only with a Nusuk permit.', ar: 'لا يُدخل إلى الروضة إلا بتصريح من نسك.' },
  inside: { tr: 'İçeride kalma süresi: {n}', en: 'Time inside: {n}', ar: 'مدة البقاء في الداخل: {n}' },
  again: { tr: 'Yeniden izin alma: {n} gün sonra', en: 'Next permit: after {n} days', ar: 'التصريح التالي: بعد {n} يومًا' },
  instant: { tr: 'Mescid-i Nebevî’nin yakınındaysanız Nusuk’taki “Instant Track” ile randevu almadan kısa süre sonrasına izin alabilirsiniz; {n} gün beklemek gerekmez.', en: 'If you are near the Prophet’s Mosque, Nusuk’s “Instant Track” gives permits for the next free slots without booking ahead; the {n}-day wait does not apply.', ar: 'إن كنت قرب المسجد النبوي فخدمة «المسار الفوري» في نسك تمنحك تصريحًا لأقرب موعد متاح دون حجز مسبق، ولا يلزم انتظار {n} يومًا.' },
  entry: { tr: 'Giriş: {n}', en: 'Entrance: {n}', ar: 'الدخول: {n}' },
  tour: { tr: 'Ravza, minber, selam yeri ve avlular. Arapça, İngilizce, Fransızca ve İspanyolca; internet ister.', en: 'The Rawdah, the minbar, the greeting place and the courtyards. Arabic, English, French and Spanish; needs internet.', ar: 'الروضة والمنبر وموضع السلام والساحات. بالعربية والإنجليزية والفرنسية والإسبانية، ويحتاج إلى الإنترنت.' },
  source: { tr: 'Kaynak: {s}. Ramazan’da ve yoğun günlerde saatler değişir; kesin saat Nusuk izninizde yazar.', en: 'Source: {s}. Hours change in Ramadan and on busy days; the exact time is on your Nusuk permit.', ar: 'المصدر: {s}. تتغير الأوقات في رمضان وأيام الازدحام، والوقت الدقيق مكتوب في تصريحك على نسك.' },
  hadith: {
    tr: '“Evimle minberimin arası cennet bahçelerinden bir bahçedir.”',
    en: '“Between my house and my pulpit there is a garden of the gardens of Paradise.”',
    ar: '«مَا بَيْنَ بَيْتِي وَمِنْبَرِي رَوْضَةٌ مِنْ رِيَاضِ الْجَنَّةِ»',
  },
  checked: { tr: 'Dinî bilgiler henüz bir ilahiyatçı kontrolünden geçmedi.', en: 'The religious information has not yet been reviewed by a scholar.', ar: 'المعلومات الدينية لم يراجعها عالم بعد.' },
} satisfies Record<string, ML>;

/** "02:00 – sabah namazı" */
function slotText([a, b]: Slot, lang: Lang) {
  const [x, y] = [a, b].map((v) => (typeof v === 'string' ? v : v[lang]));
  return fromTo(x, y, lang);
}

export default function Rawdah() {
  const { t, lang } = useI18n();
  const line = (s: string) => <Text style={T.body}>{s}</Text>;
  return (
    <Screen>
      <Header back title={t('rawdah.title')} subtitle={lang === 'ar' ? undefined : 'الروضة الشريفة'} />
      <Card tint={C.accentTint}>
        <Text style={T.h2}>{pick(L.permit, lang)}</Text>
        {line(pick(L.need, lang))}
        {line(pick(L.entry, lang).replace('{n}', pick(RAWDAH.entry, lang)))}
        {line(pick(L.inside, lang).replace('{n}', count(RAWDAH.insideMinutes, 'minute', lang)))}
        {line(pick(L.again, lang).replace('{n}', num(RAWDAH.reissueDays, lang)))}
        {line(pick(L.instant, lang).replace('{n}', num(RAWDAH.reissueDays, lang)))}
        <Btn title={t('rawdah.nusuk')} icon="external" onPress={() => Linking.openURL(RAWDAH.nusukUrl)} />
      </Card>

      <SectionTitle>{t('rawdah.times')}</SectionTitle>
      <Card>
        {(['men', 'women'] as const).map((g) => (
          <View key={g} style={{ gap: 6, paddingVertical: 4 }}>
            <Text style={{ ...hs(15), color: C.ink }}>{t(g === 'men' ? 'rawdah.men' : 'rawdah.women')}</Text>
            {(['satThu', 'fri'] as const).map((d) => (
              <View key={d} style={{ flexDirection: 'row', flexWrap: 'wrap', columnGap: 12 }}>
                <Text style={[T.muted, { minWidth: 130 }]}>{t(d === 'fri' ? 'rawdah.fri' : 'rawdah.satThu')}</Text>
                <View style={{ flexGrow: 1 }}>
                  {RAWDAH.hours[g][d].map((s, i) => <Text key={i} style={[T.body, { fontWeight: '600' }]}>{slotText(s, lang)}</Text>)}
                </View>
              </View>
            ))}
          </View>
        ))}
        <Text style={T.small}>{pick(L.source, lang).replace('{s}', pick(RAWDAH.source, lang))}</Text>
      </Card>

      <SectionTitle>{t('rawdah.steps')}</SectionTitle>
      {RAWDAH.steps.map((s, i) => (
        <View key={i} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
          <Medal label={String(i + 1)} size={40} />
          <Text style={[T.body, { flex: 1 }]}>{pick(s, lang)}</Text>
        </View>
      ))}
      <Card tint={C.surface}>
        <Text style={[T.body, { fontStyle: lang === 'ar' ? 'normal' : 'italic' }]}>{pick(L.hadith, lang)}</Text>
        <Text style={T.small}>{refText('Buhârî, 1196', lang)}</Text>
      </Card>

      <Card>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 14 }}>
          <InkView style={{ width: 52, height: 52, borderRadius: 18, backgroundColor: C.fill, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="tour" color={C.onAccent} size={28} width={1.8} />
          </InkView>
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={T.h2}>{t('rawdah.tour')}</Text>
            <Text style={T.small}>{t('rawdah.tourSub')}</Text>
          </View>
        </View>
        <Text style={T.small}>{pick(L.tour, lang)}</Text>
        <Btn title={t('rawdah.open')} kind="secondary" icon="external" onPress={() => Linking.openURL(RAWDAH.tourUrl)} />
      </Card>
      <Text style={T.small}>{pick(L.checked, lang)}</Text>
    </Screen>
  );
}
