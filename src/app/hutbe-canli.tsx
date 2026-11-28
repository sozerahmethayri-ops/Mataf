// Canlı hutbe çevirisi (0.27.0, proje sahibinin isteği): hutbeyi mikrofondan dinler, yazıya döker ve telefonda
// çevirir. Konuşma tanıma telefonun konuşma hizmetiyle (Android'de Google; internet ister, dilin modeli inikse
// internetsiz de çalışır), çeviri ML Kit'le telefonda (modules/mataf-translate; dil modeli bir kez iner, ~30 MB).
// Ses ve yazı kaydedilmez; ekran kararmaz. Android 13+ sürekli dinler; daha eskilerde ve kesintide kendiliğinden yeniden
// başlar (art arda hata olursa bekleyerek, sonunda durur). Web'de (Chrome, Safari) yalnız yazıya döker, çeviri yok.
import { activateKeepAwakeAsync, deactivateKeepAwake } from 'expo-keep-awake';
import { ExpoSpeechRecognitionModule, useSpeechRecognitionEvent } from 'expo-speech-recognition';
import { useEffect, useRef, useState } from 'react';
import { Platform, ScrollView, Share, Text, View, type ScrollViewInstance } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Btn, Card, Header, IconBtn, Segmented, T } from '@/components/ui';
import { C, fs, fsAr } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { logError } from '@/services/errorLog';
import { CAP_LANGS, EMPTY_CAPTION, LOCALE, captionText, errorAction, needsTranslation, onResult, setTranslation, type CapLang } from '@/services/liveCaption';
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
  noMic: { tr: 'Mikrofon izni verilmedi. Ayarlar’dan MATAF’a mikrofon izni verin.', en: 'Microphone permission was not given. Allow the microphone for MATAF in Settings.', ar: 'لم يُمنح إذن الميكروفون. اسمح به لـ MATAF من الإعدادات.' },
  noLang: { tr: 'Bu dil telefonunuzun konuşma tanımasında yok.', en: 'This language is not available in your phone’s speech recognition.', ar: 'هذه اللغة غير متاحة في التعرف على الكلام بهاتفك.' },
  net: { tr: 'Konuşma tanıma internet istiyor; internetsiz tanıma deneniyor.', en: 'Speech recognition needs internet; trying offline recognition.', ar: 'التعرف على الكلام يحتاج الإنترنت؛ تجري محاولة دون اتصال.' },
  tooMany: { tr: 'Dinleme art arda kesildi ve durdu. Biraz sonra yeniden deneyin.', en: 'Listening kept failing and stopped. Try again in a moment.', ar: 'توقف الاستماع بعد أخطاء متكررة. حاول بعد قليل.' },
  mReady: { tr: 'Çeviri telefonda hazır, internetsiz çalışır.', en: 'Translation is ready on the phone and works offline.', ar: 'الترجمة جاهزة على الهاتف وتعمل دون اتصال.' },
  mNeed: { tr: 'Çeviri için dil modeli bir kez indirilir (≈ 30 MB). Wi-Fi’dayken indirin.', en: 'Translation needs a one-time language download (≈ 30 MB). Download on Wi-Fi.', ar: 'تحتاج الترجمة إلى تنزيل نموذج اللغة مرة واحدة (≈ 30 م.ب). نزّله عبر Wi-Fi.' },
  mGet: { tr: 'Dil modelini indir', en: 'Download language', ar: 'نزّل نموذج اللغة' },
  mBusy: { tr: 'Dil modeli iniyor…', en: 'Downloading the language…', ar: 'جارٍ تنزيل نموذج اللغة…' },
  mFail: { tr: 'Dil modeli inemedi; internet açıkken yeniden deneyin. Bu arada yalnız yazıya dökülür.', en: 'The language download failed; try again online. Meanwhile only the transcript is shown.', ar: 'تعذّر تنزيل نموذج اللغة؛ أعد المحاولة مع الإنترنت. حتى ذلك الحين يظهر النص فقط.' },
  mNone: { tr: 'Çeviri yalnız Android uygulamasında; burada yalnız yazıya dökülür.', en: 'Translation works only in the Android app; here you get the transcript only.', ar: 'الترجمة في تطبيق أندرويد فقط؛ هنا يظهر النص فقط.' },
  same: { tr: 'Hutbe ve çeviri dili aynı: yalnız yazıya dökülür.', en: 'Same language: transcript only.', ar: 'اللغة نفسها: يظهر النص فقط.' },
  share: { tr: 'Metni paylaş', en: 'Share the text', ar: 'شارك النص' },
  note: { tr: 'Makine çevirisidir; dinî ifadelerde hata olabilir. Mescid-i Haram ve Mescid-i Nebevî’de resmî tercüme hizmetini de kullanabilirsiniz. Ses kaydedilmez; konuşma tanıma için ses telefonun konuşma hizmetine gider, çeviri telefonda yapılır.', en: 'This is machine translation and may contain errors in religious terms. The two Holy Mosques also offer official translation. No audio is stored; speech goes to the phone’s speech service for recognition, translation runs on the phone.', ar: 'هذه ترجمة آلية وقد تخطئ في العبارات الدينية. تتوفر في الحرمين ترجمة رسمية أيضًا. لا يُحفظ الصوت؛ يُرسل الكلام إلى خدمة الكلام في الهاتف للتعرف عليه، والترجمة تتم على الهاتف.' },
} satisfies Record<string, ML>;

const NAME: Record<CapLang, ML> = { ar: L.ar, tr: L.trL, en: L.en };
type Model = 'checking' | 'need' | 'busy' | 'ready' | 'failed' | 'none';
/** Android 13+ sürekli dinler (daha eskide her cümlede durur, yeniden başlatılır) */
const CONTINUOUS = Platform.OS !== 'android' || Number(Platform.Version) >= 33;

export default function HutbeCanli() {
  const { lang } = useI18n();
  const lg = lang as Lang;
  const [prefs, setPrefs] = usePersisted<{ src: CapLang; dst: CapLang | null }>('hutbe:prefs', { src: 'ar', dst: null });
  const src = prefs.src;
  const dst: CapLang = prefs.dst ?? (CAP_LANGS.includes(lg as CapLang) ? (lg as CapLang) : 'tr');
  const translate = needsTranslation(src, dst);
  const [cap, setCap] = useState(EMPTY_CAPTION);
  const [on, setOn] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [model, setModel] = useState<Model>(MatafTranslate ? 'checking' : 'none');
  const want = useRef(false);
  const offline = useRef(false);
  const fails = useRef(0);
  const asked = useRef(new Set<number>());
  const scroll = useRef<ScrollViewInstance>(null);

  // Dil modeli telefonda mı (dil değişince yeniden bakılır)
  useEffect(() => {
    if (!MatafTranslate || !translate) return;
    let live = true;
    MatafTranslate.isReady(src, dst).then((ok) => live && setModel(ok ? 'ready' : 'need')).catch(() => live && setModel('need'));
    return () => { live = false; };
  }, [src, dst, translate]);

  // Kesin satırları çevir (her satır bir kez)
  useEffect(() => {
    if (!MatafTranslate || !translate || model !== 'ready') return;
    for (const l of cap.lines) {
      if (l.tr !== undefined || asked.current.has(l.id)) continue;
      asked.current.add(l.id);
      MatafTranslate.translate(l.text, src, dst)
        .then((t) => setCap((c) => setTranslation(c, l.id, t)))
        .catch((e: unknown) => { logError(e, 'hutbe-ceviri'); setCap((c) => setTranslation(c, l.id, '…')); });
    }
  }, [cap.lines, model, src, dst, translate]);

  // Ekrandan çıkınca dinleme biter
  useEffect(() => () => {
    want.current = false;
    try { ExpoSpeechRecognitionModule.abort(); } catch { /* başlamamıştı */ }
    deactivateKeepAwake('hutbe');
  }, []);

  const begin = () => {
    ExpoSpeechRecognitionModule.start({
      lang: LOCALE[src], interimResults: true, continuous: CONTINUOUS, maxAlternatives: 1,
      requiresOnDeviceRecognition: offline.current, addsPunctuation: false, recordingOptions: { persist: false },
    });
  };

  const download = async () => {
    if (!MatafTranslate) return;
    setModel('busy');
    try { await MatafTranslate.prepare(src, dst, false); setModel('ready'); } catch (e) { logError(e, 'hutbe-model'); setModel('failed'); }
  };

  const startListening = async () => {
    setMsg(null);
    if (!ExpoSpeechRecognitionModule.isRecognitionAvailable()) { setMsg(pick(L.noService, lg)); return; }
    const perm = await ExpoSpeechRecognitionModule.requestPermissionsAsync();
    if (!perm.granted) { setMsg(pick(L.noMic, lg)); return; }
    want.current = true;
    fails.current = 0;
    setOn(true);
    activateKeepAwakeAsync('hutbe').catch(() => undefined);
    begin();
    if (MatafTranslate && translate && (model === 'need' || model === 'failed')) void download();
  };

  const stopListening = () => {
    want.current = false;
    setOn(false);
    try { ExpoSpeechRecognitionModule.stop(); } catch { /* zaten durmuş */ }
    deactivateKeepAwake('hutbe');
  };

  useSpeechRecognitionEvent('result', (e) => {
    fails.current = 0;
    setCap((c) => onResult(c, e.results[0]?.transcript ?? '', e.isFinal, Date.now()));
  });
  useSpeechRecognitionEvent('error', (e) => {
    const act = errorAction(e.error);
    if (act === 'stop') {
      want.current = false;
      setOn(false);
      deactivateKeepAwake('hutbe');
      setMsg(pick(e.error === 'language-not-supported' ? L.noLang : e.error === 'not-allowed' ? L.noMic : L.noService, lg));
    } else if (act === 'offline' && !offline.current && ExpoSpeechRecognitionModule.supportsOnDeviceRecognition()) {
      offline.current = true;
      setMsg(pick(L.net, lg));
    }
    if (e.error !== 'no-speech' && e.error !== 'speech-timeout' && e.error !== 'aborted') fails.current += 1;
  });
  useSpeechRecognitionEvent('end', () => {
    if (!want.current) return;
    if (fails.current > 8) { stopListening(); setMsg(pick(L.tooMany, lg)); return; }
    // Kesinti ya da cümle sonu: kısa bekleyip yeniden dinle (hata arttıkça daha uzun bekle)
    setTimeout(() => { if (want.current) begin(); }, Math.min(4000, 250 * 2 ** fails.current));
  });

  const modelLine = !translate ? pick(L.same, lg) : model === 'none' ? pick(L.mNone, lg) : model === 'ready' ? pick(L.mReady, lg)
    : model === 'busy' ? pick(L.mBusy, lg) : model === 'failed' ? pick(L.mFail, lg) : model === 'need' ? pick(L.mNeed, lg) : '';
  const langOpts = (ids: CapLang[]) => ids.map((v) => ({ value: v, label: pick(NAME[v], lg) }));
  const srcAr = src === 'ar';

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right', 'bottom']}>
      <View style={{ paddingHorizontal: 16, gap: 10 }}>
        <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)}
          right={cap.lines.length ? <IconBtn name="share" label={pick(L.share, lg)} onPress={() => Share.share({ message: captionText(cap) })} /> : undefined} />
        <View style={{ gap: 6, opacity: on ? 0.5 : 1 }} pointerEvents={on ? 'none' : 'auto'}>
          <Text style={T.small}>{pick(L.from, lg)}</Text>
          <Segmented<CapLang> value={src} options={langOpts(CAP_LANGS)} onChange={(v) => setPrefs({ src: v })} />
          <Text style={T.small}>{pick(L.to, lg)}</Text>
          <Segmented<CapLang> value={dst} options={langOpts(['tr', 'en', 'ar'])} onChange={(v) => setPrefs({ dst: v })} />
        </View>
        {on ? <Btn title={pick(L.stop, lg)} icon="stop" kind="secondary" onPress={stopListening} />
          : <Btn title={pick(L.start, lg)} icon="speaker" onPress={() => void startListening()} />}
        {on && <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.accent }}>{pick(L.listening, lg)}</Text>}
        {!!msg && <Text style={{ fontSize: fs(14), fontWeight: '600', color: C.closed }}>{msg}</Text>}
        {!!modelLine && (
          <View style={{ gap: 8 }}>
            <Text style={T.small}>{modelLine}</Text>
            {translate && (model === 'need' || model === 'failed') && (
              <Btn title={pick(L.mGet, lg)} kind="secondary" icon="data" style={{ alignSelf: 'flex-start' }} onPress={() => void download()} />
            )}
          </View>
        )}
      </View>

      <ScrollView ref={scroll} style={{ flex: 1, marginTop: 10 }} contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24, gap: 14 }}
        onContentSizeChange={() => scroll.current?.scrollToEnd({ animated: true })}>
        {!cap.lines.length && !cap.interim && <Text style={[T.muted, { marginTop: 8 }]}>{pick(L.empty, lg)}</Text>}
        {cap.lines.map((l) => (
          <View key={l.id} style={{ gap: 4 }}>
            <Text style={srcAr ? { fontSize: fsAr(translate ? 18 : 24), lineHeight: fsAr(translate ? 30 : 38), color: translate ? C.muted : C.ink, textAlign: 'right', writingDirection: 'rtl' }
              : { fontSize: fs(translate ? 14 : 19), lineHeight: fs(translate ? 20 : 27), color: translate ? C.muted : C.ink }}>{l.text}</Text>
            {translate && (
              <Text style={dst === 'ar' ? { fontSize: fsAr(22), lineHeight: fsAr(36), fontWeight: '600', color: C.ink, textAlign: 'right', writingDirection: 'rtl' }
                : { fontSize: fs(19), lineHeight: fs(27), fontWeight: '600', color: C.ink }}>{l.tr ?? '…'}</Text>
            )}
          </View>
        ))}
        {!!cap.interim && (
          <Text style={{ fontSize: srcAr ? fsAr(18) : fs(15), color: C.muted, fontStyle: 'italic', textAlign: srcAr ? 'right' : 'auto', writingDirection: srcAr ? 'rtl' : 'auto' }}>{cap.interim}</Text>
        )}
        <Card style={{ marginTop: 8 }}><Text style={T.small}>{pick(L.note, lg)}</Text></Card>
      </ScrollView>
    </SafeAreaView>
  );
}
