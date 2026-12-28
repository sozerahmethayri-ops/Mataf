// Çevrimdışı paketin indirme işi. Ekrandan bağımsız sürer: önceden paket ekranından çıkınca iptal oluyor, hata olunca
// çubuk takılı kalıyordu (0.28.0). Aynı anda tek iş; istenen parçalar sırayla iner, inerken ekran kararmaz.
import { activateKeepAwakeAsync, deactivateKeepAwake } from 'expo-keep-awake';
import { useSyncExternalStore } from 'react';

import { logError } from './errorLog';
import { deleteOffline, downloadDuaAudio, downloadMaps, downloadQuran, getIndex, type Cancel, type OfflineIndex, type Progress } from './offline';
import type { Area } from './offlineMath';

export type Part = 'quran' | 'audio' | 'maps';
export type OfflineWant = { editions: string[]; areas: Area['id'][] };
type State = {
  index: OfflineIndex;
  /** İnen parça; yoksa iş yok */
  part: Part | null;
  /** Sırada bekleyenler */
  left: Part[];
  /** İnen parçanın yüzdesi */
  pct: number;
  /** Son işte inemeyen parça */
  failed: Part | null;
};

/** Dua sesleri bu kâriden (dualar ekranındaki "Dinle" ile aynı) */
const RECITER = 'ar.alafasy';
const TAG = 'offline';
let state: State | null = null;
let cancel: Cancel = { cancelled: false };
const listeners = new Set<() => void>();
const now = () => (state ??= { index: getIndex(), part: null, left: [], pct: 0, failed: null });
const emit = (patch: Partial<State>) => {
  state = { ...now(), ...patch };
  for (const fn of listeners) fn();
};

/** Seçilen bölgelerin hepsi indirilmişse sonraki indirme günceller, değilse yalnız eksikler iner. */
const since = (part: 'audio' | 'maps', want: OfflineWant) => {
  const done = getIndex()[part];
  if (!done) return 0;
  return part === 'maps' && !want.areas.every((a) => getIndex().maps?.areas.includes(a)) ? 0 : done.at;
};

/** Parçaları sırayla indirir. İnternet kesilirse durur; yeniden başlatınca kaldığı yerden sürer. */
export async function startOffline(parts: Part[], want: OfflineWant) {
  if (now().part) return;
  const mine: Cancel = (cancel = { cancelled: false });
  activateKeepAwakeAsync(TAG).catch(() => undefined);
  try {
    for (let i = 0; i < parts.length && !mine.cancelled; i++) {
      const part = parts[i];
      emit({ part, left: parts.slice(i + 1), pct: 0, failed: null });
      const progress: Progress = (done, total) => {
        const pct = Math.floor((done / Math.max(1, total)) * 100);
        if (!mine.cancelled && pct !== now().pct) emit({ pct });
      };
      try {
        if (part === 'quran') await downloadQuran(want.editions, progress, mine);
        else if (part === 'audio') await downloadDuaAudio(RECITER, since(part, want), progress, mine);
        else await downloadMaps(want.areas, since(part, want), progress, mine);
        emit({ index: getIndex() });
      } catch (e) {
        mine.cancelled = true; // arkada süren indirmeler de dursun
        logError(e, `paket-${part}`).catch(() => undefined);
        emit({ failed: part });
      }
    }
  } finally {
    // Durdurulup yenisi başlatıldıysa ekran yeni işindir
    if (cancel === mine) {
      emit({ part: null, left: [], index: getIndex() });
      deactivateKeepAwake(TAG).catch(() => undefined);
    }
  }
}

/** Durdurur; inenler kalır */
export function stopOffline() {
  cancel.cancelled = true;
  emit({ part: null, left: [] });
}

export async function removeOffline(part: Part) {
  await deleteOffline(part).catch((e: unknown) => logError(e, `paket-sil-${part}`));
  emit({ index: getIndex() });
}

const subscribe = (fn: () => void) => {
  listeners.add(fn);
  return () => { listeners.delete(fn); };
};
export const useOfflineJob = () => useSyncExternalStore(subscribe, now, now);
