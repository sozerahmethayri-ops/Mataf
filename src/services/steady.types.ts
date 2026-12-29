// Tavaf ve sa'y sayacının ekran kapalıyken de saymasının ortak parçaları (React'sız, testli).

/** Sayım sürerken kilit ekranında ve bildirimlerde görünen yazı */
export type SteadyNote = { title: string; body: string };

/** since: hizmetin başlangıcı; awaySince: sayaç yerinden uzaklaşılan an; endBy: sayım bitti, en geç bu anda kapanacak (0: yok) */
export type SteadyClock = { since: number; awaySince: number; endBy: number };
const AWAY_MS = 15 * 60e3;
const MAX_MS = 4 * 3600e3;

/**
 * Hizmet arka planda kendiliğinden kapansın mı? GPS cepte boşuna çalışıp pil bitirmesin: sayım bitip okuma için verilen
 * süre dolunca, 15 dakika sayaç yerinden uzak kalınınca (otele dönülmüş) ya da 4 saat geçince.
 */
export const steadyOver = (c: SteadyClock, now: number) =>
  (c.endBy > 0 && now >= c.endBy) || (c.awaySince > 0 && now - c.awaySince >= AWAY_MS) || now - c.since >= MAX_MS;
