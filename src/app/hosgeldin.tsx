// İlk açılış: dil, konum izni ve ezan bildirimi tek sayfada. "Başla" ile kapanır, bir daha görünmez.
// mataf://hosgeldin?bitti=1 ekranı hemen kapatır (emülatör denemesi için).
import { Image } from 'expo-image';
import * as Location from 'expo-location';
import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useState } from 'react';
import { ActivityIndicator, AppState, Linking, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Svg, { Path } from 'react-native-svg';

import { addHomeStep } from '@/components/AddHome';
import { Icon, type IconName } from '@/components/Icon';
import { InkPressable, InkView, blot } from '@/components/ink';
import { Btn, Segmented } from '@/components/ui';
import { C, fs, hs, isDark } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { LANGS } from '@/i18n/strings';
import { FROM_HOME, HOME_WAY } from '@/services/addHome';
import { askExactAlarm, changeNotif, exactAlarmGranted, notificationsSupported } from '@/services/adhanNotify';
import { askLocation } from '@/services/askLocation';
import { cityLabel } from '@/services/cities';
import { refreshCoarse } from '@/services/location';
import { setOnboarded } from '@/services/onboarding';
import { useSavedPlace } from '@/services/prayerPlace';
import { restoreFromFile } from '@/services/restoreFlow';
import { APK_URL } from '@/services/shareApp';

/** place: bildirim için konum gerekiyor; exact: kuruldu ama tam vaktinde gelmesi için izin eksik */
type St = 'idle' | 'busy' | 'ok' | 'no' | 'place' | 'exact';
const L = {
  title: { tr: 'Hoş geldiniz', en: 'Welcome', ar: 'أهلًا وسهلًا' },
  sub: { tr: 'Namaz vakitleri, Kur’an, kıble ve Mekke–Medine rehberi. Çoğu özellik internetsiz çalışır.', en: 'Prayer times, Quran, qibla and a Makkah–Madinah guide. Most features work offline.', ar: 'مواقيت الصلاة والقرآن والقبلة ودليل مكة والمدينة. معظم الميزات تعمل دون اتصال.' },
  lang: { tr: 'Dil', en: 'Language', ar: 'اللغة' },
  loc: { tr: 'Konum', en: 'Location', ar: 'الموقع' },
  locSub: { tr: 'Vakitler, kıble ve en yakın cami için. Konumunuz telefonda kalır.', en: 'For prayer times, qibla and the nearest mosque. Your location stays on the phone.', ar: 'للمواقيت والقبلة وأقرب مسجد. يبقى موقعك على الهاتف.' },
  locBtn: { tr: 'Konuma izin ver', en: 'Allow location', ar: 'السماح بالموقع' },
  locNo: { tr: 'İzin verilmedi. Şehrinizi seçin ya da yeniden deneyin; yoksa Mekke vakitleri görünür.', en: 'Not allowed. Choose your city or try again; otherwise Makkah times are shown.', ar: 'لم يُسمح. اختر مدينتك أو أعد المحاولة، وإلا فستظهر مواقيت مكة.' },
  cityBtn: { tr: 'Şehir seç', en: 'Choose a city', ar: 'اختر مدينة' },
  citySub: { tr: 'Vakitler seçtiğiniz yere göre gösterilir. Ana sayfadan değiştirebilirsiniz.', en: 'Times are shown for the place you chose. You can change it on the home screen.', ar: 'تُعرض المواقيت حسب المكان الذي اخترته. يمكنك تغييره من الصفحة الرئيسية.' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
  notif: { tr: 'Ezan bildirimi', en: 'Adhan reminder', ar: 'تنبيه الأذان' },
  notifSub: { tr: 'Vakit girince ve 10 dakika önce haber verir. Sonra değiştirebilirsiniz.', en: 'At prayer time and 10 minutes before. You can change it later.', ar: 'عند دخول الوقت وقبله بعشر دقائق. يمكنك تغييره لاحقًا.' },
  notifBtn: { tr: 'Bildirimleri aç', en: 'Turn on reminders', ar: 'تشغيل التنبيهات' },
  notifNo: { tr: 'Bildirim izni kapalı. Telefon ayarlarında MATAF için açabilirsiniz.', en: 'Notifications are not allowed. You can allow them for MATAF in phone settings.', ar: 'الإشعارات غير مسموحة. يمكنك السماح بها لتطبيق MATAF من إعدادات الهاتف.' },
  notifPlace: { tr: 'Ezan saati yerinize göre kurulur: konuma izin verin ya da şehrinizi seçin.', en: 'Adhan times depend on your place: allow location or choose your city.', ar: 'تُضبط أوقات الأذان حسب مكانك: اسمح بالموقع أو اختر مدينتك.' },
  notifExact: { tr: 'Açıldı. Tam vaktinde gelsin diye “Alarmlar ve hatırlatıcılar” iznini de verin.', en: 'On. Also allow “Alarms & reminders” so they arrive exactly on time.', ar: 'تم التشغيل. فعّل أيضًا إذن «المنبهات والتذكيرات» لتصل في وقتها تمامًا.' },
  exactBtn: { tr: 'İzni aç', en: 'Allow', ar: 'السماح' },
  settings: { tr: 'Ayarları aç', en: 'Open settings', ar: 'فتح الإعدادات' },
  done: { tr: 'Açık', en: 'On', ar: 'مفعّل' },
  home: { tr: 'Ana ekrana ekleyin', en: 'Add to your home screen', ar: 'أضفه إلى الشاشة الرئيسية' },
  homeAndroid: { tr: 'Android uygulamasını indirip kurabilir ya da Chrome menüsünden (⋮) “Ana ekrana ekle”yi seçebilirsiniz.', en: 'Install the Android app, or choose “Add to Home screen” from the Chrome menu (⋮).', ar: 'ثبّت تطبيق أندرويد أو اختر «إضافة إلى الشاشة الرئيسية» من قائمة كروم (⋮).' },
  records: { tr: 'Kayıtlarınız', en: 'Your records', ar: 'سجلاتك' },
  recordsSub: { tr: 'Daha önce kaydettiğiniz bir MATAF dosyası varsa namaz, kaza, zikir ve otel kayıtlarınızı geri yükleyin.', en: 'If you saved a MATAF file before, restore your prayer, make-up, dhikr and hotel records.', ar: 'إذا حفظت ملف MATAF من قبل فاستعد منه سجلات الصلاة والقضاء والذكر والفندق.' },
  recordsBtn: { tr: 'Dosyayı seç', en: 'Choose the file', ar: 'اختيار الملف' },
  apk: { tr: 'Android uygulamasını indir', en: 'Download the Android app', ar: 'نزّل تطبيق أندرويد' },
  start: { tr: 'Başla', en: 'Start', ar: 'ابدأ' },
};

export default function Welcome() {
  const { t, lang: lg, setLang } = useI18n();
  const insets = useSafeAreaInsets();
  const { bitti } = useLocalSearchParams<{ bitti?: string }>();
  const addHome = addHomeStep(lg);
  const [loc, setLoc] = useState<St>('idle');
  const [notif, setNotif] = useState<St>('idle');
  // Konum yerine elle seçilen yer (/vakit-yeri)
  const { place, city } = useSavedPlace();
  const chosen = place === 'city' && city ? cityLabel(city, lg) : place === 'makkah' ? pick(L.makkah, lg) : place === 'madinah' ? pick(L.madinah, lg) : '';

  // Yığında birden çok karşılama ekranı olabilir (açılış + derin bağlantı): hepsini kapatıp ana sayfaya dön
  const finish = () => { setOnboarded().then(() => (router.canDismiss() ? router.dismissAll() : router.replace('/'))); };
  useEffect(() => { if (bitti === '1') finish(); }, [bitti]);
  // Kayıtlar geri gelince uygulama yeniden açılır. Web'de sayfayı yenilemek yine bu ekranı açardı: ana sayfanın adresine gidilir
  const openHome = () => { setOnboarded().then(() => window.location.replace(window.location.href.replace(/hosgeldin.*$/, ''))); };
  // İzin önceden verilmişse ya da kullanıcı telefonun ayarlarından açıp döndüyse adım "Açık" görünür
  useEffect(() => {
    const check = () => {
      Location.getForegroundPermissionsAsync().then((p) => { if (p.granted) { setLoc('ok'); refreshCoarse(false); } }).catch(() => undefined);
    };
    check();
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') check(); });
    return () => sub.remove();
  }, []);

  const askNotif = async () => {
    setNotif('busy');
    try {
      const r = await changeNotif({ enabled: true }, lg);
      if (r.reason === 'location') setNotif('place');
      else if (!r.ok) setNotif('no');
      else setNotif((await exactAlarmGranted()) ? 'ok' : 'exact');
    } catch {
      setNotif('no');
    }
  };
  const askLoc = async () => {
    setLoc('busy');
    const ok = await askLocation(t, lg);
    setLoc(ok ? 'ok' : 'no');
    if (ok && notif === 'place') askNotif(); // bildirim konumu bekliyordu
  };
  // Bildirim yeri bekliyordu, şehir seçildi
  useEffect(() => {
    if (!chosen || notif !== 'place') return;
    const id = setTimeout(askNotif, 0);
    return () => clearTimeout(id);
  }, [chosen]); // eslint-disable-line react-hooks/exhaustive-deps
  const chooseCity = { label: pick(L.cityBtn, lg), onPress: () => router.push('/vakit-yeri') };
  const allowExact = () => { askExactAlarm().then((ok) => { if (ok) { setNotif('ok'); changeNotif({}, lg); } }).catch(() => undefined); };

  return (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ flexGrow: 1, paddingTop: insets.top + 36, paddingBottom: insets.bottom + 24, paddingHorizontal: 24, gap: 22 }}>
      <View style={{ gap: 10 }}>
        <Text accessibilityRole="header" style={{ ...hs(28), color: C.ink }}>{pick(L.title, lg)}</Text>
        <Text style={{ fontSize: fs(15.5), color: C.ink2, lineHeight: fs(22) }}>{pick(L.sub, lg)}</Text>
      </View>

      <View style={{ gap: 8 }}>
        <Text style={{ fontSize: fs(13), fontWeight: '700', color: C.muted }}>{pick(L.lang, lg)}</Text>
        <Segmented<string> value={lg} onChange={(code) => { const to = LANGS.find((x) => x.code === code); if (to) setLang(to.code); }}
          options={LANGS.map((x) => ({ value: x.code, label: x.label }))} />
      </View>

      <Step icon="locate" title={pick(L.loc, lg)} sub={pick(chosen ? L.citySub : loc === 'no' ? L.locNo : L.locSub, lg)} st={chosen ? 'ok' : loc}
        btn={loc === 'no' ? t('common.retry') : pick(L.locBtn, lg)} doneLabel={chosen || pick(L.done, lg)} onPress={askLoc} alt={chooseCity} />
      {notificationsSupported && (
        <Step icon="bell" title={pick(L.notif, lg)} sub={pick(notif === 'no' ? L.notifNo : notif === 'place' ? L.notifPlace : notif === 'exact' ? L.notifExact : L.notifSub, lg)} st={notif}
          btn={pick(notif === 'no' ? L.settings : notif === 'place' ? L.locBtn : notif === 'exact' ? L.exactBtn : L.notifBtn, lg)} doneLabel={pick(L.done, lg)}
          alt={notif === 'place' ? chooseCity : undefined}
          onPress={notif === 'no' ? () => { setNotif('idle'); Linking.openSettings().catch(() => undefined); } : notif === 'place' ? askLoc : notif === 'exact' ? allowExact : askNotif} />
      )}

      {FROM_HOME && <Step icon="up" title={pick(L.records, lg)} sub={pick(L.recordsSub, lg)} st="idle" btn={pick(L.recordsBtn, lg)} doneLabel="" onPress={() => restoreFromFile(t, lg, openHome)} />}
      {addHome && <Step icon="share" title={addHome.title} sub={addHome.sub} st="ok" doneLabel="" info />}
      {HOME_WAY === 'android' && (
        <Step icon="phone" title={pick(L.home, lg)} sub={pick(L.homeAndroid, lg)} st="idle" btn={pick(L.apk, lg)} doneLabel="" onPress={() => Linking.openURL(APK_URL)} />
      )}

      <Drawing />
      <Btn title={pick(L.start, lg)} onPress={finish} />
    </ScrollView>
  );
}

const KAABA = require('../../assets/images/kabe.webp') as number;
const PARCHMENT = blot(200, 200, 11);
/** Adımların altında kalan boşluğa açılış ekranındaki Kâbe çizimi. Yer yoksa çizilmez; öteki öğeleri yerinden oynatmaz */
function Drawing() {
  const [h, setH] = useState(0);
  const size = Math.min(200, h);
  return (
    <View style={{ flex: 1 }} onLayout={(e) => setH(e.nativeEvent.layout.height)}>
      {size >= 120 && (
        <View style={{ position: 'absolute', left: 0, right: 0, top: (h - size) / 2, alignItems: 'center' }} pointerEvents="none" aria-hidden accessible={false} importantForAccessibility="no-hide-descendants">
          {/* Koyu temada siyah örtü seçilsin diye altına parşömen lekesi */}
          {isDark() && (
            <Svg width={size} height={size} viewBox="0 0 200 200" style={{ position: 'absolute' }}>
              <Path d={PARCHMENT} fill="#D9C08C" /><Path d={PARCHMENT} fill="#F0E0BC" transform="translate(8 8) scale(0.92)" />
            </Svg>
          )}
          <Image source={KAABA} style={{ width: size, height: size, transform: [{ scale: isDark() ? 0.84 : 1 }] }} contentFit="contain" accessible={false} />
        </View>
      )}
    </View>
  );
}

/** `alt`: ikinci yol (ör. konum yerine şehir seçmek) */
function Step({ icon, title, sub, st, btn = '', doneLabel, onPress, alt, info }: { icon: IconName; title: string; sub: string; st: St; btn?: string; doneLabel: string; onPress?: () => void; alt?: { label: string; onPress: () => void }; info?: boolean }) {
  return (
    <InkView style={{ flexDirection: 'row', gap: 12, padding: 16, borderRadius: 20, backgroundColor: C.surface }}>
      <View style={{ paddingTop: 1 }}>
        <Icon name={icon} size={22} color={C.accent} />
      </View>
      <View style={{ flex: 1, gap: 8 }}>
        <Text style={{ ...hs(16.5), color: C.ink }}>{title}</Text>
        <Text style={{ fontSize: fs(14), color: st === 'no' || st === 'place' ? C.limited : C.muted, lineHeight: fs(20) }}>{sub}</Text>
        {info ? null : st === 'ok' ? (
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
            <Icon name="check" size={16} color={C.greenText} />
            <Text style={{ ...hs(14), color: C.greenText }}>{doneLabel}</Text>
          </View>
        ) : st === 'busy' ? <ActivityIndicator color={C.accent} style={{ alignSelf: 'flex-start', minHeight: 44 }} /> : (
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            <InkPressable onPress={onPress} accessibilityRole="button"
              style={({ pressed }) => ({ minHeight: 44, paddingHorizontal: 18, paddingVertical: 8, borderRadius: 22, backgroundColor: C.fill, justifyContent: 'center', opacity: pressed ? 0.85 : 1 })}>
              <Text style={{ ...hs(15), color: C.onAccent }}>{btn}</Text>
            </InkPressable>
            {alt && (
              <InkPressable onPress={alt.onPress} accessibilityRole="button" line={C.line}
                style={({ pressed }) => ({ minHeight: 44, paddingHorizontal: 18, paddingVertical: 8, borderRadius: 22, backgroundColor: C.card, justifyContent: 'center', opacity: pressed ? 0.85 : 1 })}>
                <Text style={{ ...hs(15), color: C.ink }}>{alt.label}</Text>
              </InkPressable>
            )}
          </View>
        )}
      </View>
    </InkView>
  );
}
