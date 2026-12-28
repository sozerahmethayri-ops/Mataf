// Canlı hutbe çevirisi (0.27.0, proje sahibinin isteği): hutbeyi mikrofondan dinler, yazıya döker ve telefonda
// çevirir. Konuşma tanıma telefonun konuşma hizmetiyle (Android'de Google; internet ister, dilin modeli inikse
// internetsiz de çalışır), çeviri ML Kit'le telefonda (modules/mataf-translate; dil modeli bir kez iner, ~30 MB).
// Ses ve yazı kaydedilmez; ekran kararmaz. Android 13+ sürekli dinler; daha eskilerde ve kesintide kendiliğinden yeniden
// başlar (art arda hata olursa bekleyerek, sonunda durur). Web'de (Chrome, Safari) yalnız yazıya döker, çeviri yok.
import { activateKeepAwakeAsync, deactivateKeepAwake } from 'expo-keep-awake';
import { ExpoSpeechRecognitionModule, useSpeechRecognitionEvent } from 'expo-speech-recognition';
import { useEffect, useRef, useState } from 'react';
import { AppState, Linking, Platform, ScrollView, Text, View, type NativeScrollEvent, type NativeSyntheticEvent, type ScrollViewInstance } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Btn, Card, Header, IconBtn, Segmented, T, TextBtn, textDir } from '@/components/ui';
import { C, fs, fsAr } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { logError } from '@/services/errorLog';
import { CAP_LANGS, EMPTY_CAPTION, LOCALE, captionText, errorAction, needsTranslation, onResult, setTranslation, type CapLang } from '@/services/liveCaption';
import { shareText } from '@/services/share';
import { usePersisted } from '@/services/usePersisted';
import MatafTranslate from '../../modules/mataf-translate';

const L = {
  title: { tr: 'Canlı hutbe çevirisi', en: 'Live sermon translation', ar: 'الترجمة الحية للخطبة' },
  sub: { tr: 'Dinler, yazıya döker, çevirir', en: 'Listens, transcribes, translates', ar: 'يستمع ويكتب ويترجم' },
  from: { tr: 'Hutbenin dili', en: 'Sermon language', ar: 'لغة الخطبة' },
  to: { tr: 'Çeviri dili', en: 'Translate into', ar: 'الترجمة إلى' },
  ar: { tr: 'Arapça', en: 'Arabic', ar: 'العربية' },
  trL: { tr: 'Türkçe', en: 'Turkish', ar: 'التركية' },
  en: { tr: 'İngilizce', en: 'English', ar: 'الإنجليزية' },
  start: { tr: 'Dinlemeye başla', en: 'Start listening', ar: 'ابدأ الاستماع' },
  stop: { tr: 'Durdur', en: 'Stop', ar: 'إيقاف' },
  listening: { tr: 'Dinleniyor… Telefonu hoparlöre yakın tutun.', en: 'Listening… Keep the phone near a speaker.', ar: 'جارٍ الاستماع… قرّب الهاتف من مكبر الصوت.' },
  empty: { tr: '“Dinlemeye başla”ya basın; konuşulanlar burada yazıya dökülür, altında çevirisi çıkar.', en: 'Tap “Start listening”; the words appear here with the translation below.', ar: 'اضغط «ابدأ الاستماع»؛ يظهر الكلام هنا وتحته الترجمة.' },
  noService: { tr: 'Bu telefonda konuşma tanıma yok. Android’de Google uygulaması ya da “Konuşma Hizmetleri” açık olmalı.', en: 'Speech recognition is not available on this phone. On Android, the Google app or “Speech Services” must be enabled.', ar: 'التعرف على الكلام غير متاح في هذا الهاتف. يلزم تفعيل تطبيق Google أو «خدمات الكلام».' },
  noServiceWeb: { tr: 'Bu tarayıcıda konuşma tanıma yok. iPhone’da Safari, bilgisayarda Chrome ile açın.', en: 'This browser has no speech recognition. Use Safari on iPhone or Chrome on a computer.', ar: 'لا يتوفر التعرف على الكلام في هذا المتصفح. استخدم سفاري على الآيفون أو كروم على الحاسوب.' },
  noMic: { tr: 'Mikrofon izni verilmedi. Telefonun ayarlarından MATAF’a mikrofon izni verin.', en: 'Microphone permission was not given. Allow the microphone for MATAF in the phone settings.', ar: 'لم يُمنح إذن الميكروفون. اسمح به لتطبيق MATAF من إعدادات الهاتف.' },
  noMicWeb: { tr: 'Mikrofon izni verilmedi. Tarayıcının ayarlarından bu siteye mikrofon izni verin.', en: 'Microphone permission was not given. Allow the microphone for this site in the browser settings.', ar: 'لم يُمنح إذن الميكروفون. اسمح به لهذا الموقع من إعدادات المتصفح.' },
  settings: { tr: 'Ayarları aç', en: 'Open settings', ar: 'افتح الإعدادات' },
  noLang: { tr: 'Bu dil telefonunuzun konuşma tanımasında yok.', en: 'This language is not available in your phone’s speech recognition.', ar: 'هذه اللغة غير متاحة في التعرف على الكلام بهاتفك.' },
  net: { tr: 'Konuşma tanıma internet istiyor; internetsiz tanıma deneniyor.', en: 'Speech recognition needs internet; trying offline recognition.', ar: 'التعرف على الكلام يحتاج الإنترنت؛ تجري محاولة دون اتصال.' },
  tooMany: { tr: 'Dinleme art arda kesildi ve durdu. Biraz sonra yeniden deneyin.', en: 'Listening kept failing and stopped. Try again in a moment.', ar: 'توقف الاستماع بعد أخطاء متكررة. حاول بعد قليل.' },
  mReady: { tr: 'Çeviri telefonda hazır, internetsiz çalışır.', en: 'Translation is ready on the phone and works offline.', ar: 'الترجمة جاهزة على الهاتف وتعمل دون اتصال.' },
  mNeed: { tr: 'Çeviri için bir kez ≈\u00a030 MB dil modeli iner. Wi-Fi’dayken şimdi indirin; indirmezseniz dinlemeye başlayınca iner.', en: 'Translation needs a one-time language download of ≈\u00a030 MB. Download it now on Wi-Fi; otherwise it starts when you begin listening.', ar: 'تحتاج الترجمة إلى تنزيل نموذج اللغة مرة واحدة (≈\u00a030 م.ب). نزّله الآن عبر Wi-Fi، وإلا بدأ التنزيل عند بدء الاستماع.' },
  mGet: { tr: 'Dil modelini indir', en: 'Download language', ar: 'نزّل نموذج اللغة' },
  mBusy: { tr: 'Dil modeli iniyor…', en: 'Downloading the language…', ar: 'جارٍ تنزيل نموذج اللغة…' },
  mFail: { tr: 'Dil modeli inemedi; internet açıkken yeniden deneyin. Bu arada yalnız yazıya dökülür.', en: 'The language download failed; try again online. Meanwhile only the transcript is shown.', ar: 'تعذّر تنزيل نموذج اللغة؛ أعد المحاولة مع الإنترنت. حتى ذلك الحين يظهر النص فقط.' },
  mNone: { tr: 'Çeviri yalnız Android uygulamasında; burada yalnız yazıya dökülür.', en: 'Translation works only in the Android app; here you get the transcript only.', ar: 'الترجمة في تطبيق أندرويد فقط؛ هنا يظهر النص فقط.' },
  same: { tr: 'Hutbe ve çeviri dili aynı: yalnız yazıya dökülür.', en: 'Same language: transcript only.', ar: 'اللغة نفسها: يظهر النص فقط.' },
  share: { tr: 'Metni paylaş', en: 'Share the text', ar: 'شارك النص' },
  note: { tr: 'Makine çevirisidir; dinî ifadelerde hata olabilir. Mescid-i Haram ve Mescid-i Nebevî’de resmî tercüme hizmetini de kullanabilirsiniz. Ses kaydedilmez; konuşma tanıma için ses telefonun konuşma hizmetine gider, çeviri telefonda yapılır.', en: 'This is machine translation and may contain errors in religious terms. The two Holy Mosques also offer official translation. No audio is stored; speech goes to the phone’s speech service for recognition, translation runs on the phone.', ar: 'هذه ترجمة آلية وقد تخطئ في العبارات الدينية. تتوفر في الحرمين ترجمة رسمية أيضًا. لا يُحفظ الصوت؛ يُرسل الكلام إلى خدمة الكلام في الهاتف للتعرف عليه، والترجمة تتم على الهاتف.' },
} satisfies Record<string, ML>;

const NAME: Record<CapLang, ML> = { ar: L.ar, tr: L.trL, en: L.en };
const WEB = Platform.OS === 'web';
type Msg = 'noService' | 'noServiceWeb' | 'noMic' | 'noMicWeb' | 'noLang' | 'net' | 'tooMany';
const NO_SERVICE: Msg = WEB ? 'noServiceWeb' : 'noService';
const NO_MIC: Msg = WEB ? 'noMicWeb' : 'noMic';
type Model = 'checking' | 'need' | 'busy' | 'ready' | 'failed' | 'none';
/** Android 13+ sürekli dinler (daha eskide her cümlede durur, yeniden başlatılır) */
const CONTINUOUS = Platform.OS !== 'android' || Number(Platform.Version) >= 33;

export default function HutbeCanli() {
  const { t, lang, rtl } = useI18n();
  const [prefs, setPrefs] = usePersisted<{ src: CapLang; dst: CapLang | null }>('hutbe:prefs', { src: 'ar', dst: null });
  const src = prefs.src;
  const dst: CapLang = prefs.dst ?? lang;
  const translate = needsTranslation(src, dst);
  const [cap, setCap] = useState(EMPTY_CAPTION);
  const [on, setOn] = useState(false);
  const [msg, setMsg] = useState<Msg | null>(null);
  const [model, setModel] = useState<Model>(MatafTranslate ? 'checking' : 'none');
  const want = useRef(false);
  const offline = useRef(false);
  const fails = useRef(0);
  const asked = useRef(new Map<number, number>());
  const scroll = useRef<ScrollViewInstance>(null);
  const atEnd = useRef(true);

  // Dil modeli telefonda mı (dil değişince yeniden bakılır)
  useEffect(() => {
    if (!MatafTranslate || !translate) return;
    let live = true;
    MatafTranslate.isReady(src, dst).then((ok) => live && setModel(ok ? 'ready' : 'need')).catch(() => live && setModel('need'));
    return () => { live = false; };
  }, [src, dst, translate]);

  // Kesin satırları çevir; çevrilemeyen satır yeni satır gelince iki kez daha denenir
  useEffect(() => {
    if (!MatafTranslate || !translate || model !== 'ready') return;
    for (const l of cap.lines) {
      const tries = asked.current.get(l.id) ?? 0;
      if (l.tr !== undefined || l.lang !== src || tries >= 3 || tries < 0) continue;
      asked.current.set(l.id, -1);
      MatafTranslate.translate(l.text, src, dst)
        .then((x) => setCap((c) => setTranslation(c, l.id, x)))
        .catch((e: unknown) => { logError(e, 'hutbe-ceviri'); asked.current.set(l.id, tries + 1); });
    }
  }, [cap.lines, model, src, dst, translate]);

  // Ekrandan çıkınca dinleme biter
  useEffect(() => () => {
    want.current = false;
    try { ExpoSpeechRecognitionModule.abort(); } catch { /* başlamamıştı */ }
    deactivateKeepAwake('hutbe').catch(() => undefined);
  }, []);

  const begin = () => {
    try {
      ExpoSpeechRecognitionModule.start({
        lang: LOCALE[src], interimResults: true, continuous: CONTINUOUS, maxAlternatives: 1,
        requiresOnDeviceRecognition: offline.current, addsPunctuation: false, recordingOptions: { persist: false },
      });
    } catch (e) { logError(e, 'hutbe-dinle'); }
  };

  const download = async () => {
    if (!MatafTranslate) return;
    setModel('busy');
    try { await MatafTranslate.prepare(src, dst, false); setModel('ready'); } catch (e) { logError(e, 'hutbe-model'); setModel('failed'); }
  };

  const halt = (why: Msg | null) => {
    want.current = false;
    setOn(false);
    setMsg(why);
    deactivateKeepAwake('hutbe').catch(() => undefined);
  };

  const startListening = async () => {
    setMsg(null);
    if (!ExpoSpeechRecognitionModule.isRecognitionAvailable()) { setMsg(NO_SERVICE); return; }
    const perm = await ExpoSpeechRecognitionModule.requestPermissionsAsync().catch(() => ({ granted: false }));
    if (!perm.granted) { setMsg(NO_MIC); return; }
    want.current = true;
    fails.current = 0;
    atEnd.current = true;
    setOn(true);
    activateKeepAwakeAsync('hutbe').catch(() => undefined);
    begin();
    if (MatafTranslate && translate && (model === 'need' || model === 'failed')) void download();
  };

  const stopListening = () => {
    halt(null);
    try { ExpoSpeechRecognitionModule.stop(); } catch { /* zaten durmuş */ }
  };

  // Uygulama arka plana geçince mikrofon kapanır (telefon zaten arka planda dinletmiyor, boşuna yeniden deniyordu)
  useEffect(() => {
    const sub = AppState.addEventListener('change', (s) => {
      if (s !== 'background' || !want.current) return;
      want.current = false;
      setOn(false);
      try { ExpoSpeechRecognitionModule.stop(); } catch { /* zaten durmuş */ }
      deactivateKeepAwake('hutbe').catch(() => undefined);
    });
    return () => sub.remove();
  }, []);

  useSpeechRecognitionEvent('result', (e) => {
    fails.current = 0;
    setCap((c) => onResult(c, e.results[0]?.transcript ?? '', e.isFinal, Date.now(), src));
  });
  useSpeechRecognitionEvent('error', (e) => {
    const act = errorAction(e.error);
    if (act === 'stop') halt(e.error === 'language-not-supported' ? 'noLang' : e.error === 'not-allowed' ? NO_MIC : NO_SERVICE);
    else if (act === 'offline' && !offline.current && ExpoSpeechRecognitionModule.supportsOnDeviceRecognition()) {
      offline.current = true;
      setMsg('net');
    }
    if (e.error !== 'no-speech' && e.error !== 'speech-timeout' && e.error !== 'aborted') fails.current += 1;
  });
  useSpeechRecognitionEvent('end', () => {
    if (!want.current) return;
    if (fails.current > 8) { halt('tooMany'); return; }
    // Kesinti ya da cümle sonu: kısa bekleyip yeniden dinle (hata arttıkça daha uzun bekle)
    setTimeout(() => { if (want.current) begin(); }, Math.min(4000, 250 * 2 ** fails.current));
  });

  const modelLine = !translate ? L.same : model === 'none' ? L.mNone : model === 'ready' ? L.mReady : model === 'busy' ? L.mBusy : model === 'failed' ? L.mFail : model === 'need' ? L.mNeed : null;
  const langOpts = (ids: CapLang[]) => ids.map((v) => ({ value: v, label: pick(NAME[v], lang) }));
  // Kullanıcı eski satırlara bakmak için yukarı kaydırdıysa yeni satır onu aşağı çekmez
  const onScroll = (e: NativeSyntheticEvent<NativeScrollEvent>) => {
    const { contentOffset, contentSize, layoutMeasurement } = e.nativeEvent;
    atEnd.current = contentOffset.y + layoutMeasurement.height > contentSize.height - 80;
  };

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right', 'bottom']}>
      <View style={{ paddingHorizontal: 16, gap: 10 }}>
        <Header back title={pick(L.title, lang)} subtitle={on ? `${pick(NAME[src], lang)}${translate && model !== 'none' ? ` ${rtl ? '←' : '→'} ${pick(NAME[dst], lang)}` : ''}` : pick(L.sub, lang)}
          right={cap.lines.length ? <IconBtn name="share" label={pick(L.share, lang)} onPress={() => { void shareText(t, captionText(cap)); }} /> : undefined} />
        {!on && (
          <View style={{ gap: 6 }}>
            <Text style={T.muted}>{pick(L.from, lang)}</Text>
            <Segmented<CapLang> value={src} options={langOpts(CAP_LANGS)} onChange={(v) => setPrefs({ src: v })} />
            {model !== 'none' && (
              <>
                <Text style={T.muted}>{pick(L.to, lang)}</Text>
                <Segmented<CapLang> value={dst} options={langOpts(['tr', 'en', 'ar'])} onChange={(v) => setPrefs({ dst: v })} />
              </>
            )}
          </View>
        )}
        {on ? <Btn title={pick(L.stop, lang)} icon="stop" kind="secondary" onPress={stopListening} />
          : <Btn title={pick(L.start, lang)} icon="mic" onPress={() => void startListening()} />}
        {on && <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.accent }}>{pick(L.listening, lang)}</Text>}
        {!!msg && <Text accessibilityRole="alert" style={{ fontSize: fs(15), fontWeight: '600', color: msg === 'net' ? C.limited : C.closed }}>{pick(L[msg], lang)}</Text>}
        {msg === 'noMic' && <TextBtn title={pick(L.settings, lang)} icon="settings" color={C.accent} style={{ alignSelf: 'flex-start', paddingHorizontal: 0 }} onPress={() => { Linking.openSettings().catch(() => undefined); }} />}
        {modelLine && !(on && model === 'ready') && <Text style={T.muted}>{pick(modelLine, lang)}</Text>}
        {translate && (model === 'need' || model === 'failed') && (
          <Btn title={pick(L.mGet, lang)} kind="secondary" icon="data" onPress={() => void download()} />
        )}
      </View>

      <ScrollView ref={scroll} style={{ flex: 1, marginTop: 10 }} contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24, gap: 14 }}
        onScroll={onScroll} scrollEventThrottle={100} onContentSizeChange={() => { if (atEnd.current) scroll.current?.scrollToEnd({ animated: true }); }}>
        {/* Uyarı en üstte: altta olsaydı yeni satırların yerini kaplıyordu */}
        <Card><Text style={T.muted}>{pick(L.note, lang)}</Text></Card>
        {!on && !cap.lines.length && !cap.interim && <Text style={T.body}>{pick(L.empty, lang)}</Text>}
        {cap.lines.map((l) => {
          // Çeviri gelecekse konuşulan küçük, çeviri büyük; gelmeyecekse konuşulan büyük
          const both = l.tr !== undefined || (needsTranslation(l.lang, dst) && l.lang === src && (model === 'ready' || model === 'busy'));
          return (
            <View key={l.id} style={{ gap: 4 }}>
              <Line text={l.text} lang={l.lang} small={both} />
              {both && <Line text={l.tr ?? '…'} lang={dst} />}
            </View>
          );
        })}
        {!!cap.interim && <Line text={cap.interim} lang={src} small />}
      </ScrollView>
    </SafeAreaView>
  );
}

/** Bir satır: kendi dilinin yönüne yaslanır */
function Line({ text, lang, small }: { text: string; lang: CapLang; small?: boolean }) {
  const ar = lang === 'ar';
  const size = ar ? fsAr(small ? 18 : 24) : fs(small ? 15 : 19);
  return <Text style={[{ fontSize: size, lineHeight: size * (ar ? 1.65 : 1.42), fontWeight: small ? '400' : '600', color: small ? C.muted : C.ink }, textDir(ar)]}>{text}</Text>;
}
