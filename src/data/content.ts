// Uygulama içi sabit içerikler. Kaynaklar ve doğrulama notları docs/VERI-KAYNAKLARI.md'de.
import type { ML } from './sites';

// ── Ravza ziyareti (saatler: Suudi Basın Ajansı, 20 Ekim 2026; elle güncellenir) ──
const FAJR: ML = { tr: 'sabah namazı', en: 'Fajr', ar: 'الفجر' };
const ISHA: ML = { tr: 'yatsı', en: 'Isha', ar: 'العشاء' };
/** Aralık: saat ya da vakit adı, [başlangıç, bitiş] */
export type Slot = [string | ML, string | ML];
export const RAWDAH: {
  source: ML; tourUrl: string; nusukUrl: string; insideMinutes: number; reissueDays: number; entry: ML;
  hours: Record<'men' | 'women', { satThu: Slot[]; fri: Slot[] }>; steps: ML[];
} = {
  source: { tr: 'Suudi Basın Ajansı, 20 Ekim 2026', en: 'Saudi Press Agency, 20 October 2026', ar: 'وكالة الأنباء السعودية، 20 أكتوبر 2026' },
  tourUrl: 'https://vr.qurancomplex.gov.sa/msq/',
  nusukUrl: 'https://www.nusuk.sa/',
  insideMinutes: 20,
  reissueDays: 365,
  entry: { tr: 'Güney avlusu, Bab Mekke (37) önü', en: 'Southern courtyard, in front of Makkah Gate (37)', ar: 'الساحة الجنوبية أمام باب مكة (37)' },
  hours: {
    men: { satThu: [['02:00', FAJR], ['11:20', ISHA]], fri: [['02:00', FAJR], ['09:00', ISHA]] },
    women: { satThu: [[FAJR, '11:00'], [ISHA, '02:00']], fri: [[FAJR, '09:00'], [ISHA, '02:00']] },
  },
  steps: [
    { tr: 'Güney avlusunda, Bab Mekke (37) önünde izin kontrolü', en: 'Permit check in the southern courtyard, in front of Makkah Gate (37)', ar: 'التحقق من التصريح في الساحة الجنوبية أمام باب مكة (37)' },
    { tr: 'Görevlinin işaretiyle Ravza’ya giriş', en: 'Enter the Rawdah when the staff signal', ar: 'الدخول إلى الروضة بإشارة الموظف' },
    { tr: 'Yeşil halıda iki rekât namaz ve dua (20 dakika)', en: 'Two rak‘ahs and du‘a on the green carpet (20 minutes)', ar: 'صلاة ركعتين والدعاء على السجاد الأخضر (20 دقيقة)' },
    { tr: 'Muvâcehe-i Şerîfe önünde selam', en: 'Greeting at the Noble Facing (al-Muwajahah)', ar: 'السلام أمام المواجهة الشريفة' },
    { tr: 'Çıkış: Bab el-Bakî (41)', en: 'Exit: Bab al-Baqi (41)', ar: 'الخروج من باب البقيع (41)' },
  ],
};

// ── Veri kaynakları ekranı ──
export type Source = { id: string; title: ML; meta: ML };
export const SOURCES: Source[] = [
  { id: 'gates', title: { tr: 'Kapıların yeri ve numarası', en: 'Gate locations and numbers', ar: 'مواقع الأبواب وأرقامها' },
    meta: { tr: 'OpenStreetMap; Mekke’nin ana kapı numaraları Genel Kurum’un 2025 duyurusundan', en: 'OpenStreetMap; the main gate numbers in Makkah from the Authority’s 2025 announcement', ar: 'OpenStreetMap؛ وأرقام أبواب مكة الرئيسية من إعلان الهيئة العامة عام 2025' } },
  { id: 'services', title: { tr: 'Tuvalet, asansör, sağlık ve yardım noktaları', en: 'Toilets, lifts, health and help points', ar: 'دورات المياه والمصاعد ونقاط الصحة والإرشاد' },
    meta: { tr: 'OpenStreetMap, 28 Aralık 2026', en: 'OpenStreetMap, 28 December 2026', ar: 'OpenStreetMap، 28 ديسمبر 2026' } },
  { id: 'map', title: { tr: 'Haritalar', en: 'Maps', ar: 'الخرائط' },
    meta: { tr: 'OpenFreeMap, OpenMapTiles, OpenStreetMap; 3D Harem çizimi OpenStreetMap bina verisinden', en: 'OpenFreeMap, OpenMapTiles, OpenStreetMap; the 3D Haram view is drawn from OpenStreetMap building data', ar: 'OpenFreeMap وOpenMapTiles وOpenStreetMap؛ ومشهد الحرم ثلاثي الأبعاد من بيانات مباني OpenStreetMap' } },
  { id: 'places', title: { tr: 'Otel, adres ve cami araması', en: 'Hotel, address and mosque search', ar: 'البحث عن الفنادق والعناوين والمساجد' },
    meta: { tr: 'Photon (OpenStreetMap)', en: 'Photon (OpenStreetMap)', ar: 'Photon (OpenStreetMap)' } },
  { id: 'routes', title: { tr: 'Yol tarifi ve toplu taşıma', en: 'Directions and public transport', ar: 'الاتجاهات والنقل العام' },
    meta: { tr: 'Yürüme ve araç: OSRM. Toplu taşıma: Transitous; Mekke otobüsleri, İstanbul raylı sistemi ve vapurları OpenStreetMap’ten', en: 'Walking and driving: OSRM. Public transport: Transitous; Makkah buses, Istanbul rail and ferries from OpenStreetMap', ar: 'المشي والسيارة: OSRM. النقل العام: Transitous؛ وحافلات مكة وقطارات إسطنبول وعبّاراتها من OpenStreetMap' } },
  { id: 'prayer', title: { tr: 'Namaz vakitleri', en: 'Prayer times', ar: 'مواقيت الصلاة' },
    meta: { tr: 'Telefonda hesaplanır; hesap yöntemi Ayarlar’da yazar', en: 'Calculated on the phone; the method is shown in Settings', ar: 'تُحسب على الهاتف؛ وطريقة الحساب مذكورة في الإعدادات' } },
  { id: 'cities', title: { tr: 'Şehir listesi', en: 'City list', ar: 'قائمة المدن' },
    meta: { tr: 'OpenStreetMap, 29 Aralık 2026', en: 'OpenStreetMap, 29 December 2026', ar: 'OpenStreetMap، 29 ديسمبر 2026' } },
  { id: 'quran', title: { tr: 'Kur’an metni, mealler ve ses', en: 'Quran text, translations and audio', ar: 'نص القرآن والترجمات والتلاوات' },
    meta: { tr: 'alquran.cloud (metin: Tanzil); açtığınız sûreler telefonda saklanır', en: 'alquran.cloud (text: Tanzil); the surahs you open are kept on the phone', ar: 'alquran.cloud (النص: Tanzil)؛ وتُحفظ السور التي تفتحها على الهاتف' } },
  { id: 'tafsir', title: { tr: 'Tefsirler', en: 'Tafsirs', ar: 'التفاسير' },
    meta: { tr: 'spa5k/tafsir_api', en: 'spa5k/tafsir_api', ar: 'spa5k/tafsir_api' } },
  { id: 'hadith', title: { tr: 'Sahîh-i Buhârî', en: 'Sahih al-Bukhari', ar: 'صحيح البخاري' },
    meta: { tr: 'fawazahmed0/hadith-api (açık veri); açtığınız bölümler telefonda saklanır', en: 'fawazahmed0/hadith-api (open data); the books you open are kept on the phone', ar: 'fawazahmed0/hadith-api (بيانات مفتوحة)؛ وتُحفظ الكتب التي تفتحها على الهاتف' } },
  { id: 'duas', title: { tr: 'Dualar ve zikirler', en: 'Du‘as and dhikr', ar: 'الأدعية والأذكار' },
    meta: { tr: 'Kur’an ve hadis (sunnah.com numaraları); her duanın altında kaynağı yazar', en: 'Quran and hadith (sunnah.com numbering); each du‘a shows its source', ar: 'القرآن والحديث (بترقيم sunnah.com)؛ والمصدر مكتوب تحت كل دعاء' } },
  { id: 'fiqh', title: { tr: 'Umre ve hac rehberleri', en: 'Umrah and Hajj guides', ar: 'أدلة العمرة والحج' },
    meta: { tr: 'Diyanet Hac İlmihali (Hanefî), TDV İslâm Ansiklopedisi; her adımda dayanağı yazar', en: 'Diyanet Hajj Manual (Hanafi), TDV Encyclopaedia of Islam; each step shows its basis', ar: 'دليل الحج لرئاسة الشؤون الدينية التركية (المذهب الحنفي) وموسوعة الإسلام؛ والمستند مكتوب في كل خطوة' } },
  { id: 'travelprayer', title: { tr: 'Yolculukta namaz, cenaze namazı ve kerahat vakitleri', en: 'Prayer on the journey, funeral prayer and disliked times', ar: 'الصلاة في السفر وصلاة الجنازة وأوقات الكراهة' },
    meta: { tr: 'Diyanet Din İşleri Yüksek Kurulu (Hanefî); fetvaların bağlantısı ekranda', en: 'Diyanet High Board of Religious Affairs (Hanafi); links to the rulings are on the screen', ar: 'المجلس الأعلى للشؤون الدينية في تركيا (المذهب الحنفي)؛ وروابط الفتاوى على الشاشة' } },
  { id: 'hacsites', title: { tr: 'Hac yerleri ve sınırlar', en: 'Hajj sites and boundaries', ar: 'المشاعر والحدود' },
    meta: { tr: 'OpenStreetMap, 26 Kasım 2026; Arafat, Mina ve Harem sınırları yaklaşıktır', en: 'OpenStreetMap, 26 November 2026; the Arafat, Mina and Haram boundaries are approximate', ar: 'OpenStreetMap، 26 نوفمبر 2026؛ وحدود عرفات ومنى والحرم تقريبية' } },
  { id: 'rawdah', title: { tr: 'Ravza ziyaret saatleri', en: 'Rawdah visiting hours', ar: 'أوقات زيارة الروضة' }, meta: RAWDAH.source },
  { id: 'landmarks', title: { tr: 'İslam eserlerinin fotoğraf ve çizimleri', en: 'Photos and drawings of Islamic landmarks', ar: 'صور المعالم الإسلامية ورسومها' },
    meta: { tr: 'Fotoğraflar: Wikimedia Commons (çeken ve lisans yanında yazar). Ana sayfadaki çizimler bu fotoğraflardan uyarlandı ve aynı lisansla paylaşılır. Bilgiler: Wikidata (CC0)', en: 'Photos: Wikimedia Commons (photographer and licence shown beside each). The home screen drawings are adapted from these photos and shared under the same licence. Facts: Wikidata (CC0)', ar: 'الصور من ويكيميديا كومنز (المصور والترخيص بجانب كل صورة). ورسوم الصفحة الرئيسية مقتبسة منها ومتاحة بالترخيص نفسه. والمعلومات من ويكي بيانات (CC0)' } },
  { id: 'fonts', title: { tr: 'Başlık yazıları', en: 'Heading typefaces', ar: 'خطوط العناوين' },
    meta: { tr: 'Türkçe ve İngilizcede Charm (Cadson Demak), Arapçada Aref Ruqaa; SIL Open Font License 1.1', en: 'Charm (Cadson Demak) for Turkish and English, Aref Ruqaa for Arabic; SIL Open Font License 1.1', ar: 'Charm (Cadson Demak) للتركية والإنجليزية، وعارف رقعة للعربية؛ SIL Open Font License 1.1' } },
];
