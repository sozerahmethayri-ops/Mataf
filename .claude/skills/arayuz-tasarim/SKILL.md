---
name: arayuz-tasarim
description: MATAF'ın görsel tasarım kuralları - kalem çizimi görünümü (parşömen, mürekkep kutular, fosforlu seçim, kalem yazısı başlıklar), renk belirteçleri ve paletler, anlam renkleri, WCAG AA, yazı ölçeği (T, fs, fsAr), aralık ve köşe, hazır parçalar (ui.tsx), sadelik, şablon görünümünden kaçınma, ana sayfa çizimi, harita etiketleri, kutu görünümü. Yeni ekran ya da kart kurarken; renk, tema, palet, yazı boyu, düzen, simge, ana sayfa, harita ya da kutu görünümünü değiştirirken; "tasarım", "görünüm", "renk", "daha güzel", "sade yap" denince kod yazmadan önce bu skilli oku.
---

# Arayüz tasarımı

Hedef kullanıcı çoğu teknolojiye uzak, yaşlı olabilen bir hacı ya da umreci; kalabalıkta, güneşte, tek elle kullanıyor. Her karar buna göre: büyük yazı, yüksek kontrast, tek dokunuş, ekranda bir ana eylem.

## Kalem çizimi (0.29.0, proje sahibinin isteği)

Uygulama eski bir el yazması defter gibi durur: parşömen üstünde mürekkep, suluboya ve hat kalemi. Örnek, proje sahibinin "Kalemin İzinden" videosudur. Parçalar `components/ink.tsx`'te, çizgiyi üreten saf mantık `services/ink.ts`'te (tohumlu: aynı kutu her çizimde aynı).

- **Kâğıt:** `ScreenRemount` her ekranın altına `Paper` ve kenar cetvelini (`EdgeRules`) koyar. Ekranın kök kabı zeminsiz kalır; `backgroundColor` kâğıdı örter. Gezginin dışında açılan tam ekran pencere `PaperView` ile sarılır. Haritanın üstünde duran düğme, alttan pencere ve onay kutusu `C.card` ya da `C.bg` ile dolu olur.
- **Kutu ve düğme:** `View`/`Pressable` yerine `InkView`/`InkPressable`; zemin, kenar ve köşeyi stilden okur, `line={false}` çizgiyi kaldırır. Yazı alanı `InkInput`.
- **Seçili öğe:** ilk çocuk olarak `InkMark` (fosforlu leke + yeşil halka), üstündeki yazı `C.ink`; koyu (`C.ink`) dolgu seçim göstermez. Hazırları `Chip` ve `Segmented` (haritanın üstünde `floating`); açık duran simge düğmesinin zemini `C.mark`. Tik `Tick`, işaret kutusu `InkCheck`, anahtar `InkSwitch`, ilerleme `InkBar`.
- **Ayırıcı ve süs:** satır arası `InkLine`, bölüm arası `InkRule` (altın cetvel), numara `Medal`, büyük yuvarlak `Rosette` (kıble, zikirmatik), haritanın üst ve alt kenarı `GoldEdges`, fotoğraf çerçevesi `GoldFrame`. Süslerde yazı yok: hat uydurulmaz.
- **Hareket:** seçim lekesi ve ana sayfadaki kalem yerel sürücüyle oynar; Ayarlar'da "Hareketleri azalt" ya da telefonun kendi hareket ayarı açıksa (`useTheme().still`, bileşen dışında `isStill()`) hiç oynamaz.
- **Android:** her `<Svg>` kendi boyunda bir bitmap tutar. Ekran boyu çerçeve `ink.tsx`'te dört ince şeritle çizilir; tam ekran `<Svg>` koyma.
- **Yeniden üretme:** çizimler `tools/pen/draw.py`, kâğıt `paper.py`, başlık yazıları `fonts.py`, açılış resmi `splash.mjs`; kullanım dosyaların başında.

## Renkler (`src/constants/theme.ts`)

Renkleri `C` nesnesinden çizim anında oku. Tema değişince `applyTheme` aynı nesneyi günceller ve ekranlar yeniden kurulur. Modül düzeyinde renkten türeyen stil varsa `onThemeChange` ile yenile. React Compiler `C.x`'i sabit sayıp saklar: temayla yeniden kurulmayan bileşende (kök, `_layout`, ekranların dışındaki pencere) renk eskide kalır; orada `key={useTheme().key}` ver, gezginin `colors`'unu oku ya da içeriği her açılışta kurulan alt bileşene koy (`DialogHost`). Kod içine sabit renk yazma. Paletin kâğıdı (`bg`) değişirse açılış ekranının zemini de değişir: `app.json`'da `expo-splash-screen` (Kiremit) ve `withPaletteSplash` (diğerleri). Değerler dosyada, yanlarında açıklamasıyla; hangisinin ne için olduğu:

| Belirteç | Ne için |
|---|---|
| `bg` / `card` / `surface` | parşömen / kart, düğme, pencere yaprağı / bastırılmış yüzey |
| `ink` / `ink2` / `muted` | ana yazı / uzun metin / ikincil yazı |
| `line` / `lineSoft` | mürekkep çerçeve / ayırıcı çizgi ve seçilmemiş düğmenin kenarı |
| `mark` / `ring` | seçimin fosforlu lekesi / yeşil halkası ve tik |
| `rule`, `navy`, `rubric` | cetvelin altın, lacivert ve kırmızı teli |
| `closed` / `limited` / `open` / `user` | kapalı / kısıtlı / açık / sizin konumunuz |
| `alarm`, `onAlarm` | acil durum ve silme düğmesinin dolu kırmızısı ve üstündeki yazı. `closed` düğme zemini olmaz: koyu temada yazı içindir, dolguda soluk pembe durur |
| `accent`, `accentTint`, `accentSoft`, `route` | kullanıcının paleti: bölüm başlığı, simge, bağlantı yazısı; açık zeminleri; rota çizgisi |
| `fill`, `onAccent` | ana düğmenin zemini ve üstündeki yazı. `accent` zemin olmaz: açık Altın'da yazı rengi koyu hardal, düğme sarıdır |
| `mapGround` | haritaların zemini; yol ve yapı tonları bundan türer (`onlineMapHtml.ts`, `scene/context.ts`) |

- **Paletler OKLCH'de kuruldu (0.30.0, proje sahibi "renkler garip görünüyor" dedi):** her paletin kâğıdı, çizgisi ve yazısı aynı ton açısındadır; doygunluk basamaktan basamağa artar, gri ya da çamurlu ara ton yok. Yeni ton eklerken aynı açıda kal.
- **Vurgu paleti:** Kullanıcı seçer: Kiremit (`kabe`, varsayılan; `LIGHT`/`DARK` onun tonlarıdır), Zümrüt (`zumrut`), Gece mavisi (`gece`), Altın (`altin`), Gül (`gul`). Kiremit dışındakiler kâğıdı, çizgiyi, yazıyı ve fosforlu lekeyi de kendi tonuna çeker (`PALETTES.*.light/dark`).
- **Haritadaki sabit renkler:** İğneler ve kategoriler her palette aynı renkte (haritanın açıklaması gibi). Aynı renk listede simge ya da nokta olunca `pinInk(renk)`: koyu temada açılır. Haritayla ilgisi olmayan simge paletindir (`C.accent`).
- **Yeşil:** yalnız anlam taşıdığı yerde: tamamlandı, secde âyeti, haritada cami iğnesi, tavafın başlangıç çizgisi ve WhatsApp. Süs, düğme ve kart paletindir (0.30.0: yeşil cami kartı Gül'de, yeşil düğme Gece'de sırıtıyordu). `green` dolgu ve simge içindir; yeşil yazıda `greenText` kullan (`green` koyu temada yazı olarak okunmuyordu).
- **Koyu tema:** 3B sahnede yüzey rengi `sceneColor`'dan geçer: koyu temada paletin tonuna çekilip koyulaşır. Rengini kendisi hesaplayan yüzeye `keep: true` yaz (`scene/context.ts`, `scene/tawafScene.ts`); yoksa iki kez koyulaşır.
- **Kontrast:** Her yeni renk çifti açık ve koyu temada WCAG AA'yı geçmeli. `scripts/check-logic.ts`'teki kontrast testleri bütün paletleri dener; yeni çifti oraya ekle.
- **Anlam renkleri sabit:**
  - kırmızı kapalı; yanında X simgesi olur, renk tek başına anlam taşımaz;
  - amber kısıtlı, deniz yeşili açık, turuncu rota;
  - mavi yalnız "siz" (kullanıcının konumu); aile üyesi renklerinde mavi yok. Cetvelin lacivert teli anlam taşımaz.
- **Palet her yerde:** Proje sahibinin isteğiyle (0.15.0) palet ekranın her yerinde hissedilir: kâğıt, çizgi, yazı ve seçim lekesi paletin tonunu taşır; simgeler, bölüm başlıkları ve ana düğme vurgu rengindedir.
- **Renkli zeminli kart:** Yalnız anlam taşıyınca kullanılır: durum renkleri, uyarı, seçili öğe, bugünkü adım, cuma.

## Yazı

- **Başlık yazısı:** Başlık, düğme, liste adı ve kart başlığı `hs(n)` ile (`T.h1`…`T.label` içinde hazır): Türkçe ve İngilizcede Charm, Arapçada Aref Ruqaa (`services/headFont.ts`). `n`, sistem yazısındaki karşılığıdır. Üstüne `fontWeight` ya da `fontSize` yazma (telefon yapay kalınlaştırır); `numberOfLines` verme (web'de ş ve f'nin kuyruğu kesilir). Kullanıcı Ayarlar'dan kapatabilir (`theme:prefs.plainHead`); `hs` o zaman kalın sistem yazısı döner, düzeni iki hâlde de dene.
- **Sistem yazısı:** Uzun metin, sayı, saat, çip ve alt sekme adı `fs(n)` ile sistem yazısında kalır: yaşlı göz küçük boyda hat yazısını seçemiyor. Dinî Arapça metin başlık hattıyla yazılmaz; Kur'an hatları için `dini-icerik` skilline bak.
- **Ölçek:** Ortak stiller `T`: `h1` 25, `h2` 18, `h3` 16, `label` 15, `section` 15,5 (vurgu renginde, cümle düzeninde) kalem yazısıyla; `body` 15 (satır 22), `muted` 13, `small` 12 sistem yazısıyla; `arabic` 24 (satır 40, sağa yaslı).
- **Büyütme:** Hepsi kullanıcının yazı ölçeğiyle büyür. Yeni boyları `fs(n)`, Arapça boyları `fsAr(n)` ile yaz. Telefonda React Native bunu telefonun kendi yazı ayarıyla bir kez daha çarpar: yazıya yer ayıran genişliği `fsShown(n)`, dar kaptaki yazının üst sınırını `fsMax(n, max)` ile ver, düzeni `getTextScale()` ile değiştir (üçü de telefonun ayarını katar). Düzeni "Çok büyük" yazı boyunda ve 320 px genişlikte de dene (Android'de "görüntü boyutu: en büyük" 411 dp'lik telefonu ~330 dp yapar); sığmayan yazı alt satıra inmeli, kesilmemeli. `Segmented` büyük yazıda uzun ada daha çok yer verir; dört-beş seçenekli satırda adlar kısa olsun.
- **SVG içindeki yazı:** `fontFamily={SVG_FONT}` ver (`components/SvgPrims.tsx`); yoksa web'de tırnaklı yazı tipine düşer.
- **Büyük harf:** Büyük harf dönüşümü yok; Türkçe "i" harfi "I" oluyordu.

## Biçim ve davranış

- **Ölçüler:** Aralık `S`: 4/8/12/16/20/24. Köşe `R`: 10/14/18/24/hap. Kart: `card` zemin, mürekkep çerçeve. Dokunma alanı en az 44 px.
- **Hazır parçalar** (`src/components/ui.tsx`): `Screen`, `Header`, `Card`, `Btn`, `Chip`, `ChipRow` (yana kayan çip satırı, kenara kadar uzanır), `Segmented`, `ListRow`, `SelectRow`, `SearchBox`, `ToggleRow` (aç/kapat; satırın her yeri dokunulur), `StatusPill` ve `T` stilleri. Yeni ekran `Screen` + `Header` ile kurulur. Simgeler `Icon.tsx`'teki yol tablosundadır; tabloda olmayan adı tür denetimi yakalar.
- **Ortak bileşenler:** alttan pencere `Sheet`; konum izni yokken `NeedLocation`; harita düğmeleri `MapControls`; dua kartı `DuaBlock`; rehber adımı `GuideParts` ve `GuideStepCard`; sayaç `CounterParts`; çubuk grafik `BarChart`. Onay penceresi için `services/dialog.ts` (`confirm`, `inform`): RN `Alert` web'de hiçbir şey yapmaz, Android'de sistemin gri kutusunu açar.
- **Ekran okuyucu:** Seçili, işaretli ve açık durumu `{...a11y('radio', { selected: on })}` ile ver (`ui.tsx`). `accessibilityState` web'de (iPhone) yok sayılır; `a11y` orada `aria-*` yazar.
- **Ekranın açık kalması:** `useAwake()` (`services/useAwake.ts`, web'de `useAwake.web.ts`); expo'nun `useKeepAwake`'i web'de ekrandan çıkarken hata veriyor ve uygulamaya dönünce kilidi yeniden almıyor.
- **Yazı alanı:** `InkInput` ya da `SearchBox`; çıplak `TextInput`'un imleci ve seçimi Android'de sistemin turkuazında kalır (seçilebilir `Text`'e de `selectionColor` ver). Yazı boyu `inputFs()` (`ui.tsx`). iPhone'da Safari 16 pikselden küçük yazılı alana dokununca sayfayı yakınlaştırıp öyle bırakır.
- **Uzun basma:** `role`'ü düğme olan öğelerde yazı seçimi web'de kapalıdır (`i18n/index.tsx`, `PRESS_CSS`). `role`'süz bir öğeye `onLongPress` verirsen `userSelect: 'none'` ekle; yoksa iPhone'da yazı seçilir ve basış yarım kalır.
- **Sadelik:** Ekranda bir ana eylem olur. İkincil seçenek katlanır satıra (`SelectRow`) ya da Menü aramasına gider.
- **Şablon (yapay zeka) görünümünden kaçın (0.13.5):**
  - simge renkli kare ya da daire zemine oturmaz, yazının yanında durur;
  - başlıkta büyük harf ve harf aralığı yok;
  - alt sekmeler eşit, ortada büyütülmüş düğme yok;
  - kısa arayüz metninde uzun tire (—) yok;
  - veri canlı değilse "canlı" yazılmaz;
  - Menü gruplu liste, ana sayfa kısayolları iki sütun.
- **Ana sayfa:** Üstte yakındaki İslam eserinin kalem ve suluboya çizimi (0.29.0; `components/HomeHero.tsx`): her açılışta bir kez kalemle açılır (videodaki sırayla: önce `<anahtar>-cizgi.webp` çizgileri, sonra boyalı resim), güneş batınca gece çizimi; altında adı (dokununca hikâyesi) ve atıf ("Çizim · fotoğraf: çeken · lisans"). Atıf hiç kaldırılmaz (lisans şartı). Çizimi olmayan yapıda altın çerçeveli fotoğraf (`GoldFrame`). Ayarlar'dan fotoğraf ya da gökyüzü seçilir; fotoğraf gelmezse gökyüzü: Mekke'de Kâbe, Saat Kulesi ve tavaf eden kalabalık; Medine'de Yeşil Kubbe; başka yerde cami.
  - Gökyüzünün rengi güneşin yüksekliğine göre değişir; güneş ve ay gerçek yerinde durur.
  - Animasyon yerel sürücüyle çalışır; yalnız ekran öndeyken ve `still` değilken oynar.
- **Kâbe çizimi (simge, açılış, gökyüzü):** Kapıya bakınca Hacerülesved köşesi soldadır ve kapı ona yakındır (`services/tawaf.ts`, `DOOR`); tavaf yukarıdan bakınca saat yönünün tersine akar. Gökyüzü sahnesi güneye bakar (Saat Kulesi arkada): orada Hatîm tarafı önde, kapı sol yüzdedir; şekil gerçek ölçülerden izdüşürülür (`sceneArt.tsx`). 0.29.0'a kadar simge ve sahne ayna görüntüsüydü.
- **Harita:**
  - Sokak haritasında her katman işine göre (zemin, yol, ana yol, bina, yeşil, su, yazı) paletten boyanır: tonlar `services/mapPaint.ts`'te, 3B sahnenin çevresi (`scene/context.ts`) aynı tonları okur; katman adından işe geçiş `onlineMapHtml.ts`'te (`role`). Stilin kendi rengi hiçbir yerde kalmaz: çarpma ya da filtreyle renk kaydırmak haki ve gri ara ton veriyordu. Ana yol turuncu olmaz (rota), su parlak mavi olmaz ("siz").
  - Sahnenin mürekkep kenarı `Prims`'in `ink` seçeneğinde.
  - Etiketler çakışmaz; yer yoksa gizlenir, hedef etiketi hep görünür.
  - Saat Kulesi yarı saydam çizilir.
  - Ölçek çubuğu ve "© OpenStreetMap" atfı her zaman durur.
  - Haritanın üstünü örten çubuk ve pencerenin yüksekliğini `OnlineMap`'e `padding` ile ver: iğneler, adları ve "Konumuma git" görünen alana göre yerleşir (düğmelere yer kendiliğinden ayrılır).
- **Kutular (0.22.0, proje sahibinin isteği: "Ezan Vakti Pro'ya benzesin"):**
  - Zemin seçili paletin koyu ya da açık tonudur, ya da uygulamanın temasını izler. Şeffaflık ayrı ayarlanır (varsayılan koyu ve %40 şeffaf).
  - Büyük, saniye saniye işleyen geri sayım; yer, miladi ve hicrî tarih.
  - Sıradaki vakit paletin vurgusunda dolu hapta ve `onAccent` yazıyla; geçen vakitler soluk.
  - Başka uygulamanın adı, simgesi ya da çizimi kullanılmaz; yalnız düzen ve özellikler benzer.
  - Adlarda hücre sayısı geçmez (başlatıcıya göre değişir): kare, geniş, uzun, tek satır, namaz takibi.
  - Kod kuralları için `kutu-gelistir` skilline bak.

## Bitirirken

Görünür her değişikliği web görüntüsünde gör: açık ve koyu tema, en az bir başka palet, Arapça, 320 px'te en büyük yazı. Bunun için `web-goruntu` skilline bak. Telefona özgü görünüm (kutular, bildirim) emülatörde görülür; bunun için `duman-testi` skilline bak.
