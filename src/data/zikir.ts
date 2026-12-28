// Zikirmatik'in hazır zikirleri ve namaz sonrası tesbihat. Arapça yazılış, okunuş (Türkçe/İngilizce) ve anlam.
// Tesbihat sırası Müslim, 597'ye göre: 33 Sübhânallah, 33 Elhamdülillâh, 33 Allâhu ekber ve yüzüncüde kelime-i tevhid
// (Dualar'daki "Namazdan sonra" bölümüyle aynı; 0.28.0'a kadar burada 33-33-34'tü).
import type { ML } from './sites';

export type Dhikr = {
  id: string;
  /** Harekeli Arapça; kullanıcının eklediği zikirde boş */
  ar: string;
  /** Arayüz diliyle ad: Türkçe ve İngilizce okunuş, Arapçada harekesiz yazılış */
  name: ML;
  mean: { tr: string; en: string };
  target: number;
};

export const DHIKRS: Dhikr[] = [
  { id: 'subhanallah', ar: 'سُبْحَانَ ٱللَّٰهِ', name: { tr: 'Sübhânallah', en: 'Subhan Allah', ar: 'سبحان الله' }, mean: { tr: 'Allah her türlü eksiklikten münezzehtir', en: 'Glory be to Allah' }, target: 33 },
  { id: 'elhamdulillah', ar: 'ٱلْحَمْدُ لِلَّٰهِ', name: { tr: 'Elhamdülillâh', en: 'Alhamdulillah', ar: 'الحمد لله' }, mean: { tr: 'Hamd Allah’a mahsustur', en: 'All praise is due to Allah' }, target: 33 },
  { id: 'allahuekber', ar: 'ٱللَّٰهُ أَكْبَرُ', name: { tr: 'Allâhu ekber', en: 'Allahu Akbar', ar: 'الله أكبر' }, mean: { tr: 'Allah en büyüktür', en: 'Allah is the Greatest' }, target: 33 },
  { id: 'tevhid', ar: 'لَا إِلَٰهَ إِلَّا ٱللَّٰهُ', name: { tr: 'Lâ ilâhe illallâh', en: 'La ilaha illa Allah', ar: 'لا إله إلا الله' }, mean: { tr: 'Allah’tan başka ilâh yoktur', en: 'There is no god but Allah' }, target: 100 },
  { id: 'istigfar', ar: 'أَسْتَغْفِرُ ٱللَّٰهَ', name: { tr: 'Estağfirullâh', en: 'Astaghfirullah', ar: 'أستغفر الله' }, mean: { tr: 'Allah’tan bağışlanma dilerim', en: 'I seek Allah’s forgiveness' }, target: 100 },
  { id: 'salavat', ar: 'ٱللَّٰهُمَّ صَلِّ عَلَىٰ مُحَمَّدٍ', name: { tr: 'Allâhümme salli alâ Muhammed', en: 'Allahumma salli ala Muhammad', ar: 'اللهم صل على محمد' }, mean: { tr: 'Allah’ım, Muhammed’e salât eyle', en: 'O Allah, send blessings upon Muhammad' }, target: 100 },
  { id: 'subhanallahibihamdihi', ar: 'سُبْحَانَ ٱللَّٰهِ وَبِحَمْدِهِ', name: { tr: 'Sübhânallâhi ve bihamdihî', en: 'Subhan Allahi wa bihamdihi', ar: 'سبحان الله وبحمده' }, mean: { tr: 'Allah’ı hamdiyle tesbih ederim', en: 'Glory and praise be to Allah' }, target: 100 },
  { id: 'hawqala', ar: 'لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِٱللَّٰهِ', name: { tr: 'Lâ havle velâ kuvvete illâ billâh', en: 'La hawla wa la quwwata illa billah', ar: 'لا حول ولا قوة إلا بالله' }, mean: { tr: 'Güç ve kuvvet ancak Allah’tandır', en: 'There is no power except with Allah' }, target: 100 },
];

export const TESBIHAT_REF = 'Müslim, 597';
/** Defterde ve sayaçta tesbihatın kimliği */
export const TESBIHAT_ID = 'tesbihat';
export const TESBIHAT_TOTAL = 100;
const step = (i: number) => DHIKRS[i];

/**
 * Tesbihatta kaçıncı zikirde olunduğu: `n` toplam dokunuş (0–100). İlk üçü 33'er, dördüncüsü bir kez okunan kelime-i
 * tevhid (`last`; metni Dualar'daki "Namazdan sonra" maddesinden). 100'de tesbihat biter.
 */
export function tesbihatAt(n: number): { step: number; dhikr: Dhikr | null; count: number; target: number } {
  const s = Math.min(3, Math.floor(Math.max(0, n) / 33));
  return s < 3 ? { step: s, dhikr: step(s), count: n - s * 33, target: 33 } : { step: 3, dhikr: null, count: Math.min(1, n - 99), target: 1 };
}
