# Kubâ modelleri: köy (hurma bahçesi, kuyu, yüksek kule-ev "ütum"), ilk mescit (622: taş temel, kare avluyu çeviren
# dört duvar, sonra ön duvarla yedi sütun üstüne gölgelik), Osmanlı dönemi (II. Mahmud'un kubbeleri, kuzeybatı minaresi,
# Mebrekü'n-nâka kubbesi) ve 1985 yapısı (altı büyük kubbe, 56 küçük kubbeli revak, dört köşede 47 m minare).
# Ölçüler TDV "Mescid-i Kubâ" maddesine göre yaklaşık; temsilî çizim. Dünya: x doğu, y kuzey; kıble güneyde.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise, house
from . import medina as MD

BASALT = np.array([0.52, 0.47, 0.42])
MORTAR = np.array([0.66, 0.58, 0.47])
LIMEW = np.array([0.90, 0.87, 0.80])
WHITE = np.array([0.95, 0.94, 0.91])
DOME_W = np.array([0.97, 0.96, 0.94])
SHADE = np.array([0.24, 0.20, 0.17])
WOOD = np.array([0.50, 0.37, 0.24])
GOLDC = np.array([0.86, 0.68, 0.30])

FIRST = (-13.0, 13.0, -13.0, 13.0)   # ilk mescit: ölçüsü bilinmiyor (TDV); temsilî ≈ 26 × 26 m
OTTO = (-20.0, 20.0, -20.0, 20.0)    # İbrâhim Rifat Paşa: dış duvar 40 × 40 m, tavan 6 m
MODERN = (-45.0, 45.0, -44.0, 44.0)  # 1985: alan eskisinin beş katı (temsilî 90 × 88 m)
THICK = 0.8


def _h(*a):
    return (math.sin(sum(v * k for v, k in zip(a, (12.9898, 78.233, 37.719, 4.581)))) * 43758.5453) % 1.0


# ---------- dokular ----------
def rubble_fn(base=BASALT, course=0.36, seed=0, mortar=MORTAR):
    """Moloz taş duvar: sıra yüksekliği sabit, taş boyu sıradan sıraya değişir; harç açık toprak renginde."""
    base = np.asarray(base); mortar = np.asarray(mortar)

    def fn(u, v, P):
        k = np.floor(v / course)
        ln = 0.5 + 0.4 * ((np.sin(k * 7.13 + seed) * 43758.5453) % 1.0)
        off = ((np.sin(k * 3.7 + seed * 1.3) * 9631.7) % 1.0) * ln
        j = np.floor((u + off) / ln)
        h = (np.sin(j * 12.9898 + k * 78.233 + seed) * 43758.5453) % 1.0
        h2 = (np.sin(j * 4.1 + k * 17.7 + seed) * 2371.3) % 1.0
        alb = base[None] * (0.74 + 0.4 * h)[:, None] * (1 + 0.1 * (h2 - 0.5))[:, None]
        fu = ((u + off) / ln) % 1.0
        fv = (v % course) / course
        joint = (fu < 0.05) | (fu > 0.95) | (fv < 0.1)
        return np.where(joint[:, None], mortar[None] * (0.9 + 0.1 * h)[:, None], alb)
    return fn


def plaster_fn(base=LIMEW, seed=0, amp=0.05):
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.6, seed)
        return base[None] * (1 - amp + 2 * amp * n)[:, None]
    return fn


def arches_fn(base=WHITE, bay=6.0, h=6.0, win=False, lit=0.0, dark=SHADE):
    """Kemerli cephe: her bölmede sivri kemer açıklığı (iç gölge); win=True ise küçük kemerli pencere (gece yanar)."""
    base = np.asarray(base); dark = np.asarray(dark)

    def fn(u, v, P):
        uu = (u % bay) / bay
        ax = np.abs(uu - 0.5) * 2
        if win:
            top = 0.42 * h + 0.2 * h * np.sqrt(np.clip(1 - (ax / 0.3) ** 2, 0, 1))
            hole = (ax < 0.3) & (v < top) & (v > 0.18 * h)
        else:
            top = 0.55 * h + 0.32 * h * np.power(np.clip(1 - (ax / 0.7) ** 2, 0, 1), 0.6)
            hole = (ax < 0.7) & (v < top)
        alb = np.repeat(base[None], len(u), 0) * (0.97 + 0.03 * np.sin(u * 0.4))[:, None]
        band = (v > h * 0.93) & (v < h * 0.97)
        alb = np.where(band[:, None], alb * 0.86, alb)
        col = np.where(hole[:, None], dark[None], alb)
        if lit > 0:
            em = (hole * lit).astype(np.float64)
            col = np.where(hole[:, None], np.array([1.0, 0.80, 0.45])[None], col)
            return col, em
        return col
    return fn


def marble_floor_fn(seed=0):
    """Avlu: beyaz mermer, gri ve gül renkli geometrik yıldız deseni."""
    def fn(u, v, P):
        cu = (u % 4.0) / 4.0 - 0.5
        cv = (v % 4.0) / 4.0 - 0.5
        r = np.maximum(np.abs(cu), np.abs(cv))
        d = np.abs(cu) + np.abs(cv)
        alb = np.repeat(np.array([0.93, 0.92, 0.89])[None], len(u), 0)
        star = (d < 0.36) & (r < 0.26)
        ring = (np.abs(d - 0.5) < 0.03) | (np.abs(r - 0.5) < 0.02)
        alb = np.where(star[:, None], np.array([0.80, 0.68, 0.64])[None], alb)
        alb = np.where(ring[:, None], np.array([0.62, 0.62, 0.64])[None], alb)
        return alb
    return fn


# ---------- köy ----------
def well(cam, x, y, r=1.0, seed=0):
    """Kuyu: taş bilezik, karanlık su ağzı, iki direk ve makara kirişi."""
    fs = [cylinder(cam, (x, y, 0), r, 0, 0.75, np.array([0.66, 0.58, 0.48]), inkw=0.6)]
    ring = [(x + r * 0.82 * math.cos(a), y + r * 0.82 * math.sin(a), 0.76) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    fs.append(Face(ring, np.array([0.10, 0.09, 0.09]), ink=False))
    for s in (-1, 1):
        fs.append(cylinder(cam, (x + s * r * 0.95, y, 0), 0.07, 0, 2.1, WOOD, inkw=0.4))
    fs.append(Face([(x - r, y - 0.05, 2.0), (x + r, y - 0.05, 2.0), (x + r, y + 0.05, 2.12), (x - r, y + 0.05, 2.12)], WOOD, two=True, inkw=0.4))
    return Obj(fs, closed=False, sort=False, anchor=(x, y, 0.8), layer=2)


_R = np.random.default_rng(66)
GROVES = [(-60, 30, 26), (55, 40, 30), (-45, -55, 24), (60, -50, 28), (0, 75, 30), (-95, -10, 30), (95, 0, 30),
          (-20, -95, 26), (35, -100, 26), (-80, 70, 30), (85, 80, 30)]
PALMS_K = []
for (gx, gy, gr) in GROVES:
    for _k in range(26):
        a = _R.uniform(0, 2 * math.pi); rr = gr * math.sqrt(_R.uniform(0, 1))
        x, y = gx + math.cos(a) * rr, gy + math.sin(a) * rr
        if abs(x) < 24 and abs(y) < 24:
            continue
        PALMS_K.append((x, y, _R.uniform(7, 12), int(_R.integers(0, 10000))))
NEAR_PALMS_K = [(-19, 8, 9.0, 1), (-21, -6, 8.0, 2), (18, 17, 10.0, 3), (22, -9, 8.5, 4), (-6, 21, 9.5, 5),
                (9, -21, 7.5, 6), (-17, -19, 10.5, 7), (21, 3, 9.0, 8), (2, 23, 8.0, 9), (-23, 18, 9.5, 10)]
HOUSES_K = []
for _k in range(60):
    a = _R.uniform(0, 2 * math.pi); rr = _R.uniform(32, 120)
    x, y = math.cos(a) * rr, math.sin(a) * rr
    HOUSES_K.append((x, y, _R.uniform(5, 9), _R.uniform(5, 8), _R.uniform(2.6, 3.6), _R.uniform(-15, 15)))
UTUM = [(-34, 22, 7, 7, 10.5, 8), (38, -26, 6.5, 6.5, 9.5, -12), (-40, -36, 6, 6, 11.0, 4), (30, 44, 7, 6, 9.0, 18)]
WELLS = [(-28, -4), (27, 12), (6, -30), (-10, 34)]


def village(cam, t, visible, palms=True, near=True, houses=True, wells=True, far=260):
    objs = []
    if palms:
        for (x, y, h, sd) in PALMS_K:
            if visible(cam, (x, y, h / 2), far):
                objs.append(MD.palm(cam, x, y, h, t, sd))
    if near:
        for (x, y, h, sd) in NEAR_PALMS_K:
            if visible(cam, (x, y, h / 2), far):
                objs.append(MD.palm(cam, x, y, h, t, sd))
    if houses:
        for (x, y, w, d, h, rot) in HOUSES_K:
            if visible(cam, (x, y, h / 2), far):
                objs.append(house(x, y, w, d, h, rot, (0.78, 0.66, 0.52), old=True))
        for (x, y, w, d, h, rot) in UTUM:
            if visible(cam, (x, y, h / 2), far):
                objs.append(house(x, y, w, d, h, rot, (0.74, 0.62, 0.48), old=True))
    if wells:
        for (x, y) in WELLS:
            if visible(cam, (x, y, 1), far):
                objs.append(well(cam, x, y))
    return objs


# ---------- ilk mescit ----------
def side_segments(rect=FIRST, thick=THICK):
    """Dört duvarın taban dikdörtgenleri (kenar 0: güney, 1: doğu, 2: kuzey, 3: batı); duvar kalınlığı dışa."""
    x0, x1, y0, y1 = rect
    return [(x0 - thick, y0 - thick, x1 + thick, y0), (x1, y0, x1 + thick, y1), (x0 - thick, y1, x1 + thick, y1 + thick),
            (x0 - thick, y0, x0, y1)]


GAPS = {2: (-1.4, 1.4), 3: (3.0, 5.4)}   # kuzeyde kapı, batıda kapı (temsilî)


def walls(heights, rect=FIRST, course=0.36, seed=0):
    """heights: dört kenarın yüksekliği (m). Sıra sıra yükselsin diye sıra yüksekliğine yuvarlanır."""
    fn = rubble_fn(seed=seed, course=course)
    objs = []
    for k, (ax, ay, bx, by) in enumerate(side_segments(rect)):
        hgt = math.floor(heights[k] / course + 1e-6) * course
        if hgt < 0.05:
            continue
        segs = [(ax, ay, bx, by)]
        if k in GAPS and hgt > 0.6:
            g0, g1 = GAPS[k]
            if k in (0, 2):
                segs = [(ax, ay, g0, by), (g1, ay, bx, by)]
            else:
                segs = [(ax, ay, bx, g0), (ax, g1, bx, by)]
        for (sx0, sy0, sx1, sy1) in segs:
            objs.append(Obj(MD.wall_box(sx0, sy0, sx1, sy1, 0, hgt, fn, BASALT), closed=True, layer=2))
    return objs


def foundation_slots(rect=FIRST, step=0.72, thick=THICK):
    """Temel taşlarının yerleri: güneybatı köşesinden başlayıp saat yönünün tersine duvar ekseninde."""
    x0, x1, y0, y1 = rect
    h = thick / 2
    corners = [(x0 - h, y0 - h), (x1 + h, y0 - h), (x1 + h, y1 + h), (x0 - h, y1 + h)]
    out = []
    for i in range(4):
        a = np.array(corners[i]); b = np.array(corners[(i + 1) % 4])
        L = float(np.hypot(*(b - a)))
        n = int(L / step)
        d = (b - a) / L
        ang = math.atan2(d[1], d[0])
        for k in range(n):
            p = a + d * (k + 0.5) * (L / n)
            out.append((float(p[0]), float(p[1]), ang))
    return out


SLOTS = foundation_slots()


def stone_tex(col, seed):
    """Taş yüzeyi: benekli doku ve birkaç koyu çukur."""
    col = np.asarray(col)

    def fn(u, v, P):
        n1 = vnoise(u, v, 0.09, seed)
        n2 = vnoise(u, v, 0.03, seed + 7)
        alb = col[None] * (0.84 + 0.22 * n1 + 0.1 * (n2 - 0.5))[:, None]
        pit = n2 > 0.86
        return np.where(pit[:, None], alb * 0.72, alb)
    return fn


def stone(x, y, z, rot, seed, w=0.66, d=0.62, h=0.36, col=BASALT, emit=0.0):
    r = np.random.default_rng(seed)
    c, s = math.cos(rot), math.sin(rot)
    loc = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    jit = r.uniform(-0.05, 0.05, (4, 2))
    base = [(x + (a + j[0]) * c - (b + j[1]) * s, y + (a + j[0]) * s + (b + j[1]) * c) for (a, b), j in zip(loc, jit)]
    hh = h * r.uniform(0.85, 1.1)
    shade = col * r.uniform(0.82, 1.12)
    fn = stone_tex(shade, seed % 997)
    fs = []
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        o = np.array([o[0], o[1], z])
        fs.append(Face([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], z + hh), (a[0], a[1], z + hh)], shade, mat=(fn, o, u, v),
                       inkw=0.6, emit=emit))
    o = np.array([base[0][0], base[0][1], z + hh])
    fs.append(Face([(p[0], p[1], z + hh) for p in base], shade * 1.04, mat=(fn, o, np.array([1.0, 0, 0]), np.array([0, 1.0, 0])),
                   inkw=0.6, emit=emit))
    return Obj(fs, closed=True, layer=2, anchor=(x, y, z + hh / 2))


def trench(rect=FIRST, thick=THICK, col=(0.46, 0.38, 0.30), alpha=0.32):
    """Temel hendeği: kumda hafif koyu şerit (zemine çizilmiş, yarı saydam)."""
    fs = []
    for (ax, ay, bx, by) in side_segments(rect, thick):
        fs.append(Face([(ax - 0.1, ay - 0.1, 0.015), (bx + 0.1, ay - 0.1, 0.015), (bx + 0.1, by + 0.1, 0.015), (ax - 0.1, by + 0.1, 0.015)],
                       np.asarray(col), ink=False, alpha=alpha))
    return Obj(fs, closed=False, layer=1, sort=False)


def pegs(cam, rect=FIRST, thick=THICK):
    """Köşe kazıkları ve aralarına gerili ip (temsilî ölçü ipi)."""
    x0, x1, y0, y1 = rect
    h = thick / 2
    cs = [(x0 - h - 1.3, y0 - h - 1.3), (x1 + h + 1.3, y0 - h - 1.3), (x1 + h + 1.3, y1 + h + 1.3), (x0 - h - 1.3, y1 + h + 1.3)]
    objs = []
    for (x, y) in cs:
        objs.append(Obj([cylinder(cam, (x, y, 0), 0.05, 0, 0.55, WOOD, inkw=0.4)], closed=False, layer=2, anchor=(x, y, 0.3)))
    for i in range(4):
        a, b = cs[i], cs[(i + 1) % 4]
        nx, ny = -(b[1] - a[1]), b[0] - a[0]
        L = math.hypot(nx, ny); nx, ny = nx / L * 0.012, ny / L * 0.012
        objs.append(Obj([Face([(a[0] - nx, a[1] - ny, 0.43), (b[0] - nx, b[1] - ny, 0.43), (b[0] + nx, b[1] + ny, 0.445), (a[0] + nx, a[1] + ny, 0.445)],
                              np.array([0.56, 0.45, 0.32]), two=True, ink=False)], closed=False, layer=2,
                        anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.44)))
    return objs


def canopy(cam, cols=1.0, roof=1.0, rect=FIRST, n=7, depth=4.6, ch=3.0):
    """Ön (güney) duvarla ona paralel yedi hurma kütüğü sütun ve üstünde hurma dalı örtü."""
    x0, x1, y0, y1 = rect
    yc = y0 + depth
    xs = np.linspace(x0 + 2.0, x1 - 2.0, n)
    objs = []
    for k, xx in enumerate(xs):
        sk = max(0.0, min(1.0, cols * n - k))
        sk = sk * sk * (3 - 2 * sk)
        if sk <= 0:
            continue
        objs.append(Obj([cylinder(cam, (xx, yc, 0), 0.22, 0, ch * sk, MD.PALM_TRUNK * (0.9 + 0.08 * (k % 3)), inkw=0.5)],
                        closed=False, layer=2, anchor=(xx, yc, 1.5)))
    if roof > 0.01:
        xe = x0 + (x1 - x0) * roof
        o = np.array([x0, y0, ch]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
        objs.append(Obj([Face([(x0 - 0.2, y0 - 0.3, ch), (xe, y0 - 0.3, ch), (xe, yc + 0.6, ch), (x0 - 0.2, yc + 0.6, ch)],
                              np.array([0.62, 0.55, 0.36]), mat=(MD.frond_roof_fn(3), o, u, v), two=True, inkw=0.7)],
                        closed=False, layer=3, anchor=((x0 + xe) / 2, (y0 + yc) / 2, ch)))
    return objs


# ---------- Osmanlı dönemi (1829 sonrası) ----------
def otto_dome_centers(rect=OTTO):
    x0, x1, y0, y1 = rect
    bay = (x1 - x0) / 6
    out = []
    for row in (y0 + 3.5, y0 + 10.5):                       # kıble tarafında iki sıra
        for k in range(6):
            out.append((x0 + bay * (k + 0.5), row, 2.6))
    for k in range(6):                                      # kuzey revakı
        out.append((x0 + bay * (k + 0.5), y1 - 3.0, 2.3))
    for yy in (y0 + 17.0, y0 + 23.5, y0 + 30.0):            # doğu ve batı revakları
        out.append((x0 + 3.0, yy, 2.3)); out.append((x1 - 3.0, yy, 2.3))
    return out


OTTO_DOMES = otto_dome_centers()


def ottoman(cam, roof=1.0, domes=1.0, minaret=1.0, rect=OTTO, h=6.4):
    """roof: düz ahşap tavan (Kanûnî); domes: 0..1 kubbelerin sırayla belirmesi (II. Mahmud); minaret: 0..1 yükselme."""
    x0, x1, y0, y1 = rect
    fn = plaster_fn(LIMEW, 3)
    objs = []
    t = 1.1
    sides = [(x0 - t, y0 - t, x1 + t, y0), (x1, y0, x1 + t, y1), (x0 - t, y1, x1 + t, y1 + t), (x0 - t, y0, x0, y1)]
    for (ax, ay, bx, by) in sides:
        objs.append(Obj(MD.wall_box(ax, ay, bx, by, 0, h, fn, LIMEW), closed=True, layer=2))
    # payandalar (dış duvarı destekleyen eğik ayaklar)
    for k in range(5):
        xx = x0 + (x1 - x0) * (k + 0.5) / 5
        for (yy, sgn) in ((y0 - t, -1), (y1 + t, 1)):
            base = [(xx - 0.7, yy), (xx + 0.7, yy), (xx + 0.7, yy + sgn * 2.0), (xx - 0.7, yy + sgn * 2.0)]
            if sgn < 0:
                base = base[::-1]
            objs.append(Obj(prism(base, 0, h * 0.62, LIMEW * 0.95, inkw=0.6), closed=True, layer=2))
    # avluya bakan kemerli revak cepheleri
    hall_y = y0 + 14.0
    arch = arches_fn(LIMEW, bay=(x1 - x0) / 6, h=h)
    o, u, v = frame_uv((x0, hall_y), (x1, hall_y))
    objs.append(Obj([Face([(x0, hall_y, 0), (x1, hall_y, 0), (x1, hall_y, h), (x0, hall_y, h)], LIMEW, mat=(arch, o, u, v), two=True, inkw=0.7)],
                    closed=False, layer=2))
    ny = y1 - 6.0
    o, u, v = frame_uv((x1, ny), (x0, ny))
    objs.append(Obj([Face([(x1, ny, 0), (x0, ny, 0), (x0, ny, h), (x1, ny, h)], LIMEW, mat=(arch, o, u, v), two=True, inkw=0.7)],
                    closed=False, layer=2))
    for (xx, a, b) in ((x0 + 6.0, (x0 + 6.0, ny), (x0 + 6.0, hall_y)), (x1 - 6.0, (x1 - 6.0, hall_y), (x1 - 6.0, ny))):
        o, u, v = frame_uv(a, b)
        arch2 = arches_fn(LIMEW, bay=(ny - hall_y) / 3, h=h)
        objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], LIMEW, mat=(arch2, o, u, v), two=True, inkw=0.7)],
                        closed=False, layer=2))
    # düz tavan
    if roof > 0.01:
        rc = np.array([0.80, 0.76, 0.68])
        for (ax, ay, bx, by) in ((x0, y0, x1, hall_y), (x0, ny, x1, y1), (x0, hall_y, x0 + 6.0, ny), (x1 - 6.0, hall_y, x1, ny)):
            objs.append(Obj([Face([(ax, ay, h), (bx, ay, h), (bx, by, h), (ax, by, h)], rc, alpha=min(1.0, roof), inkw=0.6)],
                            closed=False, layer=3, anchor=((ax + bx) / 2, (ay + by) / 2, h)))
    # kubbeler
    n = len(OTTO_DOMES)
    for k, (cx, cy, R) in enumerate(OTTO_DOMES):
        sk = max(0.0, min(1.0, domes * n * 1.0 - k * 0.92))
        if sk <= 0:
            continue
        sk = sk * sk * (3 - 2 * sk)
        objs.append(Obj([cylinder(cam, (cx, cy, 0), R * 1.02, h, h + 0.5 * sk, LIMEW * 0.98, inkw=0.5),
                         dome(cam, (cx, cy, h + 0.5 * sk), R, DOME_W * 0.97, hr=0.55 * sk + 0.05, point=0.0)],
                        closed=False, sort=False, layer=4, anchor=(cx, cy, h + 1.0)))
    # Mebrekü'n-nâka üstünde dört direkli küçük kubbe (II. Mustafa, 1699)
    mx, my = 0.0, y0 + 22.0
    fs = []
    for (dx, dy) in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)):
        fs.append(cylinder(cam, (mx + dx, my + dy, 0), 0.16, 0, 3.4, LIMEW, inkw=0.5))
    fs += prism([(mx - 1.9, my - 1.9), (mx + 1.9, my - 1.9), (mx + 1.9, my + 1.9), (mx - 1.9, my + 1.9)], 3.4, 3.9, LIMEW * 0.96, inkw=0.6)
    fs.append(dome(cam, (mx, my, 3.9), 1.6, DOME_W * 0.96, hr=0.85, point=0.15))
    objs.append(Obj(fs, closed=False, sort=False, layer=2, anchor=(mx, my, 2.0)))
    # kuzeybatı minaresi
    if minaret > 0.01:
        Hm = 26.0 * minaret
        objs.append(MD.minaret_med(cam, x0 - 0.6, y1 + 0.6, max(2.0, Hm), col=LIMEW * 0.97, top_col=np.array([0.62, 0.62, 0.62]), base=2.4,
                                   crescent=minaret > 0.98))
    return objs


# ---------- 1985 yapısı ----------
BIG = [(-15.0, -34.0, 13.4), (0.0, -34.0, 14.4), (15.0, -34.0, 13.4), (-15.0, -21.0, 12.6), (0.0, -21.0, 13.4), (15.0, -21.0, 12.6)]
SMALL_HALL = [(sx * xx, yy) for sx in (-1, 1) for xx in (29.5, 37.5) for yy in (-36.0, -20.0)]
COURT_DOMES = ([(sx * xx, -8.5 + 7.0 * k) for sx in (-1, 1) for xx in (33.75, 41.25) for k in range(8)] +
               [(-26.25 + 7.5 * k, 25.7 + 7.33 * r) for r in range(3) for k in range(8)])
MIN_K = [(-45.0, -44.0), (45.0, -44.0), (45.0, 44.0), (-45.0, 44.0)]


def modern(cam, grow=1.0, minarets=1.0, domes=1.0, lit=0.0, rect=MODERN):
    """grow: 0..1 duvarların yükselmesi; domes: kubbelerin belirmesi; minarets: dört minarenin yükselmesi; lit: gece ışıkları."""
    x0, x1, y0, y1 = rect
    hall_h = 11.5 * grow
    por_h = 8.2 * grow
    objs = []
    if grow > 0.02:
        win = arches_fn(WHITE, bay=7.5, h=11.5, win=True, lit=lit)
        winp = arches_fn(WHITE, bay=7.0, h=8.2, win=True, lit=lit)
        # kıble salonu (güney): dış duvarlar
        hall = [(x0, y0), (x1, y0), (x1, -12.0), (x0, -12.0)]
        for i in range(4):
            a, b = hall[i], hall[(i + 1) % 4]
            o, u, v = frame_uv(a, b)
            if i == 2:      # avluya bakan cephe: büyük kemerli açıklıklar
                fn = arches_fn(WHITE, bay=15.0, h=11.5, lit=lit * 0.6)
            else:
                fn = win
            objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], hall_h), (a[0], a[1], hall_h)], WHITE, mat=(fn, o, u, v),
                                  inkw=0.7, two=(i == 2))], closed=False, layer=2, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, hall_h / 2)))
        objs.append(Obj([Face([(x0, y0, hall_h), (x1, y0, hall_h), (x1, -12.0, hall_h), (x0, -12.0, hall_h)], WHITE * 0.98, inkw=0.6)],
                        closed=False, layer=3, anchor=(0, (y0 - 12) / 2, hall_h)))
        # revaklar: doğu, batı (iki sıra), kuzey (üç sıra)
        for (ax, ay, bx, by, inner) in ((x0, -12.0, -30.0, y1, 1), (30.0, -12.0, x1, y1, 3), (-30.0, 22.0, 30.0, y1, 0)):
            quad = [(ax, ay), (bx, ay), (bx, by), (ax, by)]
            for i in range(4):
                a, b = quad[i], quad[(i + 1) % 4]
                if (inner == 0 and i == 0) or (inner == 1 and i == 1) or (inner == 3 and i == 3):
                    o, u, v = frame_uv(a, b)
                    fn = arches_fn(WHITE, bay=7.0 if inner else 7.5, h=8.2, lit=lit * 0.5)
                elif (inner == 0 and i in (1, 3)) or (inner in (1, 3) and i == 0):
                    continue
                else:
                    o, u, v = frame_uv(a, b)
                    fn = winp
                objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], por_h), (a[0], a[1], por_h)], WHITE, mat=(fn, o, u, v),
                                      inkw=0.7, two=True)], closed=False, layer=2, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, por_h / 2)))
            objs.append(Obj([Face([(ax, ay, por_h), (bx, ay, por_h), (bx, by, por_h), (ax, by, por_h)], WHITE * 0.97, inkw=0.6)],
                            closed=False, layer=3, anchor=((ax + bx) / 2, (ay + by) / 2, por_h)))
        # kuzey taçkapısı
        th = 14.5 * grow
        gate = arches_fn(WHITE, bay=14.0, h=14.5, lit=lit * 0.7)
        gf = prism([(-7.0, y1 - 0.5), (7.0, y1 - 0.5), (7.0, y1 + 1.6), (-7.0, y1 + 1.6)], 0, th, WHITE, inkw=0.7)
        o, u, v = frame_uv((7.0, y1 + 1.6), (-7.0, y1 + 1.6))
        gf[2].mat = (gate, o, u, v)
        objs.append(Obj(gf, closed=True, layer=3))
    # kubbeler
    if domes > 0.01 and grow > 0.95:
        allc = [(x, y, 6.0, zb) for (x, y, zb) in BIG] + [(x, y, 3.3, 13.2) for (x, y) in SMALL_HALL] + [(x, y, 3.0, 9.0) for (x, y) in COURT_DOMES]
        n = len(allc)
        for k, (cx, cy, R, zb) in enumerate(allc):
            sk = max(0.0, min(1.0, domes * n * 0.55 - k * 0.5))
            if sk <= 0:
                continue
            sk = sk * sk * (3 - 2 * sk)
            base_z = hall_h if R > 3.2 or cy < -12 else por_h
            fs = [cylinder(cam, (cx, cy, 0), R * 1.04, base_z, base_z + (zb - base_z) * sk, WHITE * 0.97, inkw=0.6)]
            fs.append(dome(cam, (cx, cy, base_z + (zb - base_z) * sk), R, DOME_W, hr=0.92 * sk + 0.05, point=0.05, emit=0.0))
            objs.append(Obj(fs, closed=False, sort=False, layer=4, anchor=(cx, cy, zb)))
    # minareler
    if minarets > 0.01:
        for (mx, my) in MIN_K:
            Hm = max(2.0, 47.0 * minarets)
            objs.append(MD.minaret_med(cam, mx, my, Hm, col=WHITE * 0.98, top_col=np.array([0.80, 0.80, 0.80]), base=3.2,
                                       crescent=minarets > 0.98))
    return objs


_RC = np.random.default_rng(67)
CITY_M = []
for _k in range(90):
    a = _RC.uniform(0, 2 * math.pi); rr = _RC.uniform(95, 230)
    x, y = math.cos(a) * rr, math.sin(a) * rr
    CITY_M.append((x, y, _RC.uniform(14, 30), _RC.uniform(12, 26), _RC.uniform(9, 24), _RC.uniform(-8, 8)))


def city_modern(cam, visible, far=420):
    """Bugünkü Kubâ çevresi: açık renkli çok katlı bloklar (temsilî)."""
    objs = []
    for (x, y, w, d, h, rot) in CITY_M:
        if visible(cam, (x, y, h / 2), far):
            objs.append(house(x, y, w, d, h, rot, (0.90, 0.87, 0.82)))
    return objs


def court_floor(rect=(-30.0, 30.0, -12.0, 22.0)):
    x0, x1, y0, y1 = rect
    o = np.array([x0, y0, 0.03]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
    return Obj([Face([(x0, y0, 0.03), (x1, y0, 0.03), (x1, y1, 0.03), (x0, y1, 0.03)], np.array([0.92, 0.91, 0.88]),
                     mat=(marble_floor_fn(), o, u, v), ink=False)], closed=False, layer=1, sort=False)


def plaza(rect=(-70.0, 70.0, -70.0, 75.0)):
    x0, x1, y0, y1 = rect
    o = np.array([x0, y0, 0.01]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])

    def fn(uu, vv, P):
        g = ((np.floor(uu / 3.0) + np.floor(vv / 3.0)) % 2)
        return np.repeat(np.array([0.86, 0.84, 0.80])[None], len(uu), 0) * (0.97 + 0.03 * g)[:, None]
    return Obj([Face([(x0, y0, 0.01), (x1, y0, 0.01), (x1, y1, 0.01), (x0, y1, 0.01)], np.array([0.86, 0.84, 0.80]),
                     mat=(fn, o, u, v), ink=False)], closed=False, layer=0, sort=False)
