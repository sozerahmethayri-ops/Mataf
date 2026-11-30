# Eyüp Sultan modelleri: III. Selim'in camisi (1798-1800: 16 m kubbe, köşelerde dört küçük kubbe, beş kubbeli son cemaat
# yeri, dörder bölümlü revaklı avlu, iki çınar, avlu dışındaki türbe ve çini duvarı), Fâtih'in ilk camisi (1458: orta kubbe,
# mihrap yanında alçak yarım kubbe, avluda türbe), iki minare (eskiden kalan), Haliç kıyısı; surlar (kule ve hendek),
# sade kabir, rivayetteki dört sütunlu kubbe ve kandil, otağ çadırları, yelkenli gemiler, Medine'de kerpiç ev.
# Ölçüler TDV "Eyüp Sultan Külliyesi" maddesine göre yaklaşık; temsilî çizim. Dünya: x doğu, y kuzey; kıble güneyde.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise, minaret, house
from . import medina as MD

STONE_W = np.array([0.90, 0.87, 0.80])
LEAD = np.array([0.58, 0.60, 0.65])
SHADE = np.array([0.22, 0.19, 0.17])
WALL_B = np.array([0.80, 0.73, 0.62])     # sur taşı
BRICK = np.array([0.62, 0.36, 0.28])
WATER = np.array([0.36, 0.50, 0.56])
LEAF = [np.array(c) for c in ((0.30, 0.44, 0.24), (0.36, 0.50, 0.26), (0.26, 0.40, 0.22), (0.40, 0.52, 0.30))]
SHORE_X = 72.0     # Haliç kıyısı: x > SHORE_X + 0.3 y su


def win_fn(base=STONE_W, bay=4.2, rows=((2.0, 4.6), (7.0, 9.4)), lit=0.0, w=0.36):
    """Kesme taş cephe: iki sıra kemerli pencere, ince silmeler."""
    base = np.asarray(base)

    def fn(u, v, P):
        uu = (u % bay) / bay
        ax = np.abs(uu - 0.5) * 2
        hole = np.zeros(len(u), bool)
        for (z0, z1) in rows:
            top = z1 - (z1 - z0) * 0.18 * (1 - np.sqrt(np.clip(1 - (ax / w) ** 2, 0, 1)))
            hole |= (ax < w) & (v > z0) & (v < top)
        n = vnoise(u, v, 0.8, 3)
        alb = base[None] * (0.95 + 0.06 * n)[:, None]
        if rows:
            band = (np.abs(v - rows[0][0] + 0.35) < 0.12) | (np.abs(v - rows[-1][1] - 0.8) < 0.12)
            alb = np.where(band[:, None], alb * 0.88, alb)
        col = np.where(hole[:, None], SHADE[None] if lit <= 0 else np.array([1.0, 0.82, 0.48])[None], alb)
        if lit > 0:
            return col, (hole * lit).astype(np.float64)
        return col
    return fn


def arcade_fn(base=STONE_W, bay=6.8, h=8.0, lit=0.0):
    base = np.asarray(base)

    def fn(u, v, P):
        uu = (u % bay) / bay
        ax = np.abs(uu - 0.5) * 2
        top = 0.58 * h + 0.24 * h * np.power(np.clip(1 - (ax / 0.72) ** 2, 0, 1), 0.55)
        hole = (ax < 0.72) & (v < top)
        alb = np.repeat(base[None], len(u), 0) * (0.96 + 0.04 * vnoise(u, v, 1.0, 5))[:, None]
        col = np.where(hole[:, None], SHADE[None] if lit <= 0 else np.array([0.95, 0.76, 0.46])[None], alb)
        if lit > 0:
            return col, (hole * lit * 0.6).astype(np.float64)
        return col
    return fn


def tile_fn(seed=0):
    """Çini duvar: mavi-beyaz ve firuze karolar, soyut çiçek deseni (yazı yok)."""
    def fn(u, v, P):
        cu = (u % 0.6) / 0.6 - 0.5
        cv = (v % 0.6) / 0.6 - 0.5
        r = np.hypot(cu, cv)
        cell = (np.floor(u / 0.6) + np.floor(v / 0.6) * 7 + seed) % 5
        alb = np.repeat(np.array([0.93, 0.93, 0.90])[None], len(u), 0)
        petal = (np.abs(np.sin(np.arctan2(cv, cu) * 4)) * 0.18 + 0.12) > r
        blue = np.where((cell % 2 == 0)[:, None], np.array([0.20, 0.34, 0.66])[None], np.array([0.20, 0.56, 0.60])[None])
        alb = np.where(petal[:, None], blue, alb)
        edge = (np.abs(cu) > 0.47) | (np.abs(cv) > 0.47)
        return np.where(edge[:, None], np.array([0.62, 0.66, 0.72])[None], alb)
    return fn


def _box_walls(x0, y0, x1, y1, z0, z1, fns, col, two=False):
    """Dört cephe ayrı dokuyla (fns: güney, doğu, kuzey, batı) + üst."""
    base = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    fs = []
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        o = np.array([o[0], o[1], z0])
        fn = fns[i] if isinstance(fns, (list, tuple)) else fns
        fs.append(Face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col,
                       mat=(fn, o, u, v) if fn is not None else None, inkw=0.7, two=two))
    fs.append(Face([(p[0], p[1], z1) for p in base], col * 1.03, inkw=0.6))
    return fs


def _dome_obj(cam, c, R, zb, col=LEAD, drum=0.0, hr=0.78, alem=True, grow=1.0, layer=4):
    if grow <= 0.01:
        return None
    zb2 = zb + drum * grow
    fs = []
    if drum > 0:
        fs.append(cylinder(cam, (c[0], c[1], 0), R * 1.04, zb, zb2, STONE_W * 0.97, inkw=0.6))
    fs.append(dome(cam, (c[0], c[1], zb2), R, col, hr=hr * grow + 0.02, point=0.06))
    if alem and grow > 0.95:
        fs.append(cylinder(cam, (c[0], c[1], 0), 0.08 * R / 4, zb2 + R * hr, zb2 + R * hr + R * 0.35, np.array([0.80, 0.64, 0.28]), inkw=0.4))
    return Obj(fs, closed=False, sort=False, layer=layer, anchor=(c[0], c[1], zb2 + R * 0.5))


# ---------- 1800 camisi ----------
HALL = (-17.0, 17.0, -17.0, 17.0)
COURT = (-22.0, 22.0, 24.0, 58.0)
MINS = [(-19.6, 19.4), (19.6, 19.4)]
TURBE = (31.0, 41.0)


def mosque_1800(cam, grow=1.0, lit=0.0, minarets=True, domes=1.0):
    x0, x1, y0, y1 = HALL
    objs = []
    hh = 15.0 * grow
    if grow > 0.02:
        wf = win_fn(lit=lit)
        objs.append(Obj(_box_walls(x0, y0, x1, y1, 0, hh, wf, STONE_W), closed=True, layer=2))
        # mihrap çıkıntısı
        objs.append(Obj(_box_walls(-4.5, y0 - 3.2, 4.5, y0, 0, 10.0 * grow, None, STONE_W * 0.98), closed=True, layer=2))
        # son cemaat yeri (beş kubbe)
        pf = arcade_fn(bay=(x1 - x0) / 5, h=9.0, lit=lit)
        objs.append(Obj(_box_walls(x0, y1, x1, y1 + 7.0, 0, 9.0 * grow, [None, None, pf, None], STONE_W), closed=True, layer=2))
        # avlu duvarı ve revaklar
        cx0, cx1, cy0, cy1 = COURT
        for (ax, ay, bx, by) in ((cx0 - 0.8, cy0, cx0, cy1), (cx1, cy0, cx1 + 0.8, cy1), (cx0 - 0.8, cy1, cx1 + 0.8, cy1 + 0.8)):
            objs.append(Obj(MD.wall_box(ax, ay, bx, by, 0, 4.6 * grow, MD.brick_fn(STONE_W * 0.96, 0.4, 0.9), STONE_W), closed=True, layer=2))
        for (ax, bx, face) in ((cx0, cx0 + 6.5, 1), (cx1 - 6.5, cx1, 3)):
            rf = arcade_fn(bay=(46.0 - 30.0) / 4 * 1.0, h=7.0, lit=lit)
            fns = [None, None, None, None]
            fns[face] = rf
            objs.append(Obj(_box_walls(ax, 30.0, bx, 52.0, 0, 7.0 * grow, fns, STONE_W), closed=True, layer=2))
        # avlu ortasındaki sofa
        objs.append(Obj(prism([(-5.1, 37.4), (5.1, 37.4), (5.1, 44.6), (-5.1, 44.6)], 0, 0.6 * grow, STONE_W * 0.94, inkw=0.6), closed=True, layer=1))
    if grow > 0.95 and domes > 0.01:
        items = [((0.0, 0.0), 8.0, 18.0, 2.6, 0.80)]
        items += [((sx * 12.0, sy * 12.0), 3.4, 15.0, 0.8, 0.85) for sx in (-1, 1) for sy in (-1, 1)]
        items += [((0.0, -10.5), 5.2, 15.0, 0.0, 0.70), ((0.0, 10.5), 5.2, 15.0, 0.0, 0.70), ((-10.5, 0.0), 5.2, 15.0, 0.0, 0.70),
                  ((10.5, 0.0), 5.2, 15.0, 0.0, 0.70)]
        items += [((x0 + (x1 - x0) * (k + 0.5) / 5, y1 + 3.5), 2.8, 9.0, 0.3, 0.85) for k in range(5)]
        items += [((sx * 19.2, 31.0 + 5.5 * k), 2.6, 7.0, 0.2, 0.85) for sx in (-1, 1) for k in range(4)]
        n = len(items)
        for k, (c, R, zb, drum, hr) in enumerate(items):
            g = max(0.0, min(1.0, domes * n * 0.6 - k * 0.55))
            o = _dome_obj(cam, c, R, zb, drum=drum, hr=hr, grow=g * g * (3 - 2 * g), alem=(R > 5))
            if o is not None:
                objs.append(o)
    if minarets:
        for (mx, my) in MINS:
            objs.append(minaret(cam, mx, my, Hm=48.0, col=STONE_W * 0.98, base_h=11.0))
    return objs


def turbe(cam, lit=0.0, tiles=True):
    """Avlu dışındaki türbe: kare gövde, kurşun kubbe; avluya bakan çini duvar ve hâcet penceresi (soyut)."""
    tx, ty = TURBE
    objs = []
    wf = win_fn(bay=3.0, rows=((2.2, 4.4),), lit=lit, w=0.3)
    objs.append(Obj(_box_walls(tx - 4.5, ty - 4.5, tx + 4.5, ty + 4.5, 0, 8.0, wf, STONE_W), closed=True, layer=2))
    o = _dome_obj(cam, (tx, ty), 4.0, 8.0, drum=1.2, hr=0.85)
    objs.append(o)
    if tiles:
        o_, u, v = frame_uv((tx - 6.2, ty + 6.0), (tx - 6.2, ty - 6.0))
        objs.append(Obj([Face([(tx - 6.2, ty + 6.0, 0), (tx - 6.2, ty - 6.0, 0), (tx - 6.2, ty - 6.0, 5.0), (tx - 6.2, ty + 6.0, 5.0)],
                              np.array([0.9, 0.9, 0.9]), mat=(tile_fn(), o_, u, v), two=True, inkw=0.7)], closed=False, layer=2))
    return objs


def mosque_1458(cam, alpha=1.0, sink=0.0):
    """İlk cami (temsilî): orta kubbe, kıble tarafında alçak yarım kubbe; avluda revaklı medrese hücreleri ve türbe."""
    if alpha <= 0.01:
        return []
    x0, x1, y0, y1 = -15.0, 15.0, -15.0, 12.0
    objs = []
    hh = 13.0 * (1 - sink)
    if hh > 0.3:
        wf = win_fn(STONE_W * 0.96, bay=5.0, rows=((2.0, 4.4), (7.2, 9.0)))
        fs = _box_walls(x0, y0, x1, y1, 0, hh, wf, STONE_W * 0.96)
        for f in fs:
            f.alpha = alpha
        objs.append(Obj(fs, closed=True, layer=2))
        pf = arcade_fn(STONE_W * 0.96, bay=(x1 - x0) / 5, h=8.0)
        fs = _box_walls(x0, y1, x1, y1 + 6.5, 0, 8.0 * (1 - sink), [None, None, pf, None], STONE_W * 0.96)
        for f in fs:
            f.alpha = alpha
        objs.append(Obj(fs, closed=True, layer=2))
        if sink < 0.05:
            for (c, R, zb, drum, hr) in [((0.0, -1.0), 9.0, 13.0, 1.8, 0.75), ((0.0, -12.0), 5.0, 9.0, 0.0, 0.6)] + \
                                        [((x0 + (x1 - x0) * (k + 0.5) / 5, y1 + 3.2), 2.6, 8.0, 0.2, 0.85) for k in range(5)]:
                o = _dome_obj(cam, c, R, zb, drum=drum, hr=hr)
                for f in o.faces:
                    f.alpha = alpha
                objs.append(o)
        # avlu: iki yanda medrese hücreleri (kubbeli), avluda türbe
        for sx in (-1, 1):
            xa, xb = (x0 - 6, x0) if sx < 0 else (x1, x1 + 6)
            fs = _box_walls(xa, 22.0, xb, 56.0, 0, 5.0 * (1 - sink), MD.brick_fn(STONE_W * 0.94, 0.4, 0.9), STONE_W * 0.94)
            for f in fs:
                f.alpha = alpha
            objs.append(Obj(fs, closed=True, layer=2))
            if sink < 0.05:
                for k in range(8):
                    o = _dome_obj(cam, ((xa + xb) / 2, 24.0 + 4.0 * k), 1.9, 5.0, hr=0.85, alem=False)
                    objs.append(o)
    return objs


def turbe_old(cam, at=(0.0, 44.0), alpha=1.0):
    tx, ty = at
    fs = _box_walls(tx - 4.0, ty - 4.0, tx + 4.0, ty + 4.0, 0, 7.0, win_fn(bay=2.7, rows=((2.0, 4.0),), w=0.3), STONE_W)
    for f in fs:
        f.alpha = alpha
    return [Obj(fs, closed=True, layer=2), _dome_obj(cam, (tx, ty), 3.6, 7.0, drum=0.8, hr=0.85)]


# ---------- çınar, selvi, Haliç ----------
def _blob(c, R, col, seed, squash=(1.0, 1.0, 0.8)):
    from .hira import boulder
    return boulder(c, R, seed, col=col, squash=squash, rot=seed * 0.7)


def plane_tree(cam, x, y, h=22.0, seed=0):
    """Çınar: kalın gövde, geniş yaprak kümeleri."""
    r = np.random.default_rng(seed)
    objs = [Obj([cylinder(cam, (x, y, 0), 0.9, 0, h * 0.5, np.array([0.56, 0.50, 0.44]), inkw=0.6)], closed=False, layer=2, anchor=(x, y, h * 0.25))]
    for k in range(6):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(1.5, 5.0)
        c = (x + d * math.cos(a), y + d * math.sin(a), h * r.uniform(0.62, 0.9))
        objs.append(_blob(c, r.uniform(3.8, 5.4), LEAF[k % 4] * r.uniform(0.9, 1.1), seed * 10 + k))
    return objs


def water_face(x_far=900.0, y0=-700.0, y1=700.0, col=WATER, tint=None):
    pts = [(SHORE_X + 0.3 * y0, y0, 0.02), (x_far, y0, 0.02), (x_far, y1, 0.02), (SHORE_X + 0.3 * y1, y1, 0.02)]
    o = np.array([0.0, 0.0, 0.02]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
    c = np.asarray(col if tint is None else tint)

    def fn(uu, vv, P):
        w = 0.5 + 0.5 * np.sin(vv * 0.9 + np.sin(uu * 0.05) * 3.0) * np.sin(uu * 0.15)
        n = vnoise(uu, vv, 6.0, 2)
        return c[None] * (0.9 + 0.12 * w + 0.06 * n)[:, None]
    return Obj([Face(pts, c, mat=(fn, o, u, v), ink=False)], closed=False, layer=0, sort=False)


_RE = np.random.default_rng(88)
EYUP_HOUSES = []
for _k in range(110):
    x = _RE.uniform(-260, 60); y = _RE.uniform(-200, 320)
    if x > SHORE_X + 0.3 * y - 12 or (-40 < x < 50 and -30 < y < 70):
        continue
    EYUP_HOUSES.append((x, y, _RE.uniform(8, 14), _RE.uniform(7, 12), _RE.uniform(6, 12), _RE.uniform(-12, 12)))
CYPRESS_HILL = [(_RE.uniform(-240, -80), _RE.uniform(120, 320), _RE.uniform(9, 16)) for _ in range(90)]


def town(cam, visible, far=600):
    from .aqsa import cypress
    objs = []
    for k, (x, y, w, d, h, rot) in enumerate(EYUP_HOUSES):
        if visible(cam, (x, y, h / 2), far):
            col = (0.86, 0.80, 0.70) if k % 3 else (0.80, 0.62, 0.50)
            objs.append(house(x, y, w, d, h, rot, col, old=True))
    for (x, y, h) in CYPRESS_HILL:
        if visible(cam, (x, y, h / 2), far):
            objs.append(cypress(cam, x, y, h))
    return objs


# ---------- surlar, kabir, gemiler, çadırlar ----------
def wall_fn(h, col=WALL_B):
    col = np.asarray(col)

    def fn(u, v, P):
        brick = (v % 3.0) < 0.55
        n = vnoise(u, v, 0.9, 7)
        alb = col[None] * (0.88 + 0.14 * n)[:, None]
        alb = np.where(brick[:, None], BRICK[None] * (0.9 + 0.1 * n)[:, None], alb)
        cren = (v > h - 1.1) & (((u % 2.4) / 2.4) > 0.5)
        return np.where(cren[:, None], alb * 0.75, alb)
    return fn


def land_walls(y0=-420.0, y1=40.0, x=0.0, h=12.0, tower_h=19.0, step=55.0):
    """Kara surları (temsilî): iç sur ve kuleler, önde alçak dış sur ve hendek."""
    objs = []
    o, u, v = frame_uv((x, y0), (x, y1))
    objs.append(Obj([Face([(x, y0, 0), (x, y1, 0), (x, y1, h), (x, y0, h)], WALL_B, mat=(wall_fn(h), o, u, v), two=True, inkw=0.7),
                     Face([(x, y0, h), (x, y1, h), (x - 4.5, y1, h), (x - 4.5, y0, h)], WALL_B * 0.95, inkw=0.5)],
                    closed=False, layer=2, anchor=(x, (y0 + y1) / 2, h / 2)))
    yy = y0 + step / 2
    while yy < y1:
        objs.append(Obj(_box_walls(x - 6.0, yy - 5.0, x + 4.0, yy + 5.0, 0, tower_h, wall_fn(tower_h), WALL_B), closed=True, layer=2))
        yy += step
    xo = x - 18.0
    o, u, v = frame_uv((xo, y0), (xo, y1))
    objs.append(Obj([Face([(xo, y0, 0), (xo, y1, 0), (xo, y1, 7.0), (xo, y0, 7.0)], WALL_B * 0.96, mat=(wall_fn(7.0), o, u, v), two=True, inkw=0.6)],
                    closed=False, layer=2, anchor=(xo, (y0 + y1) / 2, 3.5)))
    objs.append(Obj([Face([(x - 36, y0, 0.03), (x - 26, y0, 0.03), (x - 26, y1, 0.03), (x - 36, y1, 0.03)], np.array([0.30, 0.40, 0.42]), ink=False)],
                    closed=False, layer=1, sort=False))
    return objs


GRAVE = (-70.0, -60.0)


def grave(cam, at=GRAVE):
    """Sade kabir: alçak, yuvarlak toprak yığını (yumuşak tümsek); baş ve ayak taşı."""
    gx, gy = at
    fs = [dome(cam, (gx, gy, 0.0), 1.45, np.array([0.56, 0.46, 0.36]), hr=0.26, point=0.0, ink=True)]
    fs += prism([(gx - 1.62, gy - 0.14), (gx - 1.42, gy - 0.14), (gx - 1.42, gy + 0.14), (gx - 1.62, gy + 0.14)], 0, 0.85, np.array([0.70, 0.66, 0.60]), inkw=0.5)
    fs += prism([(gx + 1.42, gy - 0.11), (gx + 1.6, gy - 0.11), (gx + 1.6, gy + 0.11), (gx + 1.42, gy + 0.11)], 0, 0.55, np.array([0.70, 0.66, 0.60]), inkw=0.5)
    return Obj(fs, closed=False, sort=True, layer=2, anchor=(gx, gy, 0.3))


def canopy(cam, at=GRAVE, lamp=1.0):
    """Rivayetteki dört sütunlu kubbe ve kandil."""
    gx, gy = at
    fs = []
    for (dx, dy) in ((-2.0, -1.6), (2.0, -1.6), (2.0, 1.6), (-2.0, 1.6)):
        fs.append(cylinder(cam, (gx + dx, gy + dy, 0), 0.18, 0, 3.6, np.array([0.86, 0.84, 0.80]), inkw=0.5))
    fs += prism([(gx - 2.4, gy - 2.0), (gx + 2.4, gy - 2.0), (gx + 2.4, gy + 2.0), (gx - 2.4, gy + 2.0)], 3.6, 4.1, np.array([0.84, 0.80, 0.74]), inkw=0.6)
    fs.append(dome(cam, (gx, gy, 4.1), 2.0, np.array([0.80, 0.62, 0.50]), hr=0.8, point=0.1))
    fs.append(cylinder(cam, (gx, gy, 0), 0.02, 2.4, 3.6, np.array([0.3, 0.25, 0.2]), inkw=0.3))
    fs.append(dome(cam, (gx, gy, 2.2), 0.22, np.array([1.0, 0.82, 0.42]), hr=1.2, point=0.0, emit=lamp))
    return Obj(fs, closed=False, sort=False, layer=3, anchor=(gx, gy, 2.0))


def ship(cam, x, y, rot=0.0, s=1.0, sail=(0.92, 0.88, 0.78)):
    c, si = math.cos(rot), math.sin(rot)
    P = lambda u, v, z: (x + (u * c - v * si) * s, y + (u * si + v * c) * s, z * s)
    hull = [P(-9, -2, 0.2), P(9, -1.4, 0.2), P(11, 0, 1.6), P(9, 1.4, 0.2), P(-9, 2, 0.2), P(-10, 0, 1.4)]
    fs = [Face([P(-9, -2, 1.6), P(9, -1.4, 1.6), P(11, 0, 1.8), P(9, 1.4, 1.6), P(-9, 2, 1.6), P(-10, 0, 1.8)], np.array([0.40, 0.28, 0.18]), inkw=0.6),
          Face(hull[:3] + [P(9, -1.4, 1.6), P(-9, -2, 1.6)], np.array([0.46, 0.32, 0.20]), two=True, inkw=0.6)]
    fs.append(cylinder(cam, (P(0, 0, 0)[0], P(0, 0, 0)[1], 0), 0.15 * s, 1.6 * s, 14 * s, np.array([0.36, 0.26, 0.18]), inkw=0.4))
    fs.append(Face([P(0.2, 0, 2.6), P(-7, 0, 3.0), P(0.6, 0, 14.5)], np.array(sail), two=True, inkw=0.5))
    return Obj(fs, closed=False, sort=True, layer=2, anchor=P(0, 0, 4))


def tent(cam, x, y, R=3.0, h=4.5, col=(0.94, 0.90, 0.82), flag=True):
    fs = [cylinder(cam, (x, y, 0), R, 0, h * 0.45, np.array(col) * 0.96, inkw=0.5), cone(cam, (x, y, 0), R * 1.08, h * 0.45, h, np.array(col), inkw=0.5)]
    if flag:
        fs.append(cylinder(cam, (x, y, 0), 0.05, h, h + 2.2, np.array([0.40, 0.30, 0.20]), inkw=0.3))
        fs.append(Face([(x, y, h + 2.2), (x + 1.4, y + 0.2, h + 1.9), (x, y, h + 1.5)], np.array([0.72, 0.18, 0.14]), two=True, inkw=0.3))
    return Obj(fs, closed=False, sort=False, layer=2, anchor=(x, y, h / 2))


def medina_house(cam, x=0.0, y=0.0):
    """Medine'de iki katlı kerpiç ev (temsilî)."""
    fn = MD.brick_fn(MD.MUD, 0.32, 0.62)

    def wfn(u, v, P):
        alb = fn(u, v, P)
        win = (((u % 3.4) > 1.3) & ((u % 3.4) < 2.1)) & (((v > 1.1) & (v < 2.2)) | ((v > 4.3) & (v < 5.3)))
        return np.where(win[:, None], SHADE[None], alb)
    fs = _box_walls(x - 6.0, y - 4.5, x + 6.0, y + 4.5, 0, 6.6, wfn, MD.MUD)
    fs.append(Face([(x - 6.2, y - 4.7, 6.62), (x + 6.2, y - 4.7, 6.62), (x + 6.2, y + 4.7, 6.62), (x - 6.2, y + 4.7, 6.62)], np.array([0.62, 0.55, 0.36]), inkw=0.6))
    o, u, v = frame_uv((x - 1.0, y - 4.52), (x + 1.0, y - 4.52))
    fs.append(Face([(x - 0.9, y - 4.53, 0), (x + 0.9, y - 4.53, 0), (x + 0.9, y - 4.53, 2.3), (x - 0.9, y - 4.53, 2.3)], np.array([0.38, 0.26, 0.16]), inkw=0.6))
    return Obj(fs, closed=True, layer=2, anchor=(x, y, 3.3))
