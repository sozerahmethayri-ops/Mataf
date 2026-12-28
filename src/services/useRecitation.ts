// Âyet âyet dinleme: sûre (kuran/[sure]) ve mushaf ekranlarının ortak çaları. Ekran kapanınca da sürer (Android'de
// kilit ekranında ve bildirimde durdurma düğmesiyle), sıradaki âyet önceden iner ki araya boşluk girmesin (0.28.0).
import { setAudioModeAsync } from 'expo-audio';
import { useState } from 'react';

import { takeSound } from './oneSound';
import { nowPlaying, preloadSound, useSoundPlayer, type NowPlaying } from './soundPlayer';

/** `next`: sıradaki parçanın adresi */
type Recitation = NowPlaying & { uri: string; next?: string; rate?: number };

export function useRecitation() {
  const player = useSoundPlayer();
  const [paused, setPaused] = useState(false);
  /** Başlarken ve sürerken: çalan parça ve öteki sesler durur, başka uygulamanın müziği susar */
  const prepare = async () => {
    takeSound(player);
    player.pause();
    await setAudioModeAsync({ playsInSilentMode: true, shouldPlayInBackground: true, interruptionMode: 'doNotMixPersistent' }).catch(() => undefined);
  };
  return {
    /** Duraklatıldı mı? Bildirimden, kulaklıktan ya da telefon çalınca durunca da doğrudur */
    paused,
    prepare,
    listen: (onEnd: () => void, onError: () => void) => {
      const sub = player.addListener('playbackStatusUpdate', (s) => {
        if (s.error) onError();
        else if (s.didJustFinish) onEnd();
        else if (s.playbackState === 'ready') setPaused(!s.playing);
      });
      return () => sub.remove();
    },
    play: ({ uri, next, rate = 1, title, artist }: Recitation) => {
      setPaused(false);
      player.replace({ uri });
      player.setPlaybackRate(rate, 'high');
      player.play();
      nowPlaying(player, { title, artist });
      if (next) preloadSound(next);
    },
    toggle: async () => {
      setPaused(!paused);
      if (!paused) { player.pause(); return; }
      await prepare();
      player.play();
    },
    setRate: (rate: number) => player.setPlaybackRate(rate, 'high'),
    stop: () => {
      try { player.pause(); } catch { /* çalar kapanmış */ }
      nowPlaying(player, null);
    },
  };
}
