// Sa'y sayacı: Safâ–Merve arası 7 şavt. Mes'a'daysanız GPS ile kendiliğinden sayar, her zaman elle düzeltilebilir.
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Haptics from 'expo-haptics';
import { router } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Platform, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Svg, { Circle, G, Line, Path, Text as SvgText } from 'react-native-svg';

import { AutoCount, CheckLine, CountRow, CounterHeader, FeedPill, LockScreen, PocketHint, PreviewBtn, READY, VoiceGuide } from '@/components/CounterParts';
import { DuaBlock } from '@/components/DuaBlock';
import { Icon } from '@/components/Icon';
import { NeedLocation } from '@/components/NeedLocation';
import { SVG_FONT } from '@/components/SvgPrims';
import { InkView } from '@/components/ink';
import { Btn, Card, SectionTitle, Segmented, T } from '@/components/ui';
import { C, fs, hs } from '@/constants/theme';
import type { TawafType } from '@/data/tawaf';
import { SAFA_AYAH, SAFA_DHIKR, SAY_BETWEEN, UMRE_STEPS, type T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import {
  MASA_LENGTH, SAY_TOTAL, adjustSay, initialSay, lapDirection, startSayManual, stepSay, type SayEvent, type SayFix, type SayState,
} from '@/services/say';
import { framePath, markPath, roughPath, washPath } from '@/services/ink';
import { useSayFeed } from '@/services/sayFeed';
import { saveItem } from '@/services/storage';
import { markUmreStep } from '@/services/umreProgress';
import { usePersisted } from '@/services/usePersisted';
import { isSeen, useSteadyCount } from '@/services/useSteadyCount';
import { duaSpeech, sayFirst, sayNext, stopVoice, type SpeechItem } from '@/services/voice';
import { useAwake } from '@/services/useAwake';

type Lang = 'tr' | 'en' | 'ar';
type Phase = 'prep' | 'active' | 'done';
/** Umrenin sa'yinden sonra tıraş olunur; haccın sa'yinde sıradaki adım hac rehberindedir */
type Kind = 'umre' | 'hac';

const L = {
  title: { tr: 'Sa’y sayacı', en: 'Sa‘y counter', ar: 'عدّاد السعي' },
  sub: { tr: 'Safâ ile Merve arası · 7 şavt', en: 'Between Safa and Marwah · 7 trips', ar: 'بين الصفا والمروة · 7 أشواط' },
  kind: { tr: 'Hangi sa’y', en: 'Which sa‘y', ar: 'أي سعي' },
  umre: { tr: 'Umre', en: 'Umrah', ar: 'العمرة' },
  hac: { tr: 'Hac', en: 'Hajj', ar: 'الحج' },
  safa: { tr: 'Safâ', en: 'Safa', ar: 'الصفا' },
  marwa: { tr: 'Merve', en: 'Marwah', ar: 'المروة' },
  prep: { tr: 'Sa’ye hazırlık', en: 'Before you start', ar: 'قبل البدء' },
  p1: { tr: 'Sa’y, tavaftan sonra yapılır ve Safâ’dan başlar. Safâ’dan Merve’ye gidiş bir şavt, Merve’den Safâ’ya dönüş bir şavttır; yedinci şavt Merve’de biter.', en: 'Sa‘y follows tawaf and starts at Safa. Safa to Marwah is one trip, Marwah back to Safa is another; the seventh ends at Marwah.', ar: 'السعي بعد الطواف ويبدأ من الصفا؛ الذهاب إلى المروة شوط والعودة شوط، وينتهي السابع بالمروة.' },
  p2: { tr: 'Yeşil ışıklarla işaretli bölümde erkekler hafifçe koşar; kadınlar normal yürür. Ara vermek ve tekerlekli sandalye kullanmak caizdir.', en: 'In the green-lit section men jog lightly; women walk normally. Resting and using a wheelchair are allowed.', ar: 'في الجزء المحدد بالأضواء الخضراء يهرول الرجال، وتمشي النساء مشيًا معتادًا. ويجوز التوقف للراحة واستعمال الكرسي المتحرك.' },
  begin: { tr: 'Sa’ye başla', en: 'Start sa‘y', ar: 'ابدأ السعي' },
  waiting: { tr: 'Safâ’dan Merve’ye yürümeye başlayınca sayım kendiliğinden başlar.', en: 'Counting starts automatically when you walk from Safa toward Marwah.', ar: 'يبدأ العدّ تلقائيًا عند المشي من الصفا نحو المروة.' },
  atSafa: { tr: 'Safâ’dayım, başlat', en: 'I’m at Safa, start', ar: 'أنا على الصفا، ابدأ' },
  wrong: { tr: 'Merve’den Safâ’ya yürüyorsunuz: sa’y Safâ’dan başlar, bu yol sayılmaz. Safâ’ya varınca oradan başlayın.', en: 'You are walking from Marwah to Safa: sa‘y starts at Safa, so this trip does not count. Start again from Safa.', ar: 'أنت تمشي من المروة إلى الصفا؛ السعي يبدأ من الصفا فلا يُحتسب هذا الشوط.' },
  plusOne: { tr: 'Şavtı tamamladım', en: 'Trip completed', ar: 'أتممت الشوط' },
  countNote: { tr: 'Mes’a kapalı ve çok katlı olduğu için GPS zayıf olabilir. Şüphede az olanı esas alın; sayacı her zaman elle düzeltebilirsiniz.', en: 'GPS can be weak in the covered, multi-level Mas‘a. When in doubt take the lower number; you can always correct the counter.', ar: 'قد يضعف GPS في المسعى لأنه مسقوف ومتعدد الأدوار. عند الشك ابنِ على الأقل؛ ويمكنك تصحيح العدد يدويًا في أي وقت.' },
  atEnd: { tr: 'Tepede, Kâbe’ye dönerek', en: 'On the hill, facing the Kaaba', ar: 'على الجبل مستقبل الكعبة' },
  between: { tr: 'Yolda', en: 'On the way', ar: 'في الطريق' },
  free: { tr: 'Dilediğiniz duayı kendi dilinizde de yapabilirsiniz.', en: 'You may also make any du‘a in your own language.', ar: 'ادعُ بما شئت ولو بلغتك.' },
  done: { tr: 'Sa’yiniz tamamlandı', en: 'Your sa‘y is complete', ar: 'تمّ سعيك' },
  demoDone: { tr: 'Önizleme bitti', en: 'Preview finished', ar: 'انتهت المعاينة' },
  accept: { tr: 'Allah kabul etsin.', en: 'May Allah accept it.', ar: 'تقبّل الله منك.' },
  next: { tr: 'Sıradaki adım: tıraş ya da saç kısaltma', en: 'Next: shaving or shortening the hair', ar: 'الخطوة التالية: الحلق أو التقصير' },
  nextHac: { tr: 'Haccın sıradaki adımı için hac rehberine bakın.', en: 'See the Hajj guide for your next step.', ar: 'انظر الخطوة التالية في دليل الحج.' },
  guide: { tr: 'Umre rehberi', en: 'Umrah guide', ar: 'دليل العمرة' },
  guideHac: { tr: 'Hac rehberi', en: 'Hajj guide', ar: 'دليل الحج' },
  again: { tr: 'Yeni sa’y', en: 'New sa‘y', ar: 'سعي جديد' },
  away: { tr: 'Mes’a’da değilsiniz', en: 'You are not in the Mas‘a', ar: 'لست في المسعى' },
  awayHelp: { tr: 'Safâ ile Merve arasında değilsiniz; şavtlar kendiliğinden sayılmaz. Nasıl çalıştığını görmek için önizlemeyi açın ya da elle sayın.', en: 'You are not between Safa and Marwah, so trips are not counted automatically. Open the preview to see how it works, or count by hand.', ar: 'لست بين الصفا والمروة، فلا تُعدّ الأشواط تلقائيًا. افتح المعاينة لترى كيف يعمل العدّاد، أو عُدّ يدويًا.' },
  why: { tr: 'İzin verirseniz şavtlar kendiliğinden sayılır; vermezseniz elle sayabilirsiniz.', en: 'With permission trips are counted automatically; without it you can count by hand.', ar: 'بالإذن تُعدّ الأشواط تلقائيًا، وبدونه يمكنك العدّ يدويًا.' },
  gShortSub: { tr: 'Yalnız şavt sayısı ve yön.', en: 'Only the trip number and direction.', ar: 'رقم الشوط والاتجاه فقط.' },
  gFullSub: { tr: 'Şavt sayısı, tepede Safâ/Merve zikri ve yolun ortasında dua. Kulaklıkla kullanın.', en: 'Trip number, the dhikr on the hills and a du‘a midway. Use earphones.', ar: 'رقم الشوط، وذكر الصفا والمروة على الجبل، ودعاء في منتصف الطريق. استخدم السماعات.' },
  resumed: { tr: 'Yarım kalan sa’y geri yüklendi', en: 'Unfinished sa‘y restored', ar: 'تمت استعادة السعي غير المكتمل' },
  of: { tr: 'tamamlandı', en: 'completed', ar: 'مكتملة' },
} satisfies Record<string, T3>;

const ORD: Record<Lang, string[]> = {
  tr: ['Birinci', 'İkinci', 'Üçüncü', 'Dördüncü', 'Beşinci', 'Altıncı', 'Yedinci'],
  en: ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh'],
  ar: ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع'],
};
const endName = (to: 'safa' | 'marwa', lg: Lang) => pick(to === 'safa' ? L.safa : L.marwa, lg);
function announce(e: SayEvent, lg: Lang): string {
  if (e.type === 'start') return lg === 'en' ? 'Sa‘y started. First trip, to Marwah.' : lg === 'ar' ? 'بدأ السعي. الشوط الأول إلى المروة.' : 'Sa’y başladı. Birinci şavt, Merve’ye.';
  if (e.type === 'wrongStart') return pick(L.wrong, lg);
  if (e.type === 'done') return lg === 'en' ? 'Seven trips complete. May Allah accept it.' : lg === 'ar' ? 'تمت الأشواط السبعة. تقبّل الله منك.' : 'Yedi şavt tamamlandı. Allah kabul etsin.';
  const n = e.laps;
  const to = n % 2 === 0 ? 'marwa' : 'safa';
  if (lg === 'en') return `${ORD.en[n - 1]} trip complete. ${ORD.en[n]} trip, to ${endName(to, 'en')}.`;
  if (lg === 'ar') return `انتهى الشوط ${ORD.ar[n - 1]}. الشوط ${ORD.ar[n]} إلى ${endName(to, 'ar')}.`;
  return `${ORD.tr[n - 1]} şavt tamamlandı. ${ORD.tr[n]} şavt, ${to === 'safa' ? 'Safâ’ya' : 'Merve’ye'}.`;
}
/** "Safâ → Merve"; Arapçada satır sağdan aktığı için ok sola bakar */
const routeText = (toMarwa: boolean, lg: Lang) => {
  const [a, b] = toMarwa ? [L.safa, L.marwa] : [L.marwa, L.safa];
  return `${pick(a, lg)} ${lg === 'ar' ? '←' : '→'} ${pick(b, lg)}`;
};
/** Sayım sürerken kilit ekranında ve bildirimlerde (Android) */
function noteOf(st: SayState, lg: Lang) {
  if (st.laps >= SAY_TOTAL) return { title: pick(L.done, lg), body: pick(L.accept, lg) };
  if (!st.started) return { title: pick(L.title, lg), body: pick(L.waiting, lg) };
  const n = st.laps + 1;
  const way = routeText(lapDirection(st.laps) === 'toMarwa', lg);
  return {
    title: lg === 'tr' ? `Sa’y: ${n}. şavt, ${way}` : lg === 'ar' ? `السعي: الشوط ${ORD.ar[n - 1]}، ${way}` : `Sa‘y: trip ${n}, ${way}`,
    body: `${st.laps}/7 ${pick(L.of, lg)}`,
  };
}
const haptic = (done: boolean) => {
  if (Platform.OS === 'web') return;
  (done ? Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success) : Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy)).catch(() => undefined);
};
const SAVE_KEY = 'say:session';
const now = () => Date.now();

export default function SayScreen() {
  useAwake();
  const { lang } = useI18n();
  const lg = lang as Lang;
  const insets = useSafeAreaInsets();
  const [prefs, setPrefs] = usePersisted('say:prefs', { voice: true, auto: true, guide: 'full' as 'short' | 'full' });
  // Az önce hangi tavaf yapıldıysa sa'y de onundur; kullanıcı değiştirebilir
  const [tawaf] = usePersisted('tawaf:prefs', { type: 'umre' as TawafType });
  const [picked, setPicked] = useState<Kind | null>(null);
  const kind: Kind = picked ?? (tawaf.type === 'kudum' || tawaf.type === 'ziyaret' ? 'hac' : 'umre');
  const [phase, setPhase] = useState<Phase>('prep');
  const [st, setSt] = useState<SayState>(initialSay);
  const [fix, setFix] = useState<SayFix | null>(null);
  const [locked, setLocked] = useState(false);
  const [resumed, setResumed] = useState(false);
  const [forceDemo, setForceDemo] = useState(false);
  const [width, setWidth] = useState(360);

  const stRef = useRef(st);
  const fixRef = useRef<SayFix | null>(null);
  const phaseRef = useRef(phase);
  const prefsRef = useRef(prefs);
  const lgRef = useRef(lg);
  const midSaid = useRef(false);
  const autoAt = useRef(0);
  const umrah = useRef(false);
  const demoRef = useRef(false);
  // Önizleme ve haccın sa'yi Umre rehberinde adım işaretlemez
  useEffect(() => { phaseRef.current = phase; prefsRef.current = prefs; lgRef.current = lg; umrah.current = kind === 'umre' && !forceDemo; demoRef.current = forceDemo; });

  const speak = (items: SpeechItem[], say = sayNext) => { if (prefsRef.current.voice) say(items); };
  const onEvents = (events: SayEvent[]) => {
    for (const e of events) {
      if (e.type !== 'wrongStart') haptic(e.type === 'done');
      // Ayrıntılı rehber: tepeye varınca (şavt bitişi) Safâ/Merve zikri de okunur
      const atHill = (e.type === 'lap' || e.type === 'done') && prefsRef.current.guide === 'full';
      speak([{ kind: 'speak', text: announce(e, lgRef.current), lang: lgRef.current }, ...(atHill ? duaSpeech(SAFA_DHIKR) : [])], sayFirst);
      midSaid.current = false;
      if (e.type === 'done') { setPhase('done'); if (umrah.current) markUmreStep('say').catch(() => undefined); }
    }
  };
  const onFix = (f: SayFix) => {
    if (f.acc < 80) {
      fixRef.current = f;
      if (isSeen()) setFix(f);
    }
    if (phaseRef.current !== 'active') return;
    const prev = stRef.current;
    const res = stepSay(prev, f);
    let next = res.st;
    let events = res.events;
    if (!prefsRef.current.auto && prev.started) {
      // Elle sayımda şavtı yalnız düğme artırır; konum yine çizim için izlenir
      next = { ...next, laps: prev.laps, toward: prev.toward, lastLapT: prev.lastLapT };
      events = [];
    }
    stRef.current = next;
    if (!demoRef.current && events.some((e) => e.type === 'lap')) autoAt.current = now();
    if (isSeen() || events.length) setSt(next);
    onEvents(events);
    // Yolun ortasında bir kez "Rabbiğfir verham" (ayrıntılı rehber)
    if (next.started && next.s !== undefined && !midSaid.current && prefsRef.current.guide === 'full' && Math.abs(next.s - MASA_LENGTH / 2) < 40) {
      midSaid.current = true;
      speak(duaSpeech(SAY_BETWEEN));
    }
  };
  const { denied, source } = useSayFeed({ walking: phase === 'active', speed: 6, forceDemo, onFix });
  const demo = source === 'demo';
  const away = source === 'away';
  const live = phase === 'active' && (source === 'gps' || source === 'weak');
  const steady = useSteadyCount(live, noteOf(st, lg), () => { setFix(fixRef.current); setSt(stRef.current); });

  // Yarım kalan sa'yi geri yükle (3 saate kadar)
  useEffect(() => {
    AsyncStorage.getItem(SAVE_KEY).then((raw) => {
      if (!raw) return;
      const s = JSON.parse(raw) as { phase: Phase; laps: number; t: number };
      if (s.phase === 'active' && now() - s.t < 3 * 3600e3 && s.laps > 0) {
        const x = adjustSay({ ...startSayManual(initialSay()), laps: s.laps - 1 }, 1);
        stRef.current = x;
        setSt(x);
        setPhase('active');
        setResumed(true);
      }
    }).catch(() => undefined);
    return () => { stopVoice(); };
  }, []);
  useEffect(() => {
    // Önizlemenin şavtları kaydedilmez: sonra gerçek sa'y gibi geri yükleniyordu (0.28.0)
    if (!forceDemo) saveItem(SAVE_KEY, JSON.stringify({ phase, laps: st.laps, t: now() }));
  }, [phase, st.laps, forceDemo]);

  const begin = () => { stRef.current = initialSay(); setSt(stRef.current); setPhase('active'); setResumed(false); };
  const manualStart = () => { const x = startSayManual(stRef.current, fix?.t ?? 0); stRef.current = x; setSt(x); onEvents([{ type: 'start' }]); };
  const bump = (d: 1 | -1) => {
    const x = adjustSay(stRef.current, d, fix?.t ?? 0);
    stRef.current = x;
    autoAt.current = 0;
    setSt(x);
    if (d > 0) onEvents([x.laps >= SAY_TOTAL ? { type: 'done' } : { type: 'lap', laps: x.laps }]);
  };
  const reset = () => { stopVoice(); autoAt.current = 0; stRef.current = initialSay(); setSt(stRef.current); setPhase('prep'); };
  /** Önizleme sıfırdan başlar ve kapanınca sayacı temizler: örnek şavtlar gerçek sayıma karışmaz */
  const preview = () => {
    reset();
    fixRef.current = null;
    setFix(null);
    setResumed(false);
    setForceDemo(!demo);
    if (!demo) setPhase('active');
  };

  const sNow = st.s;
  const nearEnd = sNow === undefined || sNow < 45 || sNow > MASA_LENGTH - 45;
  const current = Math.min(SAY_TOTAL, st.laps + 1);
  const dirNow = lapDirection(st.laps);
  const tiras = UMRE_STEPS.find((x) => x.id === 'tiras')!;

  return (
    <View style={{ flex: 1 }}>
      <CounterHeader title={pick(L.title, lg)} sub={pick(L.sub, lg)} voice={prefs.voice} onVoice={(voice) => setPrefs({ voice })} onLock={() => setLocked(true)} />

      <View onLayout={(e) => setWidth(Math.round(e.nativeEvent.layout.width))} style={{ paddingHorizontal: 12, gap: 8 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8, minHeight: 44 }}>
          <FeedPill source={source} denied={denied} quality={st.quality} acc={fix?.acc} away={pick(L.away, lg)} style={{ flexShrink: 1 }} />
          {(demo || (phase === 'prep' && (away || denied))) && <PreviewBtn on={demo} onPress={preview} />}
        </View>
        <MasaBar width={width - 24} s={phase === 'prep' ? undefined : sNow} toward={st.started ? st.toward : undefined} lg={lg} />
      </View>

      <ScrollView key={`${phase}-${st.started}`} contentContainerStyle={{ padding: 16, gap: 12, paddingBottom: insets.bottom + 24 }}>
        {phase === 'prep' && (
          <>
            {denied ? <NeedLocation denied why={pick(L.why, lg)} /> : away ? <Card tint={C.surface}><Text style={T.body}>{pick(L.awayHelp, lg)}</Text></Card> : null}
            <SectionTitle>{pick(L.kind, lg)}</SectionTitle>
            <Segmented<Kind> value={kind} onChange={setPicked} options={[{ value: 'umre', label: pick(L.umre, lg) }, { value: 'hac', label: pick(L.hac, lg) }]} />
            <Text style={T.h2}>{pick(L.prep, lg)}</Text>
            <Text style={T.body}>{pick(L.p1, lg)}</Text>
            <Text style={T.body}>{pick(L.p2, lg)}</Text>
            <DuaBlock d={SAFA_AYAH} compact />
            <VoiceGuide prefs={prefs} onChange={setPrefs} shortSub={pick(L.gShortSub, lg)} fullSub={pick(L.gFullSub, lg)} />
            <Btn title={pick(L.begin, lg)} icon="walk" onPress={begin} />
          </>
        )}

        {phase === 'active' && (
          <>
            {resumed && <Text style={[T.muted, { color: C.open }]}>{pick(L.resumed, lg)}</Text>}
            <View style={{ gap: 10 }}>
              <View style={{ flexDirection: 'row', alignItems: 'baseline', gap: 10, flexWrap: 'wrap' }}>
                <Text style={{ ...hs(27), color: C.ink }}>
                  {st.started ? (lg === 'tr' ? `${current}. şavt` : lg === 'ar' ? `الشوط ${ORD.ar[current - 1]}` : `Trip ${current}`) : pick(READY, lg)}
                </Text>
                {st.started && (
                  <Text style={{ ...hs(15), color: C.accent }}>
                    {routeText(dirNow === 'toMarwa', lg)}
                  </Text>
                )}
                <Text style={T.muted}>{st.laps}/7 {pick(L.of, lg)}</Text>
              </View>
              <View accessible style={{ flexDirection: 'row', gap: 6 }} accessibilityLabel={`${st.laps}/7`}>
                {Array.from({ length: SAY_TOTAL }, (_, i) => {
                  const done = i < st.laps;
                  const isNow = st.started && i === st.laps;
                  return (
                    <InkView key={i} style={{ flex: 1, minHeight: 40, borderRadius: 8, alignItems: 'center', justifyContent: 'center', gap: 1, backgroundColor: done ? C.fill : isNow ? C.accentTint : C.surface, borderWidth: isNow ? 2 : 0, borderColor: C.route }}>
                      <Text style={{ fontSize: fs(13), fontWeight: '700', color: done ? C.onAccent : isNow ? C.accent : C.muted }}>{i + 1}</Text>
                      <Text style={{ fontSize: fs(10), color: done ? C.onAccent : C.muted }}>{i % 2 === 0 ? '→' : '←'}</Text>
                    </InkView>
                  );
                })}
              </View>
            </View>
            {st.started && <CountRow label={pick(L.plusOne, lg)} main={!prefs.auto || st.quality !== 'good' || demo} laps={st.laps} autoAt={autoAt} onBump={bump} />}
            {live && <PocketHint steady={steady} />}
            {!st.started && (
              <Card tint={C.accentTint} style={{ gap: 10 }}>
                <Text style={T.body}>{pick(L.waiting, lg)}</Text>
                <Btn title={pick(L.atSafa, lg)} icon="flag" onPress={manualStart} />
              </Card>
            )}
            {st.wrongStart && !st.started && (
              <Card tint={C.limitedTint}><Text style={[T.body, { color: C.limited }]}>{pick(L.wrong, lg)}</Text></Card>
            )}
            <SectionTitle>{pick(nearEnd ? L.atEnd : L.between, lg)}</SectionTitle>
            {nearEnd ? <DuaBlock d={SAFA_DHIKR} compact /> : <DuaBlock d={SAY_BETWEEN} compact tint={C.surface} />}
            <Text style={T.muted}>{pick(L.free, lg)}</Text>
            {st.started && (
              <View style={{ gap: 8 }}>
                <AutoCount value={prefs.auto} onChange={(auto) => setPrefs({ auto })} />
                <Text style={T.muted}>{pick(L.countNote, lg)}</Text>
              </View>
            )}
          </>
        )}

        {phase === 'done' && (
          <>
            <Card tint={C.openTint} style={{ alignItems: 'center', gap: 6, paddingVertical: 18 }}>
              <InkView style={{ width: 48, height: 48, borderRadius: 24, backgroundColor: C.open, alignItems: 'center', justifyContent: 'center' }}>
                <Icon name="check" size={26} color={C.onStatus} width={3} />
              </InkView>
              <Text style={[T.h2, { textAlign: 'center' }]}>{pick(demo ? L.demoDone : L.done, lg)}</Text>
              {!demo && <Text style={T.body}>{pick(L.accept, lg)}</Text>}
            </Card>
            {kind === 'umre' ? (
              <>
                <SectionTitle>{pick(L.next, lg)}</SectionTitle>
                {tiras.todo.map((x) => <CheckLine key={x.tr}>{pick(x, lg)}</CheckLine>)}
              </>
            ) : <Text style={T.body}>{pick(L.nextHac, lg)}</Text>}
            <Btn title={pick(kind === 'umre' ? L.guide : L.guideHac, lg)} icon="list" onPress={() => router.push(kind === 'umre' ? '/umre' : '/hac')} />
            {!demo && <Btn title={pick(L.again, lg)} kind="secondary" onPress={reset} />}
          </>
        )}
      </ScrollView>

      {locked && (
        <LockScreen steady={steady} big={phase === 'done' ? '✓' : st.started ? String(current) : '—'} onUnlock={() => setLocked(false)}
          line={phase === 'done' ? pick(L.done, lg) : st.started ? routeText(dirNow === 'toMarwa', lg) : pick(L.title, lg)} />
      )}
    </View>
  );
}

/** Safâ ve Merve: kaya tepeciği (boyası ve kalem çizgileri), merkezi yolun ucunda */
const HILL = {
  wash: roughPath('M-31 16Q-24 -4 -15 -12Q-8 -25 1 -24Q11 -23 16 -10Q25 -3 31 16Z', 1.4, 5),
  line: roughPath('M-30 16Q-24 -4 -15 -12Q-8 -25 1 -24Q11 -23 16 -10Q25 -3 30 16M-15 -12Q-10 -8 -12 -1M1 -24Q-2 -16 4 -12M16 -10Q11 -6 14 0', 0.8, 8),
};
/** Mes'a şeridi: solda Safâ, sağda Merve; konum noktası ve gidilen yön. */
function MasaBar({ width, s, toward, lg }: { width: number; s?: number; toward?: 'safa' | 'marwa'; lg: Lang }) {
  const h = 104;
  const x0 = 44;
  const x1 = width - 44;
  const y = 50;
  const pos = s === undefined ? undefined : x0 + ((x1 - x0) * Math.max(0, Math.min(MASA_LENGTH, s))) / MASA_LENGTH;
  const road = markPath(x1 - x0 + 16, 16, 7, 8);
  return (
    <Svg width={width} height={h}>
      <Path d={washPath(width, h - 8, 18, 3)} transform="translate(0 4)" fill={C.card} />
      <Path d={framePath(width, h - 8, 18, 3, 1.3)} transform="translate(0 4)" fill={C.lineSoft} />
      {[x0, x1].map((cx) => (
        <G key={cx} transform={`translate(${cx} ${y})`}>
          <Path d={HILL.wash} fill={C.limitedTint} />
          <Path d={HILL.line} fill="none" stroke={C.line} strokeWidth={1.4} strokeLinecap="round" strokeLinejoin="round" />
        </G>
      ))}
      <Path d={road} transform={`translate(${x0 - 8} ${y - 8})`} fill={C.mark} />
      <Path d={framePath(x1 - x0 + 16, 16, 8, 7, 1.2)} transform={`translate(${x0 - 8} ${y - 8})`} fill={C.line} />
      {Array.from({ length: 9 }, (_, i) => {
        const x = x0 + ((x1 - x0) * (i + 1)) / 10;
        return <Line key={i} x1={x} y1={y - 2.5} x2={x + (i % 2 ? 0.8 : -0.8)} y2={y + 3} stroke={C.line} strokeWidth={1.1} strokeLinecap="round" opacity={0.7} />;
      })}
      <SvgText x={x0} y={y + 34} fontSize={13} fontWeight="700" fill={C.ink} textAnchor="middle" fontFamily={SVG_FONT}>{pick(L.safa, lg)}</SvgText>
      <SvgText x={x1} y={y + 34} fontSize={13} fontWeight="700" fill={C.ink} textAnchor="middle" fontFamily={SVG_FONT}>{pick(L.marwa, lg)}</SvgText>
      <SvgText x={(x0 + x1) / 2} y={y + 34} fontSize={11} fill={C.muted} textAnchor="middle" fontFamily={SVG_FONT}>{`≈\u00a0${distance(MASA_LENGTH, lg)}`}</SvgText>
      {pos !== undefined && (
        <G>
          {toward && (
            <Path d={toward === 'marwa' ? `M${pos + 14} ${y - 6} l10 6 l-10 6 z` : `M${pos - 14} ${y - 6} l-10 6 l10 6 z`} fill={C.route} />
          )}
          <Circle cx={pos} cy={y} r={14} fill={C.user} opacity={0.18} />
          <Circle cx={pos} cy={y} r={7} fill={C.user} stroke="#FFFFFF" strokeWidth={2.5} />
        </G>
      )}
    </Svg>
  );
}
