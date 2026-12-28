// Uygulamada aynı anda tek ses: yeni ses başlarken çalan durur. Kur'an dinlerken bir duanın "Dinle"sine basınca ya da
// ezan okununca ikisi üst üste geliyordu (0.28.0).
type Source = { pause: () => void };

let current: Source | null = null;

/** Sesi başlatmadan hemen önce çağrılır */
export function takeSound(s: Source) {
  const prev = current;
  current = s;
  if (!prev || prev === s) return;
  try { prev.pause(); } catch { /* çalar ekranıyla birlikte kapanmış */ }
}
