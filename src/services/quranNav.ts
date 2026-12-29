// Kur'an'da gezinme: arama kutusundaki yazıdan hedef (âyet, sayfa, cüz) çıkarma ve cüz başlarının sayfaları.
// React'sız; scripts/check-logic.ts'te test edilir.
import { PAGE_COUNT, pageOf } from '@/data/quranPages';
import { latinDigits } from '@/i18n/format';
import { JUZ_STARTS } from './hatim';
import { surahLength } from './quranIndex';

export type QuranTarget = { kind: 'ayah'; s: number; a: number } | { kind: 'page'; p: number } | { kind: 'juz'; j: number };

// Harfin sade hâli bir kez hesaplanır: Android'de normalize ve büyük-küçük harf çevirimi her çağrıda Java'ya gider;
// 5000 şehrin adı yazı yazı çevrilince ilk arama emülatörde 12 saniye donuyordu (0.30.0)
const PLAIN = new Map<string, string>();
function plainChar(c: string) {
  let v = PLAIN.get(c);
  if (v === undefined) {
    v = latinDigits(c.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u064b-\u065f\u0670\u0640\u200e\u200f]/g, '')
      .replace(/[’‘'`ʿʾ\-.]/g, '').replace(/ı/g, 'i')
      .replace(/[أإآٱ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي'));
    PLAIN.set(c, v);
  }
  return v;
}
/**
 * Karşılaştırma için sadeleştirme: küçük harf, şapkasız, kesme ve tire yok (İ, I ve ı hepsi "i"). Arapçada harekesiz;
 * hemzeli elif, te-i merbûta ve elif-i maksûre yazılış farkı sayılmaz, Arap rakamları 0–9 olur ("البقره ٢٥٥"). Düzenli
 * ifadedeki harfler zaten sade, atlanır.
 */
export const fold = (s: string) => s.replace(/[^a-z0-9 ;\n\u0621\u0627\u0628\u062a-\u063a\u0641-\u0648\u064a\ud800-\udfff]/g, plainChar).trim();
/** Sûre adının başındaki tanım eki ve "sûre" sözü aramada atlanır: "el-Bakara", "Al-Kahf", "سورة البقرة" */
const bare = (s: string) => fold(s).replace(/^(?:sure|surah|سوره)\s+/, '').replace(/^(?:(?:el|al|an|ar|as|at|az|ad|ash)\s*|ال)/, '');

/** Cüzün başladığı sayfa (Medine Mushafı) */
export const juzStartPage = (j: number) => pageOf(JUZ_STARTS[j - 1][0], JUZ_STARTS[j - 1][1]);

const PAGE_RE = /^(?:s|sf|sayfa|p|page|ص|صفحة)\s*\.?\s*(\d{1,3})$/i;
const JUZ_RE = /^(?:c|cuz|cüz|juz|j|ج|جزء|الجزء)\s*\.?\s*(\d{1,2})$/i;

/**
 * "2:255", "2 255", "bakara 255", "kehf" (1. âyet), "s 300" / "sayfa 300", "c 15" / "cüz 15".
 * `names`: dile göre sûre adları (1–114 sırasıyla; birden çok dil verilebilir). Bulunamazsa null.
 */
export function parseQuranQuery(q: string, names: string[][]): QuranTarget | null {
  const t = latinDigits(q.trim());
  if (!t) return null;
  const pg = t.match(PAGE_RE);
  if (pg) {
    const p = Number(pg[1]);
    return p >= 1 && p <= PAGE_COUNT ? { kind: 'page', p } : null;
  }
  const jz = t.match(JUZ_RE);
  if (jz) {
    const j = Number(jz[1]);
    return j >= 1 && j <= 30 ? { kind: 'juz', j } : null;
  }
  const num = t.match(/^(\d{1,3})\s*[:\s.]\s*(\d{1,3})$/);
  if (num) {
    const s = Number(num[1]);
    const a = Number(num[2]);
    return s >= 1 && s <= 114 && a >= 1 && a <= surahLength(s) ? { kind: 'ayah', s, a } : null;
  }
  // Ad (+ isteğe bağlı âyet): "bakara 255", "al-baqarah 255", "kehf"
  const m = t.match(/^(.+?)\s*(\d{1,3})?$/);
  if (!m) return null;
  const want = bare(m[1]);
  // Tek harfli sûre adları Arapçada vardır (ص, ق); Latin harfte tek harf arama sayılmaz
  if (!want || /^\d+$/.test(want) || (want.length < 2 && !/[\u0621-\u064a]/.test(want))) return null;
  let best = 0;
  for (const list of names) {
    list.forEach((n, i) => {
      const f = bare(n);
      if (!best && (f === want || (want.length >= 3 && f.startsWith(want)))) best = i + 1;
    });
  }
  if (!best) return null;
  const a = m[2] ? Number(m[2]) : 1;
  return a >= 1 && a <= surahLength(best) ? { kind: 'ayah', s: best, a } : null;
}
