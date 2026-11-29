# Ayasofya modelleri: gerçek 3B kubbe ağı (doğu yarısı çökebilir, yüksekliği değişebilir; kaburga ve pencere dizisi),
# doğu ve batı yarım kubbeleri, eksedralar, kuzey ve güney timpan duvarları, dört baskı kulesi, apsis, nartekslar,
# Sinan'ın payandaları, dört minare (güneybatı tuğla: büyük ihtimalle II. Bayezid; güneydoğu yivli: büyük ihtimalle Sinan;
# kuzeydekiler III. Murad), ilk ahşap minare. Ölçüler TDV "Ayasofya" maddesine göre yaklaşık (kubbe çapı ≈ 31-33 m,
# 562'de ≈ 6,25 m yükseltildi); temsilî çizim. Dünya: x doğu (apsis), y kuzey; kubbenin ortası başlangıçta.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise

PLASTER = np.array([0.88, 0.68, 0.56])     # dış sıva (pembe-toprak)
PLASTER_D = np.array([0.80, 0.60, 0.50])
LEAD = np.array([0.60, 0.62, 0.66])
SHADE = np.array([0.24, 0.18, 0.16])
STONE = np.array([0.90, 0.86, 0.78])
BRICK = np.array([0.72, 0.44, 0.34])
R_DOME = 16.0
Z_SPRING = 41.0     # kubbe eteği


def wall_fn(base=PLASTER, bay=4.6, rows=((6.0, 9.6), (15.0, 18.6)), w=0.34, lit=0.0):
    base = np.asarray(base)

    def fn(u, v, P):
        uu = (u % bay) / bay
        ax = np.abs(uu - 0.5) * 2
        hole = np.zeros(len(u), bool)
        for (z0, z1) in rows:
            top = z1 - (z1 - z0) * 0.22 * (1 - np.sqrt(np.clip(1 - (ax / w) ** 2, 0, 1)))
            hole |= (ax < w) & (v > z0) & (v < top)
        n = vnoise(u, v, 2.2, 9)
        alb = base[None] * (0.9 + 0.14 * n)[:, None]
        if lit > 0:
            col = np.where(hole[:, None], np.array([1.0, 0.82, 0.48])[None], alb)
            return col, (hole * lit).astype(np.float64)
        return np.where(hole[:, None], SHADE[None], alb)
    return fn


def _box(x0, y0, x1, y1, z0, z1, fn, col, top=True):
    base = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    fs = []
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        o = np.array([o[0], o[1], z0])
        fs.append(Face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col,
                       mat=(fn, o, u, v) if fn is not None else None, inkw=0.7))
    if top:
        fs.append(Face([(p[0], p[1], z1) for p in base], LEAD * 0.98, inkw=0.6))
    return fs


def dome_mesh(rise=14.6, R=R_DOME, z0=Z_SPRING, missing=0.0, cx=0.0, cy=0.0, nlat=7, nlon=40, col=LEAD, lit=0.0):
    """Gerçek kubbe ağı: rise = kubbe yüksekliği; missing: 0..1 doğu yarısının çöken payı (dış halkadan içe)."""
    fs = []
    lat = np.linspace(0, math.pi / 2, nlat + 1)
    lon = np.linspace(0, 2 * math.pi, nlon + 1)
    hr = rise / R
    for i in range(nlat):
        for j in range(nlon):
            a0, a1 = lat[i], lat[i + 1]
            b0, b1 = lon[j], lon[j + 1]
            bm = (b0 + b1) / 2
            if missing > 0 and math.cos(bm) > 0.15:
                # doğu tarafı: tepeden başlayıp aşağı doğru çöker
                if (i + 1) / nlat > 1 - missing * 1.05:
                    continue
            pts = []
            for (a, b) in ((a0, b0), (a0, b1), (a1, b1), (a1, b0)):
                rr = R * math.cos(a)
                pts.append((cx + rr * math.cos(b), cy + rr * math.sin(b), z0 + R * hr * math.sin(a)))
            rib = (j % 2 == 0)
            c = col * (0.97 if rib else 1.02)
            fs.append(Face(pts, c, ink=False, two=True))
    # pencere halkası (etek): kırk pencere
    for j in range(nlon):
        b = (j + 0.5) / nlon * 2 * math.pi
        if missing > 0.3 and math.cos(b) > 0.15:
            continue
        w = 0.32 * 2 * math.pi / nlon
        p0 = (cx + R * 1.003 * math.cos(b - w), cy + R * 1.003 * math.sin(b - w))
        p1 = (cx + R * 1.003 * math.cos(b + w), cy + R * 1.003 * math.sin(b + w))
        colw = np.array([1.0, 0.82, 0.48]) if lit > 0 else SHADE
        fs.append(Face([(p0[0], p0[1], z0 + 0.4), (p1[0], p1[1], z0 + 0.4), (p1[0], p1[1], z0 + 1.9), (p0[0], p0[1], z0 + 1.9)],
                       colw, ink=False, two=True, emit=lit))
    return Obj(fs, closed=False, sort=True, layer=4, anchor=(cx, cy, z0 + rise * 0.4))


def half_dome(cx, cy, R, z0, rise, facing, col=LEAD, nlat=5, nlon=12):
    """Yarım kubbe: 'facing' yönüne (radyan) açılan çeyrek küre."""
    fs = []
    lat = np.linspace(0, math.pi / 2, nlat + 1)
    lon = np.linspace(facing - math.pi / 2, facing + math.pi / 2, nlon + 1)
    hr = rise / R
    for i in range(nlat):
        for j in range(nlon):
            pts = []
            for (a, b) in ((lat[i], lon[j]), (lat[i], lon[j + 1]), (lat[i + 1], lon[j + 1]), (lat[i + 1], lon[j])):
                rr = R * math.cos(a)
                pts.append((cx + rr * math.cos(b), cy + rr * math.sin(b), z0 + R * hr * math.sin(a)))
            fs.append(Face(pts, col * (0.97 + 0.04 * (j % 2)), ink=False, two=True))
    return Obj(fs, closed=False, sort=True, layer=3, anchor=(cx + math.cos(facing) * R * 0.4, cy + math.sin(facing) * R * 0.4, z0 + rise * 0.4))


def body(cam, lit=0.0):
    """Gövde: yan neflerin damı, kuzey ve güney timpan duvarları, baskı kuleleri, apsis, nartekslar."""
    objs = []
    wf = wall_fn(lit=lit)
    objs.append(Obj(_box(-36.0, -34.0, 36.0, 34.0, 0, 24.0, wf, PLASTER), closed=True, layer=2))
    # nartekslar (batı)
    objs.append(Obj(_box(-50.0, -32.0, -36.0, 32.0, 0, 17.0, wall_fn(PLASTER_D, bay=4.0, rows=((5.0, 8.4),), lit=lit), PLASTER_D), closed=True, layer=2))
    # apsis (doğu): yarım silindir ve yarım kubbe
    objs.append(Obj([cylinder(cam, (40.0, 0.0, 0), 8.0, 0, 21.0, PLASTER * 0.98, inkw=0.7)], closed=False, layer=2, anchor=(40.0, 0.0, 10.0)))
    objs.append(half_dome(36.0, 0.0, 8.0, 21.0, 6.0, 0.0))
    # merkez kare: timpan duvarları (kuzey ve güney), kubbe eteğine kadar
    tf = wall_fn(PLASTER, bay=3.2, rows=((28.0, 33.0), (34.5, 38.5)), w=0.3, lit=lit)
    for y0, y1 in ((-17.5, -15.5), (15.5, 17.5)):
        objs.append(Obj(_box(-16.0, y0, 16.0, y1, 0, Z_SPRING, tf, PLASTER), closed=True, layer=3))
    # baskı kuleleri
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = (sx * 13.0, sx * 21.0) if sx > 0 else (sx * 21.0, sx * 13.0)
            y0, y1 = (sy * 17.5, sy * 35.0) if sy > 0 else (sy * 35.0, sy * 17.5)
            objs.append(Obj(_box(x0, y0, x1, y1, 0, 39.0, wall_fn(PLASTER_D, bay=3.0, rows=((26.0, 30.0),), w=0.26, lit=lit), PLASTER_D),
                            closed=True, layer=3))
    # doğu ve batı yarım kubbeleri, eksedralar
    objs.append(half_dome(16.0, 0.0, 16.0, 28.0, 10.0, 0.0))
    objs.append(half_dome(-16.0, 0.0, 16.0, 28.0, 10.0, math.pi))
    for (cx, cy, f) in ((27.0, 10.0, 0.6), (27.0, -10.0, -0.6), (-27.0, 10.0, math.pi - 0.6), (-27.0, -10.0, math.pi + 0.6)):
        objs.append(half_dome(cx, cy, 6.0, 24.0, 5.0, f))
    return objs


def buttresses(grow=1.0, hl=0.0):
    """Dış payandalar (Sinan, II. Selim dönemi): eğik yüzlü dayanaklar; hl: vurgu (sıcak renk)."""
    objs = []
    col = PLASTER_D * (1 - 0.35 * hl) + np.array([0.96, 0.74, 0.40]) * 0.35 * hl
    spots = [(-36.0, -24.0, -1, 0), (-36.0, 24.0, -1, 0), (36.0, -26.0, 1, 0), (36.0, 26.0, 1, 0), (-26.0, -34.0, 0, -1), (26.0, -34.0, 0, -1),
             (-26.0, 34.0, 0, 1), (26.0, 34.0, 0, 1), (0.0, -34.0, 0, -1), (0.0, 34.0, 0, 1)]
    for (x, y, nx, ny) in spots:
        h = 20.0 * grow
        if h < 0.5:
            continue
        d = 7.0 * grow
        w = 3.0
        tx, ty = -ny, nx
        a0 = (x + tx * w, y + ty * w); a1 = (x - tx * w, y - ty * w)
        b0 = (a0[0] + nx * d, a0[1] + ny * d); b1 = (a1[0] + nx * d, a1[1] + ny * d)
        pts_top0 = (a0[0], a0[1], h); pts_top1 = (a1[0], a1[1], h)
        fs = [Face([(b0[0], b0[1], 0), (b1[0], b1[1], 0), (a1[0], a1[1], h * 0.98), (a0[0], a0[1], h * 0.98)], col, inkw=0.7, two=True),
              Face([(a0[0], a0[1], 0), (b0[0], b0[1], 0), pts_top0], col * 0.92, inkw=0.7, two=True),
              Face([(a1[0], a1[1], 0), (b1[0], b1[1], 0), pts_top1], col * 0.92, inkw=0.7, two=True)]
        objs.append(Obj(fs, closed=False, layer=3, anchor=((x + b0[0]) / 2, (y + b0[1]) / 2, h / 3)))
    return objs


def minaret_k(cam, x, y, Hm, col, R=1.8, balconies=(0.68,), base_h=10.0, flute=False, cap=LEAD, grow=1.0):
    """Minare: kare kaide, gövde, şerefeler, kurşun külah (grow: 0..1 yükselme)."""
    Hg = Hm * grow
    if Hg < 1.0:
        return None
    fs = prism([(x - R * 1.4, y - R * 1.4), (x + R * 1.4, y - R * 1.4), (x + R * 1.4, y + R * 1.4), (x - R * 1.4, y + R * 1.4)], 0,
               min(base_h, Hg), col * 0.96, inkw=0.7)
    if Hg > base_h:
        top = Hg * 0.86
        fs.append(cylinder(cam, (x, y, 0), R, base_h, max(base_h + 0.5, top), col * (0.97 if flute else 1.0), inkw=0.7))
        for b in balconies:
            zb = Hm * b
            if zb < top:
                fs.append(cylinder(cam, (x, y, 0), R * 1.45, zb, zb + 1.0, col * 1.06, inkw=0.6))
        if grow > 0.98:
            fs.append(cone(cam, (x, y, 0), R * 1.05, top, Hm, cap, inkw=0.6))
            fs.append(cylinder(cam, (x, y, 0), 0.08, Hm, Hm + 2.0, np.array([0.80, 0.64, 0.28]), inkw=0.4))
    return Obj(fs, closed=False, sort=False, layer=4, anchor=(x, y, Hg * 0.4))


MIN_POS = {'sw': (-46.0, -36.0), 'se': (34.0, -38.0), 'ne': (34.0, 38.0), 'nw': (-46.0, 36.0)}


def minarets(cam, which=('sw', 'se', 'ne', 'nw'), grow=None):
    grow = grow or {}
    out = []
    spec = {'sw': (54.0, BRICK, 2.3, (0.72,), False), 'se': (58.0, STONE, 1.7, (0.74,), True),
            'ne': (60.0, STONE, 1.9, (0.62, 0.8), False), 'nw': (60.0, STONE, 1.9, (0.62, 0.8), False)}
    for k in which:
        Hm, col, R, bal, fl = spec[k]
        x, y = MIN_POS[k]
        o = minaret_k(cam, x, y, Hm, col, R=R, balconies=bal, flute=fl, grow=grow.get(k, 1.0))
        if o is not None:
            out.append(o)
    return out


def wooden_minaret(cam):
    """İlk minare: batı yarım kubbesinin yanındaki güney baskı kulesinin üstünde ahşap (temsilî)."""
    x, y = -17.0, -26.0
    wood = np.array([0.56, 0.40, 0.26])
    fs = [cylinder(cam, (x, y, 0), 1.2, 39.0, 49.0, wood, inkw=0.6), cylinder(cam, (x, y, 0), 1.8, 46.0, 46.8, wood * 1.1, inkw=0.5),
          cone(cam, (x, y, 0), 1.4, 49.0, 53.0, LEAD, inkw=0.5)]
    return Obj(fs, closed=False, sort=False, layer=5, anchor=(x, y, 46.0))


def basilica(cam, burn=0.0):
    """İlk kiliseler (temsilî): ahşap çatılı bazilika."""
    col = np.array([0.82, 0.74, 0.64]) * (1 - 0.45 * burn)
    roof = np.array([0.56, 0.36, 0.26]) * (1 - 0.6 * burn)
    fs = _box(-40.0, -18.0, 40.0, 18.0, 0, 16.0, wall_fn(col, bay=5.0, rows=((8.0, 12.0),)), col, top=False)
    fs.append(Face([(-40, -18, 16), (40, -18, 16), (40, 0, 24), (-40, 0, 24)], roof, inkw=0.7, two=True))
    fs.append(Face([(-40, 18, 16), (40, 18, 16), (40, 0, 24), (-40, 0, 24)], roof * 0.95, inkw=0.7, two=True))
    fs.append(Face([(-40, -18, 16), (-40, 18, 16), (-40, 0, 24)], col, inkw=0.7, two=True))
    fs.append(Face([(40, -18, 16), (40, 18, 16), (40, 0, 24)], col, inkw=0.7, two=True))
    return [Obj(fs, closed=False, layer=2, anchor=(0, 0, 12))]


def hagia(cam, rise=14.6, missing=0.0, mins=None, butt=1.0, butt_hl=0.0, lit=0.0, wooden=False, mgrow=None):
    objs = body(cam, lit=lit) + [dome_mesh(rise=rise, missing=missing, lit=lit)]
    if butt > 0.01:
        objs += buttresses(butt, butt_hl)
    if mins:
        objs += minarets(cam, mins, mgrow)
    if wooden:
        objs.append(wooden_minaret(cam))
    return objs
