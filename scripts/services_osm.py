"""Harem çevresindeki hizmet noktaları (tuvalet, abdest yeri, asansör, sağlık, yardım) — OSM'den uygulama verisine.

Kullanım: python3 -I scripts/services_osm.py out.json > src/data/osm/services.ts
Girdi: scripts/osm-3d.md'deki "Hizmet noktaları" Overpass sorgusunun çıktısı (osm-fetch.yml ile alınır).
Yalnız türü OSM'de açıkça yazılı olan noktalar alınır; erkek/kadın ayrımı yalnız etiketi varsa yazılır.
Veri © OpenStreetMap katkıcıları, ODbL 1.0.
"""
import json, math, re, sys

d = json.load(open(sys.argv[1], encoding='utf-8'))
DATE = d.get('osm3s', {}).get('timestamp_osm_base', '')[:10]
# src/data/sites.ts → ANCHORS ile aynı orijin; x doğu, y güney (metre)
ANCHOR = {'makkah': (21.4225165, 39.826182), 'madinah': (24.4675, 39.6114)}
M = 111320
# Tabelada adı olan sağlık yerleri: OSM kimliği → uygulamadaki ad anahtarı (src/data/services.ts)
AID = {5076188152: 'ajyad', 670889758: 'redCrescent', 5075704816: 'haram', 5124261358: 'jibril', 3808082022: 'safiya'}


def kind_of(t, i):
    if i in AID:
        return 'aid'
    if t.get('amenity') == 'toilets':
        return 'wc'
    if t.get('highway') == 'elevator':
        return 'lift'
    text = ' '.join(t.get(k, '') for k in ('name', 'name:en', 'name:ar', 'operator')).lower()
    if t.get('amenity') == 'water_point':
        if 'zam zam' in text or 'zamzam' in text:
            return 'zamzam'
        if 'ablution' in text or 'وضوء' in text:
            return 'wudu'
        return None  # ne olduğu yazmayan su noktası alınmaz
    if 'guiding the lost' in text:
        return 'lost'
    if 'religious guidance' in text:
        return 'fatwa'
    return None


def who_of(t):
    text = (t.get('name', '') + ' ' + t.get('name:en', '')).lower()
    if t.get('female') == 'yes' and t.get('male') != 'yes' or 'women' in text:
        return 'w'
    if t.get('male') == 'yes' and t.get('female') != 'yes' or re.search(r'\bmen', text):
        return 'm'
    return ''


rows = []
for e in d['elements']:
    t = e.get('tags', {})
    c = e if 'lat' in e else e.get('center')
    if not c:
        continue
    kind = kind_of(t, e['id'])
    if not kind:
        continue
    city = 'makkah' if c['lat'] < 23 else 'madinah'
    la, lo = ANCHOR[city]
    x = (c['lon'] - lo) * M * math.cos(math.radians(la))
    y = -(c['lat'] - la) * M
    if math.hypot(x, y) > 700 and kind != 'aid':
        continue
    no = ''
    if kind == 'wc':
        m = re.fullmatch(r'\s*(\d{2,3})\s*', t.get('name', '')) or re.search(r'-\s*(\d+)\s*$', t.get('name:en', '') or t.get('name', ''))
        no = m.group(1) if m else ''
    if kind == 'aid':
        no = AID[e['id']]
    if kind == 'lift':
        no = t.get('level', '')
    rows.append((city, kind, round(x), round(y), who_of(t) if kind in ('wc', 'wudu') else '', no))

order = {k: i for i, k in enumerate(('wc', 'wudu', 'zamzam', 'lift', 'aid', 'lost', 'fatwa'))}
rows.sort(key=lambda r: (r[0] != 'makkah', order[r[1]], math.hypot(r[2], r[3])))
print('// ÜRETİLDİ: python3 -I scripts/services_osm.py out.json > src/data/osm/services.ts (elle düzenleme).')
print(f'// Harem çevresindeki hizmet noktaları. © OpenStreetMap katkıcıları, ODbL 1.0 · {DATE}')
print("// [şehir, tür, x doğu, y güney (m), kim ('m' erkek, 'w' kadın), tabela numarası | sağlık yeri anahtarı | asansör katları]")
print("export type ServiceKind = 'wc' | 'wudu' | 'zamzam' | 'lift' | 'aid' | 'lost' | 'fatwa';")
print("export type ServiceRow = ['mk' | 'md', ServiceKind, number, number, '' | 'm' | 'w', string];")
print('export const SERVICE_ROWS: ServiceRow[] = [')
for c, k, x, y, w, n in rows:
    print(f"  ['{'mk' if c == 'makkah' else 'md'}', '{k}', {x}, {y}, '{w}', '{n}'],")
print('];')
