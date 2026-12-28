// Harem çevresinde arama (Harita → arama kutusu, Menü → "Mescitte ara"): mescit içi hedefler, kapılar ve hizmet noktaları.
// React'sız; scripts/check-logic.ts dener. Üç dildeki ad da aranır: Türkçe kullanıcı tabelada okuduğu "King Fahd"ı da yazabilir.
import { SERVICES, type Service, type ServiceKind } from '@/data/services';
import { DESTINATIONS, GATES, dist, gateLabel, type City, type Destination, type Gate, type ML, type Pt } from '@/data/sites';
import { fold } from './quranNav';

export type FindCat = 'gate' | 'wc' | 'zamzam' | 'lift' | 'aid' | 'help';
export type Found = {
  id: string; cat: FindCat | 'dest'; name: string; detail: string; pos: Pt;
  /** Başvuru noktasına uzaklık (m) */
  m: number;
  gate?: Gate; dest?: Destination; service?: Service;
};

const CAT: Record<ServiceKind, FindCat> = { wc: 'wc', wudu: 'wc', zamzam: 'zamzam', lift: 'lift', aid: 'aid', lost: 'help', fatwa: 'help' };
/** Tabelada ve adda geçmeyen, kullanıcının yazabileceği sözcükler */
const ALIAS: Record<string, string> = {
  mataf: 'kâbe tavaf metaf kaaba tawaf hacerülesved makam-ı ibrahim الكعبة الطواف المطاف الحجر الأسود مقام إبراهيم',
  safa: "sa'y say merve mes'a safa marwa sai الصفا المروة السعي المسعى",
  rawdah: 'ravza hücre-i saadet yeşil kubbe selam rawdah riyadh prophet tomb green dome الروضة الحجرة القبة الخضراء السلام',
  baqi: 'bakî cennetülbaki mezarlık kabristan baqi jannat cemetery البقيع مقبرة',
  wc: 'tuvalet wc lavabo hela abdesthane toilet restroom bathroom دورات مياه حمام مرحاض',
  wudu: 'abdest abdesthane şadırvan wudu ablution وضوء متوضأ',
  zamzam: 'zemzem su zamzam water زمزم ماء',
  lift: 'asansör lift elevator مصعد مصاعد',
  aid: 'sağlık doktor hastane ilk yardım acil revir health doctor hospital first aid clinic مستشفى طبيب إسعاف صحي طوارئ',
  lost: 'kayıp kaybolan çocuk danışma lost child missing help التائهين مفقود ضائع إرشاد',
  fatwa: 'fetva din görevlisi danışma soru fatwa scholar guidance question فتوى إفتاء سؤال',
  gate: 'kapı gate باب',
};

const NEAR_GATE: ML = { tr: 'en yakın kapı: {g}', en: 'nearest gate: {g}', ar: 'أقرب باب: {g}' };

const words = (...parts: (string | ML)[]) => fold(parts.map((p) => (typeof p === 'string' ? p : `${p.tr} ${p.en} ${p.ar}`)).join(' ')).replace(/[·()–,/]/g, ' ');

type Entry = { id: string; cat: Found['cat']; pos: Pt; text: string; squash: string; nos: string[]; gate?: Gate; dest?: Destination; service?: Service };
const entry = (e: Omit<Entry, 'squash'>): Entry => ({ ...e, squash: e.text.replace(/\s+/g, '') });
const lists: Partial<Record<City, Entry[]>> = {};
/** Şehrin bütün arama kayıtları (ilk aramada bir kez kurulur) */
function entriesOf(city: City): Entry[] {
  return (lists[city] ??= [
    ...DESTINATIONS.filter((d) => d.city === city).map((d) => entry({ id: `d:${d.id}`, cat: 'dest', pos: d.pos, text: words(ALIAS[d.id] ?? ''), nos: [], dest: d })),
    ...GATES.filter((g) => g.city === city).map((g) => entry({ id: g.id, cat: 'gate', pos: g.pos, text: words(g.name, g.side, g.no, ALIAS.gate), nos: gateNumbers(g), gate: g })),
    ...SERVICES.filter((s) => s.city === city).map((s) => entry({ id: s.id, cat: CAT[s.kind], pos: s.pos, text: words(s.name, s.side, ALIAS[s.kind]), nos: s.name.tr.match(/\d+/g) ?? [], service: s })),
  ]);
}
/** "20–22" → 20, 21, 22 */
function gateNumbers(g: Gate): string[] {
  const m = `${g.no} ${g.name.tr}`.match(/(\d+)–(\d+)/);
  if (!m) return [g.no];
  return Array.from({ length: Number(m[2]) - Number(m[1]) + 1 }, (_, i) => String(Number(m[1]) + i));
}

/** Sözcük kayıtta geçiyor mu? Sayılar kapı ya da tabela numarasının başıyla, kısa sözcükler sözcük başıyla eşleşir. */
function hit(e: Entry, token: string) {
  if (/^\d+$/.test(token)) return e.nos.some((n) => n.startsWith(token));
  if (token.length < 3) return ` ${e.text}`.includes(` ${token}`);
  return e.text.includes(token) || e.squash.includes(token);
}

export const FIND_CATS: FindCat[] = ['gate', 'wc', 'zamzam', 'lift', 'aid', 'help'];
/** Şehirde kaydı olan bölümler (Mekke'de OSM'de zemzem noktası yok: boş bölüm gösterilmez) */
export const catsOf = (city: City) => FIND_CATS.filter((c) => entriesOf(city).some((e) => e.cat === c));

/**
 * Arama. `from`: kullanıcının yeri (mescide göre); bilinmiyorsa null: ana kapılar önce, sonra mescide yakınlık.
 * Hedef adları arayüz metinlerinden gelir (`destName`).
 */
export function findPlaces(city: City, lang: keyof ML, query: string, cat: FindCat | null, from: Pt | null, destName: (d: Destination) => { name: string; detail: string }): Found[] {
  const tokens = fold(query).split(/\s+/).filter(Boolean);
  const gates = GATES.filter((g) => g.city === city);
  const out: { f: Found; rank: number }[] = [];
  for (const e of entriesOf(city)) {
    if (cat && e.cat !== cat) continue;
    const named = e.dest ? destName(e.dest) : null;
    const e2 = named ? { ...e, text: `${fold(`${named.name} ${named.detail}`)} ${e.text}` } : e;
    if (!tokens.every((k) => hit(e2, k))) continue;
    const near = e.service ? gates.reduce((a, b) => (dist(b.pos, e.pos) < dist(a.pos, e.pos) ? b : a)) : null;
    const name = named?.name ?? (e.gate ? gateLabel(e.gate, lang) : e.service!.name[lang]);
    const detail = named?.detail ?? (e.gate ? e.gate.side[lang] : [e.service!.side[lang], NEAR_GATE[lang].replace('{g}', gateLabel(near!, lang))].join(' · '));
    // Tam numara ("79") öne; sonra hedefler, sonra yakınlık
    const exact = tokens.some((k) => e.nos.includes(k)) ? 0 : 1;
    const main = from || !e.gate || e.gate.main ? 0 : 1;
    out.push({ f: { id: e.id, cat: e.cat, name, detail, pos: e.pos, m: dist(e.pos, from ?? [0, 0]), gate: e.gate, dest: e.dest, service: e.service }, rank: exact * 100 + (e.dest ? 0 : 10) + main });
  }
  return out.sort((a, b) => a.rank - b.rank || a.f.m - b.f.m).map((x) => x.f);
}
