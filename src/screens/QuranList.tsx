// Kur'an sekmesi: kaldığınız yer, sûreler, cüzler ve ayraçlar. Liste uygulamaya gömülü (data/surahs), internetsiz açılır.
import { router } from 'expo-router';
import { useMemo, useState } from 'react';
import { FlatList, Pressable, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Icon } from '@/components/Icon';
import { AR_DIGITS } from '@/components/QuranParts';
import { Header, Segmented, T } from '@/components/ui';
import { C, fs, fsAr } from '@/constants/theme';
import { AYAH_COUNTS, quranProgress } from '@/data/quranEditions';
import { pageOf } from '@/data/quranPages';
import type { ML } from '@/data/sites';
import { SURAH_AR, SURAH_EN, SURAH_TR, isMedinan, surahName } from '@/data/surahs';
import { pick, useI18n } from '@/i18n';
import { percent } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { confirm } from '@/services/dialog';
import { JUZ_STARTS, juzOf } from '@/services/hatim';
import { fold, juzStartPage, parseQuranQuery, type QuranTarget } from '@/services/quranNav';
import { useQuranPrefs, type Bookmark } from '@/services/QuranPrefs';

const SURAHS = SURAH_TR.map((_, i) => i + 1);
const NAMES = [SURAH_TR, SURAH_EN, SURAH_AR];

/** Sûrenin indiği yer */
const REV = {
  meccan: { tr: 'Mekkî', en: 'Meccan', ar: 'مكية' },
  medinan: { tr: 'Medenî', en: 'Medinan', ar: 'مدنية' },
};
const L = {
  marks: { tr: 'Ayraçlar', en: 'Bookmarks', ar: 'العلامات' },
  surahs: { tr: 'Sûreler', en: 'Surahs', ar: 'السور' },
  juzs: { tr: 'Cüzler', en: 'Juz', ar: 'الأجزاء' },
  hint: { tr: 'Okurken âyetin altındaki “Ayraç” ile yeni ayraç ekleyin. Her ayraç kendi yerini ayrı hatırlar.', en: 'Add more with “Bookmark” under any verse. Each bookmark keeps its own place.', ar: 'أضف علامات أخرى من زر «علامة» تحت أي آية. تحفظ كل علامة موضعها.' },
  go: { tr: 'Devam et', en: 'Continue', ar: 'تابع' },
  done: { tr: '{p} okundu', en: '{p} read', ar: 'قُرئ {p}' },
  remove: { tr: '“{n}” ayracı silinsin mi?', en: 'Delete the bookmark “{n}”?', ar: 'حذف العلامة «{n}»؟' },
  none: { tr: 'Bu adla sûre bulunamadı.', en: 'No surah found with that name.', ar: 'لا توجد سورة بهذا الاسم.' },
  ayahs: { tr: '{n} âyet', en: '{n} verses', ar: 'آياتها {n}' },
  ayah: { tr: '{n}. âyet', en: 'verse {n}', ar: 'الآية {n}' },
  search: { tr: 'Sûre, âyet (2:255), sayfa (s 300), cüz (c 15)', en: 'Surah, verse (2:255), page (p 300), juz (j 15)', ar: 'سورة، آية (2:255)، صفحة (ص 300)، جزء (جزء 15)' },
  last: { tr: 'Kaldığınız yer', en: 'Where you left off', ar: 'آخر موضع' },
  lastSub: { tr: '{a}. âyet · sayfa {p} · {j}. cüz', en: 'Verse {a} · page {p} · juz {j}', ar: 'الآية {a} · صفحة {p} · الجزء {j}' },
  mushaf: { tr: 'Mushafta aç', en: 'Open mushaf', ar: 'افتح المصحف' },
  meal: { tr: 'Mealli oku', en: 'Read with translation', ar: 'اقرأ مع الترجمة' },
  startHere: { tr: 'Mushafı baştan aç', en: 'Open the mushaf', ar: 'افتح المصحف' },
  goPage: { tr: 'Sayfa {p}', en: 'Page {p}', ar: 'صفحة {p}' },
  goJuz: { tr: '{j}. cüz · sayfa {p}', en: 'Juz {j} · page {p}', ar: 'الجزء {j} · صفحة {p}' },
  juzRow: { tr: '{j}. cüz', en: 'Juz {j}', ar: 'الجزء {j}' },
  juzFrom: { tr: '{s} {a} · sayfa {p}', en: '{s} {a} · page {p}', ar: '{s} {a} · صفحة {p}' },
  hatim: { tr: 'Hatim planı: her gün bir bölüm', en: 'Khatm plan: a daily portion', ar: 'خطة الختمة: ورد يومي' },
  tajweed: { tr: 'Tecvid kuralları ve renkleri', en: 'Tajweed rules and colours', ar: 'أحكام التجويد وألوانها' },
  nuzul: { tr: 'Nüzul sırası: sûreler indiği sırayla', en: 'Order of revelation', ar: 'ترتيب النزول' },
  settings: { tr: 'Okuma ayarları', en: 'Reading settings', ar: 'إعدادات القراءة' },
} satisfies Record<string, ML>;

type Tab = 'surah' | 'juz' | 'marks';
/** Kur'an ekranlarında Arapçada Arap rakamı */
const d = (n: number, lang: Lang) => (lang === 'ar' ? AR_DIGITS(n) : String(n));
const pageText = (p: number, lang: Lang) => `${lang === 'en' ? 'p.' : lang === 'ar' ? 'ص' : 's.'} ${d(p, lang)}`;

function openTarget(t: QuranTarget) {
  if (t.kind === 'ayah') router.push({ pathname: '/kuran/[sure]', params: { sure: String(t.s), a: String(t.a) } });
  else router.push({ pathname: '/mushaf', params: { p: String(t.kind === 'page' ? t.p : juzStartPage(t.j)) } });
}

/** Kaldığınız yer: son okunan sûre, âyet, sayfa ve cüz; mushafta ya da mealli açılır. */
function ContinueCard({ lang }: { lang: Lang }) {
  const { prefs } = useQuranPrefs();
  const last = prefs.last;
  if (!last) {
    return (
      <Pressable onPress={() => router.push({ pathname: '/mushaf', params: { p: String(prefs.page ?? 1) } })} accessibilityRole="button"
        style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, padding: 16, borderRadius: 18, backgroundColor: C.accentTint, opacity: pressed ? 0.85 : 1 })}>
        <Icon name="book" size={22} color={C.accent} />
        <Text style={{ flex: 1, fontSize: fs(16), fontWeight: '700', color: C.ink }}>{pick(L.startHere, lang)}</Text>
        <Icon name="chevron" size={16} color={C.muted} />
      </Pressable>
    );
  }
  const btn = (label: string, primary: boolean, onPress: () => void) => (
    <Pressable onPress={onPress} accessibilityRole="button"
      style={({ pressed }) => ({ flex: 1, minHeight: 46, paddingHorizontal: 8, paddingVertical: 6, borderRadius: 23, alignItems: 'center', justifyContent: 'center', backgroundColor: primary ? C.accent : C.bg, borderWidth: primary ? 0 : 1, borderColor: C.borderStrong, opacity: pressed ? 0.85 : 1 })}>
      <Text style={{ fontSize: fs(15), fontWeight: '700', textAlign: 'center', color: primary ? C.onAccent : C.ink }}>{label}</Text>
    </Pressable>
  );
  return (
    <View style={{ padding: 16, gap: 12, borderRadius: 18, backgroundColor: C.accentTint }}>
      <View style={{ gap: 2 }}>
        <Text style={[T.section, { color: C.accent }]}>{pick(L.last, lang)}</Text>
        <Text style={{ fontSize: fs(20), fontWeight: '700', color: C.ink }}>{surahName(last.s, lang)}</Text>
        <Text style={T.muted}>{pick(L.lastSub, lang).replace('{a}', d(last.a, lang)).replace('{p}', d(last.p, lang)).replace('{j}', d(juzOf(last.s, last.a), lang))}</Text>
      </View>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        {btn(pick(L.mushaf, lang), true, () => router.push({ pathname: '/mushaf', params: { p: String(last.p) } }))}
        {btn(pick(L.meal, lang), false, () => router.push({ pathname: '/kuran/[sure]', params: { sure: String(last.s), a: String(last.a) } }))}
      </View>
    </View>
  );
}

function Marks({ items, onRemove }: { items: Bookmark[]; onRemove: (id: string) => void }) {
  const { t, lang } = useI18n();
  return (
    <View style={{ gap: 8 }}>
      {items.map((b) => {
        const pct = Math.round(quranProgress(b.surah, b.ayah) * 100);
        return (
          <Pressable key={b.id} onPress={() => router.push({ pathname: '/kuran/[sure]', params: { sure: String(b.surah), b: b.id, a: String(b.ayah) } })}
            accessibilityRole="button" accessibilityLabel={`${b.name}, ${surahName(b.surah, lang)} ${b.ayah}`}
            style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, padding: 12, borderRadius: 16, backgroundColor: b.hatim ? C.greenTint : C.surface, opacity: pressed ? 0.8 : 1 })}>
            <Icon name="bookmark" size={20} color={b.hatim ? C.green : C.accent} />
            <View style={{ flex: 1, gap: 4 }}>
              <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.ink }}>{b.name}</Text>
              <Text style={T.small}>{surahName(b.surah, lang)} · {pick(L.ayah, lang).replace('{n}', d(b.ayah, lang))} · {pageText(pageOf(b.surah, b.ayah), lang)}{b.hatim ? ` · ${pick(L.done, lang).replace('{p}', percent(pct, lang))}` : ''}</Text>
              {b.hatim && (
                <View style={{ height: 4, borderRadius: 2, backgroundColor: C.border, overflow: 'hidden' }}>
                  <View style={{ width: `${Math.max(1, pct)}%`, height: 4, backgroundColor: C.green }} />
                </View>
              )}
            </View>
            <Text style={{ fontSize: fs(13), fontWeight: '700', color: b.hatim ? C.green : C.accent }}>{pick(L.go, lang)}</Text>
            {!b.hatim && (
              <Pressable onPress={() => confirm(t, pick(L.remove, lang).replace('{n}', b.name), { yes: t('common.delete'), danger: true, onYes: () => onRemove(b.id) })}
                accessibilityRole="button" accessibilityLabel={`${t('common.delete')}: ${b.name}`} style={{ width: 44, height: 44, margin: -8, alignItems: 'center', justifyContent: 'center' }}>
                <Icon name="trash" size={18} color={C.muted} />
              </Pressable>
            )}
          </Pressable>
        );
      })}
      <Text style={T.small}>{pick(L.hint, lang)}</Text>
    </View>
  );
}

function LinkRow({ icon, label, onPress }: { icon: 'bookmark' | 'text' | 'settings' | 'clock'; label: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" style={({ pressed }) => ({ minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8, opacity: pressed ? 0.7 : 1 })}>
      <Icon name={icon} size={18} color={C.accent} />
      <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '700', color: C.accent }}>{label}</Text>
      <Icon name="chevron" size={16} color={C.muted} />
    </Pressable>
  );
}

/** `back`: /kuran yığın ekranı olarak açıldıysa başlıkta geri düğmesi; alt sekmedeyken yok. */
export default function QuranList({ back = false }: { back?: boolean } = {}) {
  const { t, lang } = useI18n();
  const { bookmarks, removeBookmark } = useQuranPrefs();
  const [q, setQ] = useState('');
  const [tab, setTab] = useState<Tab>('surah');

  const target = useMemo(() => parseQuranQuery(q, NAMES), [q]);
  const targetLabel = !target ? '' : target.kind === 'ayah'
    ? `${surahName(target.s, lang)} · ${pick(L.ayah, lang).replace('{n}', d(target.a, lang))} · ${pageText(pageOf(target.s, target.a), lang)}`
    : target.kind === 'page' ? pick(L.goPage, lang).replace('{p}', d(target.p, lang))
      : pick(L.goJuz, lang).replace('{j}', d(target.j, lang)).replace('{p}', d(juzStartPage(target.j), lang));

  const filtered = useMemo(() => {
    const f = fold(q);
    return f ? SURAHS.filter((n) => String(n) === f || NAMES.some((names) => fold(names[n - 1]).includes(f))) : SURAHS;
  }, [q]);
  const showTab: Tab = q ? 'surah' : tab;

  const header = (
    <View style={{ gap: 12, paddingBottom: 8 }}>
      {target && (
        <Pressable onPress={() => openTarget(target)} accessibilityRole="button"
          style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 10, padding: 14, borderRadius: 16, backgroundColor: C.accent, opacity: pressed ? 0.85 : 1 })}>
          <Icon name="book" size={18} color={C.onAccent} />
          <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '700', color: C.onAccent }}>{targetLabel}</Text>
          <Icon name="chevron" size={16} color={C.onAccent} />
        </Pressable>
      )}
      {!q && <ContinueCard lang={lang} />}
      {!q && (
        <Segmented<Tab> value={tab} onChange={setTab}
          options={[{ value: 'surah', label: pick(L.surahs, lang) }, { value: 'juz', label: pick(L.juzs, lang) }, { value: 'marks', label: pick(L.marks, lang) }]} />
      )}
      {showTab === 'marks' && (
        <View style={{ gap: 4 }}>
          <Marks items={bookmarks} onRemove={removeBookmark} />
          <LinkRow icon="bookmark" label={pick(L.hatim, lang)} onPress={() => router.push('/hatim')} />
          <LinkRow icon="clock" label={pick(L.nuzul, lang)} onPress={() => router.push('/nuzul')} />
          <LinkRow icon="text" label={pick(L.tajweed, lang)} onPress={() => router.push('/tecvid')} />
          <LinkRow icon="settings" label={pick(L.settings, lang)} onPress={() => router.push('/kuran-ayarlar')} />
        </View>
      )}
    </View>
  );

  const juzRows = JUZ_STARTS.map(([s, a], i) => ({ j: i + 1, s, a, p: juzStartPage(i + 1) }));

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right']}>
      <View style={{ paddingHorizontal: 16, gap: 10, paddingBottom: 8 }}>
        <Header back={back} title={t('quran.title')} right={(
          <Pressable onPress={() => router.push('/kuran-ayarlar')} accessibilityRole="button" accessibilityLabel={pick(L.settings, lang)} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="settings" color={C.muted} />
          </Pressable>
        )} />
        <TextInput value={q} onChangeText={setQ} placeholder={pick(L.search, lang)} placeholderTextColor={C.muted} returnKeyType="go"
          onSubmitEditing={() => { if (target) openTarget(target); }}
          style={{ minHeight: 46, borderRadius: 23, backgroundColor: C.surface, paddingHorizontal: 16, fontSize: fs(15), color: C.ink }} />
      </View>
      {showTab === 'juz' ? (
        <FlatList
          data={juzRows}
          keyExtractor={(r) => String(r.j)}
          contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24 }}
          ListHeaderComponent={header}
          renderItem={({ item: r }) => (
            <Pressable onPress={() => router.push({ pathname: '/mushaf', params: { p: String(r.p) } })} accessibilityRole="button"
              style={{ minHeight: 60, flexDirection: 'row', alignItems: 'center', gap: 12, borderBottomWidth: 1, borderBottomColor: C.border }}>
              <View style={{ width: 36, height: 36, borderRadius: 18, borderWidth: 1.5, borderColor: C.route, alignItems: 'center', justifyContent: 'center' }}>
                <Text style={{ fontSize: fs(12), fontWeight: '700', color: C.accent }}>{d(r.j, lang)}</Text>
              </View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{pick(L.juzRow, lang).replace('{j}', d(r.j, lang))}</Text>
                <Text style={T.small}>{pick(L.juzFrom, lang).replace('{s}', surahName(r.s, lang)).replace('{a}', d(r.a, lang)).replace('{p}', d(r.p, lang))}</Text>
              </View>
              <Icon name="chevron" size={16} color={C.muted} />
            </Pressable>
          )}
        />
      ) : (
        <FlatList
          data={showTab === 'surah' ? filtered : []}
          keyExtractor={(n) => String(n)}
          contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24 }}
          ListHeaderComponent={header}
          ListEmptyComponent={showTab === 'surah' && !target ? <Text style={[T.body, { paddingVertical: 12 }]}>{pick(L.none, lang)}</Text> : undefined}
          keyboardShouldPersistTaps="handled"
          renderItem={({ item: n }) => (
            <Pressable onPress={() => router.push({ pathname: '/kuran/[sure]', params: { sure: String(n) } })} accessibilityRole="button"
              style={{ minHeight: 60, paddingVertical: 6, flexDirection: 'row', alignItems: 'center', gap: 12, borderBottomWidth: 1, borderBottomColor: C.border }}>
              <View style={{ minWidth: 36, height: 36, borderRadius: 18, borderWidth: 1.5, borderColor: C.route, alignItems: 'center', justifyContent: 'center' }}>
                <Text style={{ fontSize: fs(12), fontWeight: '700', color: C.accent }}>{d(n, lang)}</Text>
              </View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: fs(16), fontWeight: '600', color: C.ink }}>{surahName(n, lang)}</Text>
                <Text style={T.small}>{pick(isMedinan(n) ? REV.medinan : REV.meccan, lang)} · {pick(L.ayahs, lang).replace('{n}', d(AYAH_COUNTS[n - 1], lang))} · {pageText(pageOf(n, 1), lang)}</Text>
              </View>
              {lang !== 'ar' && <Text style={{ fontSize: fsAr(20), color: C.ink }}>{SURAH_AR[n - 1]}</Text>}
            </Pressable>
          )}
          ListFooterComponent={showTab === 'surah' ? <Text style={[T.small, { marginTop: 12 }]}>{t('quran.source')}</Text> : undefined}
        />
      )}
    </SafeAreaView>
  );
}
