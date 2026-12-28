// Kur'an dinleme sırası (React'sız): âyet → seçiliyse meali → tekrar bitmediyse aynı âyet → sonraki âyet.
export type RecitePhase = 'ar' | 'meal';
export type ReciteMode = 'ar' | 'meal' | 'ar+meal';
/** idx: âyetin sûredeki sırası (0'dan); count: bu âyet kaç kez bitti */
export type ReciteTrack = { idx: number; phase: RecitePhase; count: number };

/** Âyetin ilk parçası */
export const trackAt = (idx: number, mode: ReciteMode): ReciteTrack => ({ idx, phase: mode === 'meal' ? 'meal' : 'ar', count: 0 });

/** `repeat`: her âyet kaç kez okunur (ezber), 0 = durdurulana dek. Sûre bitince `null`. */
export function nextTrack(at: ReciteTrack, o: { mode: ReciteMode; repeat: number; total: number }): ReciteTrack | null {
  if (o.mode === 'ar+meal' && at.phase === 'ar') return { ...at, phase: 'meal' };
  const count = at.count + 1;
  if (o.repeat === 0 || count < o.repeat) return { ...trackAt(at.idx, o.mode), count };
  return at.idx + 1 < o.total ? trackAt(at.idx + 1, o.mode) : null;
}
