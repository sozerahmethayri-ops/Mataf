# Selimiye Camii ve Külliyesi modelleri (Edirne, 1568-1574; Mimar Sinan).
# Merkezî kubbe (çap 31,30 m, yükseklik 42,25 m) onikigen sekiz ayağa oturur: altısı serbest, ikisi güneyde mihrap
# bölümünün köşelerinde. Kubbe çevresinde sivri kubbeli sekiz ağırlık kulesi, köşelerde yarım kubbeler; mihrap bölümü
# güneye çıkıntılı; harimin ortasında ahşap müezzin mahfili. Harimin dört köşesinde 70,89 m yivli, üç şerefeli minareler
# (avluya bakan ikisinde birbirinden bağımsız üç merdiven). Kuzeyde harimle aşağı yukarı aynı büyüklükte (60 × 44 m)
# revaklı avlu, ortada onaltıgen şadırvan. Dış avlu 130 × 190 m; güneydoğuda Dârülhadis, güneybatıda Dârülkurrâ
# medresesi; batıda arasta (dua kubbesi) ve sıbyan mektebi (arastanın batı dükkânları, örtüsü, dua kubbesi ve mektep
# III. Murad döneminde Dâvud Ağa'nın).
# Ölçüler TDV "Selimiye Camii ve Külliyesi" maddesine göre yaklaşık; temsilî çizim. Dünya: x doğu, y kuzey; kıble güneyde.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise
from .eyup import win_fn, arcade_fn, _box_walls, _dome_obj
from .ayasofya import dome_mesh, half_dome

STONE = np.array([0.93, 0.87, 0.74])     # Edirne'nin sarımsı kesme taşı
STONE_D = np.array([0.84, 0.77, 0.64])
LEAD = np.array([0.58, 0.60, 0.65])
SHADE = np.array([0.22, 0.19, 0.17])
GOLD = np.array([0.80, 0.64, 0.28])
TILE = np.array([0.70, 0.40, 0.30])
WOOD = np.array([0.50, 0.34, 0.22])
CARPET = np.array([0.62, 0.30, 0.25])
WARM = np.array([1.0, 0.82, 0.48])

HALL = (-30.0, 30.0, -22.0, 22.0)
COURT = (-30.0, 30.0, 22.0, 66.0)
MIHRAB = (-7.0, 7.0, -28.0, -22.0)
R_DOME = 15.65
APEX = 42.25
RISE = 13.0
Z_DOME = APEX - RISE          # dış kubbe eteği
Z_DRUM = 27.0
WALL_H = 20.0
R_OCT = 19.0                  # sekizgen gövdenin köşe yarıçapı
RP = 16.8                     # ayak merkezlerinin yarıçapı
PIER_R = 1.9
PIER_TOP = 18.0
Z_RING = 26.6                 # iç kubbe eteği (iç yükseklik 42,25 m)
ANG = [math.radians(22.5 + 45 * k) for k in range(8)]
PIERS = [(RP * math.cos(a), RP * math.sin(a)) for a in ANG]
FREE = (0, 1, 2, 3, 4, 7)     # serbest ayaklar; 5 ve 6 mihrap bölümünün köşelerinde
TURRETS = [(19.4 * math.cos(a), 19.4 * math.sin(a)) for a in ANG]
TURRET_H = 30.6
MINS = [(-31.2, -22.6), (31.2, -22.6), (-31.2, 22.0), (31.2, 22.0)]   # GB, GD, KB, KD
MIN_H = 70.89
BAL = (33.3, 44.0, 54.6)      # şerefeler (yaklaşık)
Z_CAP = 60.5
MIN_R = 1.9
PRECINCT = (-65.0, 65.0, -78.0, 112.0)     # dış avlu 130 × 190 m
ARASTA = (-86.0, -72.0, -104.0, 151.0)      # 255 m
DUA = (-79.0, 44.0)
MEKTEP = (-94.0, 2.0)
MEDRESE_D = (26.0, 62.0, -76.0, -40.0)     # Dârülhadis (güneydoğu)
MEDRESE_K = (-62.0, -26.0, -76.0, -40.0)   # Dârülkurrâ (güneybatı)


def _cl(x):
    return max(0.0, min(1.0, x))


def _poly_walls(base, z0, z1, fn, col, top=None, inkw=0.7):
    """Çokgen gövde: her kenar ayrı dokulu duvar; top: üst yüz rengi (None: yok)."""
    fs = []
    n = len(base)
    for i in range(n):
        a, b = base[i], base[(i + 1) % n]
        o, u, v = frame_uv(a, b)
        o = np.array([o[0], o[1], z0])
        fs.append(Face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col,
                       mat=(fn, o, u, v) if fn is not None else None, inkw=inkw))
    if top is not None:
        fs.append(Face([(p[0], p[1], z1) for p in base], np.asarray(top), inkw=0.6))
    return fs


def _ngon(cx, cy, R, n, rot=0.0):
    return [(cx + R * math.cos(rot + 2 * math.pi * k / n), cy + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def hall_fn(lit=0.0):
    return win_fn(STONE, bay=4.0, rows=((3.0, 6.2), (9.0, 12.2), (14.6, 17.4)), lit=lit, w=0.34)


# ---------- minare ----------
def minaret_s(cam, x, y, grow=1.0, layer=4, lit=0.0, ghost=0.0):
    """Yivli gövde (16 yüz), sekizgen pabuç, üç şerefe, kurşun külah; ghost: gövde saydamlığı (merdivenleri göstermek için)."""
    Hm = MIN_H * grow
    if Hm < 1.0:
        return []
    sq = 2.7
    fa = prism([(x - sq, y - sq), (x + sq, y - sq), (x + sq, y + sq), (x - sq, y + sq)], 0, min(19.0, Hm), STONE * 0.97, inkw=0.7)
    if Hm > 19.0:
        fa += prism(_ngon(x, y, 2.5, 8, math.pi / 8), 19.0, min(21.0, Hm), STONE, inkw=0.6)
    if Hm > 21.0:
        z3 = min(Z_CAP, Hm)
        fl = prism(_ngon(x, y, MIN_R, 16), 21.0, z3, STONE, top=True, inkw=0.3)
        for k, fc in enumerate(fl[:16]):
            fc.col = STONE * (0.94 if k % 2 else 1.0)
            if ghost > 0:
                fc.alpha = 1.0 - 0.78 * ghost
        if ghost > 0:
            fl[16].alpha = 1.0 - 0.78 * ghost
        fa += fl
    objs = [Obj(fa, closed=True, sort=True, layer=layer, anchor=(x, y, min(Hm, 60.0) * 0.4))]
    fb = []
    for zb in BAL:
        if zb + 1.3 < Hm:
            fb.append(cylinder(cam, (x, y, 0), 2.8, zb - 1.0, zb + 0.35, STONE * 1.02, inkw=0.6, emit=0.5 * lit))
            fb.append(cylinder(cam, (x, y, 0), 2.62, zb + 0.35, zb + 1.3, STONE_D, inkw=0.5))
    if Hm > Z_CAP + 0.5:
        fb.append(cone(cam, (x, y, 0), 2.05, Z_CAP, min(Hm, 69.4), LEAD, inkw=0.6))
    if grow > 0.995:
        fb.append(cylinder(cam, (x, y, 0), 0.09, 69.2, MIN_H + 1.4, GOLD, inkw=0.4))
    if fb:
        objs.append(Obj(fb, closed=False, sort=False, layer=layer, anchor=(x, y, min(Hm, 60.0) * 0.4)))
    return objs


def min_layer(cam, x, y):
    """Kameraya yapıdan yakın minare her şeyin üstüne (5), uzaktaki gövdeyle birlikte (2) çizilir."""
    near = cam.depth(np.array([x, y, 30.0])) < cam.depth(np.array([0.0, 0.0, 30.0])) - 2.0
    if near and y > 0 and cam.pos[1] > COURT[3] + 4.0:
        near = False   # avlunun kuzeyinden bakınca kuzey minareleri avlu revaklarının arkasında
    return 5 if near else 2


def minarets(cam, grow=1.0, mgrow=None, lit=0.0, ghost=None):
    mgrow = mgrow or {}
    ghost = ghost or {}
    out = []
    for k, (mx, my) in enumerate(MINS):
        out += minaret_s(cam, mx, my, mgrow.get(k, grow), layer=min_layer(cam, mx, my), lit=lit, ghost=ghost.get(k, 0.0))
    return out


def balcony_points(k):
    mx, my = MINS[k]
    return [(mx, my, zb + 0.6) for zb in BAL]


# ---------- cami: dış görünüş ----------
def mosque(cam, stage=1.0, lit=0.0, court=True, mins=True, mgrow=None, ghost=None):
    """stage: 0..1 yapım (duvarlar → avlu → sekizgen ve kuleler → kubbeler → minareler)."""
    g_wall = _cl(stage / 0.4)
    g_court = _cl((stage - 0.15) / 0.45)
    g_oct = _cl((stage - 0.38) / 0.17)
    g_dome = _cl((stage - 0.55) / 0.2)
    g_min = _cl((stage - 0.68) / 0.32)
    objs = []
    x0, x1, y0, y1 = HALL
    hh = WALL_H * g_wall
    if hh > 0.3:
        fs = _box_walls(x0, y0, x1, y1, 0, hh, hall_fn(lit), STONE)
        fs[-1].col = LEAD * 0.98 if g_wall > 0.99 else STONE_D
        objs.append(Obj(fs, closed=True, layer=2))
        mx0, mx1, my0, my1 = MIHRAB
        fs = _box_walls(mx0, my0, mx1, my1, 0, 16.5 * g_wall, win_fn(STONE, bay=3.5, rows=((4.0, 7.0), (10.0, 13.0)), lit=lit, w=0.3), STONE)
        fs[-1].col = LEAD * 0.98
        objs.append(Obj(fs, closed=True, layer=2))
    if g_oct > 0.01:
        oct_ = _ngon(0, 0, R_OCT, 8, math.radians(22.5))
        zt = WALL_H + (Z_DRUM - WALL_H) * g_oct
        objs.append(Obj(_poly_walls(oct_, WALL_H, zt, win_fn(STONE, bay=3.6, rows=((21.6, 25.0),), lit=lit, w=0.3), STONE,
                                    top=LEAD * 0.98), closed=True, layer=3))
        for (tx, ty) in TURRETS:
            zt2 = WALL_H + (TURRET_H - WALL_H) * g_oct
            fs = [cylinder(cam, (tx, ty, 0), 1.6, WALL_H, zt2, STONE, inkw=0.6)]
            if g_oct > 0.99:
                fs.append(dome(cam, (tx, ty, TURRET_H), 1.75, LEAD, hr=1.4, point=0.5))
            objs.append(Obj(fs, closed=False, sort=False, layer=4, anchor=(tx, ty, 28.0)))
    if g_dome > 0.01:
        k = g_dome
        objs.append(Obj([cylinder(cam, (0, 0, 0), R_DOME * 1.04, Z_DRUM, Z_DOME, STONE * 0.97, inkw=0.6)], closed=False, layer=4,
                        anchor=(0, 0, Z_DRUM + 1.0)))
        objs.append(dome_mesh(rise=RISE * min(1.0, k * 1.3), R=R_DOME * 1.01, z0=Z_DOME, col=LEAD, nlat=6, nlon=36, lit=lit))
        if k > 0.98:
            objs.append(Obj([cylinder(cam, (0, 0, 0), 0.16, APEX - 0.3, APEX + 4.2, GOLD, inkw=0.4),
                             dome(cam, (0, 0, APEX + 1.4), 0.55, GOLD, hr=1.0, point=0.0)], closed=False, sort=False, layer=5,
                            anchor=(0, 0, APEX + 2)))
        if k > 0.3:
            for a in (45, 135, 225, 315):
                r = math.radians(a)
                objs.append(half_dome(math.cos(r) * 17.4, math.sin(r) * 17.4, 5.6, WALL_H, 4.6 * min(1.0, (k - 0.3) * 2), r, col=LEAD))
        if k > 0.5:
            for sx in (-1, 1):
                for yy in (-14.5, -4.8, 4.8, 14.5):
                    objs.append(_dome_obj(cam, (sx * 25.6, yy), 3.3, WALL_H, drum=0.5, hr=0.8, alem=False))
            objs.append(half_dome(0.0, -22.0, 6.4, 16.5, 4.2, -math.pi / 2, col=LEAD))
    if court and g_court > 0.01:
        objs += courtyard(cam, g_court, lit=lit, domes=g_dome)
    if mins and g_min > 0.01:
        objs += minarets(cam, g_min, mgrow=mgrow, lit=lit, ghost=ghost)
    return objs


def courtyard(cam, grow=1.0, lit=0.0, domes=1.0):
    cx0, cx1, cy0, cy1 = COURT
    objs = []
    af = arcade_fn(STONE, bay=(cx1 - cx0) / 9, h=9.0, lit=lit)
    afs = arcade_fn(STONE, bay=(cy1 - cy0 - 15.0) / 5, h=7.6, lit=lit)
    wings = ((cx0, cy0, cx1, cy0 + 8.0, 11.0 * grow, [None, None, af, None]),
             (cx0, cy1 - 7.0, cx1, cy1, 8.6 * grow, [arcade_fn(STONE, bay=(cx1 - cx0) / 9, h=7.6, lit=lit), None, None, None]),
             (cx0, cy0 + 8.0, cx0 + 7.0, cy1 - 7.0, 8.6 * grow, [None, afs, None, None]),
             (cx1 - 7.0, cy0 + 8.0, cx1, cy1 - 7.0, 8.6 * grow, [None, None, None, afs]))
    for (ax, ay, bx, by, h, fns) in wings:
        if h > 0.2:
            fs = _box_walls(ax, ay, bx, by, 0, h, fns, STONE)
            fs[-1].col = LEAD * 0.98
            objs.append(Obj(fs, closed=True, layer=2))
    # taçkapı (kuzey) ve şadırvan
    if grow > 0.05:
        fs = _box_walls(-5.5, cy1 - 1.0, 5.5, cy1 + 2.2, 0, 14.0 * grow, win_fn(STONE, bay=11.0, rows=((0.0, 7.5),), w=0.36, lit=lit), STONE)
        objs.append(Obj(fs, closed=True, layer=2))
        objs.append(Obj(prism(_ngon(0.0, 44.0, 3.6, 16), 0, 2.2 * grow, STONE * 0.98, inkw=0.5), closed=True, layer=2))
        if grow > 0.95:
            objs.append(Obj(prism(_ngon(0.0, 44.0, 2.4, 16), 2.2, 3.4, np.array([0.96, 0.95, 0.92]), inkw=0.45), closed=True, layer=2,
                            anchor=(0.0, 44.0, 2.9)))
    if domes > 0.6 and grow > 0.95:
        for i in range(5):
            objs.append(_dome_obj(cam, (cx0 + (cx1 - cx0) * (i + 0.5) / 5, cy0 + 4.0), 4.2, 11.0, drum=0.6, hr=0.82, alem=False))
        items = [(cx0 + (cx1 - cx0) * (i + 0.5) / 9, cy1 - 3.5) for i in range(9)]
        items += [(cx0 + 3.5, cy0 + 8.0 + (cy1 - cy0 - 15.0) * (i + 0.5) / 5) for i in range(5)]
        items += [(cx1 - 3.5, cy0 + 8.0 + (cy1 - cy0 - 15.0) * (i + 0.5) / 5) for i in range(5)]
        for c in items:
            objs.append(_dome_obj(cam, c, 2.9, 8.6, drum=0.3, hr=0.85, alem=False))
    return objs


# ---------- kesit: duvarlar kesik, ayaklar, kemerler, saydam kubbe ----------
def pier(k, z1=PIER_TOP, col=STONE, emit=0.0):
    px, py = PIERS[k]
    fs = prism(_ngon(px, py, PIER_R, 12, math.pi / 12), 0, z1 - 1.2, col, inkw=0.5, emit=emit)
    fs += prism(_ngon(px, py, PIER_R * 1.14, 12, math.pi / 12), z1 - 1.2, z1, col * 1.03, inkw=0.5, emit=emit)
    return Obj(fs, closed=True, sort=True, layer=3, anchor=(px, py, z1 * 0.5))


def _arch_pts(a, b, z0, rise, n=10):
    pts = []
    for i in range(n + 1):
        th = i / n
        d = abs(2 * th - 1)
        z = z0 + rise * math.sqrt(max(0.0, 1 - d))
        pts.append((a[0] + (b[0] - a[0]) * th, a[1] + (b[1] - a[1]) * th, z))
    return pts


def arches(z0=PIER_TOP, z1=Z_RING, col=STONE, alpha=1.0):
    """Ayaklar arasındaki sivri kemerli kuşak (iki yüzlü)."""
    objs = []
    for k in range(8):
        A = np.array(PIERS[k]); B = np.array(PIERS[(k + 1) % 8])
        d = (B - A) / np.linalg.norm(B - A)
        a = A + d * PIER_R; b = B - d * PIER_R
        span = float(np.linalg.norm(b - a))
        arc = _arch_pts(a, b, z0, span * 0.72)
        poly = [(A[0], A[1], z1), (A[0], A[1], z0)] + arc + [(B[0], B[1], z0), (B[0], B[1], z1)]
        objs.append(Obj([Face(poly, col, two=True, inkw=0.6, alpha=alpha)], closed=False, layer=3,
                        anchor=((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (z0 + z1) / 2)))
    return objs


def ghost_dome(a=0.26, R=R_DOME, z0=Z_RING, rise=APEX - Z_RING, col=(0.98, 0.92, 0.80), nlat=6, nlon=28):
    fs = []
    lat = np.linspace(0, math.pi / 2, nlat + 1)
    lon = np.linspace(0, 2 * math.pi, nlon + 1)
    hr = rise / R
    col = np.asarray(col)
    for i in range(nlat):
        for j in range(nlon):
            pts = []
            for (la, lo) in ((lat[i], lon[j]), (lat[i], lon[j + 1]), (lat[i + 1], lon[j + 1]), (lat[i + 1], lon[j])):
                rr = R * math.cos(la)
                pts.append((rr * math.cos(lo), rr * math.sin(lo), z0 + R * hr * math.sin(la)))
            fs.append(Face(pts, col, ink=[0, 1], inkw=0.35, two=True, alpha=a, emit=0.35))
    return Obj(fs, closed=False, sort=True, layer=5, anchor=(0, 0, z0 + rise * 0.5))


def _slab(ax, ay, bx, by, z1, col=STONE, fn=None):
    fs = _box_walls(ax, ay, bx, by, 0, z1, fn, col)
    fs[-1].col = STONE_D
    return Obj(fs, closed=True, layer=2)


def cutaway(cam, cut=7.0, dome_a=0.26, pier_hl=None, floor_glow=0.0, arch_a=1.0, court=True):
    """Kesit görünüşü: harim duvarları 'cut' yüksekliğinde kesik; ayaklar, kemerler, saydam kubbe; halı zemin."""
    x0, x1, y0, y1 = HALL
    t = 1.6
    objs = []
    fl = np.clip(CARPET + floor_glow * np.array([0.30, 0.30, 0.18]), 0, 1)

    def carpet(u, v, P):
        x, y = P[:, 0], P[:, 1]
        row = (np.abs((y % 1.25) - 0.62) < 0.05)
        n = 0.94 + 0.06 * vnoise(x, y, 3.0, 4)
        alb = fl[None] * n[:, None]
        return np.where(row[:, None], alb * 0.86, alb), np.full(len(x), floor_glow * 0.5)
    mx0, mx1, my0, my1 = MIHRAB
    floor = [Face([(x0, y0, 0.04), (x1, y0, 0.04), (x1, y1, 0.04), (x0, y1, 0.04)], fl,
                  mat=(carpet, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=3),
             Face([(mx0, my0, 0.04), (mx1, my0, 0.04), (mx1, y0, 0.04), (mx0, y0, 0.04)], fl * 0.95, ink=False)]
    objs.append(Obj(floor, closed=False, layer=1, sort=False))
    wf = win_fn(STONE, bay=4.0, rows=((3.0, 6.2),), w=0.34)
    objs.append(_slab(x0, y0, mx0, y0 + t, cut, fn=wf))
    objs.append(_slab(mx1, y0, x1, y0 + t, cut, fn=wf))
    objs.append(_slab(x1 - t, y0 + t, x1, y1 - t, cut, fn=wf))
    objs.append(_slab(x0, y1 - t, x1, y1, cut, fn=wf))
    objs.append(_slab(x0, y0 + t, x0 + t, y1 - t, cut, fn=wf))
    objs.append(_slab(mx0 - t, my0, mx0, y0 + t, cut))
    objs.append(_slab(mx1, my0, mx1 + t, y0 + t, cut))
    objs.append(_slab(mx0 - t, my0, mx1 + t, my0 + t, cut))
    # müezzin mahfili (ortada, ahşap, altında havuz)
    objs.append(Obj(prism(_ngon(0, 0, 2.2, 16), 0, 0.5, np.array([0.80, 0.84, 0.86]), inkw=0.5), closed=True, layer=2))
    fs = []
    for (px, py) in ((-2.9, -2.9), (2.9, -2.9), (2.9, 2.9), (-2.9, 2.9)):
        fs += prism([(px - 0.25, py - 0.25), (px + 0.25, py - 0.25), (px + 0.25, py + 0.25), (px - 0.25, py + 0.25)], 0, 2.4, WOOD, inkw=0.4)
    fs += prism([(-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)], 2.4, 2.9, WOOD * 1.1, inkw=0.5)
    objs.append(Obj(fs, closed=True, sort=True, layer=2, anchor=(0, 0, 1.5)))
    pier_hl = pier_hl or {}
    for k in range(8):
        h = pier_hl.get(k, 0.0)
        objs.append(pier(k, col=STONE * (1 - 0.5 * h) + np.array([1.0, 0.80, 0.40]) * 0.5 * h, emit=0.45 * h))
    objs += arches(alpha=arch_a)
    if dome_a > 0.01:
        objs.append(ghost_dome(dome_a))
    if court:
        objs += courtyard(cam, 1.0)
    return objs


# ---------- külliye ----------
def medrese(cam, x0, x1, y0, y1, lit=0.0):
    objs = []
    t = 7.0
    h = 6.5
    for (ax, ay, bx, by) in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)):
        fs = _box_walls(ax, ay, bx, by, 0, h, win_fn(STONE, bay=3.6, rows=((1.8, 3.8),), lit=lit, w=0.28), STONE)
        fs[-1].col = LEAD * 0.98
        objs.append(Obj(fs, closed=True, layer=2))
        n = max(2, int(max(bx - ax, by - ay) / 6.0))
        for i in range(n):
            c = (ax + (bx - ax) * (i + 0.5) / n, (ay + by) / 2) if bx - ax > by - ay else ((ax + bx) / 2, ay + (by - ay) * (i + 0.5) / n)
            objs.append(_dome_obj(cam, c, 2.5, h, drum=0.2, hr=0.85, alem=False))
    # dershane: büyük kubbe
    cx, cy = (x0 + x1) / 2, y0 + 3.5
    objs.append(_dome_obj(cam, (cx, cy + 1.0), 4.6, h + 1.0, drum=0.8, hr=0.85, alem=True))
    return objs


def _ring_wall(x0, x1, y0, y1, h=3.6, t=1.1, gaps=()):
    """Dış avlu duvarı; gaps: (kenar, merkez, genişlik) kenar 0 güney, 1 doğu, 2 kuzey, 3 batı."""
    objs = []
    sides = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for si, (a, b) in enumerate(sides):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        cuts = sorted([(c - w / 2, c + w / 2) for (s, c, w) in gaps if s == si])
        segs, s0 = [], 0.0
        for (c0, c1) in cuts:
            segs.append((s0, c0)); s0 = c1
        segs.append((s0, L))
        nx, ny = -d[1] * t / 2, d[0] * t / 2
        for (s, e) in segs:
            if e - s < 0.5:
                continue
            p0 = (a[0] + d[0] * s, a[1] + d[1] * s); p1 = (a[0] + d[0] * e, a[1] + d[1] * e)
            base = [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]
            fs = prism(base, 0, h, STONE * 0.96, inkw=0.6)
            objs.append(Obj(fs, closed=True, layer=2))
    return objs


def vault(x0, x1, y0, y1, z0, rise, col=LEAD, n=6):
    """Kuzey-güney doğrultusunda beşik tonoz (kurşun örtü)."""
    xs = [(x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(math.pi * (1 - i / n)) for i in range(n + 1)]
    zs = [z0 + rise * math.sin(math.pi * i / n) for i in range(n + 1)]
    fs = []
    for i in range(n):
        fs.append(Face([(xs[i], y0, zs[i]), (xs[i + 1], y0, zs[i + 1]), (xs[i + 1], y1, zs[i + 1]), (xs[i], y1, zs[i])], col * (0.96 + 0.05 * (i % 2)),
                       two=True, inkw=0.5, ink=[0, 2]))
    fs.append(Face([(x, y0, z) for x, z in zip(xs, zs)], STONE, two=True, inkw=0.5))
    fs.append(Face([(x, y1, z) for x, z in zip(xs, zs)], STONE, two=True, inkw=0.5))
    return Obj(fs, closed=False, sort=True, layer=3, anchor=((x0 + x1) / 2, (y0 + y1) / 2, z0 + rise / 2))


def kulliye(cam, lit=0.0, davud=1.0):
    """Dış avlu duvarı, iki medrese, arasta (doğu sırası Sinan'ın; batı sırası, tonoz, dua kubbesi ve mektep Dâvud Ağa'nın)."""
    px0, px1, py0, py1 = PRECINCT
    objs = _ring_wall(px0, px1, py0, py1, gaps=((2, 65.0, 10.0), (1, 34.0, 8.0), (3, 156.0, 8.0), (0, 65.0, 8.0)))
    objs += medrese(cam, *MEDRESE_D, lit=lit)
    objs += medrese(cam, *MEDRESE_K, lit=lit)
    ax0, ax1, ay0, ay1 = ARASTA
    shop = win_fn(STONE, bay=2.4, rows=((0.0, 2.6),), w=0.36, lit=lit)
    # doğu sırası (Sinan)
    fs = _box_walls(ax1 - 4.0, ay0, ax1, ay1, 0, 5.0, [None, None, None, shop], STONE)
    fs[-1].col = LEAD * 0.98
    objs.append(Obj(fs, closed=True, layer=2))
    if davud > 0.01:
        g = davud
        fs = _box_walls(ax0, ay0, ax0 + 4.0, ay1, 0, 5.0 * g, [None, shop, None, None], STONE)
        fs[-1].col = LEAD * 0.98
        objs.append(Obj(fs, closed=True, layer=2))
        if g > 0.5:
            objs.append(vault(ax0 + 4.0, ax1 - 4.0, ay0, ay1, 5.0, 4.2 * min(1.0, (g - 0.5) * 2.2), col=LEAD * 0.92))
            # kısa kol ve dua kubbesi
            dx, dy = DUA
            fs = _box_walls(dx - 6.0, dy - 6.0, dx + 6.0, dy + 6.0, 0, 8.0 * min(1.0, (g - 0.5) * 2.2), win_fn(STONE, bay=4.0, rows=((4.5, 7.0),), w=0.3, lit=lit), STONE)
            objs.append(Obj(fs, closed=True, layer=2))
            fs = _box_walls(ax1, dy - 4.0, px0 - 0.6, dy + 4.0, 0, 5.0, None, STONE)
            fs[-1].col = LEAD * 0.98
            objs.append(Obj(fs, closed=True, layer=2))
        if g > 0.8:
            objs.append(_dome_obj(cam, DUA, 5.4, 8.0, drum=2.4 * min(1.0, (g - 0.8) * 5), hr=0.85, alem=True))
            mx, my = MEKTEP
            fs = _box_walls(mx - 6.0, my - 6.0, mx + 6.0, my + 6.0, 0, 9.0, win_fn(STONE, bay=4.0, rows=((1.4, 3.0), (5.6, 7.8)), w=0.3, lit=lit), STONE)
            objs.append(Obj(fs, closed=True, layer=2))
            objs.append(_dome_obj(cam, (mx, my), 5.0, 9.0, drum=0.6, hr=0.85, alem=True))
    return objs


# ---------- şehir: kiremit damlı evler, kavak ve çınar ----------
def tiled_house(x, y, w, dpt, h, rot, col, roof=TILE, seed=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(a, b):
        return (x + a * c - b * s, y + a * s + b * c)
    base = [P(-w / 2, -dpt / 2), P(w / 2, -dpt / 2), P(w / 2, dpt / 2), P(-w / 2, dpt / 2)]
    colv = np.asarray(col)
    fs = []
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))

        def fn(uu, vv, Pw, L=L, i=i):
            wy = ((vv % 3.0) > 1.0) & ((vv % 3.0) < 2.2)
            wx = ((uu % 2.4) > 0.7) & ((uu % 2.4) < 1.6) & (uu > 0.5) & (uu < L - 0.5)
            win = wy & wx & (vv < h - 0.6)
            alb = np.repeat(colv[None], len(uu), 0) * (0.95 + 0.05 * np.sin(uu * 0.7 + i))[:, None]
            return np.where(win[:, None], np.array([0.30, 0.22, 0.16])[None], alb)
        fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], colv, mat=(fn, o, u, v), inkw=0.6))
    rh = min(w, dpt) * 0.36
    rv = np.asarray(roof) * (0.94 + 0.08 * ((seed % 5) / 4.0))
    if w >= dpt:
        r0, r1 = P(-w / 2 + dpt / 2, 0), P(w / 2 - dpt / 2, 0)
        sides = [(0, [r1, r0]), (1, [r1]), (2, [r0, r1]), (3, [r0])]
    else:
        r0, r1 = P(0, -dpt / 2 + w / 2), P(0, dpt / 2 - w / 2)
        sides = [(0, [r0]), (1, [r1, r0]), (2, [r1]), (3, [r0, r1])]
    for (i, rid) in sides:
        a, b = base[i], base[(i + 1) % 4]
        pts = [(a[0], a[1], h), (b[0], b[1], h)] + [(r[0], r[1], h + rh) for r in rid]
        fs.append(Face(pts, rv * (0.92 if i % 2 else 1.0), inkw=0.5))
    return Obj(fs, closed=True, layer=1)


def poplar(cam, x, y, h, seed=0):
    g = np.array([0.40, 0.52, 0.28]) * (0.9 + 0.2 * ((seed * 37) % 10) / 10.0)
    return Obj([cylinder(cam, (x, y, 0), 0.22, 0, 1.6, np.array([0.40, 0.32, 0.24]), inkw=0.4),
                cone(cam, (x, y, 0), 1.5, 1.0, h, g, inkw=0.5)], closed=False, sort=False, anchor=(x, y, h / 2), layer=2)


def round_tree(cam, x, y, h, seed=0):
    g = np.array([0.36, 0.48, 0.26]) * (0.9 + 0.2 * ((seed * 53) % 10) / 10.0)
    return Obj([cylinder(cam, (x, y, 0), 0.4, 0, h * 0.45, np.array([0.46, 0.38, 0.30]), inkw=0.4),
                dome(cam, (x, y, h * 0.38), h * 0.36, g, hr=1.15, point=0.0)], closed=False, sort=False, anchor=(x, y, h / 2), layer=2)


def _free(x, y):
    if PRECINCT[0] - 8 < x < PRECINCT[1] + 8 and PRECINCT[2] - 8 < y < PRECINCT[3] + 8:
        return False
    if ARASTA[0] - 24 < x < ARASTA[1] + 4 and ARASTA[2] - 6 < y < ARASTA[3] + 6:
        return False
    return True


_RC = np.random.default_rng(1568)
HOUSES = []
while len(HOUSES) < 900:
    a = _RC.uniform(0, 2 * math.pi)
    rr = 80.0 + 520.0 * _RC.uniform(0, 1) ** 0.8
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if not _free(x, y):
        continue
    HOUSES.append((x, y, _RC.uniform(8, 14), _RC.uniform(7, 11), _RC.uniform(5.5, 9.5), _RC.uniform(-12, 12) + (0 if _RC.uniform() < 0.5 else 90),
                   int(_RC.integers(0, 1000))))
TREES = []
while len(TREES) < 420:
    a = _RC.uniform(0, 2 * math.pi)
    rr = 70.0 + 560.0 * math.sqrt(_RC.uniform(0, 1))
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if not _free(x, y):
        continue
    TREES.append((x, y, _RC.uniform(10, 17), int(_RC.integers(0, 1000)), _RC.uniform() < 0.45))
# dış avlunun ağaçları (çınar)
for (x, y) in ((-50, -20), (-50, 10), (-50, 40), (-50, 75), (50, -20), (50, 10), (50, 40), (50, 75), (-30, 95), (30, 95), (-38, -60),
               (38, -60), (0, -62), (-12, 100), (12, 100)):
    TREES.append((float(x), float(y), 15.0, int(abs(x * 7 + y)), False))
HOUSE_COLS = [(0.93, 0.90, 0.84), (0.90, 0.84, 0.74), (0.86, 0.78, 0.66), (0.94, 0.88, 0.78), (0.82, 0.74, 0.64)]


def _avoided(x, y, avoid):
    for (a0, a1, b0, b1) in avoid or ():
        if a0 < x < a1 and b0 < y < b1:
            return True
    return False


def city(cam, far=650.0, near=0.0, margin=320, avoid=None):
    from scenes_v01 import visible
    objs = []
    cp = cam.pos
    for (x, y, w, d, h, rot, seed) in HOUSES:
        dd = math.hypot(x - cp[0], y - cp[1])
        if dd > far or dd < near or _avoided(x, y, avoid):
            continue
        if visible(cam, (x, y, h / 2), margin):
            objs.append(tiled_house(x, y, w, d, h, rot, HOUSE_COLS[seed % 5], seed=seed))
    for (x, y, h, seed, pop) in TREES:
        dd = math.hypot(x - cp[0], y - cp[1])
        if dd > far or dd < near or _avoided(x, y, avoid):
            continue
        if visible(cam, (x, y, h / 2), margin):
            objs.append(poplar(cam, x, y, h * 1.15, seed) if pop else round_tree(cam, x, y, h, seed))
    return objs


# ---------- zemin: şehir toprağı, dış avlu çimi, avlu taşı, ova tarlaları ----------
def ground(seed=7):
    px0, px1, py0, py1 = PRECINCT
    cx0, cx1, cy0, cy1 = COURT
    FIELD = [np.array(c) for c in ((0.84, 0.76, 0.50), (0.58, 0.64, 0.38), (0.66, 0.56, 0.42), (0.74, 0.72, 0.44), (0.52, 0.60, 0.36))]

    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 6.0, seed) + 0.4 * vnoise(x, y, 1.3, seed + 3)
        town = np.array([0.74, 0.69, 0.58])[None] * (0.88 + 0.2 * n)[:, None]
        r = np.hypot(x, y)
        # ova: tarlalar (döndürülmüş ızgara)
        ca, sa = math.cos(0.35), math.sin(0.35)
        xr, yr = x * ca - y * sa, x * sa + y * ca
        cell = (np.floor(xr / 85.0) * 7 + np.floor(yr / 60.0) * 13) % 5
        fcol = np.zeros((len(x), 3))
        for i in range(5):
            fcol = np.where((cell == i)[:, None], FIELD[i][None], fcol)
        fcol = fcol * (0.92 + 0.12 * vnoise(x, y, 9.0, seed + 5))[:, None]
        edge = ((np.abs((xr % 85.0) - 42.5) > 41.2) | (np.abs((yr % 60.0) - 30.0) > 28.8))
        fcol = np.where(edge[:, None], fcol * 0.82, fcol)
        m = np.clip((r - 560.0) / 160.0, 0, 1)
        alb = town * (1 - m)[:, None] + fcol * m[:, None]
        # dış avlu: çim ve taş yollar
        inside = (x > px0) & (x < px1) & (y > py0) & (y < py1)
        grass = np.array([0.56, 0.64, 0.40])[None] * (0.9 + 0.16 * vnoise(x, y, 2.0, seed + 7))[:, None]
        path = (np.abs(x) < 4.0) | (np.abs(y - 44.0) < 3.0) | ((x > -38) & (x < 38) & (y > -36) & (y < 74))
        pav = np.array([0.86, 0.83, 0.77])[None] * (0.95 + 0.05 * ((np.floor(x / 2.5) + np.floor(y / 2.5)) % 2))[:, None]
        alb = np.where(inside[:, None], np.where(path[:, None], pav, grass), alb)
        # avlu: mermer
        cin = (x > cx0) & (x < cx1) & (y > cy0) & (y < cy1)
        mar = np.array([0.84, 0.82, 0.77])[None] * (0.93 + 0.07 * ((np.floor(x / 3.0) + np.floor(y / 3.0)) % 2))[:, None]
        return np.where(cin[:, None], mar, alb)
    return Obj([Face([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], np.array([0.74, 0.69, 0.58]),
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0)
