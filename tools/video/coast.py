# Natural Earth (world-atlas, kamu malı veri) kara sınırını bir bölgeye kırpıp sade JSON'a çevirir.
# Kullanım: python3 -I coast.py land-50m.json cikti.json lon0 lon1 lat0 lat1
import json
import sys

src, out = sys.argv[1], sys.argv[2]
lon0, lon1, lat0, lat1 = map(float, sys.argv[3:7])
topo = json.load(open(src))
sc, tr = topo['transform']['scale'], topo['transform']['translate']
arcs = []
for a in topo['arcs']:
    x = y = 0
    pts = []
    for dx, dy in a:
        x += dx; y += dy
        pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)


def ring(idx):
    pts = []
    for i in idx:
        seg = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts.extend(seg if not pts else seg[1:])
    return pts


rings = []
obj = topo['objects']['land']
for g in obj['geometries']:
    polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
    for poly in polys:
        for r in poly:
            pts = ring(r)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if max(xs) < lon0 or min(xs) > lon1 or max(ys) < lat0 or min(ys) > lat1:
                continue
            if len(pts) < 4:
                continue
            rings.append([[round(p[0], 3), round(p[1], 3)] for p in pts])
json.dump({'source': 'Natural Earth 1:50m land (world-atlas 2.0.2), kamu malı', 'bbox': [lon0, lon1, lat0, lat1],
           'rings': rings}, open(out, 'w'), separators=(',', ':'))
print('halka', len(rings))
