// Cihazda saklanan küçük ayar nesneleri. Aynı anahtarı kullanan bileşenler tek kopyayı paylaşır: birinde değişen
// ötekinde hemen görünür (Ana sayfa, Vakitler ve kutu eşitlemesi aynı yeri kullansın; 0.28.0'dan önce her bileşenin
// kopyası ayrıydı). İlk değer hemen döner; kayıtlı değer gelince güncellenir. Kayıt okunmadan yapılan değişiklik
// bekletilir ve okunan kaydın üstüne işlenir (önceden kaydı siliyordu).
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useCallback, useEffect, useMemo, useState, useSyncExternalStore } from 'react';

import { saveItem } from './storage';

type Snap = {
  /** Diskteki nesne (son yazılan); okunana dek boş */
  saved: object;
  /** Okunmadan önce yapılan değişiklikler */
  pending: object | null;
  ready: boolean;
};
type Entry = {
  snap: Snap;
  /** Diskteki son metin: yeniden okuyunca aynıysa ekranlar boşuna çizilmesin */
  raw: string | null;
  /** Yazılmayı bekleyen (ya da yer olmadığı için yazılamayan) değişiklik var: eldeki değer kayıttan yeni */
  dirty: boolean;
  /** Her değişiklikte artar: okuma sürerken değişen değerin üstüne eski kayıt yazılmasın */
  version: number;
  subs: Set<() => void>;
};
const entries = new Map<string, Entry>();
function entryOf(key: string) {
  let e = entries.get(key);
  if (!e) {
    e = { snap: { saved: {}, pending: null, ready: false }, raw: null, dirty: false, version: 0, subs: new Set() };
    entries.set(key, e);
  }
  return e;
}
function put(e: Entry, next: Partial<Snap>) {
  e.snap = { ...e.snap, ...next };
  for (const fn of [...e.subs]) fn();
}

function write(key: string, e: Entry) {
  const v = e.version;
  const json = JSON.stringify(e.snap.saved);
  e.raw = json;
  e.dirty = true;
  return saveItem(key, json).then((ok) => { if (ok && e.version === v) e.dirty = false; });
}

/** Kaydı yeniden okur: ekran açılınca (başka yerden ya da yedekten yazılmış olabilir). */
async function read(key: string, initial: object) {
  const e = entryOf(key);
  const before = e.version;
  let raw: string | null = null;
  try { raw = await AsyncStorage.getItem(key); } catch { /* okunamadı: başlangıç değeriyle sürer */ }
  if (e.snap.ready && (e.dirty || e.version !== before || raw === e.raw)) return;
  let saved: unknown = null;
  try { saved = raw ? JSON.parse(raw) : null; } catch { /* bozuk kayıt: yok say */ }
  const base = saved && typeof saved === 'object' ? saved : {};
  const { pending } = e.snap;
  e.raw = raw;
  put(e, { saved: pending ? { ...initial, ...base, ...pending } : base, pending: null, ready: true });
  if (pending) write(key, e);
}

export function usePersisted<T extends object>(key: string, initial: T) {
  const [first] = useState(initial);
  const subscribe = useCallback((fn: () => void) => {
    const e = entryOf(key);
    e.subs.add(fn);
    return () => { e.subs.delete(fn); };
  }, [key]);
  const snapshot = useCallback(() => entryOf(key).snap, [key]);
  const snap = useSyncExternalStore(subscribe, snapshot, snapshot);
  const value = useMemo(() => ({ ...first, ...snap.saved, ...snap.pending }) as T, [first, snap]);
  useEffect(() => { read(key, first); }, [key, first]);
  const update = useCallback((patch: Partial<T>) => {
    const e = entryOf(key);
    e.version++;
    if (e.snap.ready) {
      put(e, { saved: { ...first, ...e.snap.saved, ...patch } });
      write(key, e);
    } else put(e, { pending: { ...e.snap.pending, ...patch } });
  }, [key, first]);
  return [value, update, snap.ready] as const;
}

/** Bileşen dışından değişiklik (ör. bildirim tercihleri): kayıt okunur, üstüne işlenir, yazılması beklenir. Yeni kaydı döner. */
export async function patchPersisted<T extends object>(key: string, initial: T, patch: Partial<T>): Promise<T> {
  await read(key, initial);
  const e = entryOf(key);
  e.version++;
  const next = { ...initial, ...e.snap.saved, ...patch } as T;
  put(e, { saved: next });
  await write(key, e);
  return next;
}
