// Mekke ve Medine rehberlerinin içeriği: ziyaret edilen yerler, Mekke'deyken yeniden umre, şehir dışına gidip dönmek (0.30.0).
// Hükümler Diyanet Din İşleri Yüksek Kurulu'nun cevaplarından özetlendi (AGAIN_LINKS; kazınmış baş ikincil kaynaktan). Yerlerin bilgisi Diyanet'in hac ve umre
// eğitim sayfasından (VISIT_LINK) ve TDV İslâm Ansiklopedisi'nden: Ten‘îm, Ci‘râne, Hudeybiye Antlaşması, Cennetü'l-Muallâ, Mescid-i
// Cin, Sevr Mağarası, Mesâcid-i Seb‘a, Namazgâh, İmam. Koordinatlar OpenStreetMap'ten (29.12.2026). Hoca kontrolünden geçmedi.
import type { IconName } from '@/components/Icon';
import { DESTINATIONS, toLatLng, type ML } from './sites';
import { FATWA, type FatwaLink } from './travelPrayer';

/** Dokununca: `gate` kapı ekranı, `landmark` yapının hikâyesi, `to` uygulamanın bir ekranı, `at` yol tarifi */
export type PlaceItem = { title: ML; sub: ML; icon: IconName; gate?: string; to?: '/ravza' | '/hac-harita'; landmark?: string; at?: { lat: number; lng: number } };

export const MAKKAH_VISITS: PlaceItem[] = [
  { icon: 'pin', at: { lat: 21.424928, lng: 39.82994 }, title: { tr: 'Peygamberimizin doğduğu ev', en: 'The birthplace of the Prophet ﷺ', ar: 'مكان مولد النبي ﷺ' }, sub: { tr: 'Yerinde bugün Mekke Kütüphanesi var', en: 'The Makkah Library stands on the site today', ar: 'تقوم في موضعه اليوم مكتبة مكة المكرمة' } },
  { icon: 'pin', at: { lat: 21.43339, lng: 39.828925 }, title: { tr: 'Cin Mescidi', en: 'Mosque of the Jinn', ar: 'مسجد الجن' }, sub: { tr: 'Cinlerin Peygamberimizden Kur’an dinlediği yer olarak anılır', en: 'Known as the place where the jinn listened to the Prophet ﷺ reciting the Quran', ar: 'يُعرف بأنه الموضع الذي استمع فيه الجن إلى القرآن من النبي ﷺ' } },
  { icon: 'pin', at: { lat: 21.435132, lng: 39.828807 }, title: { tr: 'Cennetü’l-Muallâ', en: 'Jannat al-Mu‘alla', ar: 'مقبرة المعلاة' }, sub: { tr: 'Mekke’nin en eski mezarlığı; Hz. Hatice buraya defnedildi', en: 'Makkah’s oldest cemetery, where Khadijah was buried', ar: 'أقدم مقابر مكة، وفيها دُفنت السيدة خديجة رضي الله عنها' } },
  { icon: 'globe', landmark: 'nur', title: { tr: 'Nur Dağı ve Hira Mağarası', en: 'Jabal al-Nour and the Cave of Hira', ar: 'جبل النور وغار حراء' }, sub: { tr: 'İlk vahyin indiği yer; tırmanış dik, yaklaşık bir saat', en: 'Where the first revelation came; a steep climb of about an hour', ar: 'حيث نزل أول الوحي؛ الصعود شاق ويستغرق نحو ساعة' } },
  // Yol tarifi dağın eteğine, merdivenin başına götürür (OSM: iki bölümde ~1,4 km basamak)
  { icon: 'pin', at: { lat: 21.385963, lng: 39.847155 }, title: { tr: 'Sevr Dağı ve Mağarası', en: 'Jabal Thawr and its cave', ar: 'جبل ثور وغار ثور' }, sub: { tr: 'Hicrette Peygamberimizle Hz. Ebû Bekir’in üç gece saklandığı mağara; tırmanış uzun ve dik', en: 'The cave where the Prophet ﷺ and Abu Bakr hid for three nights during the Hijrah; a long, steep climb', ar: 'الغار الذي اختبأ فيه النبي ﷺ وأبو بكر رضي الله عنه ثلاث ليالٍ في الهجرة؛ الصعود طويل وشاق' } },
  { icon: 'map', to: '/hac-harita', title: { tr: 'Arafat, Müzdelife ve Mina', en: 'Arafat, Muzdalifah and Mina', ar: 'عرفات ومزدلفة ومنى' }, sub: { tr: 'Hac yerlerinin haritası', en: 'Map of the Hajj sites', ar: 'خريطة المشاعر' } },
];

/** Mekke'de bulunanın umre için ihrama girdiği yerler; üçü de Harem sınırının dışında (test var) */
export const IHRAM_PLACES: PlaceItem[] = [
  { icon: 'pin', at: { lat: 21.467705, lng: 39.801368 }, title: { tr: 'Hz. Âişe Mescidi (Ten’îm)', en: 'Aisha Mosque (Tan‘im)', ar: 'مسجد السيدة عائشة (التنعيم)' }, sub: { tr: 'Harem sınırının Kâbe’ye en yakın yeri; Peygamberimiz, umre için Hz. Âişe’nin burada ihrama girmesini istedi', en: 'The point of the boundary nearest the Kaaba; the Prophet ﷺ told Aisha to enter ihram here for umrah', ar: 'أقرب موضع في حدود الحرم إلى الكعبة؛ أمر النبي ﷺ عائشة رضي الله عنها أن تُحرم منه بالعمرة' } },
  { icon: 'pin', at: { lat: 21.568178, lng: 39.951137 }, title: { tr: 'Ci’râne Mescidi', en: 'Ji‘ranah Mosque', ar: 'مسجد الجعرانة' }, sub: { tr: 'Peygamberimiz Huneyn ganimetlerini burada dağıttı, sonra umre için ihrama girdi', en: 'Here the Prophet ﷺ divided the spoils of Hunayn, then entered ihram for umrah', ar: 'قسم النبي ﷺ فيها غنائم حنين ثم أحرم منها بالعمرة' } },
  { icon: 'pin', at: { lat: 21.438624, lng: 39.628206 }, title: { tr: 'Hudeybiye', en: 'Al-Hudaybiyah', ar: 'الحديبية' }, sub: { tr: 'Hudeybiye Antlaşması ile Rıdvan Biatı’nın yapıldığı yer', en: 'Where the Treaty of Hudaybiyah and the Pledge of Ridwan took place', ar: 'موضع صلح الحديبية وبيعة الرضوان' } },
];
export const AGAIN_POINTS: ML[] = [
  {
    tr: 'Mekke’deyken yeniden umre yapabilirsiniz. Nafile tavaf etmek ise daha faziletlidir.',
    en: 'You may perform another umrah while you are in Makkah. Voluntary tawaf is more virtuous, though.',
    ar: 'يجوز لك أن تعتمر مرة أخرى وأنت في مكة، غير أن طواف النافلة أفضل.',
  },
  {
    tr: 'Önce umrenizi tıraşla bitirin. Yenisi için mîkata dönmeniz gerekmez: Harem sınırının dışına çıkar, orada niyet edip telbiye getirirsiniz.',
    en: 'First finish your umrah by shaving or shortening. You do not need to go back to the miqat for a new one: go outside the Haram boundary, make the intention there and say the talbiyah.',
    ar: 'أتمَّ عمرتك أولًا بالحلق أو التقصير. ولا يلزمك الرجوع إلى الميقات لعمرة جديدة، بل اخرج إلى خارج حدود الحرم وانوِ هناك ولبِّ.',
  },
  {
    tr: 'En çok bilinen ve daha faziletli sayılan yer Ten’îm’deki Hz. Âişe Mescidi’dir. Şâfiîlere göre Ci’râne daha faziletlidir.',
    en: 'The best-known place, also regarded as the more virtuous, is the Aisha Mosque at Tan‘im. In the Shafi‘i school Ji‘ranah is more virtuous.',
    ar: 'أشهر المواضع وأفضلها مسجد السيدة عائشة في التنعيم. وعند الشافعية الجعرانة أفضل.',
  },
  {
    tr: 'Harem sınırının içinde, örneğin otelde ihrama girip tavafa başlarsanız umrenizi tamamlarsınız ama dem gerekir. Tavafa başlamadan fark ederseniz sınırın dışına çıkıp niyet ve telbiyeyi orada yapın; dem düşer.',
    en: 'If you enter ihram inside the boundary, for example at the hotel, and begin tawaf, you complete the umrah but a dam (sacrifice) is due. If you notice before starting tawaf, go outside the boundary and make the intention and talbiyah there; the dam drops.',
    ar: 'إن أحرمت داخل حدود الحرم، في الفندق مثلًا، ثم بدأت الطواف فأتمَّ عمرتك ويلزمك دم. وإن تنبهت قبل الطواف فاخرج إلى خارج الحدود وانوِ ولبِّ هناك، فيسقط الدم.',
  },
  {
    tr: 'Başınız önceki umrede kazındıysa bu kez de tıraş aletini saç varmış gibi başınızda gezdirirsiniz; Hanefîlere göre gereklidir.',
    en: 'If your head was shaved at the previous umrah, pass the razor over it again as if there were hair; the Hanafi school requires this.',
    ar: 'إن كان رأسك محلوقًا من العمرة السابقة فأمرِر الموسى عليه كما لو كان فيه شعر؛ وهذا لازم عند الحنفية.',
  },
  {
    tr: 'Arefe sabahından Kurban Bayramı’nın dördüncü günü güneş batana kadar umre yapmayın; Hanefîlere göre tahrîmen mekruhtur.',
    en: 'Do not perform umrah from the morning of the Day of Arafah until sunset on the fourth day of Eid al-Adha; in the Hanafi school it is makruh tahrimi (close to forbidden).',
    ar: 'لا تعتمر من صباح يوم عرفة إلى غروب شمس اليوم الرابع من عيد الأضحى؛ فالعمرة فيها مكروهة تحريمًا عند الحنفية.',
  },
];
export const TRIP_POINTS: ML[] = [
  {
    tr: 'Ten’îm, Arafat ya da Cidde’ye gidip Mekke’ye dönerken hac ya da umre niyetiniz yoksa ihram gerekmez.',
    en: 'If you go to Tan‘im, Arafat or Jeddah and return to Makkah without intending Hajj or umrah, you do not need ihram.',
    ar: 'إن خرجت إلى التنعيم أو عرفات أو جدة ثم رجعت إلى مكة دون نية حج أو عمرة فلا يلزمك الإحرام.',
  },
  {
    tr: 'Tâif mîkatın dışındadır: dönerken esas olan, mîkatta ihrama girmektir. Şâfiîlere göre hac ya da umre niyeti olmayana ihram gerekmez; ihtiyaç hâlinde bu görüşe uyulabilir.',
    en: 'Taif lies beyond the miqat: the rule is to enter ihram at the miqat on the way back. In the Shafi‘i school, someone who does not intend Hajj or umrah needs no ihram; in case of need that view may be followed.',
    ar: 'الطائف خارج الميقات، والأصل أن تُحرم من الميقات عند الرجوع. وعند الشافعية لا يلزم الإحرام من لم ينوِ حجًّا أو عمرة، ويجوز الأخذ بقولهم عند الحاجة.',
  },
  {
    tr: 'Medine’den Mekke’ye dönerken de Zülhuleyfe mîkatında ihrama girilir.',
    en: 'On the way back from Madinah to Makkah you also enter ihram, at the miqat of Dhul-Hulayfah.',
    ar: 'وعند الرجوع من المدينة إلى مكة تُحرم أيضًا، من ميقات ذي الحليفة.',
  },
];
export const AGAIN_LINKS: FatwaLink[] = [
  { title: { tr: 'Yeniden umre için nereye çıkılır?', en: 'Where to go for another umrah', ar: 'من أين يُحرم لعمرة أخرى؟' }, url: `${FATWA}her-umre-icin-mikata-gitmek-gerekir-mi-/0193c42d-7748-7abe-3a1c-6e1019145ecc` },
  { title: { tr: 'Yeniden umre mi, nafile tavaf mı?', en: 'Another umrah or voluntary tawaf?', ar: 'عمرة أخرى أم طواف نافلة؟' }, url: `${FATWA}hac-veya-umre-icin-mekkede-bulunanlar-umre-yaptiktan-sonra/0193c42d-7a5c-761d-e59f-70d2fe685869` },
  { title: { tr: 'Harem sınırının içinde ihrama girmek', en: 'Entering ihram inside the Haram boundary', ar: 'الإحرام داخل حدود الحرم' }, url: `${FATWA}harem-sinirlari-icerisindeki-kisinin-hill-bolgesine/0193c42d-a4a9-7093-759b-c7448c735557` },
  { title: { tr: 'Kurban Bayramı günlerinde umre', en: 'Umrah during the days of Eid al-Adha', ar: 'العمرة في أيام عيد الأضحى' }, url: `${FATWA}kurban-bayrami-gunlerinde-umre-yapilabilir-mi/0193c42d-76f7-718f-1b80-aaa77dc3e113` },
  { title: { tr: 'Ten’îm, Arafat ya da Cidde’den dönmek', en: 'Returning from Tan‘im, Arafat or Jeddah', ar: 'الرجوع من التنعيم أو عرفات أو جدة' }, url: `${FATWA}tenim-arafat-cidde-gibi-hill-bolgesine-cikan-kimsenin/0193f335-068a-720c-d370-17f23299c5be` },
  { title: { tr: 'Tâif’ten dönmek', en: 'Returning from Taif', ar: 'الرجوع من الطائف' }, url: `${FATWA}hac-ve-umre-niyetiyle-mekkede-bulunup-mikat-disinda-kalan/717ae949-0569-4690-08fa-08dd1c135351` },
  { title: { tr: 'Mekke’ye ihramsız girmek', en: 'Entering Makkah without ihram', ar: 'دخول مكة بغير إحرام' }, url: `${FATWA}ihramsiz-olarak-mekkeye-girmenin-hukmu-nedir/0193c42d-778a-7fa4-7359-71bf7ee8ec8c` },
  { title: { tr: 'Ten’îm ve Ci’râne (TDV İslâm Ansiklopedisi)', en: 'Tan‘im and Ji‘ranah (TDV Encyclopaedia of Islam)', ar: 'التنعيم والجعرانة (موسوعة الإسلام لوقف الديانة التركي)' }, url: 'https://islamansiklopedisi.org.tr/tenim' },
  // Diyanet'te karşılığı bulunamadı; ikincil kaynak (docs/VERI-KAYNAKLARI.md)
  { title: { tr: 'Saçı olmayan ihramdan nasıl çıkar? (Sorularla İslamiyet)', en: 'Leaving ihram with no hair (Turkish Q&A site)', ar: 'خروج من لا شعر له من الإحرام (موقع تركي للأسئلة الإسلامية)' }, url: 'https://sorularlaislamiyet.com/node/283551' },
];
/** İki şehrin ziyaret yerleri, Diyanet'in anlatımı */
export const VISIT_LINK = 'https://hacumreegitim.hac.gov.tr/ziyaret-yerleri';

const BAQI = toLatLng('madinah', DESTINATIONS.find((d) => d.id === 'baqi')!.pos);
export const MADINAH_MOSQUE: PlaceItem[] = [
  { icon: 'star', to: '/ravza', title: { tr: 'Ravza-i Mutahhara', en: 'The Noble Rawdah', ar: 'الروضة الشريفة' }, sub: { tr: 'Minber ile Hücre-i Saadet arası, yeşil halı', en: 'Between the minbar and the Sacred Chamber, green carpet', ar: 'بين المنبر والحجرة الشريفة، السجاد الأخضر' } },
  { icon: 'gate', gate: 'md-1', title: { tr: 'Bab-üs Selam · Kapı 1', en: 'Bab al-Salam · Gate 1', ar: 'باب السلام · باب 1' }, sub: { tr: 'Batı cephesi; selam ziyaretinin geleneksel başlangıcı', en: 'West side; the traditional start of the greeting visit', ar: 'الجهة الغربية؛ البداية المعتادة لزيارة السلام' } },
  { icon: 'gate', gate: 'md-41', title: { tr: 'Bab el-Bakî · Kapı 41', en: 'Bab al-Baqi · Gate 41', ar: 'باب البقيع · باب 41' }, sub: { tr: 'Hücre-i Saadet’e en yakın kapı', en: 'The gate nearest the Sacred Chamber', ar: 'أقرب باب إلى الحجرة الشريفة' } },
  { icon: 'gate', gate: 'md-21', title: { tr: 'Kral Fahd Kapısı · 21', en: 'King Fahd Gate · 21', ar: 'باب الملك فهد · 21' }, sub: { tr: 'Kuzeydeki ana giriş', en: 'Main entrance in the north', ar: 'المدخل الرئيسي في الشمال' } },
];
/** Yalnız bilgi, dokunulmaz */
export const MADINAH_FACTS: PlaceItem[] = [
  { icon: 'grid', title: { tr: 'Hücre-i Saadet ve Yeşil Kubbe', en: 'The Sacred Chamber and the Green Dome', ar: 'الحجرة الشريفة والقبة الخضراء' }, sub: { tr: 'Kubbe 1837’de yeşile boyandı', en: 'The dome was painted green in 1837', ar: 'طُليت القبة باللون الأخضر عام 1837م' } },
  { icon: 'sun', title: { tr: 'Avlu şemsiyeleri', en: 'Courtyard umbrellas', ar: 'مظلات الساحات' }, sub: { tr: '250 şemsiye, 143.000 m² gölge', en: '250 umbrellas, 143,000 m² of shade', ar: '250 مظلة، 143,000 م² من الظل' } },
];
export const MADINAH_VISITS: PlaceItem[] = [
  { icon: 'pin', at: { lat: BAQI.latitude, lng: BAQI.longitude }, title: { tr: 'Cennetü’l-Bakî', en: 'Jannat al-Baqi', ar: 'بقيع الغرقد' }, sub: { tr: 'Mescidin hemen doğusu', en: 'Just east of the mosque', ar: 'شرق المسجد مباشرةً' } },
  { icon: 'pin', at: { lat: 24.465808, lng: 39.606955 }, title: { tr: 'Gamâme Mescidi', en: 'Al-Ghamamah Mosque', ar: 'مسجد الغمامة' }, sub: { tr: 'Peygamberimizin açık namazgâhının (musallâ) yerinde', en: 'On the site of the Prophet’s open-air prayer ground', ar: 'في موضع مصلى النبي ﷺ' } },
  { icon: 'globe', landmark: 'kuba', title: { tr: 'Kuba Mescidi', en: 'Quba Mosque', ar: 'مسجد قباء' }, sub: { tr: 'İslam’da inşa edilen ilk mescit', en: 'The first mosque built in Islam', ar: 'أول مسجد بُني في الإسلام' } },
  { icon: 'pin', at: { lat: 24.445556, lng: 39.615509 }, title: { tr: 'Cuma Mescidi', en: 'Al-Jumu‘ah Mosque', ar: 'مسجد الجمعة' }, sub: { tr: 'Peygamberimizin hicrette cuma namazı kıldırdığı yer', en: 'Where the Prophet ﷺ led the Friday prayer during the Hijrah', ar: 'حيث صلى النبي ﷺ الجمعة في الهجرة' } },
  { icon: 'globe', landmark: 'kibleteyn', title: { tr: 'Mescid-i Kıbleteyn', en: 'Masjid al-Qiblatayn', ar: 'مسجد القبلتين' }, sub: { tr: 'Kıblenin Kâbe’ye çevrildiği mescit', en: 'Where the qibla was turned to the Kaaba', ar: 'حيث حُوِّلت القبلة إلى الكعبة' } },
  { icon: 'pin', at: { lat: 24.476876, lng: 39.596021 }, title: { tr: 'Yedi Mescitler (Hendek)', en: 'The Seven Mosques (Khandaq)', ar: 'المساجد السبعة (الخندق)' }, sub: { tr: 'Hendek Savaşı’nda Peygamberimizin ve sahabenin namaz kıldığı yerler', en: 'Where the Prophet ﷺ and his Companions prayed during the Battle of the Trench', ar: 'حيث صلى النبي ﷺ وأصحابه في غزوة الخندق' } },
  // Şehitliğin yanındaki Seyyidü'ş-Şühedâ Camii (Vikipedi: 24°30′12,66″K 39°36′45,78″D)
  { icon: 'pin', at: { lat: 24.503517, lng: 39.612717 }, title: { tr: 'Uhud ve şehitlik', en: 'Uhud and the martyrs', ar: 'أحد ومقبرة الشهداء' }, sub: { tr: 'Hz. Hamza ve Uhud şehitleri', en: 'Hamza and the martyrs of Uhud', ar: 'حمزة وشهداء أحد رضي الله عنهم' } },
];
