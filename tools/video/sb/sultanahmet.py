# Sultanahmet modelleri: cami (ana gövde ve iki yanda iki katlı galerilerle 64 m'ye yakın genişlik), içten 22,40 m çaplı
# ana kubbe (tepe ≈ 43 m; eteğinde 28 pencere), dört yönde yarım kubbeler ve eksedralar (mihrap yönünde iki, diğerlerinde
# üçer), köşelerde küçük kubbeler, fil ayaklarının dışta yükselen sekizgen ağırlık kuleleri (sivri kubbeli), kıble
# duvarında dört payanda; 30 kubbeli revaklı avlu (9 × 8 birim, son cemaat yerinin ortasındaki kubbe daha yüksek),
# ortada altıgen kubbeli havuz, kuzey taçkapısı (yüksek kasnaklı kubbe); altı minare (harimin köşelerinde üçer şerefeli
# dört, avlunun kuzey köşelerinde ikişer şerefeli iki: on altı şerefe). Külliye: dış avlu duvarı, arasta ve hamam
# (güney), sıbyan mektebi ve medrese (doğu), türbe ve dârülkurrâ (kuzeydoğu köşe), dârüşşifâ ve imaret (Atmeydanı'nın
# Marmara ucu); Atmeydanı'nda Dikilitaş, Yılanlı Sütun, Örme Dikilitaş; uzakta Ayasofya.
# Ölçüler TDV "Sultan Ahmed Camii ve Külliyesi" maddesine göre yaklaşık; yerleşim haritadan kabaca; temsilî çizim.
# Dünya: kıble -y ("güney"), avlu +y ("kuzey", Atmeydanı yönü), x "doğu"; ana kubbenin ortası başlangıçta.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise, house
from .eyup import win_fn, _box_walls, _dome_obj, STONE_W, LEAD, SHADE, plane_tree
from .ayasofya import dome_mesh, half_dome, minaret_k
from . import ayasofya as AY
from .suleymaniye import medrese

R_MAIN = 11.2       # iç çap 22,40 m
Z_SPRING = 33.0     # kubbe eteği
RISE = 10.0         # tepe ≈ 43 m
PIER = 13.7         # fil ayakları (± x, ± y)
BODY = (-27.0, 27.0, -28.0, 28.0)
GAL = 5.0
COURT = (-30.0, 30.0, 28.0, 81.0)
MIN_H = [(-31.6, -29.6), (31.6, -29.6), (-31.6, 29.6), (31.6, 29.6)]
MIN_C = [(-30.9, 81.9), (30.9, 81.9)]
HM, CM = 64.0, 54.0
BAL_H = (0.50, 0.63, 0.76)
BAL_C = (0.58, 0.74)
WARM = np.array([0.95, 0.76, 0.46])
GOLD = np.array([0.80, 0.64, 0.28])


def parch_fn(base=STONE_W, bay=5.6, rows=((0.0, 3.4, 5.6, 0.70), (7.2, 9.4, 11.6, 0.64)), lit=0.0, band=None):
    """Sivri kemerli açıklıklar: rows = (alt, kemer başlangıcı, tepe, yarı genişlik oranı)."""
    base = np.asarray(base)

    def fn(u, v, P):
        uu = (u % bay) / bay
        ax = np.abs(uu - 0.5) * 2
        hole = np.zeros(len(u), bool)
        for (z0, zs, zt, w) in rows:
            q = np.clip(ax / w, 0, 1)
            top = zs + (zt - zs) * np.sqrt(1 - q)
            hole |= (ax < w) & (v > z0) & (v < top)
        alb = base[None] * (0.95 + 0.06 * vnoise(u, v, 1.0, 5))[:, None]
        if band is not None:
            alb = np.where((np.abs(v - band) < 0.22)[:, None], alb * 0.86, alb)
        col = np.where(hole[:, None], SHADE[None] if lit <= 0 else WARM[None], alb)
        if lit > 0:
            return col, (hole * lit * 0.7).astype(np.float64)
        return col
    return fn


def _oct(cx, cy, R, z0, z1, col):
    pts = [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    return prism(pts, z0, z1, col, inkw=0.6)


def exedra_spots():
    """Eksedralar: (merkez x, y, yön): mihrap yönünde (güney) iki, diğer yönlerde üçer."""
    out = []
    for (cx, cy, f) in ((0.0, -R_MAIN, -math.pi / 2), (R_MAIN, 0.0, 0.0), (0.0, R_MAIN, math.pi / 2), (-R_MAIN, 0.0, math.pi)):
        angs = (-0.62, 0.62) if f == -math.pi / 2 else (-0.95, 0.0, 0.95)
        for a in angs:
            d = f + a
            out.append((cx + 0.86 * R_MAIN * math.cos(d), cy + 0.86 * R_MAIN * math.sin(d), d))
    return out


def courtyard(cam, grow=1.0, domes=1.0, lit=0.0):
    x0, x1, y0, y1 = COURT
    objs = []
    bx = (x1 - x0) / 9
    by = (y1 - y0) / 8
    h = 8.6 * grow
    if h < 0.3:
        return objs
    arc = parch_fn(bay=bx, rows=((0.0, 4.4, 6.6, 0.80),), lit=lit, band=7.4)
    win = win_fn(STONE_W, bay=bx, rows=((2.0, 4.8),), lit=lit, w=0.26)
    # dört kanat: dış yüz pencereli, iç yüz kemerli (güney kanadı son cemaat yeri)
    wings = ((x0, y0, x1, y0 + by, [None, None, arc, None]), (x0, y1 - by, x1, y1, [arc, None, win, None]),
             (x0, y0 + by, x0 + bx, y1 - by, [None, arc, None, win]), (x1 - bx, y0 + by, x1, y1 - by, [None, win, None, arc]))
    for (ax, ay, bx_, by_, fns) in wings:
        objs.append(Obj(_box_walls(ax, ay, bx_, by_, 0, h, fns, STONE_W), closed=True, layer=2))
    if grow > 0.95:
        # kuzey taçkapısı: yüksek kasnaklı kubbe
        objs.append(Obj(_box_walls(-4.2, y1 - by - 0.6, 4.2, y1 + 1.4, 0, 13.0, parch_fn(bay=8.4, rows=((0.0, 5.0, 8.6, 0.48),), lit=lit), STONE_W),
                        closed=True, layer=3))
        # havuz: altıgen, altı sütunlu, kubbeli
        cx, cy = 0.0, (y0 + y1) / 2 + by / 2
        R = 3.4
        hp = [(cx + R * math.cos(k * math.pi / 3), cy + R * math.sin(k * math.pi / 3)) for k in range(6)]
        fs = []
        for k in range(6):
            a, b = hp[k], hp[(k + 1) % 6]
            o, u, v = frame_uv(a, b)
            o = np.array([o[0], o[1], 0.0])
            fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], 4.6), (a[0], a[1], 4.6)], STONE_W,
                           mat=(parch_fn(bay=R, rows=((0.9, 2.6, 4.0, 0.78),), lit=lit * 0.5), o, u, v), inkw=0.6))
        fs.append(Face([(p[0], p[1], 4.6) for p in hp], LEAD, inkw=0.5))
        objs.append(Obj(fs, closed=True, layer=2))
        objs.append(_dome_obj(cam, (cx, cy), R * 0.92, 4.6, drum=0.3, hr=0.8, alem=False, layer=3))
    if grow > 0.95 and domes > 0.85:
        items = [(x0 + bx * (i + 0.5), y0 + by * 0.5, i == 4) for i in range(9)]
        items += [(x0 + bx * (i + 0.5), y1 - by * 0.5, False) for i in range(9)]
        items += [(x0 + bx * 0.5, y0 + by * (j + 1.5), False) for j in range(6)]
        items += [(x1 - bx * 0.5, y0 + by * (j + 1.5), False) for j in range(6)]
        for (cx, cy, hi) in items:
            if hi:
                objs.append(_dome_obj(cam, (cx, cy), 3.0, 9.4, drum=2.2, hr=0.85, alem=True))
            elif not (abs(cx) < 4 and cy > y1 - by):
                objs.append(_dome_obj(cam, (cx, cy), 2.85, h + 0.3, drum=0.3, hr=0.82, alem=False))
        objs.append(_dome_obj(cam, (0.0, y1 + 0.4), 3.4, 13.0, drum=2.6, hr=0.9, alem=True))
    return objs


def mosque(cam, grow=1.0, domes=1.0, lit=0.0, minarets=1.0, mgrow=None, court=True):
    x0, x1, y0, y1 = BODY
    objs = []
    if grow > 0.02:
        hh = 23.0 * grow
        wf = win_fn(STONE_W, bay=4.5, rows=((3.0, 6.2), (9.0, 12.2), (15.6, 19.6)), lit=lit, w=0.34)
        objs.append(Obj(_box_walls(x0, y0, x1, y1, 0, hh, wf, STONE_W), closed=True, layer=2))
        gh = min(hh, 14.0)
        gf = parch_fn(bay=5.5, rows=((0.0, 3.6, 5.8, 0.70), (7.4, 9.8, 12.2, 0.62)), lit=lit, band=6.8)
        for sx in (-1, 1):
            gx0, gx1 = (x1, x1 + GAL) if sx > 0 else (x0 - GAL, x0)
            fns = [gf, gf if sx > 0 else None, gf, None if sx > 0 else gf]
            objs.append(Obj(_box_walls(gx0, y0 + 2.0, gx1, y1 - 2.0, 0, gh, fns, STONE_W), closed=True, layer=2))
        # kıble duvarında dört payanda: iki yanda büyük, ortada küçük
        for (bxp, bw, bh) in ((-19.0, 3.2, 21.0), (-6.5, 2.0, 16.0), (6.5, 2.0, 16.0), (19.0, 3.2, 21.0)):
            objs.append(Obj(prism([(bxp - bw / 2, y0 - 2.6), (bxp + bw / 2, y0 - 2.6), (bxp + bw / 2, y0), (bxp - bw / 2, y0)], 0,
                                  min(hh, bh), STONE_W * 0.97, inkw=0.6), closed=True, layer=2))
        if court:
            objs += courtyard(cam, grow, domes, lit)
    if grow > 0.6:
        g2 = min(1.0, (grow - 0.6) / 0.4)
        objs.append(Obj(_box_walls(-12.4, -12.4, 12.4, 12.4, 0, 23.0 * grow + 7.6 * g2, None, STONE_W * 0.98), closed=True, layer=3))
    if grow > 0.95 and domes > 0.01:
        k = domes
        if k > 0.08:
            for (cx, cy) in ((-19.6, -19.6), (19.6, -19.6), (-19.6, 19.6), (19.6, 19.6)):
                objs.append(_dome_obj(cam, (cx, cy), 5.0, 23.0, drum=0.9, hr=0.78, alem=True, layer=3))
        if k > 0.22:
            for (cx, cy, f) in exedra_spots():
                objs.append(half_dome(cx, cy, 4.4, 22.4, 4.2, f, col=LEAD, nlat=4, nlon=8))
        if k > 0.38:
            for (cx, cy, f) in ((0.0, -R_MAIN, -math.pi / 2), (R_MAIN, 0.0, 0.0), (0.0, R_MAIN, math.pi / 2), (-R_MAIN, 0.0, math.pi)):
                objs.append(half_dome(cx, cy, R_MAIN, 23.6, 8.9, f, col=LEAD))
        if k > 0.5:
            for (cx, cy) in ((-PIER, -PIER), (PIER, -PIER), (-PIER, PIER), (PIER, PIER)):
                objs.append(Obj(_oct(cx, cy, 2.5, 23.0, 34.5, STONE_W), closed=True, layer=4, anchor=(cx, cy, 29.0)))
                objs.append(Obj([dome(cam, (cx, cy, 34.5), 2.6, LEAD, hr=1.1, point=0.4), cylinder(cam, (cx, cy, 0), 0.07, 37.6, 39.4, GOLD, inkw=0.4)],
                                closed=False, sort=False, layer=4, anchor=(cx, cy, 35.5)))
        if k > 0.62:
            kk = min(1.0, (k - 0.62) / 0.38)
            objs.append(Obj([cylinder(cam, (0, 0, 0), R_MAIN * 1.03, Z_SPRING - 2.6, Z_SPRING + 0.2, STONE_W * 0.97, inkw=0.6)], closed=False,
                            layer=4, anchor=(0, 0, Z_SPRING - 1.2)))
            objs.append(dome_mesh(rise=RISE * kk, R=R_MAIN, z0=Z_SPRING, col=LEAD, nlat=6, nlon=28, lit=lit))
            if kk > 0.98:
                objs.append(Obj([cylinder(cam, (0, 0, 0), 0.14, Z_SPRING + RISE, Z_SPRING + RISE + 3.2, GOLD, inkw=0.4)], closed=False,
                                layer=5, anchor=(0, 0, Z_SPRING + RISE + 1.5)))
    if minarets > 0.01:
        mgrow = mgrow or {}
        for k_, (mx, my) in enumerate(MIN_H):
            o = minaret_k(cam, mx, my, HM, STONE_W, R=1.9, balconies=BAL_H, base_h=14.0, grow=mgrow.get(k_, minarets))
            if o is not None:
                objs.append(o)
        for k_, (mx, my) in enumerate(MIN_C):
            o = minaret_k(cam, mx, my, CM, STONE_W, R=1.75, balconies=BAL_C, base_h=10.0, grow=mgrow.get(k_ + 4, minarets))
            if o is not None:
                objs.append(o)
    return objs


def balcony_points(which='all'):
    """On altı şerefe: önce harimin dört minaresinin üçer şerefesi, sonra avlu minarelerinin ikişer şerefesi."""
    pts = []
    if which in ('all', 'harim'):
        for (mx, my) in MIN_H:
            for b in BAL_H:
                pts.append((mx, my, HM * b + 0.5))
    if which in ('all', 'avlu'):
        for (mx, my) in MIN_C:
            for b in BAL_C:
                pts.append((mx, my, CM * b + 0.5))
    return pts


# ---------- dış avlu ve külliye ----------
PRECINCT = (-64.0, 76.0, -60.0, 102.0)
ARASTA = (-58.0, 70.0, -74.0, -66.0)
HAMAM = (-72.0, -78.0)
MEKTEP = (88.0, -6.0)
MEDRESE = (82.0, 22.0, 118.0, 58.0)
TURBE = (94.0, 86.0)
KURRA = (114.0, 96.0)
# Atmeydanı: Dikilitaş'tan geçen eksen
OBELISK = (-77.0, 148.0)
HIPP_DIR = (0.882, 0.471)
SERP = (OBELISK[0] - HIPP_DIR[0] * 34, OBELISK[1] - HIPP_DIR[1] * 34)
ORME = (OBELISK[0] - HIPP_DIR[0] * 100, OBELISK[1] - HIPP_DIR[1] * 100)
HIPP_A = (OBELISK[0] - HIPP_DIR[0] * 235, OBELISK[1] - HIPP_DIR[1] * 235)     # Marmara ucu
HIPP_B = (OBELISK[0] + HIPP_DIR[0] * 150, OBELISK[1] + HIPP_DIR[1] * 150)
DARUSSIFA = (HIPP_A[0] - 10.0, HIPP_A[1] - 34.0)
IMARET = (HIPP_A[0] + 24.0, HIPP_A[1] - 46.0)
AYASOFYA = (414.0, 189.0)
AYASOFYA_ROT = -61.0


def _ring_wall(x0, x1, y0, y1, h=4.0, t=1.2, gaps=()):
    """Dış avlu duvarı; gaps: [(kenar, konum, genişlik)] kapı açıklıkları (kenar: 's','e','n','w')."""
    fs = []
    sides = {'s': ((x0, y0), (x1, y0)), 'e': ((x1, y0), (x1, y1)), 'n': ((x1, y1), (x0, y1)), 'w': ((x0, y1), (x0, y0))}
    for k, (a, b) in sides.items():
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        cuts = sorted([(p - w / 2, p + w / 2) for (s, p, w) in gaps if s == k])
        segs, s0 = [], 0.0
        for (c0, c1) in cuts:
            segs.append((s0, c0)); s0 = c1
        segs.append((s0, L))
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = dy, -dx
        for (s0_, s1_) in segs:
            if s1_ - s0_ < 0.5:
                continue
            p0 = (a[0] + dx * s0_, a[1] + dy * s0_)
            p1 = (a[0] + dx * s1_, a[1] + dy * s1_)
            base = [p0, p1, (p1[0] - nx * t, p1[1] - ny * t), (p0[0] - nx * t, p0[1] - ny * t)]
            fs += prism(base, 0, h, STONE_W * 0.95, inkw=0.5)
    return Obj(fs, closed=True, layer=1, sort=True)


def _domed_box(cam, x0, y0, x1, y1, h, domes, lit=0.0, R=None):
    objs = [Obj(_box_walls(x0, y0, x1, y1, 0, h, win_fn(STONE_W, bay=4.0, rows=((2.0, 3.8),), lit=lit, w=0.26), STONE_W), closed=True, layer=2)]
    for (cx, cy, r) in domes:
        objs.append(_dome_obj(cam, (cx, cy), r, h, drum=0.5, hr=0.8, alem=False))
    return objs


def alem(cam, x, y, z, h):
    """Yakın plan alem: ince çubuk, iki yuvarlak (top) ve sivri uç; yatay çubuk yok."""
    g = np.array([0.80, 0.64, 0.28])
    c = (x, y, 0)
    fs = [cylinder(cam, c, 0.035 * h, z, z + 0.30 * h, g, inkw=0.35),
          cylinder(cam, c, 0.075 * h, z + 0.30 * h, z + 0.44 * h, g * 1.04, inkw=0.35),
          cylinder(cam, c, 0.030 * h, z + 0.44 * h, z + 0.58 * h, g, inkw=0.35),
          cylinder(cam, c, 0.055 * h, z + 0.58 * h, z + 0.68 * h, g * 1.04, inkw=0.35),
          cone(cam, c, 0.030 * h, z + 0.68 * h, z + h, g, inkw=0.35)]
    return Obj(fs, closed=False, sort=False, layer=5, anchor=(x, y, z + 0.5 * h))


def turbe(cam, lit=0.0):
    cx, cy = TURBE
    objs = [Obj(_box_walls(cx - 7.5, cy - 7.5, cx + 7.5, cy + 7.5, 0, 11.0, win_fn(STONE_W, bay=5.0, rows=((2.4, 5.4), (7.0, 9.4)), lit=lit, w=0.3), STONE_W),
                closed=True, layer=2)]
    # önündeki revak (giriş tarafı: batı)
    objs.append(Obj(_box_walls(cx - 11.5, cy - 6.0, cx - 7.5, cy + 6.0, 0, 6.5, [None, None, None, parch_fn(bay=4.0, rows=((0.0, 3.0, 4.8, 0.74),), lit=lit)],
                               STONE_W), closed=True, layer=2))
    objs.append(_dome_obj(cam, (cx, cy), 6.6, 11.0, drum=1.6, hr=0.86, alem=False))
    objs.append(alem(cam, cx, cy, 11.0 + 1.6 + 6.6 * 0.86 - 0.1, 2.4))
    kx, ky = KURRA
    objs += _domed_box(cam, kx - 5, ky - 5, kx + 5, ky + 5, 6.5, [(kx, ky, 4.2)], lit)
    objs.append(_ring_wall(cx - 16, kx + 9, cy - 13, ky + 9, h=2.6, t=0.8, gaps=(('w', 8.0, 4.0),)))
    return objs


def kulliye(cam, lit=0.0, far=True):
    objs = []
    x0, x1, y0, y1 = PRECINCT
    objs.append(_ring_wall(x0, x1, y0, y1, gaps=(('n', 30.0, 6.0), ('n', 70.0, 6.0), ('n', 110.0, 6.0), ('e', 40.0, 6.0), ('e', 80.0, 6.0),
                                                 ('e', 130.0, 6.0), ('w', 50.0, 6.0), ('w', 110.0, 6.0), ('s', 40.0, 6.0), ('s', 100.0, 6.0))))
    # arasta: uzun dükkân sırası, tonozlu çatı yerine düz dam
    ax0, ax1, ay0, ay1 = ARASTA
    n = 16
    for i in range(n):
        a = ax0 + (ax1 - ax0) * i / n
        b = ax0 + (ax1 - ax0) * (i + 1) / n - 0.3
        shop = parch_fn(np.array([0.84, 0.78, 0.68]), bay=b - a, rows=((0.0, 2.2, 3.4, 0.62),))
        objs.append(Obj(_box_walls(a, ay0, b, ay1, 0, 4.4, [shop, None, shop, None], np.array([0.84, 0.78, 0.68])), closed=True, layer=2))
    hx, hy = HAMAM
    objs += _domed_box(cam, hx - 11, hy - 7, hx + 11, hy + 7, 7.0, [(hx - 4, hy, 5.0), (hx + 6.5, hy, 3.2)], lit)
    mx, my = MEKTEP
    objs += _domed_box(cam, mx - 6, my - 6, mx + 6, my + 6, 7.5, [(mx, my, 4.8)], lit)
    objs += medrese(cam, *MEDRESE, lit=lit)
    objs += turbe(cam, lit)
    if far:
        for (c, w, d) in ((DARUSSIFA, 36.0, 30.0), (IMARET, 30.0, 26.0)):
            cx, cy = c
            objs += medrese(cam, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, lit=lit)
    return objs


def hippodrome(cam):
    """Atmeydanı: açık zemin şeridi ve üç anıt (Dikilitaş, Yılanlı Sütun, Örme Dikilitaş)."""
    objs = []
    ax, ay = HIPP_DIR
    nx, ny = -ay, ax
    a, b = HIPP_A, HIPP_B
    w0, w1 = 52.0, 40.0
    pts = [(a[0] - nx * w1, a[1] - ny * w1), (b[0] - nx * w1, b[1] - ny * w1), (b[0] + nx * w0, b[1] + ny * w0), (a[0] + nx * w0, a[1] + ny * w0)]
    objs.append(Obj([Face([(p[0], p[1], 0.03) for p in pts], np.array([0.86, 0.82, 0.74]), ink=False)], closed=False, layer=0, sort=False))
    stone = np.array([0.80, 0.72, 0.62])
    ox, oy = OBELISK
    fs = prism([(ox - 3.2, oy - 3.2), (ox + 3.2, oy - 3.2), (ox + 3.2, oy + 3.2), (ox - 3.2, oy + 3.2)], 0, 6.0, STONE_W * 0.92, inkw=0.6)
    granite = np.array([0.78, 0.60, 0.56])
    b0 = [(ox - 1.3, oy - 1.3), (ox + 1.3, oy - 1.3), (ox + 1.3, oy + 1.3), (ox - 1.3, oy + 1.3)]
    b1 = [(ox - 1.0, oy - 1.0), (ox + 1.0, oy - 1.0), (ox + 1.0, oy + 1.0), (ox - 1.0, oy + 1.0)]
    for i in range(4):
        j = (i + 1) % 4
        c_ = granite * (1.0 if i % 2 == 0 else 0.94)
        fs.append(Face([(b0[i][0], b0[i][1], 6.0), (b0[j][0], b0[j][1], 6.0), (b1[j][0], b1[j][1], 24.0), (b1[i][0], b1[i][1], 24.0)], c_, inkw=0.6, two=True))
        fs.append(Face([(b1[i][0], b1[i][1], 24.0), (b1[j][0], b1[j][1], 24.0), (ox, oy, 26.0)], c_, inkw=0.5, two=True))
    objs.append(Obj(fs, closed=False, layer=2, anchor=(ox, oy, 10.0)))
    sx, sy = SERP
    objs.append(Obj([cylinder(cam, (sx, sy, 0), 0.7, -1.0, 5.5, np.array([0.40, 0.42, 0.36]), inkw=0.5)], closed=False, layer=2, anchor=(sx, sy, 3.0)))
    rx, ry = ORME
    fs = prism([(rx - 2.0, ry - 2.0), (rx + 2.0, ry - 2.0), (rx + 2.0, ry + 2.0), (rx - 2.0, ry + 2.0)], 0, 28.0, stone, inkw=0.6)
    fs.append(Face([(rx - 1.6, ry - 1.6, 28.0), (rx + 1.6, ry - 1.6, 28.0), (rx, ry, 31.0)], stone, inkw=0.5, two=True))
    fs.append(Face([(rx + 1.6, ry - 1.6, 28.0), (rx + 1.6, ry + 1.6, 28.0), (rx, ry, 31.0)], stone * 0.94, inkw=0.5, two=True))
    fs.append(Face([(rx + 1.6, ry + 1.6, 28.0), (rx - 1.6, ry + 1.6, 28.0), (rx, ry, 31.0)], stone, inkw=0.5, two=True))
    fs.append(Face([(rx - 1.6, ry + 1.6, 28.0), (rx - 1.6, ry - 1.6, 28.0), (rx, ry, 31.0)], stone * 0.94, inkw=0.5, two=True))
    objs.append(Obj(fs, closed=False, layer=2, anchor=(rx, ry, 12.0)))
    return objs


# ---------- başka bir modeli döndürüp taşıyarak yerleştirme (kameraya dönük parçalar doğru kalsın diye) ----------
class _PosCam:
    def __init__(self, pos):
        self.pos = np.asarray(pos, np.float64)


def place(build, cam, at, rot_deg):
    """build(cam') → [Obj] yerel koordinatta kurulur; z ekseni etrafında rot_deg döndürülüp 'at'a taşınır."""
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    R = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    T = np.array([at[0], at[1], 0.0])
    local = _PosCam(R.T @ (cam.pos - T))
    objs = build(local)
    for ob in objs:
        for fc in ob.faces:
            fc.p = fc.p @ R.T + T
            fc.n = R @ fc.n
            fc.c = R @ fc.c + T
            if fc.mat is not None:
                fn, o, u, v = fc.mat
                fc.mat = (fn, R @ np.asarray(o, np.float64) + T, R @ np.asarray(u, np.float64), R @ np.asarray(v, np.float64))
            if fc.kp is not None:
                kp = list(fc.kp)
                kp[0] = R @ np.asarray(kp[0], np.float64) + T
                kp[1] = R @ np.asarray(kp[1], np.float64)
                kp[2] = R @ np.asarray(kp[2], np.float64)
                kp[3] = R @ np.asarray(kp[3], np.float64)
                fc.kp = tuple(kp)
        ob.anchor = R @ ob.anchor + T
    return objs


def hagia(cam, lit=0.0):
    return place(lambda c: AY.hagia(c, butt=1.0, mins=('sw', 'se', 'ne', 'nw'), lit=lit), cam, AYASOFYA, AYASOFYA_ROT)


# ---------- çevre: evler, ağaçlar, deniz ----------
_RS = np.random.default_rng(1609)
HOUSES = []
TREES = []


def _free(x, y, m=8.0):
    x0, x1, y0, y1 = PRECINCT
    if x0 - m < x < x1 + 46 + m and y0 - 26 - m < y < y1 + 34 + m:   # kuzeyde meydan açık kalır
        return False
    ax, ay = HIPP_DIR
    rx, ry = x - OBELISK[0], y - OBELISK[1]
    along = rx * ax + ry * ay
    across = -rx * ay + ry * ax
    if -250 < along < 165 and -48 - m < across < 58 + m:
        return False
    if math.hypot(x - AYASOFYA[0], y - AYASOFYA[1]) < 78:
        return False
    for c in (DARUSSIFA, IMARET):
        if math.hypot(x - c[0], y - c[1]) < 34:
            return False
    return True


while len(HOUSES) < 330:
    a = _RS.uniform(0, 2 * math.pi)
    rr = 80 + 380 * _RS.random() ** 1.3
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if y < -330 or not _free(x, y):
        continue
    HOUSES.append((x, y, _RS.uniform(8, 14), _RS.uniform(8, 13), _RS.uniform(7, 13), _RS.uniform(-20, 20), _RS.integers(0, 3)))
while len(TREES) < 60:
    x, y = _RS.uniform(-140, 160), _RS.uniform(-120, 200)
    if _free(x, y, 3.0) or (abs(x) > 34 and -56 < y < 98 and PRECINCT[0] + 3 < x < PRECINCT[1] - 3):
        TREES.append((x, y, _RS.uniform(12, 20), _RS.integers(0, 9)))


def surroundings(cam, far=560.0, near=45.0):
    from sb.aqsa import cypress
    objs = []
    for (x, y, w, d, h, rot, k) in HOUSES:
        P = np.array([x, y, h / 2])
        dist = np.linalg.norm(P - cam.pos)
        if cam.depth(P) < 2 or dist > far or dist < near:
            continue
        xy, z = cam.proj(P[None])
        if not (-300 < xy[0, 0] < cam.W + 300 and -300 < xy[0, 1] < cam.H + 400):
            continue
        col = ((0.88, 0.84, 0.76), (0.80, 0.64, 0.52), (0.72, 0.56, 0.46))[k]
        objs.append(house(x, y, w, d, h, rot, col, old=True))
    for (x, y, h, k) in TREES:
        P = np.array([x, y, h / 2])
        if cam.depth(P) < 2 or np.linalg.norm(P - cam.pos) < near * 0.6:
            continue
        xy, z = cam.proj(P[None])
        if not (-200 < xy[0, 0] < cam.W + 200 and -200 < xy[0, 1] < cam.H + 300):
            continue
        if k % 3 == 0:
            objs += plane_tree(cam, x, y, h, seed=int(k))
        else:
            objs.append(cypress(cam, x, y, h * 0.8))
    return objs


def sea(y0=-330.0):
    return Obj([Face([(-1600, y0, -2.5), (1600, y0, -2.5), (1600, -3000, -2.5), (-1600, -3000, -2.5)], np.array([0.40, 0.52, 0.58]), ink=False)],
               closed=False, layer=0, sort=False)


# ---------- su kemeri (su nâzırlığı sahnesi) ----------
def aqueduct(cam, x0=-150.0, x1=150.0, y=0.0, h1=15.0, h2=10.0, lit=0.0, flow=0.0):
    """İki katlı kemerli su kemeri: alt kat geniş kemerler, üst kat daha sık; üstte su yolu."""
    objs = []
    col = np.array([0.86, 0.80, 0.70])
    lower = parch_fn(col, bay=12.0, rows=((0.0, 9.0, 13.0, 0.62),), band=h1 - 0.6)
    upper = parch_fn(col, bay=6.0, rows=((h1 + 0.8, h1 + 5.6, h1 + 8.4, 0.58),), band=h1 + h2 - 0.6)
    for (fn, z0, z1, th) in ((lower, 0.0, h1, 4.2), (upper, h1, h1 + h2, 3.4)):
        base = [(x0, y - th / 2), (x1, y - th / 2), (x1, y + th / 2), (x0, y + th / 2)]
        fs = []
        for i in range(4):
            a, b = base[i], base[(i + 1) % 4]
            o, u, v = frame_uv(a, b)
            o = np.array([o[0], o[1], 0.0])
            fs.append(Face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col,
                           mat=(fn, o, u, v) if i in (0, 2) else None, inkw=0.7))
        fs.append(Face([(p[0], p[1], z1) for p in base], col * 1.04, inkw=0.6))
        objs.append(Obj(fs, closed=True, layer=2))
    # su yolu: üstte açık kanal; akış parıltısı (flow: zaman)
    zc = h1 + h2 + 0.05

    def water_fn(u, v, P, flow=flow):
        n = len(u)
        w = np.repeat(np.array([0.34, 0.54, 0.64])[None], n, 0)
        s = 0.5 + 0.5 * np.sin(u * 0.9 - flow * 6.0 + np.sin(v * 3.0) * 0.8)
        return w * (0.85 + 0.3 * s[:, None] ** 4)
    a, b = (x0, y - 0.8), (x1, y - 0.8)
    o, u, v = frame_uv(a, b)
    wf = Face([(x0, y - 0.8, zc), (x1, y - 0.8, zc), (x1, y + 0.8, zc), (x0, y + 0.8, zc)], np.array([0.34, 0.54, 0.64]),
              mat=(water_fn, np.array([x0, y - 0.8, zc]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])), ink=False, two=True)
    objs.append(Obj([wf], closed=False, layer=3, anchor=(0.0, y, zc)))
    return objs
