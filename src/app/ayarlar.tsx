import Constants from 'expo-constants';
import { router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Linking, Platform, Pressable, Text, View } from 'react-native';

import type { HeroMode } from '@/components/HomeHero';
import { Icon } from '@/components/Icon';
import { InkPressable, InkView } from '@/components/ink';
import { Card, Header, ListRow, Screen, SectionTitle, Segmented, SelectRow, T, ToggleRow, a11y } from '@/components/ui';
import { WidgetPinRow } from '@/components/WidgetPinRow';
import { C, PALETTES, colorsFor, fs, fsShown, hs, type PaletteId, type ThemeMode } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { count, dateText, duration, num } from '@/i18n/format';
import { LANGS } from '@/i18n/strings';
import { loadNotifPrefs } from '@/services/adhanNotify';
import { SOUNDS, type NotifPrefs } from '@/services/adhanPlan';
import { exportBackup, importBackup } from '@/services/backup';
import { confirm, inform, showDialog } from '@/services/dialog';
import { clearErrors, errorReport, getErrors } from '@/services/errorLog';
import { setMethod, useMethod } from '@/services/method';
import { METHODS, type MethodId } from '@/services/prayer';
import { useSavedPlace } from '@/services/prayerPlace';
import { useReports } from '@/services/ReportsContext';
import { restartApp } from '@/services/restart';
import { shareText } from '@/services/share';
import { shareApp } from '@/services/shareApp';
import { TAB_IDS, normTabs, setSlot, type TabId } from '@/services/tabs';
import { useTheme, type HomeId } from '@/services/ThemeContext';
import { checkUpdate } from '@/services/update';

const TEXT_STEPS: { v: number; l: { tr: string; en: string; ar: string } }[] = [
  { v: 0.9, l: { tr: 'Küçük', en: 'Small', ar: 'صغير' } },
  { v: 1, l: { tr: 'Normal', en: 'Normal', ar: 'عادي' } },
  { v: 1.15, l: { tr: 'Büyük', en: 'Large', ar: 'كبير' } },
  { v: 1.3, l: { tr: 'Çok büyük', en: 'Larger', ar: 'أكبر' } },
];
const AR_STEPS: { v: number; l: string }[] = [{ v: 0.85, l: 'A−' }, { v: 1, l: 'A' }, { v: 1.2, l: 'A+' }, { v: 1.4, l: 'A++' }, { v: 1.6, l: 'A+++' }];
/** Alt sekmelere konabilecek bölümler (0.25.0) */
const TAB_LABEL: Record<TabId, { tr: string; en: string; ar: string }> = {
  harita: { tr: 'Harita', en: 'Map', ar: 'الخريطة' },
  kuran: { tr: 'Kur’an', en: 'Quran', ar: 'القرآن' },
  ulasim: { tr: 'Ulaşım', en: 'Transport', ar: 'التنقل' },
  hac: { tr: 'Hac ve umre', en: 'Hajj and Umrah', ar: 'الحج والعمرة' },
  vakitler: { tr: 'Namaz vakitleri', en: 'Prayer times', ar: 'مواقيت الصلاة' },
  kible: { tr: 'Kıble', en: 'Qibla', ar: 'القبلة' },
  zikir: { tr: 'Zikirmatik', en: 'Dhikr counter', ar: 'المسبحة' },
  hadis: { tr: 'Hadis ve dualar', en: 'Hadith and du‘as', ar: 'الحديث والدعاء' },
};
const SLOT_NAMES = [
  { tr: '1. sekme (solda)', en: 'Tab 1 (left)', ar: 'التبويب 1' },
  { tr: '2. sekme', en: 'Tab 2', ar: 'التبويب 2' },
  { tr: '4. sekme', en: 'Tab 4', ar: 'التبويب 4' },
];

const HOMES: { id: HomeId; l: { tr: string; en: string; ar: string } }[] = [
  { id: 'vakit', l: { tr: 'Sade ezan vakitleri (önerilen)', en: 'Minimal prayer times (recommended)', ar: 'مواقيت الصلاة المبسطة' } },
  { id: 'vakitler', l: { tr: 'Ayrıntılı namaz vakitleri', en: 'Detailed prayer times', ar: 'مواقيت الصلاة المفصلة' } },
  { id: 'kuran', l: { tr: 'Kur’an-ı Kerîm', en: 'The Quran', ar: 'القرآن الكريم' } },
  { id: 'harita', l: { tr: 'Haram / Nebevî haritası', en: 'Haram / Nabawi map', ar: 'خريطة الحرم' } },
  { id: 'tavaf', l: { tr: 'Tavaf asistanı', en: 'Tawaf assistant', ar: 'مساعد الطواف' } },
  { id: 'zikir', l: { tr: 'Zikirmatik', en: 'Dhikr counter', ar: 'المسبحة' } },
  { id: 'hadis', l: { tr: 'Hadis ve dualar', en: 'Hadith and du‘as', ar: 'الحديث والدعاء' } },
];

const L = {
  backendNote: { tr: 'Sunucu bağlı değil: kapı bildirimleri ve aile/grup konumu yalnız bu cihazda önizleme olarak çalışır.', en: 'No server connected: gate reports and family/group location run only as a preview on this device.', ar: 'لا يوجد خادم متصل: بلاغات الأبواب وموقع العائلة/المجموعة تعمل كمعاينة على هذا الجهاز فقط.' },
  look: { tr: 'Görünüm', en: 'Appearance', ar: 'المظهر' },
  timesSec: { tr: 'Namaz vakitleri', en: 'Prayer times', ar: 'مواقيت الصلاة' },
  homeScreen: { tr: 'Ortadaki düğme şunu açsın', en: 'The middle button opens', ar: 'الزر الأوسط يفتح' },
  server: { tr: 'Kapı bildirimleri ve aile konumu', en: 'Gate reports and family location', ar: 'بلاغات الأبواب وموقع العائلة' },
  shareApp: { tr: 'Uygulamayı arkadaşlarınıza gönderin', en: 'Send the app to friends', ar: 'أرسل التطبيق لأصدقائك' },
  shareAppSub: { tr: 'Android ve iPhone bağlantısı tek mesajda', en: 'Android and iPhone links in one message', ar: 'رابطا أندرويد وآيفون في رسالة واحدة' },
  upd: { tr: 'Güncellemeleri denetle', en: 'Check for updates', ar: 'التحقق من التحديثات' },
  updNew: { tr: 'Yeni sürüm hazır: {v}', en: 'New version ready: {v}', ar: 'إصدار جديد جاهز: {v}' },
  updNone: { tr: 'En yeni sürümü kullanıyorsunuz.', en: 'You have the latest version.', ar: 'لديك أحدث إصدار.' },
  updFail: { tr: 'Denetlenemedi (internet?)', en: 'Could not check (internet?)', ar: 'تعذّر التحقق' },
  download: { tr: 'İndir', en: 'Download', ar: 'تنزيل' },
  errs: { tr: 'Hata kaydı ({n})', en: 'Error log ({n})', ar: 'سجل الأخطاء ({n})' },
  errsSub: { tr: 'Paylaşırsanız sorunu bulmamız kolaylaşır', en: 'Sharing it helps us fix the problem', ar: 'مشاركته تساعدنا على الإصلاح' },
  errsShare: { tr: 'Paylaş', en: 'Share', ar: 'مشاركة' },
  errsDel: { tr: 'Sil', en: 'Delete', ar: 'حذف' },
  light: { tr: 'Açık', en: 'Light', ar: 'فاتح' },
  dark: { tr: 'Koyu', en: 'Dark', ar: 'داكن' },
  system: { tr: 'Sistem', en: 'System', ar: 'النظام' },
  palette: { tr: 'Renk paleti', en: 'Colour palette', ar: 'لوحة الألوان' },
  notif: { tr: 'Ezan bildirimleri', en: 'Adhan notifications', ar: 'إشعارات الأذان' },
  notifOff: { tr: 'Kapalı', en: 'Off', ar: 'مغلق' },
  before: { tr: '{t} önce', en: '{t} before', ar: 'قبل {t}' },
  atTime: { tr: 'vaktinde', en: 'at adhan time', ar: 'عند الأذان' },
  text: { tr: 'Yazı boyutu', en: 'Text size', ar: 'حجم الخط' },
  arabic: { tr: 'Arapça yazı boyutu (Kur’an, dua)', en: 'Arabic text size (Quran, du‘a)', ar: 'حجم الخط العربي' },
  sample: { tr: 'Örnek: Bugün öğle namazı 12:08’de.', en: 'Sample: Dhuhr today is at 12:08.', ar: 'مثال: الظهر اليوم الساعة 12:08.' },
  home: { tr: 'Ana sayfa', en: 'Home screen', ar: 'الصفحة الرئيسية' },
  tabs: { tr: 'Alt sekmeler', en: 'Bottom tabs', ar: 'التبويبات السفلية' },
  tabsSub: { tr: 'Alttaki 1., 2. ve 4. sekmeye istediğiniz bölümü koyun. Ana sayfa ortada, Menü sonda kalır.', en: 'Choose what tabs 1, 2 and 4 show. Home stays in the middle, Menu at the end.', ar: 'اختر ما تعرضه التبويبات 1 و2 و4. تبقى الرئيسية في الوسط والقائمة في الآخر.' },
  pen: { tr: 'Başlıklar kalem yazısıyla', en: 'Headings in pen lettering', ar: 'العناوين بخط القلم' },
  penSub: { tr: 'Okumakta zorlanırsanız kapatın', en: 'Turn this off if they are hard to read', ar: 'أوقفه إن صعبت قراءتها' },
  hero: { tr: 'Üstteki görsel', en: 'Picture at the top', ar: 'الصورة في الأعلى' },
  heroPen: { tr: 'Yakındaki İslam eserinin çizimi', en: 'Drawing of a nearby Islamic landmark', ar: 'رسم معلم إسلامي قريب' },
  heroPenSub: { tr: 'Çizimi yoksa fotoğrafı; dokununca hikâyesi', en: 'Its photo if there is no drawing; tap for its story', ar: 'أو صورته إن لم يوجد رسم؛ المس لقصته' },
  heroPhoto: { tr: 'Yakındaki İslam eserinin fotoğrafı', en: 'Photo of a nearby Islamic landmark', ar: 'صورة معلم إسلامي قريب' },
  heroPhotoSub: { tr: 'Gece fotoğrafı güneş batınca', en: 'Night photo after sunset', ar: 'صورة ليلية بعد الغروب' },
  heroArt: { tr: 'Gökyüzü çizimi (güneş ve ay)', en: 'Sky drawing (sun and moon)', ar: 'رسم السماء (الشمس والقمر)' },
  behaviour: { tr: 'Kullanım', en: 'Behaviour', ar: 'الاستخدام' },
  map3d: { tr: 'Haram/Nebevî haritası 3D açılsın', en: 'Open the Haram/Nabawi map in 3D', ar: 'فتح الخريطة ثلاثية الأبعاد' },
  map3dSub: { tr: 'Kapalıysa 2D plan görünümüyle açılır; haritadaki 2D/3D düğmesiyle her an değişir.', en: 'Off: opens in 2D plan view; switch any time with the 2D/3D button.', ar: 'إذا أُوقف تُفتح بعرض مسطح.' },
  swipe: { tr: 'Sekmeler arasında kaydırarak geç', en: 'Swipe between tabs', ar: 'التنقل بين التبويبات بالسحب' },
  motion: { tr: 'Hareketleri azalt', en: 'Reduce motion', ar: 'تقليل الحركة' },
  motionSub: { tr: 'Kalem, geçiş ve pusula animasyonları kapanır.', en: 'Turns off the pen, transition and compass animations.', ar: 'إيقاف حركة القلم والانتقال والبوصلة.' },
  motionPhone: { tr: 'Telefonunuzun ayarında kapalı, uygulama da ona uyar.', en: 'Turned off in your phone’s settings, and the app follows them.', ar: 'متوقفة في إعدادات هاتفك، والتطبيق يتبعها.' },
  haptics: { tr: 'Titreşim', en: 'Haptics', ar: 'الاهتزاز' },
  hapticsSub: { tr: 'Zikir sayacı, kıble ve tavafta kısa titreşim.', en: 'Short vibration in dhikr counter, qibla and tawaf.', ar: 'اهتزاز قصير في المسبحة والقبلة والطواف.' },
  data: { tr: 'Veriler', en: 'Data', ar: 'البيانات' },
  offline: { tr: 'Çevrimdışı paket', en: 'Offline pack', ar: 'الحزمة دون اتصال' },
  offlineSub: { tr: 'Kur’an, meal, dua sesleri ve Mekke/Medine haritasını indirin.', en: 'Download the Quran, translation, du‘a audio and maps.', ar: 'نزّل القرآن والترجمة والخرائط.' },
  backup: { tr: 'Yedekle', en: 'Back up', ar: 'نسخ احتياطي' },
  backupSub: { tr: 'Zikir defteri, kaza, ayraçlar, otel, sağlık kartı ve ayarlar tek dosyada.', en: 'Dhikr log, make-ups, bookmarks, hotel, medical card and settings in one file.', ar: 'كل بياناتك في ملف واحد.' },
  restore: { tr: 'Yedekten geri yükle', en: 'Restore from backup', ar: 'استعادة' },
  restoreSub: { tr: 'Yeni telefona geçince yedek dosyasını seçin.', en: 'Pick the backup file on your new phone.', ar: 'اختر ملف النسخة الاحتياطية.' },
  restoreAsk: { tr: 'Yedekteki kayıtlar bu telefondakilerin üzerine yazılacak. Devam edilsin mi?', en: 'Backup entries will overwrite the ones on this phone. Continue?', ar: 'ستُستبدل البيانات الحالية. متابعة؟' },
  restored: { tr: '{d} tarihli yedekten {n} geri yüklendi. Görünmesi için uygulama yeniden başlayacak.', en: 'Restored {n} from the backup of {d}. The app will restart to show them.', ar: 'تمت استعادة {n} من نسخة {d}. سيُعاد تشغيل التطبيق لعرضها.' },
  restart: { tr: 'Yeniden başlat', en: 'Restart', ar: 'إعادة التشغيل' },
  backedUp: { tr: '{n} yedeklendi. Dosya indirilenlerde.', en: 'Backed up {n}. The file is in your downloads.', ar: 'تم نسخ {n}. الملف في التنزيلات.' },
  failed: { tr: 'İşlem yapılamadı', en: 'Could not complete', ar: 'تعذّر الإتمام' },
  noRoom: { tr: 'Telefonda yer kalmadığı için {n} geri yüklenemedi. Yer açıp yeniden deneyin.', en: '{n} could not be restored because the phone is full. Free up some space and try again.', ar: 'تعذّرت استعادة {n} لامتلاء ذاكرة الهاتف. أفرغ بعض المساحة ثم أعد المحاولة.' },
  badFile: { tr: 'Bu dosya bir MATAF yedeği değil ya da bozuk. “mataf-yedek” ile başlayan dosyayı seçin.', en: 'This file is not a MATAF backup or it is damaged. Pick the file whose name starts with “mataf-yedek”.', ar: 'هذا الملف ليس نسخة MATAF أو أنه تالف. اختر الملف الذي يبدأ اسمه بـ «mataf-yedek».' },
  methodNote: { tr: 'Mekke ve Medine’deyken her zaman Ümmü’l-Kurâ kullanılır.', en: 'In Makkah and Madinah, Umm al-Qura is always used.', ar: 'في مكة والمدينة يُستخدم تقويم أم القرى دائمًا.' },
  about3d: { tr: 'Mescid-i Haram ve Mescid-i Nebevî’nin 3D biçimi, kapı yerleri ve çevredeki binalar OpenStreetMap verisinden (© OpenStreetMap katkıcıları, ODbL); doğruluğu bu veri kadardır. Kâbe ve Yeşil Kubbe kendi modelimizdir.', en: 'The 3D shape of the Haram and the Prophet’s Mosque, gate positions and nearby buildings come from OpenStreetMap (© OpenStreetMap contributors, ODbL) and are as accurate as that data. The Kaaba and the Green Dome are our own models.', ar: 'الشكل ثلاثي الأبعاد للمسجد الحرام والمسجد النبوي ومواقع الأبواب والمباني المحيطة من OpenStreetMap ‏(© المساهمون، ODbL)، ودقتها بقدر دقة هذه البيانات. أما الكعبة والقبة الخضراء فنموذجان من تصميمنا.' },
  osmLic: { tr: 'OpenStreetMap lisansı', en: 'OpenStreetMap licence', ar: 'رخصة OpenStreetMap' },
} satisfies Record<string, { tr: string; en: string; ar: string }>;

export default function Settings() {
  const { t, lang: lg, setLang } = useI18n();
  const { backend } = useReports();
  const { place, city } = useSavedPlace();
  const method = useMethod(place === 'city' ? city?.cc : undefined); // elle seçilen şehirde ülkesinin yöntemi
  const [updMsg, setUpdMsg] = useState<string | null>(null);
  const [errCount, setErrCount] = useState(0);
  useFocusEffect(useCallback(() => { getErrors().then((x) => setErrCount(x.length)); }, []));
  const { prefs: theme, dark, still, setTheme } = useTheme();
  const [notif, setNotif] = useState<NotifPrefs | null>(null);
  const l = (k: keyof typeof L) => pick(L[k], lg);
  useFocusEffect(useCallback(() => { loadNotifPrefs().then(setNotif); }, []));
  const doExport = () => {
    exportBackup(Constants.expoConfig?.version ?? '')
      .then((n) => { if (Platform.OS === 'web') inform(t, l('backup'), l('backedUp').replace('{n}', count(n, 'record', lg))); })
      .catch((e) => inform(t, l('failed'), String(e?.message ?? e)));
  };
  const load = () => {
    importBackup()
      .then((r) => {
        if (!r) return;
        const day = dateText(new Date(r.at), lg, { day: 'numeric', month: 'long', year: 'numeric' });
        const lost = r.lost ? `\n\n${l('noRoom').replace('{n}', count(r.lost, 'record', lg))}` : '';
        showDialog(l('restore'), l('restored').replace('{n}', count(r.count, 'record', lg)).replace('{d}', day) + lost, [{ text: l('restart'), onPress: restartApp }]);
      })
      .catch(() => inform(t, l('failed'), l('badFile')));
  };
  const doImport = () => confirm(t, l('restore'), { message: l('restoreAsk'), yes: l('restore'), onYes: load });
  const errTitle = l('errs').replace('{n}', num(errCount, lg));
  const notifSub = !notif ? '' : !notif.enabled ? l('notifOff')
    : [notif.before ? l('before').replace('{t}', duration(notif.before, lg)) : '', notif.atTime ? l('atTime') : '', pick((SOUNDS.find((x) => x.id === notif.sound) ?? SOUNDS[0]).ml, lg)].filter(Boolean).join(' · ');

  return (
    <Screen>
      <Header back title={t('settings.title')} />

      <SectionTitle>{l('look')}</SectionTitle>
      <Segmented<ThemeMode> value={theme.mode} onChange={(m) => setTheme({ mode: m })}
        options={[{ value: 'light', label: l('light') }, { value: 'dark', label: l('dark') }, { value: 'system', label: l('system') }]} />
      <Text style={T.small}>{l('palette')}</Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {(Object.keys(PALETTES) as PaletteId[]).map((id) => {
          const on = id === theme.palette;
          const c = colorsFor(dark, id);
          return (
            <InkPressable key={id} onPress={() => setTheme({ palette: id })} {...a11y('radio', { selected: on })}
              accessibilityLabel={pick(PALETTES[id].name, lg)}
              style={({ pressed }) => ({ width: '31%', minWidth: fsShown(90), padding: 8, gap: 6, borderRadius: 14, borderWidth: on ? 2 : 1, borderColor: on ? C.accent : C.border, backgroundColor: c.bg, opacity: pressed ? 0.8 : 1 })}>
              <View style={{ flexDirection: 'row', gap: 4 }}>
                <InkView style={{ flex: 2, height: 22, borderRadius: 6, backgroundColor: c.fill, alignItems: 'center', justifyContent: 'center' }}>
                  {on && <Icon name="check" color={c.onAccent} size={14} width={3} />}
                </InkView>
                <InkView style={{ flex: 1, height: 22, borderRadius: 6, backgroundColor: c.route }} />
                <InkView style={{ flex: 1, height: 22, borderRadius: 6, backgroundColor: c.accentTint }} />
              </View>
              <Text style={{ ...hs(13), color: c.ink }}>{pick(PALETTES[id].name, lg)}</Text>
            </InkPressable>
          );
        })}
      </View>

      <Text style={T.small}>{l('text')}</Text>
      <Segmented<string> value={String(theme.text)} onChange={(v) => setTheme({ text: Number(v) })}
        options={TEXT_STEPS.map((x) => ({ value: String(x.v), label: pick(x.l, lg) }))} />
      <Text style={T.small}>{l('arabic')}</Text>
      <Segmented<string> value={String(theme.arabic)} onChange={(v) => setTheme({ arabic: Number(v) })}
        options={AR_STEPS.map((x) => ({ value: String(x.v), label: x.l }))} />
      <Card tint={C.surface} style={{ gap: 6 }}>
        <Text style={T.arabic}>بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ</Text>
        <Text style={T.body}>{l('sample')}</Text>
      </Card>
      <ToggleRow title={l('pen')} sub={l('penSub')} value={!theme.plainHead} onChange={(v) => setTheme({ plainHead: !v })} />

      <SectionTitle>{t('settings.language')}</SectionTitle>
      <Segmented<string> value={lg} onChange={(code) => {
        const to = LANGS.find((x) => x.code === code);
        if (to) setLang(to.code);
      }} options={LANGS.map((x) => ({ value: x.code, label: x.label }))} />

      <SectionTitle>{l('timesSec')}</SectionTitle>
      <SelectRow<MethodId> title={t('settings.method')} value={method} options={METHODS.map((m) => ({ value: m.id, label: pick(m.label, lg) }))}
        onChange={(id) => { setMethod(id); }} left={<Icon name="clock" color={C.accent} />} />
      <Text style={T.small}>{l('methodNote')}</Text>
      <ListRow title={l('notif')} subtitle={notifSub} onPress={() => router.push('/bildirimler')}
        left={<Icon name="bell" color={notif?.enabled ? C.accent : C.muted} />} />
      <WidgetPinRow />

      <SectionTitle>{l('home')}</SectionTitle>
      <SelectRow<HomeId> title={l('homeScreen')} value={theme.home} options={HOMES.map((h) => ({ value: h.id, label: pick(h.l, lg) }))}
        onChange={(id) => setTheme({ home: id })} left={<Icon name="home" color={C.accent} />} />
      <SelectRow<HeroMode> title={l('hero')} value={theme.hero ?? 'pen'}
        options={[{ value: 'pen', label: l('heroPen'), sub: l('heroPenSub') }, { value: 'photo', label: l('heroPhoto'), sub: l('heroPhotoSub') }, { value: 'art', label: l('heroArt') }]}
        onChange={(v) => setTheme({ hero: v })} left={<Icon name="camera" color={C.accent} />} />

      <SectionTitle>{l('tabs')}</SectionTitle>
      <Text style={T.small}>{l('tabsSub')}</Text>
      {normTabs(theme.tabs).map((cur, i) => (
        <SelectRow<TabId> key={i} title={pick(SLOT_NAMES[i], lg)} value={cur} options={TAB_IDS.map((id) => ({ value: id, label: pick(TAB_LABEL[id], lg) }))}
          onChange={(id) => setTheme({ tabs: setSlot(theme.tabs, i, id) })} left={<Icon name="grid" color={C.accent} />} />
      ))}

      <SectionTitle>{l('behaviour')}</SectionTitle>
      <ToggleRow line title={l('map3d')} sub={l('map3dSub')} value={theme.map3d} onChange={(v) => setTheme({ map3d: v })} />
      <ToggleRow line title={l('swipe')} value={theme.swipeTabs} onChange={(v) => setTheme({ swipeTabs: v })} />
      <ToggleRow line title={l('motion')} sub={l(still && !theme.reduceMotion ? 'motionPhone' : 'motionSub')} value={still} onChange={(v) => setTheme({ reduceMotion: v })} />
      <ToggleRow line title={l('haptics')} sub={l('hapticsSub')} value={theme.haptics} onChange={(v) => setTheme({ haptics: v })} />

      <SectionTitle>{l('data')}</SectionTitle>
      <ListRow title={l('offline')} subtitle={l('offlineSub')} onPress={() => router.push('/cevrimdisi')}
        left={<Icon name="data" color={C.accent} />} />
      <ListRow title={l('backup')} subtitle={l('backupSub')} onPress={doExport}
        left={<Icon name="share" color={C.accent} />} />
      <ListRow title={l('restore')} subtitle={l('restoreSub')} onPress={doImport}
        left={<Icon name="up" color={C.accent} />} />
      <ListRow title={t('data.title')} subtitle={t('data.sub')} onPress={() => router.push('/veriler')}
        left={<Icon name="data" color={C.accent} />} />

      <SectionTitle>{t('settings.about')}</SectionTitle>
      <ListRow title={l('shareApp')} subtitle={l('shareAppSub')} left={<Icon name="share" color={C.accent} />} onPress={() => { shareApp(t, lg); }} />
      {Platform.OS === 'android' && (
        <ListRow title={l('upd')} subtitle={updMsg ?? undefined} left={<Icon name="refresh" color={C.accent} />} onPress={() => {
          setUpdMsg('…');
          checkUpdate(true).then((u) => {
            if (!u) { setUpdMsg(l('updNone')); return; }
            setUpdMsg(l('updNew').replace('{v}', u.version));
            confirm(t, l('updNew').replace('{v}', u.version), { yes: l('download'), onYes: () => { Linking.openURL(u.apk).catch(() => undefined); } });
          }).catch(() => setUpdMsg(l('updFail')));
        }} />
      )}
      {errCount > 0 && (
        <ListRow title={errTitle} subtitle={l('errsSub')} left={<Icon name="alert" color={C.limited} />}
          onPress={() => showDialog(errTitle, l('errsSub'), [
            { text: t('common.cancel'), style: 'cancel' },
            { text: l('errsDel'), style: 'destructive', onPress: () => { clearErrors().then(() => setErrCount(0)); } },
            { text: l('errsShare'), onPress: () => { errorReport().then((m) => shareText(t, m)).catch(() => undefined); } },
          ])} />
      )}
      <Card tint={C.surface}>
        <Text style={T.body}>MATAF {Constants.expoConfig?.version ?? ''}</Text>
        <Text style={T.small}>{backend === 'supabase' ? `${l('server')}: ${t('settings.backendRemote')}` : l('backendNote')}</Text>
        <Text style={T.small}>{l('about3d')}</Text>
        <Pressable onPress={() => Linking.openURL('https://www.openstreetmap.org/copyright')} accessibilityRole="link" style={{ minHeight: 44, justifyContent: 'center' }}>
          <Text style={{ fontSize: fs(13), color: C.accent, fontWeight: '700' }}>{l('osmLic')} ↗</Text>
        </Pressable>
      </Card>
    </Screen>
  );
}
