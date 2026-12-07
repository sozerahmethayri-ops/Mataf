# Mescid-i Kıbleteyn modelleri: Vebere harresinin kara taşlığı ve hurma bahçeleri; Benî Selime'nin ilk mescidi (kerpiç
# duvar, kuzeyde, o günkü kıble Kudüs yönünde hurma kütüğü direkli gölgelik), Ömer b. Abdülazîz'in yenilemesi (taş duvar,
# güneyde örtülü harim), Kanûnî dönemi (1543-44: iki kıble yönünde revaklı, ahşap düz çatılı ≈ 425 m² yapı; avlu duvarı
# 1488) ve 1987 yapısı (granit kaplı harim, 8,7 m çaplı iki kubbe, kıble yönündeki iki köşede birer minare).
# Ölçüler TDV "Mescid-i Kıbleteyn" maddesine göre yaklaşık; temsilî çizim. Dünya: x doğu, y kuzey; kıble (Kâbe) güneyde,
# Kudüs kuzeyde.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, dome, vnoise, house
from . import medina as MD
from . import kuba as K
from . import hira as HI

BASALT_D = np.array([0.30, 0.24, 0.21])    # harra taşı (kara bazalt, sıcak ton)
SOIL = np.array([0.72, 0.62, 0.48])
HARRA_MID = np.array([0.52, 0.43, 0.35])   # taşların arası (uzaktan ortalama ton)
LIMEW = K.LIMEW
GRANITE = np.array([0.94, 0.93, 0.90])
DOME_W = K.DOME_W
ROOF_E = np.array([0.70, 0.60, 0.47])      # ahşap kirişli toprak dam
SHADE = K.SHADE

FIRST = (-10.0, 10.0, -12.0, 12.0)         # ilk mescit: ölçüsü bilinmiyor; temsilî ≈ 20 × 24 m
OTTO = (-10.0, 10.0, -10.75, 10.75)        # Kanûnî dönemi: revaklarla ≈ 425 m² (TDV); temsilî 20 × 21,5 m
COURT = (-16.0, 16.0, -19.0, 19.0)         # 1488 avlu duvarı (temsilî)
HALL = (-26.0, 26.0, -32.0, 4.0)           # 1987 harimi (temsilî)
YARD = (-26.0, 26.0, 4.0, 30.0)            # 1987 avlu ve revaklar (temsilî)
DOMES = [(0.0, -21.0), (0.0, -7.0)]         # iki kubbe, 8,7 m çap (TDV)
MINS = [(-26.0, -32.0), (26.0, -32.0)]     # kıble yönündeki iki köşe (TDV)
ARROW_C = (0.0, -1.5)                      # yön okunun durduğu yer (ilk mescidin avlusu)


# ---------- zemin: doğuda toprak ve bahçeler, batıda kara taşlık ----------
def harra_mask(x, y):
    n = vnoise(x, y, 70.0, 5) - 0.5
    edge = -42.0 + 46.0 * n - 0.22 * y
    r = np.sqrt(x * x + y * y)
    return np.clip((edge - x) / 22.0, 0.0, 1.0) * np.clip((480.0 - r) / 140.0, 0.0, 1.0)


def ground(seed=3, paved=None):
    """Bütün zemin tek yüz: toprak, seyrek taş; harrada sık kara taş. paved: (x0, x1, y0, y1) taş kaplı meydan."""
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        g = 0.55 * vnoise(x, y, 2.7, seed) + 0.3 * vnoise(x, y, 0.8, seed + 3) + 0.15 * vnoise(x, y, 9.0, seed + 5)
        soil = SOIL[None] * (0.84 + 0.26 * g)[:, None]
        m = harra_mask(x, y)
        st = 0.6 * vnoise(x, y, 0.55, seed + 9) + 0.4 * vnoise(x, y, 1.9, seed + 11)
        stone = st > (0.86 - 0.40 * m)
        sh = 0.78 + 0.44 * vnoise(x, y, 0.33, seed + 13)
        base = soil * (1 - 0.4 * m)[:, None] + HARRA_MID[None] * (0.4 * m)[:, None]
        alb = np.where(stone[:, None], BASALT_D[None] * sh[:, None], base)
        if paved is not None:
            x0, x1, y0, y1 = paved
            inside = (x > x0) & (x < x1) & (y > y0) & (y < y1)
            gq = ((np.floor(x / 3.0) + np.floor(y / 3.0)) % 2)
            pav = np.array([0.86, 0.84, 0.80])[None] * (0.96 + 0.04 * gq)[:, None]
            alb = np.where(inside[:, None], pav, alb)
        return alb
    return Obj([Face([(-1500, -1500, 0), (1500, -1500, 0), (1500, 1500, 0), (-1500, 1500, 0)], SOIL,
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0)


_R = np.random.default_rng(1312)
ROCKS = []
while len(ROCKS) < 340:
    x, y = _R.uniform(-320, 120), _R.uniform(-260, 300)
    if abs(x) < 40 and abs(y) < 42:
        continue
    if float(harra_mask(x, y)) < 0.45:
        continue
    ROCKS.append((x, y, _R.uniform(0.35, 1.5), int(_R.integers(0, 100000))))

GROVES = [(58, 18, 26), (66, -42, 30), (24, -74, 26), (-8, -96, 24), (42, 68, 26), (96, 12, 30), (104, -78, 30), (10, 60, 18),
          (130, 50, 30), (70, 110, 30)]
PALMS = []
for (gx, gy, gr) in GROVES:
    for _k in range(24):
        a = _R.uniform(0, 2 * math.pi); rr = gr * math.sqrt(_R.uniform(0, 1))
        x, y = gx + math.cos(a) * rr, gy + math.sin(a) * rr
        if abs(x) < 24 and abs(y) < 26:
            continue
        if float(harra_mask(x, y)) > 0.3:
            continue
        PALMS.append((x, y, _R.uniform(7, 12), int(_R.integers(0, 10000))))
NEAR_PALMS = [(17, 6, 9.5, 1), (19, -9, 8.0, 2), (14, 19, 10.0, 3), (-17, 16, 8.5, 4), (-19, 3, 9.0, 5), (21, 15, 7.5, 6),
              (18, -15, 9.5, 7), (24, -1, 10.0, 8)]
HOUSES = []
for _k in range(26):
    a = _R.uniform(-1.9, 1.2); rr = _R.uniform(45, 140)
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if float(harra_mask(x, y)) > 0.3:
        continue
    HOUSES.append((x, y, _R.uniform(5, 8), _R.uniform(5, 7), _R.uniform(2.6, 3.4), _R.uniform(-15, 15)))
CITY = []
for _k in range(110):
    a = _R.uniform(0, 2 * math.pi); rr = _R.uniform(110, 300)
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if float(harra_mask(x, y)) > 0.5 and rr < 220:
        continue
    CITY.append((x, y, _R.uniform(14, 28), _R.uniform(12, 24), _R.uniform(7, 20), _R.uniform(-8, 8)))
STREET_PALMS = [(sx * 34.0, y, 8.5, 20 + k) for k, y in enumerate(range(-40, 41, 10)) for sx in (-1, 1)]


def _near(cam, p, far):
    c = np.asarray(cam.pos, float)
    return float(np.hypot(p[0] - c[0], p[1] - c[1])) < far


def scenery(cam, t, visible, era='first', far=320, rocks=True, near_palms=True):
    """era: 'first' (köy evleri), 'otto' (bahçeler, çevrede yapı yok), 'modern' (şehir ve meydan ağaçları)."""
    objs = []
    if rocks:
        for (x, y, s, sd) in ROCKS:
            if _near(cam, (x, y), min(far, 230)) and visible(cam, (x, y, s * 0.4), 80):
                objs.append(HI.boulder((x, y, s * 0.25), s, sd, col=BASALT_D * 1.15, squash=(1.0, 0.85, 0.55)))
    for (x, y, h, sd) in PALMS:
        if era == 'modern' and abs(x) < 75 and abs(y) < 80:
            continue
        if _near(cam, (x, y), far) and visible(cam, (x, y, h / 2), 120):
            objs.append(MD.palm(cam, x, y, h, t, sd))
    if near_palms and era != 'modern':
        for (x, y, h, sd) in NEAR_PALMS:
            if visible(cam, (x, y, h / 2), 160):
                objs.append(MD.palm(cam, x, y, h, t, sd))
    if era == 'first':
        for (x, y, w, d, h, rot) in HOUSES:
            if _near(cam, (x, y), far) and visible(cam, (x, y, h / 2), 80):
                objs.append(house(x, y, w, d, h, rot, (0.78, 0.66, 0.52), old=True))
    if era == 'modern':
        for (x, y, w, d, h, rot) in CITY:
            if _near(cam, (x, y), far + 120) and not _near(cam, (x, y), 90) and visible(cam, (x, y, h / 2), 120):
                objs.append(house(x, y, w, d, h, rot, (0.90, 0.87, 0.82)))
        for (x, y, h, sd) in STREET_PALMS:
            if visible(cam, (x, y, h / 2), 120):
                objs.append(MD.palm(cam, x, y, h, t, sd, scale=0.85))
    return objs


# ---------- yön oku: zemine çizilmiş altın ok (açı: kuzeyden saat yönünde, derece) ----------
def arrow(ang, c=ARROW_C, L=13.0, w=5.2, z=0.06, emit=0.5, col=(0.98, 0.76, 0.30), alpha=1.0):
    a = math.radians(ang)
    fwd = np.array([math.sin(a), math.cos(a)]); side = np.array([math.cos(a), -math.sin(a)])
    head = L * 0.42
    loc = [(-w * 0.2, -L / 2), (w * 0.2, -L / 2), (w * 0.2, L / 2 - head), (w / 2, L / 2 - head), (0.0, L / 2),
           (-w / 2, L / 2 - head), (-w * 0.2, L / 2 - head)]
    pts = [(c[0] + side[0] * sx + fwd[0] * fy, c[1] + side[1] * sx + fwd[1] * fy, z) for (sx, fy) in loc]
    tip = (c[0] + fwd[0] * L / 2, c[1] + fwd[1] * L / 2, z)
    return Obj([Face(pts, np.asarray(col), emit=emit, two=True, inkw=0.9, alpha=alpha)], closed=False, sort=False, layer=1,
               anchor=(c[0], c[1], z)), tip


# ---------- ilk mescit (Benî Selime) ----------
def first(cam, wall=1.0, canopy=1.0, rect=FIRST, stone=False):
    x0, x1, y0, y1 = rect
    th = 0.7
    hgt = (3.4 if stone else 2.6) * wall
    fn = K.rubble_fn(seed=4) if stone else MD.brick_fn(MD.MUD, seed=2)
    col = K.BASALT if stone else MD.MUD
    objs = []
    segs = [(x0 - th, y0 - th, -1.6, y0), (1.6, y0 - th, x1 + th, y0), (x1, y0, x1 + th, -2.2), (x1, 2.2, x1 + th, y1),
            (x0 - th, y1, x1 + th, y1 + th), (x0 - th, y0, x0, y1)]
    if hgt > 0.05:
        for (a, b, c, d) in segs:
            objs.append(Obj(MD.wall_box(a, b, c, d, 0, hgt, fn, col), closed=True, layer=2))
    ch = 2.6
    if canopy > 0.01 and not stone:
        for row_y in (y1 - 2.4, y1 - 4.8):
            for k, xx in enumerate(np.linspace(x0 + 2.0, x1 - 2.0, 6)):
                objs.append(Obj([cylinder(cam, (xx, row_y, 0), 0.2, 0, ch, MD.PALM_TRUNK * (0.9 + 0.08 * (k % 3)), inkw=0.5)],
                                closed=False, layer=2, anchor=(xx, row_y, 1.3)))
        ya = y1 - 5.6
        o = np.array([x0, ya, ch]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
        objs.append(Obj([Face([(x0 - 0.2, ya, ch), (x1 + 0.2, ya, ch), (x1 + 0.2, y1 + 0.4, ch), (x0 - 0.2, y1 + 0.4, ch)],
                              np.array([0.62, 0.55, 0.36]), mat=(MD.frond_roof_fn(3), o, u, v), two=True, inkw=0.7, alpha=min(1.0, canopy))],
                        closed=False, layer=3, anchor=(0.0, y1 - 2.8, ch)))
    if stone and wall > 0.9:
        # Ömer b. Abdülazîz'in yenilemesi (temsilî): güneyde, yeni kıble yönünde taş direkli örtülü harim
        hy = y0 + 7.0
        for xx in np.linspace(x0 + 2.2, x1 - 2.2, 5):
            objs.append(Obj(prism([(xx - 0.4, hy - 0.4), (xx + 0.4, hy - 0.4), (xx + 0.4, hy + 0.4), (xx - 0.4, hy + 0.4)], 0, hgt,
                                  K.BASALT * 1.05, inkw=0.5), closed=True, layer=2))
        objs.append(Obj([Face([(x0, y0, hgt), (x1, y0, hgt), (x1, hy + 0.5, hgt), (x0, hy + 0.5, hgt)], ROOF_E, inkw=0.6)],
                        closed=False, layer=3, anchor=(0.0, (y0 + hy) / 2, hgt)))
    return objs


# ---------- Kanûnî dönemi (1543-44) ----------
def kanuni(cam, grow=1.0, court=1.0, lit=0.0, rect=OTTO):
    x0, x1, y0, y1 = rect
    h = 5.2 * grow
    por = 4.2
    objs = []
    if court > 0.01:
        cx0, cx1, cy0, cy1 = COURT
        fn = K.rubble_fn(seed=7)
        ch = 2.4 * court
        for (a, b, c, d) in ((cx0 - 0.6, cy0 - 0.6, cx1 + 0.6, cy0), (cx1, cy0, cx1 + 0.6, -2.0), (cx1, 2.0, cx1 + 0.6, cy1),
                             (cx0 - 0.6, cy1, cx1 + 0.6, cy1 + 0.6), (cx0 - 0.6, cy0, cx0, cy1)):
            objs.append(Obj(MD.wall_box(a, b, c, d, 0, ch, fn, K.BASALT), closed=True, layer=2))
    if h < 0.1:
        return objs
    wall = K.arches_fn(LIMEW, bay=4.0, h=5.2, win=True, lit=lit)
    arc = K.arches_fn(LIMEW, bay=4.0, h=5.2, lit=lit * 0.6)
    inner = K.arches_fn(LIMEW * 0.96, bay=5.0, h=5.2, win=True, lit=lit)
    faces = []
    for (a, b, fnc) in (((x1, y0), (x1, y1), wall), ((x0, y1), (x0, y0), wall), ((x0, y0), (x1, y0), arc), ((x1, y1), (x0, y1), arc),
                        ((x0, y0 + por), (x1, y0 + por), inner), ((x1, y1 - por), (x0, y1 - por), inner)):
        o, u, v = frame_uv(a, b)
        faces.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], LIMEW, mat=(fnc, o, u, v), inkw=0.7,
                               two=True)], closed=False, layer=2, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h / 2)))
    objs += faces
    # ahşap düz çatı ve alçak korkuluk
    o = np.array([x0, y0, h]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])

    def beams(uu, vv, P):
        s = (np.abs((vv % 1.1) - 0.55) < 0.07)
        n = vnoise(uu, vv, 1.4, 8)
        alb = ROOF_E[None] * (0.9 + 0.16 * n)[:, None]
        return np.where(s[:, None], alb * 0.86, alb)
    objs.append(Obj([Face([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], ROOF_E, mat=(beams, o, u, v), inkw=0.6)],
                    closed=False, layer=3, anchor=(0.0, 0.0, h)))
    for (a, b, c, d) in ((x0 - 0.2, y0 - 0.2, x1 + 0.2, y0 + 0.2), (x0 - 0.2, y1 - 0.2, x1 + 0.2, y1 + 0.2), (x0 - 0.2, y0, x0 + 0.2, y1),
                         (x1 - 0.2, y0, x1 + 0.2, y1)):
        objs.append(Obj(prism([(a, b), (c, b), (c, d), (a, d)], h, h + 0.55, LIMEW * 0.98, inkw=0.5), closed=True, layer=3))
    return objs


def porch_lines(rect=OTTO, z=2.6):
    """Kuzey ve güney revaklarının cephe çizgileri (parıltı için)."""
    x0, x1, y0, y1 = rect
    return [(x0, y0 - 0.3, z), (x1, y0 - 0.3, z)], [(x0, y1 + 0.3, z), (x1, y1 + 0.3, z)]


# ---------- 1987 yapısı ----------
def minaret_q(cam, x, y, H, col=GRANITE, crescent=True, lit=0.0):
    """Kare gövde (çatı hizasına dek kemer panolu), üstte silindir gövde, şerefe, fener ve küçük kubbe (temsilî).
    İki parça döner: kare gövde kapalı ve sıralı; üst gövde alttan üste çizim sırasıyla."""
    b = 2.3
    hb = min(H, 13.0)
    fs = prism([(x - b, y - b), (x + b, y - b), (x + b, y + b), (x - b, y + b)], 0, hb, col, inkw=0.7)
    win = K.arches_fn(col, bay=2 * b, h=hb, win=True, lit=lit)
    for f in fs[:4]:
        o, u, v = frame_uv((f.p[0][0], f.p[0][1]), (f.p[1][0], f.p[1][1]))
        f.mat = (win, o, u, v)
    out = []
    if H > hb + 1:
        fs += prism([(x - b * 1.1, y - b * 1.1), (x + b * 1.1, y - b * 1.1), (x + b * 1.1, y + b * 1.1), (x - b * 1.1, y + b * 1.1)],
                    hb, hb + 0.6, col * 0.97, inkw=0.6)
        c = (x, y, 0)
        up = [cylinder(cam, c, b * 0.72, hb + 0.6, H * 0.74, col),
              cylinder(cam, c, b * 1.02, H * 0.74, H * 0.77, col * 1.04),
              cylinder(cam, c, b * 0.55, H * 0.77, H * 0.88, col),
              cylinder(cam, c, b * 0.70, H * 0.88, H * 0.895, col * 1.03),
              dome(cam, (x, y, H * 0.895), b * 0.6, DOME_W, hr=1.25, point=0.25)]
        if crescent:
            up.append(cylinder(cam, c, 0.07, H * 0.895 + b * 0.72, H * 0.99, np.array([0.80, 0.64, 0.28]), inkw=0.4))
        out.append(Obj(up, closed=False, sort=False, anchor=(x, y, (hb + H) / 2), layer=2))
    out.insert(0, Obj(fs, closed=True, sort=True, anchor=(x, y, hb / 2), layer=2))
    return out


def modern(cam, grow=1.0, domes=1.0, minarets=1.0, lit=0.0):
    hx0, hx1, hy0, hy1 = HALL
    yx0, yx1, yy0, yy1 = YARD
    hh = 10.0 * grow
    ph = 7.0 * grow
    objs = []
    if grow > 0.02:
        win = K.arches_fn(GRANITE, bay=6.5, h=10.0, win=True, lit=lit)
        for (a, b) in (((hx0, hy0), (hx1, hy0)), ((hx1, hy0), (hx1, hy1)), ((hx0, hy1), (hx0, hy0))):
            o, u, v = frame_uv(a, b)
            objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], hh), (a[0], a[1], hh)], GRANITE, mat=(win, o, u, v),
                                  inkw=0.7)], closed=False, layer=2, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, hh / 2)))
        # avluya bakan harim cephesi: büyük kemerler
        big = K.arches_fn(GRANITE, bay=8.6, h=10.0, lit=lit * 0.7)
        o, u, v = frame_uv((hx1, hy1), (hx0, hy1))
        objs.append(Obj([Face([(hx1, hy1, 0), (hx0, hy1, 0), (hx0, hy1, hh), (hx1, hy1, hh)], GRANITE, mat=(big, o, u, v), inkw=0.7, two=True)],
                        closed=False, layer=2, anchor=(0.0, hy1, hh / 2)))
        objs.append(Obj([Face([(hx0, hy0, hh), (hx1, hy0, hh), (hx1, hy1, hh), (hx0, hy1, hh)], GRANITE * 0.97, inkw=0.6)],
                        closed=False, layer=3, anchor=(0.0, (hy0 + hy1) / 2, hh)))
        # korkuluk (mazgallı)
        for (a, b, c, d) in ((hx0 - 0.3, hy0 - 0.3, hx1 + 0.3, hy0 + 0.3), (hx0 - 0.3, hy0, hx0 + 0.3, hy1), (hx1 - 0.3, hy0, hx1 + 0.3, hy1),
                             (hx0 - 0.3, hy1 - 0.3, hx1 + 0.3, hy1 + 0.3)):
            objs.append(Obj(prism([(a, b), (c, b), (c, d), (a, d)], hh, hh + 0.9 * grow, GRANITE * 0.99, inkw=0.5), closed=True, layer=3))
        # avlu revakları: doğu, batı, kuzey
        arc = K.arches_fn(GRANITE, bay=5.2, h=7.0, lit=lit * 0.5)
        winp = K.arches_fn(GRANITE, bay=5.2, h=7.0, win=True, lit=lit)
        for (ax, ay, bx, by, inner) in ((yx0, yy0, yx0 + 6.0, yy1 - 6.0, 1), (yx1 - 6.0, yy0, yx1, yy1 - 6.0, 3), (yx0, yy1 - 6.0, yx1, yy1, 0)):
            quad = [(ax, ay), (bx, ay), (bx, by), (ax, by)]
            for i in range(4):
                a, b = quad[i], quad[(i + 1) % 4]
                if (inner == 0 and i == 0) or (inner == 1 and i == 1) or (inner == 3 and i == 3):
                    fnc = arc
                elif (inner == 0 and i in (1, 3)) or (inner in (1, 3) and i in (0, 2)):
                    continue
                else:
                    fnc = winp
                o, u, v = frame_uv(a, b)
                objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], ph), (a[0], a[1], ph)], GRANITE, mat=(fnc, o, u, v),
                                      inkw=0.7, two=True)], closed=False, layer=2, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ph / 2)))
            objs.append(Obj([Face([(ax, ay, ph), (bx, ay, ph), (bx, by, ph), (ax, by, ph)], GRANITE * 0.96, inkw=0.6)],
                            closed=False, layer=3, anchor=((ax + bx) / 2, (ay + by) / 2, ph)))
    # iki kubbe: 8,7 m çap, ≈ 8,2 m yükseklik (kasnak + kubbe)
    if domes > 0.01 and grow > 0.95:
        R = 4.35
        for k, (cx, cy) in enumerate(DOMES):
            sk = max(0.0, min(1.0, domes * 2.0 - k * 0.8))
            if sk <= 0:
                continue
            sk = sk * sk * (3 - 2 * sk)
            zt = hh + 3.0 * sk
            fs = [cylinder(cam, (cx, cy, 0), R * 1.06, hh, zt, GRANITE * 0.97, inkw=0.6)]
            fs.append(dome(cam, (cx, cy, zt), R, DOME_W, hr=1.2 * sk + 0.05, point=0.12))
            objs.append(Obj(fs, closed=False, sort=False, layer=4, anchor=(cx, cy, zt)))
    if minarets > 0.01:
        for (mx, my) in MINS:
            objs += minaret_q(cam, mx, my, max(2.0, 38.0 * minarets), crescent=minarets > 0.98, lit=lit)
    return objs


def dome_tops():
    return [(cx, cy, 17.6) for (cx, cy) in DOMES]


def minaret_tops():
    return [(mx, my, 34.0) for (mx, my) in MINS]
