// Android: tavaf ve sa'y sayacı ekran kapalıyken, telefon cepteyken de sayar. Konum türünde bir ön plan hizmeti çalışır;
// o sürerken ölçümler arka planda da gelir ve sesli rehber konuşur. Hizmet uygulama öndeyken başladığı için arka plan
// konum izni gerekmez. Bildirimi kilit ekranında kaçıncı şavtta olduğunuzu gösterir.
// expo-location/next SDK 58'de deneme sürümündedir: expo-location yükseltilince bu dosyaya bak. Eski yol
// (startLocationUpdatesAsync) ölçümleri iş kuyruğundan geçirir; ekran kapanınca seyrekleşir.
import type { LocationObject } from 'expo-location';
import { Location, LocationProfile } from 'expo-location/next';
import { AppState } from 'react-native';

import { C } from '@/constants/theme';
import { steadyOver, type SteadyClock, type SteadyNote } from './steady.types';

export * from './steady.types';

export const CAN_STEADY: boolean = true;
/** Sayım arka planda bitince sesli rehberin son sözleri için kalan süre: hizmet kapanınca Android uygulamayı dondurur */
const LAST_WORDS_MS = 120e3;

/** Sayan ekranlar (tavaf açıkken sa'y da açılabilir); bildirimin yazısı sonuncusunundur */
const counting: object[] = [];
/** Sayımı arka planda az önce biten ekran: bildirim kapanana dek "6/7" demesin, son yazısını o verir */
let ended: object | null = null;
let running = false;
let clock: SteadyClock = { since: 0, awaySince: 0, endBy: 0 };
// Başlat ve durdur sırayla işler: kapanmakta olan hizmet yeniden başlatılamaz
let queue: Promise<unknown> = Promise.resolve();
function inTurn<T>(job: () => Promise<T>): Promise<T> {
  const p = queue.then(job, job);
  queue = p.catch(() => undefined);
  return p;
}
const post = (n: SteadyNote) => Location.ensureBackgroundSessionStarted({
  notificationTitle: n.title, notificationBody: n.body, notificationColor: parseInt(C.accent.slice(1), 16), stopOnTaskRemoved: true,
});
function end() {
  clock.endBy = 0;
  ended = null;
  inTurn(async () => { running = false; await Location.stopBackgroundSession(); }).catch(() => undefined);
}
// Arka planda biten sayımın hizmeti uygulamaya dönünce beklemeden kapanır
AppState.addEventListener('change', (st) => { if (st === 'active' && clock.endBy) end(); });

/** Hizmeti başlatır; çalışıyorsa bildirimin yazısını yeniler. Başlayamazsa `false`: sayım ekran açıkken sürer. */
export function startSteady(me: object, note: SteadyNote): Promise<boolean> {
  if (!counting.includes(me)) counting.push(me);
  clock.endBy = 0;
  ended = null;
  return inTurn(async () => {
    for (let i = 0; counting.includes(me); i++) {
      try {
        await post(note);
        if (!running) clock = { since: Date.now(), awaySince: 0, endBy: 0 };
        running = true;
        return true;
      } catch (e) {
        // Az önce durdurulan hizmet (tavaftan sa'ye geçiş) yarım saniyede kapanır
        if (i >= 3 || AppState.currentState !== 'active') {
          console.warn('[sayaç] konum hizmeti başlamadı', e);
          return false;
        }
        await new Promise((r) => setTimeout(r, 500));
      }
    }
    return false;
  });
}

/** Bildirimin yazısını yeniler (şavt sayısı, bitince "tamamlandı") */
export function noteSteady(me: object, note: SteadyNote) {
  if (running && (counting.length ? counting[counting.length - 1] : ended) === me) inTurn(() => post(note)).catch(() => undefined);
}

/** Sayım bitti ya da ekrandan çıkıldı. Uygulama görünmüyorsa sesli rehber sözünü bitirsin diye hemen kapanmaz. */
export function stopSteady(me: object) {
  const i = counting.indexOf(me);
  if (i < 0) return;
  counting.splice(i, 1);
  if (counting.length) return;
  if (running && AppState.currentState !== 'active') {
    clock.endBy = Date.now() + LAST_WORDS_MS;
    ended = me;
  } else end();
}

/** Her konum ölçümünde. `here`: kullanıcı hâlâ sayaç yerinde. Arka planda gereksiz kalan hizmeti kapatır. */
export function steadyTick(here: boolean) {
  if (!running) return;
  const now = Date.now();
  clock.awaySince = here ? 0 : clock.awaySince || now;
  if (AppState.currentState !== 'active' && steadyOver(clock, now)) end();
}

/** Uygulama açılırken: önceki açılış sayım sürerken kapandıysa hizmet ortada kalmasın (modül onu kendiliğinden başlatır) */
export function clearSteady() {
  if (!counting.length) end();
}

/** Canlı konum (saniyede bir). Uygulama arka plandayken yalnız hizmet çalışıyorsa ölçüm gelir. */
export function watchSteady(got: (l: LocationObject) => void): { remove: () => void } {
  const h = Location.watchPosition({
    profile: LocationProfile.AUTOMOTIVE_NAVIGATION, // en sık ve en kesin ölçüm; Android'de başka anlamı yok
    onPosition: (p) => got({
      coords: { ...p.coordinates, accuracy: p.horizontalAccuracy, altitude: null, altitudeAccuracy: null, heading: null, speed: null },
      timestamp: p.timestamp,
    }),
    onError: (e) => console.warn('[sayaç] konum', e.code, e.message),
  });
  return { remove: () => h.dispose() };
}
