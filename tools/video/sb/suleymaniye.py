# Süleymaniye modelleri: cami (69 × 62 m gövde, 27,40 m ana kubbe ve kasnak, kıble ve avlu yönünde yarım kubbeler,
# ağırlık kuleleri, yan kubbeler), 28 kubbeli revaklı avlu, dört minare (avluyla birleşen köşelerde üç şerefeli iki yüksek,
# avlunun uç köşelerinde iki şerefeli iki alçak: toplam on şerefe), taçkapı ve açılan kapı kanatları, külliye yapıları
# (medreseler, şifâhane, imaret, hamam, arasta), Kanûnî ve Hürrem türbeleri, Mimar Sinan'ın türbesi ve sebili.
# Ölçüler TDV "Süleymaniye Camii ve Külliyesi" maddesine göre yaklaşık; temsilî çizim. Dünya: x doğu, y kuzey (Haliç),
# kıble güneyde; ana kubbenin ortası başlangıçta.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome
from .eyup import win_fn, arcade_fn, _box_walls, _dome_obj, STONE_W, LEAD, SHADE
from .ayasofya import dome_mesh, half_dome, minaret_k

R_MAIN = 13.7
Z_DRUM = 34.0
BODY = (-31.0, 31.0, -34.5, 34.5)
COURT = (-29.0, 29.0, 34.5, 92.0)
MIN_TALL = [(-31.5, 35.0), (31.5, 35.0)]
MIN_LOW = [(-29.5, 92.5), (29.5, 92.5)]


def mosque(cam, grow=1.0, domes=1.0, lit=0.0, minarets=1.0, mgrow=None):
    x0, x1, y0, y1 = BODY
    objs = []
    hh = 22.0 * grow
    if grow > 0.02:
        wf = win_fn(STONE_W, bay=4.4, rows=((3.0, 6.0), (9.5, 12.5), (16.0, 19.0)), lit=lit, w=0.34)
        objs.append(Obj(_box_walls(x0, y0, x1, y1, 0, hh, wf, STONE_W), closed=True, layer=2))
        # kıble duvarının çıkıntısı
        objs.append(Obj(_box_walls(-9.0, y0 - 2.5, 9.0, y0, 0, 16.0 * grow, wf, STONE_W), closed=True, layer=2))
        # merkez kule kütlesi: kasnak altı kare
        if grow > 0.6:
            g2 = (grow - 0.6) / 0.4
            cf = win_fn(STONE_W, bay=3.4, rows=((26.0, 29.5),), lit=lit, w=0.3)
            objs.append(Obj(_box_walls(-15.0, -15.0, 15.0, 15.0, 0, 22.0 + 12.0 * g2, cf, STONE_W), closed=True, layer=3))
        # avlu: revak duvarları
        cx0, cx1, cy0, cy1 = COURT
        af = arcade_fn(STONE_W, bay=(cx1 - cx0) / 9, h=8.0, lit=lit)
        for (ax, ay, bx, by, fns) in ((cx0, cy0, cx1, cy0 + 7.0, [None, None, af, None]), (cx0, cy1 - 7.0, cx1, cy1, [af, None, None, None]),
                                      (cx0, cy0 + 7.0, cx0 + 7.0, cy1 - 7.0, [None, af, None, None]),
                                      (cx1 - 7.0, cy0 + 7.0, cx1, cy1 - 7.0, [None, None, None, af])):
            objs.append(Obj(_box_walls(ax, ay, bx, by, 0, 9.0 * grow, fns, STONE_W), closed=True, layer=2))
        # avlu ortasındaki şadırvan (havuz)
        objs.append(Obj(prism([(-3.5, 60.0), (3.5, 60.0), (3.5, 66.0), (-3.5, 66.0)], 0, 2.2 * grow, STONE_W * 0.96, inkw=0.6), closed=True, layer=2))
    if grow > 0.95 and domes > 0.01:
        k = domes
        if k > 0.05:
            objs.append(dome_mesh(rise=12.5 * min(1.0, k * 1.4), R=R_MAIN, z0=Z_DRUM + 3.0, col=LEAD, nlat=6, nlon=32, lit=lit))
            objs.append(Obj([cylinder(cam, (0, 0, 0), R_MAIN * 1.02, Z_DRUM, Z_DRUM + 3.0, STONE_W * 0.97, inkw=0.6)], closed=False, layer=3,
                            anchor=(0, 0, Z_DRUM + 1.5)))
        if k > 0.2:
            objs.append(half_dome(0.0, -15.0, R_MAIN, 27.0, 10.0, -math.pi / 2, col=LEAD))
            objs.append(half_dome(0.0, 15.0, R_MAIN, 27.0, 10.0, math.pi / 2, col=LEAD))
        if k > 0.4:
            for (cx, cy) in ((-15.5, -15.5), (15.5, -15.5), (-15.5, 15.5), (15.5, 15.5)):   # ağırlık kuleleri
                objs.append(Obj([cylinder(cam, (cx, cy, 0), 2.6, 22.0, 33.0, STONE_W * 0.97, inkw=0.6),
                                 dome(cam, (cx, cy, 33.0), 2.6, LEAD, hr=1.0, point=0.25)], closed=False, sort=False, layer=4, anchor=(cx, cy, 30.0)))
        if k > 0.6:
            for sx in (-1, 1):
                for j in range(5):
                    cy = y0 + 7.0 + j * 13.8
                    o = _dome_obj(cam, (sx * 23.5, cy), 4.6, 22.0, drum=0.6, hr=0.8, alem=False)
                    objs.append(o)
        if k > 0.8:
            cx0, cx1, cy0, cy1 = COURT
            items = [((cx0 + (cx1 - cx0) * (i + 0.5) / 9, cy0 + 3.5)) for i in range(9)]
            items += [((cx0 + (cx1 - cx0) * (i + 0.5) / 9, cy1 - 3.5)) for i in range(9)]
            items += [((cx0 + 3.5, cy0 + 7.0 + (cy1 - cy0 - 14.0) * (i + 0.5) / 5)) for i in range(5)]
            items += [((cx1 - 3.5, cy0 + 7.0 + (cy1 - cy0 - 14.0) * (i + 0.5) / 5)) for i in range(5)]
            for (cx, cy) in items:
                o = _dome_obj(cam, (cx, cy), 2.8, 9.0 + (0.8 if cy < cy0 + 5 else 0.0), drum=0.3, hr=0.85, alem=False)
                objs.append(o)
    if minarets > 0.01:
        mgrow = mgrow or {}
        for k_, (mx, my) in enumerate(MIN_TALL):
            o = minaret_k(cam, mx, my, 76.0, STONE_W, R=2.0, balconies=(0.55, 0.68, 0.80), base_h=12.0, grow=mgrow.get(k_, minarets))
            if o is not None:
                objs.append(o)
        for k_, (mx, my) in enumerate(MIN_LOW):
            o = minaret_k(cam, mx, my, 58.0, STONE_W, R=1.8, balconies=(0.62, 0.78), base_h=10.0, grow=mgrow.get(k_ + 2, minarets))
            if o is not None:
                objs.append(o)
    return objs


def balcony_points():
    """On şerefenin dünya konumları (sırayla): yüksek minarelerin üçer, alçakların ikişer şerefesi."""
    pts = []
    for (mx, my) in MIN_TALL:
        for b in (0.55, 0.68, 0.80):
            pts.append((mx, my, 76.0 * b + 0.5))
    for (mx, my) in MIN_LOW:
        for b in (0.62, 0.78):
            pts.append((mx, my, 58.0 * b + 0.5))
    return pts


def portal(cam, open_=0.0, lit=0.0):
    """Avlu taçkapısı (kuzey cephe ortası) ve iki kanatlı ahşap kapı; open_: 0 kapalı, 1 açık."""
    cy = COURT[3]
    objs = []
    wf = win_fn(STONE_W, bay=20.0, rows=(), w=0.0)
    fs = _box_walls(-6.0, cy - 1.0, 6.0, cy + 3.0, 0, 16.0, wf, STONE_W)
    objs.append(Obj(fs, closed=True, layer=2))
    # niş (mukarnas yerine sade derin niş) ve kapı boşluğu
    niche = [(-3.6, cy + 3.02, 0), (3.6, cy + 3.02, 0), (3.6, cy + 3.02, 11.0), (0.0, cy + 3.02, 13.6), (-3.6, cy + 3.02, 11.0)]
    objs.append(Obj([Face(niche, np.array([0.80, 0.76, 0.68]), inkw=0.7, two=True)], closed=False, layer=3, anchor=(0, cy + 3.1, 6.0)))
    inner = np.array([1.0, 0.80, 0.46]) if lit > 0 else SHADE
    objs.append(Obj([Face([(-2.2, cy + 3.05, 0), (2.2, cy + 3.05, 0), (2.2, cy + 3.05, 5.6), (-2.2, cy + 3.05, 5.6)], inner, inkw=0.6, two=True,
                          emit=lit)], closed=False, layer=3, anchor=(0, cy + 3.2, 2.8)))
    wood = np.array([0.46, 0.30, 0.18])
    for sx in (-1, 1):
        hx = sx * 2.2
        a = math.radians(80 * open_)
        ex = hx - sx * 2.2 * math.cos(a)
        ey = cy + 3.06 - 2.2 * math.sin(a) * 1.0
        objs.append(Obj([Face([(hx, cy + 3.06, 0), (ex, ey, 0), (ex, ey, 5.6), (hx, cy + 3.06, 5.6)], wood, inkw=0.7, two=True)],
                        closed=False, layer=4, anchor=((hx + ex) / 2, (cy + 3.06 + ey) / 2 + 0.3, 2.8)))
    return objs


def trench(col=(0.48, 0.40, 0.32)):
    x0, x1, y0, y1 = BODY
    fs = []
    for (ax, ay, bx, by) in ((x0 - 1, y0 - 1, x1 + 1, y0 + 1), (x1 - 1, y0, x1 + 1, y1), (x0 - 1, y1 - 1, x1 + 1, y1 + 1), (x0 - 1, y0, x0 + 1, y1)):
        fs.append(Face([(ax, ay, 0.02), (bx, ay, 0.02), (bx, by, 0.02), (ax, by, 0.02)], np.asarray(col), ink=False, alpha=0.5))
    return Obj(fs, closed=False, layer=1, sort=False)


def medrese(cam, x0, y0, x1, y1, cells=7, h=6.0, lit=0.0):
    """Revaklı medrese: dört kanat, hücreler küçük kubbeli."""
    objs = []
    t = 7.0
    for (ax, ay, bx, by) in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)):
        objs.append(Obj(_box_walls(ax, ay, bx, by, 0, h, win_fn(STONE_W, bay=3.6, rows=((1.8, 3.6),), lit=lit, w=0.28), STONE_W), closed=True, layer=2))
        n = max(2, int(max(bx - ax, by - ay) / 6.0))
        for i in range(n):
            if bx - ax > by - ay:
                c = (ax + (bx - ax) * (i + 0.5) / n, (ay + by) / 2)
            else:
                c = ((ax + bx) / 2, ay + (by - ay) * (i + 0.5) / n)
            objs.append(_dome_obj(cam, c, 2.4, h, drum=0.2, hr=0.85, alem=False))
    return objs


KULLIYE = {'medrese_d1': (42.0, -30.0, 92.0, 22.0), 'medrese_d2': (42.0, 32.0, 92.0, 84.0), 'imaret': (-96.0, 40.0, -46.0, 86.0),
           'sifahane': (-110.0, -40.0, -50.0, 30.0), 'medrese_k': (-40.0, 112.0, 30.0, 160.0)}
HAMAM = (60.0, 112.0)
TURBE_K = (-8.0, -62.0)
TURBE_H = (14.0, -56.0)
SINAN = (48.0, 168.0)


def kulliye(cam, lit=0.0):
    objs = []
    for k, (x0, y0, x1, y1) in KULLIYE.items():
        objs += medrese(cam, x0, y0, x1, y1, lit=lit)
    hx, hy = HAMAM
    objs.append(Obj(_box_walls(hx - 12, hy - 9, hx + 12, hy + 9, 0, 7.0, win_fn(STONE_W, bay=4.0, rows=((2.0, 3.6),), w=0.25), STONE_W), closed=True, layer=2))
    objs.append(_dome_obj(cam, (hx - 4, hy), 5.0, 7.0, drum=0.6, hr=0.8, alem=False))
    objs.append(_dome_obj(cam, (hx + 7, hy), 3.2, 7.0, drum=0.4, hr=0.8, alem=False))
    # arasta: dükkân sırası
    for i in range(10):
        objs.append(Obj(_box_walls(-30 + i * 6.4, 98.0, -24 + i * 6.4, 104.0, 0, 4.5, None, STONE_W * 0.96), closed=True, layer=2))
    objs += turbeler(cam)
    objs += sinan_turbe(cam)
    return objs


def turbeler(cam):
    objs = []
    for (c, R, h) in ((TURBE_K, 7.5, 11.0), (TURBE_H, 5.0, 8.0)):
        cx, cy = c
        pts = [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        objs.append(Obj(prism(pts, 0, h, STONE_W, inkw=0.7), closed=True, layer=2))
        objs.append(_dome_obj(cam, c, R * 0.92, h, drum=1.0, hr=0.85))
    return objs


def sinan_turbe(cam, lit=0.0):
    """Sinan'ın türbesi (temsilî): köşede kubbeli sebil, hemen arkasında mermer korkuluklu sade türbe."""
    sx, sy = SINAN
    objs = [Obj([cylinder(cam, (sx, sy, 0), 2.6, 0, 4.2, STONE_W, inkw=0.6), dome(cam, (sx, sy, 4.2), 2.7, LEAD, hr=0.8, point=0.2)],
                closed=False, sort=False, layer=2, anchor=(sx, sy, 2.5))]
    bx, by = sx - 1.0, sy + 6.0
    objs.append(Obj(prism([(bx - 3.0, by - 2.0), (bx + 3.0, by - 2.0), (bx + 3.0, by + 2.0), (bx - 3.0, by + 2.0)], 0, 1.2, STONE_W * 0.97, inkw=0.6),
                    closed=True, layer=2))
    objs.append(Obj(prism([(bx - 1.2, by - 0.6), (bx + 1.2, by - 0.6), (bx + 1.2, by + 0.6), (bx - 1.2, by + 0.6)], 1.2, 2.1, np.array([0.92, 0.90, 0.86]), inkw=0.6),
                    closed=True, layer=3))
    objs.append(Obj([cylinder(cam, (bx + 1.4, by, 0), 0.22, 2.1, 2.9, np.array([0.94, 0.92, 0.88]), inkw=0.4),
                     dome(cam, (bx + 1.4, by, 2.9), 0.34, np.array([0.94, 0.92, 0.88]), hr=1.0, point=0.0)], closed=False, layer=3, anchor=(bx + 1.4, by, 2.6)))
    return objs


def water(y0=380.0):
    o = np.array([0.0, 0.0, -3.0])
    return Obj([Face([(-900, y0, -3.0), (900, y0, -3.0), (900, 2000, -3.0), (-900, 2000, -3.0)], np.array([0.40, 0.52, 0.58]), ink=False)],
               closed=False, layer=0, sort=False)
