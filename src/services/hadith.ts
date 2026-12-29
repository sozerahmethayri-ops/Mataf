// Sahîh-i Buhârî: fawazahmed0/hadith-api (açık veri; jsDelivr, olmazsa GitHub) üzerinden indirilir ve saklanır.
// Bölüm adları gömülü (src/data/bukhari.ts).
import { DAILY_HADITHS } from '@/data/hadiths';
import type { Lang } from '@/i18n/strings';
import { cachedJson, githubFile } from './cache';
import { dailyIndex } from './daily';

const DAY = 24 * 3600 * 1000;
const EDITION: Record<Lang, string> = { tr: 'tur-bukhari', en: 'eng-bukhari', ar: 'ara-bukhari' };

/** Açık verideki Türkçe çeviride, alındığı web sayfasından kalan düğme yazısı; hadisin metni değildir */
const LINK_LABEL = /\s*İZAH\S*\s+İÇİN\s+BURAYA\s+TIKLA\S*/g;
export const cleanHadith = (text: string) => text.replace(LINK_LABEL, '').trim();

export type Hadith = { number: number | string; text: string };

export async function bukhariSection(no: number, lang: Lang): Promise<Hadith[]> {
  const ed = EDITION[lang];
  type Section = { hadiths: { hadithnumber: number | string; text: string }[] };
  const r = await cachedJson<Section>(`hadith:${ed}:${no}`, githubFile('fawazahmed0/hadith-api', '1', `editions/${ed}/sections/${no}.min.json`), 90 * DAY,
    (d): Section => ({ hadiths: d.hadiths.map((h) => ({ hadithnumber: h.hadithnumber, text: h.text })) }));
  return r.data.hadiths.filter((h) => h.text?.trim()).map((h) => ({ number: h.hadithnumber, text: cleanHadith(h.text) }));
}

/** Günün hadisi; telefonun saatiyle gece yarısı değişir (önceden Türkiye'de 03.00'te değişiyordu). */
export const dailyHadith = (d = new Date()) => DAILY_HADITHS[dailyIndex(d, DAILY_HADITHS.length)];
