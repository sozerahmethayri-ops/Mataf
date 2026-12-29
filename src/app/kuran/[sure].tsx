// Sûre okuma ekranı: âyet âyet (mealli, tefsirli, yalnız Arapça, yalnız meal). Liste açılan âyetten başlar ("Kaldığınız
// yer", ayraç, "2:255"): uzun sûrede yüzlerce satır ölçülmeden doğru yer görünür; öncekiler düğmeyle sayfa sayfa eklenir.
import { router, useLocalSearchParams } from 'expo-router';
import { memo, useEffect, useMemo, useRef, useState } from 'react';
import { ActivityIndicator, FlatList, Platform, Pressable, Text, View, useWindowDimensions } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Icon, type IconName } from '@/components/Icon';
import { GoToSheet } from '@/components/QuranGoTo';
import { ModeSheet, isPageMode, openReading } from '@/components/QuranModes';
import { AR_DIGITS, MarkSheet, PageMark } from '@/components/QuranParts';
import { InkLine, InkPressable, InkView, Medal } from '@/components/ink';
import { Btn, Card, Header, IconBtn, T, textDir } from '@/components/ui';
import { C, fs, fsAr, hs, shadow } from '@/constants/theme';
import { MEAL_AUDIO, RECITERS, TAFSIRS, TRANSLIT, type QuranView } from '@/data/quranEditions';
import { SAJDAH_NOTE, SAJDAH_SIGN, isSajdah, stripSajdahSign, surahHasSajdah } from '@/data/sajdah';
import { lineFor } from '@/data/quranFonts';
import { pageAyahs, pageOf } from '@/data/quranPages';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { getSurahAudio, getSurahText, surahName, type FullAyah } from '@/services/quran';
import { useQuranPrefs, type Bookmark } from '@/services/QuranPrefs';
import { JUZ_STARTS, juzOf } from '@/services/hatim';
import { localAyahAudio } from '@/services/offline';
import { ayahAudioUrl, globalAyah, surahLength } from '@/services/quranIndex';
import { nextTrack, trackAt, type ReciteMode, type ReciteTrack } from '@/services/recite';
import { shareText } from '@/services/share';
import { getTafsir } from '@/services/tafsir';
import { useAsync } from '@/services/useAsync';
import { useQuranFont } from '@/services/useQuranFont';
import { useRecitation } from '@/services/useRecitation';
import { useAwake } from '@/services/useAwake';

const L = {
  play: { tr: 'Dinle', en: 'Play', ar: 'استمع' },
  tafsir: { tr: 'Tefsir', en: 'Tafsir', ar: 'التفسير' },
  goto: { tr: 'Git: sûre, cüz, sayfa, ayraç', en: 'Go to: surah, juz, page, bookmark', ar: 'انتقل إلى: سورة، جزء، صفحة، علامة' },
  view: { tr: 'Görünüm ve yazı boyu', en: 'View and text size', ar: 'طريقة العرض وحجم الخط' },
  tafsirErr: { tr: 'Tefsir yüklenemedi (internet?)', en: 'Could not load the tafsir (internet?)', ar: 'تعذّر تحميل التفسير' },
  playAll: { tr: 'Sûreyi dinle', en: 'Play surah', ar: 'استمع إلى السورة' },
  earlier: { tr: 'Önceki âyetler', en: 'Earlier verses', ar: 'الآيات السابقة' },
  toggle: { tr: 'Oynat ya da duraklat', en: 'Play or pause', ar: 'تشغيل أو إيقاف مؤقت' },
  next: { tr: 'Sonraki âyet', en: 'Next verse', ar: 'الآية التالية' },
  stop: { tr: 'Durdur', en: 'Stop', ar: 'إيقاف' },
  share: { tr: 'Âyeti paylaş', en: 'Share the verse', ar: 'مشاركة الآية' },
  repeat: { tr: 'Âyet tekrarı (ezber)', en: 'Repeat each verse (memorise)', ar: 'تكرار الآية (للحفظ)' },
  speed: { tr: 'Okuma hızı', en: 'Playback speed', ar: 'سرعة التلاوة' },
  meal: { tr: 'meal', en: 'translation', ar: 'الترجمة' },
  noMeal: { tr: 'Meal yüklenemedi, yalnız Arapça metin gösteriliyor. İnternete bağlanınca yeniden deneyin.', en: 'The translation could not be loaded; only the Arabic text is shown. Try again when you are online.', ar: 'تعذّر تحميل الترجمة، ويظهر النص العربي فقط. أعد المحاولة عند الاتصال بالإنترنت.' },
  audioErr: { tr: 'Ses yüklenemedi. İnternetinizi kontrol edip yeniden dokunun.', en: 'Audio could not be loaded. Check your internet and tap again.', ar: 'تعذّر تحميل الصوت. تحقق من الإنترنت ثم اضغط مجددًا.' },
  sajdah: { tr: 'Secde âyeti', en: 'Verse of prostration', ar: 'آية سجدة' },
  sub: { tr: '{n}. sûre · s. {p}', en: 'Surah {n} · p. {p}', ar: 'السورة {n} · ص {p}' },
  mark: { tr: 'Ayraç', en: 'Bookmark', ar: 'علامة' },
  reading: { tr: 'ayracıyla okuyorsunuz · yeriniz kendiliğinden kaydediliyor', en: 'reading with this bookmark · your place is saved automatically', ar: 'تقرأ بهذه العلامة · يُحفظ موضعك تلقائيًا' },
} satisfies Record<string, ML>;

/** Ezber için âyet tekrarı (0 = sürekli) ve okuma hızları */
const REPEATS = [1, 3, 5, 10, 0];
const RATES = [1, 1.25, 1.5, 0.75];

/** Sûre, âyet ya da ayraç değişince ekran o yerden yeniden kurulur. */
export default function SurahReader() {
  const { sure, b, a } = useLocalSearchParams<{ sure: string; b?: string; a?: string }>();
  const n = Math.max(1, Math.min(114, Math.floor(Number(sure)) || 1));
  const start = Math.max(1, Math.min(surahLength(n), Math.floor(Number(a)) || 1));
  return <Reader key={`${n}:${start}:${b ?? ''}`} n={n} startAyah={start} b={b} />;
}

function Reader({ n, startAyah, b }: { n: number; startAyah: number; b?: string }) {
  useAwake();
  const { t, lang } = useI18n();
  const { prefs, setPrefs, bookmarks, saveBookmark } = useQuranPrefs();
  const view: QuranView = prefs.view ?? 'ar+meal';
  const active = bookmarks.find((x) => x.id === b);
  const [markFor, setMarkFor] = useState<number | null>(null);
  const [sheet, setSheet] = useState<'goto' | 'view' | null>(null);
  const { fontScale } = useWindowDimensions();
  const [attempt, setAttempt] = useState(0);
  const translit = prefs.translit ? TRANSLIT[lang === 'en' ? 'en' : 'tr'] : null;
  const res = useAsync(() => getSurahText(n, prefs.translation, translit), [n, prefs.translation, translit, attempt]);
  const ayahs = res.data?.ayahs ?? null;
  // Meal seçili ama gelmedi (internet yok, indirilmemiş): sessizce yalnız Arapça gösterilmez, söylenir
  const noMeal = !!prefs.translation && !!ayahs && !ayahs.some((x) => x.meal);
  // Yazı büyütme: yalnız bu ekranda (genel yazı ölçeği değişince ekran baştan kurulurdu, yer kaybolurdu)
  const z = prefs.zoom ?? 1;
  // Mushaf ve tecvid görünümü sayfa sayfa ekranda (sağa sola çevrilir): bu sûrenin (ya da ayracın) sayfasından açılır
  const pageView = isPageMode(view);
  useEffect(() => {
    if (!pageView) return;
    router.replace({ pathname: '/mushaf', params: { p: String(pageOf(n, startAyah)), ...(b ? { b } : null) } });
  }, [pageView]); // eslint-disable-line react-hooks/exhaustive-deps
  // Hat (yazı stili): seçilen Kur'an yazı tipi; boyut ve satır yüksekliği yazıya göre (harekeler kesilmesin)
  const { f: qf, fontFamily: qff } = useQuranFont(prefs.font);
  const arSize = (base: number) => fsAr(base) * z * qf.size;
  const arLine = (size: number, base: number) => lineFor(qf, size, base);

  // ── Ses: ayet ayet Arapça tilavet ve/veya sesli meal ──
  const audio = useRecitation();
  const [now, setNow] = useState<ReciteTrack | null>(null);
  const [audioErr, setAudioErr] = useState(false);
  const queue = useRef<{ meal: string[]; mode: ReciteMode; at: ReciteTrack } | null>(null);
  // Ezber: her âyet kaç kez çalınsın (0 = sürekli) ve hız
  const [repeat, setRepeat] = useState(1);
  const [rate, setRate] = useState(1);
  const list = useRef<FlatList<FullAyah>>(null);
  const d = (x: number) => (lang === 'ar' ? AR_DIGITS(x) : String(x));
  const p1 = pageOf(n, 1);
  const p2 = pageOf(n, surahLength(n));
  // Listenin ilk âyeti. Yüklenmemiş bir yere gidilirken liste o âyetten yeniden kurulur (kaydırarak aramak yarı yolda kalıyordu)
  const [from, setFrom] = useState(startAyah);
  const shown = useMemo(() => ayahs?.slice(from - 1) ?? [], [ayahs, from]);
  const goTo = (k: number, viewPosition = 0) => {
    if (k < from) setFrom(k);
    else list.current?.scrollToIndex({ index: k - from, viewPosition, animated: true });
  };
  /** Mushafta bir önceki sayfa başı (sayfa ortasından açıldıysa bu sayfanın başı) */
  const showEarlier = () => {
    let k = from - 1;
    while (k > 1 && pageOf(n, k - 1) === pageOf(n, from - 1)) k--;
    setFrom(k);
  };
  // Ayraçla okunuyorsa görünen ilk ayet yeri olarak kaydedilir (1,5 sn sonra)
  const activeRef = useRef<Bookmark | undefined>(active);
  const saveRef = useRef(saveBookmark);
  const lastRef = useRef((s: number, a: number) => setPrefs({ last: { s, a, p: pageOf(s, a) } }));
  const surahRef = useRef(n);
  useEffect(() => { activeRef.current = active; saveRef.current = saveBookmark; surahRef.current = n; lastRef.current = (s, a) => setPrefs({ last: { s, a, p: pageOf(s, a) } }); });
  const saveTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => { if (saveTimer.current) clearTimeout(saveTimer.current); }, []);
  const lastSeen = useRef(startAyah);
  const [onViewable] = useState(() => ({ viewableItems }: { viewableItems: { item?: unknown }[] }) => {
    const bm = activeRef.current;
    const ay = (viewableItems[0]?.item as FullAyah | undefined)?.n;
    if (!ay) return;
    lastSeen.current = ay;
    // Kaldığınız yer her zaman; ayraçla açıldıysa ayraç da (1,5 sn durunca)
    if (saveTimer.current) clearTimeout(saveTimer.current);
    saveTimer.current = setTimeout(() => {
      lastRef.current(surahRef.current, ay);
      if (bm) saveRef.current({ ...bm, surah: surahRef.current, ayah: ay });
    }, 1500);
  });
  const [viewCfg] = useState(() => ({ itemVisiblePercentThreshold: 40 }));

  const reciter = RECITERS.find((r) => r.id === prefs.reciter);
  const mealName = MEAL_AUDIO.find((m) => m.id === prefs.mealAudio)?.name;
  const total = surahLength(n);
  /** Parçanın adresi: kâri sesi çevrimdışı paketteyse telefondan, değilse ağdan */
  const uriOf = (x: ReciteTrack, meal: string[]) => {
    if (x.phase === 'meal') return meal[x.idx];
    const g = globalAyah(n, x.idx + 1);
    return localAyahAudio(g, prefs.reciter) ?? ayahAudioUrl(g, prefs.reciter);
  };
  const playAt = (at: ReciteTrack | null) => {
    const q = queue.current;
    if (!q || !at) { stop(); return; }
    const uri = uriOf(at, q.meal);
    // Meal kaydı olmayan âyet atlanır (sürekli tekrarda da: yoksa aynı âyette dönerdi)
    if (!uri) { playAt(nextTrack(at, { mode: q.mode, repeat: 1, total })); return; }
    q.at = at;
    setNow(at);
    setAudioErr(false);
    const next = nextTrack(at, { mode: q.mode, repeat, total });
    audio.play({
      uri, next: next ? uriOf(next, q.meal) : undefined, rate,
      title: `${surahName(n, lang)} ${at.idx + 1}`, artist: at.phase === 'meal' ? mealName : reciter && pick(reciter.name, lang),
    });
    goTo(at.idx + 1, 0.25);
  };
  const stop = () => { queue.current = null; setNow(null); audio.stop(); };

  useEffect(() => audio.listen(() => {
    const q = queue.current;
    if (q) playAt(nextTrack(q.at, { mode: q.mode, repeat, total }));
  }, () => { if (queue.current) setAudioErr(true); }));
  useEffect(() => () => { queue.current = null; }, []);

  const start = async (idx: number) => {
    // Çubuk hemen çıkar; meal listesi beklenirken "Durdur"a ya da başka âyete basılırsa bu başlangıç düşer
    const q = { meal: [] as string[], mode: 'ar' as ReciteMode, at: trackAt(idx, 'ar') };
    queue.current = q;
    setNow(q.at);
    setAudioErr(false);
    await audio.prepare();
    // Sesli meal listesi alınamazsa (internet yok) yalnız Arapça okunur
    if (prefs.mode !== 'ar' && prefs.mealAudio) q.meal = await getSurahAudio(n, prefs.mealAudio).catch(() => []);
    if (queue.current !== q) return;
    if (q.meal.length) q.mode = prefs.mode;
    playAt(trackAt(idx, q.mode));
  };
  // Satır düğmeleri kararlı bir nesneden çağrılır (satırlar hafızalı kalsın); güncel start effect'te yazılır
  const startRef = useRef<(i: number) => void>(() => undefined);
  const [act] = useState<RowActs>(() => ({ play: (i) => startRef.current(i), mark: (k) => setMarkFor(k) }));
  useEffect(() => { startRef.current = (i) => { start(i); }; });
  const toggle = () => {
    if (!now) return start(0);
    if (audioErr) return playAt(now);
    audio.toggle();
  };

  return (
    <SafeAreaView style={{ flex: 1 }} edges={['top', 'left', 'right', 'bottom']}>
      <View style={{ paddingHorizontal: 16 }}>
        <Header back title={surahName(n, lang)} subtitle={pick(L.sub, lang).replace('{n}', d(n)).replace('{p}', p1 === p2 ? d(p1) : `${d(p1)}–${d(p2)}`)}
          right={
            <View style={{ flexDirection: 'row', gap: 6 }}>
              <IconBtn name="search" label={pick(L.goto, lang)} onPress={() => setSheet('goto')} />
              <IconBtn name="book" label={pick(L.view, lang)} onPress={() => setSheet('view')} />
            </View>
          } />
      </View>
      {active && (
        <InkView style={{ marginHorizontal: 16, marginTop: 4, flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: 10, paddingVertical: 6, borderRadius: 12, backgroundColor: C.accentSoft }}>
          <Icon name="bookmark" size={14} color={C.accent} />
          <Text style={{ flex: 1, fontSize: fs(12), color: C.accent, fontWeight: '600' }} numberOfLines={2}>{active.name} {pick(L.reading, lang)}</Text>
        </InkView>
      )}
      {res.error ? (
        <View style={{ padding: 16, gap: 12 }}>
          <Text style={T.body}>{t('hadith.error')}</Text>
          <Btn title={t('common.retry')} onPress={() => setAttempt((x) => x + 1)} />
        </View>
      ) : !ayahs || pageView ? <ActivityIndicator style={{ marginTop: 32 }} color={C.accent} /> : (
        <FlatList
          key={from}
          ref={list}
          data={shown}
          keyExtractor={(x) => String(x.n)}
          contentContainerStyle={{ padding: 16, paddingBottom: 120 }}
          // Yazı büyütünce yalnız yüklü satırlar yeniden dizilir: az sayıda tutulur (önceden ~20 ekranlık satır yüklüydü)
          initialNumToRender={6}
          maxToRenderPerBatch={4}
          windowSize={5}
          removeClippedSubviews={Platform.OS === 'android'}
          onScrollToIndexFailed={(e) => setFrom(from + e.index)}
          onViewableItemsChanged={onViewable}
          viewabilityConfig={viewCfg}
          ListHeaderComponent={
            <View style={{ gap: 12, marginBottom: 8 }}>
              {noMeal && (
                <Card tint={C.limitedTint}>
                  <Text style={T.body}>{pick(L.noMeal, lang)}</Text>
                  <Btn title={t('common.retry')} icon="refresh" kind="secondary" onPress={() => setAttempt((x) => x + 1)} />
                </Card>
              )}
              {from > 1
                ? <Btn title={pick(L.earlier, lang)} icon="up" kind="secondary" onPress={showEarlier} />
                : <Btn title={pick(L.playAll, lang)} icon="play" kind="secondary" onPress={() => start(0)} />}
              {from === 1 && n !== 1 && n !== 9 ? <Text style={[T.arabic, { fontFamily: qff, textAlign: 'center', fontSize: arSize(26), lineHeight: arLine(arSize(26), fsAr(44) * z) }]}>بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ</Text> : null}
            </View>
          }
          renderItem={({ item, index }) => (
            <AyahRow a={item} first={index === 0} n={n} view={view} tafsirId={prefs.tafsir} lang={lang} active={now?.idx === item.n - 1}
              arFont={qff} arSize={arSize(24)} arLine={arLine(arSize(24), fsAr(40) * z)} z={z} act={act} />
          )}
          ListFooterComponent={
            <View style={{ gap: 8, marginTop: 12 }}>
              {surahHasSajdah(n) ? <Text style={[T.small, { color: C.greenText }]}>{pick(SAJDAH_NOTE, lang)}</Text> : null}
              <Text style={T.small}>{t('quran.source')}</Text>
            </View>
          }
        />
      )}

      {(now || audioErr) && (
        <InkView style={[{ position: 'absolute', left: 8, right: 8, bottom: 16, borderRadius: 20, backgroundColor: C.ink, padding: 8, flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center' }, shadow]}>
          {/* Dar ekranda ve büyük yazıda düğmeler alt satıra iner: okunan âyetin adı kesilmesin. `flexBasis` ile olmaz:
              telefonda (Yoga) satırın esneyen tek çocuğunda 0 sayılır, satır hiç bölünmez */}
          <View style={{ flex: 1, minWidth: 44 + fs(108) * fontScale, flexDirection: 'row', alignItems: 'center' }}>
            <InkPressable onPress={toggle} accessibilityRole="button" accessibilityLabel={pick(L.toggle, lang)} style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: C.route, alignItems: 'center', justifyContent: 'center' }}>
              <Icon name={audio.paused || audioErr ? 'play' : 'pause'} size={18} color="#FFFFFF" fill="#FFFFFF" />
            </InkPressable>
            <View style={{ flex: 1, paddingHorizontal: 8 }} accessibilityLiveRegion={audioErr ? 'polite' : 'none'}>
              {audioErr ? <Text style={{ color: C.onInk, fontSize: fs(13) }}>{pick(L.audioErr, lang)}</Text> : (
                <>
                  <View style={{ flexDirection: 'row', gap: 5 }}>
                    <Text style={{ ...hs(14.5), flexShrink: 1, color: C.onInk }}>{surahName(n, lang)}</Text>
                    <Text style={{ color: C.onInk, fontSize: fs(14), fontWeight: '700' }}>{now ? d(now.idx + 1) : ''}</Text>
                  </View>
                  <Text style={{ color: C.onInk, opacity: 0.75, fontSize: fs(12) }} numberOfLines={2}>{now?.phase === 'meal' ? `${pick(L.meal, lang)} · ${mealName ?? ''}` : reciter ? pick(reciter.name, lang) : ''}</Text>
                </>
              )}
            </View>
          </View>
          <View style={{ marginStart: 'auto', flexDirection: 'row', alignItems: 'center' }}>
            {!audioErr && (
              <>
                <BarChip label={pick(L.repeat, lang)} text={repeat === 0 ? '∞' : `×${repeat}`} on={repeat !== 1} onPress={() => setRepeat((x) => REPEATS[(REPEATS.indexOf(x) + 1) % REPEATS.length])} />
                <BarChip label={pick(L.speed, lang)} text={`${rate}x`.replace('.', lang === 'tr' ? ',' : '.')} on={rate !== 1}
                  onPress={() => { const x = RATES[(RATES.indexOf(rate) + 1) % RATES.length]; setRate(x); audio.setRate(x); }} />
                <Pressable onPress={() => { if (now && queue.current) playAt(now.idx + 1 < total ? trackAt(now.idx + 1, queue.current.mode) : null); }}
                  accessibilityRole="button" accessibilityLabel={pick(L.next, lang)} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
                  <Icon name="next" size={18} color={C.onInk} fill={C.onInk} />
                </Pressable>
              </>
            )}
            <Pressable onPress={() => { stop(); setAudioErr(false); }} accessibilityRole="button" accessibilityLabel={pick(L.stop, lang)} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
              <Icon name="close" size={18} color={C.onInk} />
            </Pressable>
          </View>
        </InkView>
      )}
      <MarkSheet visible={markFor != null} ayah={markFor ?? 1} surah={n} lang={lang} bookmarks={bookmarks}
        onPick={(bm) => { saveBookmark({ ...bm, surah: n, ayah: markFor ?? 1 }); setMarkFor(null); }} onClose={() => setMarkFor(null)} />
      <GoToSheet visible={sheet === 'goto'} lang={lang} bookmarks={bookmarks} onClose={() => setSheet(null)}
        onGo={(t, bId) => {
          setSheet(null);
          const [ts, ta] = t.kind === 'ayah' ? [t.s, t.a] : t.kind === 'page' ? pageAyahs(t.p)[0] : JUZ_STARTS[t.j - 1];
          if (ts === n && !bId) { goTo(ta); return; }
          router.replace({ pathname: '/kuran/[sure]', params: { sure: String(ts), a: String(ta), ...(bId ? { b: bId } : null) } });
        }} />
      <ModeSheet visible={sheet === 'view'} lang={lang} value={view} zoom={z} onClose={() => setSheet(null)}
        onZoom={(nz) => setPrefs({ zoom: nz })}
        onPick={(v) => {
          setPrefs({ view: v });
          if (isPageMode(v)) { setSheet(null); openReading(v, n, lastSeen.current, { b, replace: true }); }
        }} />
    </SafeAreaView>
  );
}

/** Çalma çubuğundaki küçük seçenek (tekrar, hız); dokunma alanı 44 px */
function BarChip({ label, text, on, onPress }: { label: string; text: string; on: boolean; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" accessibilityLabel={`${label}: ${text}`} style={{ minWidth: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
      {/* Zemini verilmeyen kutu kâğıtla dolar, açık yazı kaybolurdu */}
      <InkView style={{ minWidth: 40, height: 32, paddingHorizontal: 7, borderRadius: 16, borderWidth: 1, borderColor: on ? C.route : C.muted, backgroundColor: C.ink, alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ color: C.onInk, fontSize: fs(12), fontWeight: '700' }}>{text}</Text>
      </InkView>
    </Pressable>
  );
}

/** Âyetin altındaki düğme: görünen hap 34, dokunma alanı 44 px */
function Chipish({ icon, label, hint, onPress }: { icon: IconName; label?: string; hint?: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" accessibilityLabel={label ?? hint} style={{ minHeight: 44, minWidth: 44, justifyContent: 'center', alignItems: 'flex-start' }}>
      <InkView style={{ flexDirection: 'row', alignItems: 'center', gap: 5, minHeight: 34, paddingHorizontal: 7, borderRadius: 17, backgroundColor: C.surface }}>
        <Icon name={icon} size={15} color={C.accent} fill={icon === 'play' ? C.accent : 'none'} />
        {label ? <Text style={{ fontSize: fs(13), fontWeight: '600', color: C.ink }}>{label}</Text> : null}
      </InkView>
    </Pressable>
  );
}

type RowActs = { play: (i: number) => void; mark: (ayah: number) => void };
type RowProps = { a: FullAyah; first: boolean; n: number; view: QuranView; tafsirId: string; lang: Lang; active: boolean; arFont?: string; arSize: number; arLine: number; z: number; act: RowActs };

/**
 * Tek âyet satırı (sayfa işareti, Arapça, okunuş, meal, düğmeler). Ayrı ve hafızalı: dinlerken yalnız çalan satır,
 * yazı büyütünce yalnız yüklü satırlar yeniden çizilir (önceden her değişiklikte bütün liste yeniden kuruluyordu).
 */
const AyahRow = memo(function AyahRow({ a, first, n, view, tafsirId, lang, active, arFont, arSize, arLine, z, act }: RowProps) {
  const { t } = useI18n();
  const newPage = first || pageOf(n, a.n) !== pageOf(n, a.n - 1);
  const no = lang === 'ar' ? AR_DIGITS(a.n) : String(a.n);
  const sj = isSajdah(n, a.n);
  return (
    <>
      {newPage && <PageMark page={pageOf(n, a.n)} juz={juzOf(n, a.n)} lang={lang} />}
      <InkView line={active ? C.ring : false} style={{ paddingVertical: 14, paddingHorizontal: 8, marginHorizontal: -8, borderRadius: 14, backgroundColor: active ? C.accentSoft : undefined, gap: 8 }}>
        {!active && <InkLine at="bottom" style={{ start: 8, end: 8 }} />}
        <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 12 }}>
          <Medal label={no} size={40} color={sj ? C.greenText : undefined} />
          {view === 'meal' && a.meal ? <Text style={[T.body, { flex: 1, fontSize: fs(17) * z, lineHeight: fs(26) * z, color: C.ink }]}>{a.meal}</Text> : <Text style={[T.arabic, { flex: 1, fontFamily: arFont, fontSize: arSize, lineHeight: arLine }]}>{stripSajdahSign(a.ar)}</Text>}
        </View>
        {sj && (
          <InkView style={{ alignSelf: 'flex-start', paddingHorizontal: 10, paddingVertical: 4, borderRadius: 12, backgroundColor: C.greenTint }}>
            <Text style={{ fontSize: fs(13), fontWeight: '700', color: C.greenText }}>{SAJDAH_SIGN} {pick(L.sajdah, lang)}</Text>
          </InkView>
        )}
        {view === 'ar+meal' && a.translit ? <Text style={{ fontSize: fs(14) * z, fontStyle: 'italic', color: C.muted, lineHeight: fs(20) * z }}>{a.translit}</Text> : null}
        {(view === 'ar+meal' || view === 'tefsir') && a.meal ? <Text style={[T.body, { fontSize: fs(15) * z, lineHeight: fs(22) * z }]}>{a.meal}</Text> : null}
        {view === 'tefsir' ? <TafsirBlock id={tafsirId} s={n} a={a.n} lang={lang} z={z} /> : null}
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', columnGap: 4, marginBottom: -8 }}>
          <Chipish icon="play" label={pick(L.play, lang)} onPress={() => act.play(a.n - 1)} />
          <Chipish icon="tafsir" label={pick(L.tafsir, lang)} onPress={() => router.push({ pathname: '/tefsir', params: { s: String(n), a: String(a.n) } })} />
          <Chipish icon="bookmark" label={pick(L.mark, lang)} onPress={() => act.mark(a.n)} />
          <Chipish icon="share" hint={pick(L.share, lang)} onPress={() => shareText(t, [a.ar, a.meal, `${surahName(n, lang)}, ${a.n}`].filter(Boolean).join('\n'))} />
        </View>
      </InkView>
    </>
  );
});

/** "Tefsirli" biçimde âyetin altındaki tefsir (seçili tefsir kaynağı; satır göründüğünde yüklenir, cihazda saklanır). */
function TafsirBlock({ id, s, a, lang, z }: { id: string; s: number; a: number; lang: Lang; z: number }) {
  const r = useAsync(() => getTafsir(id, s, a), [id, s, a]);
  const src = TAFSIRS.find((x) => x.id === id);
  const rtl = src?.lang === 'ar' || src?.lang === 'ur' || src?.lang === 'fa' || src?.lang === 'ps' || src?.lang === 'ug';
  return (
    <InkView style={{ gap: 6, padding: 12, borderRadius: 14, backgroundColor: C.surface }}>
      <Text style={{ fontSize: fs(12), fontWeight: '700', color: C.accent }}>{pick(L.tafsir, lang)}{src ? ` · ${src.name}` : ''}</Text>
      {r.loading ? <ActivityIndicator color={C.accent} /> : r.error ? (
        <Text style={T.small}>{pick(L.tafsirErr, lang)}</Text>
      ) : r.data ? (
        <Text style={[T.body, { fontSize: fs(14.5) * z, lineHeight: fs(22) * z, ...textDir(rtl) }]}>{r.data}</Text>
      ) : null}
    </InkView>
  );
}
