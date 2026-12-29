// Ana sayfa: hatim planı varsa bugünün bölümü ve "Okumaya devam". Plan yoksa çizilmez.
import { router } from 'expo-router';
import { Pressable, Text, View } from 'react-native';

import { C, fs, hs } from '@/constants/theme';
import { pick } from '@/i18n';
import { count, num, percent } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { hatimToday, readFromMark, readShare } from '@/services/hatim';
import { surahName } from '@/services/quran';
import { useQuranPrefs } from '@/services/QuranPrefs';
import { useHatimPlan } from '@/services/useHatimPlan';
import { InkBar, InkPressable, InkView } from './ink';
import { Icon } from './Icon';

export const HL = {
  title: { tr: 'Hatim planı', en: 'Khatm plan', ar: 'خطة الختمة' },
  day: { tr: '{d}. gün / {n}', en: 'Day {d} of {n}', ar: 'اليوم {d} من {n}' },
  today: { tr: 'Bugün', en: 'Today', ar: 'اليوم' },
  done: { tr: 'Bugünkü bölüm tamam', en: 'Today’s portion is done', ar: 'أتممت ورد اليوم' },
  finished: { tr: 'Hatminiz tamam. Allah kabul etsin.', en: 'Your khatm is complete. May Allah accept it.', ar: 'تمّت ختمتك، تقبّل الله منك.' },
  read: { tr: 'Okumaya devam', en: 'Continue reading', ar: 'متابعة القراءة' },
  juz: { tr: '≈\u00a0{j} cüz ({p})', en: '≈\u00a0{j} juz ({p})', ar: '≈\u00a0{j} جزء ({p})' },
  pages: { tr: '≈\u00a0{p}', en: '≈\u00a0{p}', ar: '≈\u00a0{p}' },
  range: { tr: 's.\u00a0{a}–{b}', en: 'p.\u00a0{a}–{b}', ar: 'ص\u00a0{a}–{b}' },
  one: { tr: 's.\u00a0{a}', en: 'p.\u00a0{a}', ar: 'ص\u00a0{a}' },
};

/** Sûre ve âyet: "Bakara 142" */
export const place = ([s, a]: [number, number], lg: Lang) => `${surahName(s, lg)} ${a}`;

/** Sayfa aralığı (Medine Mushafı): "s. 298–303" ya da tek sayfa "s. 604" */
export const pageRange = (a: number, b: number, lg: Lang) => (a === b ? pick(HL.one, lg).replace('{a}', String(a)) : pick(HL.range, lg).replace('{a}', String(a)).replace('{b}', String(b)));

/** Kalan bölümün büyüklüğü: üç çeyrek cüzden azsa yalnız sayfa (cüz yarıma yuvarlanır, sayfa ile çelişmesin) */
export function portionText(juzLeft: number, pages: number, lg: Lang) {
  const j = Math.round(juzLeft * 2) / 2;
  return juzLeft >= 0.75
    ? pick(HL.juz, lg).replace('{j}', num(j, lg)).replace('{p}', count(pages, 'page', lg))
    : pick(HL.pages, lg).replace('{p}', count(pages, 'page', lg));
}

export function HatimCard({ now, lg }: { now: Date; lg: Lang }) {
  const [plan] = useHatimPlan();
  const { bookmarks } = useQuranPrefs();
  if (!plan) return null;
  const hb = bookmarks.find((b) => b.hatim);
  const read = hb ? readFromMark(hb.surah, hb.ayah) : 0;
  const s = hatimToday(plan, read, now);
  const pct = Math.round(readShare(read) * 100);
  const open = () => (hb ? router.push({ pathname: '/kuran/[sure]', params: { sure: String(hb.surah), b: hb.id, a: String(hb.ayah) } }) : router.push('/hatim'));
  return (
    <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, padding: 14, gap: 8 }}>
      <Pressable onPress={() => router.push('/hatim')} accessibilityRole="button" style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 44, opacity: pressed ? 0.7 : 1 })}>
        <Icon name="book" size={18} color={C.accent} />
        <Text style={{ ...hs(15.5), flex: 1, color: C.ink }}>{pick(HL.title, lg)}</Text>
        <Text style={{ fontSize: fs(13), fontWeight: '600', color: C.muted }}>{pick(HL.day, lg).replace('{d}', String(Math.min(s.day, plan.days))).replace('{n}', String(plan.days))}</Text>
        <Icon name="chevron" size={16} color={C.muted} />
      </Pressable>
      {s.finished ? (
        <Text style={{ ...hs(15), color: C.accent }}>{pick(HL.finished, lg)}</Text>
      ) : s.left > 0 ? (
        <View style={{ gap: 2 }}>
          <Text style={{ ...hs(15), color: C.ink }}>{pick(HL.today, lg)}: {place(s.from, lg)} → {place(s.to, lg)}</Text>
          <Text style={{ fontSize: fs(13.5), color: C.muted }}>{pageRange(s.pageFrom, s.pageTo, lg)} · {portionText(s.juzLeft, s.pagesLeft, lg)}</Text>
        </View>
      ) : (
        <Text style={{ ...hs(15), color: C.accent }}>{pick(HL.done, lg)}</Text>
      )}
      <InkBar value={pct / 100} label={percent(pct, lg)} />
      {!s.finished && (
        <InkPressable onPress={open} accessibilityRole="button"
          style={({ pressed }) => ({ alignSelf: 'flex-start', minHeight: 44, paddingHorizontal: 16, borderRadius: 22, backgroundColor: C.accent, flexDirection: 'row', alignItems: 'center', gap: 8, opacity: pressed ? 0.85 : 1 })}>
          <Icon name="book" size={16} color={C.onAccent} />
          <Text style={{ ...hs(15), color: C.onAccent }}>{pick(HL.read, lg)}</Text>
        </InkPressable>
      )}
    </InkView>
  );
}
