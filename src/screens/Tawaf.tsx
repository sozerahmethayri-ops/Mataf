// Tavaf asistanı: Kâbe çevresinde GPS ile şavt sayar, her köşede ne yapılacağını söyler. Mescid-i Haram'da değilseniz
// elle sayılır ya da önizlemeyle denenir. Yarım kalan tavaf 3 saat içinde geri yüklenir.
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Haptics from 'expo-haptics';
import { router } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Platform, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { AutoCount, CheckLine, CountRow, CounterHeader, FeedPill, LockScreen, PocketHint, PreviewBtn, READY, VoiceGuide } from '@/components/CounterParts';
import { DuaBlock } from '@/components/DuaBlock';
import { Icon } from '@/components/Icon';
import { NeedLocation } from '@/components/NeedLocation';
import { TawafScene } from '@/components/TawafScene';
import { InkPressable, InkView } from '@/components/ink';
import { Btn, Card, Chip, SectionTitle, T, a11y } from '@/components/ui';
import { C, fs, getTextScale, hs, shadow } from '@/constants/theme';
import { refText } from '@/data/refs';
import type { ML } from '@/data/sites';
import {
  AFTER, COUNT_NOTE, FREE_NOTE, ISTILAM, NIYET_NOTE, PREP, TAWAF_DHIKR, TAWAF_TYPES, ZONES, niyet, type TawafType,
} from '@/data/tawaf';
import { TAWAF_WAIT } from '@/data/travelPrayer';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import {
  CORNERS, LAPS_TOTAL, adjustLap, bearingOf, initialLap, lapLength, pointAt, startManual, stepLap, zoneOf,
  type Fix, type LapEvent, type LapState, type ZoneId,
} from '@/services/tawaf';
import { haramWait } from '@/services/kerahat';
import { PLACES, fmtTime } from '@/services/prayer';
import { saveItem } from '@/services/storage';
import { DEMO_RADIUS, useTawafFeed } from '@/services/tawafFeed';
import { markUmreStep } from '@/services/umreProgress';
import { usePersisted } from '@/services/usePersisted';
import { isSeen, useSteadyCount } from '@/services/useSteadyCount';
import { duaSpeech, sayFirst, sayNext, stopVoice, type SpeechItem } from '@/services/voice';
import { useAwake } from '@/services/useAwake';
import { useNow } from '@/services/useNow';

type Phase = 'prep' | 'active' | 'done';
/** Sesli rehber: kısa = yalnız şavtlar ve istilam; ayrıntılı = her bölge, şavt başına dua, remel hatırlatması */
type Guide = 'short' | 'full';
type Lang = 'tr' | 'en' | 'ar';

const L = {
  title: { tr: 'Tavaf asistanı', en: 'Tawaf assistant', ar: 'مساعد الطواف' },
  prep: { tr: 'Tavafa hazırlık', en: 'Before you start', ar: 'قبل البدء' },
  type: { tr: 'Tavaf türü', en: 'Type of tawaf', ar: 'نوع الطواف' },
  intention: { tr: 'Niyet', en: 'Intention', ar: 'النية' },
  begin: { tr: 'Tavafa başla', en: 'Start tawaf', ar: 'ابدأ الطواف' },
  waiting: { tr: 'Hacerü’l-Esved hizasını geçince sayım kendiliğinden başlar.', en: 'Counting starts automatically when you pass the Black Stone line.', ar: 'يبدأ العدّ تلقائيًا عند تجاوز خط الحجر الأسود.' },
  atLine: { tr: 'Hizadayım, başlat', en: 'I’m at the line, start', ar: 'أنا عند الخط، ابدأ' },
  of: { tr: 'tamamlandı', en: 'completed', ar: 'مكتملة' },
  plusOne: { tr: 'Şavtı tamamladım', en: 'Round completed', ar: 'أتممت الشوط' },
  suggestion: { tr: 'Bu şavt için öneri', en: 'Suggested for this round', ar: 'مقترح لهذا الشوط' },
  ramal: { tr: 'Erkekler: ilk üç şavtta remel', en: 'Men: ramal in the first three rounds', ar: 'للرجال: الرَّمَل في الأشواط الثلاثة الأولى' },
  done: { tr: 'Tavafınız tamamlandı', en: 'Your tawaf is complete', ar: 'تمّ طوافك' },
  accept: { tr: 'Allah kabul etsin.', en: 'May Allah accept it.', ar: 'تقبّل الله منك.' },
  next: { tr: 'Sıradaki adımlar', en: 'What to do next', ar: 'الخطوات التالية' },
  again: { tr: 'Yeni tavaf', en: 'New tawaf', ar: 'طواف جديد' },
  away: { tr: 'Mescid-i Haram’da değilsiniz', en: 'You are not at the Haram', ar: 'لست في المسجد الحرام' },
  awayHelp: { tr: 'Kâbe’nin çevresinde değilsiniz; şavtlar kendiliğinden sayılmaz. Nasıl çalıştığını görmek için önizlemeyi açın ya da şavtları elle sayın.', en: 'You are not near the Kaaba, so rounds are not counted automatically. Open the preview to see how it works, or count by hand.', ar: 'لست قرب الكعبة، فلا تُعدّ الأشواط تلقائيًا. افتح المعاينة لترى كيف يعمل المساعد، أو عُدّ يدويًا.' },
  why: { tr: 'İzin verirseniz şavtlar kendiliğinden sayılır; vermezseniz elle sayabilirsiniz.', en: 'With permission rounds are counted automatically; without it you can count by hand.', ar: 'بالإذن تُعدّ الأشواط تلقائيًا، وبدونه يمكنك العدّ يدويًا.' },
  gShortSub: { tr: 'Şavt başlarında sayı ve istilam; Hatîm ve Rükn-i Yemânî uyarısı.', en: 'Round number and istilam; Hatim and Yemeni Corner cues.', ar: 'رقم الشوط والاستلام، وتنبيه عند الحِجر والركن اليماني.' },
  gFullSub: { tr: 'Her köşede yönlendirme, her şavtta bir dua, remel hatırlatması, GPS zayıfsa uyarı ve tavaftan sonra ne yapacağınız. Kulaklıkla kullanın.', en: 'Cues at every corner, one du‘a per round, ramal reminders, a weak-GPS warning and what to do afterwards. Use earphones.', ar: 'توجيه عند كل ركن، ودعاء في كل شوط، وتذكير بالرمل، وتنبيه عند ضعف GPS، وما تفعله بعد الطواف. استخدم السماعات.' },
  demoDone: { tr: 'Önizleme bitti', en: 'Preview finished', ar: 'انتهت المعاينة' },
  toHajj: { tr: 'Hac rehberi', en: 'Hajj guide', ar: 'دليل الحج' },
  follow: { tr: 'Beni takip et', en: 'Follow me', ar: 'تتبّعني' },
  lapLen: { tr: 'Bu halkada bir şavt ≈', en: 'One round on this ring ≈', ar: 'الشوط في هذه الحلقة ≈' },
  toSay: { tr: 'Sa’y sayacını aç', en: 'Open the sa‘y counter', ar: 'افتح عدّاد السعي' },
  toGuide: { tr: 'Umre rehberi', en: 'Umrah guide', ar: 'دليل العمرة' },
  resumed: { tr: 'Yarım kalan tavaf geri yüklendi', en: 'Unfinished tawaf restored', ar: 'تمت استعادة الطواف غير المكتمل' },
} satisfies Record<string, ML>;

const ORD: Record<Lang, string[]> = {
  tr: ['birinci', 'ikinci', 'üçüncü', 'dördüncü', 'beşinci', 'altıncı', 'yedinci'],
  en: ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh'],
  ar: ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع'],
};
function lapAnnouncement(completed: number, lang: Lang): string {
  const o = ORD[lang];
  if (lang === 'en') return completed === 0 ? 'Tawaf started. First round.' : `${o[completed - 1]} round complete. ${o[completed]} round.`.replace(/^./, (c) => c.toUpperCase());
  if (lang === 'ar') return completed === 0 ? 'بدأ الطواف. الشوط الأول.' : `انتهى الشوط ${o[completed - 1]}. الشوط ${o[completed]}.`;
  return completed === 0 ? 'Tavaf başladı. Birinci şavt.' : `${o[completed - 1]} şavt tamamlandı. ${o[completed]} şavt.`.replace(/^./, (c) => c.toLocaleUpperCase('tr'));
}
/** Sayım sürerken kilit ekranında ve bildirimlerde (Android) */
function noteOf(lap: LapState, lang: Lang) {
  if (lap.laps >= LAPS_TOTAL) return { title: pick(L.done, lang), body: pick(L.accept, lang) };
  if (!lap.started) return { title: pick(L.title, lang), body: pick(L.waiting, lang) };
  const n = lap.laps + 1;
  return {
    title: lang === 'tr' ? `Tavaf: ${n}. şavt` : lang === 'ar' ? `الطواف: الشوط ${ORD.ar[n - 1]}` : `Tawaf: round ${n}`,
    body: `${lap.laps}/7 ${pick(L.of, lang)}`,
  };
}
const ZONE_VOICE: Partial<Record<ZoneId, ML>> = {
  door: { tr: 'Kâbe kapısı ve Mültezem. Durmadan yürümeye devam edin.', en: 'The Kaaba door and the Multazam. Keep walking.', ar: 'باب الكعبة والملتزم. واصل المشي.' },
  iraqi: { tr: 'Rükn-i Irâkî. Dua ve zikre devam edin.', en: 'Iraqi Corner. Continue your prayers.', ar: 'الركن العراقي. واصل الدعاء.' },
  hijr: { tr: 'Hatîm. Duvarın dışından geçin.', en: 'Hatim. Stay outside the wall.', ar: 'الحِجر. طُف من خارجه.' },
  shami: { tr: 'Rükn-i Şâmî.', en: 'Shami Corner.', ar: 'الركن الشامي.' },
  west: { tr: 'Batı cephesi. Rükn-i Yemânî’ye yaklaşıyorsunuz.', en: 'Western side. You are approaching the Yemeni Corner.', ar: 'الجهة الغربية. تقترب من الركن اليماني.' },
  yamani: { tr: 'Rükn-i Yemânî. Dokunabiliyorsanız sağ elinizle dokunun.', en: 'Yemeni Corner. Touch it with your right hand if you can.', ar: 'الركن اليماني. استلمه بيدك اليمنى إن تيسّر.' },
};
/** Kısa rehberde yalnız bunlar söylenir */
const SHORT_ZONES: ZoneId[] = ['hijr', 'yamani'];
const RAMAL_ON: ML = { tr: 'Erkekler bu şavtta remel yapar.', en: 'Men: ramal in this round.', ar: 'للرجال: الرمل في هذا الشوط.' };
const RAMAL_OFF: ML = { tr: 'Remel bitti; normal yürüyün.', en: 'Ramal is over; walk normally.', ar: 'انتهى الرمل؛ امشِ عاديًا.' };
const AFTER_VOICE: ML = { tr: 'Makam-ı İbrâhîm’e doğru gidin ve iki rekât tavaf namazı kılın. Sonra Zemzem için.', en: 'Go toward the Station of Abraham and pray two rak‘ahs. Then drink Zamzam.', ar: 'اتجه إلى مقام إبراهيم وصلِّ ركعتين، ثم اشرب من زمزم.' };
/** Kerahat vaktinde (Hanefî): namaz hemen kılınmaz, saati ekranda (PrayerWait) */
const WAIT_VOICE: ML = { tr: 'Zemzem için. Hanefîlere göre tavaf namazı şimdi değil, ekranda yazan saatten sonra kılınır.', en: 'Drink Zamzam. In the Hanafi school the two rak‘ahs of tawaf are prayed not now, but after the time shown on the screen.', ar: 'اشرب من زمزم. وعند الحنفية لا تُصلَّى ركعتا الطواف الآن، بل بعد الوقت المكتوب على الشاشة.' };
const WEAK_VOICE: ML = { tr: 'Konum zayıf. Şavtları elle sayın.', en: 'Location is weak. Count rounds manually.', ar: 'الموقع ضعيف. عُدّ الأشواط يدويًا.' };
const DONE_VOICE: ML = { tr: 'Yedi şavt tamamlandı. Allah kabul etsin.', en: 'Seven rounds complete. May Allah accept it.', ar: 'تمت الأشواط السبعة. تقبّل الله منك.' };

const haptic = (kind: 'lap' | 'done') => {
  if (Platform.OS === 'web') return;
  (kind === 'done'
    ? Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
    : Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy)
  ).catch(() => undefined);
};

/** Tavaf namazı Hanefîlere göre şimdi kılınmıyorsa ne zaman kılınacağı (Mekke saatiyle) */
function PrayerWait() {
  const { lang } = useI18n();
  const [now] = useNow();
  const wait = haramWait(now);
  if (!wait) return null;
  return (
    <InkView style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 10, padding: 12, borderRadius: 14, backgroundColor: C.limitedTint }}>
      <Icon name="clock" size={20} color={C.limited} />
      <Text style={[T.body, { flex: 1 }]}>{pick(TAWAF_WAIT[wait.when], lang).replace('{t}', fmtTime(wait.until, PLACES.makkah.tz))}</Text>
    </InkView>
  );
}

const SAVE_KEY = 'tawaf:session';

export default function TawafScreen() {
  useAwake();
  const { lang } = useI18n();
  const insets = useSafeAreaInsets();
  const { height: winH } = useWindowDimensions();
  const [prefs, setPrefs] = usePersisted('tawaf:prefs', { type: 'umre' as TawafType, voice: true, auto: true, follow: true, guide: 'full' as Guide });
  const [phase, setPhase] = useState<Phase>('prep');
  const [lap, setLap] = useState<LapState>(initialLap);
  const [fix, setFix] = useState<Fix | null>(null);
  const [locked, setLocked] = useState(false);
  const [width, setWidth] = useState(390);
  const [resumed, setResumed] = useState(false);
  const [forceDemo, setForceDemo] = useState(false);

  // Geri çağrılarda en güncel değerler
  const lapRef = useRef(lap);
  const fixRef = useRef<Fix | null>(null);
  const phaseRef = useRef(phase);
  const prefsRef = useRef(prefs);
  const langRef = useRef(lang as Lang);
  const zoneRef = useRef<ZoneId | undefined>(undefined);
  const weakSince = useRef<number | undefined>(undefined);
  const weakSaid = useRef(false);
  const demoRef = useRef(false);
  const autoAt = useRef(0);
  useEffect(() => { phaseRef.current = phase; prefsRef.current = prefs; langRef.current = lang as Lang; demoRef.current = forceDemo; });

  const speak = (items: SpeechItem[], say = sayNext) => { if (prefsRef.current.voice) say(items); };

  const onEvents = (events: LapEvent[]) => {
    const lg = langRef.current;
    for (const e of events) {
      if (e.type === 'start' || e.type === 'lap') {
        haptic('lap');
        const n = e.type === 'start' ? 0 : e.laps;
        const full = prefsRef.current.guide === 'full';
        const ramalType = TAWAF_TYPES.find((x) => x.id === prefsRef.current.type)?.ramal !== 'no';
        const extra = full && ramalType ? (n < 3 ? ` ${pick(RAMAL_ON, lg)}` : n === 3 ? ` ${pick(RAMAL_OFF, lg)}` : '') : '';
        speak([{ kind: 'speak', text: lapAnnouncement(n, lg) + extra, lang: lg }, ...duaSpeech(ISTILAM)], sayFirst);
      } else if (e.type === 'done') {
        haptic('done');
        const full = prefsRef.current.guide === 'full';
        speak([{ kind: 'speak', text: pick(DONE_VOICE, lg), lang: lg }, ...duaSpeech(ISTILAM), ...(full ? [{ kind: 'speak' as const, text: pick(haramWait(new Date()) && !demoRef.current ? WAIT_VOICE : AFTER_VOICE, lg), lang: lg }] : [])], sayFirst);
        setPhase('done');
        // Önizleme gerçek tavaf değildir: Umre rehberinde adım işaretlemez
        if (prefsRef.current.type === 'umre' && !demoRef.current) markUmreStep('tavaf').catch(() => undefined);
      }
    }
  };

  const onFix = (f: Fix) => {
    if (f.acc < 80) { // kaba ölçüm sahnede gösterilmez, yalnız "zayıf" sayılır
      fixRef.current = f;
      if (isSeen()) setFix(f);
    }
    if (phaseRef.current !== 'active') return;
    const prev = lapRef.current;
    const res = stepLap(prev, f);
    let st = res.st;
    let events = res.events;
    if (!prefsRef.current.auto && prev.started) {
      // Elle sayımda şavtı yalnız düğme artırır; açı yine bölge ve yay için izlenir.
      st = { ...st, laps: prev.laps, U: 360 * prev.laps + Math.min(st.last ?? 0, 359) };
      events = [];
    }
    lapRef.current = st;
    if (!demoRef.current && events.some((e) => e.type === 'lap')) autoAt.current = Date.now();
    if (isSeen() || events.length) setLap(st);
    onEvents(events);
    // Bölge değişince kısa sesli yönlendirme
    if (st.started && st.last !== undefined) {
      const z = zoneOf(st.last);
      if (z !== zoneRef.current) {
        zoneRef.current = z;
        const lg = langRef.current;
        const full = prefsRef.current.guide === 'full';
        if (z === 'rabbana') speak(duaSpeech(ZONES.rabbana.dua!));
        else if (ZONE_VOICE[z] && (full || SHORT_ZONES.includes(z))) {
          // Ayrıntılı rehberde batı cephesinde o şavtın önerilen duası da okunur
          const dua = full && z === 'west' ? duaSpeech(TAWAF_DHIKR[st.laps % TAWAF_DHIKR.length]) : [];
          speak([{ kind: 'speak', text: pick(ZONE_VOICE[z]!, lg), lang: lg }, ...dua]);
        }
      }
    }
    // GPS uzun süre zayıfsa bir kez sesli uyarı
    if (st.started && st.quality !== 'good') {
      weakSince.current = weakSince.current ?? f.t;
      if (!weakSaid.current && f.t - weakSince.current > 30000) {
        weakSaid.current = true;
        speak([{ kind: 'speak', text: pick(WEAK_VOICE, langRef.current), lang: langRef.current }]);
      }
    } else if (st.quality === 'good') {
      weakSince.current = undefined;
      weakSaid.current = false;
    }
  };

  const { denied, source } = useTawafFeed({ walking: phase === 'active', speed: 8, forceDemo, onFix });
  const demo = source === 'demo';
  const away = source === 'away';
  const live = phase === 'active' && (source === 'gps' || source === 'weak');
  const steady = useSteadyCount(live, noteOf(lap, lang as Lang), () => { setFix(fixRef.current); setLap(lapRef.current); });

  // Yarım kalan tavafı geri yükle (3 saate kadar)
  useEffect(() => {
    AsyncStorage.getItem(SAVE_KEY).then((raw) => {
      if (!raw) return;
      const s = JSON.parse(raw) as { phase: Phase; laps: number; t: number };
      if (s.phase === 'active' && Date.now() - s.t < 3 * 3600e3 && s.laps > 0) {
        const st = { ...startManual(initialLap()), laps: s.laps, U: 360 * s.laps };
        lapRef.current = st;
        setLap(st);
        setPhase('active');
        setResumed(true);
      }
    }).catch(() => undefined);
    return () => { stopVoice(); };
  }, []);
  useEffect(() => {
    // Önizlemenin şavtları kaydedilmez: sonra gerçek tavaf gibi geri yükleniyordu (0.28.0)
    if (!forceDemo) saveItem(SAVE_KEY, JSON.stringify({ phase, laps: lap.laps, t: Date.now() }));
  }, [phase, lap.laps, forceDemo]);

  const begin = () => { lapRef.current = initialLap(); setLap(lapRef.current); zoneRef.current = undefined; setPhase('active'); setResumed(false); };
  const manualStart = () => { const st = startManual(lapRef.current); lapRef.current = st; setLap(st); onEvents([{ type: 'start' }]); };
  const bump = (d: 1 | -1) => {
    const st = adjustLap(lapRef.current, d);
    lapRef.current = st;
    autoAt.current = 0;
    setLap(st);
    if (d > 0) onEvents([st.laps >= LAPS_TOTAL ? { type: 'done' } : { type: 'lap', laps: st.laps }]);
  };
  const reset = () => { stopVoice(); autoAt.current = 0; lapRef.current = initialLap(); setLap(lapRef.current); zoneRef.current = undefined; setPhase('prep'); };
  /** Önizleme sıfırdan başlar ve kapanınca sayacı temizler: örnek şavtlar gerçek sayıma karışmaz */
  const preview = () => {
    reset();
    fixRef.current = null;
    setFix(null);
    setResumed(false);
    setForceDemo(!demo);
    if (!demo) setPhase('active');
  };

  // Görünüm
  // Büyük yazıda sahne kısalır (şavt sayısı ile +1 düğmesi birlikte görünsün) ve halka boyu yazılmaz ("siz" noktasını örtüyordu)
  const big = getTextScale() > 1.2;
  const sceneH = Math.round(Math.min(430, Math.max(big ? 230 : 300, winH * (big ? 0.36 : 0.44))));
  const ringR = lap.radius ?? (fix ? Math.hypot(fix.p[0], fix.p[1]) : DEMO_RADIUS);
  const userPos = lap.started && lap.last !== undefined && lap.quality === 'good' ? pointAt(lap.last, ringR) : fix?.p;
  // Takip: kamera kullanıcının arkasında, Kâbe'ye bakar; her yeni ölçümde görünüm sizinle birlikte döner
  const viewerBearing = prefs.follow && userPos && !away ? Math.round(bearingOf(userPos)) : bearingOf(CORNERS.aswad) + 30;
  const zone: ZoneId | undefined = phase === 'active' && lap.last !== undefined ? zoneOf(lap.last) : undefined;
  const typeDef = TAWAF_TYPES.find((x) => x.id === prefs.type)!;
  const ramal = typeDef.ramal !== 'no';
  const zoneInfo = zone ? ZONES[zone] : undefined;
  const suggestion = TAWAF_DHIKR[lap.laps % TAWAF_DHIKR.length];

  return (
    <View style={{ flex: 1 }}>
      <CounterHeader title={pick(L.title, lang)} sub={pick(typeDef.name, lang)} voice={prefs.voice} onVoice={(voice) => setPrefs({ voice })} onLock={() => setLocked(true)} />

      <View onLayout={(e) => setWidth(Math.round(e.nativeEvent.layout.width))}>
        <TawafScene width={width} height={sceneH} viewerBearing={viewerBearing} user={away ? undefined : userPos} acc={demo ? undefined : fix?.acc}
          radius={ringR} progress={phase === 'active' && lap.started ? lap.last : undefined} zone={zone} demo={demo} />
        <FeedPill source={source} denied={denied} quality={lap.quality} acc={fix?.acc} away={pick(L.away, lang)} style={{ position: 'absolute', start: 10, top: 10, maxWidth: width - 80 }} />
        <InkPressable onPress={() => setPrefs({ follow: !prefs.follow })} {...a11y('switch', { checked: prefs.follow })} accessibilityLabel={pick(L.follow, lang)}
          style={[{ position: 'absolute', end: 10, top: 10, width: 44, height: 44, borderRadius: 22, backgroundColor: prefs.follow ? C.user : C.bg, alignItems: 'center', justifyContent: 'center' }, shadow]}>
          <Icon name="compass" size={20} color={prefs.follow ? C.onInk : C.ink} />
        </InkPressable>
        {(demo || (phase === 'prep' && (away || denied))) && <PreviewBtn on={demo} onPress={preview} style={{ position: 'absolute', start: 10, bottom: 10 }} />}
        {phase === 'active' && !big && (
          <InkView style={[{ position: 'absolute', end: 10, bottom: 10, paddingHorizontal: 10, paddingVertical: 6, borderRadius: 12, backgroundColor: C.overlay }]}>
            <Text style={T.small}>{`${pick(L.lapLen, lang)}\u00a0${distance(lapLength(ringR), lang)}`}</Text>
          </InkView>
        )}
      </View>

      {/* Aşama değişince ve sayım başlayınca liste baştan kurulur: aşağıdaki düğmeye basınca sayaç, bitince tebrik kartı ekranın üstünde kalmasın */}
      <ScrollView key={`${phase}-${lap.started}`} contentContainerStyle={{ padding: 16, gap: 12, paddingBottom: insets.bottom + 24 }}>
        {phase === 'prep' && (
          <>
            {denied ? <NeedLocation denied why={pick(L.why, lang)} /> : away ? <Card tint={C.surface}><Text style={T.body}>{pick(L.awayHelp, lang)}</Text></Card> : null}
            <Text style={T.h2}>{pick(L.prep, lang)}</Text>
            <SectionTitle>{pick(L.type, lang)}</SectionTitle>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              {TAWAF_TYPES.map((x) => <Chip key={x.id} label={pick(x.name, lang)} active={prefs.type === x.id} onPress={() => setPrefs({ type: x.id })} />)}
            </View>
            <Card tint={C.accentSoft} style={{ gap: 6 }}>
              <Text style={[T.small, { color: C.accent, fontWeight: '700' }]}>{pick(L.intention, lang)}</Text>
              <Text style={T.body}>{niyet(prefs.type, lang as Lang)}</Text>
              <Text style={T.muted}>{pick(NIYET_NOTE, lang)}</Text>
            </Card>
            <VoiceGuide prefs={prefs} onChange={setPrefs} shortSub={pick(L.gShortSub, lang)} fullSub={pick(L.gFullSub, lang)} />
            {PREP.filter((p) => !p.ramalOnly || ramal).map((p) => <CheckLine key={p.id}>{pick(p.text, lang)}</CheckLine>)}
            <Btn title={pick(L.begin, lang)} icon="kaaba" onPress={begin} />
          </>
        )}

        {phase === 'active' && (
          <>
            {resumed && <Text style={[T.muted, { color: C.open }]}>{pick(L.resumed, lang)}</Text>}
            <LapCounter laps={lap.laps} started={lap.started} lang={lang as Lang} />
            {lap.started && <CountRow label={pick(L.plusOne, lang)} main={!prefs.auto || lap.quality !== 'good' || demo} laps={lap.laps} autoAt={autoAt} onBump={bump} />}
            {live && <PocketHint steady={steady} />}
            {!lap.started ? (
              <Card tint={C.accentTint} style={{ gap: 10 }}>
                <Text style={T.body}>{pick(L.waiting, lang)}</Text>
                <Btn title={pick(L.atLine, lang)} icon="flag" onPress={manualStart} />
              </Card>
            ) : null}
            {lap.started && ramal && lap.laps < 3 ? (
              <InkView style={{ alignSelf: 'flex-start', paddingHorizontal: 10, paddingVertical: 5, borderRadius: 12, backgroundColor: C.accentTint }}>
                <Text style={{ fontSize: fs(12.5), fontWeight: '700', color: C.accent }}>{pick(L.ramal, lang)}</Text>
              </InkView>
            ) : null}
            {zoneInfo && (
              <Card style={{ gap: 8, borderWidth: 1, borderColor: C.border }}>
                <Text style={T.h3}>{pick(zoneInfo.title, lang)}</Text>
                <Text style={T.body}>{pick(zoneInfo.text, lang)}</Text>
                {zoneInfo.ref ? <Text style={T.small}>{refText(zoneInfo.ref, lang)}</Text> : null}
                {zoneInfo.dua ? <DuaBlock d={zoneInfo.dua} compact /> : null}
              </Card>
            )}
            {lap.started && !zoneInfo?.dua && (
              <View style={{ gap: 8 }}>
                <SectionTitle>{pick(L.suggestion, lang)}</SectionTitle>
                <DuaBlock d={suggestion} compact tint={C.surface} />
                <Text style={T.muted}>{pick(FREE_NOTE, lang)}</Text>
              </View>
            )}
            {lap.started && (
              <View style={{ gap: 8 }}>
                <AutoCount value={prefs.auto} onChange={(auto) => setPrefs({ auto })} />
                <Text style={T.muted}>{pick(COUNT_NOTE, lang)}</Text>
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
              <Text style={[T.h2, { textAlign: 'center' }]}>{pick(demo ? L.demoDone : L.done, lang)}</Text>
              {!demo && <Text style={T.body}>{pick(L.accept, lang)}</Text>}
            </Card>
            <SectionTitle>{pick(L.next, lang)}</SectionTitle>
            {AFTER.filter((a) => !a.ramalOnly || ramal).map((a, i) => (
              <View key={a.id} style={{ gap: 8 }}>
                <View style={{ flexDirection: 'row', gap: 10 }}>
                  <InkView style={{ width: 24, height: 24, borderRadius: 12, backgroundColor: C.accentTint, alignItems: 'center', justifyContent: 'center' }}>
                    <Text style={{ fontSize: fs(12), fontWeight: '700', color: C.accent }}>{i + 1}</Text>
                  </InkView>
                  <View style={{ flex: 1, gap: 2 }}>
                    <Text style={T.h3}>{pick(a.title, lang)}</Text>
                    <Text style={T.body}>{pick(a.text, lang)}</Text>
                  </View>
                </View>
                {a.id === 'salah' && !demo && <PrayerWait />}
                {a.dua ? <DuaBlock d={a.dua} compact /> : null}
              </View>
            ))}
            {ramal && <Btn title={pick(L.toSay, lang)} icon="walk" onPress={() => router.push('/say')} />}
            {prefs.type !== 'nafile' && <Btn title={pick(prefs.type === 'umre' ? L.toGuide : L.toHajj, lang)} kind="secondary" icon="list" onPress={() => router.push(prefs.type === 'umre' ? '/umre' : '/hac')} />}
            {!demo && <Btn title={pick(L.again, lang)} kind="secondary" onPress={reset} />}
          </>
        )}
      </ScrollView>

      {locked && (
        <LockScreen steady={steady} big={phase === 'done' ? '✓' : lap.started ? String(Math.min(LAPS_TOTAL, lap.laps + 1)) : '—'} line={pick(phase === 'done' ? L.done : zoneInfo ? zoneInfo.title : L.title, lang)} onUnlock={() => setLocked(false)} />
      )}
    </View>
  );
}

function LapCounter({ laps, started, lang }: { laps: number; started: boolean; lang: Lang }) {
  const current = Math.min(LAPS_TOTAL, laps + 1);
  const label = lang === 'tr' ? `${current}. şavt` : lang === 'ar' ? `الشوط ${ORD.ar[current - 1]}` : `Round ${current}`;
  return (
    <View style={{ gap: 10 }}>
      <View style={{ flexDirection: 'row', alignItems: 'baseline', flexWrap: 'wrap', columnGap: 10 }}>
        <Text style={{ ...hs(28), color: C.ink }}>{started ? label : pick(READY, lang)}</Text>
        <Text style={T.muted}>{laps}/7 {pick(L.of, lang)}</Text>
      </View>
      <View accessible style={{ flexDirection: 'row', gap: 6 }} accessibilityLabel={`${laps}/7`}>
        {Array.from({ length: LAPS_TOTAL }, (_, i) => {
          const done = i < laps;
          const now = started && i === laps;
          return (
            <InkView key={i} style={{ flex: 1, minHeight: 34, borderRadius: 8, alignItems: 'center', justifyContent: 'center', backgroundColor: done ? C.fill : now ? C.accentTint : C.surface, borderWidth: now ? 2 : 0, borderColor: C.route }}>
              <Text style={{ fontSize: fs(13), fontWeight: '700', color: done ? C.onAccent : now ? C.accent : C.muted }}>{i + 1}</Text>
            </InkView>
          );
        })}
      </View>
    </View>
  );
}
