// Ezan bildirimlerinin uygulama içi tarafı:
//  • açılışta ve uygulama öne gelince bildirim planını yeniler,
//  • vakit bildirimi uygulama açıkken gelirse kullanıcının seçtiği ezanı çalar (kapalıyken Android'de bildirimin sesidir:
//    services/ownAdhan; olamadığı yerde bildirime dokununca çalar),
//  • çalarken üstte "Durdur" çubuğu gösterir.
import { createAudioPlayer, setAudioModeAsync, type AudioPlayer } from 'expo-audio';
import * as Notifications from 'expo-notifications';
import { router } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { AppState, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { InkPressable, InkView } from './ink';
import { C, hs, shadow } from '@/constants/theme';
import { useI18n } from '@/i18n';
import { initNotifications, loadNotifPrefs, notificationsSupported, refreshSchedule } from '@/services/adhanNotify';
import { useCoarseLocation } from '@/services/location';
import { useMethod } from '@/services/method';
import { takeSound } from '@/services/oneSound';
import { useSavedPlace } from '@/services/prayerPlace';
import { PRAYED_ACTION, prayedFromResponse, prayedInBackground } from '@/services/prayedTask';
import { markPrayed } from '@/services/usePrayerLog';

initNotifications();

let player: AudioPlayer | null = null;
const listeners = new Set<(on: boolean) => void>();
const emit = (on: boolean) => listeners.forEach((f) => f(on));

export function stopAdhan() {
  try { player?.pause(); player?.remove(); } catch { /* zaten kapalı */ }
  player = null;
  emit(false);
}

export async function playAdhan(uri: string) {
  stopAdhan();
  takeSound({ pause: stopAdhan });
  try {
    await setAudioModeAsync({ playsInSilentMode: true, interruptionMode: 'duckOthers', shouldPlayInBackground: true });
    const p = createAudioPlayer({ uri });
    player = p;
    const sub = p.addListener('playbackStatusUpdate', (s) => {
      if (s.didJustFinish) { sub.remove(); if (player === p) stopAdhan(); }
    });
    p.play();
    emit(true);
    return true;
  } catch {
    stopAdhan();
    return false;
  }
}

/** `full`: bildirimin sesi ezanın kendisi */
type AdhanData = { kind?: string; type?: string; test?: boolean; full?: boolean; url?: string; prayer?: string; day?: string };

export function AdhanHost() {
  const { lang } = useI18n();
  const [on, setOn] = useState(false);
  const lastRefresh = useRef(0);

  useEffect(() => {
    listeners.add(setOn);
    return () => { listeners.delete(setOn); };
  }, []);

  // Planı yenile: açılışta, dil, yöntem ya da yer değişince (yolculuktan sonra yeni şehrin vakitleri) ve uygulama öne
  // geldiğinde (en sık 20 dakikada bir). Konum burada istenmez, yalnız okunmuşsa kullanılır.
  const { fix } = useCoarseLocation(false);
  const method = useMethod();
  const { place, city } = useSavedPlace();
  const at = [fix && `${fix.lat.toFixed(2)},${fix.lng.toFixed(2)}`, place, city && `${city.lat},${city.lng}`].join('|');
  useEffect(() => {
    if (!notificationsSupported) return;
    const run = () => {
      lastRefresh.current = Date.now();
      refreshSchedule(lang);
    };
    const first = setTimeout(run, 1500);
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active' && Date.now() - lastRefresh.current > 20 * 60e3) run(); });
    return () => { clearTimeout(first); sub.remove(); };
  }, [lang, at, method]);

  useEffect(() => {
    if (!notificationsSupported) return;
    const maybePlay = async (d: AdhanData) => {
      if (d.kind !== 'adhan' || d.type !== 'at') return;
      const p = await loadNotifPrefs();
      if (p.playAdhan && p.adhanUri) playAdhan(p.adhanUri);
    };
    const recv = Notifications.addNotificationReceivedListener((n) => {
      maybePlay(n.request.content.data as AdhanData);
    });
    // "Kıldım" düğmesi: vakti Namaz takibine işle, bildirimi kaldır (aynı yanıt iki kez işlenmez). Android'de düğme
    // uygulama önde değilken arka plan görevinde işlenir (prayedTask); burası uygulama açıkken ve görev kurulamadığında
    // çalışır. Düğme uygulamayı açtıysa (görev yok) takip ekranı açılır; açmadan işlendiyse ekran değişmez.
    const handled = new Set<string>();
    const onPrayed = (r: Notifications.NotificationResponse, delay = 0) => {
      const hit = prayedFromResponse(r);
      const key = hit ? `${hit.id}:${r.notification.date}` : '';
      if (!hit || handled.has(key)) return;
      handled.add(key);
      Notifications.dismissNotificationAsync(hit.id).catch(() => undefined);
      if (!hit.day || !hit.prayer) return; // deneme bildirimi: işlenecek vakit yok
      markPrayed(hit.day, hit.prayer)
        .then((changed) => {
          if (changed && !prayedInBackground()) setTimeout(() => router.push('/namaz-takibi'), delay);
        })
        .catch(() => undefined);
    };
    // Uygulama düğmeyle açıldıysa (soğuk başlangıç) yanıt dinleyiciden önce gelmiş olabilir
    const last = Notifications.getLastNotificationResponse();
    if (last?.actionIdentifier === PRAYED_ACTION) {
      onPrayed(last, 600);
      Notifications.clearLastNotificationResponse();
    }
    const resp = Notifications.addNotificationResponseReceivedListener((r) => {
      if (r.actionIdentifier === PRAYED_ACTION) { onPrayed(r); return; }
      const d = r.notification.request.content.data as AdhanData & { url?: string };
      // Mübarek gün / hac hatırlatması: ilgili ekrana git
      if ((d.kind as string) === 'reminder') { if (d.url) router.push(d.url as never); return; }
      if (d.kind !== 'adhan') return;
      // Vakit girdikten 15 dk sonra dokunulursa ezanı yeniden başlatma. Ezan bildirimin kendi sesiyse dokunmak onu keser.
      if (!d.full && Date.now() - r.notification.date < 15 * 60 * 1000) maybePlay(d);
      if (!d.test) router.push('/vakitler');
    });
    return () => { recv.remove(); resp.remove(); };
  }, []);

  return on ? <AdhanBar /> : null;
}

/** Ezan okunurken üstte duran çubuk; her seferinde yeniden kurulur ki renkler o andaki temadan okunsun */
function AdhanBar() {
  const { lang } = useI18n();
  const insets = useSafeAreaInsets();
  const label = { tr: 'Ezan okunuyor', en: 'Adhan is playing', ar: 'يُرفع الأذان' }[lang];
  const stop = { tr: 'Durdur', en: 'Stop', ar: 'إيقاف' }[lang];
  return (
    <View pointerEvents="box-none" style={{ position: 'absolute', left: 0, right: 0, top: insets.top + 8, alignItems: 'center' }}>
      <InkView style={[{ flexDirection: 'row', alignItems: 'center', gap: 12, backgroundColor: C.ink, borderRadius: 999, paddingStart: 16, paddingEnd: 6, paddingVertical: 6 }, shadow]}>
        <Text style={{ ...hs(15), color: C.onInk }}>{label}</Text>
        <InkPressable onPress={stopAdhan} accessibilityRole="button" accessibilityLabel={stop}
          style={{ backgroundColor: C.onInk, borderRadius: 999, minHeight: 44, justifyContent: 'center', paddingHorizontal: 18 }}>
          <Text style={{ ...hs(15), color: C.ink }}>{stop}</Text>
        </InkPressable>
      </InkView>
    </View>
  );
}
