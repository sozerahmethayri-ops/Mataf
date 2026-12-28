// Kur'an okuma ekranlarının (sûre okuma ve mushaf sayfaları) ortak parçaları: Arapça rakam, yazı büyütme basamakları,
// ayraç penceresi, tecvid lejantı ve sayfa işareti.
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, ScrollView, Text, TextInput, View } from 'react-native';

import { Icon } from '@/components/Icon';
import { Sheet } from '@/components/Sheet';
import { Btn, T, inputFs, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { TAJWEED_RULES } from '@/data/tajweed';
import { pick } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { surahName } from '@/services/quran';
import type { Bookmark } from '@/services/QuranPrefs';

export const QL = {
  rules: { tr: 'Tecvid kuralları', en: 'Tajweed rules', ar: 'أحكام التجويد' },
  // Bölünmez boşluklar: dar satır "1. / cüz" diye değil noktadan sonra kırılsın
  pageMark: { tr: 'Sayfa\u00A0{p}\u00A0· {j}.\u00A0cüz', en: 'Page\u00A0{p}\u00A0· Juz\u00A0{j}', ar: 'صفحة\u00A0{p}\u00A0· الجزء\u00A0{j}' },
  markTitle: { tr: 'Bu âyete ayraç koy', en: 'Bookmark this verse', ar: 'ضع علامة على هذه الآية' },
  newMark: { tr: 'Yeni ayracın adı', en: 'Name of a new bookmark', ar: 'اسم علامة جديدة' },
  add: { tr: 'Ekle', en: 'Add', ar: 'إضافة' },
  zoomIn: { tr: 'Yazıyı büyüt', en: 'Larger text', ar: 'تكبير الخط' },
  zoomOut: { tr: 'Yazıyı küçült', en: 'Smaller text', ar: 'تصغير الخط' },
};

export const AR_DIGITS = (n: number) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[Number(d)]);
/** Okuma ekranlarında yazı büyütme basamakları */
export const ZOOMS = [0.8, 0.9, 1, 1.15, 1.3, 1.5, 1.75, 2];
/** Yazı büyütmede bir basamak ileri ya da geri */
export function nextZoom(z: number, d: 1 | -1) {
  const i = ZOOMS.findIndex((x) => x >= z - 0.001);
  return ZOOMS[Math.max(0, Math.min(ZOOMS.length - 1, (i < 0 ? 2 : i) + d))];
}

/** Ayraç seçimi: var olan ayraca bu ayeti kaydet ya da yeni ayraç oluştur. */
export function MarkSheet({ visible, ayah, surah, lang, bookmarks, onPick, onClose }: { visible: boolean; ayah: number; surah: number; lang: Lang; bookmarks: Bookmark[]; onPick: (b: Bookmark) => void; onClose: () => void }) {
  const [name, setName] = useState('');
  const [typing, setTyping] = useState(false);
  const d = (x: number) => (lang === 'ar' ? AR_DIGITS(x) : String(x));
  const pickMark = (b: Bookmark) => { setName(''); setTyping(false); onPick(b); };
  const add = () => { const v = name.trim(); if (v) pickMark({ id: `b${Math.round(ayah * 1000 + surah)}-${name.length}-${v.slice(0, 12)}`, name: v, surah, ayah, at: 0 }); };
  return (
    <Sheet visible={visible} typing={typing} title={`${pick(QL.markTitle, lang)} · ${surahName(surah, lang)} ${d(ayah)}`} onClose={() => { setTyping(false); onClose(); }}>
      <ScrollView style={{ flexGrow: 0, flexShrink: 1 }} keyboardShouldPersistTaps="handled">
        {bookmarks.map((bm) => (
          <Pressable key={bm.id} onPress={() => pickMark(bm)} accessibilityRole="button"
            style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 52, paddingVertical: 6, opacity: pressed ? 0.7 : 1 })}>
            <Icon name="bookmark" size={18} color={bm.hatim ? C.greenText : C.accent} />
            <View style={{ flex: 1 }}>
              <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{bm.name}</Text>
              <Text style={T.muted}>{surahName(bm.surah, lang)} {d(bm.ayah)}</Text>
            </View>
          </Pressable>
        ))}
      </ScrollView>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <TextInput value={name} onChangeText={setName} placeholder={pick(QL.newMark, lang)} placeholderTextColor={C.muted} maxLength={40}
          onFocus={() => setTyping(true)} onBlur={() => setTyping(false)} onSubmitEditing={add} returnKeyType="done"
          style={[{ flex: 1, minWidth: 0, minHeight: 48, borderRadius: 14, backgroundColor: C.surface, paddingHorizontal: 12, fontSize: inputFs(), color: C.ink }, textDir(lang === 'ar')]} />
        <Btn title={pick(QL.add, lang)} kind="secondary" disabled={!name.trim()} onPress={add} />
      </View>
    </Sheet>
  );
}

/** Tecvid renklerinin kısa lejantı (yaygın kurallar); sonunda kuralların açıklandığı sayfa. */
export function TajweedLegend({ lang, dark }: { lang: Lang; dark: boolean }) {
  const common = TAJWEED_RULES.filter((r) => ['g', 'f', 'i', 'a', 'u', 'q', 'n', 'o', 'm'].includes(r.id));
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6, alignItems: 'center' }}>
      {common.map((r) => (
        <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 5, minHeight: 30, paddingHorizontal: 10, borderRadius: 15, backgroundColor: C.surface }}>
          <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: dark ? r.dark : r.light }} />
          <Text style={{ fontSize: fs(12), color: C.ink }}>{pick(r.name, lang)}</Text>
        </View>
      ))}
      <Pressable onPress={() => router.push('/tecvid')} accessibilityRole="button" style={{ minHeight: 44, justifyContent: 'center' }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 2, minHeight: 30, paddingStart: 12, paddingEnd: 8, borderRadius: 15, backgroundColor: C.accent }}>
          <Text style={{ fontSize: fs(12), fontWeight: '700', color: C.onAccent }}>{pick(QL.rules, lang)}</Text>
          <Icon name="chevron" size={14} color={C.onAccent} />
        </View>
      </Pressable>
    </ScrollView>
  );
}

/** Sayfa başı işareti: Medine Mushafı sayfası ve cüzü */
export function PageMark({ page, juz, lang }: { page: number; juz: number; lang: Lang }) {
  const d = (x: number) => (lang === 'ar' ? AR_DIGITS(x) : String(x));
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, marginTop: 6, marginBottom: 4 }} accessibilityRole="header">
      <View style={{ flex: 1, height: 1, backgroundColor: C.accentTint }} />
      <Text style={{ fontSize: fs(12.5), fontWeight: '700', color: C.accent }}>{pick(QL.pageMark, lang).replace('{p}', d(page)).replace('{j}', d(juz))}</Text>
      <View style={{ flex: 1, height: 1, backgroundColor: C.accentTint }} />
    </View>
  );
}
