// İslam eserleri (0.26.0, proje sahibinin isteği): ana sayfanın üstünde konuma göre yakındaki yapının gerçek
// fotoğrafı (gündüz ve gece), dokununca hikâyesi (/yapi/[id]). Fotoğraflar Wikimedia Commons'tan; her kayıtta çekeni
// ve lisansı yazar, ekranda atıf görünür. Konum ve yapım yılı Wikidata'dan (CC0); hikâyeler genel kaynaklardan
// derlendi, âyet ve hadis numaraları yanlarında (hadis: sunnah.com numarası). Adresler upload.wikimedia.org'daki
// 960 px kopyalardır; Mekke ve Medine'dekiler ayrıca uygulamaya gömülü (data/landmarkAssets.ts). Yeni yapı eklerken
// kaynak ve lisans kuralları docs/VERI-KAYNAKLARI.md'de. React'sız; scripts/check-logic.ts'te test edilir.
import type { ML } from './sites';

export type CountryCode = 'TR' | 'SA' | 'PS' | 'SY' | 'EG' | 'ES' | 'AE' | 'PK' | 'MA' | 'IR' | 'UZ' | 'BA' | 'DE' | 'ID' | 'RU' | 'TN' | 'ML';
export const COUNTRIES: Record<CountryCode, ML> = {
  TR: { tr: 'Türkiye', en: 'Türkiye', ar: 'تركيا' },
  SA: { tr: 'Suudi Arabistan', en: 'Saudi Arabia', ar: 'السعودية' },
  PS: { tr: 'Filistin', en: 'Palestine', ar: 'فلسطين' },
  SY: { tr: 'Suriye', en: 'Syria', ar: 'سوريا' },
  EG: { tr: 'Mısır', en: 'Egypt', ar: 'مصر' },
  ES: { tr: 'İspanya', en: 'Spain', ar: 'إسبانيا' },
  AE: { tr: 'Birleşik Arap Emirlikleri', en: 'United Arab Emirates', ar: 'الإمارات' },
  PK: { tr: 'Pakistan', en: 'Pakistan', ar: 'باكستان' },
  MA: { tr: 'Fas', en: 'Morocco', ar: 'المغرب' },
  IR: { tr: 'İran', en: 'Iran', ar: 'إيران' },
  UZ: { tr: 'Özbekistan', en: 'Uzbekistan', ar: 'أوزبكستان' },
  BA: { tr: 'Bosna-Hersek', en: 'Bosnia and Herzegovina', ar: 'البوسنة والهرسك' },
  DE: { tr: 'Almanya', en: 'Germany', ar: 'ألمانيا' },
  ID: { tr: 'Endonezya', en: 'Indonesia', ar: 'إندونيسيا' },
  RU: { tr: 'Rusya (Tataristan)', en: 'Russia (Tatarstan)', ar: 'روسيا (تتارستان)' },
  TN: { tr: 'Tunus', en: 'Tunisia', ar: 'تونس' },
  ML: { tr: 'Mali', en: 'Mali', ar: 'مالي' },
};

export type LandmarkPhoto = {
  /** Commons dosya adı (sayfası: commons.wikimedia.org/wiki/File:…) */
  file: string;
  /** Çeken (kamu malı ve adı bilinmeyende boş) */
  artist: string;
  license: string;
  licenseUrl: string;
  /** 960 px kopya */
  url: string;
};

export type Landmark = {
  id: string;
  /** Wikidata öğesi */
  qid: string;
  country: CountryCode;
  lat: number;
  lng: number;
  /** Yol tarifinin götürdüğü yer, yapının kendisi değilse (dağın eteği) */
  start?: { lat: number; lng: number };
  name: ML;
  city: ML;
  /** Yapım yılı ya da aralığı */
  built?: string;
  /** Mimar */
  by?: ML;
  story: ML;
  day: LandmarkPhoto;
  night?: LandmarkPhoto;
};

export const LANDMARKS: Landmark[] = [
  {
    id: 'haram', qid: 'Q428858', country: 'SA', lat: 21.4225, lng: 39.8262,
    name: { tr: 'Mescid-i Haram', en: 'Masjid al-Haram', ar: 'المسجد الحرام' },
    city: { tr: 'Mekke', en: 'Makkah', ar: 'مكة المكرمة' },
    story: {
      tr: 'Mescid-i Haram, yeryüzünde Allah’a ibadet için kurulan ilk ev olan Kâbe’yi çevreler (Âl-i İmrân 96); Kur’an’a göre Kâbe’nin temellerini Hz. İbrâhim ile oğlu Hz. İsmâil yükseltti (Bakara 127). Müslümanlar dünyanın her yerinden namazda buraya yönelir. Hac ve umrede tavaf Kâbe’nin çevresinde, sa’y Safâ ile Merve arasında yapılır.',
      en: 'Masjid al-Haram surrounds the Kaaba, the first house established on earth for the worship of Allah (Al Imran 3:96); according to the Quran, Ibrahim and his son Ismail raised its foundations (al-Baqarah 2:127). Muslims everywhere face it in prayer. In Hajj and Umrah, tawaf is performed around the Kaaba and sa‘y between Safa and Marwah.',
      ar: 'يحيط المسجد الحرام بالكعبة المشرفة، أول بيت وُضع للناس لعبادة الله (آل عمران 96)، وقد رفع إبراهيم وابنه إسماعيل عليهما السلام قواعدها كما أخبر القرآن (البقرة 127). يتجه إليه المسلمون في صلاتهم من كل مكان، وفيه يكون الطواف حول الكعبة والسعي بين الصفا والمروة في الحج والعمرة.',
    },
    day: { file: 'Kaaba, Never still.jpg', artist: 'omar_chatriwala', license: 'CC BY 2.0', licenseUrl: 'https://creativecommons.org/licenses/by/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f7/Kaaba%2C_Never_still.jpg/960px-Kaaba%2C_Never_still.jpg' },
    night: { file: 'Masjid al-Haram, Tawaf 20092012 1130PM (8008466944).jpg', artist: 'Basheer Olakara', license: 'CC BY 2.0', licenseUrl: 'https://creativecommons.org/licenses/by/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/c1/Masjid_al-Haram%2C_Tawaf_20092012_1130PM_%288008466944%29.jpg/960px-Masjid_al-Haram%2C_Tawaf_20092012_1130PM_%288008466944%29.jpg' },
  },
  {
    id: 'nur', qid: 'Q1033157', country: 'SA', lat: 21.4581, lng: 39.8614,
    start: { lat: 21.4575, lng: 39.868725 }, // Hira'ya çıkan yolun başı (OSM)
    name: { tr: 'Nur Dağı ve Hira Mağarası', en: 'Jabal al-Nour and the Cave of Hira', ar: 'جبل النور وغار حراء' },
    city: { tr: 'Mekke', en: 'Makkah', ar: 'مكة المكرمة' },
    story: {
      tr: 'Peygamberimiz, Mekke’nin kuzeydoğusundaki Nur Dağı’nın tepesine yakın Hira Mağarası’nda inzivaya çekilirdi. İlk vahiy, Alak sûresinin ilk beş âyeti, 610 yılında burada indi. Mağaraya tırmanış yaklaşık bir saat sürer ve yaşlılar için zordur; serin saatlerde, yanınıza su alarak ve sağlam ayakkabıyla çıkın.',
      en: 'The Prophet ﷺ used to retreat to the Cave of Hira, near the top of Jabal al-Nour north-east of Makkah. The first revelation, the first five verses of Surah al-Alaq, came here in 610. The climb takes about an hour and is hard for the elderly; go in the cool hours, with water and sturdy shoes.',
      ar: 'كان النبي ﷺ يتعبد في غار حراء قرب قمة جبل النور شمال شرق مكة، وفيه نزل أول الوحي، الآيات الخمس الأولى من سورة العلق، عام 610. يستغرق الصعود نحو ساعة وهو شاق على كبار السن؛ فاصعد في الساعات الباردة ومعك ماء وحذاء متين.',
    },
    day: { file: 'Jabal Nur.JPG', artist: 'Adiput', license: 'Public domain', licenseUrl: '',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/95/Jabal_Nur.JPG/960px-Jabal_Nur.JPG' },
  },
  {
    id: 'nebevi', qid: 'Q486080', country: 'SA', lat: 24.4672, lng: 39.6111,
    name: { tr: 'Mescid-i Nebevî', en: 'The Prophet’s Mosque', ar: 'المسجد النبوي' },
    city: { tr: 'Medine', en: 'Madinah', ar: 'المدينة المنورة' },
    built: '622',
    story: {
      tr: 'Peygamberimiz, Medine’ye hicretinden sonra 622’de mescidi ashâbıyla birlikte kerpiç ve hurma kütüklerinden yaptı. Kabri, Hz. Ebû Bekir ve Hz. Ömer’in kabirleriyle birlikte Yeşil Kubbe’nin altındadır. Peygamberimiz evi ile minberi arasının cennet bahçelerinden bir bahçe olduğunu bildirdi; burası bugün Ravza diye bilinir (Buhârî, 1195).',
      en: 'After the Hijra to Madinah, in 622, the Prophet ﷺ built the mosque with his companions from mud brick and palm trunks. His grave lies beneath the Green Dome, together with those of Abu Bakr and Umar. He said that the area between his house and his pulpit is a garden among the gardens of Paradise; today it is known as the Rawdah (Bukhari, 1195).',
      ar: 'بعد الهجرة إلى المدينة عام 622 بنى النبي ﷺ المسجد مع أصحابه من اللبن وجذوع النخل. ويقع قبره الشريف تحت القبة الخضراء مع قبري أبي بكر وعمر رضي الله عنهما. وأخبر ﷺ أن ما بين بيته ومنبره روضة من رياض الجنة، وهي المعروفة اليوم بالروضة (البخاري، 1195).',
    },
    day: { file: 'Madeena masjid nabavi 12122008230.jpg', artist: 'Bluemangoa2z', license: 'Public domain', licenseUrl: '',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Madeena_masjid_nabavi_12122008230.jpg/960px-Madeena_masjid_nabavi_12122008230.jpg' },
    night: { file: 'The Enlightened City.jpg', artist: 'Omar Chatriwala', license: 'CC BY 2.0', licenseUrl: 'https://creativecommons.org/licenses/by/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/ce/The_Enlightened_City.jpg/960px-The_Enlightened_City.jpg' },
  },
  {
    id: 'kuba', qid: 'Q276569', country: 'SA', lat: 24.4392, lng: 39.6172,
    name: { tr: 'Kuba Mescidi', en: 'Quba Mosque', ar: 'مسجد قباء' },
    city: { tr: 'Medine', en: 'Madinah', ar: 'المدينة المنورة' },
    built: '622',
    story: {
      tr: 'Peygamberimiz hicrette Medine’ye girmeden önce Kuba’da konakladı ve burada İslam’ın ilk mescidini kurdu. Birçok müfessire göre Kur’an’ın ilk günden takvâ üzerine kurulduğunu söylediği mescit budur (Tevbe 108). Peygamberimiz Kuba Mescidi’nde kılınan namazın umre gibi olduğunu bildirdi (Tirmizî, 324).',
      en: 'On the Hijra, before entering Madinah, the Prophet ﷺ stayed at Quba and founded the first mosque of Islam here. Many commentators hold that it is the mosque the Quran describes as founded on piety from the first day (at-Tawbah 9:108). The Prophet ﷺ said that a prayer in Quba Mosque is like an Umrah (Tirmidhi, 324).',
      ar: 'نزل النبي ﷺ في هجرته بقباء قبل دخوله المدينة، وأسس فيها أول مسجد في الإسلام. ويرى كثير من المفسرين أنه المسجد الذي وصفه القرآن بأنه أُسس على التقوى من أول يوم (التوبة 108). وأخبر ﷺ أن الصلاة في مسجد قباء كعمرة (الترمذي، 324).',
    },
    day: { file: 'Quba Mosque from Afar (2024).jpg', artist: 'Kaliper1', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/bf/Quba_Mosque_from_Afar_%282024%29.jpg/960px-Quba_Mosque_from_Afar_%282024%29.jpg' },
  },
  {
    id: 'kibleteyn', qid: 'Q2334553', country: 'SA', lat: 24.4841, lng: 39.5789,
    name: { tr: 'Mescid-i Kıbleteyn', en: 'Masjid al-Qiblatayn', ar: 'مسجد القبلتين' },
    city: { tr: 'Medine', en: 'Madinah', ar: 'المدينة المنورة' },
    story: {
      tr: 'Adı “iki kıbleli mescit” demektir. Rivayete göre hicretin ikinci yılında burada namaz kılınırken kıblenin Kudüs’ten Kâbe’ye çevrildiğini bildiren âyet indi ve cemaat namazın içinde Kâbe’ye döndü (Bakara 144). Bugünkü bina 1980’lerde yeniden yapıldı.',
      en: 'Its name means “the mosque of the two qiblas”. According to tradition, in the second year after the Hijra, during a prayer here, the verse turning the qibla from Jerusalem to the Kaaba was revealed, and the congregation turned towards the Kaaba within the prayer (al-Baqarah 2:144). The present building dates from the 1980s.',
      ar: 'اسمه يعني مسجد القبلتين. وتروي الأخبار أنه في السنة الثانية للهجرة، وأثناء صلاة فيه، نزلت آية تحويل القبلة من بيت المقدس إلى الكعبة، فتحول المصلون إلى الكعبة وهم في صلاتهم (البقرة 144). ويعود البناء الحالي إلى ثمانينيات القرن العشرين.',
    },
    day: { file: 'Masjid al-Qiblatain.jpg', artist: 'Aiman titi', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/bc/Masjid_al-Qiblatain.jpg/960px-Masjid_al-Qiblatain.jpg' },
  },
  {
    id: 'ayasofya', qid: 'Q12506', country: 'TR', lat: 41.0084, lng: 28.9801,
    name: { tr: 'Ayasofya Camii', en: 'Hagia Sophia Grand Mosque', ar: 'جامع آيا صوفيا الكبير' },
    city: { tr: 'İstanbul', en: 'Istanbul', ar: 'إسطنبول' },
    built: '537',
    by: { tr: 'İsidoros ve Anthemios', en: 'Isidore of Miletus and Anthemius of Tralles', ar: 'إيزيدور الميليتي وأنثيميوس التراليسي' },
    story: {
      tr: 'Bizans İmparatoru Justinianus’un 537’de tamamlattığı yapı, yaklaşık bin yıl dünyanın en büyük kubbeli binası oldu. Fâtih Sultan Mehmed 1453’te İstanbul’u fethedince burada ilk cuma namazı kılındı ve yapı camiye çevrildi. 1934’te müze oldu, 2020’de yeniden cami olarak ibadete açıldı.',
      en: 'Completed in 537 under the Byzantine emperor Justinian, it was the largest domed building in the world for nearly a thousand years. After Sultan Mehmed II took Istanbul in 1453, the first Friday prayer was held here and the building became a mosque. It became a museum in 1934 and reopened as a mosque in 2020.',
      ar: 'أتمه الإمبراطور البيزنطي جستنيان عام 537، وظل قرابة ألف عام أكبر مبنى ذي قبة في العالم. وبعد أن فتح السلطان محمد الفاتح إسطنبول عام 1453 أُقيمت فيه أول صلاة جمعة وتحول إلى مسجد. صار متحفًا عام 1934، ثم أُعيد مسجدًا عام 2020.',
    },
    day: { file: 'Hagia Sophia Mars 2013.jpg', artist: 'Arild Vågen', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/Hagia_Sophia_Mars_2013.jpg/960px-Hagia_Sophia_Mars_2013.jpg' },
    night: { file: 'Hagia Sophia, view at night.jpg', artist: 'Peterkz', license: 'CC BY 4.0', licenseUrl: 'https://creativecommons.org/licenses/by/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/01/Hagia_Sophia%2C_view_at_night.jpg/960px-Hagia_Sophia%2C_view_at_night.jpg' },
  },
  {
    id: 'sultanahmet', qid: 'Q80541', country: 'TR', lat: 41.0054, lng: 28.9768,
    name: { tr: 'Sultanahmet Camii', en: 'Sultan Ahmed Mosque', ar: 'جامع السلطان أحمد' },
    city: { tr: 'İstanbul', en: 'Istanbul', ar: 'إسطنبول' },
    built: '1609–1617',
    by: { tr: 'Sedefkâr Mehmed Ağa', en: 'Sedefkar Mehmed Agha', ar: 'صدفكار محمد آغا' },
    story: {
      tr: 'Sultan I. Ahmed’in yaptırdığı cami, Mimar Sinan’ın öğrencisi Sedefkâr Mehmed Ağa’nın eseridir. Altı minaresiyle bilinir; içini süsleyen yirmi binden fazla İznik çinisinin mavi tonları yüzünden dünyada “Mavi Cami” diye anılır. Ayasofya’nın karşısında, eski Hipodrom meydanının yanında durur.',
      en: 'Commissioned by Sultan Ahmed I, it is the work of Sedefkar Mehmed Agha, a pupil of Mimar Sinan. It is known for its six minarets, and the blue tones of the more than twenty thousand Iznik tiles inside earned it the name “Blue Mosque”. It faces Hagia Sophia, beside the old Hippodrome.',
      ar: 'بناه السلطان أحمد الأول، وصممه المعمار صدفكار محمد آغا تلميذ المعمار سنان. يشتهر بمآذنه الست، ويُعرف في العالم بالجامع الأزرق لألوان أكثر من عشرين ألف قطعة من خزف إزنيك تزين داخله. يقع قبالة آيا صوفيا بجوار ساحة ميدان السباق القديم.',
    },
    day: { file: 'Exterior of Sultan Ahmed I Mosque in Istanbul, Turkey 002.jpg', artist: 'Moonik', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/Exterior_of_Sultan_Ahmed_I_Mosque_in_Istanbul%2C_Turkey_002.jpg/960px-Exterior_of_Sultan_Ahmed_I_Mosque_in_Istanbul%2C_Turkey_002.jpg' },
    night: { file: 'The Sultan Ahmed Mosque (Blue Mosque) (8290130241).jpg', artist: 'Jorge Láscar', license: 'CC BY 2.0', licenseUrl: 'https://creativecommons.org/licenses/by/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/41/The_Sultan_Ahmed_Mosque_%28Blue_Mosque%29_%288290130241%29.jpg/960px-The_Sultan_Ahmed_Mosque_%28Blue_Mosque%29_%288290130241%29.jpg' },
  },
  {
    id: 'suleymaniye', qid: 'Q178643', country: 'TR', lat: 41.0161, lng: 28.9639,
    name: { tr: 'Süleymaniye Camii', en: 'Süleymaniye Mosque', ar: 'جامع السليمانية' },
    city: { tr: 'İstanbul', en: 'Istanbul', ar: 'إسطنبول' },
    built: '1550–1557',
    by: { tr: 'Mimar Sinan', en: 'Mimar Sinan', ar: 'المعمار سنان' },
    story: {
      tr: 'Kanûnî Sultan Süleyman için Mimar Sinan’ın yaptığı külliye; cami, medreseler, darüşşifa, imaret ve hamamdan oluşur. Sinan bu eseri “kalfalık eserim” diye anardı. Kanûnî ile eşi Hürrem Sultan’ın türbeleri caminin bahçesindedir; Mimar Sinan da külliyenin hemen yanında yatar.',
      en: 'Built by Mimar Sinan for Sultan Suleiman the Magnificent, the complex includes the mosque, madrasas, a hospital, a soup kitchen and a bath. Sinan called it his “journeyman’s work”. The tombs of Suleiman and his wife Hürrem Sultan stand in its garden, and Sinan himself lies just beside the complex.',
      ar: 'بناه المعمار سنان للسلطان سليمان القانوني، ويضم المجمع الجامع والمدارس والمستشفى والمطعم الخيري والحمام. وكان سنان يعدّه عمل مرحلة الصنعة بين أعماله الكبرى. وفي حديقته ضريحا السلطان سليمان وزوجته خُرّم سلطان، ويرقد سنان نفسه بجوار المجمع.',
    },
    day: { file: 'SüleymaniyeMosqueIstanbul (cropped).jpg', artist: 'Hunanuk', license: 'CC0', licenseUrl: 'http://creativecommons.org/publicdomain/zero/1.0/deed.en',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/38/S%C3%BCleymaniyeMosqueIstanbul_%28cropped%29.jpg/960px-S%C3%BCleymaniyeMosqueIstanbul_%28cropped%29.jpg' },
  },
  {
    id: 'eyup', qid: 'Q956677', country: 'TR', lat: 41.0479, lng: 28.9338,
    name: { tr: 'Eyüp Sultan Camii', en: 'Eyüp Sultan Mosque', ar: 'جامع أبي أيوب الأنصاري' },
    city: { tr: 'İstanbul', en: 'Istanbul', ar: 'إسطنبول' },
    built: '1458',
    story: {
      tr: 'Peygamberimizi hicretten sonra Medine’de evinde misafir eden Ebû Eyyûb el-Ensârî, 7. yüzyıldaki İstanbul kuşatmasına katıldı ve surların dibinde vefat etti. Fetihten sonra Fâtih Sultan Mehmed kabrinin yanına 1458’de bu camiyi yaptırdı; bugünkü bina 1800’de III. Selim döneminde yenilendi. Osmanlı padişahları kılıç kuşanma törenini burada yapardı.',
      en: 'Abu Ayyub al-Ansari, who hosted the Prophet ﷺ in his home in Madinah after the Hijra, joined the 7th-century siege of Constantinople and died by its walls. After the conquest, Sultan Mehmed II built this mosque beside his tomb in 1458; the present building dates from 1800, under Selim III. Ottoman sultans were girded with the sword here.',
      ar: 'شارك الصحابي أبو أيوب الأنصاري، الذي استضاف النبي ﷺ في بيته بالمدينة بعد الهجرة، في حصار القسطنطينية في القرن السابع وتوفي عند أسوارها. وبعد الفتح بنى السلطان محمد الفاتح هذا الجامع بجوار قبره عام 1458، وجُدد البناء الحالي عام 1800 في عهد سليم الثالث. وكان السلاطين العثمانيون يتقلدون السيف فيه.',
    },
    day: { file: 'İstanbul 5999.jpg', artist: 'Darwinek', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/eb/%C4%B0stanbul_5999.jpg/960px-%C4%B0stanbul_5999.jpg' },
    night: { file: 'Eyüpsultan Square in Eid al-Fitr.jpg', artist: 'Kurmanbek', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/45/Ey%C3%BCpsultan_Square_in_Eid_al-Fitr.jpg/960px-Ey%C3%BCpsultan_Square_in_Eid_al-Fitr.jpg' },
  },
  {
    id: 'camlica', qid: 'Q18341384', country: 'TR', lat: 41.0272, lng: 29.0691,
    name: { tr: 'Büyük Çamlıca Camii', en: 'Çamlıca Mosque', ar: 'جامع تشامليجا الكبير' },
    city: { tr: 'İstanbul', en: 'Istanbul', ar: 'إسطنبول' },
    built: '2013–2019',
    by: { tr: 'Bahar Mızrak ve Hayriye Gül Totu', en: 'Bahar Mızrak and Hayriye Gül Totu', ar: 'بهار مزراك وخيرية غول توتو' },
    story: {
      tr: 'İstanbul’un en yüksek tepelerinden Çamlıca’da 2019’da açılan cami, Türkiye’nin en büyük camisidir. Klasik Osmanlı tarzındaki yapıyı iki kadın mimar, Bahar Mızrak ve Hayriye Gül Totu tasarladı. Altı minaresi ve müze, kütüphane ve sanat galerisi bulunan külliyesiyle Boğaz’ın pek çok yerinden görülür.',
      en: 'Opened in 2019 on Çamlıca Hill, one of the highest points of Istanbul, it is the largest mosque in Türkiye. The classical Ottoman-style building was designed by two women architects, Bahar Mızrak and Hayriye Gül Totu. With six minarets and a complex that includes a museum, a library and an art gallery, it can be seen from much of the Bosphorus.',
      ar: 'افتُتح عام 2019 على تلة تشامليجا، إحدى أعلى نقاط إسطنبول، وهو أكبر جامع في تركيا. صممت المبنى على الطراز العثماني الكلاسيكي مهندستان هما بهار مزراك وخيرية غول توتو. ويُرى بمآذنه الست ومجمعه الذي يضم متحفًا ومكتبة ومعرضًا فنيًا من أماكن كثيرة على البوسفور.',
    },
    day: { file: 'Camlica-2018-06-14.jpg', artist: 'Håkan Henriksson (Narking)', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/2a/Camlica-2018-06-14.jpg/960px-Camlica-2018-06-14.jpg' },
  },
  {
    id: 'selimiye', qid: 'Q184534', country: 'TR', lat: 41.6781, lng: 26.5594,
    name: { tr: 'Selimiye Camii', en: 'Selimiye Mosque', ar: 'جامع السليمية' },
    city: { tr: 'Edirne', en: 'Edirne', ar: 'أدرنة' },
    built: '1568–1575',
    by: { tr: 'Mimar Sinan', en: 'Mimar Sinan', ar: 'المعمار سنان' },
    story: {
      tr: 'Sultan II. Selim için yapılan cami, Mimar Sinan’ın “ustalık eserim” dediği şaheseridir; Sinan onu seksen yaşlarındayken bitirdi. Yaklaşık 31 metre çapındaki kubbesi sekiz ayağa oturur ve içeride her yerden görülür. Külliyesiyle birlikte 2011’de UNESCO Dünya Mirası Listesi’ne girdi.',
      en: 'Built for Sultan Selim II, it is the masterpiece Mimar Sinan called his “master’s work”, completed when he was around eighty. Its dome, about 31 metres across, rests on eight piers and can be seen from everywhere inside. The mosque and its complex were inscribed on the UNESCO World Heritage List in 2011.',
      ar: 'بُني للسلطان سليم الثاني، وهو التحفة التي وصفها المعمار سنان بأنها عمل الأستاذية، وأتمه وهو في نحو الثمانين من عمره. تستند قبته التي يبلغ قطرها نحو 31 مترًا إلى ثماني دعامات وتُرى من كل مكان في الداخل. وأُدرج مع مجمعه في قائمة التراث العالمي لليونسكو عام 2011.',
    },
    day: { file: 'Edirne Selimiye Mosque Exterior South side 037.jpg', artist: 'Dosseman', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f4/Edirne_Selimiye_Mosque_Exterior_South_side_037.jpg/960px-Edirne_Selimiye_Mosque_Exterior_South_side_037.jpg' },
  },
  {
    id: 'bursa-ulu', qid: 'Q32339', country: 'TR', lat: 40.1839, lng: 29.0619,
    name: { tr: 'Bursa Ulu Camii', en: 'Grand Mosque of Bursa', ar: 'الجامع الكبير في بورصة' },
    city: { tr: 'Bursa', en: 'Bursa', ar: 'بورصة' },
    built: '1396–1400',
    by: { tr: 'Ali Neccâr', en: 'Ali Neccar', ar: 'علي نجار' },
    story: {
      tr: 'Rivayete göre Yıldırım Bayezid, 1396’daki Niğbolu Savaşı’nı kazanırsa yirmi cami yaptıracağını adadı; zaferden sonra yirmi kubbeli tek bir cami yaptırdı. Ortadaki kubbenin altında, eskiden üstü açık olan bir şadırvan vardır. Duvarlarındaki yüzlerce hat levhasıyla bir hat müzesi gibidir.',
      en: 'According to tradition, Sultan Bayezid I vowed to build twenty mosques if he won the Battle of Nicopolis in 1396; after the victory he built a single mosque with twenty domes. Under the central dome, once open to the sky, stands an ablution fountain. With hundreds of calligraphic panels on its walls, it is like a museum of calligraphy.',
      ar: 'تروي الحكاية أن السلطان بايزيد الأول نذر أن يبني عشرين مسجدًا إن انتصر في معركة نيكوبوليس عام 1396، فبنى بعد النصر مسجدًا واحدًا بعشرين قبة. وتحت القبة الوسطى، التي كانت مفتوحة على السماء، نافورة للوضوء. وبمئات اللوحات الخطية على جدرانه يبدو كأنه متحف للخط العربي.',
    },
    day: { file: '71 Bursa la Grande Moschea (Edited).jpg', artist: 'Beñat Irasuegi', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/19/71_Bursa_la_Grande_Moschea_%28Edited%29.jpg/960px-71_Bursa_la_Grande_Moschea_%28Edited%29.jpg' },
  },
  {
    id: 'mevlana', qid: 'Q902957', country: 'TR', lat: 37.8706, lng: 32.5047,
    name: { tr: 'Mevlânâ Türbesi', en: 'Mevlana Mausoleum', ar: 'ضريح مولانا جلال الدين الرومي' },
    city: { tr: 'Konya', en: 'Konya', ar: 'قونية' },
    built: '1274',
    story: {
      tr: 'Mevlânâ Celâleddîn-i Rûmî 1273’te Konya’da vefat edince Selçuklular döneminde kabrinin üstüne yeşil çinili bir kubbe yapıldı. Dergâh Cumhuriyet’in ilk yıllarından beri müzedir; Mevlânâ’nın sandukası, Mesnevî yazmaları ve semâ eşyaları burada sergilenir. Her yıl 17 Aralık’taki anma törenleri binlerce ziyaretçi getirir.',
      en: 'When Mawlana Jalal al-Din Rumi died in Konya in 1273, a green-tiled dome was built over his grave under the Seljuks. The lodge has been a museum since the early years of the Republic, displaying his sarcophagus, Masnavi manuscripts and sema objects. Every year the commemoration on 17 December draws thousands of visitors.',
      ar: 'لما توفي مولانا جلال الدين الرومي في قونية عام 1273 بُنيت على قبره في العهد السلجوقي قبة خضراء مكسوة بالخزف. وصارت التكية متحفًا منذ السنوات الأولى للجمهورية، تُعرض فيه تابوته ومخطوطات المثنوي وأدوات السماع. ويجتذب إحياء ذكراه في 17 ديسمبر من كل عام آلاف الزوار.',
    },
    day: { file: 'Molavi1.JPG', artist: 'دانقولا', license: 'CC0', licenseUrl: 'http://creativecommons.org/publicdomain/zero/1.0/deed.en',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Molavi1.JPG/960px-Molavi1.JPG' },
  },
  {
    id: 'kocatepe', qid: 'Q853935', country: 'TR', lat: 39.9167, lng: 32.8606,
    name: { tr: 'Kocatepe Camii', en: 'Kocatepe Mosque', ar: 'جامع قوجه تبه' },
    city: { tr: 'Ankara', en: 'Ankara', ar: 'أنقرة' },
    built: '1967–1987',
    by: { tr: 'Hüsrev Tayla ve Fatin Uluengin', en: 'Hüsrev Tayla and Fatin Uluengin', ar: 'خسرو تايلا وفاتن أولوانغين' },
    story: {
      tr: '1957’deki yarışmayı Vedat Dalokay ile Nejat Tekelioğlu’nun modern tasarımı kazandı, ancak temeller atıldıktan sonra iş durduruldu. Bugünkü klasik Osmanlı tarzındaki cami Hüsrev Tayla ile Fatin Uluengin’in tasarımıdır; 1967’de başlayan yapım 1987’de bitti. Dört minaresi ve büyük kubbesiyle Ankara’nın simgelerinden biridir.',
      en: 'A 1957 competition was won by a modern design by Vedat Dalokay and Nejat Tekelioğlu, but work stopped after the foundations were laid. The present mosque, in classical Ottoman style, was designed by Hüsrev Tayla and Fatin Uluengin; construction began in 1967 and finished in 1987. With four minarets and a great dome, it is one of the landmarks of Ankara.',
      ar: 'فاز في مسابقة عام 1957 تصميم حديث لفدات دالوكاي ونجات تكلي أوغلو، لكن العمل توقف بعد وضع الأساسات. أما الجامع الحالي على الطراز العثماني الكلاسيكي فمن تصميم خسرو تايلا وفاتن أولوانغين، وقد بدأ بناؤه عام 1967 وانتهى عام 1987. وهو بمآذنه الأربع وقبته الكبيرة من معالم أنقرة.',
    },
    day: { file: 'Ankara asv2021-10 img40 Kocatepe Mosque.jpg', artist: 'A.Savin', license: 'FAL', licenseUrl: 'http://artlibre.org/licence/lal/en',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/6/69/Ankara_asv2021-10_img40_Kocatepe_Mosque.jpg/960px-Ankara_asv2021-10_img40_Kocatepe_Mosque.jpg' },
    night: { file: 'Mezquita Kocatepe, Ankara, Turquía, 2024-10-02, DD 29-31 HDR.jpg', artist: 'Diego Delso', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/9a/Mezquita_Kocatepe%2C_Ankara%2C_Turqu%C3%ADa%2C_2024-10-02%2C_DD_29-31_HDR.jpg/960px-Mezquita_Kocatepe%2C_Ankara%2C_Turqu%C3%ADa%2C_2024-10-02%2C_DD_29-31_HDR.jpg' },
  },
  {
    id: 'hacibayram', qid: 'Q769575', country: 'TR', lat: 39.9444, lng: 32.8578,
    name: { tr: 'Hacı Bayram Camii', en: 'Hacı Bayram Mosque', ar: 'جامع حاجي بيرم' },
    city: { tr: 'Ankara', en: 'Ankara', ar: 'أنقرة' },
    built: '1428',
    story: {
      tr: 'Mutasavvıf ve şair Hacı Bayram-ı Velî adına 1428’de yapılan cami, Ankara’nın en eski camilerindendir; Fâtih Sultan Mehmed’in hocası Akşemseddin, Hacı Bayram’ın talebesidir. Türbesi caminin yanındadır. Hemen bitişiğinde Roma döneminden kalma Augustus Tapınağı’nın duvarları durur.',
      en: 'Built in 1428 in the name of the Sufi poet Hacı Bayram Veli, it is one of the oldest mosques in Ankara; Akşemseddin, teacher of Sultan Mehmed II, was his student. His tomb stands beside the mosque. Right next to it are the walls of the Roman-era Temple of Augustus.',
      ar: 'بُني عام 1428 باسم الصوفي والشاعر حاجي بيرم ولي، وهو من أقدم جوامع أنقرة؛ وكان آق شمس الدين معلم السلطان محمد الفاتح من تلاميذه. ويقع ضريحه بجوار الجامع، وتلاصقه جدران معبد أغسطس من العهد الروماني.',
    },
    day: { file: 'Haci Bayram Mosque 02.jpg', artist: 'Bernard Gagnon', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/16/Haci_Bayram_Mosque_02.jpg/960px-Haci_Bayram_Mosque_02.jpg' },
    night: { file: 'Hacı bayram veli cami.jpg', artist: 'Uğurgüler06', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f3/Hac%C4%B1_bayram_veli_cami.jpg/960px-Hac%C4%B1_bayram_veli_cami.jpg' },
  },
  {
    id: 'divrigi', qid: 'Q581641', country: 'TR', lat: 39.3712, lng: 38.1216,
    name: { tr: 'Divriği Ulu Camii ve Darüşşifası', en: 'Great Mosque and Hospital of Divriği', ar: 'الجامع الكبير ودار الشفاء في ديفريغي' },
    city: { tr: 'Divriği, Sivas', en: 'Divriği, Sivas', ar: 'ديفريغي، سيواس' },
    built: '1228–1229',
    by: { tr: 'Ahlatlı Hürremşah', en: 'Hürremşah of Ahlat', ar: 'خرم شاه الأخلاطي' },
    story: {
      tr: 'Mengücekli Ahmed Şah ile eşi Turan Melek’in 1228’de yaptırdığı cami ve şifahane tek bir yapıdır. Taş kapılarındaki işçilik taşa işlenmiş dantel gibidir; öğleden sonra batı kapısına düşen gölge, namaz kılan bir insanın siluetine benzer. 1985’te UNESCO Dünya Mirası Listesi’ne giren ilk Türk eserlerindendir.',
      en: 'The mosque and hospital, built in 1228 by the Mengujekid ruler Ahmed Shah and his wife Turan Melek, form a single building. Its stone portals are carved like lace; in the afternoon, the shadow on the west portal looks like the silhouette of a person in prayer. In 1985 it was among the first sites in Türkiye inscribed on the UNESCO World Heritage List.',
      ar: 'بنى الحاكم المنكوجكي أحمد شاه وزوجته توران ملك الجامع ودار الشفاء عام 1228 بناءً واحدًا. نُقشت بواباته الحجرية كأنها دانتيل، وبعد الظهر يشبه الظل الساقط على البوابة الغربية هيئة إنسان يصلي. وفي عام 1985 كان من أوائل المواقع في تركيا المدرجة في قائمة التراث العالمي لليونسكو.',
    },
    day: { file: 'Divrigi complex DSCF3028.jpg', artist: 'R Prazeres', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/42/Divrigi_complex_DSCF3028.jpg/960px-Divrigi_complex_DSCF3028.jpg' },
  },
  {
    id: 'aksa', qid: 'Q12192963', country: 'PS', lat: 31.7761, lng: 35.2358,
    name: { tr: 'Mescid-i Aksâ', en: 'Al-Aqsa Mosque', ar: 'المسجد الأقصى' },
    city: { tr: 'Kudüs', en: 'Jerusalem', ar: 'القدس' },
    story: {
      tr: 'Müslümanların ilk kıblesi olan Mescid-i Aksâ, Mescid-i Haram ve Mescid-i Nebevî’den sonra üçüncü mukaddes mescittir ve Kur’an’da İsrâ olayıyla anılır (İsrâ 1). Alanın kıble yönündeki bu cami 8. yüzyılın başında Emevîler döneminde yapıldı, depremlerden sonra birçok kez yenilendi. Peygamberimiz ibadet için yolculuk yapılacak üç mescitten birinin burası olduğunu bildirdi (Buhârî, 1189).',
      en: 'The first qibla of Muslims and the third holiest mosque after Masjid al-Haram and the Prophet’s Mosque, al-Aqsa is mentioned in the Quran with the Night Journey (al-Isra 17:1). This mosque on the qibla side of the compound was built under the Umayyads in the early 8th century and rebuilt several times after earthquakes. The Prophet ﷺ said it is one of the three mosques to which one may travel for worship (Bukhari, 1189).',
      ar: 'المسجد الأقصى أولى القبلتين وثالث المساجد قداسة بعد المسجد الحرام والمسجد النبوي، وقد ذُكر في القرآن مع حادثة الإسراء (الإسراء 1). بُني هذا المسجد في الجهة القبلية من الساحة في العهد الأموي أوائل القرن الثامن، وأُعيد بناؤه مرات بعد الزلازل. وأخبر النبي ﷺ أنه أحد المساجد الثلاثة التي تُشد إليها الرحال (البخاري، 1189).',
    },
    day: { file: 'Jerusalem-2013-Temple Mount-Al-Aqsa Mosque (NE exposure).jpg', artist: 'Godot13', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Jerusalem-2013-Temple_Mount-Al-Aqsa_Mosque_%28NE_exposure%29.jpg/960px-Jerusalem-2013-Temple_Mount-Al-Aqsa_Mosque_%28NE_exposure%29.jpg' },
    night: { file: 'Jerusalem (31693253640).jpg', artist: 'Ricardo Tulio Gandelman', license: 'CC BY 2.0', licenseUrl: 'https://creativecommons.org/licenses/by/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/48/Jerusalem_%2831693253640%29.jpg/960px-Jerusalem_%2831693253640%29.jpg' },
  },
  {
    id: 'sahra', qid: 'Q172077', country: 'PS', lat: 31.778, lng: 35.2354,
    name: { tr: 'Kubbetü’s-Sahre', en: 'Dome of the Rock', ar: 'قبة الصخرة' },
    city: { tr: 'Kudüs', en: 'Jerusalem', ar: 'القدس' },
    built: '691',
    story: {
      tr: 'Emevî halifesi Abdülmelik bin Mervân’ın 691’de tamamlattığı yapı, ayakta kalan en eski İslam eserlerindendir. Mescid-i Aksâ’nın alanında, Peygamberimizin Mi’rac’a yükseldiği yer olarak bilinen kayanın üstünde durur. Dış duvarlarındaki çiniler Kanûnî Sultan Süleyman döneminde yenilendi.',
      en: 'Completed in 691 by the Umayyad caliph Abd al-Malik ibn Marwan, it is one of the oldest surviving Islamic monuments. It stands in the al-Aqsa compound, over the rock from which, according to tradition, the Prophet ﷺ ascended in the Mi‘raj. The tiles on its outer walls were renewed under Sultan Suleiman the Magnificent.',
      ar: 'أتمه الخليفة الأموي عبد الملك بن مروان عام 691، وهو من أقدم الآثار الإسلامية القائمة. يقع في ساحة المسجد الأقصى فوق الصخرة التي يُروى أن النبي ﷺ عُرج به منها إلى السماء. وجُدد الخزف على جدرانه الخارجية في عهد السلطان سليمان القانوني.',
    },
    day: { file: 'Jerusalem-2013(2)-Temple Mount-Dome of the Rock (SE exposure).jpg', artist: 'Godot13', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8b/Jerusalem-2013%282%29-Temple_Mount-Dome_of_the_Rock_%28SE_exposure%29.jpg/960px-Jerusalem-2013%282%29-Temple_Mount-Dome_of_the_Rock_%28SE_exposure%29.jpg' },
    night: { file: 'قبة الصخرة ليلا.jpg', artist: 'Aseel zm', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/fc/%D9%82%D8%A8%D8%A9_%D8%A7%D9%84%D8%B5%D8%AE%D8%B1%D8%A9_%D9%84%D9%8A%D9%84%D8%A7.jpg/960px-%D9%82%D8%A8%D8%A9_%D8%A7%D9%84%D8%B5%D8%AE%D8%B1%D8%A9_%D9%84%D9%8A%D9%84%D8%A7.jpg' },
  },
  {
    id: 'emevi', qid: 'Q183562', country: 'SY', lat: 33.5114, lng: 36.3067,
    name: { tr: 'Emevî Camii', en: 'Umayyad Mosque', ar: 'الجامع الأموي' },
    city: { tr: 'Şam', en: 'Damascus', ar: 'دمشق' },
    built: '705–715',
    story: {
      tr: 'Emevî halifesi Velîd bin Abdülmelik’in 705–715 yılları arasında yaptırdığı cami, dünyanın en eski büyük camilerindendir. Avlusundaki mozaiklerde cennet tasviri sayılan bahçeler ve köşkler vardır. İçinde Hz. Yahyâ’nın başının bulunduğuna inanılan bir makam yer alır; Selahaddin Eyyûbî’nin türbesi de caminin hemen yanındadır.',
      en: 'Built by the Umayyad caliph al-Walid ibn Abd al-Malik between 705 and 715, it is one of the oldest great mosques in the world. The mosaics in its courtyard show gardens and pavilions often read as paradise. Inside is a shrine believed to hold the head of Prophet Yahya (John), and Saladin’s tomb stands just beside the mosque.',
      ar: 'بناه الخليفة الأموي الوليد بن عبد الملك بين عامي 705 و715، وهو من أقدم المساجد الكبرى في العالم. تصور فسيفساء صحنه حدائق وقصورًا يُرى فيها وصف للجنة. وفي داخله مقام يُعتقد أنه يضم رأس النبي يحيى عليه السلام، ويقع ضريح صلاح الدين الأيوبي بجوار الجامع.',
    },
    day: { file: 'Ommayyad masjed.jpg', artist: '', license: 'Public domain', licenseUrl: '',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Ommayyad_masjed.jpg/960px-Ommayyad_masjed.jpg' },
    night: { file: 'Umayyad Mosque night.jpg', artist: 'alazaat', license: 'CC BY 2.0', licenseUrl: 'https://creativecommons.org/licenses/by/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/ee/Umayyad_Mosque_night.jpg/960px-Umayyad_Mosque_night.jpg' },
  },
  {
    id: 'ezher', qid: 'Q312342', country: 'EG', lat: 30.0457, lng: 31.2627,
    name: { tr: 'Ezher Camii', en: 'Al-Azhar Mosque', ar: 'الجامع الأزهر' },
    city: { tr: 'Kahire', en: 'Cairo', ar: 'القاهرة' },
    built: '970–972',
    story: {
      tr: 'Fâtımîlerin Kahire’yi kurduktan hemen sonra 970–972’de yaptığı cami, kısa sürede bir ilim merkezi oldu. Dünyanın en eski üniversitelerinden sayılan Ezher Üniversitesi bu camide başlayan derslerden doğdu. Farklı dönemlerden kalan beş minaresi, Kahire’nin bin yıllık mimarisini bir arada gösterir.',
      en: 'Built in 970–972 by the Fatimids soon after they founded Cairo, it quickly became a centre of learning. Al-Azhar University, counted among the oldest universities in the world, grew out of the lessons taught in this mosque. Its five minarets from different eras show a thousand years of Cairo’s architecture together.',
      ar: 'بناه الفاطميون بين عامي 970 و972 بُعيد تأسيسهم القاهرة، وسرعان ما صار مركزًا للعلم. ومن الدروس التي بدأت فيه نشأت جامعة الأزهر، إحدى أقدم جامعات العالم. وتجمع مآذنه الخمس من عصور مختلفة ألف عام من عمارة القاهرة.',
    },
    day: { file: 'Cairo - Islamic district - Al Azhar Mosque and University.JPG', artist: 'Daniel Mayer', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/b1/Cairo_-_Islamic_district_-_Al_Azhar_Mosque_and_University.JPG/960px-Cairo_-_Islamic_district_-_Al_Azhar_Mosque_and_University.JPG' },
  },
  {
    id: 'muhammedali', qid: 'Q652046', country: 'EG', lat: 30.0286, lng: 31.2597,
    name: { tr: 'Mehmed Ali Paşa Camii', en: 'Mosque of Muhammad Ali', ar: 'جامع محمد علي' },
    city: { tr: 'Kahire', en: 'Cairo', ar: 'القاهرة' },
    built: '1830–1848',
    story: {
      tr: 'Osmanlı’nın Mısır valisi Kavalalı Mehmed Ali Paşa’nın Kahire Kalesi’nde yaptırdığı cami, İstanbul’daki selâtin camilerini örnek alır. Duvarları kaymaktaşıyla kaplı olduğu için “Kaymaktaşı Camii” diye de anılır. Avlusundaki saat kulesi Fransa Kralı Louis Philippe’in hediyesidir; karşılığında Luksor’daki dikilitaş Paris’e gönderildi.',
      en: 'Built by Muhammad Ali Pasha, the Ottoman governor of Egypt, in the Cairo Citadel, it follows the imperial mosques of Istanbul. Its alabaster-clad walls give it the name “Alabaster Mosque”. The clock tower in its courtyard was a gift from King Louis-Philippe of France, given in return for the Luxor obelisk sent to Paris.',
      ar: 'بناه محمد علي باشا، والي مصر العثماني، في قلعة القاهرة على طراز الجوامع السلطانية في إسطنبول. ويُعرف بجامع المرمر لكسوة جدرانه بالألباستر. أما برج الساعة في صحنه فهدية من ملك فرنسا لويس فيليب، مقابل مسلة الأقصر التي أُرسلت إلى باريس.',
    },
    day: { file: 'Muhammad Ali Mosque 1.jpg', artist: 'kallerna', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/fc/Muhammad_Ali_Mosque_1.jpg/960px-Muhammad_Ali_Mosque_1.jpg' },
    night: { file: 'Mosque of Muhammad Ali nights.jpg', artist: 'Mohamed abdelzaher', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d5/Mosque_of_Muhammad_Ali_nights.jpg/960px-Mosque_of_Muhammad_Ali_nights.jpg' },
  },
  {
    id: 'kurtuba', qid: 'Q33200', country: 'ES', lat: 37.8789, lng: -4.7793,
    name: { tr: 'Kurtuba Camii', en: 'Great Mosque of Córdoba', ar: 'جامع قرطبة' },
    city: { tr: 'Kurtuba', en: 'Córdoba', ar: 'قرطبة' },
    built: '785',
    story: {
      tr: 'Endülüs Emevî emîri I. Abdurrahman’ın 785’te başlattığı cami, sonraki iki yüzyılda büyütülerek dünyanın en büyük camilerinden biri oldu. Kırmızı-beyaz çift kemerli yüzlerce sütunu ve süslü mihrabıyla tanınır. 1236’da Kurtuba Kastilya’nın eline geçince kiliseye çevrildi, ortasına bir katedral yapıldı; bugün de katedral olarak kullanılır.',
      en: 'Begun in 785 by the Umayyad emir Abd al-Rahman I, it was enlarged over the next two centuries into one of the largest mosques in the world. It is famous for its hundreds of columns with red-and-white double arches and its richly decorated mihrab. After Córdoba fell to Castile in 1236 it became a church, a cathedral was built in its centre, and it is still used as a cathedral today.',
      ar: 'بدأ ببنائه الأمير الأموي عبد الرحمن الداخل عام 785، ووُسّع خلال القرنين التاليين حتى صار من أكبر مساجد العالم. يشتهر بمئات الأعمدة ذات الأقواس المزدوجة بالأحمر والأبيض وبمحرابه المزخرف. وبعد سقوط قرطبة في يد قشتالة عام 1236 حُوّل إلى كنيسة وبُنيت في وسطه كاتدرائية، ولا يزال يُستعمل كاتدرائية اليوم.',
    },
    day: { file: 'Mezquita de Córdoba desde el aire (Córdoba, España).jpg', artist: 'Toni Castillo Quero', license: 'CC BY-SA 2.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/6/6c/Mezquita_de_C%C3%B3rdoba_desde_el_aire_%28C%C3%B3rdoba%2C_Espa%C3%B1a%29.jpg/960px-Mezquita_de_C%C3%B3rdoba_desde_el_aire_%28C%C3%B3rdoba%2C_Espa%C3%B1a%29.jpg' },
    night: { file: 'Mezquita Córdoba nocturna.jpg', artist: 'Quesada jua', license: 'CC BY-SA 3.0 es', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0/es/deed.en',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/b8/Mezquita_C%C3%B3rdoba_nocturna.jpg/960px-Mezquita_C%C3%B3rdoba_nocturna.jpg' },
  },
  {
    id: 'seyhzayed', qid: 'Q695604', country: 'AE', lat: 24.4128, lng: 54.475,
    name: { tr: 'Şeyh Zayed Camii', en: 'Sheikh Zayed Grand Mosque', ar: 'جامع الشيخ زايد الكبير' },
    city: { tr: 'Abu Dabi', en: 'Abu Dhabi', ar: 'أبوظبي' },
    built: '1996–2007',
    by: { tr: 'Yusuf Abdelki', en: 'Yusef Abdelki', ar: 'يوسف عبد الكي' },
    story: {
      tr: 'Birleşik Arap Emirlikleri’nin kurucusu Şeyh Zayed bin Sultan Âl Nehyan’ın isteğiyle yapılan cami 2007’de açıldı; Şeyh Zayed’in kabri de yanındadır. Beyaz mermerle kaplı 82 kubbesi ve dünyanın en büyük el dokuması halılarından biriyle tanınır. Yaklaşık 40 bin kişi aynı anda namaz kılabilir.',
      en: 'Built at the wish of Sheikh Zayed bin Sultan Al Nahyan, founder of the United Arab Emirates, it opened in 2007; his tomb lies beside it. It is known for its 82 domes clad in white marble and one of the largest hand-knotted carpets in the world. About 40,000 people can pray here at once.',
      ar: 'بُني الجامع بتوجيه من الشيخ زايد بن سلطان آل نهيان مؤسس دولة الإمارات، وافتُتح عام 2007، ويقع ضريحه بجواره. يشتهر بقبابه الاثنتين والثمانين المكسوة بالرخام الأبيض وبإحدى أكبر السجادات المعقودة يدويًا في العالم، ويتسع لنحو 40 ألف مصلٍّ.',
    },
    day: { file: 'Sheikh Zayed Mosque Silhouette.jpg', artist: 'PotatoWitch', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/01/Sheikh_Zayed_Mosque_Silhouette.jpg/960px-Sheikh_Zayed_Mosque_Silhouette.jpg' },
  },
  {
    id: 'faysal', qid: 'Q500983', country: 'PK', lat: 33.7297, lng: 73.0372,
    name: { tr: 'Faysal Camii', en: 'Faisal Mosque', ar: 'مسجد الملك فيصل' },
    city: { tr: 'İslamabad', en: 'Islamabad', ar: 'إسلام آباد' },
    built: '1976–1986',
    by: { tr: 'Vedat Dalokay', en: 'Vedat Dalokay', ar: 'فدات دالوكاي' },
    story: {
      tr: 'Suudi Arabistan Kralı Faysal’ın desteğiyle yapılan ve onun adını taşıyan caminin mimarı Türk mimar Vedat Dalokay’dır. Kubbesi olmayan, bir bedevi çadırını andıran tasarımı 1969’daki uluslararası yarışmayı kazandı; cami 1986’da açıldı. Margala Tepeleri’nin eteğindeki dört ince minaresiyle İslamabad’ın simgesidir.',
      en: 'Built with support from King Faisal of Saudi Arabia and named after him, it was designed by the Turkish architect Vedat Dalokay. His domeless design, recalling a Bedouin tent, won an international competition in 1969, and the mosque opened in 1986. With four slender minarets at the foot of the Margalla Hills, it is the symbol of Islamabad.',
      ar: 'بُني بدعم من الملك فيصل ملك السعودية ويحمل اسمه، وصممه المعمار التركي فدات دالوكاي. فاز تصميمه الخالي من القباب، الشبيه بخيمة بدوية، بمسابقة دولية عام 1969، وافتُتح المسجد عام 1986. وهو بمآذنه الأربع الرشيقة عند سفح تلال مارغلا رمز إسلام آباد.',
    },
    day: { file: 'Ali Mujtaba WLM2015 FAISAL MOSQUE m 10.jpg', artist: 'Ali Mujtaba', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/b/bd/Ali_Mujtaba_WLM2015_FAISAL_MOSQUE_m_10.jpg/960px-Ali_Mujtaba_WLM2015_FAISAL_MOSQUE_m_10.jpg' },
    night: { file: 'Faisal Masjid - WIKI.jpg', artist: 'Usmanmiski', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Faisal_Masjid_-_WIKI.jpg/960px-Faisal_Masjid_-_WIKI.jpg' },
  },
  {
    id: 'badsahi', qid: 'Q330872', country: 'PK', lat: 31.5881, lng: 74.3094,
    name: { tr: 'Bâdşâhî Camii', en: 'Badshahi Mosque', ar: 'المسجد البادشاهي' },
    city: { tr: 'Lahor', en: 'Lahore', ar: 'لاهور' },
    built: '1671–1673',
    story: {
      tr: 'Babür hükümdarı Evrengzîb’in 1671–1673’te yaptırdığı cami, kırmızı kumtaşı ve beyaz mermer süslemeleriyle Babür mimarisinin en büyük eserlerindendir. Geniş avlusunda on binlerce kişi aynı anda namaz kılabilir. Şair ve düşünür Muhammed İkbal’in türbesi caminin giriş merdiveninin yanındadır.',
      en: 'Built in 1671–1673 by the Mughal emperor Aurangzeb, it is one of the greatest works of Mughal architecture, in red sandstone with white marble decoration. Tens of thousands can pray together in its vast courtyard. The tomb of the poet and thinker Muhammad Iqbal stands beside its entrance steps.',
      ar: 'بناه الإمبراطور المغولي أورنكزيب بين عامي 1671 و1673، وهو من أعظم آثار العمارة المغولية بحجره الرملي الأحمر وزخارفه من الرخام الأبيض. يتسع صحنه الواسع لعشرات الآلاف من المصلين. ويقع ضريح الشاعر والمفكر محمد إقبال بجوار درج مدخله.',
    },
    day: { file: 'Badshahi Mosque July 1 2005 pic32 by Ali Imran (1).jpg', artist: 'Ali Imran', license: 'CC BY-SA 2.5', licenseUrl: 'https://creativecommons.org/licenses/by-sa/2.5',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Badshahi_Mosque_July_1_2005_pic32_by_Ali_Imran_%281%29.jpg/960px-Badshahi_Mosque_July_1_2005_pic32_by_Ali_Imran_%281%29.jpg' },
    night: { file: 'Badshahi Mosque night view.JPG', artist: 'Ahmad Tahir', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1c/Badshahi_Mosque_night_view.JPG/960px-Badshahi_Mosque_night_view.JPG' },
  },
  {
    id: 'hasan2', qid: 'Q41346', country: 'MA', lat: 33.6083, lng: -7.6325,
    name: { tr: 'II. Hasan Camii', en: 'Hassan II Mosque', ar: 'مسجد الحسن الثاني' },
    city: { tr: 'Kazablanka', en: 'Casablanca', ar: 'الدار البيضاء' },
    built: '1986–1993',
    by: { tr: 'Michel Pinseau', en: 'Michel Pinseau', ar: 'ميشيل بينسو' },
    story: {
      tr: 'Fas Kralı II. Hasan’ın yaptırdığı cami 1993’te açıldı; bir bölümü Atlas Okyanusu’nun üstüne kuruludur. Yaklaşık 210 metrelik minaresi dünyanın en yüksek minarelerindendir. Fas ustalarının işlediği mermer, oyma ahşap ve alçı süslemeleriyle geleneksel Fas sanatının büyük bir sergisi gibidir.',
      en: 'Built by King Hassan II of Morocco and opened in 1993, it stands partly over the Atlantic Ocean. Its minaret, about 210 metres high, is among the tallest in the world. The marble, carved wood and plasterwork of Moroccan craftsmen make it a showcase of traditional Moroccan art.',
      ar: 'بناه ملك المغرب الحسن الثاني وافتُتح عام 1993، ويقوم جزء منه فوق مياه المحيط الأطلسي. ومئذنته التي يبلغ ارتفاعها نحو 210 أمتار من أعلى المآذن في العالم. وبما صنعه الحرفيون المغاربة من رخام وخشب منقوش وجص يبدو معرضًا للفن المغربي التقليدي.',
    },
    day: { file: 'Hassan II Mosque and Its Minaret in Casablanca, Morocco 2.jpg', artist: 'Dahbi fatima zahrae', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/22/Hassan_II_Mosque_and_Its_Minaret_in_Casablanca%2C_Morocco_2.jpg/960px-Hassan_II_Mosque_and_Its_Minaret_in_Casablanca%2C_Morocco_2.jpg' },
  },
  {
    id: 'isfahan', qid: 'Q643098', country: 'IR', lat: 32.6548, lng: 51.6778,
    name: { tr: 'İsfahan İmam Camii (Şah Camii)', en: 'Imam Mosque (Shah Mosque)', ar: 'مسجد الإمام (مسجد الشاه)' },
    city: { tr: 'İsfahan', en: 'Isfahan', ar: 'أصفهان' },
    built: '1611–1630',
    story: {
      tr: 'Safevî hükümdarı I. Şah Abbas’ın yaptırdığı cami, İsfahan’ın büyük meydanı Nakş-ı Cihan’ın güney kenarındadır. Mavi ağırlıklı yedi renkli çinileriyle İran mimarisinin en ünlü eserlerindendir. Meydan, çevresindeki yapılarla birlikte 1979’da UNESCO Dünya Mirası Listesi’ne alındı.',
      en: 'Built by the Safavid ruler Shah Abbas I, the mosque stands on the south side of Naqsh-e Jahan, the great square of Isfahan. With its seven-colour tiles dominated by blue, it is one of the most famous works of Iranian architecture. The square and its surrounding buildings were inscribed on the UNESCO World Heritage List in 1979.',
      ar: 'بناه الشاه عباس الأول الصفوي على الجانب الجنوبي من ميدان نقش جهان الكبير في أصفهان. ويُعد بخزفه ذي الألوان السبعة الذي يغلب عليه الأزرق من أشهر آثار العمارة الإيرانية. وأُدرج الميدان مع مبانيه في قائمة التراث العالمي لليونسكو عام 1979.',
    },
    day: { file: 'Shah Mosque, Naqsh-e Jahan Square, Isfahan (53792858319).jpg', artist: 'Ninara', license: 'CC BY 2.0', licenseUrl: 'https://creativecommons.org/licenses/by/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/59/Shah_Mosque%2C_Naqsh-e_Jahan_Square%2C_Isfahan_%2853792858319%29.jpg/960px-Shah_Mosque%2C_Naqsh-e_Jahan_Square%2C_Isfahan_%2853792858319%29.jpg' },
    night: { file: 'Imamsquare1.JPG', artist: 'Zenith210', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d3/Imamsquare1.JPG/960px-Imamsquare1.JPG' },
  },
  {
    id: 'registan', qid: 'Q1373583', country: 'UZ', lat: 39.6547, lng: 66.9758,
    name: { tr: 'Registan', en: 'Registan', ar: 'ريجستان' },
    city: { tr: 'Semerkant', en: 'Samarkand', ar: 'سمرقند' },
    built: '1417–1660',
    story: {
      tr: 'Semerkant’ın merkezindeki meydan üç büyük medreseyle çevrilidir: Uluğ Bey (1417–1420), Şirdar (1619–1636) ve Tilla Kari (1646–1660). Astronom hükümdar Uluğ Bey’in medresesinde matematik ve astronomi de okutulurdu. İçi altın yaldızlı Tilla Kari, şehrin cuma camisi olarak da kullanıldı.',
      en: 'This square in the heart of Samarkand is framed by three great madrasas: Ulugh Beg (1417–1420), Sher-Dor (1619–1636) and Tilla-Kari (1646–1660). The madrasa of Ulugh Beg, the astronomer-ruler, also taught mathematics and astronomy. Tilla-Kari, gilded inside, also served as the city’s Friday mosque.',
      ar: 'تحيط بهذه الساحة في قلب سمرقند ثلاث مدارس كبرى: مدرسة ألغ بك (1417–1420)، وشير دار (1619–1636)، وطلا كاري (1646–1660). وكانت مدرسة ألغ بك، الحاكم الفلكي، تدرّس الرياضيات والفلك أيضًا. أما طلا كاري المذهّبة من الداخل فكانت كذلك جامع الجمعة في المدينة.',
    },
    day: { file: 'Registan 01.jpg', artist: 'Bernard Gagnon', license: 'CC0', licenseUrl: 'http://creativecommons.org/publicdomain/zero/1.0/deed.en',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/46/Registan_01.jpg/960px-Registan_01.jpg' },
  },
  {
    id: 'gazihusrev', qid: 'Q1255835', country: 'BA', lat: 43.8592, lng: 18.429,
    name: { tr: 'Gazi Hüsrev Bey Camii', en: 'Gazi Husrev-beg Mosque', ar: 'جامع الغازي خسرو بك' },
    city: { tr: 'Saraybosna', en: 'Sarajevo', ar: 'سراييفو' },
    built: '1530–1531',
    story: {
      tr: 'Osmanlı’nın Bosna sancakbeyi Gazi Hüsrev Bey’in 1531’de yaptırdığı cami, Balkanlar’daki en önemli Osmanlı eserlerindendir. Hüsrev Bey’in vakfı medrese, kütüphane, hamam ve han da kurdu; 1537’de kurulan kütüphane bugün hâlâ hizmet verir. Cami Bosna Savaşı’nda (1992–1995) ağır hasar gördü, sonra onarıldı.',
      en: 'Built in 1531 by Gazi Husrev-beg, the Ottoman governor of Bosnia, it is one of the most important Ottoman monuments in the Balkans. His foundation also built a madrasa, a library, a bath and an inn; the library, founded in 1537, is still in use. The mosque was badly damaged in the Bosnian War (1992–1995) and later restored.',
      ar: 'بناه الغازي خسرو بك، والي البوسنة العثماني، عام 1531، وهو من أهم الآثار العثمانية في البلقان. وأنشأ وقفه أيضًا مدرسة ومكتبة وحمامًا وخانًا، ولا تزال المكتبة التي أُسست عام 1537 تعمل حتى اليوم. وقد تضرر الجامع كثيرًا في حرب البوسنة (1992–1995) ثم رُمّم.',
    },
    day: { file: 'Gazi Husrev-beg\'s Mosque IMG 9523 sarajevo.jpg', artist: 'Bjoertvedt', license: 'CC BY-SA 3.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/3.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5d/Gazi_Husrev-beg%27s_Mosque_IMG_9523_sarajevo.jpg/960px-Gazi_Husrev-beg%27s_Mosque_IMG_9523_sarajevo.jpg' },
  },
  {
    id: 'koln', qid: 'Q836059', country: 'DE', lat: 50.9456, lng: 6.9283,
    name: { tr: 'Köln Merkez Camii', en: 'Cologne Central Mosque', ar: 'مسجد كولونيا المركزي' },
    city: { tr: 'Köln', en: 'Cologne', ar: 'كولونيا' },
    built: '2009–2017',
    by: { tr: 'Paul Böhm', en: 'Paul Böhm', ar: 'باول بوم' },
    story: {
      tr: 'Diyanet İşleri Türk İslam Birliği’nin (DİTİB) merkezi olan cami 2017’de ibadete açıldı ve Almanya’nın en büyük camilerindendir. Alman mimar Paul Böhm’ün tasarladığı beton ve cam kubbe, açılan bir tomurcuğu andırır. Cam duvarlar, caminin şehre açık olduğunu anlatır.',
      en: 'The headquarters of DITIB, the Turkish-Islamic Union for Religious Affairs, the mosque opened for prayer in 2017 and is one of the largest in Germany. Its concrete and glass dome, designed by the German architect Paul Böhm, looks like an opening bud. The glass walls express that the mosque is open to the city.',
      ar: 'افتُتح المسجد، وهو مقر الاتحاد التركي الإسلامي للشؤون الدينية (ديتيب)، للصلاة عام 2017، ويُعد من أكبر مساجد ألمانيا. تشبه قبته من الخرسانة والزجاج، التي صممها المعمار الألماني باول بوم، برعمًا يتفتح. وترمز جدرانه الزجاجية إلى انفتاح المسجد على المدينة.',
    },
    day: { file: 'DITIB-Zentralmoschee Köln - April 2015-7489.jpg', artist: 'Raimond Spekking', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/7/7b/DITIB-Zentralmoschee_K%C3%B6ln_-_April_2015-7489.jpg/960px-DITIB-Zentralmoschee_K%C3%B6ln_-_April_2015-7489.jpg' },
  },
  {
    id: 'kulserif', qid: 'Q121198', country: 'RU', lat: 55.7983, lng: 49.1052,
    name: { tr: 'Kul Şerif Camii', en: 'Kul Sharif Mosque', ar: 'مسجد قول شريف' },
    city: { tr: 'Kazan', en: 'Kazan', ar: 'قازان' },
    built: '1996–2005',
    story: {
      tr: 'Kazan Kremlini’ndeki cami, 1552’deki Rus kuşatmasında şehri savunurken talebeleriyle birlikte şehit düşen imam Kul Şerif’in adını taşır. Kuşatmada yıkılan eski caminin anısına 1996’da yapımına başlandı ve 2005’te, Kazan’ın binci yılında açıldı. Kazan Kremlini’yle birlikte UNESCO Dünya Mirası Listesi’ndedir.',
      en: 'This mosque in the Kazan Kremlin is named after Imam Kul Sharif, who was killed with his students defending the city during the Russian siege of 1552. Built in memory of the old mosque destroyed in the siege, it was begun in 1996 and opened in 2005, Kazan’s millennium year. It is part of the Kazan Kremlin World Heritage Site.',
      ar: 'يقع المسجد داخل كرملين قازان ويحمل اسم الإمام قول شريف الذي استُشهد مع طلابه دفاعًا عن المدينة في الحصار الروسي عام 1552. بُني إحياءً لذكرى المسجد القديم الذي هُدم في الحصار، فبدأ العمل فيه عام 1996 وافتُتح عام 2005 في الذكرى الألفية لقازان. وهو جزء من موقع كرملين قازان في قائمة التراث العالمي.',
    },
    day: { file: 'Kazan Kremlin Qolsharif Mosque 08-2016 img2.jpg', artist: 'A.Savin', license: 'FAL', licenseUrl: 'http://artlibre.org/licence/lal/en',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/d/d1/Kazan_Kremlin_Qolsharif_Mosque_08-2016_img2.jpg/960px-Kazan_Kremlin_Qolsharif_Mosque_08-2016_img2.jpg' },
    night: { file: 'Мечеть Кул-Шариф, Казанский кремль, Казань, Татарстан 1.jpg', artist: 'Azmanova Natalia', license: 'CC BY-SA 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/56/%D0%9C%D0%B5%D1%87%D0%B5%D1%82%D1%8C_%D0%9A%D1%83%D0%BB-%D0%A8%D0%B0%D1%80%D0%B8%D1%84%2C_%D0%9A%D0%B0%D0%B7%D0%B0%D0%BD%D1%81%D0%BA%D0%B8%D0%B9_%D0%BA%D1%80%D0%B5%D0%BC%D0%BB%D1%8C%2C_%D0%9A%D0%B0%D0%B7%D0%B0%D0%BD%D1%8C%2C_%D0%A2%D0%B0%D1%82%D0%B0%D1%80%D1%81%D1%82%D0%B0%D0%BD_1.jpg/960px-%D0%9C%D0%B5%D1%87%D0%B5%D1%82%D1%8C_%D0%9A%D1%83%D0%BB-%D0%A8%D0%B0%D1%80%D0%B8%D1%84%2C_%D0%9A%D0%B0%D0%B7%D0%B0%D0%BD%D1%81%D0%BA%D0%B8%D0%B9_%D0%BA%D1%80%D0%B5%D0%BC%D0%BB%D1%8C%2C_%D0%9A%D0%B0%D0%B7%D0%B0%D0%BD%D1%8C%2C_%D0%A2%D0%B0%D1%82%D0%B0%D1%80%D1%81%D1%82%D0%B0%D0%BD_1.jpg' },
  },
  {
    id: 'istiklal', qid: 'Q475379', country: 'ID', lat: -6.1702, lng: 106.8314,
    name: { tr: 'İstiklal Camii', en: 'Istiqlal Mosque', ar: 'مسجد الاستقلال' },
    city: { tr: 'Cakarta', en: 'Jakarta', ar: 'جاكرتا' },
    built: '1961–1978',
    by: { tr: 'Friedrich Silaban', en: 'Friedrich Silaban', ar: 'فريدريك سيلابان' },
    story: {
      tr: 'Adı “bağımsızlık” demektir; Endonezya’nın bağımsızlığının anıtı olarak yapıldı ve 1978’de açıldı. Güneydoğu Asya’nın en büyük camisidir; 45 metre çaplı kubbesi bağımsızlık yılı 1945’i hatırlatır. Mimarı Hristiyan bir Endonezyalı olan Friedrich Silaban’dır; cami Cakarta Katedrali’nin tam karşısındadır.',
      en: 'Its name means “independence”: it was built as a monument to Indonesia’s independence and opened in 1978. It is the largest mosque in Southeast Asia, and its 45-metre dome recalls 1945, the year of independence. Its architect, Friedrich Silaban, was an Indonesian Christian, and the mosque stands right across from Jakarta Cathedral.',
      ar: 'اسمه يعني الاستقلال، فقد بُني نصبًا لاستقلال إندونيسيا وافتُتح عام 1978. وهو أكبر مسجد في جنوب شرق آسيا، ويذكّر قطر قبته البالغ 45 مترًا بعام الاستقلال 1945. صممه المعمار الإندونيسي المسيحي فريدريك سيلابان، ويقع قبالة كاتدرائية جاكرتا مباشرة.',
    },
    day: { file: 'Jakarta - Istiqlal Mosque, interior.jpg', artist: 'P. Hughes', license: 'CC BY 4.0', licenseUrl: 'https://creativecommons.org/licenses/by/4.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f3/Jakarta_-_Istiqlal_Mosque%2C_interior.jpg/960px-Jakarta_-_Istiqlal_Mosque%2C_interior.jpg' },
  },
  {
    id: 'kayrevan', qid: 'Q1255269', country: 'TN', lat: 35.6814, lng: 10.1039,
    name: { tr: 'Kayrevan Ulu Camii', en: 'Great Mosque of Kairouan', ar: 'جامع عقبة بن نافع' },
    city: { tr: 'Kayrevan', en: 'Kairouan', ar: 'القيروان' },
    built: '670',
    story: {
      tr: 'Emevî komutanı Ukbe bin Nâfi, 670’te Kayrevan şehrini ve bu camiyi kurdu. Bugünkü yapı büyük ölçüde 9. yüzyılda Ağlebîler döneminden kalır; kare biçimli minaresi dünyada ayakta kalan en eski minarelerdendir. Cami, İslam dünyasının batısındaki en önemli ilim merkezlerinden biri oldu.',
      en: 'The Umayyad commander Uqba ibn Nafi founded the city of Kairouan and this mosque in 670. The present building dates largely from the 9th-century Aghlabids; its square minaret is among the oldest standing minarets in the world. It became one of the main centres of learning in the western Islamic world.',
      ar: 'أسس القائد الأموي عقبة بن نافع مدينة القيروان وهذا الجامع عام 670. ويعود معظم البناء الحالي إلى عهد الأغالبة في القرن التاسع، ومئذنته المربعة من أقدم المآذن القائمة في العالم. وصار الجامع من أهم مراكز العلم في الغرب الإسلامي.',
    },
    day: { file: 'Grande Mosquée de Kairouan, vue d\'ensemble.jpg', artist: 'weetoon66', license: 'CC BY-SA 2.0', licenseUrl: 'https://creativecommons.org/licenses/by-sa/2.0',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/31/Grande_Mosqu%C3%A9e_de_Kairouan%2C_vue_d%27ensemble.jpg/960px-Grande_Mosqu%C3%A9e_de_Kairouan%2C_vue_d%27ensemble.jpg' },
  },
  {
    id: 'cenne', qid: 'Q683632', country: 'ML', lat: 13.9053, lng: -4.5556,
    name: { tr: 'Cenne Ulu Camii', en: 'Great Mosque of Djenné', ar: 'المسجد الكبير في جينيه' },
    city: { tr: 'Cenne', en: 'Djenné', ar: 'جينيه' },
    built: '1907',
    story: {
      tr: 'Dünyanın en büyük kerpiç yapısı olan cami, 13. yüzyılda kurulan ilk caminin yerine 1907’de yeniden yapıldı. Duvarlarından dışarı taşan hurma kütükleri hem süs hem iskeledir. Her yıl şehir halkı bir şenlikte toplanır ve yağmurların aşındırdığı duvarları yeni çamurla sıvar.',
      en: 'The largest mud-brick building in the world, the mosque was rebuilt in 1907 on the site of the first mosque, founded in the 13th century. The palm-wood beams sticking out of its walls are both decoration and scaffolding. Every year the townspeople gather in a festival to replaster the walls worn by the rains with fresh mud.',
      ar: 'هو أكبر مبنى من الطين اللبن في العالم، وقد أُعيد بناؤه عام 1907 في موضع المسجد الأول الذي أُسس في القرن الثالث عشر. وجذوع النخيل البارزة من جدرانه زينة وسقالة معًا. وفي كل عام يجتمع أهل المدينة في مهرجان ليكسوا الجدران التي أبلتها الأمطار بطين جديد.',
    },
    day: { file: 'Great Mosque of Djenné 1.jpg', artist: 'Andy Gilham', license: 'CC BY-SA 3.0', licenseUrl: 'http://creativecommons.org/licenses/by-sa/3.0/',
      url: 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/ce/Great_Mosque_of_Djenn%C3%A9_1.jpg/960px-Great_Mosque_of_Djenn%C3%A9_1.jpg' },
  },
];
