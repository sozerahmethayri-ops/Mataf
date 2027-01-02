// "Yolculukta namaz" ekranının içeriği (0.30.0): seferîlik, cenaze namazı, kerahat vakitleri. Hanefî mezhebine göre,
// Diyanet Din İşleri Yüksek Kurulu'nun cevaplarından özetlendi (her bölümün altında adresi). Hoca kontrolünden geçmedi.
import type { DuaText } from './tawaf';
import type { T3 } from './umre';

/** Yolcunun kıldığı farz rekâtları; `cut`: normalde dört, yolculukta iki */
export const FARD: { key: 'fajr' | 'dhuhr' | 'asr' | 'maghrib' | 'isha'; n: number; cut?: boolean }[] = [
  { key: 'fajr', n: 2 },
  { key: 'dhuhr', n: 2, cut: true },
  { key: 'asr', n: 2, cut: true },
  { key: 'maghrib', n: 3 },
  { key: 'isha', n: 2, cut: true },
];

/** Kaynak satırı: dokununca Diyanet'in cevabı açılır */
export type FatwaLink = { title: T3; url: string };
export const FATWA = 'https://kurul.diyanet.gov.tr/tr/fetva/';

/** En çok sorulan iki durum: imamın arkasında ve kendi başına */
export const TRAVEL_WHERE: { icon: 'kaaba' | 'hotel'; title: T3; text: T3 }[] = [
  {
    icon: 'kaaba',
    title: { tr: 'Harem’de imamın arkasında', en: 'In the Haram, behind the imam', ar: 'في الحرم خلف الإمام' },
    text: { tr: 'İmamla birlikte tam kılarsınız: öğle, ikindi ve yatsı dört rekât.', en: 'You pray in full with the imam: four rak‘ahs for Dhuhr, Asr and Isha.', ar: 'تصلي مع الإمام صلاة تامة: الظهر والعصر والعشاء أربع ركعات.' },
  },
  {
    icon: 'hotel',
    title: { tr: 'Otelde ya da yolda, kendiniz', en: 'On your own, at the hotel or on the road', ar: 'وحدك في الفندق أو في الطريق' },
    text: { tr: 'Yolcuysanız öğle, ikindi ve yatsının farzını iki rekât kılarsınız.', en: 'As a traveller you pray two rak‘ahs for the fard of Dhuhr, Asr and Isha.', ar: 'إن كنت مسافرًا صليت فرض الظهر والعصر والعشاء ركعتين.' },
  },
];
export const TRAVEL_POINTS: T3[] = [
  {
    tr: 'Yaklaşık 90 km ya da daha uzağa gitmek üzere yola çıkan dinen yolcudur (seferî). Mekke’de ya da Medine’de 15 günden az kalacaksanız orada da yolcu sayılırsınız.',
    en: 'Someone who sets out for a place about 90 km away or more is a traveller. If you will stay in Makkah or Madinah for less than 15 days, you are still a traveller there.',
    ar: 'من خرج قاصدًا مكانًا يبعد نحو 90 كم فأكثر فهو مسافر. وإن كنت ستقيم في مكة أو المدينة أقل من 15 يومًا فأنت مسافر فيها أيضًا.',
  },
  {
    tr: 'Bir şehirde 15 gün ya da daha uzun kalacaksanız orada yolcu sayılmazsınız; bütün namazları tam kılarsınız.',
    en: 'If you will stay in one city for 15 days or more, you are not a traveller there and pray every prayer in full.',
    ar: 'وإن كنت ستقيم في مدينة واحدة 15 يومًا فأكثر فلست مسافرًا فيها، وتصلي الصلوات كلها تامة.',
  },
  {
    tr: 'Grubunuzun imamı da yolcuysa ona uyunca iki rekât kılarsınız.',
    en: 'If your group’s imam is also a traveller, you pray two rak‘ahs behind him.',
    ar: 'وإن كان إمام مجموعتك مسافرًا مثلك فالصلاة خلفه ركعتان.',
  },
  {
    tr: 'Sünnetleri kılarsanız rekât sayısı değişmez. Vitir üç rekâttır.',
    en: 'If you pray the sunnahs, their number does not change. Witr is three rak‘ahs.',
    ar: 'السنن إن صليتها لا يتغير عدد ركعاتها. والوتر ثلاث ركعات.',
  },
  {
    tr: 'Cuma namazı yolcuya farz değildir. Harem’de cumayı kılarsanız öğleyi ayrıca kılmazsınız.',
    en: 'Friday prayer is not obligatory for a traveller. If you pray it in the Haram, you do not pray Dhuhr as well.',
    ar: 'الجمعة ليست فرضًا على المسافر. فإن صليتها في الحرم فلا تصلِّ الظهر بعدها.',
  },
  {
    tr: 'Şâfiîlere göre giriş ve çıkış günleri dışında dört gün ya da daha uzun kalan tam kılar.',
    en: 'In the Shafi‘i school, someone staying four days or more, not counting the days of arrival and departure, prays in full.',
    ar: 'وعند الشافعية: من يقيم أربعة أيام فأكثر، غير يومي الدخول والخروج، يتمّ صلاته.',
  },
];
export const TRAVEL_LINKS: FatwaLink[] = [
  { title: { tr: 'Umrede seferîlik', en: 'Travel rulings during Umrah', ar: 'أحكام السفر في العمرة' }, url: `${FATWA}umreye-gidenler-seferilik-hukumleri-acisindan-mekke-ve-medinede-namazlarini-nasil-kilarlar/009d3a5e-4dc0-4a27-090b-08dd1c135351` },
  { title: { tr: 'Seferî imam', en: 'An imam who is a traveller', ar: 'إمامة المسافر' }, url: `${FATWA}seferi-olan-kisi-namaz-kildirabilir-mi/0193c42d-5c40-77be-1060-5355d8ff859b` },
];

export const FUNERAL_INTRO: T3 = {
  tr: 'Harem’de farz namazlardan sonra çoğu zaman cenaze namazı kılınır. Namaz bitince “es-salâtü ale’l-emvât” (ölenler için namaz) diye duyurulur. Rükû ve secde yoktur, ayakta dört tekbirle kılınır. Kadınlar da kılar.',
  en: 'In the Haram a funeral prayer often follows the obligatory prayers. When the prayer ends you hear “as-salatu ‘ala al-amwat” (prayer for the dead). There is no bowing or prostration: you stand and say four takbirs. Women pray it too.',
  ar: 'كثيرًا ما تُصلى صلاة الجنازة في الحرم بعد الفرائض، ويُعلن عنها عقب الصلاة بنداء «الصلاة على الأموات». ليس فيها ركوع ولا سجود، بل تُصلى قيامًا بأربع تكبيرات. وتصليها النساء أيضًا.',
};
/** İlki niyet, sonra dört tekbir. `dua`: cenaze duası bu adımın altında */
export const FUNERAL_STEPS: { title: T3; text: T3; dua?: boolean }[] = [
  {
    title: { tr: 'Niyet', en: 'Intention', ar: 'النية' },
    text: {
      tr: '“Niyet ettim Allah rızası için, imamın namazını kılacağı cenazenin namazını kılmaya, uydum imama.” Ölenin erkek mi kadın mı olduğunu bilmiyorsanız böyle niyet etmek yeter.',
      en: '“I intend, for the sake of Allah, to pray the funeral prayer for the deceased the imam is praying for, following the imam.” This is enough if you do not know whether it is a man or a woman.',
      ar: 'انوِ أن تصلي لله تعالى على من يصلي عليه الإمام مقتديًا به. ويكفيك هذا إن لم تعلم أرجل هو أم امرأة.',
    },
  },
  {
    title: { tr: 'Birinci tekbir', en: 'First takbir', ar: 'التكبيرة الأولى' },
    text: {
      tr: 'Eller kaldırılıp bağlanır. Sübhâneke, “ve celle senâük” sözüyle birlikte okunur.',
      en: 'Raise your hands, then fold them. Recite Subhanaka together with the words “wa jalla thana’uk”.',
      ar: 'ارفع يديك ثم اقبضهما، واقرأ «سبحانك اللهم وبحمدك» مع زيادة «وجل ثناؤك».',
    },
  },
  {
    title: { tr: 'İkinci tekbir', en: 'Second takbir', ar: 'التكبيرة الثانية' },
    text: {
      tr: 'Eller kaldırılmaz. Allâhümme salli ve Allâhümme bârik okunur.',
      en: 'Do not raise your hands. Recite Allahumma salli and Allahumma barik.',
      ar: 'لا ترفع يديك، واقرأ الصلاة على النبي ﷺ كما في التشهد.',
    },
  },
  {
    title: { tr: 'Üçüncü tekbir', en: 'Third takbir', ar: 'التكبيرة الثالثة' },
    dua: true,
    text: {
      tr: 'Eller kaldırılmaz. Aşağıdaki cenaze duası okunur. Bilmeyen, dua niyetiyle Fâtiha’yı ya da bildiği bir duayı okur.',
      en: 'Do not raise your hands. Recite the funeral du‘a below. If you do not know it, recite al-Fatihah as a du‘a, or any du‘a you know.',
      ar: 'لا ترفع يديك، وادعُ بدعاء الجنازة أدناه. ومن لا يحفظه يقرأ الفاتحة بنية الدعاء أو يدعو بما يحفظ.',
    },
  },
  {
    title: { tr: 'Dördüncü tekbir ve selam', en: 'Fourth takbir and salam', ar: 'التكبيرة الرابعة والتسليم' },
    text: {
      tr: 'Bir şey okunmaz; önce sağa, sonra sola selam verilir. Öbür üç mezhepte yalnız sağa selam vermek vâciptir; imam tek selam verebilir.',
      en: 'Recite nothing; give salam to the right, then to the left. In the other three schools only the salam to the right is required, so the imam may give just one.',
      ar: 'لا تقرأ شيئًا، ثم سلّم عن يمينك ثم عن يسارك. وفي المذاهب الثلاثة الأخرى الواجب تسليمة واحدة عن اليمين، فقد يكتفي الإمام بها.',
    },
  },
];
export const FUNERAL_LATE: T3 = {
  tr: 'Geç kaldıysanız imamın sıradaki tekbirini bekleyip onunla başlayın. İmam selam verince kaçırdığınız tekbirleri dua okumadan alın ve selam verin.',
  en: 'If you arrive late, wait for the imam’s next takbir and begin with it. When he gives salam, say the takbirs you missed without any du‘a, then give salam.',
  ar: 'إن تأخرت فانتظر تكبيرة الإمام التالية وابدأ معها. فإذا سلّم فأتِ بما فاتك من التكبيرات دون دعاء ثم سلّم.',
};
/** Arapça metin sunnah.com'dan (İbn Mâce, 1498), olduğu gibi */
export const FUNERAL_DUA: DuaText = {
  id: 'cenaze',
  ar: 'اللَّهُمَّ اغْفِرْ لِحَيِّنَا وَمَيِّتِنَا وَشَاهِدِنَا وَغَائِبِنَا وَصَغِيرِنَا وَكَبِيرِنَا وَذَكَرِنَا وَأُنْثَانَا اللَّهُمَّ مَنْ أَحْيَيْتَهُ مِنَّا فَأَحْيِهِ عَلَى الإِسْلاَمِ وَمَنْ تَوَفَّيْتَهُ مِنَّا فَتَوَفَّهُ عَلَى الإِيمَانِ اللَّهُمَّ لاَ تَحْرِمْنَا أَجْرَهُ وَلاَ تُضِلَّنَا بَعْدَهُ',
  tr: 'Allâhümmağfir li-hayyinâ ve meyyitinâ ve şâhidinâ ve gâibinâ ve sağîrinâ ve kebîrinâ ve zekerinâ ve ünsânâ. Allâhümme men ahyeytehû minnâ fe ahyihî ale’l-islâm ve men teveffeytehû minnâ fe teveffehû ale’l-îmân. Allâhümme lâ tahrimnâ ecrahû ve lâ tudillenâ ba’deh',
  mean: {
    tr: 'Allah’ım! Dirimizi ve ölümüzü, burada olanımızı ve olmayanımızı, küçüğümüzü ve büyüğümüzü, erkeğimizi ve kadınımızı bağışla. Allah’ım! Bizden yaşattığını İslâm üzere yaşat, canını aldığını iman üzere al. Allah’ım! Bizi onun ecrinden mahrum bırakma ve ondan sonra bizi saptırma.',
    en: 'O Allah, forgive our living and our dead, those present and those absent, our young and our old, our men and our women. O Allah, whomever of us You keep alive, keep alive in Islam, and whomever of us You take, take in faith. O Allah, do not deprive us of the reward for them, and do not let us go astray after them.',
    ar: '',
  },
  ref: 'İbn Mâce, 1498',
};
export const FUNERAL_LINKS: FatwaLink[] = [
  { title: { tr: 'Cenaze namazı nasıl kılınır?', en: 'How the funeral prayer is performed', ar: 'كيفية صلاة الجنازة' }, url: `${FATWA}cenaze-namazi-nasil-kilinir/0193c42d-5ff0-7a8b-b744-96f510e9362a` },
];

export const KERAHAT_NAMES: Record<'sunrise' | 'noon' | 'sunset', T3> = {
  sunrise: { tr: 'Güneş doğarken', en: 'At sunrise', ar: 'عند الشروق' },
  noon: { tr: 'Öğleden hemen önce', en: 'Just before Dhuhr', ar: 'قبيل الظهر' },
  sunset: { tr: 'Güneş batarken', en: 'Before sunset', ar: 'قبيل الغروب' },
};
export const KERAHAT_RULE: T3 = {
  tr: 'Bu üç vakitte namaz kılınmaz; yalnız o günün ikindi namazı güneş batarken de kılınır. Süreler yaklaşıktır.',
  en: 'No prayer is offered at these three times, except that the same day’s Asr may still be prayed before sunset. The times are approximate.',
  ar: 'لا يُصلَّى في هذه الأوقات الثلاثة، إلا عصر اليوم نفسه فيُصلَّى ولو قبيل الغروب. والأوقات تقريبية.',
};
export const KERAHAT_POINTS: T3[] = [
  {
    tr: 'Sabah namazından sonra güneş doğana, ikindi namazından sonra akşam olana dek nafile namaz da kılınmaz. Kaza namazı bu üç vakit dışında kılınabilir.',
    en: 'After Fajr until sunrise, and after Asr until Maghrib, voluntary prayers are not offered either. Make-up prayers may be offered outside the three times above.',
    ar: 'ولا تُصلَّى النوافل بعد صلاة الفجر حتى الشروق، ولا بعد صلاة العصر حتى المغرب. أما القضاء فيجوز في غير الأوقات الثلاثة المذكورة.',
  },
  {
    tr: 'Tavaf her vakitte yapılır. Tavaf namazı bu vakitlere rastlarsa Hanefîlere göre vakit çıkınca kılınır; Şâfiîlere göre beklemek gerekmez.',
    en: 'Tawaf may be performed at any time. If its prayer falls in one of these times, Hanafis pray it once the time has passed; in the Shafi‘i school there is no need to wait.',
    ar: 'الطواف جائز في كل وقت. فإن وافقت ركعتا الطواف هذه الأوقات فعند الحنفية تُصلَّيان بعد خروجها، وعند الشافعية لا يلزم الانتظار.',
  },
];
export const KERAHAT_LINKS: FatwaLink[] = [
  { title: { tr: 'Mekruh vakitler', en: 'Disliked times', ar: 'أوقات الكراهة' }, url: `${FATWA}mekruh-vakitler-hangileridir-hangi-vakitlerde-kaza-ve-hangi/0193c42d-52b7-7186-d5b4-f1d3c950ad73` },
  { title: { tr: 'Mekruh vakitlerde tavaf namazı', en: 'The prayer of tawaf at disliked times', ar: 'ركعتا الطواف في أوقات الكراهة' }, url: `${FATWA}namaz-kilinmasi-mekruh-olan-vakitlerde-tavaf-namazi-kilinabilir-mi-/0193c42d-79dd-76e9-8045-dba549289721` },
];
/** Tavaf bitince: Hanefîlere göre namaz şimdi kılınmıyorsa ne zaman kılınacağı ({t}: saat) */
export const TAWAF_WAIT: Record<'morning' | 'noon' | 'afternoon', T3> = {
  morning: {
    tr: 'Sabah namazından sonra tavaf namazı, Hanefîlere göre güneş doğup kerahat çıkınca kılınır (≈ {t}). Şâfiîlere göre beklemek gerekmez.',
    en: 'After Fajr, Hanafis pray the two rak‘ahs of tawaf once the sun has risen and the disliked time has passed (≈ {t}). In the Shafi‘i school there is no need to wait.',
    ar: 'بعد صلاة الفجر تُصلَّى ركعتا الطواف عند الحنفية إذا طلعت الشمس وخرج وقت الكراهة (≈ {t}). وعند الشافعية لا يلزم الانتظار.',
  },
  noon: {
    tr: 'Şu an kerahat vakti. Tavaf namazı, Hanefîlere göre öğle vakti girince ({t}) kılınır. Şâfiîlere göre beklemek gerekmez.',
    en: 'This is a disliked time. Hanafis pray the two rak‘ahs of tawaf when Dhuhr begins ({t}). In the Shafi‘i school there is no need to wait.',
    ar: 'الآن وقت كراهة. وتُصلَّى ركعتا الطواف عند الحنفية إذا دخل وقت الظهر ({t}). وعند الشافعية لا يلزم الانتظار.',
  },
  afternoon: {
    tr: 'İkindi namazından sonra tavaf namazı, Hanefîlere göre akşam vakti girince ({t}) kılınır. Şâfiîlere göre beklemek gerekmez.',
    en: 'After Asr, Hanafis pray the two rak‘ahs of tawaf when Maghrib begins ({t}). In the Shafi‘i school there is no need to wait.',
    ar: 'بعد صلاة العصر تُصلَّى ركعتا الطواف عند الحنفية إذا دخل وقت المغرب ({t}). وعند الشافعية لا يلزم الانتظار.',
  },
};
