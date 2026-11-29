# Şam Emevî Camii (Emeviyye) ve öncesi: Roma tapınak alanı, Aziz Yohannes (Hz. Yahyâ) Kilisesi, Velîd'in camisi.
# Ölçüler TDV "Emeviyye Camii"ye göre yaklaşık (ibadet mekânı 136 × 37 m, avlu 122,5 × 50 m); temsilî çizim.
# Dünya: x doğu, y kuzey; başlangıç alanın ortası. Kıble güneyde. Güney duvarın iki ucundaki Roma kuleleri minare kaidesi.
import math
import numpy as np
from .geo import Face, Obj, prism, box
from .models import cylinder, cone, dome, arcade

OUT = (-78.0, 78.0, -50.0, 50.0)
HALL = (-68.0, 68.0, -48.0, -11.0)
COURT = (-61.0, 61.0, -11.0, 39.0)
TOWERS = {'sw': (-74.0, -46.0), 'se': (74.0, -46.0), 'nw': (-74.0, 46.0), 'ne': (74.0, 46.0)}
NESR = (0.0, -29.5)
HAZNE = (-46.0, 22.0)
SHRINE = (17.0, -30.0)
ROMAN = np.array([0.70, 0.62, 0.50])
STONE_D = np.array([0.80, 0.76, 0.68])
ROOF = np.array([0.52, 0.55, 0.58])
MARBLE = np.array([0.84, 0.82, 0.78])
GOLD_M = np.array([0.82, 0.68, 0.36])
DOME_L = np.array([0.56, 0.60, 0.64])


def wall_box(x0, y0, x1, y1, h, col, inkw=0.7):
    return box(x0, y0, 0.0, x1, y1, h, col, inkw=inkw)


def outer_walls(h=13.0, col=STONE_D, skip=()):
    x0, x1, y0, y1 = OUT
    t = 2.0
    sides = {'s': (x0, y0, x1, y0 + t), 'n': (x0, y1 - t, x1, y1), 'w': (x0, y0, x0 + t, y1), 'e': (x1 - t, y0, x1, y1)}
    objs = []
    for k, (a, b, c, d) in sides.items():
        if k in skip:
            continue
        objs.append(Obj(wall_box(a, b, c, d, h, col), closed=True, layer=1.2))
    return objs


def tower(key, h=24.0, col=ROMAN, glow=0.0):
    x, y = TOWERS[key]
    c = col * (1 + 0.25 * glow)
    fs = box(x - 4.5, y - 4.5, 0.0, x + 4.5, y + 4.5, h, c, inkw=0.9, emit=0.25 * glow)
    return Obj(fs, closed=True, layer=1.4, anchor=(x, y, h / 2))


def gable(x0, x1, y0, y1, z0, rise, col, along='x', alpha=1.0):
    """Beşik çatı: along='x' ise mahya x yönünde."""
    if along == 'x':
        ym = (y0 + y1) / 2
        fs = [Face([(x0, y0, z0), (x1, y0, z0), (x1, ym, z0 + rise), (x0, ym, z0 + rise)], col * 0.92, alpha=alpha, inkw=0.6),
              Face([(x1, y1, z0), (x0, y1, z0), (x0, ym, z0 + rise), (x1, ym, z0 + rise)], col * 1.06, alpha=alpha, inkw=0.6),
              Face([(x0, y1, z0), (x0, y0, z0), (x0, ym, z0 + rise)], col * 0.85, two=True, alpha=alpha, inkw=0.6),
              Face([(x1, y0, z0), (x1, y1, z0), (x1, ym, z0 + rise)], col * 0.85, two=True, alpha=alpha, inkw=0.6)]
    else:
        xm = (x0 + x1) / 2
        fs = [Face([(x0, y1, z0), (x0, y0, z0), (xm, y0, z0 + rise), (xm, y1, z0 + rise)], col * 0.92, alpha=alpha, inkw=0.6),
              Face([(x1, y0, z0), (x1, y1, z0), (xm, y1, z0 + rise), (xm, y0, z0 + rise)], col * 1.06, alpha=alpha, inkw=0.6),
              Face([(x0, y0, z0), (x1, y0, z0), (xm, y0, z0 + rise)], col * 0.85, two=True, alpha=alpha, inkw=0.6),
              Face([(x1, y1, z0), (x0, y1, z0), (xm, y1, z0 + rise)], col * 0.85, two=True, alpha=alpha, inkw=0.6)]
    return fs


def prayer_hall(cam, grow=1.0, dome_on=True, roof_col=ROOF):
    """İbadet mekânı: üç enine nef (beşik çatı), ortada yüksek dikey nef ve Kubbetü'n-nesr."""
    x0, x1, y0, y1 = HALL
    hz = 12.0 * grow
    objs = [Obj(box(x0, y0, 0.0, x1, y1, hz, STONE_D, inkw=0.7), closed=True, layer=2, anchor=((x0 + x1) / 2, (y0 + y1) / 2, hz / 2))]
    if grow < 0.98:
        return objs
    dy = (y1 - y0) / 3
    for k in range(3):
        objs.append(Obj(gable(x0, x1, y0 + k * dy, y0 + (k + 1) * dy, hz, 4.2, roof_col), closed=False, layer=2.2,
                        anchor=(0, y0 + (k + 0.5) * dy, hz + 2)))
    tx0, tx1 = -8.0, 8.0
    objs.append(Obj(box(tx0, y0, 0.0, tx1, y1 + 0.6, 18.0, STONE_D * 1.03, inkw=0.7), closed=True, layer=2.4, anchor=(0, (y0 + y1) / 2, 9)))
    objs.append(Obj(gable(tx0, tx1, y0, y1 + 0.6, 18.0, 5.5, roof_col, along='y'), closed=False, layer=2.5, anchor=(0, (y0 + y1) / 2, 20)))
    # avluya bakan dikey nef cephesi: üç kemerli kapı ve üstte mozaikli alın
    fy = y1 + 0.62
    fs = [Face([(tx0 + 1.0, fy, 13.0), (tx1 - 1.0, fy, 13.0), (tx1 - 1.0, fy, 17.4), (tx0 + 1.0, fy, 17.4)], GOLD_M, emit=0.12, inkw=0.5)]
    for k in range(3):
        xc = tx0 + 16.0 * (k + 0.5) / 3
        fs.append(Face([(xc - 1.9, fy, 0.0), (xc + 1.9, fy, 0.0), (xc + 1.9, fy, 8.0), (xc, fy, 10.2), (xc - 1.9, fy, 8.0)],
                       np.array([0.22, 0.18, 0.15]), inkw=0.6))
    objs.append(Obj(fs, closed=False, layer=2.6, anchor=(0, fy + 0.2, 8)))
    if dome_on:
        cx, cy = NESR
        oc = [(cx + 7.4 * math.cos(math.pi / 8 + k * math.pi / 4), cy + 7.4 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        drum = prism(oc, 18.0, 26.0, STONE_D * 1.05, inkw=0.7)
        objs.append(Obj(drum, closed=True, layer=2.7, anchor=(cx, cy, 22)))
        objs.append(Obj([dome(cam, (cx, cy, 26.0), 7.2, DOME_L, hr=1.15, point=0.1)], closed=False, sort=False, layer=2.8, anchor=(cx, cy, 30)))
    return objs


def court(cam, grow=1.0):
    """Avlu: zemin, üç yanda iki katlı revak, hazine kubbesi, şadırvan."""
    x0, x1, y0, y1 = COURT
    objs = [Obj([Face([(x0, y0, 0.05), (x1, y0, 0.05), (x1, y1, 0.05), (x0, y1, 0.05)], MARBLE, inkw=0.4)], closed=False, layer=0.8)]
    if grow < 0.5:
        return objs
    for (p0, p1, inw, bays) in (((x0, y1), (x1, y1), (0, -1), 24), ((x1, y1), (x1, y0), (-1, 0), 9), ((x0, y0), (x0, y1), (1, 0), 9)):
        fs, _ = arcade(p0, p1, inw, bays, depth=9.0, h=6.6, top=10.5, col=STONE_D, rows=1)
        objs.append(Obj(fs, closed=False, layer=1.6, sort=False, anchor=((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 5)))
    fs, _ = arcade((x1 + 7, y0 - 0.2), (x0 - 7, y0 - 0.2), (0, 1), 26, depth=1.0, h=7.0, top=11.4, col=STONE_D * 1.02, rows=1)
    objs.append(Obj(fs, closed=False, layer=2.05, sort=False, anchor=(0, y0, 5)))
    hx, hy = HAZNE
    cols = [cylinder(cam, (hx + 2.6 * math.cos(k * math.pi / 4), hy + 2.6 * math.sin(k * math.pi / 4), 0), 0.28, 0.0, 5.2, MARBLE, inkw=0.4)
            for k in range(8)]
    oc = [(hx + 3.0 * math.cos(math.pi / 8 + k * math.pi / 4), hy + 3.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    body = prism(oc, 5.2, 8.6, GOLD_M * 0.95, inkw=0.6)
    objs.append(Obj(cols, closed=False, sort=False, layer=1.9, anchor=(hx, hy, 2.6)))
    objs.append(Obj(body + [dome(cam, (hx, hy, 8.6), 2.8, DOME_L, hr=0.9)], closed=False, sort=False, layer=1.95, anchor=(hx, hy, 8)))
    return objs


def minaret_west(cam, glow=0.0):
    """Batı minaresi (Kayıtbay, 1488): Roma kulesi üstünde sekizgen gövde, şerefeler."""
    x, y = TOWERS['sw']
    c = (x, y, 0)
    fs = [cylinder(cam, c, 2.6, 24.0, 44.0, STONE_D), cylinder(cam, c, 3.5, 44.0, 45.4, STONE_D * 1.08),
          cylinder(cam, c, 2.1, 45.4, 56.0, STONE_D * 1.02), cylinder(cam, c, 3.0, 56.0, 57.2, STONE_D * 1.08),
          cylinder(cam, c, 1.4, 57.2, 62.0, STONE_D), dome(cam, (x, y, 62.0), 1.5, DOME_L, hr=1.4, point=0.2)]
    return [tower('sw', glow=glow), Obj(fs, closed=False, sort=False, layer=1.5, anchor=(x, y, 40))]


def minaret_isa(cam, glow=0.0, hl=0.0):
    """Îsâ Minaresi: doğudaki Roma kulesi üstünde kare gövde, iğne külah."""
    x, y = TOWERS['se']
    col = STONE_D * (1 + 0.18 * hl)
    fs = box(x - 2.8, y - 2.8, 24.0, x + 2.8, y + 2.8, 58.0, col, inkw=0.8, emit=0.15 * hl)
    fs += box(x - 3.6, y - 3.6, 58.0, x + 3.6, y + 3.6, 59.4, col * 1.08, inkw=0.6)
    top = [cylinder(cam, (x, y, 0), 1.9, 59.4, 66.0, col), cylinder(cam, (x, y, 0), 2.6, 66.0, 67.0, col * 1.08),
           cone(cam, (x, y, 0), 1.6, 67.0, 77.0, DOME_L * 0.95)]
    return [tower('se', glow=glow), Obj(fs, closed=True, layer=1.5, anchor=(x, y, 40)),
            Obj(top, closed=False, sort=False, layer=1.55, anchor=(x, y, 68))]


def minaret_arus(cam):
    """Gelin (Arûs) Minaresi: kuzey revak üstünde, kare gövde."""
    x, y = 0.0, 47.5
    fs = box(x - 2.4, y - 2.4, 0.0, x + 2.4, y + 2.4, 34.0, STONE_D, inkw=0.8)
    top = [cylinder(cam, (x, y, 0), 1.7, 34.0, 39.0, STONE_D * 1.04), cylinder(cam, (x, y, 0), 2.3, 39.0, 39.8, STONE_D * 1.1),
           dome(cam, (x, y, 39.8), 1.4, DOME_L, hr=1.5, point=0.25)]
    return [Obj(fs, closed=True, layer=1.5, anchor=(x, y, 17)), Obj(top, closed=False, sort=False, layer=1.55, anchor=(x, y, 38))]


def roman_temple(cam, ruin=0.0):
    """Jüpiter tapınağı: avluyu çevreleyen sütunlu revak ve ortada tapınak (cella). ruin: yıkıntı (0..1)."""
    objs = []
    x0, x1, y0, y1 = OUT
    cols = []
    for k in range(26):
        for (yy, sgn) in ((y0 + 6, 1), (y1 - 6, -1)):
            xx = x0 + 6 + (x1 - x0 - 12) * k / 25
            if ruin > 0 and (k * 7 + (sgn > 0)) % 5 == 0:
                continue
            hh = 9.0 * (1 - 0.6 * ruin * ((k * 3) % 4 == 0))
            cols.append(cylinder(cam, (xx, yy, 0), 0.45, 0.0, hh, ROMAN * 1.08, inkw=0.4))
    objs.append(Obj(cols, closed=False, sort=False, layer=1.3, anchor=(0, 0, 4)))
    cx0, cx1, cy0, cy1 = -14.0, 14.0, -12.0, 22.0
    hgt = 16.0 * (1 - 0.55 * ruin)
    objs.append(Obj(box(cx0, cy0, 0.0, cx1, cy1, hgt, ROMAN, inkw=0.8), closed=True, layer=2, anchor=(0, (cy0 + cy1) / 2, hgt / 2)))
    if ruin < 0.5:
        objs.append(Obj(gable(cx0 - 0.5, cx1 + 0.5, cy0 - 0.5, cy1 + 0.5, hgt, 4.0, ROMAN * 0.9, along='y'), closed=False, layer=2.2,
                        anchor=(0, (cy0 + cy1) / 2, hgt + 2)))
    front = [cylinder(cam, (cx0 + 2 + k * 4.8, cy0 - 3.0, 0), 0.7, 0.0, hgt * (1 - 0.4 * ruin * (k % 2)), ROMAN * 1.1, inkw=0.4)
             for k in range(6)]
    objs.append(Obj(front, closed=False, sort=False, layer=2.1, anchor=(0, cy0 - 3, 7)))
    return objs


def basilica(cam, alpha=1.0):
    """Aziz Yohannes Kilisesi: tapınak yıkıntılarının batısında beşik çatılı bazilika, doğu ucunda apsis."""
    x0, x1, y0, y1 = -64.0, -24.0, -14.0, 8.0
    objs = [Obj(box(x0, y0, 0.0, x1, y1, 12.0, np.array([0.82, 0.78, 0.70]), alpha=alpha, inkw=0.7), closed=True, layer=2,
                anchor=((x0 + x1) / 2, (y0 + y1) / 2, 6)),
            Obj(gable(x0, x1, y0, y1, 12.0, 5.0, np.array([0.62, 0.44, 0.36]), alpha=alpha), closed=False, layer=2.2,
                anchor=((x0 + x1) / 2, (y0 + y1) / 2, 14))]
    objs.append(Obj([cylinder(cam, (x1, (y0 + y1) / 2, 0), 7.0, 0.0, 10.0, np.array([0.80, 0.76, 0.68]), inkw=0.6),
                     dome(cam, (x1, (y0 + y1) / 2, 10.0), 7.0, np.array([0.62, 0.44, 0.36]), hr=0.6)], closed=False, sort=False, layer=2.1,
                    anchor=(x1 + 3, (y0 + y1) / 2, 6)))
    return objs


_R = np.random.default_rng(17)
CITY = []
for _k in range(220):
    a = _R.uniform(0, 2 * math.pi)
    rr = _R.uniform(105, 330)
    x, y = math.cos(a) * rr * 1.1, math.sin(a) * rr * 0.9
    if OUT[0] - 12 < x < OUT[1] + 12 and OUT[2] - 12 < y < OUT[3] + 12:
        continue
    CITY.append((x, y, _R.uniform(9, 18), _R.uniform(8, 15), _R.uniform(6, 13), _R.uniform(-12, 12)))
