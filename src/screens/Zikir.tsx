// Zikirmatik: hazır zikirler (Arapça, okunuş, anlam) ve kendi zikirleriniz; hedef, tur sayısı, titreşim. "Namaz tesbihatı"
// 33-33-33 ve yüzüncüde kelime-i tevhidi sırayla getirir, bitince deftere kendiliğinden yazar. Diğer zikirler "Deftere
// kaydet" ile (isteğe bağlı notla) ya da gün değişince kendi gününe yazılır (services/zikirStats).
import * as Haptics from 'expo-haptics';
import { useEffect, useMemo, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import Svg, { Circle, Path } from 'react-native-svg';

import { BarChart } from '@/components/BarChart';
import { Icon } from '@/components/Icon';
import { Rosette, InkLine, InkView } from '@/components/ink';
import { Btn, Chip, ChipRow, Header, IconBtn, InkInput, NO_OUTLINE, Screen, SectionTitle, Segmented, T, TextBtn, inputFs, textDir } from '@/components/ui';
import { ZIKIR_GOALS, useZikirGoal } from '@/components/ZikirCard';
import { C, fs, fsAr, fsMax, hs } from '@/constants/theme';
import { TAHLIL, TAHLIL_MEAN, TAHLIL_TR } from '@/data/duas';
import { refText } from '@/data/refs';
import type { ML } from '@/data/sites';
import { DHIKRS, TESBIHAT_ID, TESBIHAT_REF, TESBIHAT_TOTAL, tesbihatAt } from '@/data/zikir';
import { pick, useI18n } from '@/i18n';
import { count, dateText, ltrText, num } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { confirm } from '@/services/dialog';
import { roughPath } from '@/services/ink';
import { useTheme } from '@/services/ThemeContext';
import { useNow } from '@/services/useNow';
import { usePersisted } from '@/services/usePersisted';
import { pendingZikir, settleZikir, withPending, zikirStats, zikirToday, type ZikirCounter, type ZikirEntry } from '@/services/zikirStats';

const TARGETS = [33, 99, 100, 500, 1000, 0];
const MAX_LOG = 5000;
const FEW = 10;

const stamp = () => Date.now();
/** Kullanıcının eklediği zikir (kayıt biçimi; `tr` yazdığı ad) */
type Custom = { id: string; tr: string; target: number };
type State = ZikirCounter & { current: string; targets: Record<string, number>; custom: Custom[]; tesbihat: boolean };

const L = {
  title: { tr: 'Zikirmatik', en: 'Dhikr counter', ar: 'المسبحة' },
  free: { tr: 'Serbest zikir', en: 'Free dhikr', ar: 'ذكر حر' },
  tesbihat: { tr: 'Namaz tesbihatı', en: 'After-prayer tasbih', ar: 'تسبيح بعد الصلاة' },
  tesbihatSub: { tr: 'Sıradaki zikre kendiliğinden geçer; bitince deftere yazılır.', en: 'Moves to the next phrase by itself and is saved to the log when finished.', ar: 'ينتقل إلى الذكر التالي تلقائيًا، ويُحفظ في السجل عند الانتهاء.' },
  tesbihatDone: { tr: 'Tesbihat tamam. Allah kabul etsin!', en: 'Tasbih complete. May Allah accept it!', ar: 'اكتمل التسبيح. تقبّل الله!' },
  tap: { tr: 'Saymak için dokunun', en: 'Tap to count', ar: 'اضغط للعدّ' },
  round: { tr: '{n}. tur bitti', en: 'round {n} done', ar: 'انتهت الدورة {n}' },
  target: { tr: 'Hedef', en: 'Target', ar: 'الهدف' },
  none: { tr: 'Sınırsız', en: 'No limit', ar: 'بلا حد' },
  save: { tr: 'Deftere kaydet', en: 'Save to log', ar: 'حفظ في السجل' },
  reset: { tr: 'Sıfırla', en: 'Reset', ar: 'تصفير' },
  resetMsg: { tr: 'Sayaçtaki {n} deftere yazılmadan silinir.', en: 'The {n} on the counter will be cleared without saving.', ar: 'سيُمسح العدد {n} من العدّاد دون حفظ.' },
  note: { tr: 'Not (isteğe bağlı): niyet, kimin için…', en: 'Note (optional): intention, for whom…', ar: 'ملاحظة (اختيارية): النية، لمن…' },
  log: { tr: 'Zikir defteri', en: 'Dhikr log', ar: 'سجل الأذكار' },
  empty: { tr: 'Henüz kayıt yok. Saydığınız zikir gün sonunda buraya yazılır; “Deftere kaydet” ile hemen de yazabilirsiniz.', en: 'No entries yet. What you count is written here at the end of the day; use “Save to log” to write it right away.', ar: 'لا توجد سجلات بعد. يُكتب ما تعدّه هنا في نهاية اليوم، ويمكنك حفظه فورًا بزر «حفظ في السجل».' },
  more: { tr: 'Hepsini göster ({n})', en: 'Show all ({n})', ar: 'عرض الكل ({n})' },
  todayTotal: { tr: 'Bugün toplam: {n}', en: 'Today in total: {n}', ar: 'مجموع اليوم: {n}' },
  dailyGoal: { tr: 'Günlük hedef', en: 'Daily goal', ar: 'الهدف اليومي' },
  goalOff: { tr: 'Kapalı', en: 'Off', ar: 'إيقاف' },
  goalSub: { tr: 'Ana sayfada bugünkü zikrinizle birlikte görünür.', en: 'Shown on the home screen with today’s dhikr.', ar: 'يظهر في الصفحة الرئيسية مع ذكر اليوم.' },
  add: { tr: 'Kendi zikrin', en: 'Your own', ar: 'ذكر خاص' },
  name: { tr: 'Zikir (ör. Yâ Latîf)', en: 'Dhikr (e.g. Ya Latif)', ar: 'الذكر (مثل: يا لطيف)' },
  addBtn: { tr: 'Ekle', en: 'Add', ar: 'إضافة' },
  delOwn: { tr: 'Bu zikri listeden sil', en: 'Remove this dhikr', ar: 'حذف هذا الذكر من القائمة' },
  delOwnMsg: { tr: 'Defterdeki kayıtları kalır.', en: 'Its log entries are kept.', ar: 'تبقى سجلاته محفوظة.' },
  del: { tr: 'Sil', en: 'Delete', ar: 'حذف' },
  delAsk: { tr: 'Kayıt silinsin mi?', en: 'Delete this entry?', ar: 'حذف هذا السجل؟' },
  done: { tr: 'Hedefe ulaşıldı', en: 'Target reached', ar: 'تم بلوغ الهدف' },
  stats: { tr: 'İstatistik', en: 'Statistics', ar: 'الإحصاءات' },
  sToday: { tr: 'Bugün', en: 'Today', ar: 'اليوم' },
  sWeek: { tr: 'Son 7 gün', en: 'Last 7 days', ar: 'آخر 7 أيام' },
  sMonth: { tr: 'Bu ay', en: 'This month', ar: 'هذا الشهر' },
  sStreak: { tr: 'Üst üste', en: 'In a row', ar: 'على التوالي' },
  allTime: { tr: 'Toplam: {n}', en: 'All time: {n}', ar: 'الإجمالي: {n}' },
} satisfies Record<string, ML>;

/** Defterdeki ad: hazır zikirler Türkçe adıyla yazılır (eski kayıtlarla aynı), ekranda arayüz diliyle gösterilir */
const storedName = (zid: string, custom: Custom[]) => (zid === TESBIHAT_ID ? L.tesbihat.tr : DHIKRS.find((d) => d.id === zid)?.name.tr ?? custom.find((d) => d.id === zid)?.tr ?? zid);
const shownName = (zid: string | undefined, name: string, lang: Lang) => {
  if (zid === TESBIHAT_ID) return pick(L.tesbihat, lang);
  const d = DHIKRS.find((x) => x.id === zid);
  return d ? pick(d.name, lang) : name;
};

/** `back`: yığın ekranında geri düğmesi; alt sekmede yok. */
/** Sayacın ilerleme halkası (300 birimlik çizimde) ve iç kenarındaki mürekkep teli */
const R = 117;
const INNER = roughPath('M40 150A110 110 0 1 1 260 150A110 110 0 1 1 40 150Z', 0.7, 6);

export default function Zikir({ back = true }: { back?: boolean } = {}) {
  const { t, lang, rtl } = useI18n();
  const { prefs, still } = useTheme();
  const [now] = useNow(60_000);
  const [st, setSt, stReady] = usePersisted<State>('zikir:state', { current: 'subhanallah', counts: {}, targets: {}, custom: [], tesbihat: false });
  const [log, setLog, logReady] = usePersisted<{ items: ZikirEntry[] }>('zikir:log', { items: [] });
  const [goal, setGoal] = useZikirGoal();
  const [note, setNote] = useState('');
  const [adding, setAdding] = useState(false);
  const [newName, setNewName] = useState('');
  const [finished, setFinished] = useState(false);
  const [all, setAll] = useState(false);
  const [chartW, setChartW] = useState(328);

  const own = st.custom.find((d) => d.id === st.current);
  const cur = DHIKRS.find((d) => d.id === st.current) ?? DHIKRS[0];
  const id = st.tesbihat ? TESBIHAT_ID : own ? own.id : cur.id;
  const total = st.counts[id] ?? 0;
  const tes = tesbihatAt(total);
  const target = st.tesbihat ? tes.target : st.targets[id] ?? own?.target ?? cur.target;
  // Hedef dolunca bir sonraki dokunuşa kadar dolu görünür (33/33)
  const inRound = st.tesbihat ? tes.count : target ? (total && total % target === 0 ? target : total % target) : total;
  const rounds = !st.tesbihat && target ? Math.floor(total / target) : 0;
  const full = finished || (!st.tesbihat && target > 0 && total > 0 && total % target === 0);
  const waiting = pendingZikir(st).find(([zid]) => zid === id)?.[1] ?? 0;
  const shown = st.tesbihat
    ? tes.dhikr ?? { ar: TAHLIL, name: { tr: TAHLIL_TR, en: TAHLIL_TR, ar: '' }, mean: TAHLIL_MEAN }
    : own ? { ar: '', name: { tr: own.tr, en: own.tr, ar: own.tr }, mean: { tr: '', en: '' } } : cur;

  // Gün değiştiyse önceki günden kalanlar o günün tarihiyle deftere geçer
  useEffect(() => {
    if (!stReady || !logReady) return;
    const s = settleZikir(st, now, (zid) => storedName(zid, st.custom), TESBIHAT_ID);
    if (!s) return;
    setLog({ items: [...s.items, ...log.items].slice(0, MAX_LOG) });
    setSt(s.state);
  }, [stReady, logReady, st, log.items, now, setLog, setSt]);

  const vib = (goalHit: boolean) => {
    if (!prefs.haptics) return;
    (goalHit ? Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success) : Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light)).catch(() => undefined);
  };
  /** Sayacı yazar; deftere geçmiş kısım sayının üstüne çıkmaz */
  const put = (n: number, more: Partial<State> = {}) => {
    const logged = { ...st.logged, [id]: Math.min(st.logged?.[id] ?? 0, n) };
    setSt({ counts: { ...st.counts, [id]: n }, logged, at: stamp(), ...more });
  };
  const addLog = (n: number, text: string) => {
    const at = stamp();
    if (n > 0) setLog({ items: [{ id: `${at}-${id}`, at, zid: id, name: storedName(id, st.custom), count: n, note: text }, ...log.items].slice(0, MAX_LOG) });
  };
  const bump = (d: 1 | -1) => {
    const n = Math.max(0, total + d);
    setFinished(false);
    if (st.tesbihat && n >= TESBIHAT_TOTAL) {
      addLog(n - (st.logged?.[id] ?? 0), '');
      put(0);
      setFinished(true);
      vib(true);
      return;
    }
    put(n);
    vib(d > 0 && (st.tesbihat ? n % 33 === 0 : target > 0 && n % target === 0));
  };
  const save = () => {
    addLog(waiting, note.trim());
    put(0);
    setNote('');
  };
  const reset = () => {
    const go = () => { put(0); setFinished(false); };
    if (waiting < 100) go();
    else confirm(t, pick(L.reset, lang), { message: pick(L.resetMsg, lang).replace('{n}', num(waiting, lang)), yes: pick(L.reset, lang), danger: true, onYes: go });
  };
  const addOwn = () => {
    const name = newName.trim();
    if (name) {
      const d: Custom = { id: `c${stamp()}`, tr: name, target: 100 };
      setSt({ custom: [...st.custom, d], current: d.id });
    }
    setNewName('');
    setAdding(false);
  };
  const removeOwn = () => own && confirm(t, own.tr, {
    message: pick(L.delOwnMsg, lang), yes: pick(L.del, lang), danger: true,
    onYes: () => { if (waiting) addLog(waiting, ''); setSt({ custom: st.custom.filter((x) => x.id !== own.id), current: DHIKRS[0].id, counts: { ...st.counts, [own.id]: 0 } }); },
  });

  const stats = useMemo(() => {
    const items = log.items.map((i) => ({ at: i.at, count: i.count, name: shownName(i.zid, i.name, lang) }));
    return zikirStats(withPending(items, st, now, (zid) => shownName(zid, storedName(zid, st.custom), lang)), now);
  }, [log.items, st, now, lang]);

  const size = 276;
  const circ = 2 * Math.PI * R;
  const arText = shown.ar;
  const nameText = pick(shown.name, lang);
  const meanText = lang === 'ar' ? '' : shown.mean[lang];
  return (
    <Screen style={{ gap: 14 }}>
      <Header back={back} title={pick(L.title, lang)} subtitle={pick(L.todayTotal, lang).replace('{n}', num(zikirToday(log.items, st, now), lang))} />
      <Segmented<'free' | 'tes'> value={st.tesbihat ? 'tes' : 'free'} options={[{ value: 'free', label: pick(L.free, lang) }, { value: 'tes', label: pick(L.tesbihat, lang) }]}
        onChange={(v) => { setSt({ tesbihat: v === 'tes' }); setFinished(false); }} />

      {st.tesbihat ? (
        <View style={{ flexDirection: 'row', gap: 6 }}>
          {[33, 33, 33, 1].map((n, i) => {
            const past = finished || i < tes.step;
            const on = !finished && i === tes.step;
            return (
              <InkView key={i} style={{ flex: 1, minHeight: 34, borderRadius: 10, alignItems: 'center', justifyContent: 'center', backgroundColor: past ? C.openTint : on ? C.accent : C.surface }}>
                {past ? <Icon name="check" size={16} color={C.open} width={3} /> : <Text style={{ fontSize: fs(14), fontWeight: '700', color: on ? C.onAccent : C.muted }}>{n}</Text>}
              </InkView>
            );
          })}
        </View>
      ) : (
        <ChipRow>
          {DHIKRS.map((d) => <Chip key={d.id} label={pick(d.name, lang)} active={id === d.id} onPress={() => setSt({ current: d.id })} />)}
          {st.custom.map((d) => <Chip key={d.id} label={d.tr} active={id === d.id} onPress={() => setSt({ current: d.id })} />)}
          <Chip label={`+ ${pick(L.add, lang)}`} onPress={() => setAdding(true)} />
        </ChipRow>
      )}
      {adding && !st.tesbihat && (
        <View style={{ flexDirection: 'row', gap: 8, alignItems: 'center' }}>
          <Field value={newName} onChange={setNewName} hint={pick(L.name, lang)} rtl={rtl} onSubmit={addOwn} autoFocus style={{ flex: 1, minWidth: 0 }} />
          <Btn title={pick(L.addBtn, lang)} onPress={addOwn} />
        </View>
      )}

      <View style={{ alignItems: 'center', gap: 4 }}>
        {arText ? <Text style={{ fontSize: fsAr(tes.step === 3 && st.tesbihat ? 24 : 30), lineHeight: fsAr(tes.step === 3 && st.tesbihat ? 44 : 52), color: C.ink, textAlign: 'center', writingDirection: 'rtl' }}>{arText}</Text> : null}
        {lang !== 'ar' || !arText ? <Text style={{ ...hs(16), color: C.ink, textAlign: 'center' }}>{nameText}</Text> : null}
        {meanText ? <Text style={[T.muted, { textAlign: 'center' }]}>{meanText}</Text> : null}
      </View>

      {/* Sayaç: dairenin her yerine dokunulabilir */}
      <Pressable onPress={() => bump(1)} accessibilityRole="button" accessibilityLabel={`${nameText || arText}, ${total}`} accessibilityHint={pick(L.tap, lang)}
        style={({ pressed }) => ({ alignSelf: 'center', width: size, height: size, alignItems: 'center', justifyContent: 'center', transform: [{ scale: pressed && !still ? 0.985 : 1 }] })}>
        <Svg width={size} height={size} viewBox="0 0 300 300" style={{ position: 'absolute' }}>
          <Rosette />
          <Circle cx={150} cy={150} r={R} fill="none" stroke={C.accentTint} strokeWidth={11} />
          {target > 0 && inRound > 0 && <Circle cx={150} cy={150} r={R} fill="none" stroke={C.accent} strokeWidth={11} strokeLinecap="round"
            strokeDasharray={`${circ * Math.min(1, inRound / target)} ${circ}`} rotation={-90} origin="150, 150" />}
          <Path d={INNER} fill="none" stroke={C.line} strokeWidth={1.1} />
        </Svg>
        {/* Halkanın içinde kalsın: çok basamaklı sayı ve büyük yazı küçülür */}
        <Text style={{ fontSize: fsMax(64, Math.min(90, (size * 1.1) / num(inRound, lang).length)), fontWeight: '700', color: C.ink, fontVariant: ['tabular-nums'] }}>{num(inRound, lang)}</Text>
        <Text style={[T.muted, { maxWidth: 156, fontSize: fsMax(13, 18), textAlign: 'center' }]}>{target && total ? `/ ${num(target, lang)}` : pick(L.tap, lang)}</Text>
        {full && !st.tesbihat && <Text style={{ ...hs(15), color: C.open, marginTop: 4 }}>{rounds > 1 ? pick(L.round, lang).replace('{n}', num(rounds, lang)) : pick(L.done, lang)}</Text>}
        {!full && rounds > 0 && <Text style={[T.muted, { marginTop: 4 }]}>{pick(L.round, lang).replace('{n}', num(rounds, lang))}</Text>}
      </Pressable>
      {finished && <Text style={{ ...hs(15.5), color: C.open, textAlign: 'center' }}>{pick(L.tesbihatDone, lang)}</Text>}

      <View style={{ flexDirection: 'row', gap: 10, justifyContent: 'center' }}>
        <Btn title={ltrText('−1')} kind="secondary" disabled={!total} onPress={() => bump(-1)} style={{ minWidth: 72 }} />
        <Btn title={pick(L.reset, lang)} kind="secondary" disabled={!total} onPress={reset} />
      </View>
      {own && !st.tesbihat && <TextBtn title={pick(L.delOwn, lang)} icon="trash" onPress={removeOwn} />}

      {st.tesbihat ? (
        <View style={{ gap: 2 }}>
          <Text style={[T.muted, { textAlign: 'center' }]}>{pick(L.tesbihatSub, lang)}</Text>
          <Text style={[T.small, { textAlign: 'center' }]}>{refText(TESBIHAT_REF, lang)}</Text>
        </View>
      ) : (
        <>
          <SectionTitle>{pick(L.target, lang)}</SectionTitle>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            {TARGETS.map((n) => <Chip key={n} label={n ? num(n, lang) : pick(L.none, lang)} active={n === target} onPress={() => setSt({ targets: { ...st.targets, [id]: n } })} />)}
          </View>
          <Field value={note} onChange={setNote} hint={pick(L.note, lang)} rtl={rtl} />
          <Btn title={pick(L.save, lang)} icon="bookmark" onPress={save} disabled={!waiting} />
        </>
      )}

      <SectionTitle>{pick(L.dailyGoal, lang)}</SectionTitle>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {ZIKIR_GOALS.map((g) => <Chip key={g} label={g ? num(g, lang) : pick(L.goalOff, lang)} active={goal === g} onPress={() => setGoal(g)} />)}
      </View>
      <Text style={T.muted}>{pick(L.goalSub, lang)}</Text>

      {stats.all > 0 && (
        <>
          <SectionTitle>{pick(L.stats, lang)}</SectionTitle>
          {[[{ k: L.sToday, v: num(stats.today, lang) }, { k: L.sWeek, v: num(stats.weekTotal, lang) }], [{ k: L.sMonth, v: num(stats.month, lang) }, { k: L.sStreak, v: count(stats.streak, 'day', lang) }]].map((row, i) => (
            <View key={i} style={{ flexDirection: 'row', gap: 8 }}>
              {row.map((x) => (
                <InkView key={x.k.tr} style={{ flex: 1, padding: 12, borderRadius: 14, backgroundColor: C.surface, gap: 2 }}>
                  <Text style={{ fontSize: fs(19), fontWeight: '800', color: C.ink }}>{x.v}</Text>
                  <Text style={T.muted}>{pick(x.k, lang)}</Text>
                </InkView>
              ))}
            </View>
          ))}
          <View onLayout={(e) => setChartW(Math.round(e.nativeEvent.layout.width))}>
            <BarChart width={chartW} label={pick(L.sWeek, lang)} data={stats.week.map((d) => ({ label: dateText(d.date, lang, { weekday: lang === 'ar' ? 'narrow' : 'short' }), value: d.value }))} />
          </View>
          {stats.top.map((x) => (
            <View key={x.name} style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Text style={[T.body, { flex: 1 }]}>{x.name}</Text>
              <View style={{ width: `${Math.max(4, (x.count / stats.top[0].count) * 35)}%`, height: 8, borderRadius: 4, backgroundColor: C.accent, opacity: 0.7 }} />
              <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.ink, minWidth: 56, textAlign: 'center' }}>{num(x.count, lang)}</Text>
            </View>
          ))}
          <Text style={T.muted}>{pick(L.allTime, lang).replace('{n}', num(stats.all, lang))}</Text>
        </>
      )}

      <SectionTitle>{pick(L.log, lang)}</SectionTitle>
      {log.items.length === 0 ? <Text style={T.muted}>{pick(L.empty, lang)}</Text> : log.items.slice(0, all ? 300 : FEW).map((i) => {
        const name = shownName(i.zid, i.name, lang);
        return (
          <View key={i.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 6 }}>
            <View style={{ flex: 1, gap: 2 }}>
              <Text style={{ ...hs(15), color: C.ink }}>{name} · {num(i.count, lang)}</Text>
              <Text style={T.muted}>{dateText(i.at, lang, { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })}{i.note ? ` · ${i.note}` : ''}</Text>
            </View>
            <IconBtn name="trash" label={`${pick(L.del, lang)}: ${name}`} tint="transparent" color={C.muted}
              onPress={() => confirm(t, pick(L.delAsk, lang), { message: `${name} · ${num(i.count, lang)}`, yes: pick(L.del, lang), danger: true, onYes: () => setLog({ items: log.items.filter((x) => x.id !== i.id) }) })} />
            <InkLine at="bottom" />
          </View>
        );
      })}
      {!all && log.items.length > FEW && <TextBtn title={pick(L.more, lang).replace('{n}', num(log.items.length, lang))} onPress={() => setAll(true)} color={C.accent} />}
    </Screen>
  );
}

function Field({ value, onChange, hint, rtl, onSubmit, autoFocus, style }: { value: string; onChange: (v: string) => void; hint: string; rtl: boolean; onSubmit?: () => void; autoFocus?: boolean; style?: object }) {
  return (
    <InkInput value={value} onChangeText={onChange} placeholder={hint} placeholderTextColor={C.muted} accessibilityLabel={hint} maxLength={120} onSubmitEditing={onSubmit} autoFocus={autoFocus}
      style={[{ minHeight: 48, borderRadius: 14, backgroundColor: C.surface, paddingHorizontal: 14, fontSize: inputFs(), color: C.ink, textAlign: textDir(rtl).textAlign }, NO_OUTLINE, style]} />
  );
}
