// Kayıt yazma mantığı (React'sız ve depodan bağımsız; scripts/check-logic.ts sahte depoyla dener).
// Yer dolunca (Android'de AsyncStorage veritabanının sınırı, web'de tarayıcının ~5 MB'ı) önce eski ağ önbelleği boşaltılır,
// sonra yazma yeniden denenir. Önceden doluyken yazma sessizce düşüyor, ayraç ve namaz kaydı kayboluyordu (0.28.0).

export type Backend = {
  getAllKeys(): Promise<readonly string[]>;
  multiGet(keys: string[]): Promise<readonly (readonly [string, string | null])[]>;
  setItem(key: string, value: string): Promise<void>;
  multiRemove(keys: string[]): Promise<void>;
};

/** Ağdan yeniden indirilebilen kayıtlar; yer gerekince yalnız bunlar silinir. */
export const CACHE_PREFIX = 'cache:';

/** Önbellek kaydının yazıldığı an. Kayıt `{"data":…,"at":1790000000000}` biçiminde; okunamazsa 0 (en eski sayılır). */
export const stampOf = (raw: string | null) => Number(/"at":(\d+)\}$/.exec(raw?.slice(-40) ?? '')?.[1] ?? 0);

/** Önbelleğin en eski `part` kadarını siler; kaç kayıt silindiğini döner. */
export async function dropOldCache(b: Backend, part = 0.5): Promise<number> {
  const keys = (await b.getAllKeys()).filter((k) => k.startsWith(CACHE_PREFIX));
  if (!keys.length) return 0;
  const aged: [string, number][] = [];
  for (let i = 0; i < keys.length; i += 40) {
    const some = keys.slice(i, i + 40);
    try {
      for (const [k, v] of await b.multiGet(some)) aged.push([k, stampOf(v)]);
    } catch {
      for (const k of some) aged.push([k, 0]); // okunamayan kayıt zaten işe yaramaz
    }
  }
  const drop = aged.sort((x, y) => x[1] - y[1]).slice(0, Math.max(1, Math.ceil(aged.length * part))).map(([k]) => k);
  await b.multiRemove(drop);
  return drop.length;
}

/** Yazar; yer yoksa önce önbelleğin yarısını, yetmezse hepsini boşaltıp yeniden dener. Yazılamadıysa false. */
export async function saveWith(b: Backend, key: string, value: string): Promise<boolean> {
  for (const part of [0.5, 1, 0]) {
    try {
      await b.setItem(key, value);
      return true;
    } catch {
      if (!part || !(await dropOldCache(b, part).catch(() => 0))) return false;
    }
  }
  return false;
}
