import { router } from 'expo-router';
import { useMemo, useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';

import { DuaBlock } from '@/components/DuaBlock';
import { Icon } from '@/components/Icon';
import { Card, Header, IconBtn, ListRow, Screen, SectionTitle, T } from '@/components/ui';
import { C, fs, fsAr } from '@/constants/theme';
import { BUKHARI_BOOKS } from '@/data/bukhari';
import { DUA_LIB, allTextDuas } from '@/data/duas';
import { refText } from '@/data/refs';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { count } from '@/i18n/format';
import { dailyHadith } from '@/services/hadith';
import { fold } from '@/services/quranNav';
import { shareText } from '@/services/share';

const L = {
  search: { tr: 'Dua ara (ör. sabah, yolculuk, şifa)', en: 'Search du‘as (e.g. morning, travel, healing)', ar: 'ابحث في الأدعية' },
  none: { tr: 'Bu sözle dua bulunamadı. Daha kısa bir söz deneyin.', en: 'No du‘a found. Try a shorter word.', ar: 'لم يُعثر على دعاء. جرّب كلمة أقصر.' },
  all: { tr: 'Bütün bölümleri göster ({n})', en: 'Show all chapters ({n})', ar: 'عرض كل الكتب ({n})' },
  note: {
    tr: 'Kaynak: fawazahmed0/hadith-api (açık veri); çeviriler kaynaktaki gibidir. Buradaki metinler henüz bir ilahiyatçı kontrolünden geçmedi.',
    en: 'Source: fawazahmed0/hadith-api (open data); translations are shown as in the source. These texts have not yet been reviewed by a scholar.',
    ar: 'المصدر: fawazahmed0/hadith-api (بيانات مفتوحة)، والترجمات كما في المصدر. لم تُراجَع هذه النصوص بعد من مختص في العلوم الشرعية.',
  },
} satisfies Record<string, ML>;

export default function HadithDua({ back = false }: { back?: boolean }) {
  const { t, lang } = useI18n();
  const h = dailyHadith();
  const meaning = lang === 'ar' ? '' : h[lang];
  const source = refText(h.ref, lang);
  const [showAll, setShowAll] = useState(false);
  const [q, setQ] = useState('');
  // Aranan metin bir kez hazırlanır: okunuş, anlam, zamanı, bölüm adı, kaynak ve harekesiz Arapça
  const index = useMemo(() => allTextDuas().map(({ cat, d }) => {
    const c = DUA_LIB.find((x) => x.id === cat)!;
    return { d, text: fold([d.tr, pick(d.mean, lang), d.when ? pick(d.when, lang) : '', pick(c.title, lang), refText(d.ref, lang), d.ar].join(' ')) };
  }), [lang]);
  const want = fold(q);
  const hits = want.length < 2 ? null : index.filter((x) => x.text.includes(want)).slice(0, 25);
  // Çok büyük yazıda üç sütuna uzun adlar sığmıyor
  const tile = fs(10) > 12.5 ? '48.5%' : '31.5%';

  return (
    <Screen>
      <Header back={back} title={t('hadith.title')} />
      <Card>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Text style={{ flex: 1, fontSize: fs(14), fontWeight: '700', color: C.accent }} accessibilityRole="header">{t('hadith.daily')}</Text>
          <IconBtn name="share" label={t('common.share')} onPress={() => shareText(t, [h.ar, meaning, `(${source})`].filter(Boolean).join('\n\n'))} />
        </View>
        <Text style={[T.arabic, { fontSize: fsAr(26), lineHeight: fsAr(44) }]}>{h.ar}</Text>
        {meaning ? <Text style={{ fontSize: fs(16), lineHeight: fs(23), fontWeight: '500', color: C.ink }}>{meaning}</Text> : null}
        <Text style={T.small}>{source}</Text>
      </Card>

      <SectionTitle>{t('hadith.duas')}</SectionTitle>
      <TextInput value={q} onChangeText={setQ} placeholder={pick(L.search, lang)} placeholderTextColor={C.muted} accessibilityLabel={pick(L.search, lang)}
        returnKeyType="search" clearButtonMode="while-editing"
        style={{ minHeight: 48, borderRadius: 24, backgroundColor: C.surface, paddingHorizontal: 16, fontSize: fs(15), color: C.ink }} />
      {hits ? (
        hits.length ? hits.map(({ d }) => <DuaBlock key={d.id} d={d} compact />) : <Text style={T.body}>{pick(L.none, lang)}</Text>
      ) : (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {DUA_LIB.map((c) => (
            <Pressable key={c.id} onPress={() => router.push({ pathname: '/dua/[kategori]', params: { kategori: c.id } })} accessibilityRole="button"
              accessibilityLabel={`${pick(c.title, lang)}, ${count(c.items.length, 'dua', lang)}`}
              style={({ pressed }) => ({ width: tile, minHeight: 88, borderRadius: 16, backgroundColor: c.id === 'tavaf' ? C.accentTint : C.surface, alignItems: 'center', justifyContent: 'center', padding: 8, gap: 6, opacity: pressed ? 0.7 : 1 })}>
              <Icon name={c.icon} size={20} color={C.accent} />
              <Text style={{ fontSize: fs(12.5), fontWeight: '600', textAlign: 'center', color: C.ink }}>{pick(c.title, lang)}</Text>
              <Text style={{ fontSize: fs(12), color: C.muted }}>{c.items.length}</Text>
            </Pressable>
          ))}
        </View>
      )}

      <SectionTitle>{t('hadith.bukhari')} · {t('hadith.books')}</SectionTitle>
      {(showAll ? BUKHARI_BOOKS : BUKHARI_BOOKS.slice(0, 12)).map((b) => (
        <ListRow key={b.no} title={`${b.no}. ${pick(b.name, lang)}`} onPress={() => router.push({ pathname: '/hadis/[kitap]', params: { kitap: String(b.no) } })} />
      ))}
      {!showAll && (
        <Pressable onPress={() => setShowAll(true)} accessibilityRole="button" style={{ minHeight: 44, justifyContent: 'center' }}>
          <Text style={{ color: C.accent, fontSize: fs(15), fontWeight: '700' }}>{pick(L.all, lang).replace('{n}', String(BUKHARI_BOOKS.length))}</Text>
        </Pressable>
      )}
      <Text style={T.small}>{pick(L.note, lang)}</Text>
    </Screen>
  );
}
