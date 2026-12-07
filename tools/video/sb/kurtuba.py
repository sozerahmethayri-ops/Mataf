# Kurtuba Ulucamii (temsilî model). Ölçüler TDV İslâm Ansiklopedisi "Kurtuba Ulucamii" maddesine göre şematik:
# ilk yapı (786) on bir nef ve revaklı avlu, II. Abdurrahman (848) kıble duvarını 25 m ileri taşır, II. Hakem (961)
# on iki kemer bölmesi ekler ve maksûre kubbelerini kurar, el-Mansûr (987) doğuya sekiz nef ekler; bütün yapı ≈ 180 × 150 m.
# Eksen: x doğu, y kuzey, z yukarı. Kıble güneyde (-y); avlu kuzeyde.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise
from .aqsa import cypress

NAVE, NAVE_C, BAY = 7.9, 8.9, 3.125
XW = NAVE_C / 2 + 5 * NAVE            # 43.95: ilk caminin batı ve doğu duvarı ±XW
XE = XW + 8 * NAVE                    # 107.15: el-Mansûr'un doğu duvarı
Y_HALL_N = 37.5                       # harim ile avlu arası
Y_Q = {786: 0.0, 848: -25.0, 961: -62.5}
Y_C1, Y_CN = 73.5, 111.5              # ilk avlu ve genişletilmiş avlu kuzey duvarı
H_WALL, EAVE, RIDGE = 10.8, 11.2, 13.4
EDGES0 = [-XW + NAVE * k for k in range(6)] + [NAVE_C / 2 + NAVE * k for k in range(6)]
EDGES1 = [XW + NAVE * k for k in range(1, 9)]
MIHRAB = (0.0, -62.5)
MAQSURA = [(0.0, -59.4), (-8.4, -59.4), (8.4, -59.4), (0.0, -28.1)]
MINARET = (0.0, Y_CN + 1.0)
CATH = (8.0, 62.0, -26.0, -6.0)       # katedral (XVI. yy.) taban dikdörtgeni, temsilî

STONE = np.array([0.86, 0.74, 0.56])  # Kurtuba kalkeri, bal rengi
STONE_D = STONE * 0.9
TILE = np.array([0.72, 0.43, 0.31])
RED = np.array([0.68, 0.25, 0.18])
WHITE = np.array([0.94, 0.90, 0.81])
SHADE = np.array([0.24, 0.18, 0.15])
LEAF = np.array([0.30, 0.44, 0.26])
WATER = np.array([0.42, 0.55, 0.56])
HOUSE_W = np.array([0.94, 0.92, 0.87])


def _orient(pts, out):
    """Yüzün normali `out` yönüne baksın diye köşe sırasını düzeltir."""
    f = Face(pts, (1, 1, 1))
    return pts if float(np.dot(f.n, out)) >= 0 else pts[::-1]


def _face(pts, col, out, **kw):
    return Face(_orient([tuple(p) for p in pts], np.asarray(out, np.float64)), col, **kw)


# ---------- dokular ----------
def stone_fn(base=STONE, course=0.55):
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.4, 7)
        c = base[None] * (0.94 + 0.08 * n)[:, None]
        line = (v % course) < 0.05
        return np.where(line[:, None], c * 0.9, c)
    return fn


def gate_fn(base=STONE, centers=(12.5,), w=2.3, zs=4.3):
    """Payandalar arasında mihrabı andıran kapılar (at nalı kemerli, almaşık taşlı çerçeve); centers: kapı ortaları (u, m)."""
    base = np.asarray(base)
    cs = np.asarray(centers, np.float64)

    def fn(u, v, P):
        n = vnoise(u, v, 1.4, 7)
        c = base[None] * (0.94 + 0.08 * n)[:, None]
        c = np.where(((v % 0.55) < 0.05)[:, None], c * 0.9, c)
        d = u[:, None] - cs[None]
        uc = d[np.arange(len(u)), np.argmin(np.abs(d), axis=1)]
        r = w * 0.62
        dist = np.hypot(uc, v - zs)
        hole = ((np.abs(uc) < 0.88 * r) & (v < zs)) | ((dist < r) & (v >= zs - 0.47 * r))
        ring = (dist >= r) & (dist < r + 0.42) & (v >= zs - 0.47 * r)
        ang = np.arctan2(v - zs, uc)
        vs = (np.floor((ang + math.pi) / (math.pi / 9)) % 2) == 0
        frame = (np.abs(uc) < r + 0.75) & (v < zs + r + 0.75) & ~hole & ~ring
        c = np.where(frame[:, None], c * 1.06, c)
        c = np.where(ring[:, None], np.where(vs[:, None], RED[None], WHITE[None]), c)
        return np.where(hole[:, None], SHADE[None] * 1.4, c)
    return fn


def arcade_fn(base=STONE, bay=3.95, zs=4.6, r=1.45, lit=0.0):
    """Avluya bakan cephe ve revaklar: at nalı kemerli açıklıklar, kırmızı-beyaz kemer taşları."""
    base = np.asarray(base)
    warm = np.array([0.98, 0.78, 0.46])

    def fn(u, v, P):
        n = vnoise(u, v, 1.4, 9)
        c = base[None] * (0.94 + 0.07 * n)[:, None]
        uc = (u % bay) - bay / 2
        dist = np.hypot(uc, v - zs)
        hole = ((np.abs(uc) < 0.88 * r) & (v < zs)) | ((dist < r) & (v >= zs - 0.47 * r))
        ring = (dist >= r) & (dist < r + 0.45) & (v >= zs - 0.47 * r)
        ang = np.arctan2(v - zs, uc)
        vs = (np.floor((ang + math.pi) / (math.pi / 11)) % 2) == 0
        c = np.where(ring[:, None], np.where(vs[:, None], RED[None], WHITE[None]), c)
        inner = SHADE[None] if lit <= 0 else (SHADE * (1 - lit) + warm * lit)[None]
        c = np.where(hole[:, None], inner, c)
        if lit > 0:
            return c, (hole * lit * 0.75).astype(np.float64)
        return c
    return fn


def window_fn(base, step=7.0, w=1.6, z0=12.0, z1=20.0, lit=0.0):
    """Katedral cephesi: yüksek, yuvarlak kemerli pencereler."""
    base = np.asarray(base)
    warm = np.array([1.0, 0.80, 0.48])

    def fn(u, v, P):
        n = vnoise(u, v, 1.6, 4)
        c = base[None] * (0.95 + 0.06 * n)[:, None]
        uc = (u % step) - step / 2
        top = z1 - w / 2
        hole = (np.abs(uc) < w / 2) & (v > z0) & ((v < top) | (np.hypot(uc, v - top) < w / 2))
        inner = SHADE[None] if lit <= 0 else (SHADE * (1 - lit) + warm * lit)[None]
        c = np.where(hole[:, None], inner, c)
        if lit > 0:
            return c, (hole * lit * 0.8).astype(np.float64)
        return c
    return fn


def _wall_box(a, b, z1, out, col, fn=None, t=1.3, z0=0.0):
    """a→b doğrultusunda, dış yüzü a-b çizgisinde, içe doğru t kalınlığında duvar (dış yüze doku)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    out = np.asarray(out, np.float64)
    ia, ib = a - out * t, b - out * t
    fs = []
    o, u, v = frame_uv(tuple(a), tuple(b))
    fs.append(_face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col, (out[0], out[1], 0),
                    mat=(fn, np.array([o[0], o[1], z0]), u, v) if fn is not None else None, inkw=0.7))
    fs.append(_face([(ia[0], ia[1], z0), (ib[0], ib[1], z0), (ib[0], ib[1], z1), (ia[0], ia[1], z1)], col * 0.92, (-out[0], -out[1], 0), inkw=0.5))
    fs.append(_face([(a[0], a[1], z1), (b[0], b[1], z1), (ib[0], ib[1], z1), (ia[0], ia[1], z1)], col * 1.04, (0, 0, 1), inkw=0.5))
    return fs


def _merlons(a, b, z, out, col, step=1.9, w=1.0, h=1.15):
    """Basamaklı mazgal dişleri (iki yüzlü tek yüz)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    prof = [(0, 0), (1, 0), (1, 0.42), (0.84, 0.42), (0.84, 0.74), (0.66, 0.74), (0.66, 1.0), (0.34, 1.0), (0.34, 0.74),
            (0.16, 0.74), (0.16, 0.42), (0, 0.42)]
    fs = []
    n = int(L // step)
    off = (L - n * step) / 2
    for k in range(n):
        s0 = off + k * step + (step - w) / 2
        pts = [(a[0] + t[0] * (s0 + px * w), a[1] + t[1] * (s0 + px * w), z + py * h) for px, py in prof]
        fs.append(_face(pts, col, (out[0], out[1], 0), two=True, inkw=0.45))
    return fs


def _buttresses(a, b, z1, out, col, step=12.5, w=2.2, d=1.5):
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    out = np.asarray(out, np.float64)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    fs = []
    n = int(L // step)
    for k in range(1, n + 1):
        s = k * L / (n + 1)
        c = a + t * s
        base = [c - t * w / 2, c + t * w / 2, c + t * w / 2 + out * d, c - t * w / 2 + out * d]
        base = [(p[0], p[1]) for p in base]
        if np.cross(np.r_[base[1][0] - base[0][0], base[1][1] - base[0][1], 0], np.r_[base[2][0] - base[1][0], base[2][1] - base[1][1], 0])[2] < 0:
            base = base[::-1]
        fs += prism(base, 0, z1 + 0.5, col * 0.97, inkw=0.6)
    return fs


# ---------- cami ----------
def extent(stage):
    """(x0, x1, y_kıble, y_avlu_kuzey) aşamaya göre."""
    if stage == 786:
        return -XW, XW, Y_Q[786], Y_C1
    if stage == 848:
        return -XW, XW, Y_Q[848], Y_C1
    if stage == 961:
        return -XW, XW, Y_Q[961], Y_CN
    return -XW, XE, Y_Q[961], Y_CN


def naves(stage):
    edges = EDGES0 + (EDGES1 if stage not in (786, 848, 961) else [])
    return [(edges[k], edges[k + 1]) for k in range(len(edges) - 1)]


def nave_roofs(stage, roof=1.0, hl=None, col=TILE):
    """Her nefin üstünde kuzey-güney uzanan beşik çatı. hl: {nef indisi: parlaklık}."""
    x0, x1, yq, yc = extent(stage)
    if roof <= 0.01:
        return []
    ridge = EAVE + (RIDGE - EAVE) * roof
    objs = []
    for k, (xa, xb) in enumerate(naves(stage)):
        xm = (xa + xb) / 2
        g = 1.0 + (0.08 * math.sin(k * 2.3))
        c = col * g
        e = 0.0
        if hl and k in hl:
            e = hl[k]
            c = c * (1 - 0.35 * e) + np.array([1.0, 0.86, 0.52]) * 0.35 * e
        y0, y1 = yq, Y_HALL_N
        fs = [_face([(xa, y0, EAVE), (xa, y1, EAVE), (xm, y1, ridge), (xm, y0, ridge)], c * 0.96, (-1, 0, 1), inkw=0.55, emit=0.3 * e),
              _face([(xb, y0, EAVE), (xb, y1, EAVE), (xm, y1, ridge), (xm, y0, ridge)], c, (1, 0, 1), inkw=0.55, emit=0.3 * e),
              _face([(xa, y1, EAVE), (xb, y1, EAVE), (xm, y1, ridge)], STONE * 0.98, (0, 1, 0), inkw=0.5),
              _face([(xa, y0, EAVE), (xb, y0, EAVE), (xm, y0, ridge)], STONE * 0.94, (0, -1, 0), inkw=0.5)]
        objs.append(Obj(fs, closed=True, layer=3, anchor=(xm, (y0 + y1) / 2, ridge)))
    return objs


def mosque(cam, stage=987, grow=1.0, roof=1.0, cath=0.0, lit=0.0, merlons=True, trees=True, minaret=None, hl=None):
    x0, x1, yq, yc = extent(stage)
    objs = []
    h = H_WALL * grow
    if h < 0.2:
        return objs
    # dış duvarlar (güney, doğu, kuzey, batı) + payandalar + mazgallar
    sides = [((x0, yq), (x1, yq), (0, -1)), ((x1, yq), (x1, yc), (1, 0)), ((x1, yc), (x0, yc), (0, 1)), ((x0, yc), (x0, yq), (-1, 0))]
    for k, (a, b, out) in enumerate(sides):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        sp = L / (int(L // 12.5) + 1)   # payanda aralığı (_buttresses ile aynı)
        fn = gate_fn(centers=[sp * (j + 0.5) for j in range(1, int(L // 12.5), 2)]) if k in (1, 3) else stone_fn()
        fs = _wall_box(a, b, h, out, STONE, fn)
        fs += _buttresses(a, b, h, out, STONE)
        if merlons and grow > 0.98:
            fs += _merlons(a, b, h, out, STONE * 1.02)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h / 2)
        objs.append(Obj(fs, closed=False, layer=2, anchor=mid))
    # harimin avluya bakan cephesi
    fac = _wall_box((x0, Y_HALL_N), (x1, Y_HALL_N), min(h, EAVE), (0, 1), STONE * 0.98, arcade_fn(lit=lit))
    objs.append(Obj(fac, closed=False, layer=2, anchor=((x0 + x1) / 2, Y_HALL_N, h / 2)))
    # avlu zemini ve revaklar (doğu, kuzey, batı)
    if grow > 0.6:
        gp = min(1.0, (grow - 0.6) / 0.4)
        objs.append(Obj([Face([(x0 + 1, Y_HALL_N + 0.5, 0.04), (x1 - 1, Y_HALL_N + 0.5, 0.04), (x1 - 1, yc - 1, 0.04), (x0 + 1, yc - 1, 0.04)],
                              np.array([0.84, 0.76, 0.62]), ink=False)], closed=False, layer=0, sort=False))
        D = 6.0
        zr = 7.2 * gp
        for (a, b, inw) in (((x1 - 1.3, Y_HALL_N), (x1 - 1.3, yc - 1.3), (-1, 0)), ((x1 - 1.3, yc - 1.3), (x0 + 1.3, yc - 1.3), (0, -1)),
                            ((x0 + 1.3, yc - 1.3), (x0 + 1.3, Y_HALL_N), (1, 0))):
            a = np.asarray(a); b = np.asarray(b); inw = np.asarray(inw, np.float64)
            fa, fb = a + inw * D, b + inw * D
            o, u, v = frame_uv(tuple(fa), tuple(fb))
            fs = [_face([(fa[0], fa[1], 0), (fb[0], fb[1], 0), (fb[0], fb[1], zr), (fa[0], fa[1], zr)], STONE, (inw[0], inw[1], 0),
                        mat=(arcade_fn(bay=3.6, zs=3.4, r=1.25, lit=lit), np.array([o[0], o[1], 0.0]), u, v), inkw=0.6),
                  _face([(a[0], a[1], zr + 0.9), (b[0], b[1], zr + 0.9), (fb[0], fb[1], zr), (fa[0], fa[1], zr)], TILE * 0.95, (inw[0], inw[1], 3), inkw=0.5)]
            objs.append(Obj(fs, closed=False, layer=2, anchor=((fa[0] + fb[0]) / 2, (fa[1] + fb[1]) / 2, zr / 2)))
        if trees:
            objs += orange_trees(cam, stage, gp)
    # çatılar
    if grow > 0.98:
        objs += nave_roofs(stage, roof, hl)
    # mihrap odası (kıble duvarının dışına taşan sekizgen)
    mx, my = MIHRAB if stage != 786 else (0.0, Y_Q[786])
    if stage == 848:
        my = Y_Q[848]
    base = [(mx + 4.2 * math.cos(math.pi / 8 + k * math.pi / 4), my - 3.6 + 4.2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    objs.append(Obj(prism(base, 0, min(h, 9.0), STONE * 0.97, inkw=0.6), closed=True, layer=2, anchor=(mx, my - 3.6, 4.5)))
    # maksûre kubbeleri (961 ve sonrası): sekizgen kasnak, kiremit külah
    if stage in (961, 987) and grow > 0.98 and roof > 0.9:
        for (qx, qy) in MAQSURA:
            b8 = [(qx + 3.3 * math.cos(math.pi / 8 + k * math.pi / 4), qy + 3.3 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
            fs = prism(b8, RIDGE - 0.6, RIDGE + 1.8, STONE * 1.02, inkw=0.6)
            fs.append(cone(cam, (qx, qy, 0), 3.7, RIDGE + 1.8, RIDGE + 4.4, TILE * 0.92, inkw=0.6))
            objs.append(Obj(fs, closed=True, sort=True, layer=4, anchor=(qx, qy, RIDGE + 2)))
    # minare (III. Abdurrahman, 951): kare gövde, şerefe, üst köşk
    show_min = (stage in (961, 987)) if minaret is None else minaret
    if show_min and grow > 0.98:
        objs.append(minaret_obj(cam, *MINARET, lit=lit))
    if cath > 0.01 and stage == 987:
        objs += cathedral(cam, cath, lit)
    return objs


def orange_trees(cam, stage, a=1.0):
    """Avludaki portakal ağaçları: nef eksenleri doğrultusunda sıralar (revakların altına girmez)."""
    from .hira import boulder
    x0, x1, yq, yc = extent(stage)
    objs = []
    for k, (xa, xb) in enumerate(naves(stage)):
        xm = (xa + xb) / 2
        if xm < x0 + 8.5 or xm > x1 - 8.5:
            continue
        y = Y_HALL_N + 6.8
        j = 0
        while y < yc - 9.0:
            r = 1.75 * a * (0.9 + 0.12 * math.sin(k * 3.1 + j * 1.7))
            if r > 0.25:
                col = LEAF * (0.92 + 0.1 * math.sin(k + j * 2.0))
                ob = boulder((xm, y, 1.0 + 1.05 * r), r, 900 + k * 37 + j, col=col, squash=(1.0, 1.0, 0.9), rot=k * 0.9 + j)
                ob.faces.append(cylinder(cam, (xm, y, 0), 0.14, 0.0, 1.2 + 0.4 * r, np.array([0.42, 0.33, 0.25]), inkw=0.3))
                ob.closed = False
                objs.append(ob)
            y += 6.6
            j += 1
    return objs


def minaret_obj(cam, x, y, lit=0.0):
    w, w2 = 4.1, 2.6
    fs = []
    sq = lambda r: [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
    for k, (a, b) in enumerate(zip(sq(w), sq(w)[1:] + sq(w)[:1])):
        o, u, v = frame_uv(a, b)
        fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], 33.0), (a[0], a[1], 33.0)], STONE,
                       mat=(window_fn(STONE, step=2 * w, w=1.3, z0=18.0, z1=22.5, lit=lit), np.array([o[0], o[1], 0.0]), u, v), inkw=0.7))
    fs.append(Face([(p[0], p[1], 33.0) for p in sq(w)], STONE * 1.04, inkw=0.6))
    fs += prism(sq(w + 0.55), 33.0, 34.0, STONE * 1.05, inkw=0.6)
    fs += prism(sq(w2), 34.0, 40.5, STONE, inkw=0.6)
    fs.append(dome(cam, (x, y, 40.5), 2.5, STONE * 1.02, hr=1.0, point=0.15))
    ob = Obj(fs, closed=True, sort=True, anchor=(x, y, 20.0), layer=4)
    return ob


def _gable_block(bx0, bx1, by0, by1, h, rise, axis, col, lit, win=True, step=6.8):
    """Pencereli dört duvar + beşik çatı (axis 'x': mahya x boyunca, 'y': y boyunca)."""
    fs = []
    sides = [((bx0, by0), (bx1, by0), (0, -1)), ((bx1, by0), (bx1, by1), (1, 0)), ((bx1, by1), (bx0, by1), (0, 1)), ((bx0, by1), (bx0, by0), (-1, 0))]
    for (a, b, out) in sides:
        o, u, v = frame_uv(a, b)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(round(L / step)))
        mat = (window_fn(col, step=L / n, w=1.7, z0=h - 11.5, z1=h - 3.2, lit=lit), np.array([o[0], o[1], 0.0]), u, v) if win else None
        fs.append(_face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], col, (out[0], out[1], 0), mat=mat, inkw=0.7))
    if axis == 'x':
        ym = (by0 + by1) / 2
        fs.append(_face([(bx0, by0, h), (bx1, by0, h), (bx1, ym, h + rise), (bx0, ym, h + rise)], TILE * 0.86, (0, -1, 2), inkw=0.6))
        fs.append(_face([(bx0, by1, h), (bx1, by1, h), (bx1, ym, h + rise), (bx0, ym, h + rise)], TILE * 0.8, (0, 1, 2), inkw=0.6))
        fs.append(_face([(bx0, by0, h), (bx0, by1, h), (bx0, ym, h + rise)], col * 0.97, (-1, 0, 0), inkw=0.6))
        fs.append(_face([(bx1, by0, h), (bx1, by1, h), (bx1, ym, h + rise)], col * 0.97, (1, 0, 0), inkw=0.6))
    else:
        xm = (bx0 + bx1) / 2
        fs.append(_face([(bx0, by0, h), (bx0, by1, h), (xm, by1, h + rise), (xm, by0, h + rise)], TILE * 0.84, (-1, 0, 2), inkw=0.6))
        fs.append(_face([(bx1, by0, h), (bx1, by1, h), (xm, by1, h + rise), (xm, by0, h + rise)], TILE * 0.9, (1, 0, 2), inkw=0.6))
        fs.append(_face([(bx0, by0, h), (bx1, by0, h), (xm, by0, h + rise)], col * 0.97, (0, -1, 0), inkw=0.6))
        fs.append(_face([(bx0, by1, h), (bx1, by1, h), (xm, by1, h + rise)], col * 0.97, (0, 1, 0), inkw=0.6))
    return fs


def cathedral(cam, g=1.0, lit=0.0):
    """XVI. yüzyıl katedrali (temsilî): harimin ortasından yükselen haç planlı gövde (doğu-batı nef, kuzey-güney kol),
    payandalar, kesişmede fener kubbe. Dinî simge çizilmez."""
    x0, x1, y0, y1 = CATH
    col = np.array([0.88, 0.82, 0.70])
    base = RIDGE - 2.0
    hn = base + (26.0 - base) * g
    ht = base + (29.5 - base) * g
    ym = (y0 + y1) / 2
    ny0, ny1 = ym - 7.0, ym + 7.0
    tx0, tx1 = 29.0, 42.0
    ty0, ty1 = y0 - 2.5, y1 + 2.5
    objs = []
    objs.append(Obj(_gable_block(x0, x1, ny0, ny1, hn, 4.6 * g + 0.2, 'x', col, lit), closed=True, layer=5, anchor=((x0 + x1) / 2, ym, hn / 2)))
    objs.append(Obj(_gable_block(tx0, tx1, ty0, ty1, ht, 4.4 * g + 0.2, 'y', col * 1.02, lit), closed=True, layer=6,
                    anchor=((tx0 + tx1) / 2, ym, ht / 2 + 0.5)))
    # payandalar (nefin uzun kenarlarında, kol dışında)
    bfs = []
    for xb in (12.5, 19.0, 25.0, 46.0, 52.5, 58.5):
        for (yb, out) in ((ny0, -1), (ny1, 1)):
            q = [(xb - 0.7, yb), (xb + 0.7, yb), (xb + 0.7, yb + out * 1.9), (xb - 0.7, yb + out * 1.9)]
            if out < 0:
                q = q[::-1]
            bfs += prism(q, 0, hn - 1.2, col * 0.95, inkw=0.55)
    objs.append(Obj(bfs, closed=False, layer=5, anchor=((x0 + x1) / 2, ym, hn / 3)))
    # doğu ucunda alçak, köşeli apsis
    ab = [(x1, ny0 + 1.0), (x1 + 5.5, ny0 + 3.0), (x1 + 5.5, ny1 - 3.0), (x1, ny1 - 1.0)]
    objs.append(Obj(prism(ab, 0, hn * 0.84, col * 0.98, inkw=0.6), closed=True, layer=5, anchor=(x1 + 2.8, ym, hn * 0.4)))
    if g > 0.75:
        a = min(1.0, (g - 0.75) / 0.25)
        cx = (tx0 + tx1) / 2
        rz = ht + 4.4 * g
        b8 = [(cx + 5.0 * math.cos(math.pi / 8 + k * math.pi / 4), ym + 5.0 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        fs = prism(b8, rz - 2.0, rz + 2.6 * a, col * 1.03, inkw=0.6)
        fs.append(dome(cam, (cx, ym, rz + 2.6 * a), 5.2, np.array([0.58, 0.58, 0.58]), hr=0.8 * a + 0.05, point=0.05))
        fs.append(cylinder(cam, (cx, ym, 0), 0.9, rz + 2.6 * a + 4.0 * a, rz + 2.6 * a + 6.0 * a, col * 1.04, inkw=0.5))
        objs.append(Obj(fs, closed=True, sort=True, layer=7, anchor=(cx, ym, rz + 4)))
    return objs


def glow_lines(stage, which):
    """Vurgulanacak çizgilerin 3B noktaları (sahne 2B parıltıyla çizer)."""
    x0, x1, yq, yc = extent(stage)
    if which == 'qibla':
        return [(x0 + (x1 - x0) * k / 24, yq - 0.3, H_WALL + 0.4) for k in range(25)]
    if which == 'court':
        return [((x0 + x1) / 2, (Y_HALL_N + yc) / 2, 2.0)]
    return []


# ---------- çevre: evler, nehir, Roma köprüsü ----------
_RS = np.random.default_rng(786)
RIVER = (-245.0, -150.0)      # Vâdilkebîr (Guadalquivir) su şeridi (y)
BRIDGE_X = -30.0


def _free(x, y):
    if -XW - 18 < x < XE + 18 and Y_Q[961] - 16 < y < Y_CN + 16:
        return False
    if RIVER[0] - 14 < y < RIVER[1] + 12:
        return False
    if abs(x - BRIDGE_X) < 16 and y < -120:
        return False
    return True


HOUSES = []
while len(HOUSES) < 300:
    a = _RS.uniform(0, 2 * math.pi)
    rr = 95 + 420 * _RS.random() ** 1.25
    x, y = 32 + math.cos(a) * rr, 24 + math.sin(a) * rr
    if not _free(x, y):
        continue
    if y < RIVER[0] and _RS.random() < 0.55:
        continue
    HOUSES.append((x, y, _RS.uniform(9, 17), _RS.uniform(8, 14), _RS.uniform(6, 11), _RS.uniform(-8, 8), _RS.uniform(0, 1)))
TREES = []
while len(TREES) < 70:
    x, y = _RS.uniform(-300, 380), _RS.uniform(-300, 300)
    near_river = RIVER[1] + 2 < y < RIVER[1] + 12 or RIVER[0] - 12 < y < RIVER[0] - 2
    if (near_river or _RS.random() < 0.3) and _free(x, y) or near_river:
        TREES.append((x, y, _RS.uniform(7, 13), _RS.integers(0, 3)))


def tile_house(x, y, w, d, h, rot, k):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    loc = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    P = [(x + a * c - b * s, y + a * s + b * c) for a, b in loc]
    wall = HOUSE_W * (0.95 + 0.05 * k)
    roof = TILE * (0.9 + 0.15 * k)
    fs = prism(P, 0, h, wall, top=False, inkw=0.6)
    rh = h + 2.2
    m0 = ((P[0][0] + P[3][0]) / 2, (P[0][1] + P[3][1]) / 2)
    m1 = ((P[1][0] + P[2][0]) / 2, (P[1][1] + P[2][1]) / 2)
    cx, cy = x, y
    fs.append(_face([(P[0][0], P[0][1], h), (P[1][0], P[1][1], h), (m1[0], m1[1], rh), (m0[0], m0[1], rh)], roof,
                    ((P[0][0] + P[1][0]) / 2 - cx, (P[0][1] + P[1][1]) / 2 - cy, 2.0), inkw=0.5))
    fs.append(_face([(P[3][0], P[3][1], h), (P[2][0], P[2][1], h), (m1[0], m1[1], rh), (m0[0], m0[1], rh)], roof * 0.92,
                    ((P[3][0] + P[2][0]) / 2 - cx, (P[3][1] + P[2][1]) / 2 - cy, 2.0), inkw=0.5))
    fs.append(_face([(P[0][0], P[0][1], h), (P[3][0], P[3][1], h), (m0[0], m0[1], rh)], wall, (m0[0] - cx, m0[1] - cy, 0), inkw=0.5))
    fs.append(_face([(P[1][0], P[1][1], h), (P[2][0], P[2][1], h), (m1[0], m1[1], rh)], wall, (m1[0] - cx, m1[1] - cy, 0), inkw=0.5))
    return Obj(fs, closed=True, layer=1, anchor=(x, y, h / 2))


def palm(cam, x, y, h):
    fs = [cylinder(cam, (x, y, 0), 0.32, 0, h, np.array([0.52, 0.44, 0.34]), inkw=0.4)]
    for k in range(7):
        a = k * 2 * math.pi / 7
        tip = (x + 4.0 * math.cos(a), y + 4.0 * math.sin(a), h - 1.6)
        sd = (-math.sin(a) * 0.9, math.cos(a) * 0.9)
        fs.append(Face([(x, y, h + 0.3), (x + 2.2 * math.cos(a) + sd[0], y + 2.2 * math.sin(a) + sd[1], h + 0.4), tip,
                        (x + 2.2 * math.cos(a) - sd[0], y + 2.2 * math.sin(a) - sd[1], h + 0.4)], LEAF * 1.05, two=True, inkw=0.4))
    return Obj(fs, closed=False, sort=True, layer=2, anchor=(x, y, h))


def surroundings(cam, far=640.0, near=30.0):
    objs = []
    for (x, y, w, d, h, rot, k) in HOUSES:
        P = np.array([x, y, h / 2])
        dist = np.linalg.norm(P - cam.pos)
        if cam.depth(P) < 2 or dist > far or dist < near:
            continue
        objs.append(tile_house(x, y, w, d, h, rot, k))
    for (x, y, h, kind) in TREES:
        P = np.array([x, y, h / 2])
        if cam.depth(P) < 2 or np.linalg.norm(P - cam.pos) < near:
            continue
        if kind == 0:
            objs.append(palm(cam, x, y, h + 3))
        elif kind == 1:
            objs.append(cypress(cam, x, y, h))
        else:
            objs.append(Obj([cylinder(cam, (x, y, 0), 0.3, 0, h * 0.4, np.array([0.45, 0.36, 0.28]), inkw=0.4),
                             dome(cam, (x, y, h * 0.35), h * 0.4, LEAF * 1.08, hr=1.1, point=0.0)], closed=False, sort=False,
                            anchor=(x, y, h / 2), layer=2))
    return objs


def river(t=0.0):
    y0, y1 = RIVER
    c = WATER
    o = np.array([0.0, 0.0, 0.03]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])

    def fn(uu, vv, P):
        w = 0.5 + 0.5 * np.sin(uu * 0.08 + t * 0.6 + np.sin(vv * 0.05) * 2.0) * np.sin(vv * 0.3)
        n = vnoise(uu, vv, 9.0, 3)
        return c[None] * (0.92 + 0.10 * w + 0.06 * n)[:, None]
    water = Face([(-1400, y0, 0.03), (1400, y0, 0.03), (1400, y1, 0.03), (-1400, y1, 0.03)], c, mat=(fn, o, u, v), ink=False)
    bank_n = Face([(-1400, y1, 0.02), (1400, y1, 0.02), (1400, y1 + 9, 0.02), (-1400, y1 + 9, 0.02)], np.array([0.56, 0.58, 0.40]), ink=False)
    bank_s = Face([(-1400, y0 - 12, 0.02), (1400, y0 - 12, 0.02), (1400, y0, 0.02), (-1400, y0, 0.02)], np.array([0.58, 0.60, 0.42]), ink=False)
    return Obj([bank_n, bank_s, water], closed=False, layer=0, sort=False)


def bridge(cam, lit=0.0):
    """Roma köprüsü (temsilî, on altı kemer) ve güney ucundaki kule."""
    x = BRIDGE_X
    y0, y1 = RIVER[1] + 10, RIVER[0] - 12
    wdt, zt = 4.6, 8.6
    col = np.array([0.80, 0.70, 0.54])
    span = (y1 - y0) / 16

    def side_fn(uu, vv, P):
        n = vnoise(uu, vv, 1.2, 5)
        c = col[None] * (0.93 + 0.08 * n)[:, None]
        uc = (np.abs(uu) % span) - span / 2
        r = span * 0.36
        zs = 3.2
        hole = ((np.abs(uc) < r) & (vv < zs)) | (np.hypot(uc, vv - zs) < r)
        return np.where(hole[:, None], np.array([0.30, 0.36, 0.38])[None], c)
    objs = []
    fs = []
    for sx in (-1, 1):
        a, b = (x + sx * wdt, y0), (x + sx * wdt, y1)
        o, u, v = frame_uv(a, b)
        fs.append(_face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], zt), (a[0], a[1], zt)], col, (sx, 0, 0),
                        mat=(side_fn, np.array([o[0], o[1], 0.0]), u, v), inkw=0.6))
        fs.append(_face([(a[0], a[1], zt), (b[0], b[1], zt), (b[0], b[1], zt + 1.1), (a[0], a[1], zt + 1.1)], col * 1.03, (sx, 0, 0), inkw=0.5))
    fs.append(_face([(x - wdt, y0, zt + 0.2), (x + wdt, y0, zt + 0.2), (x + wdt, y1, zt + 0.2), (x - wdt, y1, zt + 0.2)], col * 1.05, (0, 0, 1), inkw=0.5))
    objs.append(Obj(fs, closed=False, layer=2, anchor=(x, (y0 + y1) / 2, zt / 2)))
    # güney ucundaki kule
    tx, ty = x, y1 - 9
    sq = [(tx - 6, ty - 6), (tx + 6, ty - 6), (tx + 6, ty + 6), (tx - 6, ty + 6)]
    tf = prism(sq, 0, 15.0, col, inkw=0.7)
    tf += _merlons(sq[0], sq[1], 15.0, (0, -1), col) + _merlons(sq[1], sq[2], 15.0, (1, 0), col) + \
        _merlons(sq[2], sq[3], 15.0, (0, 1), col) + _merlons(sq[3], sq[0], 15.0, (-1, 0), col)
    objs.append(Obj(tf, closed=False, layer=2, anchor=(tx, ty, 7.5)))
    return objs


# ---------- iç mekân: çift katlı kemerler ----------
COL_PAL = [np.array(c) for c in ((0.56, 0.52, 0.50), (0.62, 0.38, 0.34), (0.42, 0.46, 0.48), (0.80, 0.76, 0.68), (0.36, 0.34, 0.33), (0.66, 0.58, 0.46))]
Z_CAP, Z_IMP, Z_L, R_L = 3.15, 3.85, 4.25, 1.25
Z_U, R_U, Z_CEIL = 7.0, 1.25, 10.6
HP = 0.31


def _ring_pts(yc, zc, r_in, r_out, a0, a1, n=16):
    outer = [(yc + r_out * math.cos(a0 + (a1 - a0) * k / n), zc + r_out * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(yc + r_in * math.cos(a1 - (a1 - a0) * k / n), zc + r_in * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    return outer + inner


def vous_fn(yc, zc, r_in, r_out, base, nv=13, vivid=1.0, wall=None):
    """Kemer taşları: açıya göre sırayla kırmızı ve beyaz; halkanın dışı duvar rengi."""
    red = RED * vivid + base * (1 - vivid)
    wht = WHITE * vivid + base * (1 - vivid)
    wall = base if wall is None else np.asarray(wall)

    def fn(u, v, P):
        dy, dz = u - yc, v - zc
        dist = np.hypot(dy, dz)
        ang = np.arctan2(dz, dy)
        idx = np.floor((ang + math.pi) / (math.pi / nv)).astype(int)
        ring = (dist >= r_in - 0.02) & (dist <= r_out + 0.02)
        c = np.where((idx % 2 == 0)[:, None], red[None], wht[None])
        n = vnoise(u, v, 0.8, 3)
        c = c * (0.95 + 0.07 * n)[:, None]
        joint = np.abs(((ang + math.pi) / (math.pi / nv)) % 1.0 - 0.5) > 0.47
        c = np.where(joint[:, None], c * 0.8, c)
        return np.where(ring[:, None], c, wall[None] * (0.95 + 0.06 * n)[:, None])
    return fn


def forest(cam, xs, y0, y1, vivid=1.0, hl_low=0.0, hl_up=0.0, rng_far=70.0):
    """Kıble duvarına dik uzanan kemer dizileri (x = sabit çizgiler), sütunlar y = k*BAY."""
    objs = []
    wall = np.array([0.86, 0.78, 0.64])
    k0, k1 = int(math.floor(y0 / BAY)), int(math.ceil(y1 / BAY))
    for xa in xs:
        side = 1.0 if cam.pos[0] > xa else -1.0
        for k in range(k0, k1 + 1):
            yk = k * BAY
            P = np.array([xa, yk, 4.0])
            if cam.depth(P) < -3 or np.linalg.norm(P - cam.pos) > rng_far:
                continue
            ci = int(abs(k * 7 + int(xa * 3)) % len(COL_PAL))
            colc = COL_PAL[ci]
            fs = [cylinder(cam, (xa, yk, 0), 0.24, 0.0, Z_CAP, colc, inkw=0.5)]
            fs += prism([(xa - 0.42, yk - 0.40), (xa + 0.42, yk - 0.40), (xa + 0.42, yk + 0.40), (xa - 0.42, yk + 0.40)], Z_CAP, Z_IMP,
                        np.array([0.90, 0.84, 0.70]), inkw=0.5)
            fs += prism([(xa - 0.45, yk - HP), (xa + 0.45, yk - HP), (xa + 0.45, yk + HP), (xa - 0.45, yk + HP)], Z_IMP, Z_CEIL, wall, top=False, inkw=0.5)
            objs.append(Obj(fs, closed=False, sort=True, layer=2, anchor=(xa, yk, 3.0)))
            # bölme: k ile k+1 arası
            if k < k1:
                yc = yk + BAY / 2
                o = np.array([xa, 0.0, 0.0]); u = np.array([0.0, 1.0, 0.0]); v = np.array([0.0, 0.0, 1.0])
                lo = _ring_pts(yc, Z_L, R_L, R_L + 0.5, -0.49, math.pi + 0.49)
                f_lo = _face([(xa, a, b) for (a, b) in lo], wall, (side, 0, 0), two=True, inkw=0.55,
                             mat=(vous_fn(yc, Z_L, R_L, R_L + 0.5, wall, 13, vivid), o, u, v))
                up_arc = [(yc + R_U * math.cos(math.pi * j / 16), Z_U + R_U * math.sin(math.pi * j / 16)) for j in range(17)]
                up = [(yk, Z_CEIL), (yk + BAY, Z_CEIL), (yk + BAY, Z_U)] + up_arc + [(yk, Z_U)]
                f_up = _face([(xa, a, b) for (a, b) in up], wall, (side, 0, 0), two=True, inkw=0.55,
                             mat=(vous_fn(yc, Z_U, R_U, R_U + 0.55, wall, 11, vivid), o, u, v))
                if hl_low > 0:
                    f_lo.emit = 0.25 * hl_low
                if hl_up > 0:
                    f_up.emit = 0.25 * hl_up
                objs.append(Obj([f_lo, f_up], closed=False, sort=False, layer=2, anchor=(xa, yc, 6.5)))
    # tavan (nef başına) ve zemin
    edges = sorted(xs)
    ceil = []
    for xa, xb in zip(edges[:-1], edges[1:]):
        o = np.array([xa, 0.0, Z_CEIL]); u = np.array([1.0, 0.0, 0.0]); v = np.array([0.0, 1.0, 0.0])

        def cfn(uu, vv, P, w=xb - xa):
            beam = (vv % 0.75) < 0.22
            c = np.where(beam[:, None], np.array([0.36, 0.22, 0.14])[None], np.array([0.46, 0.30, 0.18])[None])
            band = (np.abs(uu - w / 2) < 0.35) | (uu < 0.3) | (uu > w - 0.3)
            pal = np.array([[0.56, 0.20, 0.14], [0.20, 0.36, 0.30], [0.22, 0.28, 0.44]])
            pc = pal[(np.floor(vv / 0.75).astype(int)) % 3]
            return np.where(band[:, None], pc, c)
        ceil.append(_face([(xa, y0, Z_CEIL), (xb, y0, Z_CEIL), (xb, y1, Z_CEIL), (xa, y1, Z_CEIL)], np.array([0.42, 0.27, 0.16]), (0, 0, -1),
                          mat=(cfn, o, u, v), inkw=0.4))
    objs.append(Obj(ceil, closed=False, sort=False, layer=0, anchor=(0, (y0 + y1) / 2, Z_CEIL)))
    o = np.array([0.0, 0.0, 0.0]); u = np.array([1.0, 0.0, 0.0]); v = np.array([0.0, 1.0, 0.0])

    def ffn(uu, vv, P):
        n = vnoise(uu, vv, 0.9, 11)
        g = ((uu % 1.2) < 0.03) | ((vv % 1.2) < 0.03)
        c = np.array([0.64, 0.57, 0.48])[None] * (0.93 + 0.08 * n)[:, None]
        return np.where(g[:, None], c * 0.9, c)
    floor = _face([(edges[0] - 8, y0, 0.0), (edges[-1] + 8, y0, 0.0), (edges[-1] + 8, y1, 0.0), (edges[0] - 8, y1, 0.0)],
                  np.array([0.78, 0.72, 0.62]), (0, 0, 1), mat=(ffn, o, u, v), ink=False)
    objs.append(Obj([floor], closed=False, sort=False, layer=0, anchor=(0, (y0 + y1) / 2, 0)))
    return objs
