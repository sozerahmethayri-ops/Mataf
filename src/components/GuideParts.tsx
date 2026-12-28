// Umre ve hac rehberlerinin ortak parçaları: ilerleme kartı, açılır başlık, ihram yasakları ve cezaları, hoca kontrolü notu.
import { useState, type ReactNode } from 'react';
import { Pressable, Text, View } from 'react-native';

import { C, fs } from '@/constants/theme';
import { IHRAM_RULES, RULES_NOTE, type T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { confirm } from '@/services/dialog';
import { Icon, type IconName } from './Icon';
import { Card, T } from './ui';

const L = {
  rules: { tr: 'İhram yasakları ve cezaları', en: 'Ihram restrictions and penalties', ar: 'محظورات الإحرام وكفاراتها' },
  resetMsg: { tr: 'Tamamlanan adımların işareti kalkar.', en: 'The marks on completed steps are removed.', ar: 'ستُزال علامات الخطوات المكتملة.' },
  checked: { tr: 'Bu içerik henüz bir ilahiyatçı kontrolünden geçmedi; kendi durumunuz için kafilenizin din görevlisine danışın.', en: 'This content has not yet been reviewed by a scholar; ask your group’s religious guide about your own situation.', ar: 'لم يُراجع هذا المحتوى من عالم بعد؛ فاسأل المرشد الديني لمجموعتك عن حالتك.' },
} satisfies Record<string, T3>;

/** "Umrem · 3/7 adım", adım çizgileri, bitince kutlama ve sıfırlama (onayla) */
export function GuideProgress({ text, done, doneText, reset, onReset }: { text: T3; done: boolean[]; doneText: T3; reset: T3; onReset: () => void }) {
  const { t, lang } = useI18n();
  const n = done.filter(Boolean).length;
  const all = n === done.length;
  const ask = () => confirm(t, pick(reset, lang), { message: pick(L.resetMsg, lang), yes: pick(reset, lang), onYes: onReset });
  return (
    <Card tint={all ? C.openTint : C.accentSoft} style={{ gap: 10 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 28 }}>
        <Text style={{ flex: 1, fontSize: fs(16), fontWeight: '700', color: C.ink }}>{pick(text, lang).replace('{d}', String(n)).replace('{n}', String(done.length))}</Text>
        {n > 0 && (
          <Pressable onPress={ask} accessibilityRole="button" style={{ minHeight: 44, justifyContent: 'center', paddingHorizontal: 6, marginVertical: -8 }}>
            <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.accent }}>{pick(reset, lang)}</Text>
          </Pressable>
        )}
      </View>
      <View style={{ flexDirection: 'row', gap: 4 }}>
        {done.map((d, i) => <View key={i} style={{ flex: 1, height: 6, borderRadius: 3, backgroundColor: d ? C.open : C.borderStrong }} />)}
      </View>
      {all && <Text style={[T.body, { color: C.open, fontWeight: '700' }]}>{pick(doneText, lang)}</Text>}
    </Card>
  );
}

/** Dokununca açılan bölüm başlığı */
export function Collapse({ title, icon, tint, color = C.accent, children }: { title: string; icon: IconName; tint: string; color?: string; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <Pressable onPress={() => setOpen((v) => !v)} accessibilityRole="button" accessibilityState={{ expanded: open }}
        style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 52, padding: 14, borderRadius: 16, backgroundColor: tint }}>
        <Icon name={icon} size={20} color={color} />
        <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '700', color: C.ink }}>{title}</Text>
        <Icon name={open ? 'chevUp' : 'chevDown'} size={18} color={C.muted} />
      </Pressable>
      {open && children}
    </>
  );
}

export function IhramRules() {
  const { lang } = useI18n();
  return (
    <Collapse title={pick(L.rules, lang)} icon="alert" tint={C.closedTint} color={C.closed}>
      <View style={{ gap: 10 }}>
        {IHRAM_RULES.map((r) => (
          <View key={r.rule.tr} style={{ gap: 3, paddingBottom: 10, borderBottomWidth: 1, borderColor: C.border }}>
            <Text style={[T.body, { fontWeight: '600', color: C.ink }]}>{pick(r.rule, lang)}</Text>
            <Text style={[T.muted, { color: C.closed }]}>{pick(r.penalty, lang)}</Text>
          </View>
        ))}
        <Text style={T.muted}>{pick(RULES_NOTE, lang)}</Text>
      </View>
    </Collapse>
  );
}

/** Dinî rehber ekranlarının sonunda durur */
export function NotReviewed() {
  const { lang } = useI18n();
  return <Text style={T.muted}>{pick(L.checked, lang)}</Text>;
}
