// Duaların Latin harfli okunuşu tek kaynaktan (Türkçe yazım) gelir. Türkçe bilmeyen biri "c", "ş", "e" harflerini
// yanlış okur; İngilizce arayüzde aynı okunuş İngilizce yazıma çevrilir ("şerîke" → "sharika"). Arapça arayüzde
// okunuş gösterilmez. React'sız; scripts/check-logic.ts dener.
import type { Lang } from './strings';

const TO_EN: Record<string, string> = {
  ş: 'sh', c: 'j', ç: 'ch', ğ: 'gh', ı: 'i', î: 'i', â: 'a', û: 'u', ü: 'u', ö: 'u', e: 'a', v: 'w',
  Ş: 'Sh', C: 'J', Ç: 'Ch', Ğ: 'Gh', İ: 'I', Î: 'I', Â: 'A', Û: 'U', Ü: 'U', Ö: 'U', E: 'A', V: 'W',
};
/** Okunuşun içindeki Türkçe açıklamalar (kaç kez, kimin söylediği) harf harf değil, çevrilerek yazılır */
const NOTES: [RegExp, string][] = [[/\((\d+) kez\)/g, '($1 times)'], [/Hapşıran:/g, 'One who sneezes:'], [/Duyan:/g, 'One who hears:']];
const NOTE_EN = /\(\d+ times\)|One who sneezes:|One who hears:/g;

/** Okunuş (`d.tr`), arayüz diline göre: Türkçede olduğu gibi, İngilizcede İngilizce yazımla, Arapçada boş */
export function reading(tr: string | undefined, lang: Lang): string {
  if (!tr || lang === 'ar') return '';
  if (lang === 'tr') return tr;
  const text = NOTES.reduce((s, [from, to]) => s.replace(from, to), tr);
  let out = '';
  let last = 0;
  for (const m of text.matchAll(NOTE_EN)) {
    out += spell(text.slice(last, m.index)) + m[0];
    last = m.index + m[0].length;
  }
  return out + spell(text.slice(last));
}

const spell = (s: string) => [...s].map((c) => TO_EN[c] ?? c).join('');
