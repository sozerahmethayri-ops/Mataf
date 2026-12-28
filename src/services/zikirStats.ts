// Zikir istatistikleri: defter kayıtlarından gün, hafta, ay toplamları, seri ve zikir başına toplam. Saf fonksiyonlar.
export type ZikirLogItem = { at: number; name: string; count: number };

const dayStart = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
const DAY = 86400000;

export function zikirStats(items: ZikirLogItem[], now: Date) {
  const today0 = dayStart(now);
  const byDay = new Map<number, number>();
  for (const i of items) {
    const k = dayStart(new Date(i.at));
    byDay.set(k, (byDay.get(k) ?? 0) + i.count);
  }
  // Son 7 gün (eskiden yeniye); yaz saati geçişlerinde kaymasın diye takvim günüyle
  const week = Array.from({ length: 7 }, (_, j) => {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() - (6 - j));
    return { date: d, value: byDay.get(d.getTime()) ?? 0 };
  });
  const month0 = new Date(now.getFullYear(), now.getMonth(), 1).getTime();
  let month = 0;
  let all = 0;
  const perName = new Map<string, number>();
  for (const i of items) {
    all += i.count;
    if (i.at >= month0) month += i.count;
    perName.set(i.name, (perName.get(i.name) ?? 0) + i.count);
  }
  // Seri: bugün (ya da henüz kayıt yoksa dün) geriye doğru kesintisiz kayıtlı gün sayısı
  let streak = 0;
  let d = byDay.has(today0) ? today0 : today0 - DAY;
  for (;;) {
    const dd = new Date(d);
    const key = new Date(dd.getFullYear(), dd.getMonth(), dd.getDate()).getTime();
    if (!byDay.has(key)) break;
    streak += 1;
    const prev = new Date(dd.getFullYear(), dd.getMonth(), dd.getDate() - 1);
    d = prev.getTime();
  }
  const top = [...perName.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([name, count]) => ({ name, count }));
  return { today: byDay.get(today0) ?? 0, week, weekTotal: week.reduce((s, x) => s + x.value, 0), month, all, streak, top };
}

// ── Sayaç ve defter ──
/**
 * Sayaçların durumu. `counts`: ekrandaki sayılar; `logged`: bunların deftere yazılmış kısmı; `at`: son dokunuş.
 * Gün değişince sayaçta kalan o günün tarihiyle deftere geçer, sayaç kaldığı yerden sürer (uzun zikirler için). Önceden
 * dünden kalan sayı bugünün zikri sayılıyor, "Deftere kaydet" unutulursa istatistiğe hiç girmiyordu (0.28.0).
 */
export type ZikirCounter = { counts: Record<string, number>; logged?: Record<string, number>; at?: number };
export type ZikirEntry = ZikirLogItem & { id: string; zid: string; note: string };

/** Deftere henüz yazılmamış sayılar: [zikir, sayı] */
export const pendingZikir = (s: ZikirCounter): [string, number][] =>
  Object.entries(s.counts).map(([zid, n]): [string, number] => [zid, Math.max(0, (typeof n === 'number' ? n : 0) - (s.logged?.[zid] ?? 0))]).filter(([, n]) => n > 0);

/** Sayaçtakiler bugünün mü? (Tarihsiz eski kayıt bugünün sayılır.) */
const isToday = (s: ZikirCounter, now: Date) => !s.at || dayStart(new Date(s.at)) === dayStart(now);

/** Defter kayıtları ve bugün sayaçta bekleyenler: istatistikler "Kaydet"e basılmasa da güncel görünsün */
export const withPending = (items: ZikirLogItem[], s: ZikirCounter, now: Date, name: (zid: string) => string): ZikirLogItem[] =>
  isToday(s, now) ? [...pendingZikir(s).map(([zid, count]) => ({ at: now.getTime(), name: name(zid), count })), ...items] : items;

/** Bugünkü zikir: deftere kaydedilenler ve bugün sayılıp sayaçta bekleyenler */
export function zikirToday(items: ZikirLogItem[], s: ZikirCounter, now: Date) {
  const t0 = dayStart(now);
  const saved = items.filter((i) => dayStart(new Date(i.at)) === t0).reduce((a, i) => a + i.count, 0);
  return saved + (isToday(s, now) ? pendingZikir(s).reduce((a, [, n]) => a + n, 0) : 0);
}

/** Gün değiştiyse önceki günden kalanların defter kayıtları ve yeni sayaç durumu; yazılacak bir şey yoksa null. `drop`: sayacı da sıfırlanan (yarım tesbihat ertesi güne taşınmaz) */
export function settleZikir(s: ZikirCounter, now: Date, name: (zid: string) => string, drop: string): { items: ZikirEntry[]; state: Required<ZikirCounter> } | null {
  const rows = pendingZikir(s);
  if (isToday(s, now) || !s.at || !rows.length) return null;
  const at = s.at;
  const counts = { ...s.counts, [drop]: 0 };
  return { items: rows.map(([zid, count]) => ({ id: `${at}-${zid}`, at, zid, name: name(zid), count, note: '' })), state: { counts, logged: { ...counts }, at } };
}
