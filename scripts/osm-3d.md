# Gerçek 3D bina verisi (OpenStreetMap)

Ana haritadaki Mescid-i Haram, Mescid-i Nebevî ve çevresi OpenStreetMap'in "Simple 3D Buildings" verisinden
çizilir: her `building:part` için `min_height`, `height`, `roof:shape`, `roof:height`, `roof:direction`,
`building:colour`, `roof:colour`. Veri **© OpenStreetMap katkıcıları**, **ODbL 1.0**; haritada ve Ayarlar'da atıf vardır.

| Dosya | İçerik |
|---|---|
| `src/data/osm/haram3d.ts` | Mescid-i Haram dış hattı (ilişki 1472531: 3 dış halka + Mataf avlusu), 823 bina parçası (13 minare, kubbeler, Mes'a, Kral Abdullah genişlemesi, Ebrâcü'l-Beyt / Saat Kulesi). Orijin: OSM'deki Kâbe'nin merkezi 21.4225165, 39.8261820 |
| `src/data/osm/nabawi3d.ts` | Mescid-i Nebevî dış hattı, Yeşil Kubbe, 10 minarenin yeri ve yüksekliği, çevredeki yapılar; Cennetü'l-Bakî sınırı (way 65541621). Orijin: 24.4675, 39.6114 |

Veri 25 Kasım 2026'da Overpass'tan alındı. Güncellemek için:

```
[out:json][timeout:180];
rel(1472531); out geom;                                   // Haram dış hattı (o/i satırları)
(way["building:part"](around:700,21.4225,39.8262);
 way[building][height](around:700,21.4225,39.8262););
out geom;
```

Medine için aynı sorgu `around:600,24.4675,39.6114` ile; minareler `man_made=minaret` (m satırları).
Çıktıyı uygulama biçimine çevirmek:

```
python3 scripts/osm3d_encode.py haram.json --lat 21.4225165 --lon 39.826182 --outline 1472531 > haram.txt
```

`haram.txt` içeriğini `HARAM_3D` dizgesine koyun; `npm run check` parça/minare sayılarını ve çizim
sırasını doğrular (sayılar değişirse testteki beklentiyi güncelleyin).

## Çizim (src/scene/osm3d.ts)

- İçbükey parçalar dışbükey parçalara bölünür (kulak kırpma + Hertel–Mehlhorn); hafif içbükeyler bütün kalır.
- Ressam sırası: dışbükey parça çiftleri arasında ayırıcı eksen (SAT) → "hangisi önde" kısıtı → topolojik
  sıralama. Planda üst üste duranlarda alttaki önce. Sonuç dönüş açısı başına önbelleklenir.
- Ana kütle (dış hat + avlu) tek parça: önce görünen duvarlar, sonra avludakiler (Kâbe, Mataf halkası), en son çatı.
- Minareler OSM katlarından (gövde, şerefe, kameriye sütunları, külah, alem) tek basamaklı silüet olarak çizilir.
- Aynı renkli ve ekranda örtüşmeyen şekiller tek SVG yoluna toplanır (sıra korunur).

## Bilinen sınırlar

- Doğruluk OSM verisi kadardır. OSM'de kubbeler turuncu işaretli; uygulamada açık mermer tonunda çizilir.
- Kral Abdullah genişlemesinin üst döşemesi OSM'de 35,5 m'den başlar; çatıya (21 m) oturtulur.
- Yeşil Kubbe OSM'de 13–19 m basık kubbe; fotoğraflardaki biçime göre kasnak + sivri kubbe + alemle (≈26 m) çizilir.
- Kâbe, Hicr ve Makam OSM parçaları yerine ayrıntılı kendi modelimiz kullanılır.
- Medine'deki 250 şemsiye 26 m aralıklı düzenle yerleştirilir (gerçek düzene yakın, birebir değil);
  yüksekliği OSM'de olmayan oteller tahmini yüksekliktedir.

## Hac yerleri (src/data/osm/hacSites.ts)

Arafat ve Mina alanları, Harem sınırı, cemreler, Nemire / Meş'ar-i Haram / Hayf mescitleri, Cebel-i Rahme,
Meşâir treni istasyonları ve Mina–Arafat hastaneleri. Veri **© OpenStreetMap katkıcıları, ODbL 1.0**.

Sorgu (GitHub'da çalıştırmak için: `gh workflow run osm-fetch.yml -f query="$(cat sorgu.overpassql)"`,
sonuç "osm-data" sürümündeki `out.json`):

```
[out:json][timeout:200];
(
  nwr["name:en"~"Jamara|Jamra|Namira|Namirah|Mash.?ar|Khayf|Kheef|Rahma|Muhassir|Arafat|Arafah|Muzdalif|Mina",i](21.33,39.84,21.45,40.00);
  nwr["name"~"جمر|نمرة|المشعر|الخيف|الرحمة|محسر|عرفات|عرفة|مزدلفة|منى"](21.33,39.84,21.45,40.00);
  nwr["name:tr"](21.33,39.84,21.45,40.00);
  nwr[railway=station](21.33,39.84,21.45,40.00);
  nwr[boundary](21.33,39.84,21.45,40.00);
);
out geom;
```

Dönüştürme: `python3 -I scripts/hac_sites.py out.json > src/data/osm/hacSites.ts`. Betik öğeleri OSM kimliğiyle seçer
(Arafat way 1377422823, Mina way 1249259763, Harem sınırı ilişki 19590020, cemreler node 4144223248–50 …);
kimlik değişirse betik hata verir, yeni kimlik elle bakılıp yazılır. Kapalı halkalar sadeleştirilir
(Mina 8 m, Nemire 2 m, Cemerat köprüsü 3 m, Harem sınırı 25 m).

Bilinen sınırlar: Arafat hattı sahadaki sınır işaretlerinden çizilmiştir ama yaklaşıktır; Nemire Mescidi'nin
ön (kıble) kısmı Arafat dışındadır (Urene vadisi). Uygulama sınıra 75–100 m'den yakınken "içindesiniz" demez,
tabelalara bakmayı söyler.

## İstanbul raylı sistem (src/data/istanbulRail.json)

Ulaşım ekranındaki çevrimdışı metro/tramvay/Marmaray tarifinin verisi. Sorgu (osm-fetch iş akışı):

```
[out:json][timeout:240];area["name"="İstanbul"]["admin_level"="4"]->.ist;
rel["type"="route"]["route"~"^(subway|light_rail|tram|train|funicular|monorail|ferry|aerialway)$"](area.ist)->.r;
.r out body;node(r.r);out body qt;
```

Sonra `python3 scripts/ist_rail.py out.json src/data/istanbulRail.json`. Betik `ref`'i olan hatları alır (trenlerden yalnız
B1 Marmaray, B2 ve T6), durak rolündeki düğümleri sırasıyla istasyona çevirir; aynı adlı ve 450 m'den yakın duraklar tek
istasyon olur. Yeni hat açılınca sorguyu yeniden çalıştırın, ardından vapurları da yeniden ekleyin (dosya baştan yazılır).

### İstanbul vapurları (aynı dosya, 0.30.0)

```
[out:json][timeout:240];rel[route=ferry](40.78,28.35,41.35,29.55);out geom;
nwr[amenity=ferry_terminal](40.78,28.35,41.35,29.55);out tags center;way[route=ferry](40.78,28.35,41.35,29.55);out tags geom;
```

Sonra `python3 -I scripts/ist_ferry.py out.json src/data/istanbulRail.json`. İlişkilerin çoğunda durak üyesi yok: hat, iskeleden
iskeleye çizilmiş yoldan (OSM kimliğiyle) okunur ve yolun kendisi de saklanır (harita denizden çizer, süre gerçek uzunluktan).
Yalnız gün boyu 10–30 dakikada bir kalkan hatlar alınır; Adalar, Boğaz ve Haliç hatları seyrek olduğu için yok (tarifte sefer
saati yok, ortalama bekleme yanıltırdı). Kalkış sıklığı üçüncü taraf tarife sayfalarından (Aralık 2026): Kabataş–Kadıköy yarım
saatte bir (günde ~28), diğerleri daha sık. Hat değişirse OSM kimliğini betikteki `LINES`'ta güncelleyin.

## Mekke otobüsleri (src/data/makkahBus.json)

Makkah Bus (حافلات مكة) hatları. Sorgu (osm-fetch iş akışı):

```
[out:json][timeout:180];relation["type"="route"]["route"="bus"](21.20,39.60,21.60,40.10)->.r;.r out body;node(r.r);out;
```

Sonra `python3 scripts/makkah_bus.py out.json src/data/makkahBus.json`. Durak (stop) ve bekleme yeri (platform) düğümleri
aynı adla ve 150 m'den yakınsa tek durak olur; adlar `[Arapça, enlem, boylam, İngilizce]`. Renk yazılmamış hatta aynı
numaralı öbür yönün rengi kullanılır. Kasım 2026'da OSM'de 7 numaralı hat yoktu (7A var). Medine'de otobüs hattı yok
(29 Aralık 2026'da yeniden bakıldı: hiç hat ilişkisi yok, yalnız 18 durak, çoğu gezi otobüsünün).

## Kapılar (src/data/gatesExtra.ts, 0.23.0)

```
[out:json][timeout:240];
(
  node["entrance"](around:800,21.4225,39.8262); node["door"](around:800,21.4225,39.8262);
  node["name"~"باب|Gate|Bab|Door",i](around:800,21.4225,39.8262);
  node["entrance"](around:500,24.4675,39.6114); node["door"](around:500,24.4675,39.6114);
  node["name"~"باب|Gate|Bab|Door",i](around:500,24.4675,39.6114);
);
out body center;
```

Çevirme: `npx tsx scripts/gates_osm.ts out.json > src/data/gatesExtra.ts`. Kapının dış ve iç noktası bina hattından bulunur; `npm run check` hepsinin doğru tarafta olduğunu denetler.

## Hizmet noktaları (src/data/osm/services.ts, 0.28.0)

Harem çevresindeki tuvalet, abdest yeri, asansör, sağlık ve yardım noktaları (Mekke 900 m, Medine 700 m):

```
[out:json][timeout:180];
(
  nwr(around:900,21.4225,39.8262)[amenity~"^(toilets|drinking_water|water_point|clinic|hospital|doctors|lost_property|lost_property_office|first_aid|shower)$"];
  nwr(around:900,21.4225,39.8262)[healthcare]; nwr(around:900,21.4225,39.8262)[emergency];
  nwr(around:900,21.4225,39.8262)[highway=elevator]; nwr(around:900,21.4225,39.8262)[tourism=information];
  nwr(around:900,21.4225,39.8262)[name~"Zamzam|زمزم|Lost|مفقود|تائه|wheel|عربات|مصعد|دورات|Toilet|WC|صحي|إسعاف|سلم|escalator",i];
  nwr(around:700,24.4675,39.6114)[amenity~"^(toilets|drinking_water|water_point|clinic|hospital|doctors|lost_property|lost_property_office|first_aid|shower)$"];
  nwr(around:700,24.4675,39.6114)[healthcare]; nwr(around:700,24.4675,39.6114)[emergency];
  nwr(around:700,24.4675,39.6114)[highway=elevator]; nwr(around:700,24.4675,39.6114)[tourism=information];
  nwr(around:700,24.4675,39.6114)[name~"Zamzam|زمزم|Lost|مفقود|تائه|wheel|عربات|مصعد|دورات|Toilet|WC|صحي|إسعاف",i];
);
out center tags;
```

Çevirme: `python3 -I scripts/services_osm.py out.json > src/data/osm/services.ts`. Betik yalnız türü açıkça yazılı noktaları
alır; kadın/erkek ayrımını etiket varsa yazar. Tabelada adı olan sağlık yerleri OSM kimliğiyle eşlenir (betikteki `AID`),
adları `src/data/services.ts`'tedir. 28.12.2026'da OSM'de Mekke için zemzem noktası yoktu.

## Vakit yeri: iller, ilçeler, şehirler (src/data/cities.ts, 0.30.0)

Üç sorgu, üç ayrı `out.json` (`osm1`, `osm2`, `osm3`; 29.12.2026).

1. Türkiye'nin il ve ilçeleri, merkez düğümleri, hangi merkez hangi ilde:

```
[out:json][timeout:280];area["ISO3166-1"="TR"][admin_level=2]->.tr;
rel(area.tr)[boundary=administrative][admin_level=6]->.d;rel(area.tr)[boundary=administrative][admin_level=4]->.p;
.d out body center;(node(r.d:"admin_centre");node(r.d:"label");node(r.p:"admin_centre");node(r.p:"label");)->.n;.n out;
foreach.p->.r(.r out tags center;.r map_to_area->.a;node.n(area.a);out ids;);
```

2. Dünya şehirleri ve ülkeleri:

```
[out:json][timeout:290][maxsize:1500000000];
(node[place=city];node[place=town][population](if:number(t["population"])>=50000);)->.n;
.n convert c ::id=id(),::geom=geom(),pl=t["place"],n=t["name"],tr=t["name:tr"],en=t["name:en"],ar=t["name:ar"],p=t["population"],cap=t["capital"],wd=t["wikidata"];out geom;
rel["ISO3166-1"][boundary=administrative][admin_level=2]->.c;
foreach.c->.r(.r convert k ::id=id(),iso=t["ISO3166-1"],n=t["name"],tr=t["name:tr"],en=t["name:en"],ar=t["name:ar"];out;.r map_to_area->.a;node.n(area.a);out ids;);
```

3. Merkez düğümü olmayan ilçeler (1. sonuçta `admin_centre` ve `label` taşımayanlar): ilçe ilişkisinin alanındaki
   `node(area.a)[place~"^(city|town|village|suburb|quarter|neighbourhood)$"][name]`; illerin Arapça adı; Kıbrıs için
   `node[place~"^(city|town)$"](35.0,32.6,35.72,34.65)`.

Çevirme (npm `@photostructure/tz-lookup` paketini ayrı bir klasöre indir):
`node scripts/cities.mjs osm1/out.json osm2/out.json osm3/out.json <tz-lookup>/tz.js > src/data/cities.ts`.
Nüfus sınırları, elle düzeltilen adlar (`NAMES`, `DROP`) ve eski telefonların tanıdığı saat dilimleri (`STABLE`) betikte.

## Geniş çevre: bina tabanları ve yollar (src/data/osm/context.ts, 0.23.0)

```
[out:json][timeout:300];
(
  way[building](around:1300,21.4225,39.8262);
  way[highway~"^(trunk|primary|secondary|tertiary|residential|unclassified|pedestrian|living_street|service)$"][!tunnel](around:1300,21.4225,39.8262);
  way[building](around:1300,24.4675,39.6114);
  way[highway~"^(trunk|primary|secondary|tertiary|residential|unclassified|pedestrian|living_street|service)$"][!tunnel](around:1300,24.4675,39.6114);
);
out tags geom;
```

Çevirme: `python3 -I scripts/osm_context.py out.json > src/data/osm/context.ts`. Düz zemin katmanı olarak çizilir (`src/scene/context.ts`).

