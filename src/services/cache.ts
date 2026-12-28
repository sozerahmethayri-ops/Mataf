// Ağdan JSON indirir, cihazda saklar. Ağ yoksa son kaydı döner (çevrimdışı çalışma).
import AsyncStorage from '@react-native-async-storage/async-storage';

import { CACHE_PREFIX, saveItem } from './storage';
import { uaHeaders } from './ua';

export { uaHeaders } from './ua';

export type Cached<T> = { data: T; fetchedAt: number; fromCache: boolean };

/** Önbelleksiz JSON isteği (zaman aşımıyla); rota ve arama gibi her seferinde değişen istekler için. */
export async function getJson<T = unknown>(url: string, ms = 12000): Promise<T> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), ms);
  try {
    const r = await fetch(url, { signal: ctrl.signal, headers: { Accept: 'application/json', ...uaHeaders() } });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return (await r.json()) as T;
  } finally {
    clearTimeout(timer);
  }
}

/** Adresler sırayla denenir: ilki açılmazsa (engelli ağ, çöken sunucu) sonraki. */
async function getAny<T>(urls: string[]): Promise<T> {
  let err: unknown;
  for (const url of urls) {
    try { return await getJson<T>(url, urls.length > 1 ? 12000 : 20000); } catch (e) { err = e; }
  }
  throw err;
}
/** GitHub'daki açık veri dosyası: önce jsDelivr, o ağda açılmıyorsa GitHub'ın kendisi. */
export const githubFile = (repo: string, ref: string, path: string) =>
  [`https://cdn.jsdelivr.net/gh/${repo}@${ref}/${path}`, `https://raw.githubusercontent.com/${repo}/${ref}/${path}`];

async function hitOf<T>(key: string): Promise<{ data: T; at: number } | null> {
  try {
    const raw = await AsyncStorage.getItem(CACHE_PREFIX + key);
    const v = raw ? (JSON.parse(raw) as { data?: T; at?: number }) : null;
    return v && v.data !== undefined && typeof v.at === 'number' ? { data: v.data, at: v.at } : null;
  } catch {
    return null; // bozuk ya da okunamayan kayıt: yokmuş gibi yeniden indirilir
  }
}

const flying = new Map<string, Promise<unknown>>();

/**
 * Kayıt `ttlMs`'ten yeniyse o, değilse ağdan (gelince saklanır). `slim` kaydı küçültür: yanıtın yalnız kullanılan
 * alanları saklanır (Kur'an sayfalarında her âyetle tekrarlanan sûre bilgisi yeri dolduruyordu). Aynı anahtarı
 * aynı anda isteyenler tek isteği paylaşır. Saklanamasa da veri döner.
 */
export async function cachedJson<T>(key: string, url: string | string[], ttlMs: number, slim: (d: T) => T = (d) => d): Promise<Cached<T>> {
  const hit = await hitOf<T>(key);
  if (hit && Date.now() - hit.at < ttlMs) return { data: hit.data, fetchedAt: hit.at, fromCache: true };
  try {
    let p = flying.get(key) as Promise<T> | undefined;
    if (!p) {
      p = getAny<T>(typeof url === 'string' ? [url] : url).then((d) => {
        const data = slim(d);
        saveItem(CACHE_PREFIX + key, JSON.stringify({ data, at: Date.now() }));
        return data;
      }).finally(() => flying.delete(key));
      flying.set(key, p);
    }
    return { data: await p, fetchedAt: Date.now(), fromCache: false };
  } catch (e) {
    if (hit) return { data: hit.data, fetchedAt: hit.at, fromCache: true };
    throw e;
  }
}

export async function cacheAge(key: string) {
  return (await hitOf(key))?.at;
}

export async function clearCache(prefix: string) {
  const keys = await AsyncStorage.getAllKeys();
  await AsyncStorage.multiRemove(keys.filter((k) => k.startsWith(CACHE_PREFIX + prefix)));
}
