# Kudüs modelleri: Harem-i şerif düzlüğü, Kıble Mescidi (Mescid-i Aksâ'nın ana binası), Kubbetü's-Sahre,
# servi ve zeytin ağaçları, sur. Ölçüler TDV "Mescid-i Aksâ" maddesine göre yaklaşık; temsilî çizim.
# Dünya: x doğu, y kuzey (metre). Harem'in surları: kuzey 321, güney 283, doğu 474, batı 490 m.
import math
import numpy as np
from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise
from .medina import wall_box, brick_fn, arcade_fn

LIME_STONE = np.array([0.86, 0.80, 0.68])
LEAD_A = np.array([0.60, 0.62, 0.66])
GOLD_D = np.array([0.86, 0.68, 0.30])
TILE_BLUE = np.array([0.30, 0.46, 0.66])
CYPRESS = np.array([0.20, 0.34, 0.22])
OLIVE = np.array([0.46, 0.52, 0.36])

HARAM = [(-140.0, -245.0), (143.0, -235.0), (165.0, 235.0), (-155.0, 245.0)]   # GB, GD, KD, KB
QIBLI = (-47.0, 8.0, -233.0, -153.0)          # x0, x1, y0, y1 (55 × 80 m, yedi nef)
ROCK = (-10.0, -5.0)                           # Kubbetü's-Sahre'nin ortası
UPPER = (-80.0, 62.0, -78.0, 82.0)             # yükseltilmiş üst düzlük


def platform_faces(h=0.0):
    return [Face([(p[0], p[1], h) for p in HARAM], LIME_STONE, ink=False)]


def tile_fn(base=TILE_BLUE):
    base = np.asarray(base)

    def fn(u, v, P):
        a = (np.sin(u * 3.1) * np.sin(v * 3.1) > 0.2)
        band = (v > 7.6) & (v < 9.0)
        alb = np.repeat(base[None], len(u), 0) * (0.9 + 0.12 * a)[:, None]
        alb = np.where(band[:, None], np.array([0.86, 0.80, 0.62])[None], alb)
        low = v < 3.2
        return np.where(low[:, None], np.array([0.88, 0.85, 0.80])[None], alb)
    return fn


def dome_of_rock(cam, gold=1.0):
    """Kubbetü's-Sahre: sekizgen gövde (çinili), kasnak, altın kubbe."""
    cx, cy = ROCK
    R = 26.0
    oct_ = [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    fs = []
    for i in range(8):
        a, b = oct_[i], oct_[(i + 1) % 8]
        o, u, v = frame_uv(a, b)
        fs.append(Face([(a[0], a[1], 4.0), (b[0], b[1], 4.0), (b[0], b[1], 15.5), (a[0], a[1], 15.5)], TILE_BLUE, mat=(tile_fn(), o, u, v), inkw=0.8))
    fs.append(Face([(p[0], p[1], 15.5) for p in oct_], LEAD_A * 1.05, inkw=0.7))
    body = Obj(fs, closed=True, layer=2, anchor=(cx, cy, 10))
    drum = [cylinder(cam, (cx, cy, 0), 11.0, 15.5, 24.0, TILE_BLUE * 0.95, inkw=0.8)]
    col = GOLD_D * gold + LEAD_A * (1 - gold)
    drum.append(dome(cam, (cx, cy, 24.0), 11.2, col, hr=1.05, point=0.12))
    drum.append(cylinder(cam, (cx, cy, 0), 0.25, 35.5, 39.0, GOLD_D, inkw=0.4))
    top = Obj(drum, closed=False, sort=False, layer=3, anchor=(cx, cy, 25))
    return [body, top]


def qibli_mosque(cam, s=1.0, wide=False, dome_col=LEAD_A, burnt=0.0, porch=True, collapse=0.0):
    """Kıble Mescidi. wide: Emevî/Abbâsî dönemindeki geniş hâli (15 nef); s: yükselme (0..1)."""
    x0, x1, y0, y1 = QIBLI
    if wide:
        x0, x1 = x0 - 24, x1 + 24
    hgt = 11.0 * s
    if hgt < 0.05:
        return []
    col = LIME_STONE * (1 - 0.5 * burnt)
    fn = brick_fn(col, course=0.55, length=1.1, seed=11)
    objs = [Obj(wall_box(x0, y0, x1, y1, 0, hgt * (1 - 0.45 * collapse), fn, col), closed=True, layer=2)]
    if s > 0.98:
        # orta nef: daha yüksek, kubbe güneyde (mihrap önü)
        cx = (x0 + x1) / 2
        objs.append(Obj(wall_box(cx - 6, y0, cx + 6, y1, 0, 14.0 * (1 - 0.5 * collapse), fn, col), closed=True, layer=2.1))
        if collapse < 0.5:
            objs.append(Obj([cylinder(cam, (cx, y0 + 12, 0), 8.0, 14.0, 17.0, col * 0.95)], closed=False, layer=3, anchor=(cx, y0 + 12, 15)))
            objs.append(Obj([dome(cam, (cx, y0 + 12, 17.0), 8.2, dome_col, hr=0.95, point=0.1)], closed=False, layer=3.1, anchor=(cx, y0 + 12, 19)))
        if porch and not wide:
            o, u, v = frame_uv((x0 + 4, y1 + 0.1), (x1 - 4, y1 + 0.1))
            objs.append(Obj([Face([(x0 + 4, y1 + 0.1, 0), (x1 - 4, y1 + 0.1, 0), (x1 - 4, y1 + 0.1, 9.0), (x0 + 4, y1 + 0.1, 9.0)], col * 1.02,
                                  mat=(arcade_fn(col * 1.02, bay=(x1 - x0 - 8) / 7, h=9.0), o, u, v), inkw=0.7)], closed=False, layer=3,
                            anchor=(cx, y1, 4)))
    return objs


def cypress(cam, x, y, h, t=0.0):
    return Obj([cylinder(cam, (x, y, 0), 0.25, 0, 1.5, np.array([0.40, 0.30, 0.22]), inkw=0.4),
                cone(cam, (x, y, 0), 1.3, 1.0, h, CYPRESS * (0.95 + 0.1 * math.sin(x)), inkw=0.6)], closed=False, sort=False,
               anchor=(x, y, h / 2), layer=2)


def olive(cam, x, y, h):
    return Obj([cylinder(cam, (x, y, 0), 0.3, 0, h * 0.45, np.array([0.42, 0.34, 0.26]), inkw=0.4),
                dome(cam, (x, y, h * 0.35), h * 0.42, OLIVE * (0.95 + 0.1 * math.cos(y)), hr=1.1, point=0.0)], closed=False, sort=False,
               anchor=(x, y, h / 2), layer=2)


def city_wall(seg_a, seg_b, h=12.0, col=np.array([0.80, 0.72, 0.58])):
    """Sur parçası: mazgallı üst kenar."""
    a = np.asarray(seg_a, float); b = np.asarray(seg_b, float)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    o, u, v = frame_uv(a, b)

    def fn(uu, vv, P):
        crenel = (vv > h - 1.2) & (((uu % 3.0) / 3.0) > 0.5)
        alb = np.repeat(col[None], len(uu), 0) * (0.9 + 0.1 * vnoise(uu, vv, 1.2, 3))[:, None]
        return np.where(crenel[:, None], alb * 0.82, alb)
    return Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], col, mat=(fn, o, u, v), two=True, inkw=0.6)


def minaret_sq(cam, x, y, H=38.0, col=LIME_STONE):
    """Memlük usulü kare minare."""
    fs = prism([(x - 3, y - 3), (x + 3, y - 3), (x + 3, y + 3), (x - 3, y + 3)], 0, H * 0.7, col, inkw=0.7)
    fs += prism([(x - 3.6, y - 3.6), (x + 3.6, y - 3.6), (x + 3.6, y + 3.6), (x - 3.6, y + 3.6)], H * 0.7, H * 0.73, col * 1.05, inkw=0.6)
    fs += prism([(x - 2.2, y - 2.2), (x + 2.2, y - 2.2), (x + 2.2, y + 2.2), (x - 2.2, y + 2.2)], H * 0.73, H * 0.9, col, inkw=0.6)
    fs.append(dome(cam, (x, y, H * 0.9), 2.2, LEAD_A, hr=1.2, point=0.3))
    return Obj(fs, closed=False, sort=False, anchor=(x, y, H / 2), layer=2)
