// Tek "Dinle" düğmesinin durumu. Okuma bitince, başka bir okuma başlayınca ya da ekrandan çıkınca kapanır (önceden
// ikinci dua başlayınca ilkinin düğmesi "Durdur"da kalıyor, ekrandan çıkılsa da okuma sürüyordu, 0.28.0).
import { useEffect, useRef, useState } from 'react';

import { playSequence, stopVoice, voiceRun, type SpeechItem } from './voice';

export function useSpeech() {
  const [playing, setPlaying] = useState(false);
  /** Cihaz sesi okuyamadı (telefonda Arapça ses yok, tarayıcı izin vermedi): ekran `VoiceNote` gösterir */
  const [failed, setFailed] = useState(false);
  const mine = useRef(0);
  const toggle = (items: SpeechItem[]) => {
    if (playing) {
      stopVoice();
      setPlaying(false);
      return;
    }
    setPlaying(true);
    setFailed(false);
    const done = playSequence(items);
    const run = voiceRun();
    mine.current = run;
    done.catch(() => false).then((ok) => {
      if (mine.current !== run) return;
      setPlaying(false);
      setFailed(!ok);
    });
  };
  useEffect(() => () => { if (mine.current && mine.current === voiceRun()) stopVoice(); }, []);
  return { playing, failed, toggle };
}
