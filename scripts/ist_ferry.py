#!/usr/bin/env python3
"""İstanbul'da sık işleyen vapur hatlarını src/data/istanbulRail.json'a ekler (varsa yeniler).

Girdi: osm-fetch iş akışının out.json'u (sorgu scripts/osm-3d.md → "İstanbul vapurları").
Kullanım: python3 -I scripts/ist_ferry.py out.json src/data/istanbulRail.json   (ist_rail.py'den sonra)
Veri © OpenStreetMap katkıcıları, ODbL.

OSM'deki vapur ilişkilerinin çoğunda durak üyesi yok; hat, iskeleden iskeleye çizilmiş yoldan okunur. Yalnız gün boyu
sık (10–30 dakikada bir) işleyen hatlar alınır: tarif ortalama bekleme süresiyle hesaplandığı için saatte bir kalkan
Adalar, Boğaz ve Haliç hatları yanıltıcı olurdu. Yeni hat eklemek için LINES'a yolun OSM kimliğini yaz.
"""
import json
import math
import sys

# İskelenin yaklaşık yeri: yolun hangi ucu olduğu buradan anlaşılır
PIERS = {
    'Eminönü': (41.0183, 28.9724), 'Karaköy': (41.0214, 28.9750), 'Kadıköy': (40.9925, 29.0222), 'Üsküdar': (41.0281, 29.0156),
    'Beşiktaş': (41.0406, 29.0068), 'Kabataş': (41.0335, 28.9942),
}
LINES = [
    (['Eminönü', 'Kadıköy'], [239630954]),
    (['Karaköy', 'Kadıköy'], [52089510]),
    (['Karaköy', 'Eminönü', 'Üsküdar'], [321389289, 239596979]),
    (['Beşiktaş', 'Kadıköy'], [240577074]),
    (['Beşiktaş', 'Üsküdar'], [415099408]),
    (['Kabataş', 'Üsküdar'], [117469390]),
    (['Kabataş', 'Kadıköy'], [321391359]),
]
COLOR = '#0f766e'


def dist(a, b):
    r = math.pi / 180
    return 6371000 * math.hypot((b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r), (b[0] - a[0]) * r)


def simplify(pts, tol):
    """Douglas–Peucker (metre)"""
    if len(pts) < 3:
        return pts
    k = math.cos(math.radians(pts[0][0]))
    xy = [((p[1] - pts[0][1]) * 111320 * k, (p[0] - pts[0][0]) * 111320) for p in pts]
    (x1, y1), (x2, y2) = xy[0], xy[-1]
    n = math.hypot(x2 - x1, y2 - y1) or 1
    far, at = max((abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / n, i) for i, (x, y) in enumerate(xy[1:-1], 1))
    if far <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:at + 1], tol)[:-1] + simplify(pts[at:], tol)


def main(src, dst):
    els = json.load(open(src, encoding='utf-8'))['elements']
    ways = {e['id']: e for e in els if e['type'] == 'way'}
    data = json.load(open(dst, encoding='utf-8'))
    # Önceki çalıştırmanın vapurlarını çıkar: yalnız onların kullandığı duraklar listenin sonundadır
    rail = [ln for ln in data['l'] if ln['m'] != 'ferry']
    data['s'] = data['s'][:1 + max(i for ln in rail for p in ln['p'] for i in p)]
    piers = []

    def pier(name, at):
        for i, name2, at2 in piers:
            if name2 == name and dist(at, at2) < 60:
                return i
        data['s'].append([name, round(at[0], 5), round(at[1], 5)])
        piers.append((len(data['s']) - 1, name, at))
        return piers[-1][0]

    ferry = []
    for names, ids in LINES:
        stops, legs = [], []
        for a, b, wid in zip(names, names[1:], ids):
            g = [(p['lat'], p['lon']) for p in ways[wid]['geometry']]
            if dist(g[0], PIERS[a]) > dist(g[-1], PIERS[a]):
                g.reverse()
            assert dist(g[0], PIERS[a]) < 450 and dist(g[-1], PIERS[b]) < 450, 'yolun uçları iskelelere uymuyor: %d' % wid
            if not stops:
                stops.append(pier(a, g[0]))
            stops.append(pier(b, g[-1]))
            path = [[round(p[0], 5), round(p[1], 5)] for p in simplify(g, 25)]
            # Aynı iskeleye birkaç metre arayla yanaşan hatlar tek durakta birleşir; yol o durakta biter
            path[0], path[-1] = data['s'][stops[-2]][1:3], data['s'][stops[-1]][1:3]
            legs.append(path)
        ferry.append({'r': '–'.join(names), 'm': 'ferry', 'c': COLOR, 'p': [stops, stops[::-1]], 'w': legs})
    data['l'] = rail + ferry
    json.dump(data, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for ln in ferry:
        print(ln['r'], [round(sum(dist(p, q) for p, q in zip(w, w[1:]))) for w in ln['w']], 'nokta', [len(w) for w in ln['w']])
    print('durak', len(data['s']), 'hat', len(data['l']))


main(sys.argv[1], sys.argv[2])
