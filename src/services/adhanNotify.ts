// Ezan hatırlatmalarını telefona kurar (expo-notifications, yerel bildirim — sunucu gerekmez).
// Notlar:
//  • Expo Go'da yerel bildirimler çalışır ama uygulamaya özel sesler (zil, çan…) yalnız kendi derlemenizde
//    (EAS / development build) duyulur; Expo Go'da telefonun varsayılan sesi çalar.
//  • Plan Android'de 14, iOS'ta en çok 7 günlüktür (iOS 64 bekleyen bildirim tutar); uygulama her açıldığında, yer,
//    yöntem ya da dil değişince yenilenir. Uygulama hiç açılmazsa plan bitmeden bir hatırlatma gelir.
//  • Kullanıcının ezan kaydı Android'de "vakit girdi" bildiriminin sesidir (ownAdhan.android.ts), uygulama kapalıyken de
//    tamamı okunur. Uygulama öndeyken bildirim sessiz gelir, ezanı AdhanHost çalar (ekranda "Durdur" düğmesi olsun diye).
//    iOS'ta bildirim sesi 30 saniyeyi geçemez: kayıt uygulama açıkken ya da bildirime dokununca çalar.
import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';
import * as Notifications from 'expo-notifications';
import { Linking, Platform } from 'react-native';

import { PALETTES, colorsFor, type PaletteId } from '../constants/theme';
import { DEFAULT_NOTIF, SOUNDS, channelId, notifText, planExtras, planNotifications, renewReminder, type NotifPrefs } from './adhanPlan';
import type { City } from './cities';
import { deviceZone, placeStillHere } from './country';
import { knownPlace, locationAllowed, refreshCoarse } from './location';
import { getMethod } from './method';
import { ownAdhanChannel } from './ownAdhan';
import { PRAYED_ACTION, registerPrayedTask } from './prayedTask';
import { PLACES, fmtTime, methodAt, times, type MethodId } from './prayer';
import { dayKey } from './prayerLog';
import { savedPlace } from './prayerPlace';
import { isRamadan, nextDays, ramadanDays } from './ramadan';
import { patchPersisted } from './usePersisted';

/** Vakit girdi bildirimindeki "Kıldım" düğmesinin kategorisi */
const PRAYER_CATEGORY = 'prayer-at';

export const NOTIF_KEY = 'adhan:prefs';
type Lang = 'tr' | 'en' | 'ar';

export const notificationsSupported = Platform.OS !== 'web';

const ANDROID = Platform.OS === 'android';
/** Plan kaç günlük (Android'de uygulama başına 500 alarm sınırının çok altında; iOS'u 64 bildirim sınırı belirler) */
export const PLAN_DAYS = ANDROID ? 14 : 7;
const MAX_PENDING = ANDROID ? 220 : 60;
/** Bu uygulamanın kurduğu planın kimlikleri; deneme bildirimi plan yenilenirken silinmez. */
const TEST_ID = 'deneme';

export function mergeNotif(raw: Partial<NotifPrefs> | null | undefined): NotifPrefs {
  return { ...DEFAULT_NOTIF, ...(raw ?? {}), prayers: { ...DEFAULT_NOTIF.prayers, ...(raw?.prayers ?? {}) } };
}
export async function loadNotifPrefs(): Promise<NotifPrefs> {
  try {
    const raw = await AsyncStorage.getItem(NOTIF_KEY);
    return mergeNotif(raw ? JSON.parse(raw) : null);
  } catch {
    return DEFAULT_NOTIF;
  }
}

let handlerSet = false;
/** Uygulama açıkken gelen bildirim de afiş + ses olarak gösterilsin. */
export function initNotifications() {
  if (!notificationsSupported || handlerSet) return;
  handlerSet = true;
  Notifications.setNotificationHandler({
    handleNotification: async (n) => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: !n.request.content.data?.full, shouldSetBadge: false }),
  });
}

const REMINDER_CHANNEL = 'hatirlatma-v1';

/** Kur'an dinlerken çıkan denetimlerin kanalı (expo-audio): önceden kurulmazsa telefonun ayarlarında "expo_audio_channel" yazar */
const nameListeningChannel = (lang: Lang) => Notifications.setNotificationChannelAsync('expo_audio_channel', {
  name: { tr: 'Kur’an dinleme', en: 'Quran listening', ar: 'الاستماع إلى القرآن' }[lang],
  importance: Notifications.AndroidImportance.LOW, // eslint-disable-line import/namespace
});

async function ensureChannels(lang: Lang) {
  if (Platform.OS !== 'android') return;
  await Notifications.setNotificationChannelAsync(REMINDER_CHANNEL, {
    name: { tr: 'Mübarek gün ve hac hatırlatmaları', en: 'Holy day and Hajj reminders', ar: 'تذكيرات الأيام المباركة والحج' }[lang],
    importance: Notifications.AndroidImportance.HIGH, // eslint-disable-line import/namespace
    sound: 'default',
    enableVibrate: true,
    lockscreenVisibility: Notifications.AndroidNotificationVisibility.PUBLIC, // eslint-disable-line import/namespace
  });
  const title = { tr: 'Ezan hatırlatma', en: 'Adhan reminder', ar: 'تذكير الأذان' }[lang];
  for (const s of SOUNDS) {
    await Notifications.setNotificationChannelAsync(channelId(s.id), {
      name: `${title} · ${s.ml[lang]}`,
      importance: Notifications.AndroidImportance.HIGH, // eslint-disable-line import/namespace -- çalışma zamanında var; eklenti enum dışa aktarımını göremiyor
      sound: s.file ?? (s.id === 'default' ? 'default' : null),
      vibrationPattern: [0, 400, 250, 400],
      enableVibrate: true,
      lockscreenVisibility: Notifications.AndroidNotificationVisibility.PUBLIC, // eslint-disable-line import/namespace
    });
  }
}

const OWN_NAME = { tr: 'Ezan · kendi kaydınız', en: 'Adhan · your recording', ar: 'الأذان · تسجيلك' };

export async function notifPermission(ask: boolean): Promise<boolean> {
  if (!notificationsSupported) return false;
  const cur = await Notifications.getPermissionsAsync();
  if (cur.granted || cur.ios?.status === Notifications.IosAuthorizationStatus.PROVISIONAL) return true; // eslint-disable-line import/namespace
  if (!ask || !cur.canAskAgain) return false;
  const r = await Notifications.requestPermissionsAsync({ ios: { allowAlert: true, allowSound: true, allowBadge: false } });
  return r.granted;
}

/**
 * Android 12+ "Alarmlar ve hatırlatıcılar" (tam zamanlı alarm) izni. Android 14'te yeni kurulumda kapalı gelir;
 * kapalıyken sistem bildirimleri ve ana ekran kutusunun vakit yenilemesini 10 dakikaya kadar geciktirebilir.
 */
export async function exactAlarmGranted(): Promise<boolean> {
  if (Platform.OS !== 'android') return true;
  try { return (await Notifications.getExactAlarmPermissionsAsync()).granted; } catch { return true; }
}

/** İzin ekranını açar; kullanıcı uygulamaya dönünce sonucu verir. */
export async function askExactAlarm(): Promise<boolean> {
  if (Platform.OS !== 'android') return true;
  try { return (await Notifications.requestExactAlarmPermissionsAsync()).granted; } catch { return false; }
}

/** Bildirim açık seçilmiş ama telefonun izni yok: yeni telefon, yedekten dönüş, Android'in uzun süre açılmayan uygulamadan izni geri alması */
export async function notifBlocked(): Promise<boolean> {
  if (!notificationsSupported) return false;
  const p = await loadNotifPrefs();
  return (p.enabled || p.hajj || p.quran || p.sahur) && !(await notifPermission(false));
}

/** "İzin ver": sistem sorabiliyorsa sorar ve planı kurar; soramıyorsa (iki kez reddedilmiş) telefonun bildirim ayarını açar */
export async function unblockNotif(lang: Lang): Promise<ApplyResult> {
  if ((await Notifications.getPermissionsAsync()).canAskAgain) return changeNotif({}, lang);
  const page = [{ key: 'android.provider.extra.APP_PACKAGE', value: Constants.expoConfig?.android?.package ?? '' }];
  await (ANDROID ? Linking.sendIntent('android.settings.APP_NOTIFICATION_SETTINGS', page) : Linking.openSettings()).catch(() => Linking.openSettings());
  return { ok: false, count: 0, reason: 'permission' };
}

type Spot = { lat: number; lng: number; tz?: string; method: MethodId };
const holySpot = (id: 'makkah' | 'madinah'): Spot => ({ ...PLACES[id], method: 'UmmAlQura' });
const citySpot = async (c: City): Promise<Spot> => ({ lat: c.lat, lng: c.lng, tz: c.tz, method: methodAt(c.lat, c.lng, await getMethod(c.cc)) });

/**
 * Hangi yerin vakitleri? "Konumum": bulunulan yer; konum izni yoksa Ana sayfada elle seçilen şehir (0.30.0: konum vermeyen
 * de ezanı duysun), o da yoksa son bilinen yer, en son Ana sayfada seçili Mekke ya da Medine. `ask` ise izin istenir ve
 * konum beklenir.
 */
async function resolvePlace(p: NotifPrefs, ask: boolean): Promise<Spot | null> {
  if (p.place === 'makkah' || p.place === 'madinah') return holySpot(p.place);
  const { place, city } = await savedPlace();
  if (city && (p.place === 'city' || (place === 'city' && !(await locationAllowed())))) return citySpot(city);
  const old = p.lat != null && p.lng != null ? { lat: p.lat, lng: p.lng } : null; // 0.27.0'ın kaydı
  const fix = (await knownPlace()) ?? (ask || (await locationAllowed()) ? await refreshCoarse(ask) : null) ?? (old && placeStillHere(old, deviceZone()) ? old : null);
  if (fix) return { lat: fix.lat, lng: fix.lng, method: methodAt(fix.lat, fix.lng, await getMethod()) };
  if (place === 'city' && city) return citySpot(city); // izin var ama telefonun konumu kapalı
  return place === 'makkah' || place === 'madinah' ? holySpot(place) : null;
}

/** Android: bildirimin simgesi seçilen palette (düğme yazısını Android 12+ sistemin renginde yazar). Palet değişince plan uygulamanın sonraki açılışında yenilenir */
export async function notifTint(): Promise<{ color?: string }> {
  if (!ANDROID) return {};
  try {
    const { palette } = JSON.parse((await AsyncStorage.getItem('theme:prefs')) ?? '{}') as { palette?: PaletteId };
    return palette && PALETTES[palette] ? { color: colorsFor(false, palette).accent } : {};
  } catch { return {}; }
}

export type ApplyResult = { ok: boolean; count: number; first?: Date; reason?: 'web' | 'permission' | 'location' | 'off' | 'error' };
type Request = Notifications.NotificationRequestInput & { identifier: string };

/** Bu açılışta telefona kurulan bildirimler (kimlik → içerik): aynısı ikinci kez kurulmaz. */
const placed = new Map<string, string>();
let listed = false;

/**
 * Telefondaki planı istenen hale getirir: fazlalar silinir, eksik ya da değişmiş olanlar kurulur. Önceden hepsi silinip
 * yeniden kuruluyordu; uygulama arada kapanırsa hiç bildirim kalmıyordu. Her açılışta bir kez hepsi yeniden kurulur
 * (bazı telefonlar pil tasarrufunda alarmları siler).
 */
async function sync(wanted: Request[], exact: boolean) {
  const keep = new Set(wanted.map((w) => w.identifier));
  const old = listed ? [...placed.keys()] : (await Notifications.getAllScheduledNotificationsAsync()).map((n) => n.identifier);
  for (const id of old) {
    if (keep.has(id) || id === TEST_ID) continue;
    await Notifications.cancelScheduledNotificationAsync(id);
    placed.delete(id);
  }
  listed = true;
  for (const w of wanted) {
    const sig = JSON.stringify([w, exact]);
    if (placed.get(w.identifier) === sig) continue;
    await Notifications.scheduleNotificationAsync(w);
    placed.set(w.identifier, sig);
  }
}

async function build(prefs: NotifPrefs, lang: Lang, ask: boolean): Promise<ApplyResult> {
  // Hac, hatim ve sahur hatırlatmaları ezan bildirimlerinden bağımsız açılabilir
  if (!prefs.enabled && !prefs.hajj && !prefs.quran && !prefs.sahur) {
    await sync([], false);
    return { ok: true, count: 0, reason: 'off' };
  }
  if (!(await notifPermission(ask))) return { ok: false, count: 0, reason: 'permission' };
  const exactPlace = prefs.enabled || prefs.sahur; // hac ve hatim için Mekke'nin vakti de yeter
  const resolved = await resolvePlace(prefs, ask && exactPlace);
  if (!resolved && exactPlace) {
    await sync([], false); // telefondaki plan başka yere göre kurulmuştur (yolculuk, seçim değişti): yanlış vakitte ezan çalmasın
    return { ok: false, count: 0, reason: 'location' };
  }
  const place = resolved ?? { ...PLACES.makkah, method: 'UmmAlQura' as MethodId };
  await ensureChannels(lang);
  await setPrayedCategory(lang);
  const now = new Date();
  const timesFor = (day: Date) => times(place.lat, place.lng, place.method, day);
  const extras = planExtras({
    now, days: PLAN_DAYS, lang, special: prefs.enabled && prefs.special, hajj: prefs.hajj, friday: prefs.enabled && prefs.friday, quran: prefs.quran,
    // Sahur bütün Ramazan için birden kurulur: uygulama o sırada haftalarca açılmasa da çalsın (iOS'ta yer yok, 7 gün)
    ...(prefs.sahur ? { sahur: { days: ANDROID ? ramadanDays(now) : nextDays(now, PLAN_DAYS).filter(isRamadan), clock: (at: Date) => fmtTime(at, place.tz) } } : null),
    timesFor,
    timesAt: (lat, lng, day) => times(lat, lng, 'UmmAlQura', day),
  }).slice(0, ANDROID ? 70 : 20);
  // Sınır dolarsa hatırlatmalar önce, ezanlar kalan yere
  const plan = prefs.enabled ? planNotifications(timesFor, now, prefs, { days: PLAN_DAYS, max: MAX_PENDING - extras.length - 1 }) : [];
  const renew = renewReminder(plan, lang);
  const color = await notifTint();
  const sound = SOUNDS.find((s) => s.id === prefs.sound) ?? SOUNDS[0];
  const wanted: Request[] = [...extras, ...(renew ? [renew] : [])].map((x) => {
    const loud = x.wake && sound.id !== 'silent'; // sahur seçilen ezan sesiyle; ses "Sessiz"se telefonun bildirim sesiyle
    return {
      identifier: x.id,
      content: { title: x.title, body: x.body, sound: (loud && sound.file) || 'default', data: { kind: 'reminder', url: x.url }, ...color },
      trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: x.at, channelId: loud ? channelId(sound.id) : REMINDER_CHANNEL },
    };
  });
  const own = await ownAdhanChannel(prefs, OWN_NAME[lang]);
  for (const p of plan) {
    const full = !!own && p.kind === 'at' && p.prayer !== 'sunrise';
    const minutes = Math.round((p.prayerAt.getTime() - p.at.getTime()) / 60000);
    const { title, body } = notifText(p, lang, fmtTime(p.prayerAt, place.tz), minutes);
    wanted.push({
      identifier: p.id,
      content: {
        title,
        body,
        sound: full ? 'default' : sound.file ?? (sound.id === 'silent' ? false : 'default'),
        data: { kind: 'adhan', type: p.kind, prayer: p.prayer, day: dayKey(p.prayerAt), url: '/vakitler', ...(full ? { full } : {}) },
        ...(p.kind === 'at' && p.prayer !== 'sunrise' ? { categoryIdentifier: PRAYER_CATEGORY } : {}),
        ...(ANDROID ? { priority: Notifications.AndroidNotificationPriority.MAX } : {}),
        ...color,
      },
      trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: p.at, channelId: full ? own : channelId(sound.id) },
    });
  }
  await sync(wanted, await exactAlarmGranted());
  const firsts = [plan[0]?.at, extras[0]?.at].filter((d): d is Date => !!d).sort((a, b) => a.getTime() - b.getTime());
  return { ok: true, count: plan.length + extras.length, first: firsts[0] };
}

let queue: Promise<unknown> = Promise.resolve();
/**
 * Bildirimleri tercihlere göre kurar. Sırayla çalışır: Ayarlar'da art arda dokununca ya da açılıştaki yenilemeyle
 * çakışınca iki plan birbirine karışmasın (önceden iki kez kurulan ya da eksik kalan bildirim olabiliyordu).
 */
export function applySchedule(prefs: NotifPrefs, lang: Lang, { ask = false } = {}): Promise<ApplyResult> {
  if (!notificationsSupported) return Promise.resolve({ ok: false, count: 0, reason: 'web' });
  const run = queue.then(() => build(prefs, lang, ask));
  queue = run.catch(() => undefined);
  return run;
}

/**
 * "Kıldım" düğmesi. Android'de arka plan görevi kurulduysa uygulamayı açmadan vakti işler (prayedTask.android.ts);
 * kurulamadıysa ve başka platformda dokununca uygulama açılır, AdhanHost işler.
 */
async function setPrayedCategory(lang: Lang) {
  const background = await registerPrayedTask();
  await Notifications.setNotificationCategoryAsync(PRAYER_CATEGORY, [
    { identifier: PRAYED_ACTION, buttonTitle: { tr: 'Kıldım', en: 'I prayed', ar: 'صلّيت' }[lang], options: { opensAppToForeground: !background } },
  ]).catch(() => undefined);
}

/** Uygulama açılışında, öne gelişinde, yer ya da yöntem değişince sessizce yenile (izin istemeden). */
export async function refreshSchedule(lang: Lang) {
  if (!notificationsSupported) return;
  if (ANDROID) await nameListeningChannel(lang).catch(() => undefined);
  await applySchedule(await loadNotifPrefs(), lang).catch(() => undefined);
}

/** Ezan bildirimleri ekranı dışından değişiklik (karşılama, hac, hatim): tercihi kaydeder ve planı kurar. */
export async function changeNotif(patch: Partial<NotifPrefs>, lang: Lang, { ask = true } = {}): Promise<ApplyResult> {
  return applySchedule(mergeNotif(await patchPersisted(NOTIF_KEY, DEFAULT_NOTIF, patch)), lang, { ask });
}

/** Seçilen sesi denemek için 5 sn sonra bir örnek bildirim. "Kıldım" düğmesi de görünür; dokununca yalnız kapanır. */
export async function sendTest(prefs: NotifPrefs, lang: Lang) {
  if (!(await notifPermission(true))) return false;
  await ensureChannels(lang);
  await setPrayedCategory(lang);
  const sound = SOUNDS.find((s) => s.id === prefs.sound) ?? SOUNDS[0];
  const own = await ownAdhanChannel(prefs, OWN_NAME[lang]);
  const heard = own ? { tr: prefs.adhanName, en: prefs.adhanName, ar: prefs.adhanName } : sound.ml;
  await Notifications.scheduleNotificationAsync({
    identifier: TEST_ID,
    content: {
      title: { tr: 'Deneme: ezan hatırlatması', en: 'Test: adhan reminder', ar: 'تجربة: تذكير الأذان' }[lang],
      body: { tr: `Ses: ${heard.tr}`, en: `Sound: ${heard.en}`, ar: `الصوت: ${heard.ar}` }[lang],
      sound: own ? 'default' : sound.file ?? (sound.id === 'silent' ? false : 'default'),
      data: { kind: 'adhan', type: 'at', test: true, ...(own ? { full: true } : {}) },
      categoryIdentifier: PRAYER_CATEGORY,
      ...(await notifTint()),
    },
    trigger: { type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL, seconds: 5, channelId: own ?? channelId(sound.id) },
  });
  return true;
}
