// Kur'an metni ve meal, çalışma anında alquran.cloud API'sinden indirilir ve cihazda saklanır.
// Arapça metin: Tanzil (quran-uthmani). Meal hakları sahiplerine aittir; yayın öncesi lisansı kontrol edin.
import { cachedJson } from './cache';
import { pageAyahs } from '@/data/quranPages';
import { stripBasmala } from './basmala';
import { offlineSurah } from './offline';
import { globalAyah } from './quranIndex';

export { surahName } from '@/data/surahs';

const API = 'https://api.alquran.cloud/v1';
const DAY = 24 * 3600 * 1000;

type Ayah = { n: number; ar: string; tr?: string };

// Çevrimdışı ilk açılış için Fâtiha (Arapça metin + kısa meal).
const FATIHA: Ayah[] = [
  { n: 1, ar: 'بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ', tr: 'Rahmân ve Rahîm olan Allah’ın adıyla.' },
  { n: 2, ar: 'ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَٰلَمِينَ', tr: 'Hamd, âlemlerin Rabbi Allah’a mahsustur.' },
  { n: 3, ar: 'ٱلرَّحْمَٰنِ ٱلرَّحِيمِ', tr: 'O, Rahmân’dır, Rahîm’dir.' },
  { n: 4, ar: 'مَٰلِكِ يَوْمِ ٱلدِّينِ', tr: 'Din gününün sahibidir.' },
  { n: 5, ar: 'إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ', tr: 'Yalnız sana kulluk eder, yalnız senden yardım dileriz.' },
  { n: 6, ar: 'ٱهْدِنَا ٱلصِّرَٰطَ ٱلْمُسْتَقِيمَ', tr: 'Bizi doğru yola ilet.' },
  { n: 7, ar: 'صِرَٰطَ ٱلَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرِ ٱلْمَغْضُوبِ عَلَيْهِمْ وَلَا ٱلضَّآلِّينَ', tr: 'Nimet verdiklerinin yoluna; gazaba uğrayanların ve sapmışların yoluna değil.' },
];

// Yanıtın yalnız kullanılan alanları saklanır (services/cache → slim): her âyet, sûrenin bütün bilgisini tekrar taşıyor
type AyahRow = { number: number; numberInSurah: number; text: string };
type SurahRes = { data: { name?: string; edition: { identifier: string }; ayahs: AyahRow[] }[] };
const slimSurah = (d: SurahRes): SurahRes => ({
  data: d.data.map((e) => ({ name: e.name, edition: { identifier: e.edition.identifier }, ayahs: e.ayahs.map((a) => ({ number: a.number, numberInSurah: a.numberInSurah, text: a.text })) })),
});
type PageRes = { data: { ayahs: { numberInSurah: number; text: string; surah: { number: number; name: string } }[] } };
const slimPage = (d: PageRes): PageRes => ({
  data: { ayahs: d.data.ayahs.map((x) => ({ numberInSurah: x.numberInSurah, text: x.text, surah: { number: x.surah.number, name: x.surah.name } })) },
});
type AudioRes = { data: { ayahs: { audio?: string; audioSecondary?: string[] }[] } };
const slimAudio = (d: AudioRes): AudioRes => ({ data: { ayahs: d.data.ayahs.map((a) => ({ audio: a.audio ?? a.audioSecondary?.[0] ?? '' })) } });

// ── Çok dilli meal, okunuş ve ses ────────────────────────────
export type Edition = { identifier: string; language: string; englishName: string; name: string };
export type FullAyah = { n: number; global: number; ar: string; meal?: string; translit?: string };

/** Mevcut tüm mealler (dil koduna göre gruplanmak üzere). */
export async function listTranslations(): Promise<Edition[]> {
  const r = await cachedJson<{ data: Edition[] }>('quran:editions:tr', `${API}/edition?format=text&type=translation`, 30 * DAY);
  // "Buck" meal değil, Arapça metnin bilgisayar için Latin harfli yazımı; Arapça listede tek seçenek olarak duruyordu
  return r.data.data.filter((e) => e.identifier !== 'quran-buck');
}

export { stripBasmala } from './basmala';

export async function getSurahText(n: number, translation: string | null, translit: string | null): Promise<{ ayahs: FullAyah[]; fromCache: boolean; name?: string }> {
  const eds = ['quran-uthmani', translation, translit].filter(Boolean) as string[];
  // Çevrimdışı paket indirildiyse önce oradan (ağ gerekmez)
  const off = offlineSurah(n, eds);
  if (off) {
    const ar = off['quran-uthmani'];
    return {
      ayahs: ar.map((text, i) => ({ n: i + 1, global: globalAyah(n, i + 1), ar: stripBasmala(n, i + 1, text), meal: translation ? off[translation]?.[i] : undefined, translit: translit ? off[translit]?.[i] : undefined })),
      fromCache: true,
    };
  }
  try {
    const r = await cachedJson<SurahRes>(`quran:${n}:${eds.join(',')}`, `${API}/surah/${n}/editions/${eds.join(',')}`, 90 * DAY, slimSurah);
    const by = (id: string | null) => (id ? r.data.data.find((d) => d.edition.identifier === id) : undefined);
    const ar = by('quran-uthmani') ?? r.data.data[0];
    const tr = by(translation);
    const tl = by(translit);
    return {
      ayahs: ar.ayahs.map((a, i) => ({ n: a.numberInSurah, global: a.number, ar: stripBasmala(n, a.numberInSurah, a.text), meal: tr?.ayahs[i]?.text, translit: tl?.ayahs[i]?.text })),
      fromCache: r.fromCache,
      name: ar.name,
    };
  } catch (e) {
    // İnternet yok, seçili meal de indirilmemiş: paketteki Arapça metin yine açılır
    const ar = offlineSurah(n, ['quran-uthmani'])?.['quran-uthmani'];
    if (ar) return { ayahs: ar.map((text, i) => ({ n: i + 1, global: globalAyah(n, i + 1), ar: stripBasmala(n, i + 1, text) })), fromCache: true };
    if (n === 1) return { ayahs: FATIHA.map((a) => ({ n: a.n, global: a.n, ar: a.ar, meal: translation?.startsWith('tr.') ? a.tr : undefined })), fromCache: true };
    throw e;
  }
}

/** Tecvidli Arapça metin (alquran.cloud quran-tajweed): âyet başına işaretli metin; çevrimdışı pakette varsa oradan. */
export async function getSurahTajweed(n: number): Promise<string[]> {
  const off = offlineSurah(n, ['quran-tajweed']);
  if (off?.['quran-tajweed']) return off['quran-tajweed'];
  const r = await cachedJson<{ data: { ayahs: { text: string }[] } }>(`quran:tajweed:${n}`, `${API}/surah/${n}/quran-tajweed`, 90 * DAY,
    (d) => ({ data: { ayahs: d.data.ayahs.map((a) => ({ text: a.text })) } }));
  return r.data.data.ayahs.map((a) => a.text);
}

/** Mushaf sayfasındaki bir âyet: metin besmeleyle birlikte (sayfa çizimi ayırır); tecvidde işaretli metin */
export type PageAyah = { s: number; a: number; text: string };
/**
 * Mushaf sayfası (Medine düzeni, 1–604): âyetler ve (ağdan geldiyse) sûrelerin Arapça adları. Çevrimdışı paket varsa
 * oradan (ağ gerekmez), yoksa alquran.cloud /page uç noktası; sayfa cihazda saklanır.
 */
export async function getPageText(page: number, tajweed = false): Promise<{ ayahs: PageAyah[]; names: Record<number, string> }> {
  const ed = tajweed ? 'quran-tajweed' : 'quran-uthmani';
  const list = pageAyahs(page);
  const off: Record<number, string[]> = {};
  let offline = true;
  for (const s of new Set(list.map(([s]) => s))) {
    const o = offlineSurah(s, [ed]);
    if (!o?.[ed]) { offline = false; break; }
    off[s] = o[ed];
  }
  if (offline) return { ayahs: list.map(([s, a]) => ({ s, a, text: off[s][a - 1] ?? '' })), names: {} };
  const r = await cachedJson<PageRes>(`quran:page:${page}:${ed}`, `${API}/page/${page}/${ed}`, 90 * DAY, slimPage);
  const names: Record<number, string> = {};
  const ayahs = r.data.data.ayahs.map((x) => {
    names[x.surah.number] = x.surah.name;
    return { s: x.surah.number, a: x.numberInSurah, text: x.text };
  });
  return { ayahs, names };
}

/** Sûrenin ayet ayet ses adresleri (kâri ya da sesli meal). */
export async function getSurahAudio(n: number, edition: string): Promise<string[]> {
  const r = await cachedJson<AudioRes>(`quran:audio:${n}:${edition}`, `${API}/surah/${n}/${edition}`, 90 * DAY, slimAudio);
  return r.data.data.ayahs.map((a) => a.audio ?? a.audioSecondary?.[0] ?? '');
}

/** Bir ayet aralığı (dua kütüphanesi için) — sûre önbelleğini kullanır. */
export async function getAyahRange(s: number, from: number, to: number, translation: string | null, translit: string | null) {
  const { ayahs } = await getSurahText(s, translation, translit);
  return ayahs.filter((a) => a.n >= from && a.n <= to);
}
