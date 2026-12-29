// Sesli okuma: Kur'an ayetleri kâri kaydından (alquran.cloud / cdn.islamic.network) çalınır;
// ayet olmayan dua ve yönlendirmeler cihazın metin okuma sesiyle okunur.
// Cihaz sesi bir hafız tilaveti değildir; arayüz bunu belirtir.
import { setAudioModeAsync } from 'expo-audio';
import * as Speech from 'expo-speech';
import { Platform } from 'react-native';

import type { Lang } from '@/i18n/strings';
import { makeGuide } from './guideVoice';
import { localAyahAudio } from './offline';
import { takeSound } from './oneSound';
import { ayahAudioUrl, globalAyah } from './quranIndex';
import { createSoundPlayer, type SoundPlayer } from './soundPlayer';

const LOCALE: Record<Lang, string> = { tr: 'tr-TR', en: 'en-US', ar: 'ar-SA' };
export type SpeechItem =
  | { kind: 'speak'; text: string; lang: Lang; rate?: number }
  | { kind: 'url'; uri: string; fallback?: { text: string; lang: Lang } };

let player: SoundPlayer | null = null;
let token = 0;
/** Şimdiki okumanın numarası: playSequence her çağrıda, stopVoice her durdurmada yeni numara verir */
export const voiceRun = () => token;
const START_MS = 9000; // kayıt bu sürede başlamazsa cihaz sesi okur
const STALL_MS = 12000; // başladıktan sonra bağlantı koparsa bu kadar beklenir
const SPEAK_MS = 10000; // cihaz sesi bu sürede başlamazsa sıradakine geçilir

async function ensurePlayer() {
  // Kur'an dinlemenin kipi başkadır: her okumada yeniden verilir
  await setAudioModeAsync({ playsInSilentMode: true, interruptionMode: 'duckOthers', shouldPlayInBackground: true }).catch(() => undefined);
  if (!player) player = createSoundPlayer();
  return player;
}

// Bekleme sınırları saniyede bir denetlenir. Android ekran kapalıyken JS zamanlayıcılarını durdurur; tavaf ve sa'y sayacı
// o sırada her konum ölçümünde `voiceTick` çağırır, yoksa başlamayan bir kayıt sırayı ekran açılana dek kilitlerdi.
const waits = new Set<() => void>();
function everySecond(check: () => void) {
  waits.add(check);
  const id = setInterval(check, 1000);
  return () => { waits.delete(check); clearInterval(id); };
}
export const voiceTick = () => { for (const check of [...waits]) check(); };

let arabicFound = false;
/**
 * Dilin cihazdaki kodu. Arapça ses yoksa `null`: sistem duayı kendi diliyle okumaya kalkar, o zaman hiç okutulmaz.
 * Android'de yalnız dil: expo-speech bölgeli kodu ("ar-SA") tanımayıp telefonun diline geçiyor, Arapça duayı Türkçe ses
 * okuyordu (0.28.0). Tarayıcıda sesin kendi kodu: iPhone'un Arapça sesi sürüme göre "ar-SA" ya da "ar-001".
 */
async function voiceCode(lang: Lang): Promise<string | null> {
  if (Platform.OS === 'web') {
    if (!('speechSynthesis' in window)) return null; // bazı uygulama içi tarayıcılarda okuma sesi yok
    const codes = window.speechSynthesis.getVoices().map((v) => v.lang.replace('_', '-'));
    if (!codes.length || codes.includes(LOCALE[lang])) return LOCALE[lang];
    return codes.find((x) => x.startsWith(lang)) ?? (lang === 'ar' ? null : LOCALE[lang]);
  }
  if (Platform.OS !== 'android') return LOCALE[lang];
  if (lang === 'ar' && !arabicFound) {
    const voices = await Speech.getAvailableVoicesAsync().catch(() => []);
    arabicFound = voices.some((v) => v.language.startsWith('ar'));
    if (voices.length && !arabicFound) return null;
  }
  return lang;
}

/** Cihaz sesiyle okur. Okuyamazsa `false`; araya başka okuma girdiyse ya da durdurulduysa `true` */
async function speak(my: number, text: string, lang: Lang, rate = lang === 'ar' ? 0.8 : 0.95): Promise<boolean> {
  const language = await voiceCode(lang);
  if (my !== token) return true;
  if (!language) return false;
  return new Promise((res) => {
    const end = (good: boolean) => { off(); res(good || my !== token); };
    // Hiç başlamayan ses sırayı kilitlemesin (tarayıcı izin vermedi, ses motoru kapandı)
    const until = Date.now() + SPEAK_MS;
    const off = everySecond(() => {
      if (Date.now() < until) return;
      if (my === token) Speech.stop().catch(() => undefined);
      end(false);
    });
    Speech.speak(text, { language, rate, onStart: off, onDone: () => end(true), onStopped: () => end(true), onError: () => end(false) });
  });
}

/** Kâri kaydını çalar. İnternet yoksa ya da ses yarıda kalırsa `false`: sıra takılmaz, cihaz sesine ya da sonrakine geçilir */
async function playUrl(my: number, uri: string): Promise<boolean> {
  const p = await ensurePlayer();
  const ok = await new Promise<boolean>((res) => {
    let at = -1; // son görülen konum (sn)
    let moved = Date.now();
    const end = (good: boolean) => { off(); sub.remove(); res(good); };
    const off = everySecond(() => {
      if (my !== token) end(true);
      else if (Date.now() - moved > (at > 0 ? STALL_MS : START_MS)) end(false);
    });
    const sub = p.addListener('playbackStatusUpdate', (s) => {
      if (my !== token) { end(true); return; }
      if (s.error) { end(false); return; }
      if (s.currentTime !== at) { at = s.currentTime; if (at > 0) moved = Date.now(); }
      if (s.didJustFinish) end(true);
    });
    try { p.replace({ uri }); p.play(); } catch { end(false); }
  });
  if (!ok) { try { p.pause(); } catch { /* yok say */ } }
  return ok;
}

const SELF = { pause: () => { stopVoice(); } };

/** Kuyruğu sırayla okur; yeni çağrı öncekini durdurur. Cihaz sesi bir parçayı okuyamadıysa `false` döner. */
export async function playSequence(items: SpeechItem[]): Promise<boolean> {
  const my = ++token;
  takeSound(SELF);
  await stopVoice(false);
  let good = true;
  for (const it of items) {
    if (my !== token) return true;
    if (it.kind === 'speak') good = (await speak(my, it.text, it.lang, it.rate)) && good;
    else if (!(await playUrl(my, it.uri)) && it.fallback && my === token) good = (await speak(my, it.fallback.text, it.fallback.lang)) && good;
  }
  return good;
}

export async function stopVoice(bump = true) {
  if (bump) token++;
  try { await Speech.stop(); } catch { /* yok say */ }
  try { player?.pause(); } catch { /* yok say */ }
}

/** Tavaf ve sa'y rehberi: şavt duyurusu (`sayFirst`) ve yer yönlendirmesi (`sayNext`) */
export const { sayFirst, sayNext } = makeGuide<SpeechItem>(playSequence, voiceRun);

/** Dua/ayet için okuma kuyruğu: ayetse kâri kaydı (bağlantı yoksa cihaz sesi), değilse Arapça cihaz sesi. */
export function duaSpeech(d: { ar: string; quran?: [number, number, number?] }, reciter = 'ar.alafasy'): SpeechItem[] {
  if (d.quran) {
    const [s, a, to = a] = d.quran;
    const parts = d.ar.split(' ۝ ');
    return Array.from({ length: to - a + 1 }, (_, i) => ({
      kind: 'url' as const,
      uri: localAyahAudio(globalAyah(s, a + i), reciter) ?? ayahAudioUrl(globalAyah(s, a + i), reciter),
      fallback: { text: parts[i] ?? d.ar, lang: 'ar' as const },
    }));
  }
  return [{ kind: 'speak', text: d.ar, lang: 'ar' }];
}
