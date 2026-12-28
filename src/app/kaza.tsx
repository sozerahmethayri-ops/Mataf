// Kaza namazı ve oruç takibi: borcu hesapla (dönem olarak ya da tek tek vakit), kıldıkça düş, haftalık ilerleme ve bitiş tahmini.
import { useState } from 'react';
import { Text, TextInput, View } from 'react-native';

import { BarChart } from '@/components/BarChart';
import { Icon } from '@/components/Icon';
import { LOG_NAMES } from '@/components/PrayerLogCard';
import { Btn, Card, Header, IconBtn, NO_OUTLINE, Screen, SectionTitle, Segmented, T, Toggle } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { count, dateText, latinDigits, num, percent } from '@/i18n/format';
import { confirm } from '@/services/dialog';
import {
  ALL_KEYS, PRAYER_KEYS, activeKeys, daysToFinish, initialKaza, lastDays, markKaza, prayersLeft, remaining, setOwedDays, toDays, type KazaKey, type KazaState,
} from '@/services/kaza';
import { useNow } from '@/services/useNow';
import { usePersisted } from '@/services/usePersisted';

const NAMES: Record<KazaKey, T3> = {
  sabah: LOG_NAMES.fajr,
  ogle: LOG_NAMES.dhuhr,
  ikindi: LOG_NAMES.asr,
  aksam: LOG_NAMES.maghrib,
  yatsi: LOG_NAMES.isha,
  vitir: { tr: 'Vitir', en: 'Witr', ar: 'الوتر' },
  oruc: { tr: 'Oruç', en: 'Fasting', ar: 'الصوم' },
};
const L = {
  title: { tr: 'Kaza takibi', en: 'Missed prayers', ar: 'قضاء الفوائت' },
  sub: { tr: 'Kaza namazı ve oruç', en: 'Make-up prayers and fasts', ar: 'قضاء الصلاة والصوم' },
  left: { tr: 'Kalan', en: 'Remaining', ar: 'المتبقي' },
  fasts: { tr: '{n} oruç', en: '{n} of fasting', ar: 'الصوم: {n}' },
  rowLeft: { tr: 'Kalan {n}', en: 'Left {n}', ar: 'المتبقي {n}' },
  rowPaid: { tr: 'Kılınan {n}', en: 'Done {n}', ar: 'المقضي {n}' },
  rowFast: { tr: 'Tutulan {n}', en: 'Done {n}', ar: 'المقضي {n}' },
  finish: { tr: '{p} tamam. Bu hedefle ≈\u00a0{n} sonra biter ({d}).', en: '{p} done. With this goal you finish in ≈\u00a0{n} ({d}).', ar: 'أُنجز {p}. بهذا الهدف ينتهي القضاء بعد ≈\u00a0{n} ({d}).' },
  goal: { tr: 'Günlük hedef: kaç günlük kaza?', en: 'Daily goal: how many days’ prayers?', ar: 'الهدف اليومي: قضاء صلوات كم يوم؟' },
  prayed: { tr: 'Kıldım', en: 'Prayed', ar: 'صليت' },
  fasted: { tr: 'Tuttum', en: 'Fasted', ar: 'صمت' },
  undo: { tr: 'Birini geri al', en: 'Undo one', ar: 'تراجع عن واحدة' },
  week: { tr: 'Son 7 gün (kılınan kaza namazı)', en: 'Last 7 days (make-up prayers)', ar: 'آخر 7 أيام (صلوات القضاء)' },
  setup: { tr: 'Borcunuzu hesaplayın', en: 'Work out what you owe', ar: 'احسب ما عليك' },
  setupText: { tr: 'Namaz kılmadığınız ve oruç tutmadığınız süreyi yaklaşık girin; emin değilseniz fazlasını yazmak ihtiyata daha uygundur.', en: 'Enter roughly how long you missed prayers and fasts; when unsure, rounding up is the safer choice.', ar: 'أدخل المدة التقريبية لما فاتك من الصلاة والصوم؛ وعند الشك فالأحوط الزيادة.' },
  prayerPeriod: { tr: 'Kılınmayan namaz süresi', en: 'Period of missed prayers', ar: 'مدة الصلوات الفائتة' },
  single: { tr: 'Tek tek kaçan vakitler', en: 'Single missed prayers', ar: 'صلوات فائتة متفرقة' },
  years: { tr: 'yıl', en: 'years', ar: 'سنوات' },
  months: { tr: 'ay', en: 'months', ar: 'أشهر' },
  days: { tr: 'gün', en: 'days', ar: 'أيام' },
  sum: { tr: '{n} namazları: sabah, öğle, ikindi, akşam, yatsı ve vitir', en: 'Prayers of {n}: Fajr, Dhuhr, Asr, Maghrib, Isha and Witr', ar: 'صلوات {n}: الفجر والظهر والعصر والمغرب والعشاء والوتر' },
  fastDays: { tr: 'Tutulmayan oruç', en: 'Missed fasts', ar: 'أيام الصوم الفائتة' },
  save: { tr: 'Kaydet', en: 'Save', ar: 'حفظ' },
  addMore: { tr: 'Borca ekle', en: 'Add to what I owe', ar: 'إضافة إلى ما عليّ' },
  replace: { tr: 'Baştan yaz', en: 'Start over', ar: 'كتابة من جديد' },
  replaceAsk: { tr: 'Borç baştan yazılsın mı?', en: 'Replace what you owe?', ar: 'هل تريد كتابة ما عليك من جديد؟' },
  replaceMsg: { tr: 'Kayıtlı borcun yerine bu yazdıklarınız geçer; kıldıklarınız sayılmaya devam eder.', en: 'What you entered replaces the saved amount; the prayers you have made up still count.', ar: 'سيحل ما أدخلته محل المقدار المحفوظ، ويبقى ما قضيته محسوبًا.' },
  edit: { tr: 'Borç ekle ya da düzelt', en: 'Add to or correct what I owe', ar: 'إضافة إلى ما عليّ أو تصحيحه' },
  vitir: { tr: 'Vitri de takip et (Hanefî’ye göre vâcip)', en: 'Track witr too (wajib for Hanafis)', ar: 'تتبع الوتر أيضًا (واجب عند الحنفية)' },
  done: { tr: 'Bütün kazalarınız ödendi. Allah kabul etsin!', en: 'All make-ups are done. May Allah accept them!', ar: 'تمّ قضاء الجميع. تقبّل الله!' },
  info: { tr: 'Bilgi', en: 'Notes', ar: 'ملاحظات' },
  i1: { tr: 'Kılınmamış farz namazlar ve vitir kaza edilir; sünnetlerin kazası yoktur (sabahın sünneti, aynı günün öğlesine kadar farzla birlikte kılınabilir).', en: 'Missed obligatory prayers and witr are made up; sunnahs are not (except the sunnah of Fajr, with the fard, until noon the same day).', ar: 'تُقضى الفرائض الفائتة والوتر، ولا تُقضى السنن (إلا سنة الفجر، فتُصلّى مع الفرض إلى ظهر اليوم نفسه).' },
  i2: { tr: 'Kaza namazı kerahat vakitleri (güneş doğarken, tam tepedeyken, batarken) dışında her zaman kılınabilir. Çok kazası olan, “kılmadığım ilk (ya da son) öğle namazı” gibi niyet eder.', en: 'Make-ups can be prayed at any time except the disliked times (sunrise, zenith, sunset). With many owed, intend “the first (or last) Dhuhr I missed”.', ar: 'يُصلّى القضاء في كل وقت عدا أوقات الكراهة (عند شروق الشمس، وعند استوائها، وعند غروبها). ومن كثرت فوائته نوى: «أول (أو آخر) ظهر فاتني».' },
  i3: { tr: 'Kaynak: Diyanet İşleri Başkanlığı (Hanefî). Bu sayfa henüz bir ilahiyatçı kontrolünden geçmedi; kendi durumunuz için bir din görevlisine danışın.', en: 'Source: Diyanet (Hanafi). This page has not yet been reviewed by a scholar; ask a scholar about your own situation.', ar: 'المصدر: رئاسة الشؤون الدينية التركية (حنفي). لم يراجع هذه الصفحة عالم بعد؛ فاسأل أهل العلم عن حالتك.' },
} satisfies Record<string, T3>;

export default function KazaScreen() {
  const { t, lang } = useI18n();
  const [s, setS, ready] = usePersisted<KazaState>('kaza:state', initialKaza());
  const [now] = useNow(60_000);
  const [setup, setSetup] = useState(false);
  const [w, setW] = useState(328);
  const empty = ALL_KEYS.every((k) => s.owed[k] === 0);
  const totalOwed = activeKeys(s).reduce((n, k) => n + s.owed[k], 0);
  const left = prayersLeft(s);
  const pct = totalOwed ? Math.floor(((totalOwed - left) / totalOwed) * 100) : 0;
  const finishIn = daysToFinish(s);
  const finishDate = new Date(now.getFullYear(), now.getMonth(), now.getDate() + finishIn);
  const week = lastDays(s, 7, now, activeKeys(s)).map((d) => ({ label: dateText(d.date, lang, { weekday: lang === 'ar' ? 'narrow' : 'short' }), value: d.count }));
  const mark = (k: KazaKey, d: 1 | -1) => setS(markKaza(s, k, d, new Date()));
  const rows: KazaKey[] = [...activeKeys(s), ...(s.owed.oruc > 0 ? (['oruc'] as const) : [])];

  const onSave = (e: Entry) => {
    const go = () => { setS(setOwedDays(s, e.days, e.fasts, e.add, e.single)); setSetup(false); };
    if (empty || e.add) go();
    else confirm(t, pick(L.replaceAsk, lang), { message: pick(L.replaceMsg, lang), yes: pick(L.replace, lang), danger: true, onYes: go });
  };

  return (
    <Screen>
      <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />

      {!ready ? null : empty || setup ? (
        <Calculator hasOwed={!empty} onCancel={empty ? undefined : () => setSetup(false)} onSave={onSave} />
      ) : (
        <>
          <Card tint={left === 0 ? C.openTint : C.accentSoft} style={{ gap: 8 }}>
            <Text style={T.muted}>{pick(L.left, lang)}</Text>
            <Text style={{ fontSize: fs(26), fontWeight: '800', color: C.ink }}>{left ? count(left, 'prayer', lang) : num(0, lang)}</Text>
            {remaining(s, 'oruc') > 0 && <Text style={{ fontSize: fs(16), fontWeight: '600', color: C.ink2 }}>{pick(L.fasts, lang).replace('{n}', count(remaining(s, 'oruc'), 'day', lang))}</Text>}
            <View style={{ height: 8, borderRadius: 4, backgroundColor: C.borderStrong, overflow: 'hidden' }}>
              <View style={{ width: `${pct}%`, height: 8, backgroundColor: C.open }} />
            </View>
            <Text style={T.body}>
              {left === 0 ? pick(L.done, lang) : pick(L.finish, lang).replace('{p}', percent(pct, lang)).replace('{n}', count(finishIn, 'day', lang)).replace('{d}', dateText(finishDate, lang, { day: 'numeric', month: 'long', year: 'numeric' }))}
            </Text>
          </Card>

          <Text style={T.muted}>{pick(L.goal, lang)}</Text>
          <Segmented value={String(s.dailyGoal)} onChange={(v) => setS({ dailyGoal: Number(v) })} options={[1, 2, 3].map((n) => ({ value: String(n), label: count(n, 'day', lang) }))} />

          {rows.map((k) => {
            const r = remaining(s, k);
            return (
              <View key={k} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 8, borderBottomWidth: 1, borderColor: C.border }}>
                <View style={{ flex: 1, gap: 1 }}>
                  <Text style={{ fontSize: fs(17), fontWeight: '700', color: C.ink }}>{pick(NAMES[k], lang)}</Text>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', columnGap: 12 }}>
                    <Text style={T.muted}>{pick(L.rowLeft, lang).replace('{n}', num(r, lang))}</Text>
                    <Text style={T.muted}>{pick(k === 'oruc' ? L.rowFast : L.rowPaid, lang).replace('{n}', num(s.done[k], lang))}</Text>
                  </View>
                </View>
                {s.done[k] > 0 && <IconBtn name="minus" label={`${pick(NAMES[k], lang)}, ${pick(L.undo, lang)}`} color={C.ink2} onPress={() => mark(k, -1)} />}
                {r > 0 ? <Btn title={pick(k === 'oruc' ? L.fasted : L.prayed, lang)} kind="green" icon="check" onPress={() => mark(k, 1)} /> : <Icon name="check" size={24} color={C.open} width={3} />}
              </View>
            );
          })}

          <Btn title={pick(L.edit, lang)} kind="secondary" icon="edit" onPress={() => setSetup(true)} />

          <SectionTitle>{pick(L.week, lang)}</SectionTitle>
          <View onLayout={(e) => setW(Math.round(e.nativeEvent.layout.width))}>
            <BarChart data={week} width={w} color={C.green} label={pick(L.week, lang)} />
          </View>

          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 44 }}>
            <Text style={[T.body, { flex: 1 }]}>{pick(L.vitir, lang)}</Text>
            <Toggle value={s.vitir} onChange={(v) => setS({ vitir: v })} label={pick(L.vitir, lang)} />
          </View>
        </>
      )}

      <SectionTitle>{pick(L.info, lang)}</SectionTitle>
      <Text style={T.body}>{pick(L.i1, lang)}</Text>
      <Text style={T.body}>{pick(L.i2, lang)}</Text>
      <Text style={T.muted}>{pick(L.i3, lang)}</Text>
    </Screen>
  );
}

type Entry = { days: number; fasts: number; single: Partial<Record<KazaKey, number>>; add: boolean };
/** Yalnız rakam; Arapça klavyenin rakamları da (٣) kabul edilir */
const digits = (v: string) => latinDigits(v).replace(/\D/g, '').slice(0, 5);

function Calculator({ hasOwed, onSave, onCancel }: { hasOwed: boolean; onSave: (e: Entry) => void; onCancel?: () => void }) {
  const { t, lang } = useI18n();
  const [v, setV] = useState<Record<string, string>>({});
  const [add, setAdd] = useState(true);
  const n = (k: string) => Number(v[k] || 0);
  const set = (k: string) => (x: string) => setV((o) => ({ ...o, [k]: digits(x) }));
  const days = toDays(n('y'), n('m'), n('d'));
  const single: Entry['single'] = {};
  for (const k of PRAYER_KEYS) if (n(k)) single[k] = n(k);
  const none = !days && !n('fast') && !Object.keys(single).length;
  const field = (k: string, label: string) => <NumField key={k} label={label} value={v[k] ?? ''} onChange={set(k)} />;
  return (
    <Card style={{ gap: 12 }}>
      <Text style={T.h2}>{pick(L.setup, lang)}</Text>
      {hasOwed && (
        <Segmented value={add ? 'add' : 'replace'} onChange={(x) => setAdd(x === 'add')}
          options={[{ value: 'add', label: pick(L.addMore, lang) }, { value: 'replace', label: pick(L.replace, lang) }]} />
      )}
      <Text style={T.body}>{pick(L.setupText, lang)}</Text>
      <SectionTitle>{pick(L.prayerPeriod, lang)}</SectionTitle>
      <View style={{ flexDirection: 'row', gap: 10 }}>{field('y', pick(L.years, lang))}{field('m', pick(L.months, lang))}{field('d', pick(L.days, lang))}</View>
      {days > 0 && <Text style={T.muted}>{pick(L.sum, lang).replace('{n}', lang === 'tr' ? `${num(days, lang)} günün` : count(days, 'day', lang))}</Text>}
      <SectionTitle>{pick(L.single, lang)}</SectionTitle>
      {[PRAYER_KEYS.slice(0, 3), PRAYER_KEYS.slice(3)].map((row, i) => <View key={i} style={{ flexDirection: 'row', gap: 10 }}>{row.map((k) => field(k, pick(NAMES[k], lang)))}</View>)}
      <SectionTitle>{pick(L.fastDays, lang)}</SectionTitle>
      <View style={{ flexDirection: 'row', gap: 10 }}>{field('fast', pick(L.days, lang))}<View style={{ flex: 2 }} /></View>
      <Btn title={pick(L.save, lang)} icon="check" disabled={none} onPress={() => onSave({ days, fasts: n('fast'), single, add: hasOwed && add })} />
      {onCancel && <Btn title={t('common.cancel')} kind="secondary" onPress={onCancel} />}
    </Card>
  );
}

function NumField({ label, value, onChange }: { label: string; value: string; onChange: (v: string) => void }) {
  return (
    <View style={{ flex: 1, gap: 4 }}>
      <TextInput value={value} onChangeText={onChange} keyboardType="number-pad" inputMode="numeric" placeholder="0" placeholderTextColor={C.muted} accessibilityLabel={label}
        style={[{ minWidth: 0, minHeight: 48, borderRadius: 12, backgroundColor: C.surface, paddingHorizontal: 8, fontSize: fs(18), fontWeight: '700', color: C.ink, textAlign: 'center' }, NO_OUTLINE]} />
      <Text style={[T.muted, { textAlign: 'center' }]}>{label}</Text>
    </View>
  );
}
