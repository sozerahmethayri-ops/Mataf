// Umre adım adım rehberi: mîkattan tıraşa kadar her adımda yapılacaklar, dualar, sık hatalar ve cezaları.
// İlerleme cihazda saklanır; tavaf ve sa'y asistanları bitince ilgili adımı kendiliğinden işaretler.
import { router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { GuideProgress, IhramRules, NotReviewed } from '@/components/GuideParts';
import { GuideStepCard } from '@/components/GuideStepCard';
import { Header, SectionTitle, T } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { SPECIAL_CASES, UMRE_STEPS, type T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { readUmre, writeUmre, type UmreProgress } from '@/services/umreProgress';

const stamp = () => Date.now();
const L = {
  title: { tr: 'Umre rehberi', en: 'Umrah guide', ar: 'دليل العمرة' },
  sub: { tr: 'Diyanet Hac ve Umre İlmihali (Hanefî) özeti', en: 'Summary of the Hanafi rulings (Diyanet)', ar: 'ملخص على المذهب الحنفي (رئاسة الشؤون الدينية التركية)' },
  my: { tr: 'Umrem · {d}/{n} adım', en: 'My umrah · {d}/{n} steps', ar: 'عمرتي: أُنجز {d} من {n}' },
  reset: { tr: 'Yeni umre', en: 'New umrah', ar: 'عمرة جديدة' },
  special: { tr: 'Özel durumlar', en: 'Special cases', ar: 'حالات خاصة' },
  allDone: { tr: 'Umreniz tamamlandı. Allah kabul etsin!', en: 'Your umrah is complete. May Allah accept it!', ar: 'تمّت عمرتك، تقبّل الله منك!' },
  source: { tr: 'Kaynak: Diyanet İşleri Başkanlığı, Hac ve Umre İlmihali (Hanefî). Hadis numaraları sunnah.com’a göre.', en: 'Source: Diyanet, Hajj and Umrah manual (Hanafi). Hadith numbers follow sunnah.com.', ar: 'المصدر: رئاسة الشؤون الدينية التركية، دليل الحج والعمرة (حنفي). وأرقام الأحاديث بحسب sunnah.com.' },
} satisfies Record<string, T3>;

export default function UmreScreen() {
  const { lang } = useI18n();
  const insets = useSafeAreaInsets();
  const [prog, setProg] = useState<UmreProgress>({ done: [], at: 0 });
  const [open, setOpen] = useState<string | null>(null);

  // Ekran her öne geldiğinde ilerlemeyi oku (tavaf/sa'y ekranları adım işaretlemiş olabilir)
  useFocusEffect(useCallback(() => {
    let alive = true;
    readUmre().then((p) => {
      if (!alive) return;
      setProg(p);
      setOpen((o) => o ?? UMRE_STEPS.find((x) => !p.done.includes(x.id))?.id ?? null);
    }).catch(() => undefined);
    return () => { alive = false; };
  }, []));

  const save = (done: string[]) => {
    const p = { done, at: stamp() };
    setProg(p);
    writeUmre(p);
  };
  const toggle = (id: string) => {
    const was = prog.done.includes(id);
    const done = was ? prog.done.filter((x) => x !== id) : [...prog.done, id];
    save(done);
    if (!was) setOpen(UMRE_STEPS.find((x) => !done.includes(x.id))?.id ?? null); // sıradaki tamamlanmamış adım açılır
  };

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ paddingTop: insets.top, paddingHorizontal: 12, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
      </View>
      <ScrollView contentContainerStyle={{ padding: 16, paddingTop: 4, gap: 12, paddingBottom: insets.bottom + 28 }}>
        <GuideProgress text={L.my} done={UMRE_STEPS.map((x) => prog.done.includes(x.id))} doneText={L.allDone} reset={L.reset}
          onReset={() => { save([]); setOpen(UMRE_STEPS[0].id); }} />

        {UMRE_STEPS.map((step, i) => (
          <GuideStepCard key={step.id} step={step} n={i + 1} lg={lang} done={prog.done.includes(step.id)} open={open === step.id}
            onToggleOpen={() => setOpen((o) => (o === step.id ? null : step.id))} onToggleDone={() => toggle(step.id)} />
        ))}

        <IhramRules />

        <SectionTitle>{pick(L.special, lang)}</SectionTitle>
        {SPECIAL_CASES.map((c) => (
          <View key={c.title.tr} style={{ gap: 2 }}>
            <Text style={T.h3}>{pick(c.title, lang)}</Text>
            <Text style={T.body}>{pick(c.text, lang)}</Text>
            {c.to && c.link && (
              <Pressable onPress={() => router.push(c.to as never)} accessibilityRole="link" style={{ minHeight: 44, justifyContent: 'center', alignSelf: 'flex-start' }}>
                <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.accent }}>{pick(c.link, lang)}</Text>
              </Pressable>
            )}
          </View>
        ))}
        <Text style={[T.muted, { marginTop: 6 }]}>{pick(L.source, lang)}</Text>
        <NotReviewed />
      </ScrollView>
    </View>
  );
}
