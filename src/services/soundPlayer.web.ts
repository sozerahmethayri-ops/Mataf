// Web'in (iPhone) ses çaları: bütün uygulamada tek <audio> öğesi.
//
// Safari sesi yalnız dokunuşla başlatır ve izni öğeye verir. expo-audio her parçada yeni öğe açtığı için sûre dinlerken
// ilk âyetten sonra ses kesiliyor, konumla kendiliğinden konuşan sesli rehber (tavaf, sa'y, yol tarifi) hiç
// duyulmuyordu. Öğe uygulamadaki ilk dokunuşta kurulur, sonra yalnız adresi değişir; cihaz sesi de aynı dokunuşta boş
// bir cümleyle açılır. Modül bu yüzden kökte (`app/_layout.tsx`) yüklenir (0.28.0).
import { useEffect, useState } from 'react';

export type NowPlaying = { title: string; artist?: string };
type Status = { playbackState: string; playing: boolean; currentTime: number; didJustFinish: boolean; error: string | null };
type Listener = (s: Status) => void;

let el: HTMLAudioElement | null = null;
/** Öğeyi şu an kullanan çalar; olaylar ona gider */
let owner: WebPlayer | null = null;
/** Önceden inen parçalar (adres → blob adresi); en çok üç */
const ahead = new Map<string, string>();

function audio() {
  if (el) return el;
  const a = new Audio();
  a.onplaying = () => owner?.tell();
  a.ontimeupdate = () => owner?.tell();
  a.onpause = () => { if (!a.ended) owner?.tell(); };
  a.onended = () => owner?.tell({ playbackState: 'ended', playing: false, didJustFinish: true });
  a.onerror = () => { if (a.getAttribute('src')) owner?.tell({ playing: false, error: a.error?.message || `medya hatası ${a.error?.code ?? ''}` }); };
  el = a;
  return a;
}

class WebPlayer {
  private subs = new Set<Listener>();
  private uri = '';
  private rate = 1;

  addListener(_event: 'playbackStatusUpdate', f: Listener) {
    this.subs.add(f);
    return { remove: () => { this.subs.delete(f); } };
  }

  tell(x: Partial<Status> = {}) {
    const a = audio();
    const s: Status = {
      playbackState: a.readyState >= 3 ? 'ready' : 'buffering', playing: !a.paused && !a.ended,
      currentTime: a.currentTime, didJustFinish: false, error: null, ...x,
    };
    for (const f of [...this.subs]) f(s);
  }

  replace({ uri }: { uri: string }) {
    const prev = owner;
    owner = this;
    if (prev && prev !== this) prev.tell({ playbackState: 'ready', playing: false }); // öteki çaların düğmesi "duraklat"ta kalmasın
    this.uri = uri;
    audio().src = ahead.get(uri) ?? uri;
    this.applyRate();
  }

  play() {
    if (owner !== this) {
      if (!this.uri) return;
      this.replace({ uri: this.uri });
    }
    const a = audio();
    const src = a.src;
    a.play().catch((e: unknown) => {
      const name = e instanceof Error ? e.name : '';
      // AbortError: başlamadan duraklatıldı ya da araya başka parça girdi
      if (owner === this && a.src === src && name !== 'AbortError') this.tell({ playing: false, error: name || 'ses başlamadı' });
    });
  }

  pause() {
    if (owner === this) el?.pause();
  }

  setPlaybackRate(rate: number) {
    this.rate = rate;
    if (owner === this) this.applyRate();
  }

  release() {
    this.subs.clear();
    if (owner !== this || !el) return;
    owner = null;
    el.pause();
    el.removeAttribute('src');
    el.load();
    nowPlaying(this, null);
  }

  /** Adres değişince öğe hızı kendi varsayılanına döndürür: ikisi birden yazılır */
  private applyRate() {
    const a = audio();
    a.defaultPlaybackRate = this.rate;
    a.playbackRate = this.rate;
  }
}

export type SoundPlayer = WebPlayer;
export const createSoundPlayer = () => new WebPlayer();
export function useSoundPlayer() {
  const [p] = useState(() => new WebPlayer());
  useEffect(() => () => p.release(), [p]);
  return p;
}

/** Kilit ekranındaki ad (`null`: kaldırır) */
export function nowPlaying(_p: SoundPlayer, x: NowPlaying | null) {
  if (!('mediaSession' in navigator)) return;
  navigator.mediaSession.metadata = x ? new MediaMetadata({ title: x.title, artist: x.artist ?? '', album: 'MATAF' }) : null;
}

export async function preloadSound(uri: string) {
  if (ahead.has(uri)) return;
  try {
    const r = await fetch(uri);
    if (!r.ok) return;
    ahead.set(uri, URL.createObjectURL(await r.blob()));
    if (ahead.size <= 3) return;
    const old = [...ahead].find(([, blob]) => blob !== el?.src);
    if (old) { ahead.delete(old[0]); URL.revokeObjectURL(old[1]); }
  } catch { /* ağ yok ya da sunucu izin vermiyor: sırası gelince doğrudan ağdan çalınır */ }
}

document.addEventListener('click', () => {
  const a = audio();
  if (a.paused) a.load();
  try { window.speechSynthesis.speak(new SpeechSynthesisUtterance('')); } catch { /* tarayıcıda cihaz sesi yok */ }
}, { capture: true, once: true });
