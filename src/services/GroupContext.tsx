// Aile / grup konumu durumu (cihazda saklanır) ve paylaşım döngüsü: grup varsa ve paylaşım açıksa uygulama
// açıkken konum her 25 m'de (en az 15 sn arayla) ya da 2 dakikada bir gruba yazılır. Geçmiş tutulmaz.
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Location from 'expo-location';
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { AppState, Platform } from 'react-native';

import { GROUP_SERVER, groupBackend, type GroupInfo, type GroupKind } from './group';
import { colorFor, shouldSend } from './groupLogic';
import { watchFix } from './location';
import { saveItem } from './storage';
import { supabase } from './supabase';

const KEY = 'group:v1';
/** `cleared`: paylaşım kapatılınca sunucudaki son konum da silindi */
export type GroupState = { group: (GroupInfo & { kind: GroupKind }) | null; name: string; color: string; sharing: boolean; cleared?: boolean };
const INITIAL: GroupState = { group: null, name: '', color: '#C2410C', sharing: true };

type Ctx = {
  st: GroupState;
  ready: boolean;
  server: boolean;
  lastSent: number | null;
  /** Son istek (konum gönderme ya da silme) başarısız, internet yok; yeniden denenir */
  failed: boolean;
  /** Konum izni yok: paylaşım açık olsa da gönderilemiyor */
  denied: boolean;
  create: (groupName: string, myName: string, demo?: boolean) => Promise<void>;
  join: (code: string, myName: string, demo?: boolean) => Promise<void>;
  leave: () => Promise<void>;
  setSharing: (v: boolean) => void;
};
const GroupCtx = createContext<Ctx | null>(null);
const stamp = () => Date.now();

export function GroupProvider({ children }: { children: ReactNode }) {
  const [st, setSt] = useState<GroupState>(INITIAL);
  const [ready, setReady] = useState(false);
  const [lastSent, setLastSent] = useState<number | null>(null);
  const [failed, setFailed] = useState(false);
  const [denied, setDenied] = useState(false);
  const last = useRef<{ at: number; lat: number; lng: number } | null>(null);

  useEffect(() => {
    let alive = true;
    AsyncStorage.getItem(KEY).then((raw) => {
      if (!alive) return;
      if (raw) { try { setSt({ ...INITIAL, ...(JSON.parse(raw) as Partial<GroupState>) }); } catch { /* bozuk kayıt: varsayılan */ } }
      setReady(true);
    }).catch(() => setReady(true));
    return () => { alive = false; };
  }, []);
  // Supabase'in React Native önerisi: oturum yenilemesi yalnız uygulama öndeyken çalışsın
  useEffect(() => {
    const sb = Platform.OS === 'web' ? null : supabase();
    if (!sb) return;
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') sb.auth.startAutoRefresh(); else sb.auth.stopAutoRefresh(); });
    return () => sub.remove();
  }, []);
  const cur = useRef(st);
  useEffect(() => { cur.current = st; }, [st]);
  const save = useCallback((patch: Partial<GroupState>) => {
    const next = { ...cur.current, ...patch };
    cur.current = next;
    setSt(next);
    saveItem(KEY, JSON.stringify(next));
  }, []);

  // Paylaşım döngüsü (uygulama açıkken)
  const g = st.group;
  const sharing = !!g && st.sharing;
  useEffect(() => {
    if (!g || !sharing) return;
    let alive = true;
    const be = groupBackend(g.kind);
    const stop = watchFix({ accuracy: Location.Accuracy.Balanced, distanceInterval: 20, timeInterval: 20000 }, (l) => {
      const fix = { lat: l.coords.latitude, lng: l.coords.longitude, accuracy: l.coords.accuracy };
      const now = stamp();
      if (!shouldSend(last.current, fix, now)) return;
      last.current = { at: now, lat: fix.lat, lng: fix.lng };
      be.update(g, fix, true)
        .then(() => { if (alive) { setLastSent(now); setFailed(false); } })
        .catch(() => { last.current = null; if (alive) setFailed(true); });
    }, (no) => { if (alive) setDenied(no); });
    return () => { alive = false; stop(); };
  }, [g, sharing]);
  // Paylaşım kapatılınca sunucudaki son konum silinir; internet yoksa silinene dek yarım dakikada bir yeniden denenir
  // (önceden tek denemeydi: başarısız olursa grup son konumu görmeye devam ediyordu)
  const clearing = !!g && !st.sharing && !st.cleared;
  useEffect(() => {
    if (!g || !clearing) return;
    let alive = true;
    const run = () => {
      groupBackend(g.kind).update(g, null, false)
        .then(() => { if (alive) { setFailed(false); save({ cleared: true }); } })
        .catch(() => { if (alive) setFailed(true); });
    };
    run();
    const id = setInterval(run, 30000);
    return () => { alive = false; clearInterval(id); };
  }, [g, clearing, save]);

  const value = useMemo<Ctx>(() => ({
    st, ready, server: GROUP_SERVER, lastSent, failed, denied,
    create: async (groupName, myName, demo) => {
      const kind: GroupKind = demo || !GROUP_SERVER ? 'demo' : 'supabase';
      const color = colorFor(myName);
      const info = await groupBackend(kind).create(groupName.trim(), myName.trim(), color);
      last.current = null;
      save({ group: { ...info, kind }, name: demo ? cur.current.name : myName.trim(), color, sharing: true, cleared: false });
    },
    join: async (code, myName, demo) => {
      const kind: GroupKind = demo || !GROUP_SERVER ? 'demo' : 'supabase';
      const color = colorFor(myName);
      const info = await groupBackend(kind).join(code, myName.trim(), color);
      last.current = null;
      save({ group: { ...info, kind }, name: demo ? cur.current.name : myName.trim(), color, sharing: true, cleared: false });
    },
    // Sunucudan çıkılamazsa hata verir ve grup kalır: konum orada unutulmasın
    leave: async () => {
      if (st.group) await groupBackend(st.group.kind).leave(st.group);
      last.current = null;
      setFailed(false);
      save({ group: null });
    },
    setSharing: (v) => {
      last.current = null;
      setFailed(false);
      save({ sharing: v, cleared: false });
    },
  }), [st, ready, lastSent, failed, denied, save]);

  return <GroupCtx.Provider value={value}>{children}</GroupCtx.Provider>;
}

export function useGroup() {
  const c = useContext(GroupCtx);
  if (!c) throw new Error('GroupProvider eksik');
  return c;
}
