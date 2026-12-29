// Ezan bildirimleri ayarları: kaç dakika önce, hangi vakitler, hangi ses, kendi ezan kaydınız.
import { createAudioPlayer, setAudioModeAsync, type AudioPlayer } from 'expo-audio';
import * as DocumentPicker from 'expo-document-picker';
import { Directory, File, Paths } from 'expo-file-system';
import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { AppState, Linking, Platform, Pressable, Text, View } from 'react-native';

import { playAdhan, stopAdhan } from '@/components/AdhanHost';
import { Icon } from '@/components/Icon';
import { InkCheck, InkLine, InkPressable, InkView } from '@/components/ink';
import { PlaceChips } from '@/components/PlaceChips';
import { Btn, Card, Chip, Header, Screen, SectionTitle, T, ToggleRow, a11y } from '@/components/ui';
import { C } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { count, dateText, duration } from '@/i18n/format';
import { BEFORE_CHOICES, DEFAULT_NOTIF, SOUNDS, prayerName, type NotifPrefs, type SoundId } from '@/services/adhanPlan';
import { NOTIF_KEY, PLAN_DAYS, applySchedule, askExactAlarm, exactAlarmGranted, loadNotifPrefs, mergeNotif, notifBlocked, notificationsSupported, sendTest, unblockNotif, type ApplyResult } from '@/services/adhanNotify';
import { deviceZone } from '@/services/country';
import { fixLocation, locationAllowed } from '@/services/location';
import { takeSound } from '@/services/oneSound';
import { ownAdhanSupported } from '@/services/ownAdhan';
import type { PrayerKey } from '@/services/prayer';
import { feedFile, type FeedPlace } from '@/services/prayerFeed';
import { useSavedPlace } from '@/services/prayerPlace';
import { APK_URL, WEB_URL } from '@/services/shareApp';
import { usePersisted } from '@/services/usePersisted';
import { refreshWidgetTicks, setOngoingPrayer } from '@/services/widgetSync';

const L = {
  title: { tr: 'Ezan bildirimleri', en: 'Adhan notifications', ar: 'إشعارات الأذان' },
  enable: { tr: 'Ezan yaklaşınca bildir', en: 'Notify before adhan', ar: 'نبّهني قبل الأذان' },
  ongoing: { tr: 'Bildirim panelinde vakit kutusu', en: 'Prayer times in the notification panel', ar: 'أوقات الصلاة في لوحة الإشعارات' },
  ongoingSub: { tr: 'Sürekli duran kutu: sıradaki vakit, geri sayım ve günün vakitleri. Ses çıkarmaz.', en: 'A persistent box: next prayer, countdown and today’s times. Silent.', ar: 'مربع دائم: الصلاة التالية والعد التنازلي وأوقات اليوم. بلا صوت.' },
  enableSub: { tr: 'Telefon kilitliyken de gelir; internet gerekmez.', en: 'Works with the phone locked; no internet needed.', ar: 'يعمل والهاتف مقفل؛ دون حاجة للإنترنت.' },
  place: { tr: 'Vakitler', en: 'Prayer times for', ar: 'المواقيت حسب' },
  byCity: { tr: 'Konum izni yok: bildirimler seçtiğiniz şehre göre gelir ({c}).', en: 'No location permission: notifications follow the city you chose ({c}).', ar: 'لا يوجد إذن للموقع: تأتي الإشعارات حسب المدينة التي اخترتها ({c}).' },
  before: { tr: 'Ne kadar önce?', en: 'How early?', ar: 'قبل كم؟' },
  none: { tr: 'Önceden yok', en: 'None', ar: 'لا' },
  atTime: { tr: 'Vakit girince de bildir', en: 'Also notify at adhan time', ar: 'نبّهني أيضًا عند الأذان' },
  which: { tr: 'Hangi vakitler?', en: 'Which prayers?', ar: 'أي الصلوات؟' },
  sunriseNote: { tr: 'Güneş: sabah namazının vakti çıkmadan önce uyarır.', en: 'Sunrise: warns before Fajr time ends.', ar: 'الشروق: تنبيه قبل خروج وقت الفجر.' },
  sound: { tr: 'Bildirim sesi', en: 'Notification sound', ar: 'صوت الإشعار' },
  test: { tr: 'Deneme bildirimi gönder (5\u00a0sn)', en: 'Send a test notification (5\u00a0s)', ar: 'أرسل إشعارًا تجريبيًا (5\u00a0ثوانٍ)' },
  testSent: { tr: 'Deneme bildirimi 5 saniye içinde gelecek.', en: 'Test notification arrives in 5 seconds.', ar: 'سيصل الإشعار التجريبي خلال 5 ثوانٍ.' },
  adhan: { tr: 'Ezan sesi', en: 'Adhan recording', ar: 'تسجيل الأذان' },
  adhanInfo: {
    tr: 'Bildirim sesi en çok 30 saniye olabildiği için tam ezan bildirimle çalınamaz. Kendi ezan kaydınızı (mp3, m4a) seçerseniz vakit girdiğinde uygulama açıksa ya da bildirime dokunduğunuzda tamamı okunur.',
    en: 'Notification sounds are limited to 30 seconds, so a full adhan cannot play as the alert. Pick your own adhan recording (mp3, m4a) and it plays in full when the time comes while the app is open, or when you tap the notification.',
    ar: 'لا يتجاوز صوت الإشعار 30 ثانية، لذا لا يمكن تشغيل الأذان كاملًا كتنبيه. اختر تسجيل أذان (mp3، m4a) ليُرفع كاملًا عند دخول الوقت والتطبيق مفتوح، أو عند لمس الإشعار.',
  },
  adhanFull: {
    tr: 'Kendi ezan kaydınızı (mp3, m4a) seçin: vakit girince, uygulama kapalı olsa da tamamı okunur. Durdurmak için bildirime dokunun. Telefon sessizdeyse okunmaz.',
    en: 'Choose your own adhan recording (mp3, m4a). It plays in full at prayer time, even when the app is closed. Tap the notification to stop it. It does not play while the phone is on silent.',
    ar: 'اختر تسجيل الأذان الخاص بك (mp3، m4a) ليُرفع كاملًا عند دخول الوقت حتى لو كان التطبيق مغلقًا. اضغط على الإشعار لإيقافه. ولا يُرفع والهاتف في الوضع الصامت.',
  },
  pick: { tr: 'Ezan kaydı seç', en: 'Choose adhan recording', ar: 'اختر تسجيل الأذان' },
  change: { tr: 'Değiştir', en: 'Change', ar: 'تغيير' },
  remove: { tr: 'Kaldır', en: 'Remove', ar: 'إزالة' },
  listen: { tr: 'Dinle', en: 'Listen', ar: 'استمع' },
  stop: { tr: 'Durdur', en: 'Stop', ar: 'إيقاف' },
  special: { tr: 'Mübarek gün hatırlatması', en: 'Holy day reminder', ar: 'تذكير الأيام المباركة' },
  specialSub: { tr: 'Kandil, Ramazan ve bayramlardan bir önceki akşam. Kurban Bayramı’nda vakit bildirimleri teşrik tekbirini de hatırlatır.', en: 'The evening before holy nights, Ramadan and Eids. During Eid al-Adha the prayer alerts also remind the takbir al-tashriq.', ar: 'في المساء السابق لليالي المباركة ورمضان والأعياد. وفي عيد الأضحى يذكّرك التنبيه بتكبير التشريق أيضًا.' },
  friday: { tr: 'Cuma hatırlatması', en: 'Friday reminder', ar: 'تذكير الجمعة' },
  sahur: { tr: 'Sahura uyandır', en: 'Wake me for suhoor', ar: 'أيقظني للسحور' },
  sahurSub: { tr: 'Ramazan’da her gün imsaktan 1 saat önce, aşağıda seçtiğiniz sesle.', en: 'Every day in Ramadan, 1 hour before Fajr, with the sound chosen below.', ar: 'كل يوم في رمضان قبل الفجر بساعة، بالصوت المختار أدناه.' },
  fridaySub: { tr: 'Cuma sabahı; dokununca Kehf sûresi açılır.', en: 'Friday morning; tap to open Surah al-Kahf.', ar: 'صباح الجمعة؛ اضغط لفتح سورة الكهف.' },
  playAdhan: { tr: 'Vakit girince ezanı oku', en: 'Play adhan at prayer time', ar: 'ارفع الأذان عند دخول الوقت' },
  ok: { tr: 'Kuruldu. İlk bildirim: {t}.', en: 'All set. First notification: {t}.', ar: 'تم الضبط. أول إشعار: {t}.' },
  noPerm: { tr: 'Telefon bildirimlere izin vermiyor, ezan haber verilemiyor. Aşağıya basın; telefonun ayarı açılırsa bildirimleri açın.', en: 'The phone is blocking notifications, so the adhan cannot be announced. Tap below; if the phone’s settings open, turn notifications on.', ar: 'الهاتف يمنع الإشعارات، فلا يمكن التنبيه إلى الأذان. اضغط الزر أدناه، وإن فُتحت إعدادات الهاتف ففعّل الإشعارات.' },
  noLoc: { tr: 'Konumunuz bilinmediği için kurulamadı. Konuma izin verin ya da aşağıdan bir yer seçin.', en: 'Could not be set because your location is unknown. Allow location, or choose a place below.', ar: 'تعذّر الضبط لأن موقعك غير معروف. اسمح بالموقع أو اختر مكانًا أدناه.' },
  working: { tr: 'Bildirimler kuruluyor…', en: 'Setting up the notifications…', ar: 'جارٍ ضبط الإشعارات…' },
  failed: { tr: 'Bildirimler kurulamadı. Anahtarı kapatıp yeniden açın.', en: 'The notifications could not be set up. Turn the switch off and on again.', ar: 'تعذّر ضبط الإشعارات. أوقف المفتاح ثم شغّله من جديد.' },
  allowLoc: { tr: 'Konuma izin ver', en: 'Allow location', ar: 'السماح بالموقع' },
  late: { tr: 'Ezan geç mi geliyor?', en: 'Is the adhan late?', ar: 'هل يتأخر الأذان؟' },
  lateHow: {
    tr: 'Ezan geç geliyor ya da hiç gelmiyorsa telefonun pil tasarrufu uygulamayı durduruyor olabilir. Açılan sayfada “Pil”e girip kısıtlamayı kaldırın (“Kısıtlanmamış”). Xiaomi ve Redmi’de “Otomatik başlatma”yı da açın.',
    en: 'If the adhan comes late or not at all, the phone’s battery saver may be stopping the app. On the page that opens, go to “Battery” and remove the restriction (“Unrestricted”). On Xiaomi and Redmi, also turn on “Autostart”.',
    ar: 'إن تأخر الأذان أو لم يصل فقد يكون موفّر الطاقة في الهاتف يوقف التطبيق. في الصفحة التي تُفتح ادخل إلى «البطارية» وأزل القيود («غير مقيّد»). وفي هواتف Xiaomi وRedmi فعّل أيضًا «التشغيل التلقائي».',
  },
  phoneSettings: { tr: 'Telefonun MATAF ayarını aç', en: 'Open MATAF in phone settings', ar: 'افتح MATAF في إعدادات الهاتف' },
  allow: { tr: 'Bildirimlere izin ver', en: 'Allow notifications', ar: 'السماح بالإشعارات' },
  exactNote: { tr: 'Bildirimler birkaç dakika gecikebilir. Ezan bildirimi ve ana ekran kutusu tam vaktinde gelsin diye “Alarmlar ve hatırlatıcılar” iznini açın.', en: 'Alerts may arrive a few minutes late. Allow “Alarms & reminders” so the adhan alert and the home screen widget change exactly on time.', ar: 'قد تتأخر التنبيهات بضع دقائق. فعّل إذن «المنبهات والتذكيرات» ليصل تنبيه الأذان وتتغير أداة الشاشة الرئيسية في الوقت تمامًا.' },
  exactBtn: { tr: 'İzni aç', en: 'Allow', ar: 'السماح' },
  web: {
    tr: 'Ezan bildirimi yalnız Android uygulamasında var; bu web sürümü bildirim gönderemez.',
    en: 'Adhan notifications exist only in the Android app; this web version cannot send notifications.',
    ar: 'إشعارات الأذان متاحة في تطبيق أندرويد فقط، ولا تستطيع نسخة الويب هذه إرسال إشعارات.',
  },
  feedTitle: { tr: 'Takviminiz haber versin', en: 'Let your calendar remind you', ar: 'دع تقويمك يذكّرك' },
  feed: {
    tr: 'Mekke ya da Medine’deyseniz vakitleri telefonunuzun Takvim uygulamasına ekleyin. Her ezan vaktinde telefonunuz uyarır.',
    en: 'If you are in Makkah or Madinah, add the times to your phone’s Calendar app. Your phone alerts you at every adhan.',
    ar: 'إن كنت في مكة أو المدينة فأضف المواقيت إلى تطبيق التقويم في هاتفك، فينبّهك الهاتف عند كل أذان.',
  },
  feedMakkah: { tr: 'Mekke vakitlerini ekle', en: 'Add Makkah times', ar: 'أضف مواقيت مكة' },
  feedMadinah: { tr: 'Medine vakitlerini ekle', en: 'Add Madinah times', ar: 'أضف مواقيت المدينة' },
  feedHow: {
    tr: 'Açılan pencerede abone olmayı onaylayın. Uyarı gelmezse Takvim’de bu takvimin etkinlik uyarılarını açın.',
    en: 'Confirm the subscription in the window that opens. If no alert comes, turn on event alerts for this calendar in Calendar.',
    ar: 'أكّد الاشتراك في النافذة التي تظهر. إن لم يصلك تنبيه ففعّل تنبيهات الأحداث لهذا التقويم في تطبيق التقويم.',
  },
  // Takvim yer değiştirmeyi bilmez: eve dönen, Ramazan'da akşam uyarısını Mekke'nin saatinde almasın
  feedLeave: {
    tr: 'Oradan ayrılınca takvimi silin, yoksa telefonunuz eski yerin vakitlerinde uyarır.',
    en: 'When you leave that city, delete the calendar; otherwise your phone keeps alerting you at its times.',
    ar: 'عند مغادرة ذلك المكان احذف التقويم، وإلا ظل الهاتف ينبّهك حسب مواقيته.',
  },
  feedElse: {
    tr: 'Başka yerde vakitlere bakıp telefonunuzun kendi alarmını kurabilirsiniz.',
    en: 'Elsewhere, check the times and set your phone’s own alarm.',
    ar: 'وفي غيرهما اطّلع على المواقيت واضبط منبّه الهاتف.',
  },
  apk: { tr: 'Android uygulamasını indir', en: 'Download the Android app', ar: 'نزّل تطبيق أندرويد' },
  notes: {
    tr: 'Bildirimler {d} için kurulur, uygulamayı her açtığınızda yenilenir.',
    en: 'Notifications are set for {d} ahead and renewed every time you open the app.',
    ar: 'تُضبط الإشعارات لمدة {d} وتتجدد كلما فتحت التطبيق.',
  },
} satisfies Record<string, { tr: string; en: string; ar: string }>;

const PREVIEW: Partial<Record<SoundId, number>> = {
  zil: require('../../assets/sounds/zil.wav'),
  can: require('../../assets/sounds/can_sesi.wav'),
  nagme: require('../../assets/sounds/nagme.wav'),
  damla: require('../../assets/sounds/damla.wav'),
};

const ORDER: PrayerKey[] = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha'];

/** Seçilen kaydı önbellekten kalıcı belgeler klasörüne kopyalar (önbellek sistemce silinebilir). */
function persistAdhan(src: string, name: string, oldUri: string) {
  const dir = new Directory(Paths.document, 'adhan');
  dir.create({ intermediates: true, idempotent: true });
  deleteFile(oldUri);
  const ext = (name.match(/\.[a-z0-9]{2,5}$/i)?.[0] ?? '.mp3').toLowerCase();
  const dest = new File(dir, `ezan-${Date.now()}${ext}`);
  new File(src).copySync(dest);
  return dest.uri;
}
function deleteFile(uri: string) {
  if (!uri) return;
  try { const f = new File(uri); if (f.exists) f.delete(); } catch { /* zaten yok */ }
}

export default function NotificationsScreen() {
  return notificationsSupported ? <NotificationSettings /> : <WebNotice />;
}

/** Web sürümünde bildirim yok: işe yaramayan ayarlar yerine açıklama ve gidilecek yer */
function WebNotice() {
  const { t, lang } = useI18n();
  const ua = typeof navigator !== 'undefined' ? navigator.userAgent || '' : '';
  const android = /Android/i.test(ua);
  // Takvime abonelik (webcal:) iPhone, iPad ve Mac'in Takvim uygulamasında açılır
  const apple = /iPhone|iPad|iPod|Macintosh/.test(ua);
  const subscribe = (place: FeedPlace) => window.location.assign(WEB_URL.replace(/^https/, 'webcal') + feedFile(place, lang));
  return (
    <Screen>
      <Header back title={pick(L.title, lang)} />
      <Card tint={C.limitedTint} style={{ flexDirection: 'row', gap: 12 }}>
        <Icon name="bell" color={C.limited} />
        <Text style={[T.body, { flex: 1 }]}>{pick(L.web, lang)}</Text>
      </Card>
      {android && <Btn title={pick(L.apk, lang)} icon="phone" onPress={() => Linking.openURL(APK_URL)} />}
      {apple && (
        <Card style={{ gap: 12 }}>
          <Text style={T.h2} accessibilityRole="header">{pick(L.feedTitle, lang)}</Text>
          <Text style={T.body}>{pick(L.feed, lang)}</Text>
          <Btn title={pick(L.feedMakkah, lang)} icon="bell" onPress={() => subscribe('makkah')} />
          <Btn title={pick(L.feedMadinah, lang)} icon="bell" onPress={() => subscribe('madinah')} />
          <Text style={T.muted}>{pick(L.feedHow, lang)}</Text>
          <Text style={T.body}>{pick(L.feedLeave, lang)}</Text>
          <Text style={T.muted}>{pick(L.feedElse, lang)}</Text>
        </Card>
      )}
      <Btn title={t('times.title')} icon="clock" kind={android || apple ? 'secondary' : 'primary'} onPress={() => router.push('/vakitler')} />
    </Screen>
  );
}

function NotificationSettings() {
  const { lang: lg } = useI18n();
  const l = (k: keyof typeof L) => pick(L[k], lg);
  const [raw, setPrefs, ready] = usePersisted<NotifPrefs>(NOTIF_KEY, DEFAULT_NOTIF);
  const prefs = mergeNotif(raw);
  const [status, setStatus] = useState<ApplyResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [testMsg, setTestMsg] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);
  const previewPlayer = useRef<AudioPlayer | null>(null);

  // Tercih değişince bildirimleri yeniden kur (kısa gecikmeyle; art arda dokunuşlar tek seferde)
  const first = useRef(true);
  useEffect(() => {
    if (!ready) return;
    if (first.current) { first.current = false; return; }
    let alive = true;
    const timer = setTimeout(() => {
      setBusy(true); // konum bekleniyorsa yarım dakikayı bulabilir
      applySchedule(mergeNotif(raw), lg, { ask: true }).catch((): ApplyResult => ({ ok: false, count: 0, reason: 'error' }))
        .then((r) => { if (alive) { setStatus(r); setBusy(false); } });
    }, 600);
    return () => { alive = false; clearTimeout(timer); };
  }, [raw, ready]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => () => { previewPlayer.current?.remove(); stopAdhan(); }, []);

  // mataf://bildirimler?deneme=1 → deneme bildirimi (duman testi "Kıldım"ı uygulama kapalıyken bununla dener)
  const { deneme } = useLocalSearchParams<{ deneme?: string }>();
  useEffect(() => {
    if (deneme !== '1') return;
    router.setParams({ deneme: undefined });
    sendTest(mergeNotif(raw), lg).then(setTestMsg).catch(() => undefined);
  }, [deneme]); // eslint-disable-line react-hooks/exhaustive-deps

  // Bildirim izni: açılışta ve telefonun ayarından dönünce bakılır. Yoksa söylenir, yeni verildiyse plan hemen kurulur
  const blocked = status?.reason === 'permission';
  useEffect(() => {
    const check = async () => {
      if (await notifBlocked()) setStatus({ ok: false, count: 0, reason: 'permission' });
      else if (blocked) setStatus(await applySchedule(await loadNotifPrefs(), lg));
    };
    check().catch(() => undefined);
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') check().catch(() => undefined); });
    return () => sub.remove();
  }, [blocked, lg]);

  // Konum izni ve tam zamanlı alarm izni (Android 12+): ayarlardan dönünce yeniden bakılır
  const { place, city } = useSavedPlace();
  const [located, setLocated] = useState(true);
  const [exact, setExact] = useState(true);
  useEffect(() => {
    const check = () => {
      exactAlarmGranted().then(setExact).catch(() => undefined);
      locationAllowed().then(setLocated).catch(() => undefined);
    };
    check();
    const sub = AppState.addEventListener('change', (s) => s === 'active' && check());
    return () => sub.remove();
  }, []);
  const allowExact = async () => {
    const ok = await askExactAlarm();
    setExact(ok);
    // Önceden kurulan bildirimler gecikmeli kuruldu: izinle yeniden kur
    if (ok) {
      applySchedule(mergeNotif(raw), lg).then(setStatus).catch(() => undefined);
      refreshWidgetTicks();
    }
  };

  const stopPreview = () => {
    try { previewPlayer.current?.pause(); previewPlayer.current?.remove(); } catch { /* kapalı */ }
    previewPlayer.current = null;
    setPreview(null);
    stopAdhan();
  };
  const playPreview = async (id: string, src: number | { uri: string }) => {
    stopPreview();
    if (typeof src !== 'number') { if (await playAdhan(src.uri)) setPreview(id); return; }
    takeSound({ pause: stopPreview });
    await setAudioModeAsync({ playsInSilentMode: true }).catch(() => undefined);
    const p = createAudioPlayer(src);
    previewPlayer.current = p;
    const sub = p.addListener('playbackStatusUpdate', (s) => { if (s.didJustFinish) { sub.remove(); setPreview(null); } });
    p.play();
    setPreview(id);
  };

  const pickAdhan = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: 'audio/*', copyToCacheDirectory: true, multiple: false });
    if (r.canceled || !r.assets?.[0]) return;
    const a = r.assets[0];
    const uri = persistAdhan(a.uri, a.name, prefs.adhanUri);
    setPrefs({ adhanUri: uri, adhanName: a.name });
  };
  const removeAdhan = () => {
    stopPreview();
    deleteFile(prefs.adhanUri);
    setPrefs({ adhanUri: '', adhanName: '' });
  };

  const allowPlace = () => {
    fixLocation().then((r) => (r === 'ok' ? applySchedule(mergeNotif(raw), lg).then(setStatus) : undefined)).catch(() => undefined);
  };

  const okText = status?.ok && status.count && status.first
    ? l('ok').replace('{t}', dateText(status.first, lg, { weekday: 'long', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }))
    : '';

  return (
    <Screen>
      <Header back title={l('title')} />

      <Card style={{ gap: 6 }}>
        <ToggleRow title={l('enable')} sub={l('enableSub')} value={prefs.enabled} onChange={(v) => setPrefs({ enabled: v })}
          left={<Icon name="bell" color={prefs.enabled ? C.accent : C.muted} />} />
        {Platform.OS === 'android' && (
          <ToggleRow title={l('ongoing')} sub={l('ongoingSub')} value={prefs.ongoing} onChange={(v) => { setPrefs({ ongoing: v }); void setOngoingPrayer(v); }}
            left={<Icon name="clock" color={prefs.ongoing ? C.accent : C.muted} />} />
        )}
        {busy && prefs.enabled && <Text style={T.small}>{l('working')}</Text>}
        {!busy && status?.reason === 'error' && <Text style={[T.small, { color: C.closed }]}>{l('failed')}</Text>}
        {!busy && status && !status.ok && status.reason === 'permission' && (
          <View style={{ gap: 8 }}>
            <Text style={[T.small, { color: C.closed }]}>{l('noPerm')}</Text>
            <Btn title={l('allow')} kind="secondary" icon="bell" onPress={() => { unblockNotif(lg).then(setStatus).catch(() => undefined); }} />
          </View>
        )}
        {!busy && status && !status.ok && status.reason === 'location' && (
          <View style={{ gap: 8 }}>
            <Text style={[T.small, { color: C.closed }]}>{l('noLoc')}</Text>
            <Btn title={l('allowLoc')} kind="secondary" icon="locate" onPress={allowPlace} />
          </View>
        )}
        {prefs.enabled && !exact && (
          <View style={{ gap: 8 }}>
            <Text style={[T.small, { color: C.limited }]}>{l('exactNote')}</Text>
            <Btn title={l('exactBtn')} kind="secondary" icon="clock" onPress={allowExact} />
          </View>
        )}
        {!busy && okText ? <Text style={[T.small, { color: C.greenText }]}>{okText}</Text> : null}
      </Card>

      {/* Soluk çizim tek katmanda: yoksa Android seçili düğmenin gölgesini düğmenin içinden gösterir */}
      <View needsOffscreenAlphaCompositing style={{ gap: 12, opacity: prefs.enabled ? 1 : 0.55 }}>
        <SectionTitle>{l('place')}</SectionTitle>
        <PlaceChips value={prefs.place === 'here' ? 'auto' : prefs.place} city={city} forNotif onPick={(p) => setPrefs({ place: p === 'auto' ? 'here' : p, zone: deviceZone() })} />
        {prefs.place === 'here' && place === 'city' && city && !located && <Text style={T.small}>{l('byCity').replace('{c}', city.name[lg])}</Text>}

        <SectionTitle>{l('before')}</SectionTitle>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {BEFORE_CHOICES.map((m) => (
            <Chip key={m} label={m ? duration(m, lg) : l('none')} active={prefs.before === m} onPress={() => setPrefs({ before: m })} />
          ))}
        </View>
        <ToggleRow title={l('atTime')} value={prefs.atTime} onChange={(v) => setPrefs({ atTime: v })} />

        <SectionTitle>{l('which')}</SectionTitle>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {ORDER.map((k) => (
            <Chip key={k} label={prayerName(k, lg)} active={prefs.prayers[k]} onPress={() => setPrefs({ prayers: { ...prefs.prayers, [k]: !prefs.prayers[k] } })} />
          ))}
        </View>
        <Text style={T.small}>{l('sunriseNote')}</Text>

        <ToggleRow title={l('special')} sub={l('specialSub')} value={prefs.special} onChange={(v) => setPrefs({ special: v })} />
        <ToggleRow title={l('friday')} sub={l('fridaySub')} value={prefs.friday} onChange={(v) => setPrefs({ friday: v })} />
        <ToggleRow title={l('sahur')} sub={l('sahurSub')} value={prefs.sahur} onChange={(v) => setPrefs({ sahur: v })} />

        <SectionTitle>{l('sound')}</SectionTitle>
        <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 16, overflow: 'hidden' }}>
          {SOUNDS.map((s, i) => {
            const on = prefs.sound === s.id;
            const src = PREVIEW[s.id];
            return (
              <Pressable key={s.id} onPress={() => setPrefs({ sound: s.id })} {...a11y('radio', { selected: on })}
                style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, paddingHorizontal: 14, minHeight: 52, backgroundColor: pressed ? C.surface : undefined })}>
                {i > 0 && <InkLine at="top" />}
                <InkCheck on={on} />
                <Text style={[T.body, { flex: 1, fontWeight: on ? '700' : '400' }]}>{pick(s.ml, lg)}</Text>
                {src != null && (
                  <PlayBtn on={preview === s.id} label={`${preview === s.id ? l('stop') : l('listen')}: ${pick(s.ml, lg)}`}
                    onPress={() => (preview === s.id ? stopPreview() : playPreview(s.id, src))} />
                )}
              </Pressable>
            );
          })}
        </InkView>
        <Btn title={l('test')} kind="secondary" icon="bell" onPress={() => sendTest(prefs, lg).then((ok) => { setTestMsg(ok); if (!ok) setStatus({ ok: false, count: 0, reason: 'permission' }); })} />
        {testMsg && <Text style={T.small}>{l('testSent')}</Text>}

        <SectionTitle>{l('adhan')}</SectionTitle>
        <Card style={{ gap: 10 }}>
          <Text style={T.small}>{l(ownAdhanSupported ? 'adhanFull' : 'adhanInfo')}</Text>
          {prefs.adhanUri ? (
            <>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
                <Icon name="speaker" color={C.accent} />
                <Text style={[T.body, { flex: 1, fontWeight: '600' }]} numberOfLines={2}>{prefs.adhanName}</Text>
                <PlayBtn on={preview === 'adhan'} label={`${preview === 'adhan' ? l('stop') : l('listen')}: ${prefs.adhanName}`}
                  onPress={() => (preview === 'adhan' ? stopPreview() : playPreview('adhan', { uri: prefs.adhanUri }))} />
              </View>
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Btn title={l('change')} kind="secondary" style={{ flex: 1 }} onPress={pickAdhan} />
                <Btn title={l('remove')} kind="secondary" style={{ flex: 1 }} onPress={removeAdhan} />
              </View>
              <ToggleRow title={l('playAdhan')} value={prefs.playAdhan} onChange={(v) => setPrefs({ playAdhan: v })} />
            </>
          ) : (
            <Btn title={l('pick')} icon="plus" onPress={pickAdhan} />
          )}
        </Card>

        {/* Samsung, Xiaomi ve benzerleri uygulamayı pil tasarrufunda durdurur; ayar uygulamanın sistem sayfasında */}
        {Platform.OS === 'android' && (
          <>
            <SectionTitle>{l('late')}</SectionTitle>
            <Card style={{ gap: 10 }}>
              <Text style={T.small}>{l('lateHow')}</Text>
              <Btn title={l('phoneSettings')} kind="secondary" icon="settings" onPress={() => { Linking.openSettings().catch(() => undefined); }} />
            </Card>
          </>
        )}

        <Text style={T.small}>{l('notes').replace('{d}', count(PLAN_DAYS, 'day', lg))}</Text>
      </View>
    </Screen>
  );
}

/** Sesin yanındaki dinle/durdur düğmesi */
function PlayBtn({ on, label, onPress }: { on: boolean; label: string; onPress: () => void }) {
  return (
    <InkPressable onPress={onPress} hitSlop={8} accessibilityRole="button" accessibilityLabel={label}
      style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: C.accentTint, alignItems: 'center', justifyContent: 'center' }}>
      <Icon name={on ? 'stop' : 'play'} color={C.accent} size={16} />
    </InkPressable>
  );
}
