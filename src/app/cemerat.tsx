// Şeytan taşlama (cemerat) sayacı: bayram günü seçimi, Hanefî atış vakti (Mina için hesaplanan imsak, öğle,
// akşam), cemre cemre 7 taş sayacı, sıra uyarısı, küçük ve orta cemreden sonra dua hatırlatması, vekâlet için
// ayrı kişi sayaçları. Sayaçlar cihazda ve haccın yılıyla saklanır: geçen haccın taşları yeni hacda görünmez (0.28.0).
import * as Haptics from 'expo-haptics';
import { router } from 'expo-router';
import { useMemo, useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';

import { DuaBlock } from '@/components/DuaBlock';
import { NotReviewed } from '@/components/GuideParts';
import { Icon } from '@/components/Icon';
import { Btn, Card, Chip, Header, NO_OUTLINE, Screen, SectionTitle, Segmented, T, TextBtn, Toggle, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { CEMRE_TEKBIR, HAC_STEPS, TESRIK_TEKBIR } from '@/data/hac';
import { refText } from '@/data/refs';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { dateText } from '@/i18n/format';
import { confirm } from '@/services/dialog';
import {
  cemrelerFor, dayDone, dayThrown, eidDayAt, emptyCount, hajjCalendar, pebblesTotal, throwPebble, throwWindow, undoPebble, windowState,
  type CemreCount, type CemreId, type EidDay,
} from '@/services/hac';
import { toHijri } from '@/services/hijri';
import { fmtTime, times } from '@/services/prayer';
import { useTheme } from '@/services/ThemeContext';
import { useNow } from '@/services/useNow';
import { usePersisted } from '@/services/usePersisted';

const MINA = { lat: 21.4133, lng: 39.8933 };
const TZ = 'Asia/Riyadh';

const L = {
  title: { tr: 'Şeytan taşlama', en: 'Stoning the Jamarat', ar: 'رمي الجمرات' },
  sub: { tr: 'Taş sayacı · Hanefî vakitleri', en: 'Pebble counter · Hanafi times', ar: 'عدّاد الحصى · الأوقات عند الحنفية' },
  day: { tr: 'Bayram {n}', en: 'Eid {n}', ar: 'العيد {n}' },
  who: { tr: 'Kimin adına', en: 'On whose behalf', ar: 'عمّن ترمي' },
  self: { tr: 'Kendim', en: 'Myself', ar: 'نفسي' },
  addPerson: { tr: 'Vekâlet ekle', en: 'Add a proxy', ar: 'إضافة نيابة' },
  personName: { tr: 'Vekili olduğunuz kişinin adı', en: 'Name of the person you throw for', ar: 'اسم من تنوب عنه' },
  add: { tr: 'Ekle', en: 'Add', ar: 'إضافة' },
  proxyNote: { tr: 'Vekil önce kendi taşlarını atar, sonra vekili olduğu kişinin taşlarını.', en: 'A proxy first throws their own pebbles, then the other person’s.', ar: 'يرمي النائب عن نفسه أولًا ثم عمّن ينوب عنه.' },
  removeBtn: { tr: 'Bu kişiyi sil', en: 'Remove this person', ar: 'حذف هذا الشخص' },
  remove: { tr: '{p} silinsin mi?', en: 'Remove {p}?', ar: 'حذف {p}؟' },
  removeMsg: { tr: 'Bu kişi için sayılan taşlar da silinir.', en: 'The pebbles counted for this person are deleted too.', ar: 'سيُحذف أيضًا ما عُدّ من الحصى عن هذا الشخص.' },
  del: { tr: 'Sil', en: 'Delete', ar: 'حذف' },
  throw: { tr: '{n}. taşı attım', en: 'Pebble {n} thrown', ar: 'رميت الحصاة {n}' },
  undo: { tr: 'Son taşı geri al', en: 'Undo the last pebble', ar: 'تراجع عن آخر حصاة' },
  afterSmall: { tr: 'Kenara çekilip kıbleye dönün, ellerinizi kaldırarak dua edin.', en: 'Step aside, face the qibla and make du‘a with raised hands.', ar: 'تنحَّ جانبًا واستقبل القبلة وادعُ رافعًا يديك.' },
  afterAkabe: { tr: 'Akabe’de durulmaz; dua etmeden ayrılın.', en: 'Do not stop at al-Aqabah; leave without standing for du‘a.', ar: 'لا تقف عند جمرة العقبة؛ انصرف دون الوقوف للدعاء.' },
  orderWarn: { tr: 'Sıra küçük, orta, büyük. Hanefîlere göre sünnettir; diğer mezheplere göre vaciptir.', en: 'The order is small, middle, big. Sunnah for Hanafis, wajib for the other schools.', ar: 'الترتيب: الصغرى ثم الوسطى ثم الكبرى. وهو سنة عند الحنفية، وواجب عند المذاهب الأخرى.' },
  today: { tr: 'Bu gün: {d}/{n} taş', en: 'This day: {d}/{n} pebbles', ar: 'حصى هذا اليوم: {d}/{n}' },
  total: { tr: 'Toplam: {d}/{n} taş', en: 'Total: {d}/{n} pebbles', ar: 'المجموع: {d}/{n}' },
  stay13: { tr: 'Bayramın 4. günü de Mina’da kalıp taş atacağım (toplam 70 taş)', en: 'I will stay at Mina and throw on Eid day 4 too (70 pebbles in total)', ar: 'سأبقى في منى وأرمي في اليوم الرابع من العيد أيضًا (70 حصاة في المجموع)' },
  dayDone: { tr: 'Bu günün taşları tamam. Allah kabul etsin!', en: 'This day’s pebbles are complete. May Allah accept!', ar: 'اكتمل رمي هذا اليوم. تقبّل الله!' },
  reset: { tr: 'Sayacı sıfırla', en: 'Reset the counter', ar: 'تصفير العدّاد' },
  resetMsg: { tr: 'Dört günün taşları, vekâletler dahil, sıfırlanır.', en: 'Pebbles of all four days, proxies included, go back to zero.', ar: 'يعود عدد الحصى في الأيام الأربعة إلى الصفر، بما في ذلك النيابات.' },
  winBefore: { tr: 'Vakit henüz girmedi · başlangıç {from}', en: 'Not yet time · starts {from}', ar: 'لم يدخل الوقت · يبدأ {from}' },
  winEarly: { tr: 'Öğleden önce: Ebû Hanîfe’ye göre bu gün caiz; diğer imamlara göre öğle ({from}) beklenir.', en: 'Before Dhuhr: allowed this day for Abu Hanifa; the other imams wait for Dhuhr ({from}).', ar: 'قبل الظهر: يجوز في هذا اليوم عند أبي حنيفة، ويُنتظر الظهر ({from}) عند سائر الأئمة.' },
  winOpen: { tr: 'Vakit girdi · bitiş {to}', en: 'Time has started · ends {to}', ar: 'دخل الوقت · ينتهي {to}' },
  winAfter: { tr: 'Bu günün vakti geçti. Atılmayan taşlar bayramın 4. günü güneş batana kadar kaza edilir (Ebû Hanîfe’ye göre gecikme için dem gerekir).', en: 'This day’s time has passed. Make up missed pebbles by sunset of Eid day 4 (Abu Hanifa: a dam for the delay).', ar: 'فات وقت هذا اليوم. يُقضى ما لم يُرمَ إلى غروب شمس اليوم الرابع من العيد (ويلزم بالتأخير دم عند أبي حنيفة).' },
  winText1: { tr: 'Vakit: imsaktan ({from}) ertesi gün imsaka ({to}) kadar. İmsaktan önce atılan geçerli olmaz.', en: 'Time: from dawn ({from}) to the next dawn ({to}). Pebbles before dawn do not count.', ar: 'الوقت: من الفجر ({from}) إلى فجر اليوم التالي ({to}). ولا يصح الرمي قبل الفجر.' },
  winText2: { tr: 'Vakit: öğleden (zeval, {from}) ertesi gün imsaka ({to}) kadar. Öğleden önce atılan geçerli olmaz; yeniden atılır.', en: 'Time: from Dhuhr ({from}) to the next dawn ({to}). Pebbles before Dhuhr do not count; throw again.', ar: 'الوقت: من الظهر (الزوال، {from}) إلى فجر اليوم التالي ({to}). ولا يصح الرمي قبل الظهر، ويُعاد بعده.' },
  winText4: { tr: 'Vakit: öğleden ({from}) güneş batana ({to}) kadar. Bu günü yalnız Mina’da kalanlar atar.', en: 'Time: from Dhuhr ({from}) to sunset ({to}). Only those who stay at Mina throw this day.', ar: 'الوقت: من الظهر ({from}) إلى غروب الشمس ({to}). ويرمي في هذا اليوم من بقي في منى فقط.' },
  minaTimes: { tr: 'Saatler Mina için, Mekke saatiyle hesaplandı. Bayram günü Suudi Arabistan’ın ilanıyla bir gün kayabilir.', en: 'Times are computed for Mina, in Makkah time. The day of Eid may shift by one day with the Saudi announcement.', ar: 'الأوقات محسوبة لمنى بتوقيت مكة. وقد يتغير يوم العيد يومًا واحدًا بحسب الإعلان السعودي.' },
  info: { tr: 'Bilmeniz gerekenler', en: 'Good to know', ar: 'ما ينبغي معرفته' },
  map: { tr: 'Haritada gör', en: 'See on the map', ar: 'على الخريطة' },
  guide: { tr: 'Hac rehberi', en: 'Hajj guide', ar: 'دليل الحج' },
  source: { tr: 'Kaynak: {s}', en: 'Source: {s}', ar: 'المصدر: {s}' },
} satisfies Record<string, T3>;

const NAMES: Record<CemreId, T3> = {
  kucuk: { tr: 'Küçük cemre (Cemre-i Ûlâ)', en: 'Small Jamrah (al-Ula)', ar: 'الجمرة الصغرى' },
  orta: { tr: 'Orta cemre (Cemre-i Vüstâ)', en: 'Middle Jamrah (al-Wusta)', ar: 'الجمرة الوسطى' },
  akabe: { tr: 'Büyük cemre (Cemre-i Akabe)', en: 'Big Jamrah (al-Aqabah)', ar: 'جمرة العقبة' },
};

const INFO: T3[] = [
  { tr: 'Taşlar nohut büyüklüğünde ve temiz olmalı; büyük taş kırılarak atılmaz.', en: 'Pebbles should be chickpea-sized and clean; do not break big stones.', ar: 'تكون الحصى بحجم حبة الحمص ونظيفة، ولا يُكسر حجر كبير للرمي.' },
  { tr: 'Taşı sağ elin baş ve işaret parmağıyla tutup atın, her taşta tekbir getirin. Taşın havuza düşmesi gerekir; düşmezse yeniden atın.', en: 'Hold the pebble between the right thumb and index finger and say takbir with each. It must fall into the basin; if not, throw again.', ar: 'أمسك الحصاة بين إبهام اليد اليمنى وسبابتها وارمِ مكبّرًا مع كل حصاة. ويجب أن تقع في الحوض؛ فإن لم تقع فيه فأعد رميها.' },
  { tr: 'Bayramın 1. günü yalnız Akabe’ye 7 taş atılır; ilk taşla telbiye biter.', en: 'On Eid day 1 only al-Aqabah gets 7 pebbles; the talbiyah ends with the first.', ar: 'في اليوم الأول من العيد تُرمى جمرة العقبة وحدها بسبع حصيات، وتنقطع التلبية مع أول حصاة.' },
  { tr: 'Hasta ve özürlüler vekille attırabilir. Kalabalıkta itişmeyin; kafile görevlinizin bildirdiği saate uyun.', en: 'The sick and unable may use a proxy. Do not push in the crowd; follow the time your group gives you.', ar: 'للمريض والعاجز أن يوكل من يرمي عنه. لا تتدافع في الزحام، والتزم بالموعد الذي يحدده مرشد مجموعتك.' },
];

const SRC = HAC_STEPS.find((s) => s.id === 'tesrik')?.src ?? [];

/** `year`: sayaçların ait olduğu haccın hicrî yılı (0.28.0'dan önceki kayıtta yoktur; bu hacca sayılır) */
type Store = { persons: string[]; counts: Record<string, CemreCount>; stay13: boolean; year?: number };
const DAYS: EidDay[] = [1, 2, 3, 4];
const keyOf = (day: EidDay, person: string) => `${day}|${person}`;

export default function CemeratScreen() {
  const { t, lang: lg, rtl } = useI18n();
  const { prefs } = useTheme();
  const [now] = useNow();
  const [st, setSt] = usePersisted<Store>('cemerat:v1', { persons: [], counts: {}, stay13: false });

  const day0 = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const cal = useMemo(() => hajjCalendar(new Date(day0)), [day0]); // yıl taraması günde bir kez
  const year = cal ? toHijri(cal.arefe).y : undefined;
  const old = !!st.year && !!year && st.year !== year; // kayıt geçen hacdan
  const all = old ? {} : st.counts;
  const stay13 = !old && st.stay13;
  const save = (counts: Store['counts'], more: Partial<Store> = {}) => setSt({ counts, year, stay13, ...more });

  const todayFajr = times(MINA.lat, MINA.lng, 'UmmAlQura', now).fajr;
  const [pickedDay, setDay] = useState<EidDay | null>(null);
  const day = pickedDay ?? (cal ? eidDayAt(now, cal, todayFajr) : null) ?? 1;
  const [person, setPerson] = useState('');
  const [adding, setAdding] = useState(false);
  const [name, setName] = useState('');
  const [warn, setWarn] = useState(false);

  const counts = all[keyOf(day, person)] ?? emptyCount();
  const list = cemrelerFor(day);
  const dayDate = cal?.days.find((d) => d.dh === day + 9)?.date ?? now;
  const win = throwWindow(day, times(MINA.lat, MINA.lng, 'UmmAlQura', dayDate), times(MINA.lat, MINA.lng, 'UmmAlQura', new Date(dayDate.getTime() + 864e5)));
  const state = windowState(now, win);
  const fill = (s: string) => s.replace('{from}', fmtTime(win.from, TZ)).replace('{to}', fmtTime(win.to, TZ));
  const winText = day === 1 ? L.winText1 : day === 4 ? L.winText4 : L.winText2;
  const stateText = state === 'before' ? L.winBefore : state === 'early' ? L.winEarly : state === 'open' ? L.winOpen : L.winAfter;
  const stateColor = state === 'open' ? C.open : state === 'after' ? C.closed : C.limited;

  const totalThrown = DAYS.reduce((s, d) => s + dayThrown(all[keyOf(d, person)] ?? emptyCount(), d), 0);
  const total = pebblesTotal(stay13);
  const anyThrown = Object.values(all).some((c) => c.kucuk + c.orta + c.akabe > 0);

  const buzz = (strong: boolean) => {
    if (!prefs.haptics) return;
    (strong ? Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success) : Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium)).catch(() => undefined);
  };
  const doThrow = (id: CemreId) => {
    const r = throwPebble(counts, day, id);
    if (r.event === 'full' || r.event === 'not-today') return;
    setWarn(r.orderWarn);
    // 4. gün taş atan Mina'da kalmıştır: toplam 70'e çıkar
    save({ ...all, [keyOf(day, person)]: r.counts }, day === 4 ? { stay13: true } : {});
    buzz(r.event !== 'ok');
  };
  const doUndo = (id: CemreId) => save({ ...all, [keyOf(day, person)]: undoPebble(counts, id) });
  const choose = (p: string) => { setPerson(p); setWarn(false); };
  const addPerson = () => {
    const n = name.trim();
    if (n && !st.persons.includes(n)) setSt({ persons: [...st.persons, n] });
    if (n) choose(n);
    setName('');
    setAdding(false);
  };
  const removePerson = () => confirm(t, pick(L.remove, lg).replace('{p}', person), {
    message: pick(L.removeMsg, lg), yes: pick(L.del, lg), danger: true,
    onYes: () => {
      save(Object.fromEntries(Object.entries(all).filter(([k]) => k.slice(2) !== person)), { persons: st.persons.filter((x) => x !== person) });
      choose('');
    },
  });
  const reset = () => confirm(t, pick(L.reset, lg), { message: pick(L.resetMsg, lg), yes: pick(L.reset, lg), danger: true, onYes: () => { save({}); setWarn(false); } });

  return (
    <Screen>
      <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)} />
      <Segmented<string> value={String(day)} options={DAYS.map((n) => ({ value: String(n), label: pick(L.day, lg).replace('{n}', String(n)) }))}
        onChange={(v) => { setDay(Number(v) as EidDay); setWarn(false); }} />

      <Card>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
          <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: stateColor }} />
          <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '700', color: C.ink }}>{fill(pick(stateText, lg))}</Text>
        </View>
        <Text style={T.body}>{dateText(dayDate, lg, { day: 'numeric', month: 'long', weekday: 'long' })} · {fill(pick(winText, lg))}</Text>
        <Text style={T.muted}>{pick(L.minaTimes, lg)}</Text>
      </Card>

      <SectionTitle>{pick(L.who, lg)}</SectionTitle>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        <Chip label={pick(L.self, lg)} active={person === ''} onPress={() => choose('')} />
        {st.persons.map((p) => <Chip key={p} label={p} active={person === p} onPress={() => choose(p)} />)}
        {!adding && <Chip label={`+ ${pick(L.addPerson, lg)}`} onPress={() => setAdding(true)} />}
      </View>
      {adding && (
        <View style={{ flexDirection: 'row', gap: 8, alignItems: 'center' }}>
          <TextInput value={name} onChangeText={setName} placeholder={pick(L.personName, lg)} placeholderTextColor={C.muted} accessibilityLabel={pick(L.personName, lg)} autoFocus onSubmitEditing={addPerson} maxLength={40}
            style={[{ flex: 1, minWidth: 0, minHeight: 48, borderRadius: 12, borderWidth: 1, borderColor: C.borderStrong, paddingHorizontal: 12, color: C.ink, fontSize: fs(15), textAlign: textDir(rtl).textAlign }, NO_OUTLINE]} />
          <Btn title={pick(L.add, lg)} onPress={addPerson} />
        </View>
      )}
      {(person !== '' || adding) && <Text style={T.muted}>{pick(L.proxyNote, lg)}</Text>}
      {person !== '' && <TextBtn title={pick(L.removeBtn, lg)} icon="trash" onPress={removePerson} />}

      {warn && (
        <Card tint={C.limitedTint} style={{ flexDirection: 'row', gap: 8, alignItems: 'flex-start' }}>
          <Icon name="alert" size={18} color={C.limited} />
          <Text style={[T.body, { flex: 1, color: C.ink }]}>{pick(L.orderWarn, lg)}</Text>
        </Card>
      )}

      {list.map((id) => {
        const n = counts[id];
        const full = n >= 7;
        return (
          <Card key={id} tint={full ? C.openTint : undefined} style={{ gap: 10 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Text style={{ flex: 1, fontSize: fs(16), fontWeight: '700', color: C.ink }}>{pick(NAMES[id], lg)}</Text>
              <Text style={{ fontSize: fs(16), fontWeight: '800', color: full ? C.open : C.accent }}>{n}/7</Text>
            </View>
            <View style={{ flexDirection: 'row', gap: 8, justifyContent: 'center' }}>
              {Array.from({ length: 7 }, (_, i) => (
                <View key={i} style={{ width: 22, height: 22, borderRadius: 11, backgroundColor: i < n ? (full ? C.open : C.accent) : C.surface, borderWidth: 1, borderColor: i < n ? 'transparent' : C.borderStrong }} />
              ))}
            </View>
            {full ? (
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <Icon name="check" size={18} color={C.open} width={3} />
                <Text style={[T.body, { flex: 1, color: C.ink }]}>{pick(id === 'akabe' ? L.afterAkabe : L.afterSmall, lg)}</Text>
              </View>
            ) : (
              <Pressable onPress={() => doThrow(id)} accessibilityRole="button" accessibilityLabel={`${pick(NAMES[id], lg)} ${pick(L.throw, lg).replace('{n}', String(n + 1))}`}
                style={({ pressed }) => ({ minHeight: 64, borderRadius: 18, alignItems: 'center', justifyContent: 'center', backgroundColor: C.accent, opacity: pressed ? 0.75 : 1 })}>
                <Text style={{ fontSize: fs(18), fontWeight: '800', color: C.onAccent }}>{pick(L.throw, lg).replace('{n}', String(n + 1))}</Text>
              </Pressable>
            )}
            {n > 0 && <TextBtn title={pick(L.undo, lg)} icon="rotl" onPress={() => doUndo(id)} />}
          </Card>
        );
      })}

      <Card tint={dayDone(counts, day) ? C.openTint : C.surface}>
        <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.ink }}>{pick(L.today, lg).replace('{d}', String(dayThrown(counts, day))).replace('{n}', String(list.length * 7))}</Text>
        <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.ink }}>{pick(L.total, lg).replace('{d}', String(totalThrown)).replace('{n}', String(total))}</Text>
        {dayDone(counts, day) && <Text style={[T.body, { color: C.open, fontWeight: '700' }]}>{pick(L.dayDone, lg)}</Text>}
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 44 }}>
          <Text style={[T.body, { flex: 1 }]}>{pick(L.stay13, lg)}</Text>
          <Toggle value={stay13} onChange={(v) => save(all, { stay13: v })} label={pick(L.stay13, lg)} />
        </View>
        {anyThrown && <TextBtn title={pick(L.reset, lg)} icon="refresh" onPress={reset} />}
      </Card>

      <DuaBlock d={CEMRE_TEKBIR} compact />
      <DuaBlock d={TESRIK_TEKBIR} compact />

      <SectionTitle>{pick(L.info, lg)}</SectionTitle>
      {INFO.map((x) => (
        <View key={x.tr} style={{ flexDirection: 'row', gap: 10 }}>
          <View style={{ width: 6, height: 6, borderRadius: 3, backgroundColor: C.accent, marginTop: 8 }} />
          <Text style={[T.body, { flex: 1 }]}>{pick(x, lg)}</Text>
        </View>
      ))}
      <Text style={T.muted}>{pick(L.source, lg).replace('{s}', SRC.map((s) => refText(s, lg)).join(' · '))}</Text>
      <NotReviewed />
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Btn style={{ flex: 1 }} title={pick(L.map, lg)} kind="secondary" icon="map" onPress={() => router.push('/hac-harita?yer=cemerat')} />
        <Btn style={{ flex: 1 }} title={pick(L.guide, lg)} kind="secondary" icon="list" onPress={() => router.push('/hac')} />
      </View>
    </Screen>
  );
}
