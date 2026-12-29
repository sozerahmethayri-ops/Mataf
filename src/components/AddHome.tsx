// "Ana ekrana ekleyin" (iPhone'daki web sürümü): karşılama ekranı, Ayarlar ve ana sayfa aynı tarifi kullanır. Ana sayfadaki
// uyarı yalnız kaydı olan ve henüz eklememiş kullanıcıya çıkar; kapatılınca bir daha gelmez (neden: services/addHome).
// Kaydı olandan önce onları dosyaya kaydetmesi istenir; ana ekrandan ilk açılışta karşılama ekranı o dosyayı sorar.
import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';
import { useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

import { Icon } from './Icon';
import { InkView } from './ink';
import { ListRow } from './ui';
import { C, fs, hs } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import type { Key, Lang } from '@/i18n/strings';
import { HOME_WAY, hasRecords } from '@/services/addHome';
import { exportBackup } from '@/services/backup';
import { showDialog } from '@/services/dialog';
import { usePersisted } from '@/services/usePersisted';

const L = {
  title: { tr: 'Ana ekrana ekleyin', en: 'Add to your home screen', ar: 'أضفه إلى الشاشة الرئيسية' },
  share: {
    tr: 'Tarayıcının Paylaş düğmesine (kare ve yukarı ok) dokunun, açılan listeden “Ana Ekrana Ekle”yi seçin.',
    en: 'Tap the browser’s Share button (square with an arrow), then choose “Add to Home Screen” from the list.',
    ar: 'اضغط زر المشاركة في المتصفح (مربع وسهم)، ثم اختر «إضافة إلى الشاشة الرئيسية» من القائمة.',
  },
  dots: {
    tr: 'Adres çubuğunun yanındaki ••• düğmesine, sonra “Paylaş”a dokunun; açılan listeden “Ana Ekrana Ekle”yi seçin. Paylaş düğmesi (kare ve yukarı ok) ekrandaysa doğrudan ona dokunun.',
    en: 'Tap the ••• button next to the address bar, then “Share”, and choose “Add to Home Screen” from the list. If the Share button (square with an arrow) is on the screen, tap it directly.',
    ar: 'اضغط زر ••• بجانب شريط العنوان ثم «مشاركة»، واختر «إضافة إلى الشاشة الرئيسية» من القائمة. وإذا كان زر المشاركة (مربع وسهم) ظاهرًا فاضغطه مباشرةً.',
  },
  page: {
    tr: 'Adres çubuğunun solundaki simgeye, sonra “Paylaş”a dokunun; açılan listeden “Ana Ekrana Ekle”yi seçin. Paylaş düğmesi (kare ve yukarı ok) ekrandaysa doğrudan ona dokunun.',
    en: 'Tap the icon on the left of the address bar, then “Share”, and choose “Add to Home Screen” from the list. If the Share button (square with an arrow) is on the screen, tap it directly.',
    ar: 'اضغط الأيقونة في بداية شريط العنوان ثم «مشاركة»، واختر «إضافة إلى الشاشة الرئيسية» من القائمة. وإذا كان زر المشاركة (مربع وسهم) ظاهرًا فاضغطه مباشرةً.',
  },
  keep: { tr: 'Uygulama gibi açılır, kayıtlarınız da korunur.', en: 'It opens like an app and your records are kept.', ar: 'يفتح كتطبيق وتُحفظ سجلاتك.' },
  why: { tr: 'Safari, bir hafta girmediğiniz sitenin kayıtlarını silebilir', en: 'Safari may delete the records of a site you have not opened for a week', ar: 'قد يحذف سفاري سجلات الموقع الذي لم تفتحه منذ أسبوع' },
  first: {
    tr: 'Kayıtlarınız ana ekrandaki uygulamaya kendiliğinden geçmez. Önce onları bir dosyaya kaydedin (“Dosyalar’a Kaydet”).',
    en: 'Your records do not move to the app on the home screen by themselves. First save them to a file (“Save to Files”).',
    ar: 'لا تنتقل سجلاتك تلقائيًا إلى التطبيق على الشاشة الرئيسية. احفظها أولًا في ملف («حفظ في الملفات»).',
  },
  save: { tr: 'Kayıtlarımı kaydet', en: 'Save my records', ar: 'حفظ سجلاتي' },
  skip: { tr: 'Atla', en: 'Skip', ar: 'تخطٍّ' },
  then: {
    tr: 'Sonra uygulamayı ana ekrandan açın; karşılama ekranında “Dosyayı seç”e dokunup kaydettiğiniz dosyayı seçin.',
    en: 'Then open the app from the home screen, tap “Choose the file” on the welcome screen and pick the file you saved.',
    ar: 'ثم افتح التطبيق من الشاشة الرئيسية، واضغط «اختيار الملف» في شاشة الترحيب واختر الملف الذي حفظته.',
  },
  hide: { tr: 'Gizle', en: 'Hide', ar: 'إخفاء' },
};

const way = HOME_WAY === 'android' ? null : HOME_WAY;
/** Karşılama ekranındaki adım: iPhone'da adı ve tarifi, başka yerde null */
export const addHomeStep = (lang: Lang) => (way ? { title: pick(L.title, lang), sub: `${pick(L[way], lang)} ${pick(L.keep, lang)}` } : null);
async function guide(t: (key: Key) => string, lang: Lang) {
  if (!way) return;
  const how = (saved: boolean) => showDialog(pick(L.title, lang), `${pick(L[way], lang)}\n\n${pick(saved ? L.then : L.keep, lang)}`, [{ text: t('common.ok') }]);
  if (!hasRecords(await AsyncStorage.getAllKeys().catch(() => []))) { how(false); return; }
  showDialog(pick(L.title, lang), pick(L.first, lang), [
    { text: pick(L.skip, lang), style: 'cancel', onPress: () => how(false) },
    { text: pick(L.save, lang), onPress: () => { exportBackup(Constants.expoConfig?.version ?? '').then((r) => { if (r.done) how(true); else void guide(t, lang); }, () => how(false)); } },
  ]);
}

/** Ayarlar, "Veriler" başlığının altında */
export function AddHomeRow() {
  const { t, lang } = useI18n();
  if (!way) return null;
  return <ListRow title={pick(L.title, lang)} subtitle={`${pick(L.why, lang)}.`} onPress={() => { void guide(t, lang); }} left={<Icon name="share" color={C.accent} />} />;
}

/** Ana sayfada, vakitlerin üstünde */
export function KeepRecords() {
  const { t, lang } = useI18n();
  const [any, setAny] = useState(false);
  const [hint, setHint, ready] = usePersisted('home:addHint', { hidden: false });
  useFocusEffect(useCallback(() => {
    if (way) AsyncStorage.getAllKeys().then((keys) => setAny(hasRecords(keys))).catch(() => undefined);
  }, []));
  if (!way || !any || !ready || hint.hidden) return null;
  return (
    <InkView style={{ flexDirection: 'row', alignItems: 'center', paddingStart: 14, paddingEnd: 4, borderRadius: 16, backgroundColor: C.limitedTint }}>
      <Pressable onPress={() => { void guide(t, lang); }} accessibilityRole="button" style={{ flex: 1, minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10 }}>
        <Icon name="share" size={20} color={C.limited} />
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={{ fontSize: fs(13.5), fontWeight: '600', color: C.ink }}>{pick(L.why, lang)}</Text>
          <Text style={{ ...hs(14.5), color: C.limited }}>{pick(L.title, lang)} ›</Text>
        </View>
      </Pressable>
      <Pressable onPress={() => setHint({ hidden: true })} accessibilityRole="button" accessibilityLabel={pick(L.hide, lang)} style={{ width: 44, minHeight: 44, alignItems: 'center', justifyContent: 'center' }}>
        <Icon name="close" size={16} color={C.ink} />
      </Pressable>
    </InkView>
  );
}
