# Hira (Nur Dağı) modelleri: radyal ağlı yükselti alanı (sivri zirve, sırtlar, çevre tepeler), kaya blokları (mağara ağzı,
# yalnız dıştan; içi çizilmez), Osmanlı su sarnıcı kalıntısı, eteklerdeki bugünkü yerleşim.
# TDV "Hira": Kâbe'nin ≈ 5 km kuzeydoğusu; çevresinden dik ve yüksek, sivri ve çıplak kaya tepe; mağara zirvenin ≈ 20 m
# altında, kaya blokları arasında tünel gibi bir boşluk; mağaranın biraz yukarısında Osmanlı sarnıcı kalıntısı.
# Yükseklikler temsilîdir. Dünya: x doğu, y kuzey; zirve başlangıçta. Kâbe güneybatıda (yön ≈ 223°).
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import vnoise, house

ROCK = np.array([0.58, 0.49, 0.42])
ROCK_D = np.array([0.46, 0.38, 0.33])
SAND = np.array([0.80, 0.70, 0.56])
PEAK_H = 300.0
KAABA_BEAR = 223.0     # zirveden Kâbe'ye yön (derece, kuzeyden saat yönünde)
HILLS = [(-950, -420, 150, 330), (720, -860, 135, 300), (-700, 880, 120, 320), (1150, 380, 160, 360), (-1500, 300, 110, 420),
         (300, 1350, 130, 380), (1600, -500, 120, 420), (-300, -1500, 95, 380)]


def _bdir(b):
    a = math.radians(b)
    return math.sin(a), math.cos(a)


def _height_raw(x, y):
    """Yükselti (m): sivri ana tepe (yanında omuz), yamaç sırtları, çevre tepeler, kaya pürüzü; vektörel."""
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64)
    r = np.hypot(x, y * 0.92)
    th = np.arctan2(y, x)
    R = 640.0 * (1 + 0.22 * np.sin(3 * th + 1.0) + 0.12 * np.sin(5 * th + 2.3) + 0.06 * np.sin(9 * th + 0.4))
    u = np.clip(r / R, 0, 1)
    h = PEAK_H * (1 - u) ** 1.9
    h = h + 26.0 * np.abs(np.sin(4 * th + 0.7)) ** 3 * np.clip(u * 4, 0, 1) * (1 - u)      # yamaç sırtları
    h = h + np.exp(-(r / 46.0) ** 2) * 34.0                                                 # sivri zirve
    h = h + 24.0 * np.exp(-((x - 62.0) ** 2 + (y - 44.0) ** 2) / 38.0 ** 2)                  # kuzeydoğuda omuz
    for (hx, hy, hh, hr) in HILLS:
        d = np.hypot(x - hx, y - hy) / hr
        h = h + hh * np.exp(-d ** 2 * 1.6) * (1 + 0.25 * np.sin(np.arctan2(y - hy, x - hx) * 4 + hx))
    rough = (vnoise(x, y, 38.0, 3) - 0.5) * 24 + (vnoise(x, y, 12.0, 5) - 0.5) * 8
    h = h + rough * np.clip(h / 60.0, 0.15, 1.0)
    return h


def _on_slope(fn, bear, drop):
    zs = float(fn(0.0, 0.0))
    dx, dy = _bdir(bear)
    lo, hi = 0.0, 400.0
    for _ in range(40):
        m = (lo + hi) / 2
        if float(fn(dx * m, dy * m)) > zs - drop:
            lo = m
        else:
            hi = m
    return np.array([dx * lo, dy * lo])


_CAVE_XY = _on_slope(_height_raw, KAABA_BEAR, 20.0)          # mağara: Kâbe'ye bakan yamaçta, zirvenin ≈ 20 m altı
_CIS_XY = _on_slope(_height_raw, KAABA_BEAR + 24, 6.0)       # sarnıç kalıntısı: mağaranın biraz yukarısı, zirveye yakın
_TERR = [(_CAVE_XY, 4.5, float(_height_raw(*_CAVE_XY))), (_CIS_XY, 5.0, float(_height_raw(*_CIS_XY)))]


def height(x, y):
    """Yükselti: ham yüzey + mağara önündeki dar düzlük ve sarnıç sekisi (küçük düzlükler)."""
    h = _height_raw(x, y)
    for (c, rad, hc) in _TERR:
        d = np.hypot(np.asarray(x, np.float64) - c[0], np.asarray(y, np.float64) - c[1])
        m = np.exp(-(d / rad) ** 4)
        h = h * (1 - m) + hc * m
    return h


def summit():
    return np.array([0.0, 0.0, float(height(0.0, 0.0))])


def on_slope(bear, drop):
    """Zirveden 'bear' yönünde, zirvenin 'drop' metre altındaki yamaç noktası."""
    xy = _on_slope(height, bear, drop)
    return np.array([xy[0], xy[1], float(height(*xy))])


CAVE = np.array([_CAVE_XY[0], _CAVE_XY[1], float(height(*_CAVE_XY))])
CISTERN = np.array([_CIS_XY[0], _CIS_XY[1], float(height(*_CIS_XY))])


def _rings():
    rs = [0.0]
    r = 4.0
    while r < 2600:
        rs.append(r)
        r *= 1.15
    return np.array(rs)


def terrain(nt=84, col=ROCK, seed=0):
    """Radyal ağ: zirvede sık, uzakta seyrek. Tek nesne, yüzler derinliğe göre sıralanır (katman 0)."""
    rs = _rings()
    ths = np.linspace(0, 2 * math.pi, nt, endpoint=False)
    X = rs[:, None] * np.cos(ths)[None]
    Y = rs[:, None] * np.sin(ths)[None]
    Z = height(X, Y)
    fs = []
    n_r = len(rs)
    for i in range(n_r - 1):
        for j in range(nt):
            j2 = (j + 1) % nt
            if i == 0:
                pts = [(0.0, 0.0, Z[0, 0]), (X[1, j], Y[1, j], Z[1, j]), (X[1, j2], Y[1, j2], Z[1, j2])]
            else:
                pts = [(X[i, j], Y[i, j], Z[i, j]), (X[i + 1, j], Y[i + 1, j], Z[i + 1, j]),
                       (X[i + 1, j2], Y[i + 1, j2], Z[i + 1, j2]), (X[i, j2], Y[i, j2], Z[i, j2])]
            c = np.mean(pts, 0)
            hh = c[2]
            v = (math.sin(c[0] * 0.013 + seed) * math.cos(c[1] * 0.017) * 0.5 + 0.5)
            k = (math.sin(c[0] * 12.9898 + c[1] * 78.233) * 43758.5453) % 1.0
            base = SAND * (1 - min(1.0, hh / 45.0)) + col * min(1.0, hh / 45.0)
            nz = float(vnoise(np.array([c[0]]), np.array([c[1]]), 30.0, 11)[0])
            shade = base * (0.84 + 0.10 * v + 0.16 * nz + 0.06 * (k - 0.5))
            if hh > PEAK_H * 0.55 and k > 0.7:
                shade = shade * 0.88
            fs.append(Face(pts, shade, ink=False, two=True))
    return Obj(fs, closed=False, sort=True, layer=0, anchor=(0, 0, 0))


TERRAIN = None


def terrain_obj():
    global TERRAIN
    if TERRAIN is None:
        TERRAIN = terrain()
    return TERRAIN


# ---------- kaya blokları (mağara ağzı: yalnız dıştan) ----------
def _ico(level=1):
    t = (1 + 5 ** 0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(level):
        cache = {}
        nf = []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                m = V[a] + V[b]
                V.append(m / np.linalg.norm(m))
                cache[key] = len(V) - 1
            return cache[key]
        for (a, b, c) in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = nf
    return np.array(V), F


_ICO = _ico(1)


def boulder(c, size, seed, col=ROCK, squash=(1.0, 0.8, 0.62), rot=0.0, emit=0.0):
    """Düzensiz kaya bloğu: gürültüyle bozulmuş ikosfer (yüzler dışa bakar)."""
    V, F = _ICO
    r = np.random.default_rng(seed)
    amp = 1 + 0.38 * (vnoise(V[:, 0] * 3 + seed, V[:, 1] * 3, 1.0, seed) - 0.5) + 0.18 * (vnoise(V[:, 1] * 7, V[:, 2] * 7 + seed, 1.0, seed + 1) - 0.5)
    P = V * amp[:, None] * np.array(squash)[None] * size
    cr, sr = math.cos(rot), math.sin(rot)
    P = np.stack([P[:, 0] * cr - P[:, 1] * sr, P[:, 0] * sr + P[:, 1] * cr, P[:, 2]], 1) + np.asarray(c)[None]
    shade = col * r.uniform(0.85, 1.1)
    fs = []
    for k, (a, b, cc) in enumerate(F):
        kk = (math.sin(k * 12.9898 + seed) * 43758.5453) % 1.0
        fs.append(Face([P[a], P[b], P[cc]], shade * (0.9 + 0.18 * kk), ink=False, emit=emit))
    return Obj(fs, closed=True, sort=True, layer=2, anchor=tuple(np.asarray(c)))


def cave_mouth(base=None, seed=0):
    """Mağara ağzı (dıştan): iki yanda kaya blokları, üstte eğik kaya; arada karanlık boşluk."""
    if base is None:
        base = CAVE
    bx, by, bz = base
    dx, dy = _bdir(KAABA_BEAR)
    px, py = -dy, dx
    objs = []
    for (u, v, z, s, sq, rot) in ((-2.6, 0.4, 1.6, 2.4, (1.0, 0.9, 0.95), 0.3), (2.7, 0.2, 1.5, 2.3, (0.9, 1.0, 0.9), 1.1),
                                  (-0.2, -0.6, 4.2, 3.2, (1.25, 0.9, 0.45), 0.6), (-4.6, 1.8, 1.4, 2.6, (1.0, 0.9, 0.8), 2.0),
                                  (4.8, 1.6, 1.2, 2.4, (1.0, 1.0, 0.7), 0.4), (0.6, 2.8, 3.6, 3.6, (1.1, 1.0, 0.7), 1.6),
                                  (-2.0, 3.4, 5.6, 2.8, (1.0, 0.9, 0.7), 2.4), (3.0, 3.6, 5.0, 2.6, (1.0, 0.9, 0.7), 0.9)):
        c = (bx + px * u + dx * v, by + py * u + dy * v, bz + z)
        objs.append(boulder(c, s, seed * 31 + int(u * 10 + v * 7 + 50), squash=sq, rot=rot))
    # boşluk: kayaların arasında karanlık çokgen (içi çizilmez)
    gp = []
    for (u, z) in ((-1.1, 0.0), (1.2, 0.0), (1.0, 2.2), (0.3, 3.1), (-0.6, 2.6), (-1.2, 1.6)):
        gp.append((bx + px * u + dx * 1.6, by + py * u + dy * 1.6, bz + z))
    objs.append(Obj([Face(gp, np.array([0.08, 0.07, 0.07]), ink=False, two=True)], closed=False, layer=2,
                    anchor=(bx + dx * 0.2, by + dy * 0.2, bz + 1.4)))
    return objs


def scatter_rocks(center, n, rad, seed, size=(0.6, 1.6)):
    r = np.random.default_rng(seed)
    out = []
    for k in range(n):
        a = r.uniform(0, 2 * math.pi); d = rad * math.sqrt(r.uniform(0.05, 1))
        x, y = center[0] + d * math.cos(a), center[1] + d * math.sin(a)
        z = float(height(x, y))
        s = r.uniform(*size)
        out.append(boulder((x, y, z + s * 0.25), s, seed * 100 + k, squash=(1.0, 0.85, 0.6), rot=r.uniform(0, 3)))
    return out


# ---------- Osmanlı sarnıcı kalıntısı ----------
def cistern(base=None, seed=4):
    from .kuba import rubble_fn
    if base is None:
        base = CISTERN
    bx, by, bz = base
    fn = rubble_fn(np.array([0.66, 0.60, 0.52]), course=0.3, seed=seed, mortar=np.array([0.74, 0.69, 0.60]))
    w, d, t = 4.2, 3.0, 0.5
    r = np.random.default_rng(seed)
    objs = []
    segs = [(bx - w / 2, by - d / 2, bx + w / 2, by - d / 2 + t), (bx + w / 2 - t, by - d / 2, bx + w / 2, by + d / 2),
            (bx - w / 2, by + d / 2 - t, bx + w / 2, by + d / 2), (bx - w / 2, by - d / 2, bx - w / 2 + t, by + d / 2)]
    for k, (x0, y0, x1, y1) in enumerate(segs):
        n = 3
        for j in range(n):
            if k in (0, 2):
                a0, a1 = x0 + (x1 - x0) * j / n, x0 + (x1 - x0) * (j + 1) / n
                quad = (a0, y0, a1, y1)
            else:
                a0, a1 = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n
                quad = (x0, a0, x1, a1)
            hgt = r.uniform(0.4, 1.3) if (k + j) % 3 else r.uniform(0.15, 0.4)
            qx0, qy0, qx1, qy1 = quad
            from .medina import wall_box
            zc = float(height((qx0 + qx1) / 2, (qy0 + qy1) / 2))
            objs.append(Obj(wall_box(qx0, qy0, qx1, qy1, zc - 0.8, zc + hgt, fn, np.array([0.66, 0.60, 0.52])), closed=True, layer=2))
    cs = [(bx - w / 2 + t, by - d / 2 + t), (bx + w / 2 - t, by - d / 2 + t), (bx + w / 2 - t, by + d / 2 - t), (bx - w / 2 + t, by + d / 2 - t)]
    objs.append(Obj([Face([(x, y, float(height(x, y)) - 0.1) for (x, y) in cs], np.array([0.44, 0.40, 0.36]), ink=False)],
                    closed=False, layer=1, anchor=(bx, by, bz - 0.2)))
    return objs


# ---------- eteklerde bugünkü yerleşim ----------
def _win_fn(col, lit, seed):
    col = np.asarray(col)

    def fn(u, v, P):
        fl = np.floor(v / 3.2)
        cell = np.floor(u / 2.6)
        wy = ((v % 3.2) > 1.1) & ((v % 3.2) < 2.3)
        wx = ((u % 2.6) > 0.8) & ((u % 2.6) < 1.8)
        win = wy & wx & (v > 1.0)
        on = ((np.sin(cell * 12.9898 + fl * 78.233 + seed) * 43758.5453) % 1.0) < 0.55
        alb = np.repeat(col[None], len(u), 0)
        if lit > 0:
            glow = win & on
            alb = np.where(glow[:, None], np.array([1.0, 0.82, 0.50])[None], np.where(win[:, None], alb * 0.55, alb))
            return alb, (glow * lit).astype(np.float64)
        return np.where(win[:, None], alb * 0.55, alb)
    return fn


_RT = np.random.default_rng(77)
TOWN = []
for _k in range(160):
    a = math.radians(_RT.uniform(150, 300)); rr = _RT.uniform(700, 1250)
    x, y = math.sin(a) * rr, math.cos(a) * rr
    TOWN.append((x, y, _RT.uniform(12, 26), _RT.uniform(10, 22), _RT.uniform(8, 22), _RT.uniform(-20, 20)))


def town(cam, visible, lit=0.0, far=2600):
    objs = []
    for k, (x, y, w, d, h, rot) in enumerate(TOWN):
        z = float(height(x, y))
        if z > 40 or not visible(cam, (x, y, z + h / 2), far):
            continue
        if math.hypot(x - cam.pos[0], y - cam.pos[1]) < 420:
            continue
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        loc = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        base = [(x + a * c - b * s, y + a * s + b * c) for a, b in loc]
        col = np.array([0.90, 0.86, 0.80]) * (0.92 + 0.08 * ((k * 0.37) % 1))
        fn = _win_fn(col, lit, k)
        fs = []
        for i in range(4):
            p, q = base[i], base[(i + 1) % 4]
            o, u, v = frame_uv(p, q)
            o = np.array([o[0], o[1], z - 2])
            fs.append(Face([(p[0], p[1], z - 2), (q[0], q[1], z - 2), (q[0], q[1], z + h), (p[0], p[1], z + h)], col, mat=(fn, o, u, v), inkw=0.6))
        fs.append(Face([(p[0], p[1], z + h) for p in base], col * 1.05, inkw=0.6))
        objs.append(Obj(fs, closed=True, layer=1, anchor=(x, y, z + h / 2)))
    return objs


def path_steps(n=60):
    """Mağaraya çıkan patika (zemine çizgi olarak): güneybatı yamacından zirveye kıvrılarak."""
    pts = []
    for k in range(n):
        s = k / (n - 1)
        r = lerp_(520, 30, s)
        b = KAABA_BEAR + 40 * math.sin(s * 9.0) * (1 - s) + 25 * s
        dx, dy = _bdir(b)
        x, y = dx * r, dy * r
        pts.append((x, y, float(height(x, y)) + 0.6))
    return pts


def lerp_(a, b, t):
    return a + (b - a) * t
