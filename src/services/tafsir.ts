// Ayet tefsiri: spa5k/tafsir_api (statik JSON; jsDelivr, olmazsa GitHub). Cihazda 180 gün saklanır.
import { cachedJson, githubFile } from './cache';

/** HTML etiketlerini ve fazla boşlukları temizler; kaynakta tek başına satıra düşen ﷺ cümlesine döner. */
export function cleanTafsir(t: string) {
  return t.replace(/<br\s*\/?>/gi, '\n').replace(/<\/p>/gi, '\n\n').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/\s*\n\s*([ﷺﷻ])\s*\n\s*/g, ' $1 ').replace(/\n{3,}/g, '\n\n').trim();
}

export async function getTafsir(slug: string, surah: number, ayah: number): Promise<string> {
  const r = await cachedJson<{ text: string }>(`tafsir:${slug}:${surah}:${ayah}`, githubFile('spa5k/tafsir_api', 'main', `tafsir/${slug}/${surah}/${ayah}.json`), 180 * 24 * 3600e3, (d) => ({ text: d.text }));
  return cleanTafsir(r.data.text ?? '');
}
