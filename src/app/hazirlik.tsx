// Hac ve umre hazırlık listesi: yolculuktan önce işaretlenir; işaretler yalnız bu telefonda (trip:checklist). Kullanıcı
// kendi maddesini de ekler (trip:own, 0.30.0).
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { InkBar, InkCheck, InkLine, InkView } from '@/components/ink';
import { Btn, Header, IconBtn, InkInput, Screen, SectionTitle, T, TextBtn, a11y, inputFs, textDir } from '@/components/ui';
import { C, fs, hs } from '@/constants/theme';
import { CHECKLIST, CHECK_TOTAL } from '@/data/checklist';
import { pick, useI18n } from '@/i18n';
import { confirm } from '@/services/dialog';
import { OWN_MAX, addOwn, cleanOwn, type OwnItem } from '@/services/ownItems';
import { sharedPersisted } from '@/services/sharedPersisted';

const useChecks = sharedPersisted<Record<string, boolean>>('trip:checklist', {}, (raw) => {
  const out: Record<string, boolean> = {};
  if (raw && typeof raw === 'object') for (const [k, v] of Object.entries(raw as Record<string, unknown>)) if (v === true) out[k] = true;
  return out;
});

const useOwn = sharedPersisted<OwnItem[]>('trip:own', [], cleanOwn);

const L = {
  title: { tr: 'Hazırlık listesi', en: 'Packing list', ar: 'قائمة التجهيز' },
  sub: { tr: 'Hac ve umre yolculuğundan önce', en: 'Before your Hajj or Umrah trip', ar: 'قبل رحلة الحج أو العمرة' },
  ready: { tr: '{n} / {t} hazır', en: '{n} of {t} ready', ar: '{n} من {t} جاهز' },
  open: { tr: 'Aç', en: 'Open', ar: 'فتح' },
  reset: { tr: 'İşaretleri temizle', en: 'Clear all ticks', ar: 'مسح العلامات' },
  sure: { tr: 'Bütün işaretler kalksın mı?', en: 'Clear every tick?', ar: 'مسح كل العلامات؟' },
  yes: { tr: 'Temizle', en: 'Clear', ar: 'مسح' },
  own: { tr: 'Sizin ekledikleriniz', en: 'Your own items', ar: 'ما أضفته أنت' },
  ownHint: { tr: 'Listede olmayan bir şey', en: 'Something not on the list', ar: 'شيء ليس في القائمة' },
  add: { tr: 'Ekle', en: 'Add', ar: 'إضافة' },
  remove: { tr: 'Sil', en: 'Delete', ar: 'حذف' },
  note: { tr: 'İhram yasakları ve adımlar Umre ve Hac rehberindedir.', en: 'Ihram rules and the steps are in the Umrah and Hajj guides.', ar: 'محظورات الإحرام والخطوات في دليلي العمرة والحج.' },
};

export default function Hazirlik() {
  const { t, lang: lg, rtl } = useI18n();
  const [checks, setChecks] = useChecks();
  const [own, setOwn] = useOwn();
  const [text, setText] = useState('');
  const key = (g: string, i: string) => `${g}.${i}`;
  const total = CHECK_TOTAL + own.length;
  const done = CHECKLIST.reduce((n, g) => n + g.items.filter((it) => checks[key(g.id, it.id)]).length, 0) + own.filter((o) => checks[key('own', o.id)]).length;
  const flip = (k: string) => setChecks((c) => {
    const next = { ...c };
    if (next[k]) delete next[k];
    else next[k] = true;
    return next;
  });
  const pct = Math.round((done / total) * 100);
  const add = () => {
    setOwn((list) => addOwn(list, text, Date.now()));
    setText('');
  };
  const remove = (id: string) => {
    setOwn((list) => list.filter((o) => o.id !== id));
    if (checks[key('own', id)]) flip(key('own', id));
  };
  // Tek satır: işaret kutusu ve yazı; yanında isteğe bağlı düğme
  const line = (k: string, label: string, first: boolean, right?: React.ReactNode) => {
    const on = !!checks[k];
    return (
      <View key={k} style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        {!first && <InkLine at="top" />}
        <Pressable onPress={() => flip(k)} {...a11y('checkbox', { checked: on })}
          style={({ pressed }) => ({ flex: 1, minHeight: 54, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 8, opacity: pressed ? 0.7 : 1 })}>
          <InkCheck on={on} size={28} />
          <Text style={{ flex: 1, fontSize: fs(15), color: on ? C.muted : C.ink, textDecorationLine: on ? 'line-through' : 'none' }}>{label}</Text>
        </Pressable>
        {right}
      </View>
    );
  };
  return (
    <Screen>
      <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)} />
      <View style={{ gap: 6 }}>
        <Text style={{ ...hs(15.5), color: done === total ? C.accent : C.ink }}>
          {pick(L.ready, lg).replace('{n}', String(done)).replace('{t}', String(total))}
        </Text>
        <InkBar value={pct / 100} />
      </View>
      {CHECKLIST.map((g) => (
        <View key={g.id} style={{ gap: 8 }}>
          <SectionTitle>{pick(g.title, lg)}</SectionTitle>
          <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, paddingHorizontal: 14 }}>
            {g.items.map((it, i) => line(key(g.id, it.id), pick(it.text, lg), i === 0, it.to && (
              <Pressable onPress={() => router.push(it.to as never)} accessibilityRole="button" accessibilityLabel={`${pick(L.open, lg)}: ${pick(it.text, lg)}`}
                style={({ pressed }) => ({ minHeight: 44, minWidth: 56, alignItems: 'center', justifyContent: 'center', opacity: pressed ? 0.7 : 1 })}>
                <Text style={{ ...hs(14), color: C.accent }}>{pick(L.open, lg)} ›</Text>
              </Pressable>
            )))}
          </InkView>
        </View>
      ))}
      <View style={{ gap: 8 }}>
        <SectionTitle>{pick(L.own, lg)}</SectionTitle>
        {own.length > 0 && (
          <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, paddingHorizontal: 14 }}>
            {own.map((o, i) => line(key('own', o.id), o.text, i === 0,
              <IconBtn name="trash" label={`${pick(L.remove, lg)}: ${o.text}`} tint="transparent" color={C.muted} onPress={() => remove(o.id)} />))}
          </InkView>
        )}
        {own.length < OWN_MAX && (
          <View style={{ flexDirection: 'row', gap: 8, alignItems: 'center' }}>
            <InkInput value={text} onChangeText={setText} placeholder={pick(L.ownHint, lg)} placeholderTextColor={C.muted} accessibilityLabel={pick(L.ownHint, lg)}
              onSubmitEditing={add} returnKeyType="done" maxLength={80}
              style={{ flex: 1, minWidth: 0, minHeight: 48, borderRadius: 14, paddingHorizontal: 12, color: C.ink, fontSize: inputFs(), textAlign: textDir(rtl).textAlign }} />
            <Btn title={pick(L.add, lg)} onPress={add} disabled={!text.trim()} />
          </View>
        )}
      </View>
      <Text style={T.muted}>{pick(L.note, lg)}</Text>
      {done > 0 && (
        <TextBtn title={pick(L.reset, lg)} icon="refresh" onPress={() => confirm(t, pick(L.sure, lg), { yes: pick(L.yes, lg), danger: true, onYes: () => setChecks({}) })} />
      )}
    </Screen>
  );
}
