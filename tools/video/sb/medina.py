# Medine modelleri: hurma ağacı, kerpiç ve hurma dalı dokuları, Mescid-i Nebevî'nin dönemleri, Medine minaresi,
# şemsiye, büyük genişleme binası. Ölçüler TDV "Mescid-i Nebevî" maddesine göre yaklaşık; temsilî çizim.
# Dünya: x doğu, y kuzey; başlangıç ilk mescidin ortası. Kıble (Mekke) güneyde.
import math
import numpy as np
from .geo import Face, Obj, nrm, frame_uv, prism
from .models import cylinder, cone, dome, vnoise

MUD = np.array([0.72, 0.57, 0.40])
STONE_M = np.array([0.74, 0.68, 0.60])
LEADC = np.array([0.55, 0.57, 0.61])
GREEN_DOME = np.array([0.22, 0.56, 0.33])
PALM_TRUNK = np.array([0.46, 0.34, 0.22])
FROND = [np.array(c) for c in ([0.30, 0.46, 0.22], [0.36, 0.50, 0.24], [0.42, 0.52, 0.28], [0.28, 0.40, 0.20])]
WHITE_M = np.array([0.93, 0.92, 0.89])

# ilk mescit (60 × 70 zirâ ≈ 30 × 34 m) ve odalar (doğu duvarının güney kısmında)
FIRST = (-15.0, 15.0, -17.0, 17.0)
HUJRA = (19.0, -11.0)            # Hücre-i Saâdet'in yeri (bugün Yeşil Kubbe'nin altı)
OTTOMAN = (-59.0, 27.0, -30.0, 86.0)   # Abdülmecid dönemi dış duvarları (86 × 116 m)


def brick_fn(base=MUD, course=0.32, length=0.62, seed=0):
    base = np.asarray(base)

    def fn(u, v, P):
        k = np.floor(v / course)
        off = (k % 2) * length * 0.5
        j = np.floor((u + off) / length)
        h = (np.sin(j * 12.9898 + k * 78.233 + seed) * 43758.5453) % 1.0
        alb = base[None] * (0.88 + 0.2 * h)[:, None]
        jx = np.abs(((u + off) / length) % 1.0 - 0.5) > 0.46
        jy = (v % course) < 0.035
        return np.where((jx | jy)[:, None], alb * 0.8, alb)
    return fn


def frond_roof_fn(seed=0):
    def fn(u, v, P):
        s = np.sin(u * 9.0 + np.sin(v * 1.3) * 2.0) * 0.5 + 0.5
        n = vnoise(u, v, 0.7, seed)
        alb = np.array([0.62, 0.55, 0.36])[None] * (0.8 + 0.25 * s + 0.15 * (n - 0.5))[:, None]
        g = (s > 0.75)[:, None]
        return np.where(g, alb * np.array([0.85, 1.0, 0.75]), alb)
    return fn


def wall_box(x0, y0, x1, y1, z0, z1, fn, col, ink=True):
    """Kalın duvar (dış yüzlerde piksel başına doku)."""
    base = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    fs = []
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        fs.append(Face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col, mat=(fn, o, u, v), ink=ink))
    fs.append(Face([(p[0], p[1], z1) for p in base], col * 1.05, ink=ink))
    return fs


def enclosure(x0, x1, y0, y1, hgt, thick, fn, col, gaps=()):
    """Dört duvarlı avlu; gaps: [(kenar, a, b)] kapı boşlukları (kenar 0:güney 1:doğu 2:kuzey 3:batı)."""
    objs = []
    sides = [((x0, y0 - thick), (x1, y0)), ((x1, y0), (x1 + thick, y1)), ((x0, y1), (x1, y1 + thick)), ((x0 - thick, y0), (x0, y1))]
    for k, ((ax, ay), (bx, by)) in enumerate(sides):
        segs = [(ax, ay, bx, by)]
        for (e, ga, gb) in gaps:
            if e != k:
                continue
            new = []
            for (sx0, sy0, sx1, sy1) in segs:
                if k in (0, 2):
                    if ga > sx0 and gb < sx1:
                        new += [(sx0, sy0, ga, sy1), (gb, sy0, sx1, sy1)]
                    else:
                        new.append((sx0, sy0, sx1, sy1))
                else:
                    if ga > sy0 and gb < sy1:
                        new += [(sx0, sy0, sx1, ga), (sx0, gb, sx1, sy1)]
                    else:
                        new.append((sx0, sy0, sx1, sy1))
            segs = new
        for (sx0, sy0, sx1, sy1) in segs:
            objs.append(Obj(wall_box(sx0, sy0, sx1, sy1, 0, hgt, fn, col), closed=True, layer=2))
    return objs


def palm(cam, x, y, h, t=0.0, seed=0, scale=1.0):
    """Hurma ağacı: hafif eğik gövde, rüzgârda salınan yapraklar."""
    r = np.random.default_rng(seed)
    lean = r.normal(0, 0.06, 2)
    top = np.array([x + lean[0] * h, y + lean[1] * h, h])
    fs = [cylinder(cam, (x, y, 0), 0.22 * scale, 0, h * 0.55, PALM_TRUNK * 0.95, inkw=0.5),
          cylinder(cam, ((x + top[0]) / 2 + lean[0] * 0.2, (y + top[1]) / 2, 0), 0.19 * scale, h * 0.5, h, PALM_TRUNK, inkw=0.5)]
    n = 13
    sway = 0.07 * math.sin(t * 1.4 + seed)
    for k in range(n):
        a = 2 * math.pi * k / n + r.uniform(-0.15, 0.15) + sway
        L = r.uniform(3.2, 4.6) * scale
        droop = r.uniform(0.9, 2.3) * scale * (1 + 0.15 * math.sin(t * 2.1 + k))
        d = np.array([math.cos(a), math.sin(a), 0.0])
        side = np.array([-math.sin(a), math.cos(a), 0.0])
        w = 0.42 * scale
        mid = top + d * L * 0.5 + np.array([0, 0, 0.35 * scale - droop * 0.25])
        tip = top + d * L + np.array([0, 0, -droop])
        pts = [top + side * 0.05, mid + side * w, tip, mid - side * w, top - side * 0.05]
        fs.append(Face(pts, FROND[k % 4] * r.uniform(0.9, 1.1), two=True, inkw=0.45))
    return Obj(fs, closed=False, sort=True, anchor=top, layer=2)


def minaret_med(cam, x, y, H, col=STONE_M, top_col=None, base=3.0, crescent=True):
    """Medine minaresi: kare kaide, silindir gövde, iki şerefe, soğan kubbe ve hilal."""
    top_col = LEADC if top_col is None else top_col
    fs = prism([(x - base, y - base), (x + base, y - base), (x + base, y + base), (x - base, y + base)], 0, H * 0.22, col, inkw=0.7)
    c = (x, y, 0)
    fs.append(cylinder(cam, c, base * 0.62, H * 0.22, H * 0.55, col))
    fs.append(cylinder(cam, c, base * 0.95, H * 0.55, H * 0.58, col * 1.07))
    fs.append(cylinder(cam, c, base * 0.52, H * 0.58, H * 0.78, col))
    fs.append(cylinder(cam, c, base * 0.85, H * 0.78, H * 0.80, col * 1.07))
    fs.append(cylinder(cam, c, base * 0.42, H * 0.80, H * 0.88, col * 1.02))
    fs.append(dome(cam, (x, y, H * 0.88), base * 0.5, top_col, hr=1.5, point=0.35))
    if crescent:
        fs.append(cylinder(cam, (x, y, 0), 0.06 * base, H * 0.88 + base * 0.8, H * 0.98, np.array([0.80, 0.64, 0.28]), inkw=0.4))
    return Obj(fs, closed=False, sort=False, anchor=(x, y, H * 0.3), layer=2)


def umbrella(cx, cy, size, h, open_=1.0, col=WHITE_M):
    """Medine şemsiyesi: direk ve kare tente (açıklık 0..1)."""
    fs = []
    s = size / 2 * max(0.05, open_)
    apex = np.array([cx, cy, h + 0.8 * open_])
    cs = [np.array([cx - s, cy - s, h]), np.array([cx + s, cy - s, h]), np.array([cx + s, cy + s, h]), np.array([cx - s, cy + s, h])]
    for i in range(4):
        fs.append(Face([apex, cs[i], cs[(i + 1) % 4]], col * (0.96 + 0.04 * i), two=True, inkw=0.4))
    fs += prism([(cx - 0.5, cy - 0.5), (cx + 0.5, cy - 0.5), (cx + 0.5, cy + 0.5), (cx - 0.5, cy + 0.5)], 0, h, col * 0.9, inkw=0.4)
    return Obj(fs, closed=False, anchor=(cx, cy, h), layer=2)


def arcade_fn(base=WHITE_M, bay=6.0, h=12.0):
    base = np.asarray(base)

    def fn(u, v, P):
        uu = (u % bay) / bay
        ax = np.abs(uu - 0.5) * 2
        top = 0.25 * h + 0.45 * h * np.sqrt(np.clip(1 - ax ** 2, 0, 1))
        arch = (ax < 0.62) & (v < top) & (v > 0.3)
        alb = np.repeat(base[None], len(u), 0) * (0.97 + 0.03 * np.sin(u * 0.4))[:, None]
        return np.where(arch[:, None], np.array([0.42, 0.38, 0.34])[None], alb)
    return fn
