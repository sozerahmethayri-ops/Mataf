// Sesli rehberde öncelik (tavaf, sa'y): şavt duyurusu yarıda kesilmez. O sürerken gelen yer yönlendirmesi ("Kâbe kapısı…")
// duyuru bitince okunur; bu arada yenisi geldiyse yalnız sonuncusu. 0.28.0'a dek yönlendirme, Hacerü'l-Esved'den birkaç
// adım sonra "İkinci şavt" duyurusunu ve tekbiri kesiyordu. React'sız: scripts/check-logic.ts dener.

/** `play`: sırayla okur, araya başkası girince hemen biter. `run`: şimdiki okumanın numarası (voice.ts) */
export function makeGuide<T>(play: (items: T[]) => Promise<unknown>, run: () => number) {
  let first = 0; // süren duyurunun numarası
  let waiting: T[] | null = null;
  return {
    /** Şavt duyurusu: ne okunuyorsa keser */
    sayFirst: async (items: T[]) => {
      waiting = null;
      const done = play(items);
      const mine = first = run();
      await done.catch(() => undefined);
      if (first !== mine) return;
      first = 0;
      const next = waiting;
      waiting = null;
      if (next && run() === mine) await play(next).catch(() => undefined);
    },
    /** Yönlendirme: duyuru sürüyorsa sırasını bekler */
    sayNext: async (items: T[]) => {
      if (first && first === run()) waiting = items;
      else await play(items).catch(() => undefined);
    },
  };
}
