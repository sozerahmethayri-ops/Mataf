// Dinî kaynak adlarının İngilizce ve Arapçası: "Buhârî, 1751" → "Bukhari, 1751" / "البخاري، 1751". Kaynaklar veride Türkçe
// yazılıdır; ekranlar refText ile gösterir (önceden Arapça ve İngilizce arayüzde de Türkçe görünüyordu, 0.28.0).
// Yeni bir kaynak eklenince buraya da eklenir; scripts/check-logic.ts çevrilmemiş ad kalmadığını denetler.
import type { Lang } from '@/i18n/strings';

/** [Türkçe, İngilizce, Arapça]; uzun ifadeler önce (kısa ad uzun ifadenin içinde geçebilir) */
const PHRASES: [string, string, string][] = [
  // Umre ve hac rehberinin dayanakları
  ['Diyanet Fetva Kurulu: Akabe cemresinin izdiham nedeniyle geciktirilmesi', 'Diyanet Fatwa Council: delaying al-Aqabah because of crowding', 'لجنة الفتوى في رئاسة الشؤون الدينية التركية: تأخير جمرة العقبة بسبب الزحام'],
  ['Diyanet Fetva Kurulu (Akabe cemresi ve izdiham)', 'Diyanet Fatwa Council (al-Aqabah and crowding)', 'لجنة الفتوى في رئاسة الشؤون الدينية التركية (جمرة العقبة والزحام)'],
  ['Diyanet İşleri Başkanlığı, Hac İlmihali (DİB Yayınları)', 'Diyanet (Türkiye), Hajj Manual', 'رئاسة الشؤون الدينية التركية، دليل الحج'],
  ['Diyanet İşleri Başkanlığı, İslam İlmihali I', 'Diyanet (Türkiye), Manual of Islam, vol. 1', 'رئاسة الشؤون الدينية التركية، دليل الإسلام، ج 1'],
  ['Diyanet İslam İlmihali I (özel hâldeki kadınlar)', 'Diyanet, Manual of Islam, vol. 1 (women in menses)', 'رئاسة الشؤون الدينية التركية، دليل الإسلام، ج 1 (أحكام الحائض)'],
  ['TDV İslâm Ansiklopedisi', 'TDV Encyclopaedia of Islam', 'موسوعة الإسلام لوقف الديانة التركي'],
  ['“Vakfe”', '“Vakfe” (standing)', '«الوقوف»'],
  ['“Cemre”', '“Cemre” (Jamarat)', '«الجمرات»'],
  ['Ziyaret tavafı (vakti); Hacda kadınlar', 'Tawaf al-Ifadah (its time); Women in Hajj', 'طواف الإفاضة (وقته)؛ المرأة في الحج'],
  ['Veda tavafı', 'Farewell tawaf', 'طواف الوداع'],
  ['Temettu haccının yapılışı', 'How tamattu‘ is performed', 'صفة حج التمتع'],
  ['Müzdelife vakfesi; Taşların toplanması', 'Standing at Muzdalifah; Collecting pebbles', 'الوقوف بمزدلفة؛ جمع الحصى'],
  ['Haccın sünnetleri (kudüm tavafı), Tavaf çeşitleri', 'Sunnahs of Hajj (arrival tawaf); Kinds of tawaf', 'سنن الحج (طواف القدوم)؛ أنواع الطواف'],
  ['Haccın sünnetleri', 'Sunnahs of Hajj', 'سنن الحج'],
  ['Cemrelere taş atma; Hedy; Tıraş; Tertip; Tehallül', 'Stoning the Jamarat; Sacrifice; Haircut; Order; Leaving ihram', 'رمي الجمرات؛ الهدي؛ الحلق؛ الترتيب؛ التحلل'],
  ['Cemrelere taş atma (2.–4. günler, sayı, kaza, vekâlet)', 'Stoning the Jamarat (days 2–4, number, make-up, proxy)', 'رمي الجمرات (الأيام 2–4، العدد، القضاء، التوكيل)'],
  ['Arafat vakfesi (rüknü, şartları, vacibi, sünnetleri)', 'Standing at Arafat (pillar, conditions, wajib, sunnahs)', 'الوقوف بعرفة (ركنه وشروطه وواجبه وسننه)'],
  ['(Arefe duası)', '(du‘a of Arafah)', '(دعاء عرفة)'],
  ['Hadis: ', 'Hadith: ', 'الحديث: '],
  ['(telbiye)', '(talbiyah)', '(التلبية)'],
  ['(cemrelerde tekbir ve dua)', '(takbir and du‘a at the Jamarat)', '(التكبير والدعاء عند الجمرات)'],
  ['Kur’an: ', 'Quran: ', 'القرآن: '],
  // Dua ve zikir kaynakları
  ['Hanefîlerde tercih edilen görüş (Ebû Yûsuf ve İmam Muhammed): 23 vakit, vacip · Diyanet', 'Preferred Hanafi view (Abu Yusuf and Imam Muhammad): 23 prayers, wajib · Diyanet', 'القول المختار عند الحنفية (أبو يوسف ومحمد): 23 صلاة، واجب · رئاسة الشؤون الدينية التركية'],
  ['(tekbir) · besmele: İbn Ömer’in uygulaması (Beyhakî)', '(takbir) · basmala: practice of Ibn Umar (al-Bayhaqi)', '(التكبير) · البسملة: من فعل ابن عمر (البيهقي)'],
  ['İbn Mes’ûd ve İbn Ömer’in sa’yde okuduğu (İbn Ebî Şeybe, Musannef) — sahabe uygulaması', 'Said by Ibn Mas‘ud and Ibn Umar during sa‘y (Ibn Abi Shaybah, al-Musannaf): practice of the Companions', 'كان ابن مسعود وابن عمر يقولانه في السعي (ابن أبي شيبة، المصنف): من عمل الصحابة'],
  ['Her taşta tekbir', 'Takbir with every pebble', 'التكبير مع كل حصاة'],
  ['son kısım', 'last part', 'الجزء الأخير'],
  ['Bed\'ü\'l-vahy', 'Revelation', 'بدء الوحي'],
  ['Îmân', 'Faith', 'الإيمان'],
  ['Nesâî, es-Sünenü’l-kübrâ', 'al-Nasa’i, al-Sunan al-Kubra', 'النسائي، السنن الكبرى'],
  ['Buhârî', 'Bukhari', 'البخاري'],
  ['Müslim', 'Muslim', 'مسلم'],
  ['Ebû Dâvûd', 'Abu Dawud', 'أبو داود'],
  ['Tirmizî', 'Tirmidhi', 'الترمذي'],
  ['İbn Mâce', 'Ibn Majah', 'ابن ماجه'],
  ['Zuhruf', 'al-Zukhruf', 'الزخرف'],
  ['Bakara', 'al-Baqarah', 'البقرة'],
];

/** Kaynağı arayüz diliyle yazar; Türkçede olduğu gibi. */
export function refText(ref: string, lang: Lang): string {
  if (lang === 'tr') return ref;
  let s = ref;
  for (const [tr, en, ar] of PHRASES) s = s.split(tr).join(lang === 'en' ? en : ar);
  return lang === 'ar' ? s.replace(/,/g, '،').replace(/;/g, '؛') : s;
}
