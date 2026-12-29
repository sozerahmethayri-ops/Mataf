// Ana ekran namaz vakti küçük uygulamalarını (Android; dört boy) güncel tutar: vakit ekranı açıldığında
// 30 günün vakitlerini hesaplayıp hepsine yazar ve vakit girdiği anlarda yenilenmeleri için alarm kurar
// (yerel yama: scheduleWidgetTicks). Yer, yöntem, dil ya da tema değişince yeniden yazılır.
// Küçük uygulama modülleri geç yüklenir; yerel modül yoksa (ör. Expo Go) sessizce atlanır.
import { requireOptionalNativeModule } from 'expo';
import * as Notifications from 'expo-notifications';
import { useEffect } from 'react';
import { AppState, Dimensions, useWindowDimensions } from 'react-native';

import { useI18n } from '@/i18n';
import { dateText } from '@/i18n/format';
import { loadNotifPrefs, notifPermission, notifTint } from './adhanNotify';
import type { Lang } from '@/i18n/strings';
import { hijriText } from './hijri';
import { PRAYERS, civilDay, dayStart, fmtTime, times } from './prayer';
import { useTheme } from './ThemeContext';
import { buildWidgetProps, noticeCells, noticeHead, widgetPlace, widgetTicks } from './widgetProps';
import type { WidgetSyncInput } from './widgetSync';

type Snap = { updateSnapshot(props: object): void };
/** Dört vakit boyu: orta (4×2), küçük (2×2), liste (2×3), şerit (4×1); beşincisi namaz takibi (4×2, logWidget.android.ts) */
export const WIDGET_NAMES = ['PrayerWidget', 'NextPrayerWidget', 'PrayerListWidget', 'PrayerStripWidget', 'PrayerLogWidget'] as const;
export type WidgetName = (typeof WIDGET_NAMES)[number];
let loading: Promise<Snap[]> | null = null;
function loadWidgets() {
  const one = (p: Promise<{ default: unknown }>) => p.then((m) => m.default as unknown as Snap).catch((e: unknown) => {
    console.warn('[widget] yüklenemedi', e);
    return null;
  });
  loading ??= Promise.all([
    one(import('@/widgets/PrayerWidget')),
    one(import('@/widgets/NextPrayerWidget')),
    one(import('@/widgets/PrayerListWidget')),
    one(import('@/widgets/PrayerStripWidget')),
  ]).then((all) => all.filter((w): w is Snap => !!w));
  return loading;
}

let lastSig = '';
let lastProps: ReturnType<typeof buildWidgetProps> | null = null;

export function usePrayerWidgetSync({ loc, method, label, waiting }: WidgetSyncInput) {
  const { t, lang } = useI18n();
  const { prefs } = useTheme();
  const win = useWindowDimensions();
  const lg = lang as Lang;
  const place = widgetPlace(label, lg);
  const names = PRAYERS.map((p) => t(`pray.${p}` as const).split(' · ')[0]).join('|');

  useEffect(() => {
    if (waiting) return;
    // Yerin takvim günü: seçilen yer telefonun saat diliminden bir gün önde ya da geride olabilir
    const day = civilDay(new Date(), loc.tz);
    // Ekranın eni ve telefonun yazı boyu kalıcı bildirimin düzenini belirler (katlanan telefon açılınca değişir)
    const sig = [loc.lat.toFixed(3), loc.lng.toFixed(3), loc.tz ?? '', method, place, lg, names, prefs.palette, prefs.mode, prefs.widget, prefs.widgetClear, day, Math.round(screenWidth()), win.fontScale].join('~');
    if (sig === lastSig) return;
    // İlk çizimi bekletmemek için biraz sonra
    const id = setTimeout(() => {
      loadWidgets().then((ws) => {
        if (!ws.length || sig === lastSig) return;
        try {
          const [y, m, d] = day.split('-').map(Number);
          const props = buildWidgetProps({
            start: new Date(y, m - 1, d),
            dayStart: (x) => dayStart(x, loc.tz),
            timesFor: (x) => times(loc.lat, loc.lng, method, x),
            fmt: (x) => fmtTime(x, loc.tz),
            dayLabel: (x) => dateText(x, lg, { day: 'numeric', month: 'long', weekday: 'short' }),
            hijriLabel: (x) => hijriText(x, lg, false),
            place,
            names: names.split('|'),
            lang: lg,
            palette: prefs.palette,
            mode: prefs.mode,
            style: prefs.widget,
            clear: prefs.widgetClear,
          });
          for (const w of ws) w.updateSnapshot(props);
          // Vakit girince (ve gün dönünce) küçük uygulamalar ve kalıcı vakit bildirimi hemen yenilensin
          pinApi()?.scheduleWidgetTicks?.(widgetTicks(props, Date.now()));
          lastProps = props;
          lastSig = sig;
          ongoingLang = lg;
          loadNotifPrefs().then((n) => setOngoingPrayer(n.ongoing)).catch(() => undefined);
        } catch (e) {
          console.warn('[widget] güncellenemedi', e);
        }
      }).catch(() => undefined);
    }, 1200);
    return () => clearTimeout(id);
  }, [waiting, loc.lat, loc.lng, loc.tz, method, place, lg, names, prefs.palette, prefs.mode, prefs.widget, prefs.widgetClear, win.width, win.height, win.fontScale]);

  // Bildirim izni sonradan verilirse (karşılama, ana sayfadaki uyarı, telefonun ayarı) kalıcı kutu hemen konur; önceden
  // ancak uygulama yeniden açılınca geliyordu
  useEffect(() => {
    const sub = AppState.addEventListener('change', (s) => {
      if (s !== 'active') return;
      notifPermission(false).then(async (ok) => {
        if (!ok) ongoingWaits = true;
        else if (ongoingWaits) await setOngoingPrayer((await loadNotifPrefs()).ongoing);
      }).catch(() => undefined);
    });
    return () => sub.remove();
  }, []);
}

// ── Kalıcı vakit bildirimi (bildirim panelinde MATAF kutusu; src/widgets/PrayerNotification.tsx) ──
type Ongoing = { post(props: object, options: object): Promise<unknown>; cancelAll(): Promise<void> };
let ongoing: Promise<Ongoing | null> | null = null;
let ongoingLang: Lang = 'tr';
/** Kutu açık ama bildirim izni yok: izin gelince konacak */
let ongoingWaits = false;
/** Bildirim paneli bütün ekranı kullanır: bölünmüş ekranda uygulama penceresinin eni yanıltır */
const screenWidth = () => { const s = Dimensions.get('screen'); return Math.min(s.width, s.height); };
const ONGOING_CHANNEL = 'mataf-vakit';
function loadOngoing() {
  ongoing ??= import('@/widgets/PrayerNotification').then((m) => m.default as unknown as Ongoing).catch(() => null);
  return ongoing;
}
/** Açıksa son vakit verisiyle bildirimi koy (aynı kimlikle günceller), kapalıysa kaldır. İzin yoksa sessizce geçer. */
export async function setOngoingPrayer(enabled: boolean) {
  const f = await loadOngoing();
  if (!f) return;
  try {
    if (!enabled) { ongoingWaits = false; await f.cancelAll(); return; }
    if (!lastProps) return;
    ongoingWaits = !(await notifPermission(false));
    if (ongoingWaits) return;
    // Sessiz, rozetsiz kanal: kalıcı kutu ses çıkarmaz, titremez
    await Notifications.setNotificationChannelAsync(ONGOING_CHANNEL, {
      name: { tr: 'Vakit kutusu (kalıcı)', en: 'Prayer times (persistent)', ar: 'أوقات الصلاة (دائم)' }[ongoingLang],
      importance: Notifications.AndroidImportance.LOW, // eslint-disable-line import/namespace
      sound: null,
      enableVibrate: false,
      showBadge: false,
      lockscreenVisibility: Notifications.AndroidNotificationVisibility.PUBLIC, // eslint-disable-line import/namespace
    }).catch(() => undefined);
    const { fontScale } = Dimensions.get('window');
    const screen = screenWidth();
    await f.post({ ...lastProps, ...noticeCells(screen, fontScale), ...noticeHead(lastProps, screen, fontScale) }, { ...(await notifTint()), id: 'vakit', channelId: ONGOING_CHANNEL, ongoing: true, alertOnlyOnce: true, autoCancel: false, url: 'mataf://vakitler' });
  } catch (e) {
    console.warn('[bildirim] kalıcı vakit', e);
  }
}

/** Yenileme anlarını yeniden kur (ör. tam zamanlı alarm izni yeni verildiyse alarmlar artık tam vaktinde). */
export function refreshWidgetTicks() {
  if (lastProps) pinApi()?.scheduleWidgetTicks?.(widgetTicks(lastProps, Date.now()));
}

// ── Ana ekrana ekleme (başlatıcı onay penceresi açar; Android 8+) ──
type PinApi = {
  isPinWidgetSupported?: () => boolean;
  requestPinWidget?: (name: string) => boolean;
  installedWidgetCount?: (name: string) => number;
  scheduleWidgetTicks?: (times: number[]) => void;
};
function pinApi(): PinApi | null {
  try {
    return requireOptionalNativeModule<PinApi>('ExpoWidgets');
  } catch {
    return null;
  }
}
export function widgetPinSupported() {
  try {
    return !!pinApi()?.isPinWidgetSupported?.();
  } catch {
    return false;
  }
}
/** Ana ekranda kaç tane var (dört boyun toplamı) */
export function widgetCount() {
  try {
    const api = pinApi();
    return WIDGET_NAMES.reduce((n, w) => n + (api?.installedWidgetCount?.(w) ?? 0), 0);
  } catch {
    return 0;
  }
}
export function pinPrayerWidget(name: WidgetName = 'PrayerWidget') {
  try {
    return !!pinApi()?.requestPinWidget?.(name);
  } catch {
    return false;
  }
}
