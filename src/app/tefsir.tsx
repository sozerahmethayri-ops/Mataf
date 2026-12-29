import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { ActivityIndicator, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { AR_DIGITS } from '@/components/QuranParts';
import { Btn, Card, Chip, Header, IconBtn, T, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { LANG_NAMES, TAFSIRS } from '@/data/quranEditions';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { getAyahRange, surahName } from '@/services/quran';
import { surahLength } from '@/services/quranIndex';
import { useQuranPrefs } from '@/services/QuranPrefs';
import { getTafsir } from '@/services/tafsir';
import { useAsync } from '@/services/useAsync';

const L = {
  title: { tr: 'Tefsir', en: 'Tafsir', ar: 'التفسير' },
  err: { tr: 'Tefsir yüklenemedi. İnternet bağlantınızı kontrol edin; bir kez açılan tefsir çevrimdışı da okunur.', en: 'Could not load the tafsir. Check your connection; once opened it is available offline.', ar: 'تعذّر تحميل التفسير. تحقق من الاتصال.' },
  empty: { tr: 'Bu âyet için bu kaynakta metin yok (bazı tefsirler âyetleri grup halinde açıklar).', en: 'No text for this verse in this source (some tafsirs explain verses in groups).', ar: 'لا يوجد نص لهذه الآية في هذا المصدر.' },
  prev: { tr: 'Önceki âyet', en: 'Previous', ar: 'السابقة' },
  next: { tr: 'Sonraki âyet', en: 'Next', ar: 'التالية' },
  settings: { tr: 'Okuma ayarları', en: 'Reading settings', ar: 'إعدادات القراءة' },
} satisfies Record<string, ML>;

export default function TafsirScreen() {
  const params = useLocalSearchParams<{ s: string; a: string }>();
  const s = Number(params.s) || 1;
  const [a, setA] = useState(Number(params.a) || 1);
  const { t, lang } = useI18n();
  const insets = useSafeAreaInsets();
  const { prefs, setPrefs } = useQuranPrefs();
  const [attempt, setAttempt] = useState(0);
  const ayah = useAsync(() => getAyahRange(s, a, a, prefs.translation, null), [s, a, prefs.translation]);
  const taf = useAsync(() => getTafsir(prefs.tafsir, s, a), [prefs.tafsir, s, a, attempt]);
  const src = TAFSIRS.find((x) => x.id === prefs.tafsir);
  const same = TAFSIRS.filter((x) => x.lang === (src?.lang ?? lang));
  const ay = ayah.data?.[0];
  const rtl = src?.lang === 'ar' || src?.lang === 'ur' || src?.lang === 'fa' || src?.lang === 'ps' || src?.lang === 'ug';

  return (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ padding: 16, paddingTop: insets.top, paddingBottom: insets.bottom + 32, gap: 12 }}>
      <Header back title={`${pick(L.title, lang)} · ${surahName(s, lang)} ${lang === 'ar' ? AR_DIGITS(a) : a}`} subtitle={src ? `${src.name} · ${LANG_NAMES[src.lang] ?? src.lang}` : undefined}
        right={<IconBtn name="settings" label={pick(L.settings, lang)} onPress={() => router.push('/kuran-ayarlar')} />} />
      {ay ? (
        <Card tint={C.accentSoft} style={{ gap: 8 }}>
          <Text style={T.arabic}>{ay.ar}</Text>
          {ay.meal ? <Text style={T.body}>{ay.meal}</Text> : null}
        </Card>
      ) : null}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {same.map((x) => <Chip key={x.id} label={x.name} active={x.id === prefs.tafsir} onPress={() => setPrefs({ tafsir: x.id })} />)}
      </View>
      {taf.loading ? <ActivityIndicator color={C.accent} style={{ marginTop: 16 }} /> : taf.error ? (
        <View style={{ gap: 10 }}>
          <Text style={T.body}>{pick(L.err, lang)}</Text>
          <Btn title={t('common.retry')} kind="secondary" onPress={() => setAttempt((x) => x + 1)} />
        </View>
      ) : (
        <Text selectable selectionColor={C.accentTint} style={[T.body, { fontSize: fs(16), lineHeight: fs(26) }, rtl && { fontSize: fs(19), lineHeight: fs(34) }, !!taf.data && textDir(rtl)]}>{taf.data || pick(L.empty, lang)}</Text>
      )}
      <View style={{ flexDirection: 'row', gap: 10, marginTop: 8 }}>
        <Btn title={pick(L.prev, lang)} kind="secondary" style={{ flex: 1 }} disabled={a <= 1} onPress={() => setA((x) => Math.max(1, x - 1))} />
        <Btn title={pick(L.next, lang)} kind="secondary" style={{ flex: 1 }} disabled={a >= surahLength(s)} onPress={() => setA((x) => Math.min(surahLength(s), x + 1))} />
      </View>
    </ScrollView>
  );
}
