// Ses çalar: telefonda expo-audio, web'de (iPhone) tek <audio> öğesi (soundPlayer.web.ts).
import { clearPreloadedSource, createAudioPlayer, preload, useAudioPlayer, type AudioPlayer } from 'expo-audio';

/** Kilit ekranında ve bildirimde görünen ad */
export type NowPlaying = { title: string; artist?: string };
export type SoundPlayer = Pick<AudioPlayer, 'play' | 'pause' | 'replace' | 'setPlaybackRate' | 'addListener'>;

/** Ekrandan bağımsız çalar (sesli rehber) */
export const createSoundPlayer = (): SoundPlayer => createAudioPlayer(null);
/** Ekranın çaları, ekrandan çıkınca kapanır. Ses odağı parçalar arasında bırakılmaz: başka uygulamanın müziği araya girmesin */
export const useSoundPlayer = (): SoundPlayer => useAudioPlayer(null, { keepAudioSessionActive: true });

const shown = new WeakSet<SoundPlayer>();
/**
 * Sesi kilit ekranında ve bildirimde gösterir (`null`: kaldırır). Android'de ekran kapalıyken çalmanın koşuludur: sistem
 * görünmeyen sesi arka planda sayar, birkaç dakikada durdurur ve sıradaki parçaya izin vermez.
 */
export function nowPlaying(p: SoundPlayer, x: NowPlaying | null) {
  const player = p as AudioPlayer;
  try {
    if (!x) {
      if (shown.delete(p)) player.clearLockScreenControls();
    } else if (shown.has(p)) {
      player.updateLockScreenMetadata({ ...x, albumTitle: 'MATAF' });
    } else {
      shown.add(p);
      player.setActiveForLockScreen(true, { ...x, albumTitle: 'MATAF' });
    }
  } catch { /* Expo Go: medya hizmeti yok, ses yine çalar */ }
}

const ahead: string[] = [];
/** Sıradaki parçayı belleğe indirir ki araya boşluk girmesin; en çok üç parça tutulur */
export async function preloadSound(uri: string) {
  if (!uri.startsWith('http') || ahead.includes(uri)) return;
  ahead.push(uri);
  if (ahead.length > 3) clearPreloadedSource({ uri: ahead.shift()! }).catch(() => undefined);
  try {
    await preload({ uri });
  } catch {
    const i = ahead.indexOf(uri); // ağ koptu: çalma sırası gelince doğrudan ağdan denenir
    if (i >= 0) ahead.splice(i, 1);
  }
}
