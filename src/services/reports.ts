// Kapı bildirimleri ve yorumlar. İki arka uç:
//  - Yerel (AsyncStorage): bildirimler bu telefonda kalır, kurulum gerektirmez.
//  - Supabase (gerçek zamanlı, çok kullanıcılı) — EXPO_PUBLIC_SUPABASE_URL ve anahtar tanımlıysa (services/supabase.ts).
import AsyncStorage from '@react-native-async-storage/async-storage';
import type { SupabaseClient } from '@supabase/supabase-js';

import { saveItem } from './storage';
import { ensureAnonUser, supabase } from './supabase';

export type GateStatus = 'open' | 'closed' | 'crowded' | 'exitOnly' | 'entryOnly' | 'women' | 'noAccess';
export type Floor = 'basement' | 'ground' | 'first' | 'roof';

export type Report = {
  id: string;
  gateId: string;
  kind: 'report' | 'comment';
  status?: GateStatus;
  floor?: Floor;
  comment?: string;
  photoUri?: string;
  userId: string;
  userName: string;
  country?: string;
  lang?: string;
  official?: boolean;
  verified?: boolean;
  createdAt: number; // ms
};

export type GateSummary = {
  status: GateStatus;
  source: 'official' | 'crowd' | 'default';
  confirmations: number;
  lastAt?: number;
};

/** Ekranda yazan durum: hiç bilgi yoksa "Bilgi yok" (önceden yeşil "Açık" görünüyordu, 0.28.0). Rota bilgi olmayan
 * kapıyı açık sayar (`status`). */
export type ShownStatus = GateStatus | 'unknown';
export const shownStatus = (s?: GateSummary): ShownStatus => (!s || s.source === 'default' ? 'unknown' : s.status);

// Kurallar (docs/MIMARI.md): resmî bilgi önceliklidir; ziyaretçi bildirimi 3 farklı kişi onaylayınca görünür;
// 2 saatte yeniden onaylanmayan bildirim düşer; herkesin yalnız son bildirimi sayılır. Sunucu bağlı değilken
// bildirimler yalnız bu telefonda durur ve kullanıcının kendi bildirimi yeter (`need` 1).
export const MIN_CONFIRMATIONS = 3;
export const REPORT_TTL_MS = 2 * 60 * 60 * 1000;
export const OFFICIAL_TTL_MS = 12 * 60 * 60 * 1000;

export function summarize(reports: Report[], gateId: string, now = Date.now(), need = MIN_CONFIRMATIONS): GateSummary {
  const rs = reports.filter((r) => r.gateId === gateId && r.kind === 'report' && r.status);
  const official = rs.filter((r) => r.official && now - r.createdAt < OFFICIAL_TTL_MS).sort((a, b) => b.createdAt - a.createdAt)[0];
  const fresh = rs.filter((r) => !r.official && now - r.createdAt < REPORT_TTL_MS);
  // "Kapalı" deyip sonra "açıldı" diyen kişi iki durumu birden desteklemesin: kişinin yalnız son bildirimi
  const latest = new Map<string, Report>();
  for (const r of fresh) {
    const p = latest.get(r.userId);
    if (!p || r.createdAt >= p.createdAt) latest.set(r.userId, r);
  }
  const votes = new Map<GateStatus, { n: number; at: number }>();
  for (const r of latest.values()) {
    const v = votes.get(r.status!) ?? { n: 0, at: 0 };
    votes.set(r.status!, { n: v.n + 1, at: Math.max(v.at, r.createdAt) });
  }
  const lastAt = [...fresh, ...(official ? [official] : [])].reduce<number | undefined>((m, r) => Math.max(m ?? 0, r.createdAt), undefined);
  if (official) {
    const agree = votes.get(official.status!)?.n ?? 0;
    // Resmî "kapalı" bilgisini, en az 3 kişi "açıldı" derse geçersiz say (resmî kaynak güncellenene kadar)
    const openVotes = votes.get('open')?.n ?? 0;
    if (!(official.status !== 'open' && openVotes >= need && openVotes > agree))
      return { status: official.status!, source: 'official', confirmations: agree, lastAt };
  }
  let best: { s: GateStatus; n: number; at: number } | null = null;
  for (const [st, v] of votes) if (!best || v.n > best.n || (v.n === best.n && v.at > best.at)) best = { s: st, ...v };
  if (best && best.n >= need) return { status: best.s, source: 'crowd', confirmations: best.n, lastAt };
  return { status: 'open', source: 'default', confirmations: 0, lastAt };
}

export interface Backend {
  name: 'local' | 'supabase';
  /** Bu telefonun kimliği: kendi bildirimlerini ("Siz") tanımak için */
  user(): Promise<string>;
  list(): Promise<Report[]>;
  add(r: Omit<Report, 'id' | 'createdAt'>): Promise<Report>;
  subscribe(cb: (r: Report) => void): () => void;
}

const uid = () => Math.random().toString(36).slice(2) + Date.now().toString(36);
const MIN = 60 * 1000;

/** Örnek bildirimler: yalnız testlerde (uygulamada gerçek olmayan kapalı kapı gösterilmez). */
export function sampleReports(now: number): Report[] {
  const s: Report[] = [];
  const add = (gateId: string, status: GateStatus, users: number, minsAgo: number, extra: Partial<Report> = {}) => {
    for (let i = 0; i < users; i++)
      s.push({ id: `seed-${gateId}-${status}-${i}`, gateId, kind: 'report', status, userId: `seed-${gateId}-${i}`, userName: 'Ziyaretçi', createdAt: now - (minsAgo + i) * MIN, ...extra });
  };
  s.push({ id: 'seed-mk1-off', gateId: 'mk-1', kind: 'report', status: 'closed', userId: 'official', userName: 'Genel Kurum', official: true, createdAt: now - 70 * MIN, comment: 'Bakım çalışması nedeniyle giriş kapalı.' });
  add('mk-1', 'closed', 5, 12);
  add('mk-100', 'crowded', 4, 25);
  add('mk-62', 'crowded', 4, 6);
  add('mk-45', 'exitOnly', 3, 9);
  add('mk-79', 'open', 3, 4);
  const c = (gateId: string, userName: string, country: string, lang: string, minsAgo: number, comment: string) =>
    s.push({ id: uid(), gateId, kind: 'comment', userId: `seed-c-${userName}`, userName, country, lang, comment, createdAt: now - minsAgo * MIN });
  c('mk-1', 'Ahmet', 'TR', 'tr', 12, 'Güvenlik görevlileri Kral Fahd Kapısı’na yönlendiriyor. Kapının önündeki yürüyen merdivenler de çalışmıyor.');
  c('mk-1', 'Siti', 'ID', 'id', 25, 'Di depan pintu ada pembatas. Pengguna kursi roda bisa masuk lewat pintu 79.');
  c('mk-1', 'Usman', 'PK', 'ur', 40, 'باہر نکلنے کا راستہ بھی بند ہے، اجیاد کی طرف سیڑھیوں سے اتریں۔');
  c('mk-62', 'Mehmet', 'TR', 'tr', 6, 'Girişte uzun kuyruk var, yaklaşık 15 dk bekleme.');
  return s;
}

class LocalBackend implements Backend {
  name = 'local' as const;
  private key = 'mataf.reports.v1';
  private listeners = new Set<(r: Report) => void>();
  user = localUser;
  async list(): Promise<Report[]> {
    try {
      const v: unknown = JSON.parse((await AsyncStorage.getItem(this.key)) ?? '[]');
      return Array.isArray(v) ? (v as Report[]) : [];
    } catch {
      return []; // kayıt bozuk
    }
  }
  async add(r: Omit<Report, 'id' | 'createdAt'>) {
    const full: Report = { ...r, id: uid(), createdAt: Date.now() };
    const keep = (await this.list()).filter((x) => Date.now() - x.createdAt < 24 * 60 * MIN);
    await saveItem(this.key, JSON.stringify([...keep, full]));
    this.listeners.forEach((l) => l(full));
    return full;
  }
  subscribe(cb: (r: Report) => void) {
    this.listeners.add(cb);
    return () => { this.listeners.delete(cb); };
  }
}

type Row = {
  id: string; gate_id: string; kind: 'report' | 'comment'; status: GateStatus | null; floor: Floor | null; comment: string | null;
  photo_url: string | null; user_id: string; user_name: string; country: string | null; lang: string | null;
  official: boolean; verified: boolean; created_at: string;
};
const fromRow = (x: Row): Report => ({
  id: x.id, gateId: x.gate_id, kind: x.kind, status: x.status ?? undefined, floor: x.floor ?? undefined,
  comment: x.comment ?? undefined, photoUri: x.photo_url ?? undefined, userId: x.user_id, userName: x.user_name,
  country: x.country ?? undefined, lang: x.lang ?? undefined, official: x.official, verified: x.verified,
  createdAt: new Date(x.created_at).getTime(),
});

class SupabaseBackend implements Backend {
  name = 'supabase' as const;
  constructor(private sb: SupabaseClient) {}
  // Yalnız okumak için oturum açılmaz; oturum ilk bildirimde açılır ve kimlik dönen satırdan öğrenilir
  async user() {
    const { data } = await this.sb.auth.getSession();
    return data.session?.user.id ?? '';
  }
  async list() {
    const since = new Date(Date.now() - 24 * 60 * MIN).toISOString();
    const { data, error } = await this.sb.from('reports').select('*').gte('created_at', since).order('created_at', { ascending: false }).limit(2000);
    if (error) throw error;
    return (data as Row[]).map(fromRow);
  }
  async add(r: Omit<Report, 'id' | 'createdAt'>) {
    const row = {
      gate_id: r.gateId, kind: r.kind, status: r.status ?? null, floor: r.floor ?? null, comment: r.comment ?? null,
      photo_url: null, user_id: await ensureAnonUser(this.sb), user_name: r.userName, country: r.country ?? null, lang: r.lang ?? null,
      official: false, verified: !!r.verified,
    };
    const { data, error } = await this.sb.from('reports').insert(row).select().single();
    if (error) throw error;
    return fromRow(data as Row);
  }
  subscribe(cb: (r: Report) => void) {
    const ch = this.sb
      .channel('reports-feed')
      .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'reports' }, (p) => cb(fromRow(p.new as Row)))
      .subscribe();
    return () => { this.sb.removeChannel(ch); };
  }
}

export function createBackend(): Backend {
  const sb = supabase();
  return sb ? new SupabaseBackend(sb) : new LocalBackend();
}

async function localUser() {
  let id = await AsyncStorage.getItem('mataf.user').catch(() => null);
  if (!id) { id = 'u-' + uid(); saveItem('mataf.user', id); }
  return id;
}
