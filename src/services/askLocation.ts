// "Konuma izin ver" düğmelerinin ortak işi (Ana sayfa, En yakın cami, Yol tarifi, karşılama): izni yeniden ister ya da
// telefonun ayarlarını açar. Tarayıcı reddedilen izni bir daha sormaz; orada nasıl açılacağını anlatan pencere çıkar.
import { Platform } from 'react-native';

import type { Key, Lang } from '@/i18n/strings';
import { inform } from './dialog';
import { fixLocation } from './location';

const TITLE: Record<Lang, string> = { tr: 'Konum izni', en: 'Location permission', ar: 'إذن الموقع' };
const IOS: Record<Lang, string> = {
  tr: 'iPhone’da Ayarlar › Gizlilik ve Güvenlik › Konum Servisleri › Safari Web Siteleri bölümünden izin verin, sonra bu sayfayı yeniden açın.',
  en: 'On iPhone, allow it in Settings › Privacy & Security › Location Services › Safari Websites, then reopen this page.',
  ar: 'على الآيفون اسمح به من الإعدادات › الخصوصية والأمن › خدمات الموقع › مواقع سفاري، ثم أعد فتح هذه الصفحة.',
};
const OTHER: Record<Lang, string> = {
  tr: 'Adres çubuğundaki kilit ya da ayar simgesine dokunup Konum iznini açın, sonra sayfayı yenileyin.',
  en: 'Tap the lock or settings icon in the address bar, allow Location, then reload the page.',
  ar: 'اضغط رمز القفل أو الإعدادات في شريط العنوان واسمح بالموقع، ثم أعد تحميل الصفحة.',
};

/** Konum alınabildiyse true. */
export async function askLocation(t: (key: Key) => string, lang: Lang): Promise<boolean> {
  const r = await fixLocation().catch(() => 'no' as const);
  if (r === 'no' && Platform.OS === 'web') {
    const ios = typeof navigator !== 'undefined' && (/iPad|iPhone|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1));
    inform(t, TITLE[lang], (ios ? IOS : OTHER)[lang]);
  }
  return r === 'ok';
}
