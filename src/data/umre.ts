// Umre rehberi ve sa'y içeriği. Fıkhî bilgiler Diyanet İşleri Başkanlığı'nın Hac ve Umre İlmihali'ne
// (Hanefî mezhebi) göre özetlenmiştir; hadis numaraları sunnah.com numaralandırmasıyla. İngilizce ve Arapça metinler
// Türkçesinin çevirisidir. Bir ilahiyatçıya kontrol ettirilmesi bekleniyor (yol haritası).
import type { IconName } from '@/components/Icon';
import { DUA_LIB } from './duas';
import type { DuaText } from './tawaf';
import { MAQAM_AYAH } from './tawaf';

/** Üç dilde metin; üçü de zorunlu (önceden Arapçası olmayan metin İngilizce görünüyordu, 0.28.0). */
export type T3 = { tr: string; en: string; ar: string };

const lib = (id: string) => {
  for (const c of DUA_LIB) for (const d of c.items) if (d.id === id && 'ar' in d) return d as DuaText;
  throw new Error(`dua yok: ${id}`);
};

export const TELBIYE = lib('telbiye');
export const ENTER_MOSQUE = lib('enter');
export const SAFA_DHIKR = lib('safa-dhikr');

export const SAFA_AYAH: DuaText = {
  id: 'safa-ayah-text',
  ar: 'إِنَّ الصَّفَا وَالْمَرْوَةَ مِنْ شَعَائِرِ اللَّهِ، أَبْدَأُ بِمَا بَدَأَ اللَّهُ بِهِ',
  tr: 'İnne’s-Safâ ve’l-Mervete min şeâirillâh. Ebdeü bimâ bedeallâhü bih',
  mean: {
    tr: 'Şüphesiz Safâ ile Merve Allah’ın nişanelerindendir. Allah’ın başladığı yerden başlıyorum.',
    en: 'Indeed, Safa and Marwah are among the symbols of Allah. I begin with what Allah began with.',
    ar: '',
  },
  when: { tr: 'Safâ’ya ilk yaklaşırken (yalnız birinci şavtın başında)', en: 'When first approaching Safa (only at the start)', ar: 'عند الدنو من الصفا أول مرة' },
  ref: 'Bakara 158 · Müslim, 1218',
};

export const SAY_BETWEEN: DuaText = {
  id: 'say-between',
  ar: 'رَبِّ اغْفِرْ وَارْحَمْ، إِنَّكَ أَنْتَ الْأَعَزُّ الْأَكْرَمُ',
  tr: 'Rabbi’ğfir verham, inneke ente’l-eazzü’l-ekram',
  mean: {
    tr: 'Rabbim! Bağışla ve merhamet et; şüphesiz sen en güçlü, en cömert olansın.',
    en: 'My Lord, forgive and have mercy; You are the Most Mighty, the Most Generous.',
    ar: '',
  },
  when: { tr: 'Safâ ile Merve arasında', en: 'Between Safa and Marwah', ar: 'بين الصفا والمروة' },
  ref: 'İbn Mes’ûd ve İbn Ömer’in sa’yde okuduğu (İbn Ebî Şeybe, Musannef) — sahabe uygulaması',
};

export type UmreStep = {
  id: string;
  icon: IconName;
  title: T3;
  summary: T3;
  todo: T3[];
  duas?: DuaText[];
  /** Sık yapılan hatalar ve (varsa) cezası */
  mistakes?: { text: T3; penalty?: T3 }[];
  action?: { label: T3; to: string; icon: IconName };
  /** Niyet metni gibi vurgulu kart */
  callout?: { title: T3; text: T3; note?: T3 };
};

export const UMRE_STEPS: UmreStep[] = [
  {
    id: 'mikat',
    icon: 'flag',
    title: { tr: 'Mîkat ve hazırlık', en: 'Miqat and preparation', ar: 'الميقات والاستعداد' },
    summary: {
      tr: 'Umreye niyetli olan, mîkat sınırını geçmeden ihrama girer.',
      en: 'Anyone intending umrah enters ihram before crossing the miqat boundary.',
      ar: 'من أراد العمرة أحرم قبل مجاوزة الميقات.',
    },
    todo: [
      {
        tr: 'Türkiye’den uçakla doğrudan Cidde’ye gidenler, uçak Cuhfe (Râbiğ) hizasına gelmeden ihrama girer. Mîkata yaklaşıldığı genellikle anons edilir; ihram kıyafeti evde ya da havalimanında giyilebilir, niyet ve telbiye uçakta mîkattan önce yapılır.',
        en: 'If you fly directly to Jeddah, enter ihram before the plane reaches the line of al-Juhfah (Rabigh). The crew usually announces it; you may put on the ihram garments at home or at the airport and make the intention and talbiyah on the plane before the miqat.',
        ar: 'من سافر بالطائرة من تركيا إلى جدة مباشرة أحرم قبل أن تحاذي الطائرة الجحفة (رابغ). ويُعلن عادةً عند الاقتراب من الميقات؛ ويمكن لبس ثياب الإحرام في البيت أو في المطار، ثم تكون النية والتلبية في الطائرة قبل الميقات.',
      },
      {
        tr: 'Önce Medine’ye gidenler, Mekke’ye çıkarken Zülhuleyfe (Âbâr-ı Ali, Mîkat Mescidi) mîkatında ihrama girer.',
        en: 'If you go to Madinah first, enter ihram at Dhul-Hulayfah (Abyar Ali, the Miqat Mosque) on the way to Makkah.',
        ar: 'من ذهب إلى المدينة أولًا أحرم من ذي الحليفة (أبيار علي، مسجد الميقات) عند توجهه إلى مكة.',
      },
      {
        tr: 'Mekke’de bulunanlar (ör. ikinci umre için) Harem sınırının dışına çıkar; çoğunlukla Ten’îm’deki Hz. Âişe Mescidi ya da Ci’râne’de ihrama girilir.',
        en: 'If you are already in Makkah (e.g. for another umrah), go outside the Haram boundary, usually to the Aisha Mosque at Tan‘im or to Ji‘ranah.',
        ar: 'من كان في مكة (لعمرة ثانية مثلًا) خرج إلى خارج حدود الحرم، وغالبًا إلى مسجد السيدة عائشة في التنعيم أو إلى الجعرانة.',
      },
      {
        tr: 'Tırnaklarınızı kesin, istenmeyen tüyleri temizleyin, gusül ya da abdest alın (sünnet). Bedene koku sürülebilir; ihram kumaşına sürülmez.',
        en: 'Trim your nails, remove unwanted hair, and take a ghusl or wudu (sunnah). Perfume may be applied to the body, not to the ihram cloth.',
        ar: 'قلّم أظفارك وأزل الشعر غير المرغوب فيه، واغتسل أو توضأ (سنة). ويجوز تطييب البدن لا ثوب الإحرام.',
      },
    ],
    mistakes: [
      {
        text: { tr: 'Mîkatı ihramsız geçmek', en: 'Crossing the miqat without ihram', ar: 'مجاوزة الميقات بلا إحرام' },
        penalty: {
          tr: 'Dem gerekir. Geri dönüp mîkatta ihrama girer ve umrenin hiçbir işine başlamadan bunu yaparsa ceza düşer.',
          en: 'A dam (sacrifice) is due. It drops if you go back and enter ihram at the miqat before starting any rite.',
          ar: 'يلزم دم. ويسقط إن رجع فأحرم من الميقات قبل أن يشرع في شيء من أعمال العمرة.',
        },
      },
    ],
  },
  {
    id: 'ihram',
    icon: 'star',
    title: { tr: 'İhrama girme: niyet ve telbiye', en: 'Entering ihram: intention and talbiyah', ar: 'الإحرام: النية والتلبية' },
    summary: {
      tr: 'Hanefî mezhebine göre niyet ile telbiye birlikte yapılınca ihrama girilmiş olur.',
      en: 'In the Hanafi school, ihram begins when the intention is made together with the talbiyah.',
      ar: 'ينعقد الإحرام عند الحنفية بالنية مع التلبية.',
    },
    todo: [
      {
        tr: 'Erkekler: dikişsiz iki parça örtü giyer; biri belden aşağı (izâr), diğeri omuzlara (ridâ). Baş açık kalır; ayağın üstünü ve topukları açıkta bırakan terlik ya da sandalet giyilir.',
        en: 'Men: wear two unstitched cloths, one around the waist (izar) and one over the shoulders (rida). The head stays uncovered; wear sandals that leave the top of the foot and the heels uncovered.',
        ar: 'الرجال: يلبسون ثوبين غير مخيطين، إزارًا يستر ما تحت السرة ورداءً على الكتفين. ويبقى الرأس مكشوفًا، ويُلبس نعل يكشف ظهر القدم والعقبين.',
      },
      {
        tr: 'Kadınlar: tesettüre uygun normal elbiselerini giyer; yüz ve eller açık kalır, peçe ve eldiven takılmaz.',
        en: 'Women: wear their normal modest clothes; the face and hands stay uncovered — no niqab or gloves.',
        ar: 'النساء: يلبسن ثيابهن المعتادة الساترة، ويبقى الوجه والكفان مكشوفين، فلا نقاب ولا قفازين.',
      },
      {
        tr: 'Kerahat vakti değilse ihram için iki rekât namaz kılınır (sünnet); uçakta kılınamıyorsa terk edilir.',
        en: 'If it is not a disliked time, pray two rak‘ahs for ihram (sunnah); skip them if this is not possible on the plane.',
        ar: 'تُصلى ركعتان للإحرام في غير وقت الكراهة (سنة)، وتُتركان إن تعذرتا في الطائرة.',
      },
      {
        tr: 'Niyet edip telbiyeyi söyleyin. Erkekler telbiyeyi yüksek sesle, kadınlar kendi duyacakları kadar söyler. İhram boyunca sık sık tekrarlanır.',
        en: 'Make the intention and say the talbiyah. Men say it aloud; women say it so that they themselves hear it. Repeat it often while in ihram.',
        ar: 'انوِ وقل التلبية. يرفع الرجال بها أصواتهم، وتقولها المرأة بقدر ما تُسمع نفسها. وتُكرر كثيرًا طوال الإحرام.',
      },
      {
        tr: 'Umrede telbiye, tavafa başlarken Hacerü’l-Esved istilam edilince kesilir.',
        en: 'In umrah, the talbiyah stops when you begin tawaf by saluting the Black Stone.',
        ar: 'في العمرة تُقطع التلبية عند استلام الحجر الأسود في بداية الطواف.',
      },
    ],
    callout: {
      title: { tr: 'Niyet', en: 'Intention', ar: 'النية' },
      text: {
        tr: 'Allah’ım! Senin rızan için umre yapmak istiyorum. Onu bana kolaylaştır ve kabul eyle.',
        en: 'O Allah, I intend to perform umrah for Your sake. Make it easy for me and accept it from me.',
        ar: 'اللهم إني أريد العمرة فيسّرها لي وتقبّلها مني.',
      },
      note: {
        tr: 'Niyet kalpte yapılır; dille söylemek şart değildir.',
        en: 'The intention is in the heart; saying it aloud is not required.',
        ar: 'النية محلها القلب، ولا يشترط التلفظ بها.',
      },
    },
    duas: [TELBIYE],
  },
  {
    id: 'varis',
    icon: 'gate',
    title: { tr: 'Mekke’ye varış ve Mescid-i Haram’a giriş', en: 'Arriving in Makkah and entering the Haram', ar: 'الوصول إلى مكة ودخول المسجد الحرام' },
    summary: {
      tr: 'Otele yerleşip dinlenin; abdestli olarak Mescid-i Haram’a gidin.',
      en: 'Settle in and rest at your hotel; go to the Haram in a state of wudu.',
      ar: 'استقر في فندقك ثم توجه إلى المسجد الحرام على وضوء.',
    },
    todo: [
      {
        tr: 'Acele etmeyin: yorgunsanız önce dinlenin. İhram yasakları siz ihramdan çıkana kadar sürer.',
        en: 'There is no rush: rest first if you are tired. The ihram restrictions continue until you leave ihram.',
        ar: 'لا تستعجل: استرح أولًا إن كنت متعبًا. وتستمر محظورات الإحرام حتى تتحلل منه.',
      },
      {
        tr: 'Otelinizin konumunu kaydedin (Menü → Otelime dön); kalabalıkta dönüş yolunu bulmak kolaylaşır.',
        en: 'Save your hotel location (Menu → Back to my hotel); it makes finding your way back easier in the crowds.',
        ar: 'احفظ موقع فندقك (القائمة ← العودة إلى الفندق)؛ فذلك يسهّل عليك العودة في الزحام.',
      },
      {
        tr: 'Mescide sağ ayakla, giriş duasıyla girin. Hangi kapıdan gireceğinizi önceden seçin ve kapı numarasını not edin; buluşma yeri olarak da kullanın.',
        en: 'Enter with your right foot, saying the du‘a for entering. Choose your gate in advance and note its number; use it as your meeting point.',
        ar: 'ادخل المسجد بالرجل اليمنى مع دعاء الدخول. اختر الباب مسبقًا واحفظ رقمه، واجعله نقطة لقاء أيضًا.',
      },
      {
        tr: 'Kâbe’yi ilk gördüğünüzde dilediğiniz duayı edin, sonra tavaf için Mataf’a (Kâbe çevresi) ya da kalabalıksa üst katlara geçin.',
        en: 'When you first see the Kaaba, make any du‘a you wish, then go to the Mataf around the Kaaba, or to the upper floors if it is crowded.',
        ar: 'إذا رأيت الكعبة أول مرة فادعُ بما شئت، ثم انتقل للطواف إلى المطاف (حول الكعبة)، أو إلى الأدوار العليا عند الزحام.',
      },
    ],
    duas: [ENTER_MOSQUE],
    action: { label: { tr: 'Kapı ve yol tarifi', en: 'Gates and directions', ar: 'الأبواب والاتجاهات' }, to: '/harita', icon: 'map' },
  },
  {
    id: 'tavaf',
    icon: 'kaaba',
    title: { tr: 'Umre tavafı', en: 'Umrah tawaf', ar: 'طواف العمرة' },
    summary: {
      tr: 'Kâbe solunuzda kalacak şekilde, Hacerü’l-Esved hizasından başlayarak 7 şavt.',
      en: 'Seven rounds with the Kaaba on your left, starting in line with the Black Stone.',
      ar: 'سبعة أشواط تجعل فيها الكعبة عن يسارك مبتدئًا من محاذاة الحجر الأسود.',
    },
    todo: [
      { tr: 'Abdestli olun; tavafta abdest gerekir.', en: 'Be in wudu; it is required for tawaf.', ar: 'كن على وضوء؛ فالوضوء لازم للطواف.' },
      {
        tr: 'Erkekler: tavaftan önce ıztıba yapar (ridânın ortası sağ koltuk altından geçirilip ucu sol omza atılır) ve ilk üç şavtta remel yapar (kısa adımlarla, omuzları silkerek çabuk yürümek). Kalabalıkta remel yapılamıyorsa terk edilir.',
        en: 'Men: uncover the right shoulder before tawaf (idtiba) and walk briskly with short steps in the first three rounds (ramal). Skip ramal if the crowd does not allow it.',
        ar: 'الرجال: يضطبعون قبل الطواف (يُجعل وسط الرداء تحت الإبط الأيمن وطرفه على الكتف الأيسر)، ويرملون في الأشواط الثلاثة الأولى (مشي سريع بخطى قصيرة مع هز الكتفين). ويُترك الرمل إن لم يتيسر في الزحام.',
      },
      { tr: 'Hacerü’l-Esved hizasında istilam edip başlayın; her şavtın başında tekrarlayın.', en: 'Begin by saluting the Black Stone from its line; repeat at the start of each round.', ar: 'ابدأ باستلام الحجر الأسود من محاذاته، وكرر ذلك في أول كل شوط.' },
      { tr: 'Hatîm’in (yarım daire duvar) dışından yürüyün; Rükn-i Yemânî ile Hacerü’l-Esved arasında “Rabbenâ âtinâ” okuyun.', en: 'Walk outside the Hatim (the semicircular wall); between the Yemeni Corner and the Black Stone recite “Rabbana atina”.', ar: 'طف من خارج الحطيم (الجدار نصف الدائري)، واقرأ بين الركن اليماني والحجر الأسود «ربنا آتنا».' },
      { tr: 'Tavaf asistanı şavtları GPS ile sayar ve her köşede ne yapacağınızı söyler.', en: 'The tawaf assistant counts rounds by GPS and tells you what to do at each corner.', ar: 'يعدّ مساعد الطواف الأشواط بنظام GPS ويخبرك بما تفعله عند كل ركن.' },
    ],
    mistakes: [
      { text: { tr: 'Hatîm’in içinden geçmek', en: 'Passing inside the Hatim', ar: 'المرور من داخل الحطيم' }, penalty: { tr: 'O şavt sayılmaz; yeniden yapılır.', en: 'That round does not count and must be redone.', ar: 'لا يُحسب ذلك الشوط ويُعاد.' } },
      { text: { tr: 'Şavt sayısında şüphe', en: 'Doubt about the number of rounds', ar: 'الشك في عدد الأشواط' }, penalty: { tr: 'Az olan esas alınır ve tamamlanır.', en: 'Take the lower number and complete the rest.', ar: 'يُبنى على الأقل ويُكمل الباقي.' } },
      {
        text: { tr: 'Abdestsiz tavaf', en: 'Tawaf without wudu', ar: 'الطواف بلا وضوء' },
        penalty: { tr: 'Tavaf abdestle yeniden yapılır; yapılmazsa dem gerekir.', en: 'Repeat the tawaf with wudu; otherwise a dam is due.', ar: 'يُعاد الطواف على وضوء، وإلا لزم دم.' },
      },
      {
        text: { tr: 'Yürüyebildiği hâlde sandalye ya da arabayla tavaf etmek', en: 'Doing tawaf in a wheelchair or cart although able to walk', ar: 'الطواف على كرسي أو عربة مع القدرة على المشي' },
        penalty: { tr: 'Gücü yetenin yürümesi vâciptir; tavaf yürüyerek yeniden yapılır, yapılmazsa dem gerekir.', en: 'Walking is wajib for those who are able; repeat the tawaf on foot, otherwise a dam is due.', ar: 'المشي واجب على القادر؛ يُعاد الطواف ماشيًا، وإلا لزم دم.' },
      },
      { text: { tr: 'Hacerü’l-Esved’e ulaşmak için itişmek', en: 'Pushing to reach the Black Stone', ar: 'التدافع للوصول إلى الحجر الأسود' }, penalty: { tr: 'Ceza gerektirmez ama başkasına eziyet günahtır; uzaktan selamlamak yeterlidir.', en: 'No penalty, but harming others is sinful; saluting from a distance is enough.', ar: 'لا كفارة فيه، لكن إيذاء الناس إثم؛ وتكفي الإشارة إليه من بعيد.' } },
    ],
    action: { label: { tr: 'Tavaf asistanını aç', en: 'Open the tawaf assistant', ar: 'افتح مساعد الطواف' }, to: '/tavaf', icon: 'kaaba' },
  },
  {
    id: 'namaz',
    icon: 'water',
    title: { tr: 'Tavaf namazı ve Zemzem', en: 'Prayer of tawaf and Zamzam', ar: 'ركعتا الطواف وزمزم' },
    summary: {
      tr: 'İki rekât tavaf namazı (Hanefî’ye göre vâcip), ardından Zemzem.',
      en: 'Two rak‘ahs of tawaf (wajib in the Hanafi school), then Zamzam.',
      ar: 'ركعتا الطواف (واجبتان عند الحنفية) ثم زمزم.',
    },
    todo: [
      { tr: 'Erkekler omzunu örter (ıztıba biter).', en: 'Men cover the right shoulder again (idtiba ends).', ar: 'يستر الرجال الكتف الأيمن (انتهى الاضطباع).' },
      {
        tr: 'Mümkünse Makam-ı İbrâhîm’in arkasında, kalabalıksa mescidin herhangi bir yerinde iki rekât kılın; birinci rekâtta Kâfirûn, ikincide İhlâs okumak sünnettir. Kerahat vaktine denk gelirse vakit çıkınca kılınır.',
        en: 'Pray two rak‘ahs behind the Maqam if possible, otherwise anywhere in the mosque; it is sunnah to recite al-Kafirun and al-Ikhlas. If it is a disliked time, pray them when it ends.',
        ar: 'صلِّ ركعتين خلف مقام إبراهيم إن تيسر، وإلا ففي أي مكان من المسجد؛ ويُسن أن تقرأ «الكافرون» في الأولى و«الإخلاص» في الثانية. وإن وافق ذلك وقت كراهة فصلِّهما بعد خروجه.',
      },
      { tr: 'Zemzem içip dua edin.', en: 'Drink Zamzam and make du‘a.', ar: 'اشرب من ماء زمزم وادعُ.' },
      { tr: 'İsterseniz kalabalık değilse Mültezem’de dua edin; sonra Hacerü’l-Esved’i bir kez daha istilam edip Safâ’ya geçin.', en: 'If it is not crowded you may pray at the Multazam; then salute the Black Stone once more and go to Safa.', ar: 'إن لم يكن زحام فلك أن تدعو عند الملتزم، ثم استلم الحجر الأسود مرة أخرى وانتقل إلى الصفا.' },
    ],
    duas: [MAQAM_AYAH],
  },
  {
    id: 'say',
    icon: 'walk',
    title: { tr: 'Sa’y', en: 'Sa‘y', ar: 'السعي' },
    summary: {
      tr: 'Safâ’dan başlayıp Merve’de biten 7 şavt: Safâ → Merve bir, Merve → Safâ bir şavt.',
      en: 'Seven trips starting at Safa and ending at Marwah: Safa → Marwah is one, Marwah → Safa is another.',
      ar: 'سبعة أشواط تبدأ بالصفا وتنتهي بالمروة؛ الذهاب شوط والعودة شوط.',
    },
    todo: [
      { tr: 'Safâ’ya çıkınca Kâbe’ye dönüp tekbir getirin, aşağıdaki zikri okuyun ve dua edin; bunu üç kez yapın. Merve’de de aynısı yapılır.', en: 'On Safa, face the Kaaba, say takbir, recite the dhikr below and make du‘a, three times. Do the same on Marwah.', ar: 'إذا صعدت الصفا فاستقبل الكعبة وكبّر، وقل الذكر الآتي وادعُ، ثلاث مرات. وافعل مثل ذلك على المروة.' },
      { tr: 'Yeşil ışıklarla işaretli bölümde erkekler hafifçe koşar (hervele); kadınlar normal yürür.', en: 'In the section marked by green lights, men jog lightly; women walk normally.', ar: 'يهرول الرجال في الجزء المحدد بالأضواء الخضراء، وتمشي النساء مشيًا معتادًا.' },
      { tr: 'Sa’y için abdest şart değildir ama abdestli olmak güzeldir. Özel hâldeki kadın da sa’y yapabilir (tavaftan sonra).', en: 'Wudu is not required for sa‘y but is recommended. A menstruating woman may perform sa‘y (after tawaf).', ar: 'لا يُشترط الوضوء للسعي لكنه مستحسن. ويجوز للحائض أن تسعى (بعد الطواف).' },
      { tr: 'Dinlenmek için ara verebilirsiniz. Gücü yetenin sa’yi yürüyerek yapması vâciptir; yürüyemeyen tekerlekli sandalye ya da elektrikli araba kullanır.', en: 'You may stop to rest. Walking is wajib for those who are able; those who cannot walk use a wheelchair or electric cart.', ar: 'لك أن تتوقف للراحة. والمشي في السعي واجب على القادر، ومن لا يستطيع المشي يستعمل الكرسي المتحرك أو العربة الكهربائية.' },
    ],
    duas: [SAFA_AYAH, SAFA_DHIKR, SAY_BETWEEN],
    mistakes: [
      { text: { tr: 'Merve’den başlamak', en: 'Starting at Marwah', ar: 'البدء من المروة' }, penalty: { tr: 'Merve’den Safâ’ya yürünen ilk yol sayılmaz.', en: 'The first trip from Marwah to Safa does not count.', ar: 'لا يُحسب المشي الأول من المروة إلى الصفا.' } },
      {
        text: { tr: 'Sa’yin tamamını ya da dört şavtını terk etmek', en: 'Leaving all of sa‘y, or four or more trips', ar: 'ترك السعي كله أو أربعة أشواط منه' },
        penalty: { tr: 'Sa’y vâciptir; özürsüz terk edilirse dem gerekir. Dörtten az şavt eksikse her şavt için bir sadaka.', en: 'Sa‘y is wajib; leaving it without excuse requires a dam. If fewer than four trips are missing, one sadaqah for each.', ar: 'السعي واجب؛ ومن تركه بلا عذر لزمه دم. وإن نقص أقل من أربعة أشواط فعن كل شوط صدقة.' },
      },
    ],
    action: { label: { tr: 'Sa’y sayacını aç', en: 'Open the sa‘y counter', ar: 'افتح عدّاد السعي' }, to: '/say', icon: 'walk' },
  },
  {
    id: 'tiras',
    icon: 'check',
    title: { tr: 'Tıraş ya da saç kısaltma: ihramdan çıkış', en: 'Shaving or shortening: leaving ihram', ar: 'الحلق أو التقصير والتحلل' },
    summary: {
      tr: 'Tıraş ya da kısaltmayla ihramdan çıkılır ve umre tamamlanır.',
      en: 'Shaving or shortening the hair ends ihram and completes the umrah.',
      ar: 'بالحلق أو التقصير يتحلل المعتمر وتتم العمرة.',
    },
    todo: [
      {
        tr: 'Erkekler başın tamamını tıraş eder (daha faziletli) ya da saçlarını kısaltır; Hanefî mezhebine göre başın en az dörtte birindeki saçlar parmak boğumu kadar (yaklaşık 2 cm) kısaltılır.',
        en: 'Men shave the whole head (more virtuous) or shorten the hair; in the Hanafi school at least a quarter of the head is shortened by a fingertip’s length (about 2 cm).',
        ar: 'يحلق الرجال الرأس كله (وهو أفضل) أو يقصّرون؛ وعند الحنفية يُقصَّر من ربع الرأس على الأقل قدر أنملة (نحو 2 سم).',
      },
      { tr: 'Kadınlar saçlarının uçlarından parmak boğumu kadar keser.', en: 'Women cut a fingertip’s length from the ends of their hair.', ar: 'تقص النساء من أطراف شعرهن قدر أنملة.' },
      { tr: 'Tıraş Harem sınırları içinde yapılır; Mes’a çıkışında berberler vardır.', en: 'It must be done within the Haram boundary; there are barbers near the exits of the Mas‘a.', ar: 'يكون الحلق داخل حدود الحرم؛ ويوجد حلاقون عند مخارج المسعى.' },
      { tr: 'Tıraştan sonra ihram yasakları sona erer. Allah kabul etsin!', en: 'After this, the ihram restrictions end. May Allah accept it!', ar: 'بعد الحلق تنتهي محظورات الإحرام. تقبّل الله!' },
    ],
    mistakes: [
      { text: { tr: 'Tıraştan önce normal kıyafet giymek, koku sürmek', en: 'Wearing normal clothes or perfume before shaving', ar: 'لبس الثياب المعتادة أو التطيب قبل الحلق' }, penalty: { tr: 'İhram yasağı sayılır; ilgili ceza gerekir (aşağıdaki listeye bakın).', en: 'Counts as an ihram violation; the relevant penalty applies (see the list below).', ar: 'يُعد من محظورات الإحرام وتلزم كفارته (انظر القائمة أدناه).' } },
      { text: { tr: 'Tıraşı Harem sınırı dışında yapmak', en: 'Shaving outside the Haram boundary', ar: 'الحلق خارج حدود الحرم' }, penalty: { tr: 'Ebû Hanîfe’ye göre dem gerekir.', en: 'According to Abu Hanifah, a dam is due.', ar: 'يلزم دم عند أبي حنيفة.' } },
    ],
  },
];

/** İhram yasakları ve Hanefî mezhebine göre cezaları (Diyanet, Hac ve Umre İlmihali). */
export const IHRAM_RULES: { rule: T3; penalty: T3 }[] = [
  {
    rule: { tr: 'Erkeklerin dikişli elbise giymesi ve başını örtmesi; kadınların peçe ve eldiven takması', en: 'Men wearing stitched clothes or covering the head; women wearing a face veil or gloves', ar: 'لبس الرجال المخيط وتغطية رؤوسهم، ولبس النساء النقاب والقفازين' },
    penalty: { tr: 'Bir gün ya da bir gece boyunca: dem. Daha kısa: sadaka.', en: 'For a full day or night: dam. Shorter: sadaqah.', ar: 'يومًا كاملًا أو ليلة كاملة: دم. وأقل من ذلك: صدقة.' },
  },
  {
    rule: { tr: 'Koku sürmek; kokulu sabun, şampuan, krem kullanmak', en: 'Using perfume, or scented soap, shampoo or cream', ar: 'التطيب، واستعمال الصابون أو الشامبو أو الكريم المعطّر' },
    penalty: { tr: 'Büyük bir organın tamamına: dem. Daha azına: sadaka.', en: 'On a whole major limb: dam. Less: sadaqah.', ar: 'عضو كبير كامل: دم. وأقل منه: صدقة.' },
  },
  {
    rule: { tr: 'Saç, sakal ve vücut tüylerini kesmek ya da koparmak', en: 'Cutting or removing hair from the head, beard or body', ar: 'قص شعر الرأس أو اللحية أو البدن أو نتفه' },
    penalty: { tr: 'Başın ya da sakalın en az dörtte biri: dem. Daha azı: sadaka.', en: 'A quarter of the head or beard or more: dam. Less: sadaqah.', ar: 'ربع الرأس أو اللحية فأكثر: دم. وأقل منه: صدقة.' },
  },
  {
    rule: { tr: 'Tırnak kesmek', en: 'Cutting nails', ar: 'تقليم الأظفار' },
    penalty: { tr: 'Bir el ya da ayağın beş tırnağı: dem. Daha azı: her tırnak için bir sadaka.', en: 'All five nails of one hand or foot: dam. Fewer: one sadaqah per nail.', ar: 'أظفار يد أو رجل كاملة (خمسة): دم. وأقل منها: صدقة عن كل ظفر.' },
  },
  {
    rule: { tr: 'Cinsel ilişki ve ön davranışları', en: 'Marital relations and foreplay', ar: 'الجماع ومقدماته' },
    penalty: {
      tr: 'Umre tavafının dört şavtı tamamlanmadan ilişki umreyi bozar: dem ve kaza gerekir. Sonra ama tıraştan önce: dem.',
      en: 'Before four rounds of the umrah tawaf it invalidates the umrah: dam and a make-up umrah. After that but before shaving: dam.',
      ar: 'الجماع قبل إتمام أربعة أشواط من طواف العمرة يفسدها: يلزم دم وقضاء. وبعد ذلك وقبل الحلق: دم.',
    },
  },
  {
    rule: { tr: 'Avlanmak; Harem bölgesinde kendiliğinden yetişen ağaç ve bitkileri koparmak', en: 'Hunting; cutting wild trees and plants in the Haram area', ar: 'الصيد، وقطع ما نبت بنفسه من شجر الحرم ونباته' },
    penalty: { tr: 'Değeri kadar bedel ödenir.', en: 'Its value must be paid.', ar: 'تُدفع قيمته.' },
  },
  {
    rule: { tr: 'Kavga, kötü söz, kul hakkına girmek', en: 'Quarrelling, foul speech, wronging others', ar: 'الجدال وبذيء الكلام والاعتداء على حقوق الناس' },
    penalty: { tr: 'Belirli bir cezası yoktur ama günahtır ve ihramın sevabını zedeler.', en: 'No set penalty, but it is sinful and harms the reward of ihram.', ar: 'ليست له كفارة محددة، لكنه إثم وينقص أجر الإحرام.' },
  },
];

export const RULES_NOTE: T3 = {
  tr: 'Dem: Harem bölgesinde kesilen bir koyun ya da keçi. Sadaka: bir fitre miktarı. Hanefî mezhebine göre bilmeden ya da unutarak işlenen yasak da ceza gerektirir; hastalık gibi bir özür varsa dem yerine üç gün oruç ya da altı fakiri doyurmak seçilebilir. Kesin hüküm için Diyanet’in Hac ve Umre İlmihali’ne ya da kafilenizdeki din görevlisine danışın.',
  en: 'Dam: a sheep or goat slaughtered in the Haram area. Sadaqah: the amount of zakat al-fitr. In the Hanafi school, a violation made unknowingly or by forgetting still requires the penalty; with a valid excuse such as illness, one may instead fast three days or feed six poor people. For a ruling on your case, ask a scholar or your group’s religious guide.',
  ar: 'الدم: ذبيحة من الضأن أو المعز تُذبح في الحرم. والصدقة: مقدار صدقة الفطر. وعند الحنفية تلزم الكفارة وإن وقع المحظور جهلًا أو نسيانًا؛ ومن كان له عذر كالمرض جاز له بدل الدم صيام ثلاثة أيام أو إطعام ستة مساكين. وللحكم في حالتك راجع دليل الحج والعمرة لرئاسة الشؤون الدينية التركية أو اسأل المرشد الديني لمجموعتك.',
};

export const SPECIAL_CASES: { title: T3; text: T3; to?: string; link?: T3 }[] = [
  {
    title: { tr: 'Özel hâldeki kadınlar', en: 'Women during menstruation', ar: 'المرأة الحائض' },
    text: {
      tr: 'İhrama girebilir ve tavaf dışındaki her şeyi yapabilir. Temizlenince gusül alıp tavaf eder, sonra sa’y ve kısaltma yapar.',
      en: 'She may enter ihram and do everything except tawaf. Once pure, she takes a ghusl and performs tawaf, then sa‘y and shortening.',
      ar: 'لها أن تُحرم وتفعل كل شيء إلا الطواف. فإذا طهرت اغتسلت وطافت ثم سعت وقصّرت.',
    },
  },
  {
    title: { tr: 'Yaşlılar ve hastalar', en: 'Elderly and sick pilgrims', ar: 'كبار السن والمرضى' },
    text: {
      tr: 'Yürüyemeyenler tavaf ve sa’yi tekerlekli sandalye ya da elektrikli arabayla yapabilir (gücü yetenin yürümesi vâciptir). Üst katlarda ve Mes’a’da bu hizmetler vardır.',
      en: 'Those who cannot walk may perform tawaf and sa‘y in a wheelchair or electric cart (walking is wajib for those who are able). These services are available on the upper floors and in the Mas‘a.',
      ar: 'يجوز لمن لا يستطيع المشي أن يطوف ويسعى على كرسي متحرك أو عربة كهربائية (والمشي واجب على القادر). وتتوفر هذه الخدمات في الأدوار العليا وفي المسعى.',
    },
    to: '/erisim',
    link: { tr: 'Sandalye ve araba nereden alınır?', en: 'Where to get a wheelchair or cart', ar: 'من أين تُؤخذ الكراسي والعربات؟' },
  },
  {
    title: { tr: 'Yeniden umre yapmak', en: 'Performing another umrah', ar: 'أداء عمرة أخرى' },
    text: {
      tr: 'Mekke’deyken yeni bir umre için Harem sınırının dışına çıkılır; en yakın yer Ten’îm’deki Hz. Âişe Mescidi’dir.',
      en: 'For another umrah while in Makkah, go outside the Haram boundary; the nearest place is the Aisha Mosque at Tan‘im.',
      ar: 'لأداء عمرة أخرى وأنت في مكة تخرج إلى خارج حدود الحرم؛ وأقرب موضع مسجد السيدة عائشة في التنعيم.',
    },
    to: '/mekke-rehber?bolum=umre',
    link: { tr: 'Yol tarifi ve bilmeniz gerekenler', en: 'Directions and what to know', ar: 'الاتجاهات وما ينبغي معرفته' },
  },
  {
    title: { tr: 'Çocuklar', en: 'Children', ar: 'الأطفال' },
    text: {
      tr: 'Çocuğun umresi geçerlidir ama farz olan haccın yerine geçmez; küçük çocuk adına niyeti velisi yapar.',
      en: 'A child’s umrah is valid but does not replace the obligatory Hajj; for a small child the guardian makes the intention.',
      ar: 'تصح عمرة الطفل لكنها لا تغني عن حجة الفريضة؛ وينوي الولي عن الطفل الصغير.',
    },
  },
];
