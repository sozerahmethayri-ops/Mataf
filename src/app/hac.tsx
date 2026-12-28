// Hac rehberi: hac günlerinin tarihleri (Ümmü'l-Kurâ), hac türü seçimi, gün gün adımlar (yapılacaklar, dualar,
// sık hatalar, dayanak), farz/vacip/sünnet listesi, ihram yasakları. İlerleme ve tür cihazda saklanır.
import { router } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Collapse, GuideProgress, IhramRules, NotReviewed } from '@/components/GuideParts';
import { GuideStepCard } from '@/components/GuideStepCard';
import { Icon, type IconName } from '@/components/Icon';
import { Card, Header, SectionTitle, Segmented, T, Toggle } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { HAC_NOTE, HAC_PILLARS, HAC_SOURCES, HAC_STEPS, HAC_TYPES, type HacStep, type HacType } from '@/data/hac';
import { refText } from '@/data/refs';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { count, dateText } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { changeNotif, loadNotifPrefs, notificationsSupported } from '@/services/adhanNotify';
import { hajjCalendar, hajjPhase } from '@/services/hac';
import { useNow } from '@/services/useNow';
import { usePersisted } from '@/services/usePersisted';

const stamp = () => Date.now();

const L = {
  title: { tr: 'Hac rehberi', en: 'Hajj guide', ar: 'دليل الحج' },
  sub: { tr: 'Diyanet Hac İlmihali (Hanefî) özeti', en: 'Summary of the Hanafi rulings (Diyanet)', ar: 'ملخص على المذهب الحنفي (رئاسة الشؤون الدينية التركية)' },
  type: { tr: 'Hac türünüz', en: 'Your type of Hajj', ar: 'نوع حجك' },
  days: { tr: 'Hac günleri', en: 'Days of Hajj', ar: 'أيام الحج' },
  left: { tr: 'Arefe gününe {n}', en: '{n} to the Day of Arafah', ar: 'بقي {n} على يوم عرفة' },
  calNote: { tr: 'Tarihler Ümmü’l-Kurâ takvimine göre; Suudi Arabistan’ın ilanıyla bir gün kayabilir.', en: 'Dates follow the Umm al-Qura calendar and may shift by a day with the Saudi announcement.', ar: 'التواريخ وفق تقويم أم القرى، وقد تتغير يومًا واحدًا بحسب الإعلان السعودي.' },
  progress: { tr: 'Haccım · {d}/{n} adım', en: 'My Hajj · {d}/{n} steps', ar: 'حجي: أُنجز {d} من {n}' },
  reset: { tr: 'Sıfırla', en: 'Reset', ar: 'إعادة تعيين' },
  allDone: { tr: 'Haccınız tamamlandı. Allah kabul etsin, hacc-ı mebrûr olsun!', en: 'Your Hajj is complete. May Allah accept it!', ar: 'تمّ حجك، حجًّا مبرورًا!' },
  pillars: { tr: 'Haccın farzları, vacipleri, sünnetleri', en: 'Pillars, requirements and sunnahs', ar: 'أركان الحج وواجباته وسننه' },
  sources: { tr: 'Kaynaklar', en: 'Sources', ar: 'المصادر' },
  notif: { tr: 'Hac günleri hatırlatmaları', en: 'Hajj day reminders', ar: 'تذكيرات أيام الحج' },
  notifSub: { tr: 'Arafat vakfesinin başlaması, Müzdelife’ye hareket ve taşlama vakitleri için bildirim (Arafat ve Mina vakitlerine göre).', en: 'Alerts when the standing at Arafat begins, when to move to Muzdalifah and when stoning time starts (Arafat and Mina times).', ar: 'تنبيه عند بدء الوقوف بعرفة والنفرة إلى مزدلفة ودخول وقت الرمي (بحسب مواقيت عرفات ومنى).' },
  notifPerm: { tr: 'Bildirim izni verilmedi; telefon ayarlarından açabilirsiniz.', en: 'Notification permission was not granted; you can turn it on in the phone settings.', ar: 'لم يُمنح إذن الإشعارات؛ يمكنك تفعيله من إعدادات الهاتف.' },
} satisfies Record<string, T3>;

const DAY_NAMES: Record<number, T3> = {
  8: { tr: 'Terviye', en: 'Tarwiyah', ar: 'التروية' },
  9: { tr: 'Arefe', en: 'Arafah', ar: 'عرفة' },
  10: { tr: 'Bayram 1', en: 'Eid 1', ar: 'العيد 1' },
  11: { tr: 'Bayram 2', en: 'Eid 2', ar: 'العيد 2' },
  12: { tr: 'Bayram 3', en: 'Eid 3', ar: 'العيد 3' },
  13: { tr: 'Bayram 4', en: 'Eid 4', ar: 'العيد 4' },
};

const TOOLS: { icon: IconName; label: T3; to: '/cemerat' | '/hac-harita' | '/tavaf' | '/say' }[] = [
  { icon: 'flag', label: { tr: 'Şeytan taşlama', en: 'Jamarat', ar: 'رمي الجمرات' }, to: '/cemerat' },
  { icon: 'map', label: { tr: 'Hac yerleri', en: 'Hajj sites', ar: 'المشاعر' }, to: '/hac-harita' },
  { icon: 'kaaba', label: { tr: 'Tavaf', en: 'Tawaf', ar: 'الطواف' }, to: '/tavaf' },
  { icon: 'walk', label: { tr: 'Sa’y', en: 'Sa‘y', ar: 'السعي' }, to: '/say' },
];

/** Bugünün adımı (dh'ye göre); Arefe akşamı için Arafat yeterli bir vurgu. */
const todayStep = (dh: number | null) => (dh === 8 ? 'terviye' : dh === 9 ? 'arafat' : dh === 10 ? 'bayram1' : dh && dh >= 11 ? 'tesrik' : null);

type Prog = { type: HacType; done: string[]; at: number };

export default function HacScreen() {
  const { lang } = useI18n();
  const insets = useSafeAreaInsets();
  const [prog, setProg] = usePersisted<Prog>('hac:progress', { type: 'temettu', done: [], at: 0 });
  const [now] = useNow(60_000);
  const day0 = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const cal = useMemo(() => hajjCalendar(new Date(day0)), [day0]); // yıl taraması günde bir kez
  const phase = cal ? hajjPhase(now, cal) : null;
  const curDh = phase?.kind === 'during' ? phase.dh : null;
  const steps = HAC_STEPS.filter((s) => !s.types || s.types.includes(prog.type));
  const [open, setOpen] = useState<string | null>(() => todayStep(curDh));

  const dateOf = (s: HacStep) => {
    const d = s.dh && cal ? cal.days.find((x) => x.dh === s.dh) : undefined;
    return d ? dateText(d.date, lang, { day: 'numeric', month: 'long', weekday: 'long' }) : undefined;
  };
  const toggle = (id: string) => {
    const was = prog.done.includes(id);
    const done = was ? prog.done.filter((x) => x !== id) : [...prog.done, id];
    setProg({ done, at: stamp() });
    if (!was) setOpen(steps.find((x) => !done.includes(x.id))?.id ?? null);
  };
  const typeInfo = HAC_TYPES.find((x) => x.id === prog.type) ?? HAC_TYPES[0];

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ paddingTop: insets.top, paddingHorizontal: 12, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
      </View>
      <ScrollView contentContainerStyle={{ padding: 16, paddingTop: 4, gap: 12, paddingBottom: insets.bottom + 28 }}>
        {cal && (
          <Card tint={curDh ? C.accentSoft : undefined} style={{ gap: 10 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Icon name="sun" size={18} color={C.accent} />
              <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '700', color: C.ink }}>
                {pick(L.days, lang)}
                {phase?.kind === 'before' ? ` · ${pick(L.left, lang).replace('{n}', count(phase.days, 'day', lang))}` : ''}
              </Text>
            </View>
            {[cal.days.slice(0, 3), cal.days.slice(3)].map((row, i) => (
              <View key={i} style={{ flexDirection: 'row', gap: 8 }}>
                {row.map((d) => {
                  const on = d.dh === curDh;
                  const fg = on ? C.onAccent : C.ink;
                  return (
                    <View key={d.dh} style={{ flex: 1, alignItems: 'center', paddingVertical: 8, paddingHorizontal: 4, borderRadius: 12, backgroundColor: on ? C.accent : C.surface, gap: 2 }}>
                      <Text style={{ fontSize: fs(13), fontWeight: '700', color: fg, textAlign: 'center' }}>{pick(DAY_NAMES[d.dh], lang)}</Text>
                      <Text style={{ fontSize: fs(14), fontWeight: '800', color: fg, textAlign: 'center' }}>{dateText(d.date, lang, { day: 'numeric', month: 'long' })}</Text>
                      <Text style={{ fontSize: fs(12), color: on ? C.onAccent : C.muted, textAlign: 'center' }}>{dateText(d.date, lang, { weekday: 'long' })}</Text>
                    </View>
                  );
                })}
              </View>
            ))}
            <Text style={T.muted}>{pick(L.calNote, lang)}</Text>
          </Card>
        )}

        <SectionTitle>{pick(L.type, lang)}</SectionTitle>
        <Segmented<HacType> value={prog.type} options={HAC_TYPES.map((x) => ({ value: x.id, label: pick(x.title, lang) }))} onChange={(type) => setProg({ type, at: stamp() })} />
        <Text style={T.muted}>{pick(typeInfo.text, lang)}</Text>

        <HajjReminders lg={lang} />

        <View style={{ flexDirection: 'row', gap: 8 }}>
          {TOOLS.map((x) => (
            <Pressable key={x.to} onPress={() => router.push(x.to)} accessibilityRole="button"
              style={{ flex: 1, alignItems: 'center', gap: 6, paddingVertical: 12, paddingHorizontal: 4, borderRadius: 14, backgroundColor: C.surface }}>
              <Icon name={x.icon} size={22} color={C.accent} />
              <Text style={{ fontSize: fs(12.5), fontWeight: '700', color: C.ink, textAlign: 'center' }}>{pick(x.label, lang)}</Text>
            </Pressable>
          ))}
        </View>

        <GuideProgress text={L.progress} done={steps.map((x) => prog.done.includes(x.id))} doneText={L.allDone} reset={L.reset}
          onReset={() => { setProg({ done: [], at: stamp() }); setOpen(steps[0].id); }} />

        {steps.map((step, i) => (
          <GuideStepCard key={step.id} step={step} n={i + 1} lg={lang} done={prog.done.includes(step.id)} open={open === step.id}
            badge={dateOf(step)} today={todayStep(curDh) === step.id}
            onToggleOpen={() => setOpen((o) => (o === step.id ? null : step.id))} onToggleDone={() => toggle(step.id)} />
        ))}

        <Collapse title={pick(L.pillars, lang)} icon="list" tint={C.surface}>
          <View style={{ gap: 12 }}>
            {HAC_PILLARS.map((g) => (
              <View key={g.title.tr} style={{ gap: 4 }}>
                <Text style={T.h3}>{pick(g.title, lang)}</Text>
                {g.items.map((x) => <Text key={x.tr} style={T.body}>• {pick(x, lang)}</Text>)}
              </View>
            ))}
            <Text style={T.muted}>{pick(HAC_NOTE, lang)}</Text>
          </View>
        </Collapse>
        <IhramRules />

        <SectionTitle>{pick(L.sources, lang)}</SectionTitle>
        {HAC_SOURCES.map((s) => <Text key={s} style={T.muted}>• {refText(s, lang)}</Text>)}
        <NotReviewed />
      </ScrollView>
    </View>
  );
}

/** Hac günleri hatırlatmaları: Arafat vakfesinin başlaması, Müzdelife'ye hareket, taşlama vakitleri (bildirim). */
function HajjReminders({ lg }: { lg: Lang }) {
  const [on, setOn] = useState(false);
  const [msg, setMsg] = useState('');
  useEffect(() => { loadNotifPrefs().then((p) => setOn(p.hajj)).catch(() => undefined); }, []);
  if (!notificationsSupported) return null; // web'de bildirim yok
  const change = async (v: boolean) => {
    setOn(v);
    setMsg('');
    const r = await changeNotif({ hajj: v }, lg, { ask: v }).catch(() => null);
    if (!v || r?.ok || r?.reason !== 'permission') return;
    setOn(false);
    setMsg(pick(L.notifPerm, lg));
    changeNotif({ hajj: false }, lg, { ask: false }).catch(() => undefined);
  };
  return (
    <Card style={{ gap: 6 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
        <Icon name="bell" size={20} color={C.accent} />
        <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '700', color: C.ink }}>{pick(L.notif, lg)}</Text>
        <Toggle value={on} onChange={change} label={pick(L.notif, lg)} />
      </View>
      <Text style={T.muted}>{pick(L.notifSub, lg)}</Text>
      {!!msg && <Text style={[T.muted, { color: C.limited }]}>{msg}</Text>}
    </Card>
  );
}
