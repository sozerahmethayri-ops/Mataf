# Kayrevan Ulu Camii (Sîdî Ukbe Camii), temsilî model. Ölçüler TDV İslâm Ansiklopedisi "Sîdî Ukbe Camii" maddesine göre şematik:
# harim 70 × 45,70 m, yedi kemer gözlü, mihraba dik on yedi nef; daha geniş orta nef aynı genişlikte kıbleye paralel bir nefle kesilir,
# bu iki nef çatı hizasından yükseltilmiştir. Mihrap önünde ve avluya bakan uçta birer kubbe: dıştan her yüzü üçer at nalı kemerli
# kare alt yapı, kasnak, yivli kubbe. Harimin önünde iki sıra kemerli son cemaat yeri; avlu çifte revaklı. Minare avluda mihrap
# ekseninde: 10,67 m kenarlı kare kaide, üç kademe, 31,5 m; 19 m'lik alt kısım 724 genişletmesinden; ikinci kademe 5 m, yüzlerinde
# üçer at nalı niş; kademeler dendanlı; üstte yivli kubbe. Avluda su kuyuları ve beş basamaklı güneş saati (1842).
# Duvarlar güneyden kuzeye daralır, payandalıdır (dıştan kale görünümü); yan cephelerde sekiz kapı.
# Cami Medine'yi çevreleyen surların kuzeydoğu köşesinde.
# Eksen: x doğu, y kuzey, z yukarı. Kıble güneyde (-y).
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, vnoise
from .kurtuba import _face, COL_PAL

HX = 35.0                                   # harimin iç yarı genişliği (70 m)
YQ = -45.7                                  # kıble duvarının iç yüzü (harim derinliği 45,70 m)
NAVE_C = 6.4                                # orta nef ve kıbleye paralel nef
NAVE = (HX - NAVE_C / 2) / 8                # öteki on altı nef (≈ 3,98 m)
XL = [NAVE_C / 2 + NAVE * k for k in range(8)]
COL_X = sorted([-x for x in XL] + XL)       # on altı sütun hattı
Y_TR = YQ + NAVE_C                          # kıbleye paralel nefin kuzey kenarı
BAYD = -Y_TR / 6
COL_Y = [Y_TR + BAYD * k for k in range(6)]   # yedi kemer gözü: kıbleye paralel nef + altı göz
NAVE_CX = [0.0] + [s * (NAVE_C / 2 + NAVE * (k + 0.5)) for k in range(8) for s in (-1, 1)]
Z_ROOF, Z_RAISE, Z_WALL, Z_CW, Z_POR = 9.4, 11.6, 10.4, 8.6, 7.4
Z_CI, Z_CC = 9.0, 11.0                      # iç tavanlar: yan nefler, orta ve paralel nef
T_W = 1.9
Y_POR_S = 5.6                               # son cemaat yerinin avluya bakan kemer dizisi
Y_POR_N = 70.1                              # kuzey revakının avluya bakan kemer dizisi
POR_D = 8.0                                 # yan revakların derinliği (çifte revak)
OUT = [(-37.0, YQ - T_W), (37.0, YQ - T_W), (37.0, 0.0), (33.6, 80.0), (-34.4, 80.0), (-37.0, 0.0)]
MIN_C = (0.0, 75.5)
MIN_B, MIN_T1, MIN_B2, MIN_B3 = 10.67 / 2, 4.95, 3.7, 2.5
Z_T1, Z_T2, Z_T3, MIN_H = 19.0, 24.0, 28.2, 31.5
DOME_M = (0.0, YQ + NAVE_C / 2)             # mihrap önü kubbesi
DOME_B = (0.0, -3.3)                        # Bâbülbahû kubbesi (orta nefin avluya bakan ucu)
WELLS = [(-6.0, 22.0), (7.0, 31.0), (-11.0, 42.0), (4.0, 51.0), (13.0, 60.0), (-3.0, 62.0)]
SUNDIAL = (-4.5, 13.0)

STONE = np.array([0.84, 0.72, 0.53])        # bal rengi taş
PLASTER = np.array([0.92, 0.88, 0.79])
ROOF = np.array([0.88, 0.84, 0.75])
MINA = np.array([0.80, 0.66, 0.47])
DOMEC = np.array([0.86, 0.75, 0.57])
SHADE = np.array([0.22, 0.17, 0.13])
WOOD = np.array([0.46, 0.31, 0.19])
WOOD_D = np.array([0.30, 0.20, 0.12])
DOOR = np.array([0.36, 0.24, 0.15])
MARBLE = np.array([0.90, 0.88, 0.83])
TILE_Y = np.array([0.88, 0.67, 0.24])       # sarı tonlu lüster çini
RED_C = np.array([0.62, 0.20, 0.16])        # mihrabın kırmızı sütunları
CARPET = np.array([0.58, 0.19, 0.16])
HOUSE = np.array([0.95, 0.94, 0.90])
BLUE = np.array([0.22, 0.42, 0.64])
GREEN_D = np.array([0.20, 0.42, 0.36])
MUD = np.array([0.74, 0.60, 0.44])          # kerpiç
FROND = np.array([0.42, 0.40, 0.24])        # hurma dalı örtü
WARM = np.array([1.0, 0.80, 0.46])
OLIVE = np.array([0.40, 0.47, 0.30])
GOLD = np.array([0.82, 0.66, 0.30])
BRICK = np.array([0.80, 0.62, 0.42])        # Medine surları


def _cl(x):
    return max(0.0, min(1.0, x))


def _rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _ngon(cx, cy, R, n, rot=0.0):
    return [(cx + R * math.cos(rot + 2 * math.pi * k / n), cy + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def wall_x(y, side):
    """Dış duvarın dış yüzünün y'deki x'i (side +1 doğu, -1 batı); avlu kısmı kuzeye doğru daralır."""
    if y <= 0:
        return 37.0 * side
    f = min(1.0, y / 80.0)
    return 37.0 + (33.6 - 37.0) * f if side > 0 else -37.0 + (-34.4 + 37.0) * f


def court_x(y, side):
    """Yan revakların avluya bakan kemer dizisi."""
    return wall_x(y, side) - side * (T_W + POR_D)


# ---------- dokular ----------
def _hs(uc, v, zs, r, phi=0.42):
    """At nalı kemer: açıklık maskesi ve merkeze uzaklık (uc: kemer ortasına göre u, zs: üzengi)."""
    s = r * math.cos(phi)
    zc = zs + r * math.sin(phi)
    dist = np.hypot(uc, v - zc)
    hole = ((np.abs(uc) < s) & (v < zs)) | ((dist < r) & (v >= zs))
    return hole, dist


def _nearest(u, cs):
    d = u[:, None] - cs[None]
    return d[np.arange(len(u)), np.argmin(np.abs(d), axis=1)]


def stone_fn(base=STONE, course=0.5, doors=(), dzs=2.7, dr=1.05, seed=3):
    """Taş duvar: sıra ve derz; doors: at nalı kemerli ahşap kapıların u ortaları."""
    base = np.asarray(base)
    ds = np.asarray(doors, np.float64)

    def fn(u, v, P):
        n = vnoise(u, v, 1.3, seed)
        n2 = vnoise(u, v, 0.35, seed + 5)
        c = base[None] * (0.92 + 0.07 * n + 0.04 * n2)[:, None]
        row = np.floor(v / course)
        joint = ((v % course) < 0.045) | (((u + 0.6 * (row % 2)) % 1.2) < 0.04)
        c = np.where(joint[:, None], c * 0.88, c)
        if len(ds):
            uc = _nearest(u, ds)
            hole, dist = _hs(uc, v, dzs, dr)
            ring = (dist >= dr) & (dist < dr + 0.36) & (v >= dzs)
            frame = (np.abs(uc) < dr + 0.6) & (v < dzs + 2.2 * dr + 0.6) & ~hole
            c = np.where(frame[:, None], c * 1.07, c)
            c = np.where(ring[:, None], c * 0.84, c)
            wood = DOOR[None] * (0.9 + 0.12 * ((np.abs(uc) % 0.5) < 0.25))[:, None]
            stud = ((np.abs(uc) % 0.4) < 0.07) & ((v % 0.5) < 0.07)
            wood = np.where(stud[:, None], wood * 1.6, wood)
            c = np.where(hole[:, None], wood, c)
        return c
    return fn


def arc_fn(base=PLASTER, centers=None, bay=4.2, off=0.0, zs=3.6, r=1.55, lit=0.0, big=None, inner=None, seed=7, rs=None):
    """Revak cephesi: at nalı kemerli açıklıklar. centers yoksa bay aralığıyla; rs: kemer başına yarıçap;
    big: (u, zs, r) orta nefin büyük kemeri; inner: açıklığın rengi (içeriden avlu ışığı)."""
    base = np.asarray(base)
    cs = None if centers is None else np.asarray(centers, np.float64)
    rr = None if rs is None else np.asarray(rs, np.float64)
    inn = (SHADE if lit <= 0 else SHADE * (1 - lit) + WARM * lit) if inner is None else np.asarray(inner)

    def fn(u, v, P):
        n = vnoise(u, v, 1.5, seed)
        c = base[None] * (0.94 + 0.07 * n)[:, None]
        if cs is None:
            uc = ((u - off) % bay) - bay / 2
            r_ = r
        else:
            d = u[:, None] - cs[None]
            k = np.argmin(np.abs(d), axis=1)
            uc = d[np.arange(len(u)), k]
            r_ = r if rr is None else rr[k]
        hole, dist = _hs(uc, v, zs, r_)
        ring = (dist >= r_) & (dist < r_ + 0.32) & (v >= zs)
        if big is not None:
            bu, bzs, br = big
            ub = u - bu
            hb, db = _hs(ub, v, bzs, br)
            inb = np.abs(ub) < br + 1.0
            hole = np.where(inb, hb, hole)
            ring = np.where(inb, (db >= br) & (db < br + 0.42) & (v >= bzs), ring)
        c = np.where(ring[:, None], c * 1.08, c)
        c = np.where(hole[:, None], inn[None] * (0.9 + 0.1 * n)[:, None], c)
        if lit > 0 and inner is None:
            return c, (hole * lit * 0.7).astype(np.float64)
        return c
    return fn


def tri_fn(width, base=STONE, zs=1.25):
    """Kubbe alt yapısının yüzü: üç kör at nalı kemer."""
    base = np.asarray(base)
    cs = np.array([width / 6, width / 2, 5 * width / 6])
    r = width / 6 * 0.62

    def fn(u, v, P):
        n = vnoise(u, v, 1.1, 11)
        c = base[None] * (0.93 + 0.08 * n)[:, None]
        uc = _nearest(u, cs)
        hole, dist = _hs(uc, v, zs + 0.5, r)
        hole &= v > 0.5
        ring = (dist >= r) & (dist < r + 0.2) & (v >= zs + 0.5)
        c = np.where(ring[:, None], c * 1.08, c)
        return np.where(hole[:, None], c * 0.62, c)
    return fn


def drum_fn(side, h, base, win=True, lit=0.0):
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 0.8, 13)
        c = base[None] * (0.94 + 0.07 * n)[:, None]
        if not win:
            return c
        uc = u - side / 2
        hole, dist = _hs(uc, v, h * 0.52, side * 0.2)
        hole &= v > h * 0.22
        inn = SHADE if lit <= 0 else SHADE * (1 - lit) + WARM * lit
        c = np.where(hole[:, None], inn[None], c)
        if lit > 0:
            return c, (hole * lit * 0.8).astype(np.float64)
        return c
    return fn


def frond_fn(base=FROND, seed=61):
    """Hurma dallarıyla örtülü dam: verev dal çizgileri."""
    base = np.asarray(base)

    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = vnoise(x, y, 1.5, seed)
        c = base[None] * (0.86 + 0.22 * n)[:, None]
        st = ((x * 0.8 + y * 1.7) % 1.1) < 0.18
        c = np.where(st[:, None], c * 0.72, c)
        lf = ((x * 1.9 - y * 0.6) % 0.9) < 0.12
        return np.where(lf[:, None], c * 1.18, c)
    return fn


def roof_fn(base=ROOF, seed=17):
    base = np.asarray(base)

    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = vnoise(x, y, 2.5, seed)
        c = base[None] * (0.93 + 0.08 * n)[:, None]
        seam = ((x % 6.0) < 0.12) | ((y % 6.0) < 0.12)
        return np.where(seam[:, None], c * 0.93, c)
    return fn


def t1_fn(w, door=False, hl=0.0):
    """Minarenin alt kademesi: taş ve tuğla örgüsü, küçük mazgallar; avlu yüzünde düz atkılı kapı."""
    def fn(u, v, P):
        n = vnoise(u, v, 1.0, 21)
        n2 = vnoise(u, v, 0.3, 23)
        c = MINA[None] * (0.92 + 0.08 * n + 0.05 * n2)[:, None]
        row = np.floor(v / 0.42)
        joint = ((v % 0.42) < 0.05) | (((u + 0.45 * (row % 2)) % 0.9) < 0.05)
        c = np.where(joint[:, None], c * 0.87, c)
        uc = u - w / 2
        sl = (np.abs(uc) < 0.17) & (((v - 3.4) % 3.6) < 1.3) & (v > 3.4) & (v < Z_T1 - 1.8)
        sl |= (np.abs(np.abs(uc) - w * 0.3) < 0.15) & (((v - 6.0) % 7.2) < 1.1) & (v > 5.5) & (v < Z_T1 - 2.6)
        c = np.where(sl[:, None], SHADE[None], c)
        if door:
            dr = (np.abs(uc) < 0.8) & (v < 2.7)
            lintel = (np.abs(uc) < 1.15) & (v >= 2.7) & (v < 3.15)
            c = np.where(lintel[:, None], c * 0.8, c)
            c = np.where(dr[:, None], DOOR[None], c)
        band = (v > Z_T1 - 0.95) & (v < Z_T1 - 0.6)
        c = np.where(band[:, None], c * 0.84, c)
        if hl > 0:
            c = c * (1 - 0.25 * hl) + WARM[None] * 0.25 * hl
        return c
    return fn


def t2_fn(w, h, n_=3, zs=2.4, r=0.62, win=False, hl=0.0):
    """Üst kademeler: yüz başına at nalı kemerli nişler (win: ortadaki pencere)."""
    cs = np.array([w / 2 + (k - (n_ - 1) / 2) * (w / (n_ + 0.4)) for k in range(n_)])

    def fn(u, v, P):
        n = vnoise(u, v, 0.9, 25)
        c = MINA[None] * (0.93 + 0.08 * n)[:, None]
        row = np.floor(v / 0.42)
        joint = ((v % 0.42) < 0.05) | (((u + 0.45 * (row % 2)) % 0.9) < 0.05)
        c = np.where(joint[:, None], c * 0.88, c)
        uc = _nearest(u, cs)
        hole, dist = _hs(uc, v, zs, r)
        hole &= v > 0.7
        ring = (dist >= r) & (dist < r + 0.16) & (v >= zs)
        c = np.where(ring[:, None], c * 1.08, c)
        if win:
            mid = np.abs(u - w / 2) < r * 1.2
            c = np.where((hole & mid)[:, None], SHADE[None], np.where(hole[:, None], c * 0.6, c))
        else:
            c = np.where(hole[:, None], c * 0.58, c)
        band = v > h - 0.35
        c = np.where(band[:, None], c * 0.85, c)
        if hl > 0:
            c = c * (1 - 0.25 * hl) + WARM[None] * 0.25 * hl
        return c
    return fn


def house_fn(col, seed):
    col = np.asarray(col)

    def fn(u, v, P):
        n = vnoise(u, v, 1.1, seed % 17)
        c = col[None] * (0.93 + 0.08 * n)[:, None]
        win = (np.abs((u % 4.2) - 2.1) < 0.36) & (v > 2.0) & (v < 2.9) & ((seed % 4) != 0)
        c = np.where(win[:, None], (GREEN_D if seed % 3 else BLUE)[None] * 0.9, c)
        door = (np.abs(u - 1.6 - (seed % 5) * 0.7) < 0.55) & (v < 2.2) & ((seed % 2) == 0)
        return np.where(door[:, None], BLUE[None] if seed % 5 else GREEN_D[None], c)
    return fn


# ---------- yapı taşları ----------
def _vface(a, b, z0, z1, col, fn, out, inkw=0.6, two=False, emit=0.0):
    """a→b dikey yüz; doku kökü a'da (z0), u a→b, v yukarı (dokunun v'si z0'dan başlar)."""
    o, u, v = frame_uv(a, b)
    o = np.array([a[0], a[1], z0])
    pts = [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]
    return _face(pts, col, (out[0], out[1], 0), mat=(fn, o, u, v) if fn is not None else None, inkw=inkw, two=two, emit=emit)


def _out(a, b):
    """Saat yönünün tersi sıralı çokgende a→b kenarının dış normali."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return (dy / L, -dx / L)


_MPROF = ([(0.0, 0.0), (1.0, 0.0), (1.0, 0.5)] + [(0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]]
          + [(0.0, 0.5)])


def merlons(a, b, z, out, col, step=1.5, w=0.85, h=0.95):
    """Yuvarlak tepeli dendanlar (iki yüzlü)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    L = float(np.hypot(*(b - a)))
    if L < step:
        return []
    t = (b - a) / L
    fs = []
    n = int(L // step)
    off = (L - n * step) / 2
    for k in range(n):
        s0 = off + k * step + (step - w) / 2
        pts = [(a[0] + t[0] * (s0 + px * w), a[1] + t[1] * (s0 + px * w), z + py * h) for px, py in _MPROF]
        fs.append(_face(pts, col, (out[0], out[1], 0), two=True, inkw=0.4))
    return fs


def buttress(c, t, out, z1, col, w=2.3, d=1.9, slope=1.6):
    """Payanda: duvar dibinde w genişliğinde, d çıkıntılı; üstü dışa doğru eğimli."""
    c = np.asarray(c, np.float64); t = np.asarray(t, np.float64); out = np.asarray(out, np.float64)
    p0, p1 = c - t * w / 2, c + t * w / 2
    q0, q1 = p0 + out * d, p1 + out * d
    zt, zo = z1, z1 - slope
    fn = stone_fn(col, seed=9)
    fs = [_vface(q0, q1, 0.0, zo, col, fn, out, inkw=0.6)]
    fs.append(_face([(p0[0], p0[1], 0), (q0[0], q0[1], 0), (q0[0], q0[1], zo), (p0[0], p0[1], zt)], col * 0.95, (-t[0], -t[1], 0), inkw=0.6))
    fs.append(_face([(p1[0], p1[1], 0), (q1[0], q1[1], 0), (q1[0], q1[1], zo), (p1[0], p1[1], zt)], col * 0.95, (t[0], t[1], 0), inkw=0.6))
    fs.append(_face([(p0[0], p0[1], zt), (p1[0], p1[1], zt), (q1[0], q1[1], zo), (q0[0], q0[1], zo)], col * 1.05,
                    (out[0] * 0.6, out[1] * 0.6, 0.8), inkw=0.5))
    return fs


def wall_seg(a, b, z1, out, col, fn, t=T_W, z0=0.0, merl=True, butt=0.0, mstep=1.5, bw=2.3, bd=1.9):
    """Dış yüzü a-b çizgisinde, içe doğru t kalınlığında duvar; üstte dendan, dışta payandalar (butt: aralık, m)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    o2 = np.asarray(out, np.float64)
    ia, ib = a - o2 * t, b - o2 * t
    fs = [_vface(a, b, z0, z1, col, fn, out, inkw=0.7)]
    fs.append(_face([(ia[0], ia[1], z0), (ib[0], ib[1], z0), (ib[0], ib[1], z1), (ia[0], ia[1], z1)], col * 0.92, (-o2[0], -o2[1], 0), inkw=0.5))
    fs.append(_face([(a[0], a[1], z1), (b[0], b[1], z1), (ib[0], ib[1], z1), (ia[0], ia[1], z1)], col * 1.04, (0, 0, 1), inkw=0.5))
    if merl and z1 - z0 > 2.0:
        fs += merlons(a - o2 * 0.25, b - o2 * 0.25, z1, out, col * 1.02, step=mstep)
    if butt > 0 and z1 - z0 > 2.0:
        L = float(np.hypot(*(b - a)))
        tt = (b - a) / L
        n = int(L // butt)
        for k in range(1, n + 1):
            s = k * L / (n + 1)
            fs += buttress(a + tt * s, tt, o2, z0 + (z1 - z0) * 0.86, col * 0.98, w=bw, d=bd)
    return fs


def ribbed(cx, cy, z0, R, rise, col, nrib=16, emit=0.0, nlat=6, point=0.10):
    """Yivli kubbe ağı (yiv ve sırt dönüşümlü tonlanır; hafif sivri)."""
    fs = []
    nlon = nrib * 2
    lat = np.linspace(0, math.pi / 2, nlat + 1)
    lon = np.linspace(0, 2 * math.pi, nlon + 1)
    for i in range(nlat):
        for j in range(nlon):
            pts = []
            for (a, b) in ((lat[i], lon[j]), (lat[i], lon[j + 1]), (lat[i + 1], lon[j + 1]), (lat[i + 1], lon[j])):
                rr = R * math.cos(a) * (1.0 + 0.035 * (1 if (round(b / (lon[1] - lon[0])) % 2 == 0) else -1))
                z = z0 + rise * math.sin(a) + point * rise * math.sin(a) ** 8
                pts.append((cx + rr * math.cos(b), cy + rr * math.sin(b), z))
            if i == nlat - 1:
                pts = pts[:3]
            k = 1.06 if j % 2 == 0 else 0.86
            fs.append(Face(pts, np.clip(col * k, 0, 1), ink=[0] if i == 0 else False, inkw=0.4, two=True, emit=emit))
    return fs


def dome_block(cam, c, half, zb, drum_r, zd, R, rise, col=DOMEC, base=STONE, lit=0.0, grow=1.0, nrib=16, layer=4):
    """Kubbe: her yüzü üç kör at nalı kemerli kare alt yapı, pencereli kasnak, yivli kubbe, küçük alem."""
    if grow <= 0.01:
        return []
    objs = []
    x0, x1, y0, y1 = c[0] - half, c[0] + half, c[1] - half, c[1] + half
    corners = _rect(x0, x1, y0, y1)
    z0 = Z_ROOF
    zt = z0 + (zb - z0) * _cl(grow / 0.4)
    fs = []
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        fs.append(_vface(a, b, z0, zt, base, tri_fn(2 * half, base), _out(a, b), inkw=0.6))
    fs.append(Face([(p[0], p[1], zt) for p in corners], base * 1.03, inkw=0.5))
    objs.append(Obj(fs, closed=True, sort=True, layer=layer, anchor=(c[0], c[1], (z0 + zt) / 2)))
    g2 = _cl((grow - 0.4) / 0.3)
    if g2 > 0:
        poly = _ngon(c[0], c[1], drum_r, 16, math.pi / 16)
        side = math.hypot(poly[1][0] - poly[0][0], poly[1][1] - poly[0][1])
        ztd = zb + (zd - zb) * g2
        fs = []
        for i in range(16):
            a, b = poly[i], poly[(i + 1) % 16]
            fs.append(_vface(a, b, zb, ztd, base * 0.98, drum_fn(side, zd - zb, base * 0.98, win=(i % 2 == 0), lit=lit), _out(a, b), inkw=0.5))
        fs.append(Face([(p[0], p[1], ztd) for p in poly], base, inkw=0.4))
        objs.append(Obj(fs, closed=True, sort=True, layer=layer, anchor=(c[0], c[1], (zb + ztd) / 2)))
    g3 = _cl((grow - 0.7) / 0.3)
    if g3 > 0:
        fs = ribbed(c[0], c[1], zd, R, rise * g3, col, nrib=nrib, emit=0.12 * lit)
        if g3 > 0.95:
            fs.append(cylinder(cam, (c[0], c[1], 0), 0.07, zd + rise * 1.1, zd + rise * 1.1 + 1.0, GOLD, inkw=0.3))
        objs.append(Obj(fs, closed=False, sort=True, layer=layer, anchor=(c[0], c[1], zd + rise * 0.6)))
    return objs


# ---------- minare ----------
def _frustum_faces(cx, cy, b0, b1, z0, z1, fns, col, inkw=0.6):
    c0 = _rect(cx - b0, cx + b0, cy - b0, cy + b0)
    c1 = _rect(cx - b1, cx + b1, cy - b1, cy + b1)
    fs = []
    for i in range(4):
        a, b = c0[i], c0[(i + 1) % 4]
        A, B = c1[i], c1[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        o = np.array([a[0], a[1], z0])
        fs.append(_face([(a[0], a[1], z0), (b[0], b[1], z0), (B[0], B[1], z1), (A[0], A[1], z1)], col, (*_out(a, b), 0.0),
                        mat=(fns[i], o, u, v) if fns[i] is not None else None, inkw=inkw))
    fs.append(Face([(p[0], p[1], z1) for p in c1], col * 1.03, inkw=0.5))
    return fs


def _ring_merlons(cx, cy, b, z, col, step=1.25, w=0.72, h=0.8):
    cs = _rect(cx - b, cx + b, cy - b, cy + b)
    fs = []
    for i in range(4):
        a, bb = cs[i], cs[(i + 1) % 4]
        fs += merlons(a, bb, z, _out(a, bb), col, step=step, w=w, h=h)
    return fs


def minaret(cam, g=3.0, hl=(0.0, 0.0, 0.0), lit=0.0, layer=2):
    """g: kaç kademe (kesirli: sıradaki kademe yükselir). hl: kademe vurgusu (0..1)."""
    cx, cy = MIN_C
    objs = []
    g1 = _cl(g)
    if g1 > 0.01:
        z1 = Z_T1 * g1
        b1 = MIN_B + (MIN_T1 - MIN_B) * g1
        w = 2 * MIN_B
        fns = [t1_fn(w, door=(i == 0), hl=hl[0]) for i in range(4)]
        fs = _frustum_faces(cx, cy, MIN_B, b1, 0.0, z1, fns, MINA)
        if g1 > 0.98:
            fs += _ring_merlons(cx, cy, MIN_T1 - 0.2, Z_T1, MINA * 1.03)
        objs.append(Obj(fs, closed=True, sort=True, layer=layer, anchor=(cx, cy, z1 / 2)))
    g2 = _cl(g - 1.0)
    if g2 > 0.01:
        z2 = Z_T1 + (Z_T2 - Z_T1) * g2
        fns = [t2_fn(2 * MIN_B2, Z_T2 - Z_T1, hl=hl[1]) for _ in range(4)]
        fs = _frustum_faces(cx, cy, MIN_B2, MIN_B2, Z_T1, z2, fns, MINA)
        if g2 > 0.98:
            fs += _ring_merlons(cx, cy, MIN_B2 - 0.15, Z_T2, MINA * 1.03, step=1.15, w=0.62, h=0.7)
        objs.append(Obj(fs, closed=True, sort=True, layer=layer, anchor=(cx, cy, (Z_T1 + z2) / 2)))
    g3 = _cl(g - 2.0)
    if g3 > 0.01:
        z3 = Z_T2 + (Z_T3 - Z_T2) * _cl(g3 / 0.6)
        fns = [t2_fn(2 * MIN_B3, Z_T3 - Z_T2, n_=3, zs=1.9, r=0.42, win=True, hl=hl[2]) for _ in range(4)]
        fs = _frustum_faces(cx, cy, MIN_B3, MIN_B3, Z_T2, z3, fns, MINA)
        objs.append(Obj(fs, closed=True, sort=True, layer=layer, anchor=(cx, cy, (Z_T2 + z3) / 2)))
        gd = _cl((g3 - 0.6) / 0.4)
        if gd > 0:
            col = MINA * (1.0 + 0.2 * hl[2])
            fs = prism(_ngon(cx, cy, 2.25, 16, math.pi / 16), Z_T3, Z_T3 + 0.5, col * 0.96, inkw=0.4)
            fs += ribbed(cx, cy, Z_T3 + 0.5, 2.25, 2.3 * gd, col, nrib=12, emit=0.1 * lit)
            if gd > 0.95:
                fs.append(cylinder(cam, (cx, cy, 0), 0.06, Z_T3 + 2.9, MIN_H, GOLD, inkw=0.3))
            objs.append(Obj(fs, closed=False, sort=True, layer=layer, anchor=(cx, cy, Z_T3 + 1.4)))
    return objs


def minaret_top():
    return (MIN_C[0], MIN_C[1], MIN_H - 1.0)


# ---------- cami ----------
DOORS = {'E': (-31.0, -15.0, 18.0, 48.0), 'W': (-30.0, -14.0, 22.0, 52.0)}   # sekiz kapı (y)


def _door_us(a, b, ys):
    """Kapıların y'lerinden duvar yüzündeki u konumları."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    us = []
    for y in ys:
        if min(a[1], b[1]) + 3 < y < max(a[1], b[1]) - 3:
            us.append(abs(y - a[1]) / abs(b[1] - a[1]) * L)
    return us


def outer_walls(g=1.0, merl=True, butt=True, col=STONE):
    """Dış duvarlar (kale görünümü): harim kısmı daha yüksek; yanlarda kapılar."""
    fs_all = []
    n = len(OUT)
    for i in range(n):
        a, b = OUT[i], OUT[(i + 1) % n]
        out = _out(a, b)
        harim = a[1] <= 0.0 and b[1] <= 0.0
        z1 = (Z_WALL if harim else Z_CW) * g
        if z1 < 0.2:
            continue
        side = 'E' if out[0] > 0.5 else ('W' if out[0] < -0.5 else None)
        doors = _door_us(a, b, DOORS[side]) if side else ()
        segs = [(a, b)]
        if abs(a[1] - 80.0) < 0.01 and abs(b[1] - 80.0) < 0.01:     # minarenin iki yanı
            segs = [(a, (MIN_B + 0.2, 80.0)), ((-MIN_B - 0.2, 80.0), b)]
        for (p, q) in segs:
            dus = [u for u in doors]
            fs = wall_seg(p, q, z1, out, col, stone_fn(col, doors=dus if g > 0.5 else ()), merl=merl and g > 0.98,
                          butt=(6.6 if harim else 8.2) if butt else 0.0)
            fs_all.append((fs, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z1 / 2)))
    return [Obj(fs, closed=True, sort=True, layer=2, anchor=an) for fs, an in fs_all]


def hall_roof(g=1.0, lit=0.0):
    """Harimin düz damı, yükseltilmiş orta nef ve kıbleye paralel nef."""
    if g <= 0.01:
        return []
    objs = []
    o = np.zeros(3); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
    objs.append(Obj([Face([(-HX - 0.1, YQ, Z_ROOF), (HX + 0.1, YQ, Z_ROOF), (HX + 0.1, 0.4, Z_ROOF), (-HX - 0.1, 0.4, Z_ROOF)], ROOF,
                          mat=(roof_fn(), o, u, v), inkw=0.4)], closed=False, layer=1, anchor=(0, YQ / 2, Z_ROOF)))
    zr = Z_ROOF + (Z_RAISE - Z_ROOF) * g
    fn = stone_fn(STONE * 1.02, seed=31)
    # orta nef (Bâbülbahû kubbesine kadar)
    fs = prism(_rect(-3.7, 3.7, Y_TR + 0.5, DOME_B[1] - 3.2), Z_ROOF, zr, STONE * 1.02, inkw=0.5)
    for f in fs[:4]:
        a, b = f.p[0][:2], f.p[1][:2]
        oo, uu, vv = frame_uv(a, b)
        f.mat = (fn, np.array([a[0], a[1], Z_ROOF]), uu, vv)
    objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=(0, (Y_TR + DOME_B[1]) / 2, Z_RAISE)))
    # kıbleye paralel nef
    fs = prism(_rect(-HX, HX, YQ, Y_TR + 0.5), Z_ROOF, zr, STONE * 1.02, inkw=0.5)
    for f in fs[:4]:
        a, b = f.p[0][:2], f.p[1][:2]
        oo, uu, vv = frame_uv(a, b)
        f.mat = (fn, np.array([a[0], a[1], Z_ROOF]), uu, vv)
    objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=(0, (YQ + Y_TR) / 2, Z_RAISE)))
    return objs


def porticoes(g=1.0, lit=0.0):
    """Çifte revaklar: avluya bakan at nalı kemerli cepheler ve düz damlar; harim önünde son cemaat yeri."""
    if g <= 0.01:
        return []
    objs = []
    zp = Z_POR * g
    # güney: son cemaat yeri (kemerler nef eksenlerinde)
    xw, xe = court_x(Y_POR_S, -1), court_x(Y_POR_S, 1)
    cs = sorted(x - xw for x in NAVE_CX if xw + 1.0 < x < xe - 1.0 and abs(x) > 1.0)
    a, b = (xw, Y_POR_S), (xe, Y_POR_S)
    fn = arc_fn(PLASTER, centers=cs, zs=3.4, r=1.45, lit=lit)
    objs.append(Obj([_vface(a, b, 0.0, zp, PLASTER, fn, (0, 1), inkw=0.6)], closed=True, sort=True, layer=2,
                    anchor=(0, Y_POR_S, zp / 2)))
    # doğu ve batı
    for side in (-1, 1):
        p0 = (court_x(Y_POR_S, side), Y_POR_S)
        p1 = (court_x(Y_POR_N, side), Y_POR_N)
        a, b = (p0, p1) if side < 0 else (p1, p0)
        out = (-side * 1.0, 0.0)
        fn = arc_fn(PLASTER, bay=4.3, off=0.2, zs=3.3, r=1.42, lit=lit, seed=8 + side)
        objs.append(Obj([_vface(a, b, 0.0, zp, PLASTER, fn, out, inkw=0.6)], closed=True, sort=True, layer=2,
                        anchor=((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, zp / 2)))
    # kuzey (minarenin iki yanı)
    for (xa, xb) in ((court_x(Y_POR_N, 1), MIN_B + 0.2), (-MIN_B - 0.2, court_x(Y_POR_N, -1))):
        a, b = (xa, Y_POR_N), (xb, Y_POR_N)
        fn = arc_fn(PLASTER, bay=4.3, off=0.4, zs=3.3, r=1.42, lit=lit, seed=12)
        objs.append(Obj([_vface(a, b, 0.0, zp, PLASTER, fn, (0, -1), inkw=0.6)], closed=True, sort=True, layer=2,
                        anchor=((xa + xb) / 2, Y_POR_N, zp / 2)))
    # damlar
    o = np.zeros(3); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
    rf = roof_fn(ROOF * 1.01, seed=19)
    xw0, xe0 = wall_x(0.0, -1) + T_W, wall_x(0.0, 1) - T_W
    polys = [[(xw0, 0.0), (xe0, 0.0), (court_x(Y_POR_S, 1), Y_POR_S), (court_x(Y_POR_S, -1), Y_POR_S)]]
    yn = 80.0 - T_W
    polys.append([(court_x(Y_POR_N, -1), Y_POR_N), (court_x(Y_POR_N, 1), Y_POR_N), (wall_x(yn, 1) - T_W, yn), (wall_x(yn, -1) + T_W, yn)])
    for side in (-1, 1):
        q = [(court_x(Y_POR_S, side), Y_POR_S), (wall_x(Y_POR_S, side) - side * T_W, Y_POR_S),
             (wall_x(Y_POR_N, side) - side * T_W, Y_POR_N), (court_x(Y_POR_N, side), Y_POR_N)]
        polys.append(q if side > 0 else q[::-1])
    for pl in polys:
        pts = [(p[0], p[1], zp) for p in pl]
        f = Face(pts, ROOF, mat=(rf, o, u, v), inkw=0.45)
        if f.n[2] < 0:
            f = Face(pts[::-1], ROOF, mat=(rf, o, u, v), inkw=0.45)
        cx_ = sum(p[0] for p in pl) / len(pl); cy_ = sum(p[1] for p in pl) / len(pl)
        objs.append(Obj([f], closed=False, layer=1, anchor=(cx_, cy_, zp)))
    # orta nefin avluya açılan yüksek kemeri ve yanları: çatıdan yükselir, dendanla taçlanır
    if g > 0.6:
        gg = _cl((g - 0.6) / 0.4)
        zt = Z_POR + (11.2 - Z_POR) * gg
        x0, x1, y0, y1 = -6.6, 6.6, Y_POR_S - 3.2, Y_POR_S + 0.5
        fn = arc_fn(PLASTER * 1.01, centers=[2.0, 11.2], zs=3.4, r=1.3, big=(6.6, 4.2, 2.35), lit=lit, seed=14)
        fs = [_vface((x0, y1), (x1, y1), 0.0, zt, PLASTER, fn, (0, 1), inkw=0.7)]
        fs.append(_face([(x1, y0, Z_POR), (x1, y1, Z_POR), (x1, y1, zt), (x1, y0, zt)], PLASTER * 0.95, (1, 0, 0), inkw=0.5))
        fs.append(_face([(x0, y0, Z_POR), (x0, y1, Z_POR), (x0, y1, zt), (x0, y0, zt)], PLASTER * 0.95, (-1, 0, 0), inkw=0.5))
        fs.append(Face([(x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)], ROOF, inkw=0.45))
        fs.append(_face([(x0, y0, Z_POR), (x1, y0, Z_POR), (x1, y0, zt), (x0, y0, zt)], PLASTER * 0.93, (0, -1, 0), inkw=0.5))
        if gg > 0.98:
            fs += merlons((x0, y1 + 0.05), (x1, y1 + 0.05), zt, (0, 1), PLASTER * 1.02, step=1.3, w=0.75, h=0.8)
        objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=(0, (y0 + y1) / 2, zt / 2)))
    # harimin avluya bakan duvarı (revak damının üstünde kalan kısım)
    a, b = (-HX, 0.0), (HX, 0.0)
    cs = [x + HX for x in NAVE_CX]
    fn = arc_fn(PLASTER, centers=cs, zs=4.4, r=1.5, rs=[2.2 if abs(c - HX) < 0.1 else 1.5 for c in cs], lit=lit, seed=15)
    objs.append(Obj([_vface(a, b, 0.0, Z_ROOF + 0.5, PLASTER, fn, (0, 1), inkw=0.5)], closed=True, sort=True, layer=1,
                    anchor=(0, 0.0, Z_ROOF / 2)))
    return objs


def wellhead(cam, x, y, r=0.55, emit=0.0):
    fs = [cylinder(cam, (x, y, 0), r, 0, 0.78, MARBLE, inkw=0.5, emit=emit)]
    ring = [(x + r * 0.72 * math.cos(a), y + r * 0.72 * math.sin(a), 0.79) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    fs.append(Face(ring, np.array([0.12, 0.11, 0.11]), ink=False))
    return Obj(fs, closed=False, sort=False, layer=2, anchor=(x, y, 0.4))


def sundial(x=SUNDIAL[0], y=SUNDIAL[1], emit=0.0):
    """Güneş saati: beş basamaklı merdiven ve üstte mermer levha (1842)."""
    fs = prism(_rect(x - 0.9, x + 0.9, y - 0.9, y + 0.9), 0, 1.5, STONE * 1.04, inkw=0.5, emit=emit)
    for k in range(5):
        fs += prism(_rect(x - 0.5, x + 0.5, y + 0.9 + 0.3 * (4 - k), y + 0.9 + 0.3 * (5 - k)), 0, 0.3 * (k + 1), STONE * 1.0, inkw=0.4)
    fs.append(Face([(x - 0.75, y - 0.65, 1.55), (x + 0.75, y - 0.65, 1.55), (x + 0.75, y + 0.55, 2.15), (x - 0.75, y + 0.55, 2.15)], MARBLE,
                   two=True, inkw=0.5, emit=emit))
    fs.append(Face([(x, y - 0.35, 1.9), (x, y + 0.35, 2.05), (x, y + 0.35, 2.55)], np.array([0.30, 0.28, 0.26]), two=True, inkw=0.3))
    return Obj(fs, closed=False, sort=True, layer=2, anchor=(x, y, 1.0))


def mosque(cam, lit=0.0, g_wall=1.0, g_roof=1.0, g_dome=1.0, g_por=1.0, g_min=3.0, hl_min=(0.0, 0.0, 0.0), court=True, merl=True):
    objs = outer_walls(g_wall, merl=merl)
    objs += hall_roof(g_roof, lit=lit)
    objs += porticoes(g_por, lit=lit)
    objs += dome_block(cam, DOME_M, 4.0, 13.8, 3.5, 15.6, 3.5, 3.4, lit=lit, grow=g_dome, nrib=16)
    objs += dome_block(cam, DOME_B, 3.4, 13.0, 2.9, 14.4, 2.9, 2.9, lit=lit, grow=_cl(g_dome * 1.1 - 0.1), nrib=14)
    objs += minaret(cam, g_min, hl=hl_min, lit=lit)
    if court and g_por > 0.9:
        objs += [wellhead(cam, x, y) for (x, y) in WELLS]
        objs.append(sundial())
    return objs


def glow_points(lit=1.0):
    """Gece: açıklıklardan ve kubbe pencerelerinden sızan ışık (dünya noktaları)."""
    pts = [((0.0, Y_POR_S + 0.6, 4.0), 4.5, 0.7 * lit), ((DOME_M[0], DOME_M[1], 14.7), 4.0, 0.6 * lit),
           ((DOME_B[0], DOME_B[1], 13.7), 3.4, 0.55 * lit), (minaret_top(), 3.0, 0.5 * lit)]
    for x in (-24.0, -12.0, 12.0, 24.0):
        pts.append(((x, Y_POR_S + 0.4, 3.0), 3.0, 0.4 * lit))
    return pts


# ---------- iç mekân ----------
def carpet_fn(seed=0):
    def fn(u, v, P):
        n = vnoise(u, v, 0.9, 11 + seed)
        c = CARPET[None] * (0.92 + 0.12 * n)[:, None]
        row = (v % 1.25) < 0.1
        c = np.where(row[:, None], c * 0.72, c)
        med = (np.abs((u % 1.6) - 0.8) < 0.22) & (np.abs((v % 1.25) - 0.66) < 0.24)
        return np.where(med[:, None], c * 1.18 + np.array([0.04, 0.03, 0.0])[None], c)
    return fn


def ceil_fn(w):
    """Boyalı ahşap düz tavan (kirişler ve kenar bandı; geometrik, yazısız)."""
    def fn(uu, vv, P):
        beam = (vv % 0.9) < 0.26
        c = np.where(beam[:, None], WOOD_D[None], WOOD[None] * 0.92)
        band = (uu < 0.4) | (uu > w - 0.4)
        pal = np.array([[0.56, 0.22, 0.14], [0.22, 0.36, 0.30], [0.66, 0.52, 0.24]])
        pc = pal[(np.floor(vv / 0.9).astype(int)) % 3]
        return np.where(band[:, None], pc, c)
    return fn


def qibla_fn(cx, shine=-9.0, lit=0.0):
    """Kıble duvarı: at nalı mihrap nişi (altta mermer panolar, üstte boyalı ahşap kavsara), kemer yayı ve çevresinde
    sarı tonlu lüster çini levhalar (yazı ve yazı taklidi yok; motifler soyut). shine: çinilerde gezen parıltı bandı (v)."""
    zs, r = 3.5, 1.25

    def fn(u, v, P):
        n = vnoise(u, v, 1.2, 41)
        c = PLASTER[None] * (0.92 + 0.07 * n)[:, None]
        uc = u - cx
        hole, dist = _hs(uc, v, zs, r)
        ring = (dist >= r) & (dist < r + 0.4) & (v >= zs)
        # mihrap çevresindeki çini alanı (dikdörtgen levhalar, verev dizilmiş)
        box = (np.abs(uc) < 2.7) & (v > zs - 0.3) & (v < zs + 2 * r + 2.0)
        edge = box & ((np.abs(uc) > 2.52) | (v < zs - 0.12) | (v > zs + 2 * r + 1.82))
        field = box & ~edge & ~hole & ~ring
        a = (uc + v) / 0.31
        b = (uc - v) / 0.31
        ia, ib = np.floor(a), np.floor(b)
        fa, fb = a - ia, b - ib
        gap = (fa < 0.09) | (fb < 0.09)
        h = (np.sin(ia * 12.9898 + ib * 78.233) * 43758.5453) % 1.0
        tile = TILE_Y[None] * (0.82 + 0.3 * h)[:, None]
        mot = (np.abs(fa - 0.55) < 0.14) & (np.abs(fb - 0.55) < 0.14)
        tile = np.where((mot & (h > 0.45))[:, None], np.array([0.52, 0.30, 0.10])[None], tile)
        dots = (np.hypot(fa - 0.55, fb - 0.55) < 0.1) & (h <= 0.45)
        tile = np.where(dots[:, None], np.array([0.60, 0.36, 0.14])[None], tile)
        tile = np.where(gap[:, None], PLASTER[None] * 0.8, tile)
        glint = np.exp(-((uc * 0.5 + v - shine) ** 2) / 0.35) * (0.6 + 0.4 * h)
        c = np.where(field[:, None], tile + (glint * 0.35)[:, None], c)
        c = np.where((edge & ~hole & ~ring)[:, None], np.array([0.42, 0.26, 0.12])[None], c)
        # kemer yayı: koyu ve açık taşlar
        ang = np.arctan2(v - (zs + r * math.sin(0.42)), uc)
        vs = (np.floor((ang + math.pi) / (math.pi / 13)) % 2) == 0
        c = np.where(ring[:, None], np.where(vs[:, None], TILE_Y[None] * 0.95, np.array([0.46, 0.28, 0.12])[None]), c)
        # niş: alt mermer panolar, üst boyalı ahşap kavsara
        low = hole & (v < zs + 0.2)
        pan = MARBLE[None] * (0.86 + 0.1 * n)[:, None]
        pf = (((uc + 2) % 0.55) < 0.05) | ((v % 0.8) < 0.05)
        pierce = (np.hypot(((uc + 2) % 0.55) - 0.275, (v % 0.8) - 0.42) < 0.09)
        pan = np.where(pf[:, None], pan * 0.8, pan)
        pan = np.where(pierce[:, None], np.array([0.36, 0.30, 0.26])[None], pan)
        depth = (1 - 0.35 * np.clip(1 - np.abs(uc) / (r * 0.9), 0, 1))
        pan = pan * depth[:, None]
        up = hole & ~low
        kav = np.array([0.36, 0.20, 0.12])[None] * (0.9 + 0.2 * n)[:, None]
        vine = np.abs(np.sin(uc * 5.0 + np.sin(v * 3.0) * 1.6) - (v - zs) * 0.4) < 0.12
        kav = np.where(vine[:, None], np.array([0.70, 0.56, 0.26])[None], kav)
        grape = (np.hypot((uc * 3.0) % 1.0 - 0.5, (v * 3.0) % 1.0 - 0.5) < 0.16) & ((np.floor(uc * 3) + np.floor(v * 3)) % 3 == 0)
        kav = np.where(grape[:, None], np.array([0.30, 0.34, 0.20])[None], kav)
        c = np.where(low[:, None], pan, c)
        c = np.where(up[:, None], kav, c)
        em = (field * (0.10 + glint * 0.5)).astype(np.float64)
        return c, em
    return fn


def wall_in_fn(base=PLASTER, step=5.0, lit=0.0):
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.4, 43)
        c = base[None] * (0.92 + 0.07 * n)[:, None]
        win = (np.abs((u % step) - step / 2) < 0.5) & (v > 6.0) & (v < 7.6)
        inn = SHADE if lit <= 0 else SHADE * (1 - lit) + WARM * lit
        return np.where(win[:, None], inn[None], c)
    return fn


def _arch_poly(a, b, zs, ztop, phi=0.30, n=14):
    """a→b arasında at nalı kemerli alın duvarı (kemer altı boş)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    s = L / 2
    r = s / math.cos(phi)
    zc = zs + r * math.sin(phi)
    mid = (a + b) / 2
    pts = [(a[0], a[1], ztop), (a[0], a[1], zs)]
    for th in np.linspace(math.pi + phi, -phi, n):
        p = mid + t * (r * math.cos(th))
        pts.append((p[0], p[1], zc + r * math.sin(th)))
    pts += [(b[0], b[1], zs), (b[0], b[1], ztop)]
    return pts


def column(cam, x, y, col, z_imp=5.0, pair=None, emit=0.0):
    """Mermer sütun: kaide, gövde, korint başlık, yüksek impost (pair: çift sütun ekseni (dx, dy))."""
    fs = []
    offs = [(0.0, 0.0)] if pair is None else [(-pair[0], -pair[1]), (pair[0], pair[1])]
    for (dx, dy) in offs:
        xx, yy = x + dx, y + dy
        fs.append(cylinder(cam, (xx, yy, 0), 0.24, 0.32, z_imp - 1.15, col, inkw=0.45, emit=emit))
        fs += prism(_rect(xx - 0.34, xx + 0.34, yy - 0.34, yy + 0.34), 0.0, 0.32, col * 0.9, inkw=0.4)
        fs.append(cone(cam, (xx, yy, 0), 0.40, z_imp - 0.55, z_imp - 1.3, np.array([0.90, 0.86, 0.76]), inkw=0.4))
    hx = 0.42 + (abs(pair[0]) if pair else 0.0)
    hy = 0.42 + (abs(pair[1]) if pair else 0.0)
    fs += prism(_rect(x - hx, x + hx, y - hy, y + hy), z_imp - 0.55, z_imp, np.array([0.88, 0.84, 0.74]), inkw=0.4)
    return Obj(fs, closed=False, sort=True, layer=2, anchor=(x, y, 2.6))


def interior(cam, rng_far=60.0, lit=0.0, shine=-9.0, minber=True, ceil=True, facade=True):
    """Harim içi: on yedi nef, mihraba dik kemer dizileri, çift sütunlu orta nef ve kıbleye paralel nef, boyalı ahşap tavanlar,
    halı, mihrap ve çiniler."""
    objs = []
    cxy = cam.pos[:2]
    o = np.zeros(3); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
    objs.append(Obj([Face([(-HX, YQ, 0.02), (HX, YQ, 0.02), (HX, 0.0, 0.02), (-HX, 0.0, 0.02)], CARPET, mat=(carpet_fn(), o, u, v), ink=False)],
                    closed=False, layer=0, anchor=(0, YQ / 2, 0)))
    # tavanlar (kesit görünümünde yok)
    for (x0, x1, y0, y1, z) in ((-HX, -NAVE_C / 2, Y_TR, 0.0, Z_CI), (NAVE_C / 2, HX, Y_TR, 0.0, Z_CI), (-NAVE_C / 2, NAVE_C / 2, Y_TR, 0.0, Z_CC),
                                (-HX, HX, YQ, Y_TR, Z_CC)) if ceil else ():
        oo = np.array([x0, y0, z])
        objs.append(Obj([Face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], WOOD, mat=(ceil_fn(x1 - x0), oo, u, v), inkw=0.4, two=True)],
                        closed=False, layer=0, anchor=((x0 + x1) / 2, (y0 + y1) / 2, z)))
    # tavan basamakları: orta nefin yan duvarları ve paralel nefin kuzey alnı
    for xs in (-NAVE_C / 2, NAVE_C / 2) if ceil else ():
        objs.append(Obj([_face([(xs, Y_TR, Z_CI), (xs, 0.0, Z_CI), (xs, 0.0, Z_CC), (xs, Y_TR, Z_CC)], PLASTER * 0.95, (1, 0, 0), two=True, inkw=0.5)],
                        closed=False, layer=0, anchor=(xs, Y_TR / 2, Z_CI + 1)))
    for (x0, x1) in ((-HX, -NAVE_C / 2), (NAVE_C / 2, HX)) if ceil else ():
        objs.append(Obj([_face([(x0, Y_TR, Z_CI), (x1, Y_TR, Z_CI), (x1, Y_TR, Z_CC), (x0, Y_TR, Z_CC)], PLASTER * 0.95, (0, 1, 0), two=True, inkw=0.5)],
                        closed=False, layer=0, anchor=((x0 + x1) / 2, Y_TR, Z_CI + 1)))
    # kıble duvarı
    a, b = (HX, YQ), (-HX, YQ)
    oo, uu, vv = frame_uv(a, b)
    objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_CC), (a[0], a[1], Z_CC)], PLASTER,
                          mat=(qibla_fn(HX, shine=shine, lit=lit), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.6)],
                    closed=False, layer=0, anchor=(0, YQ, 5)))
    # mihrabın iki kırmızı sütunu
    for sx in (-1.45, 1.45):
        objs.append(Obj([cylinder(cam, (sx, YQ + 0.3, 0), 0.17, 0.0, 3.45, RED_C, inkw=0.45),
                         cone(cam, (sx, YQ + 0.3, 0), 0.27, 3.75, 3.35, np.array([0.90, 0.84, 0.70]), inkw=0.4)],
                        closed=False, sort=False, layer=2, anchor=(sx, YQ + 0.3, 1.8)))
    # yan duvarlar ve avluya açılan cephe
    for xs, sgn in ((-HX, 1), (HX, -1)):
        a, b = ((xs, 0.0), (xs, YQ)) if sgn > 0 else ((xs, YQ), (xs, 0.0))
        oo, uu, vv = frame_uv(a, b)
        objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_CC), (a[0], a[1], Z_CC)], PLASTER,
                              mat=(wall_in_fn(lit=lit), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.5)],
                        closed=False, layer=0, anchor=(xs, YQ / 2, 5)))
    a, b = (-HX, 0.0), (HX, 0.0)
    oo, uu, vv = frame_uv(a, b)
    cs = [x + HX for x in NAVE_CX]
    objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_CC), (a[0], a[1], Z_CC)], PLASTER,
                          mat=(arc_fn(PLASTER, centers=cs, zs=4.4, r=1.5, rs=[2.2 if abs(c - HX) < 0.1 else 1.5 for c in cs],
                                      inner=(1.0, 0.95, 0.84), seed=15), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.5)],
                    closed=False, layer=0, anchor=(0, 0, 5))) if facade else None
    # sütunlar
    for xa in COL_X:
        for yr in COL_Y:
            P = np.array([xa, yr, 3.0])
            if cam.depth(P) < -2 or np.hypot(xa - cxy[0], yr - cxy[1]) > rng_far:
                continue
            ci = int(abs(int(xa * 7) + int(yr * 3)) % len(COL_PAL))
            pair = None
            if abs(abs(xa) - NAVE_C / 2) < 0.01:
                pair = (0.34, 0.0)
            elif abs(yr - Y_TR) < 0.01:
                pair = (0.0, 0.34)
            objs.append(column(cam, xa, yr, COL_PAL[ci], pair=pair))
    # kemer dizileri: nefler boyunca (kıbleye dik)
    for xa in COL_X:
        central = abs(abs(xa) - NAVE_C / 2) < 0.01
        side = 1.0 if cam.pos[0] > xa else -1.0
        ys = COL_Y + [0.0]
        for ya, yb in zip(ys[:-1], ys[1:]):
            mid = np.array([xa, (ya + yb) / 2, 7.0])
            if cam.depth(mid) < -4 or np.hypot(xa - cxy[0], mid[1] - cxy[1]) > rng_far + 6:
                continue
            zs = 5.9 if central else 5.0
            ztop = Z_CC if central else Z_CI
            pts = _arch_poly((xa, ya + 0.45), (xa, yb - 0.45), zs, ztop, phi=0.28)
            pts = [(xa, ya, ztop), (xa, ya, zs)] + pts[1:-1] + [(xa, yb, zs), (xa, yb, ztop)]
            objs.append(Obj([_face(pts, PLASTER * 0.98, (side, 0, 0), two=True, inkw=0.6)], closed=False, layer=2,
                            anchor=(xa, (ya + yb) / 2, (zs + ztop) / 2)))
    # kıbleye paralel nefin kemer dizisi
    side = 1.0 if cam.pos[1] > Y_TR else -1.0
    xs_ = [-HX] + COL_X + [HX]
    for xa, xb in zip(xs_[:-1], xs_[1:]):
        mid = np.array([(xa + xb) / 2, Y_TR, 7.0])
        if cam.depth(mid) < -4 or np.hypot(mid[0] - cxy[0], Y_TR - cxy[1]) > rng_far + 6:
            continue
        cen = abs(xa + NAVE_C / 2) < 0.01 and abs(xb - NAVE_C / 2) < 0.01
        zs = 5.9 if cen else 5.0
        pts = _arch_poly((xa + 0.45, Y_TR), (xb - 0.45, Y_TR), zs, Z_CC, phi=0.28)
        pts = [(xa, Y_TR, Z_CC), (xa, Y_TR, zs)] + pts[1:-1] + [(xb, Y_TR, zs), (xb, Y_TR, Z_CC)]
        objs.append(Obj([_face(pts, PLASTER * 0.97, (0, side, 0), two=True, inkw=0.6)], closed=False, layer=2,
                        anchor=((xa + xb) / 2, Y_TR, (zs + Z_CC) / 2)))
    if minber:
        objs += minber_obj(x=-2.9)
    return objs


def lattice_fn():
    """Minber yan panosu: dikdörtgen panolar ve ajurlu geçme (yazı yok)."""
    def fn(u, v, P):
        n = vnoise(u, v, 0.5, 2)
        c = WOOD[None] * (0.92 + 0.12 * n)[:, None]
        fr = ((u % 0.62) < 0.07) | ((v % 0.62) < 0.07)
        g1 = np.abs(((u + v) * 3.2) % 1.0 - 0.5) < 0.08
        g2 = np.abs(((u - v) * 3.2) % 1.0 - 0.5) < 0.08
        c = np.where((g1 | g2)[:, None], WOOD_D[None], c)
        return np.where(fr[:, None], WOOD_D[None] * 1.1, c)
    return fn


def minber_obj(x=-2.9, y_back=YQ + 0.4, L=5.6, emit=0.0):
    """Ahşap minber (temsilî): yan panolar, basamaklar, tepede köşk. Merdiven +y yönünden iner."""
    zt = 3.6
    y_f = y_back + L
    w = 0.6
    fs = []
    lat = lattice_fn()
    for sx in (-w, w):
        pts = [(x + sx, y_f - 0.3, 0.0), (x + sx, y_back, 0.0), (x + sx, y_back, zt), (x + sx, y_back + 1.0, zt), (x + sx, y_f - 0.3, 1.0)]
        o = np.array([x + sx, y_back, 0.0])
        fs.append(_face(pts, WOOD, (1 if sx > 0 else -1, 0, 0), two=True, inkw=0.6, mat=(lat, o, np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))))
    fs.append(Face([(x - w, y_f - 0.3, 1.0), (x + w, y_f - 0.3, 1.0), (x + w, y_back + 1.0, zt), (x - w, y_back + 1.0, zt)], WOOD_D * 1.2, two=True, inkw=0.5))
    for (dx, dy) in ((-w, 0.15), (w, 0.15), (-w, 0.95), (w, 0.95)):
        fs += prism(_rect(x + dx - 0.07, x + dx + 0.07, y_back + dy - 0.07, y_back + dy + 0.07), zt, zt + 2.0, WOOD_D, inkw=0.4)
    fs += prism(_rect(x - w - 0.1, x + w + 0.1, y_back + 0.05, y_back + 1.05), zt + 2.0, zt + 2.25, WOOD_D * 1.1, inkw=0.4)
    fs += prism(_rect(x - w - 0.12, x + w + 0.12, y_f - 0.4, y_f - 0.2), 2.6, 3.1, WOOD_D * 1.1, inkw=0.5)
    for f in fs:
        if emit:
            f.emit = emit
    return [Obj(fs, closed=False, sort=True, layer=3, anchor=(x, (y_back + y_f) / 2, 2.0))]


def chandelier(cam, x, y, z=6.2, r=0.9, emit=0.6):
    """Avize: tavandan inen zincir ve kandil halkası."""
    fs = [cylinder(cam, (x, y, 0), 0.025, z, Z_CC, np.array([0.30, 0.24, 0.16]), inkw=0.2)]
    ring = [(x + r * math.cos(a), y + r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    fs.append(Face(ring, GOLD * 0.9, two=True, inkw=0.4, emit=emit * 0.4))
    return Obj(fs, closed=False, sort=False, layer=3, anchor=(x, y, z))


# ---------- erken yapılar (temsilî) ----------
def niche_fn(base, h):
    """Erken mihrap: düz duvarda at nalı kemerli niş (gölgeli)."""
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 0.6, 63)
        c = base[None] * (0.92 + 0.1 * n)[:, None]
        uc = u - 1.5
        zs = min(2.4, h * 0.55)
        hole, dist = _hs(uc, v, zs, 0.75)
        ring = (dist >= 0.75) & (dist < 0.98) & (v >= zs)
        c = np.where(ring[:, None], c * 1.1, c)
        sh = 0.42 + 0.25 * np.clip(np.abs(uc) / 0.75, 0, 1)
        return np.where(hole[:, None], c * sh[:, None], c)
    return fn


def _chunks(a, b, step=4.0):
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    L = float(np.hypot(*(b - a)))
    n = max(1, int(round(L / step)))
    return [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n) for k in range(n)]


def early(cam, stage='670', g=1.0, roof=1.0, collapse=0.0, seed=0, mihrab_emit=0.0, guard=0.0, min1=0.0, alpha=1.0, mihrab_keep=True):
    """Erken camiler: 670 kerpiç cami (hurma gövdeli, dallarla örtülü harim), sonraki yeniden yapımlar (taş),
    724 genişlemesi (kuzeye uzar, minarenin alt kademesi). collapse: yıkılma (duvarlar parça parça alçalır)."""
    rng = np.random.default_rng(seed + 7)
    if stage == '670':
        x0, x1, y0, y1, h, col, hd, rcol = -22.0, 22.0, YQ, YQ + 40.0, 3.6, MUD, 12.0, FROND
    elif stage == 'mid':
        x0, x1, y0, y1, h, col, hd, rcol = -30.0, 30.0, YQ, YQ + 66.0, 6.2, STONE * 0.95, 24.0, ROOF * 0.95
    else:
        x0, x1, y0, y1, h, col, hd, rcol = -32.0, 32.0, YQ, 80.0, 6.8, STONE * 0.95, 26.0, ROOF * 0.95
    objs = []
    poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    fn = stone_fn(col, course=0.42 if stage == '670' else 0.5, seed=50 + seed)
    for i in range(4):
        a, b = poly[i], poly[(i + 1) % 4]
        out = _out(a, b)
        for (p, q) in _chunks(a, b, 4.0):
            if i == 2 and stage == '724' and abs((p[0] + q[0]) / 2) < MIN_B + 1.0:
                continue
            cf = 1.0 - collapse * (0.55 + 0.4 * rng.uniform())
            hh = h * g * cf
            if hh < 0.15:
                continue
            fs = [_vface(p, q, 0.0, hh, col, fn, out, inkw=0.6)]
            ia = (p[0] - out[0] * 0.9, p[1] - out[1] * 0.9); ib = (q[0] - out[0] * 0.9, q[1] - out[1] * 0.9)
            fs.append(Face([(p[0], p[1], hh), (q[0], q[1], hh), (ib[0], ib[1], hh), (ia[0], ia[1], hh)], col * 1.04, inkw=0.4, two=True))
            fs.append(_face([(ia[0], ia[1], 0), (ib[0], ib[1], 0), (ib[0], ib[1], hh), (ia[0], ia[1], hh)], col * 0.9, (-out[0], -out[1], 0), inkw=0.4))
            objs.append(Obj(fs, closed=True, sort=True, layer=2, anchor=((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, hh / 2)))
    rg = roof * g * (1 - _cl(collapse * 2.5))
    if rg > 0.02:
        zr = h * g - 0.35
        o = np.zeros(3); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
        yy = y0 + hd * rg
        rfn = frond_fn() if stage == '670' else roof_fn(rcol, seed=60 + seed)
        objs.append(Obj([Face([(x0 + 0.9, y0 + 0.9, zr), (x1 - 0.9, y0 + 0.9, zr), (x1 - 0.9, yy, zr), (x0 + 0.9, yy, zr)], rcol,
                              mat=(rfn, o, u, v), inkw=0.6)], closed=False, layer=1, anchor=(0, (y0 + yy) / 2, zr)))
        if stage == '670':
            for xx in np.arange(x0 + 3.5, x1 - 2.0, 4.4):
                objs.append(Obj([cylinder(cam, (xx, yy, 0), 0.22, 0.0, zr, np.array([0.50, 0.40, 0.30]), inkw=0.4)], closed=False, sort=False,
                                layer=2, anchor=(xx, yy, zr / 2)))
    # mihrap (Ukbe'nin): kıble duvarından dışa taşan niş; yıkılmaz
    mh = max(h * 0.9, 3.2) * min(1.0, g * 1.3) * (1.0 if mihrab_keep else 1.0 - 0.85 * collapse)
    if mh > 0.1:
        fs = prism(_ngon(0.0, y0, 1.5, 10, 0.0)[5:] + [(1.5, y0)], 0.0, mh, col * 1.05, inkw=0.6, emit=mihrab_emit)
        nf = fs[5]                       # (1.5, y0) → (-1.5, y0): harime bakan yüz
        nf.mat = (niche_fn(col * 1.05, mh), np.array([1.5, y0 + 0.01, 0.0]), np.array([-1.0, 0, 0]), np.array([0, 0, 1.0]))
        objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=(0.0, y0 - 0.8, mh / 2)))
    if guard > 0.01:
        gh = 3.0 * guard
        for (p, q) in (((-3.4, y0 - 3.0), (3.4, y0 - 3.0)), ((3.4, y0 - 3.0), (3.4, y0 + 3.4)), ((3.4, y0 + 3.4), (-3.4, y0 + 3.4)),
                       ((-3.4, y0 + 3.4), (-3.4, y0 - 3.0))):
            fs = prism(_rect(min(p[0], q[0]) - 0.35, max(p[0], q[0]) + 0.35, min(p[1], q[1]) - 0.35, max(p[1], q[1]) + 0.35),
                       0.0, gh, STONE * 1.05, inkw=0.5, emit=0.25 * guard)
            objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, gh / 2)))
    if stage == '724' and min1 > 0:
        objs += minaret(cam, min1)
    for o_ in objs:
        if alpha < 1.0:
            for f in o_.faces:
                f.alpha = alpha
    return objs


def dar_imara(cam, g=1.0, col=MUD):
    """Hükümet konağı (dârü'l-imâre), temsilî: kıble duvarının arkasında, köşe burçlu kare yapı."""
    if g <= 0.01:
        return []
    x0, x1, y0, y1 = -14.0, 14.0, YQ - 36.0, YQ - 10.0
    h = 6.2 * g
    objs = []
    poly = _rect(x0, x1, y0, y1)
    fn = stone_fn(col, course=0.42, doors=(14.0,), dzs=2.0, dr=0.9, seed=71)
    for i in range(4):
        a, b = poly[i], poly[(i + 1) % 4]
        out = _out(a, b)
        objs.append(Obj(wall_seg(a, b, h, out, col, fn if i == 2 else stone_fn(col, course=0.42, seed=72 + i), t=1.2, merl=g > 0.98,
                                 mstep=1.4), closed=True, sort=True, layer=2, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h / 2)))
    for (cx, cy) in poly:
        objs.append(Obj(prism(_rect(cx - 2.0, cx + 2.0, cy - 2.0, cy + 2.0), 0.0, h + 1.4 * g, col * 0.97, inkw=0.55), closed=True, sort=True,
                        layer=2, anchor=(cx, cy, h / 2)))
    # iç blok (iki katlı oda dizisi)
    fs = prism(_rect(x0 + 1.2, x1 - 1.2, y0 + 1.2, y0 + 9.0), 0.0, h * 0.95, col * 1.03, inkw=0.5)
    objs.append(Obj(fs, closed=True, sort=True, layer=2, anchor=(0, y0 + 5, h / 2)))
    return objs


def tents(cam, n=90, seed=3, avoid=(-26.0, 26.0, YQ - 40.0, YQ + 44.0), r0=30.0, r1=170.0, far=400.0, grow=1.0):
    from .eyup import tent
    rng = np.random.default_rng(seed)
    objs = []
    cols = [(0.94, 0.90, 0.82), (0.88, 0.82, 0.70), (0.80, 0.70, 0.56), (0.92, 0.86, 0.76), (0.70, 0.58, 0.46)]
    k = 0
    while len(objs) < n and k < n * 6:
        k += 1
        a = rng.uniform(0, 2 * math.pi)
        rr = r0 + (r1 - r0) * math.sqrt(rng.uniform())
        x, y = math.cos(a) * rr, math.sin(a) * rr + YQ / 2
        if avoid[0] < x < avoid[1] and avoid[2] < y < avoid[3]:
            continue
        if math.hypot(x - cam.pos[0], y - cam.pos[1]) > far:
            continue
        R = rng.uniform(2.4, 3.6)
        g = _cl(grow * 1.5 - rng.uniform() * 0.5)
        if g <= 0.05:
            continue
        objs.append(tent(cam, x, y, R, rng.uniform(4.0, 5.2) * g, cols[int(rng.integers(0, len(cols)))], flag=rng.uniform() < 0.18 and g > 0.9))
    return objs


def camp_rows(cam, far=360.0, seed=11):
    """Ordugâh: sıra sıra çadırlar (sokak aralıklı), arada yer yer bayrak."""
    from .eyup import tent
    rng = np.random.default_rng(seed)
    cols = [(0.94, 0.90, 0.82), (0.88, 0.82, 0.70), (0.80, 0.70, 0.56), (0.92, 0.86, 0.76), (0.70, 0.58, 0.46)]
    objs = []
    for i, x in enumerate(np.arange(-150.0, 151.0, 11.0)):
        for j, y in enumerate(np.arange(-200.0, 140.0, 12.0)):
            if i % 5 == 2 or j % 6 == 3 or rng.uniform() < 0.12:
                continue
            xx, yy = x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0)
            R = rng.uniform(2.4, 3.4)
            hh = rng.uniform(3.8, 5.0)
            fl = rng.uniform() < 0.1
            c = cols[int(rng.integers(0, len(cols)))]
            d = math.hypot(xx - cam.pos[0], yy - cam.pos[1])
            if d > far or d < 13.0 or cam.depth(np.array([xx, yy, 2.0])) < 1.0:
                continue
            objs.append(tent(cam, xx, yy, R, hh, c, flag=fl))
    return objs


# ---------- Medine: surlar, evler ----------
MED_N, MED_E = 104.0, 58.0          # surun kuzey ve doğu hattı (cami kuzeydoğu köşede)
MED_W, MED_S = -460.0, -470.0
_R = np.random.default_rng(670)


def _in_mosque_zone(x, y):
    return -48.0 < x < 47.0 and -60.0 < y < 92.0


HOUSES = []
for _i, _x in enumerate(np.arange(-430.0, 50.0, 12.5)):
    for _j, _y in enumerate(np.arange(-440.0, 96.0, 12.5)):
        if _i % 6 == 3 or _j % 7 == 2:
            continue
        if _in_mosque_zone(_x, _y) or _R.uniform() < 0.07:
            continue
        _w = 12.5 - _R.uniform(0.8, 2.8)
        _d = 12.5 - _R.uniform(0.8, 2.8)
        HOUSES.append((_x + _R.uniform(-0.6, 0.6), _y + _R.uniform(-0.6, 0.6), _w, _d, _R.uniform(4.2, 8.4), _R.uniform(-3, 3),
                       int(_R.integers(0, 1000))))
OUT_HOUSES = []
while len(OUT_HOUSES) < 170:
    _a = _R.uniform(-0.4, 2.0)
    _rr = _R.uniform(110.0, 620.0)
    _x, _y = math.cos(_a) * _rr, math.sin(_a) * _rr
    if _x < MED_E + 14 and _y < MED_N + 14:
        continue
    OUT_HOUSES.append((_x, _y, _R.uniform(8, 14), _R.uniform(8, 14), _R.uniform(5, 10), _R.uniform(-20, 20), int(_R.integers(0, 1000))))
TREES = []
while len(TREES) < 320:
    _x, _y = _R.uniform(-300, 700), _R.uniform(-300, 800)
    if _x < MED_E + 10 and _y < MED_N + 10:
        continue
    TREES.append((_x, _y, _R.uniform(3.5, 5.5)))
HOUSE_COLS = [(0.96, 0.95, 0.91), (0.93, 0.92, 0.88), (0.95, 0.93, 0.86), (0.90, 0.89, 0.86), (0.97, 0.96, 0.93)]


def flat_house(x, y, w, d, h, rot, col, seed=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(a, b):
        return (x + a * c - b * s, y + a * s + b * c)
    base = [P(-w / 2, -d / 2), P(w / 2, -d / 2), P(w / 2, d / 2), P(-w / 2, d / 2)]
    fs = []
    fn = house_fn(col, seed)
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], np.asarray(col), mat=(fn, o, u, v), inkw=0.5))
    fs.append(Face([(p[0], p[1], h) for p in base], np.asarray(col) * 0.93, inkw=0.45))
    return Obj(fs, closed=True, layer=2, anchor=(x, y, h / 2))


def olive(cam, x, y, h):
    from .models import dome as _dome
    return Obj([cylinder(cam, (x, y, 0), 0.25, 0, h * 0.45, np.array([0.42, 0.34, 0.26]), inkw=0.4),
                _dome(cam, (x, y, h * 0.35), h * 0.42, OLIVE * (0.95 + 0.1 * math.cos(y)), hr=1.0, point=0.0)], closed=False, sort=False,
               anchor=(x, y, h / 2), layer=2)


def city_walls(cam, far=700.0, lit=0.0):
    """Medine surları (tuğla, dendanlı, kare burçlu): kuzey ve doğu kolları caminin yanından geçer."""
    from scenes_v01 import visible
    objs = []
    lines = [((MED_E, MED_N), (MED_W, MED_N), (0.0, 1.0)), ((MED_E, MED_S), (MED_E, MED_N), (1.0, 0.0))]
    for (a, b, out) in lines:
        for (p, q) in _chunks(a, b, 40.0):
            mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            if math.hypot(mid[0] - cam.pos[0], mid[1] - cam.pos[1]) > far or not visible(cam, (mid[0], mid[1], 5.0), 500):
                continue
            fs = wall_seg(p, q, 9.0, out, BRICK, stone_fn(BRICK, course=0.3, seed=80), t=3.0, merl=True, mstep=1.7)
            cx, cy = q[0], q[1]
            fs += prism(_rect(cx - 3.5 + out[0] * 3.0, cx + 3.5 + out[0] * 3.0, cy - 3.5 + out[1] * 3.0, cy + 3.5 + out[1] * 3.0), 0.0, 11.0,
                        BRICK * 0.97, inkw=0.55)
            objs.append(Obj(fs, closed=True, sort=True, layer=2, anchor=(mid[0], mid[1], 4.5)))
    return objs


def city(cam, far=650.0, near=0.0, margin=320, avoid=None, walls=True, trees=True, outside=True):
    from scenes_v01 import visible
    objs = []
    cp = cam.pos
    for (x, y, w, d, h, rot, seed) in HOUSES + (OUT_HOUSES if outside else []):
        dd = math.hypot(x - cp[0], y - cp[1])
        if dd > far or dd < near:
            continue
        if avoid and any(a0 < x < a1 and b0 < y < b1 for (a0, a1, b0, b1) in avoid):
            continue
        if visible(cam, (x, y, h / 2), margin):
            objs.append(flat_house(x, y, w, d, h, rot, HOUSE_COLS[seed % 5], seed))
    if walls:
        objs += city_walls(cam, far=far)
    if trees:
        for (x, y, h) in TREES:
            if math.hypot(x - cp[0], y - cp[1]) < far and visible(cam, (x, y, h / 2), margin):
                objs.append(olive(cam, x, y, h))
    return objs


def ground(seed=7, town=True, court=True):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 5.0, seed) + 0.4 * vnoise(x, y, 1.3, seed + 3)
        nb = vnoise(x, y, 60.0, seed + 5)
        field = np.array([0.80, 0.70, 0.50])[None] * (0.9 + 0.14 * n)[:, None]
        green = np.array([0.58, 0.60, 0.38])[None] * (0.9 + 0.14 * n)[:, None]
        field = field * (1 - (0.5 * np.clip((nb - 0.45) * 3, 0, 1))[:, None]) + green * (0.5 * np.clip((nb - 0.45) * 3, 0, 1))[:, None]
        if not town:
            return field
        st = np.array([0.86, 0.81, 0.70])[None] * (0.9 + 0.12 * n)[:, None]
        inside = (x < MED_E) & (y < MED_N) & (x > MED_W - 20) & (y > MED_S - 20)
        c = np.where(inside[:, None], st, field)
        if court:
            xe = np.where(y <= 0, 37.0, 37.0 + (33.6 - 37.0) * np.clip(y / 80.0, 0, 1))
            xw = np.where(y <= 0, -37.0, -37.0 + (-34.4 + 37.0) * np.clip(y / 80.0, 0, 1))
            cin = (y > 0) & (y < 80) & (x > xw) & (x < xe)
            sl = (np.floor(x / 1.6) + np.floor(y / 1.6)) % 2
            mar = MARBLE[None] * (0.92 + 0.05 * sl + 0.04 * n)[:, None]
            jt = ((x % 1.6) < 0.06) | ((y % 1.6) < 0.06)
            mar = np.where(jt[:, None], mar * 0.9, mar)
            c = np.where(cin[:, None], mar, c)
        return c
    return Obj([Face([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], np.array([0.80, 0.70, 0.50]),
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0)
