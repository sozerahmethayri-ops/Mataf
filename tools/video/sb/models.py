# Sahne modelleri: Kâbe (dönemlere göre), Hicr duvarı, Osmanlı revakları, kubbe ve direk, evler, zemin.
# Kâbe ölçüleri ve yönü uygulamanın tavaf modeliyle aynı (src/services/tawaf.ts): 12,86 × 11,03 m, 13,1 m, eksen 151°.
# Kuzeyden bakınca kapı soldaki (kuzeydoğu) yüzde, Hacerülesved köşesine yakın; Hatîm sağda (kuzeybatı yüzü).
import math
import numpy as np
from .geo import Face, Obj, nrm, bearing_dir, frame_uv, box, prism
from .paint import smoothstep

LONG, SHORT, HEIGHT, AXIS = 12.86, 11.03, 13.1, 151.0


def d(b):
    return bearing_dir(b)


def corners():
    hl, hs = LONG / 2, SHORT / 2
    return {
        'aswad': d(AXIS) * hl + d(AXIS - 90) * hs,
        'iraqi': d(AXIS + 180) * hl + d(AXIS - 90) * hs,
        'shami': d(AXIS + 180) * hl + d(AXIS + 90) * hs,
        'yamani': d(AXIS) * hl + d(AXIS + 90) * hs,
    }


C = corners()
BASE = [C['aswad'], C['iraqi'], C['shami'], C['yamani']]   # yukarıdan saat yönünün tersi
WALLS = ['ne', 'nw', 'sw', 'se']                           # BASE[i] → BASE[i+1]
DOOR_U = (3.4 - 0.95, 3.4 + 0.95)                          # kuzeydoğu yüzünde, Hacerülesved köşesinden (m)
DOOR_V = (2.2, 5.3)
BAND = (8.5, 9.45)


def wall_len(i):
    a, b = BASE[i], BASE[(i + 1) % 4]
    return float(np.hypot(*(b - a)))


def at_wall(i, u, z=0.0):
    a, b = BASE[i], BASE[(i + 1) % 4]
    t = (b - a) / np.hypot(*(b - a))
    p = a + t * u
    return np.array([p[0], p[1], z])


def wall_normal(i):
    a, b = BASE[i], BASE[(i + 1) % 4]
    t = (b - a) / np.hypot(*(b - a))
    return np.array([t[1], -t[0], 0.0])   # saat yönünün tersi tabanda dış normal


def _hash(*a):
    h = 2166136261
    for x in a:
        h = ((h ^ (int(x) & 0xffffffff)) * 16777619) & 0xffffffff
    return h / 4294967295.0


# ---------- örtü (kisve) dokusu ----------
KISWA = np.array([0.075, 0.072, 0.082])
GOLD = np.array([0.80, 0.62, 0.27])
GOLD_D = np.array([0.42, 0.29, 0.10])


def kiswa_fn(wall, length, color=None, band=True, door=True, sheen=1.0):
    base = KISWA if color is None else np.asarray(color)

    def fn(u, v, P):
        n = len(u)
        em = np.zeros(n)
        # kumaş panelleri ve hafif kıvrım
        fold = 0.5 + 0.5 * np.sin(u * 6.6 + np.sin(u * 1.7) * 1.3)
        seam = smoothstep(0.035, 0.0, np.abs(((u / 0.98) % 1.0) - 0.5) * 0.98 - 0.45)
        k = 1 + 0.22 * (fold - 0.5) * sheen + 0.25 * seam
        col = base[None] * k[:, None]
        if band:
            bm = (v > BAND[0]) & (v < BAND[1])
            if bm.any():
                vb = (v[bm] - BAND[0]) / (BAND[1] - BAND[0])
                ub = u[bm]
                # soyut süsleme: kartuşlar ve aralarında yuvarlak (yazı taklidi yok)
                cell = 2.15
                cu = (ub % cell) / cell
                rim = (vb < 0.1) | (vb > 0.9)
                ex = np.clip(np.maximum(0.12 - cu, cu - 0.84) / 0.06, 0, 1)
                cart = ((cu > 0.06) & (cu < 0.9)) & (((vb - 0.5) / 0.32) ** 2 + ex ** 2 < 1)
                ring = cart & ~((((vb - 0.5) / 0.25) ** 2 + (np.clip(np.maximum(0.15 - cu, cu - 0.81) / 0.05, 0, 1)) ** 2) < 1)
                rnd = ((cu - 0.95) * cell / 0.16) ** 2 + ((vb - 0.5) / 0.3) ** 2 < 1
                g = np.repeat(GOLD[None], len(ub), 0) * (0.92 + 0.12 * np.sin(ub * 7.0))[:, None]
                field = cart & ~ring
                dots = (np.sin(ub * 37.0) * np.sin(vb * 41.0 + ub * 3.0) > 0.35)
                g = np.where(field[:, None], np.where(dots[:, None], GOLD[None] * 0.95, KISWA[None] * 2.2), g)
                g = np.where(rnd[:, None], GOLD_D[None] * 0.9, g)
                g = np.where(rim[:, None], GOLD[None] * 1.08, g)
                col[bm] = g
                em[bm] = 0.16
        if door and wall == 'ne':
            dm = (u > DOOR_U[0]) & (u < DOOR_U[1]) & (v > DOOR_V[0]) & (v < DOOR_V[1])
            if dm.any():
                du = (u[dm] - DOOR_U[0]) / (DOOR_U[1] - DOOR_U[0])
                dv = (v[dm] - DOOR_V[0]) / (DOOR_V[1] - DOOR_V[0])
                g = np.repeat((KISWA * 1.3)[None], len(du), 0)
                frame = (du < 0.07) | (du > 0.93) | (dv < 0.04) | (dv > 0.96)
                topb = (dv > 0.79) & (dv < 0.9)
                ax = np.abs(du - 0.5) * 2
                # sivri kemer çizgisi
                yk = 0.36 + 0.36 * np.sqrt(np.clip(1 - ax, 0, 1)) ** 0.8
                arch = (ax < 0.62) & (np.abs(dv - np.where(ax < 0.62, yk, 0)) < 0.022) & (dv > 0.36)
                legs = (np.abs(ax - 0.62) < 0.035) & (dv > 0.34) & (dv < 0.46)
                pan = ((np.abs(du - 0.5) < 0.33) & ((np.abs(dv - 0.08) < 0.015) | (np.abs(dv - 0.3) < 0.015))) | \
                      ((np.abs(np.abs(du - 0.5) - 0.33) < 0.02) & (dv > 0.08) & (dv < 0.3))
                ros = ((du - 0.5) ** 2 * 9 + (dv - 0.56) ** 2 * 30) < 0.08
                gm = frame | topb | arch | legs | pan | ros
                g = np.where(gm[:, None], GOLD[None], g)
                g = np.where((topb & (np.sin(du * 60) > 0.5))[:, None], GOLD_D[None], g)
                col[dm] = g
                em[dm] = np.where(gm, 0.14, 0.0)
        return np.clip(col, 0, 1), em
    return fn


def kaaba_kiswa(height=HEIGHT, alpha=1.0, band=True, door=True, color=None, ink=True, walls=(0, 1, 2, 3)):
    fs = []
    for i in walls:
        a, b = BASE[i], BASE[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        L = wall_len(i)
        fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], height), (a[0], a[1], height)],
                       KISWA, mat=(kiswa_fn(WALLS[i], L, color, band, door), o, u, v), alpha=alpha, ink=ink))
    fs.append(Face([(p[0], p[1], height) for p in BASE], KISWA * 1.4, alpha=alpha, ink=ink))
    return fs


# ---------- taş dizilişi ----------
def stone_layout(total=1614, courses=25, height=HEIGHT, seed=3):
    """Dört duvarın dış yüzü için taş dizilişi: toplam taş sayısı tam `total` olacak şekilde.
    Dönüş: [(duvar, sıra, u0, u1, v0, v1)]"""
    r = np.random.default_rng(seed)
    hs = r.uniform(0.82, 1.18, courses)
    hs = hs / hs.sum() * height
    vb = np.concatenate([[0], np.cumsum(hs)])
    per = total // courses
    extra = total - per * courses
    lens = [wall_len(i) for i in range(4)]
    P = sum(lens)
    out = []
    for c in range(courses):
        n = per + (1 if c < extra else 0)
        # duvarlara uzunluk oranında paylaştır
        share = np.array(lens) / P * n
        cnt = np.floor(share).astype(int)
        rem = n - cnt.sum()
        order = np.argsort(-(share - cnt))
        for k in range(rem):
            cnt[order[k]] += 1
        for i in range(4):
            m = cnt[i]
            w = r.uniform(0.6, 1.4, m)
            w = w / w.sum() * lens[i]
            ub = np.concatenate([[0], np.cumsum(w)])
            for j in range(m):
                out.append((i, c, ub[j], ub[j + 1], vb[c], vb[c + 1]))
    return out


STONE_COLS = [np.array(c) for c in ([0.40, 0.41, 0.43], [0.47, 0.46, 0.45], [0.36, 0.38, 0.42], [0.44, 0.42, 0.40],
                                    [0.50, 0.49, 0.47], [0.39, 0.37, 0.36])]


def stone_color(i, c, j, worn=0.0):
    h = _hash(i * 997 + c, j * 7919 + 13)
    base = STONE_COLS[int(h * len(STONE_COLS)) % len(STONE_COLS)]
    k = 0.9 + 0.2 * _hash(j, c, i)
    col = base * k
    if worn:
        col = col * (1 - 0.18 * worn) + np.array([0.33, 0.28, 0.22]) * 0.18 * worn
    return col


def stone_box(i, u0, u1, v0, v1, col, depth=0.9, gap=0.012, lift=(0, 0, 0), ink=True, alpha=1.0, inkw=0.6):
    """Duvardaki tek taş: dış yüz duvar düzleminde, içe doğru `depth`."""
    nrm_ = wall_normal(i)
    a = at_wall(i, u0 + gap, 0)
    b = at_wall(i, u1 - gap, 0)
    inn = -nrm_ * depth
    z0, z1 = v0, v1
    L = np.asarray(lift, np.float64)
    p = np.array([a, b, b + inn, a + inn], np.float64)
    bot = p + np.array([0, 0, z0]) + L
    top = p + np.array([0, 0, z1]) + L
    fs = [
        Face([bot[0], bot[1], top[1], top[0]], col, ink=ink, inkw=inkw, alpha=alpha),   # dış yüz
        Face([bot[1], bot[2], top[2], top[1]], col * 0.92, ink=ink, inkw=inkw, alpha=alpha),
        Face([bot[2], bot[3], top[3], top[2]], col * 0.85, ink=ink, inkw=inkw, alpha=alpha),
        Face([bot[3], bot[0], top[0], top[3]], col * 0.92, ink=ink, inkw=inkw, alpha=alpha),
        Face([top[0], top[1], top[2], top[3]], col * 1.05, ink=ink, inkw=inkw, alpha=alpha),
        Face([bot[3], bot[2], bot[1], bot[0]], col * 0.8, ink=ink, inkw=inkw, alpha=alpha),
    ]
    return fs


# ---------- Hicr duvarı, şâzervân, oluk ----------
def hijr_ring(n=26):
    m = (C['iraqi'] + C['shami']) / 2
    nn = d(AXIS + 180)
    t = d(AXIS + 90)

    def arc(a, b):
        th0 = math.asin(min(1, 2.2 / a))
        out = []
        for k in range(n + 1):
            th = th0 + (math.pi - 2 * th0) * k / n
            out.append(m + nn * a * math.sin(th) - t * b * math.cos(th))
        return out
    return arc(9.96, 6.9), arc(8.44, 5.4)


MARBLE = np.array([0.90, 0.88, 0.84])


def hijr_wall(h=1.3, col=MARBLE):
    outer, inner = hijr_ring()
    fs = []
    for k in range(len(outer) - 1):
        o0, o1, i0, i1 = outer[k], outer[k + 1], inner[k], inner[k + 1]
        fs.append(Face([(o1[0], o1[1], 0), (o0[0], o0[1], 0), (o0[0], o0[1], h), (o1[0], o1[1], h)], col, ink=[1, 3], inkw=0.7))
        fs.append(Face([(i0[0], i0[1], 0), (i1[0], i1[1], 0), (i1[0], i1[1], h), (i0[0], i0[1], h)], col * 0.92, ink=[1, 3], inkw=0.7))
        fs.append(Face([(o0[0], o0[1], h), (i0[0], i0[1], h), (i1[0], i1[1], h), (o1[0], o1[1], h)], col * 1.04, ink=[0, 2], inkw=0.7))
    for (o, i) in ((outer[0], inner[0]), (outer[-1], inner[-1])):
        fs.append(Face([(o[0], o[1], 0), (i[0], i[1], 0), (i[0], i[1], h), (o[0], o[1], h)], col * 0.95, two=True, inkw=0.7))
    return fs


def shadirvan(h=0.32, w=0.45, col=MARBLE * 0.96):
    """Şâzervân: Hatîm yüzü dışında üç yanda mermer etek (eğimli)."""
    fs = []
    for i in (0, 2, 3):
        a, b = BASE[i], BASE[(i + 1) % 4]
        nn = wall_normal(i)
        a0 = np.array([a[0], a[1], 0]); b0 = np.array([b[0], b[1], 0])
        ao = a0 + nn * w; bo = b0 + nn * w
        fs.append(Face([ao, bo, b0 + np.array([0, 0, h]), a0 + np.array([0, 0, h])], col, inkw=0.6))
    return fs


def mizab(col=GOLD):
    i = 1
    L = wall_len(i)
    nn = wall_normal(i)
    p0 = at_wall(i, L / 2 - 0.22, 12.6); p1 = at_wall(i, L / 2 + 0.22, 12.6)
    out = nn * 2.0
    return [Face([p0, p1, p1 + out - np.array([0, 0, 0.3]), p0 + out - np.array([0, 0, 0.3])], col, two=True, inkw=0.6)]


# ---------- tekrar kullanılan billboard parçaları (kameraya göre her karede) ----------
def _bb(cam, c):
    vd = np.asarray(c, np.float64) - cam.pos
    vh = nrm([vd[0], vd[1], 0.0])
    right = nrm(np.cross(vh, [0, 0, 1]))
    return vh, right


def dome(cam, c, R, col, hr=1.0, point=0.12, ink=True, emit=0.0, n=20):
    """Kubbe: kameraya dönük siluet + küresel normal (piksel başına ışık)."""
    c = np.asarray(c, np.float64)
    vh, right = _bb(cam, c)
    up = np.array([0, 0, 1.0])
    pts = []
    for k in range(n + 1):
        t = -math.pi / 2 + math.pi * k / n
        x = R * math.sin(t)
        y = R * hr * math.cos(t) ** (1.0 - point)
        pts.append(c + right * x + up * y)
    pts.append(c + up * R * hr * (1 + point * 0.9))
    pts = pts[:n // 2 + 1] + [pts[-1]] + pts[n // 2 + 1:-1]

    def fn(u, v, P):
        nx = np.clip(u / R, -1, 1)
        ny = np.clip(v / (R * hr), 0, 1)
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        nv = nx[:, None] * right[None] + ny[:, None] * up[None] + nz[:, None] * (-vh)[None]
        nv /= np.linalg.norm(nv, axis=1, keepdims=True) + 1e-9
        alb = np.repeat(np.asarray(col)[None], len(u), 0)
        return alb, None, nv
    return Face(pts, col, ink=ink, emit=emit, two=True, inkw=0.8, kind='dome', kp=(c, right, up, -vh, R, R * hr))


def cylinder(cam, c, R, z0, z1, col, ink=True, emit=0.0, inkw=0.7):
    c = np.asarray(c, np.float64)
    vh, right = _bb(cam, c)
    up = np.array([0, 0, 1.0])
    b = np.array([c[0], c[1], z0])
    pts = [b - right * R, b + right * R, b + right * R + up * (z1 - z0), b - right * R + up * (z1 - z0)]

    def fn(u, v, P):
        nx = np.clip(u / R, -1, 1)
        nz = np.sqrt(np.clip(1 - nx * nx, 0, 1))
        nv = nx[:, None] * right[None] + nz[:, None] * (-vh)[None]
        return np.repeat(np.asarray(col)[None], len(u), 0), None, nv
    return Face(pts, col, ink=[1, 3] if ink else False, emit=emit, two=True, inkw=inkw, kind='cyl',
                kp=(b + up * (z1 - z0) / 2, right, up, -vh, R, (z1 - z0) / 2))


def cone(cam, c, R, z0, z1, col, ink=True, inkw=0.7):
    c = np.asarray(c, np.float64)
    vh, right = _bb(cam, c)
    up = np.array([0, 0, 1.0])
    b = np.array([c[0], c[1], z0])
    pts = [b - right * R, b + right * R, b + up * (z1 - z0)]
    s = math.atan2(R, z1 - z0)

    def fn(u, v, P):
        rr = np.maximum(1e-3, R * (1 - v / (z1 - z0)))
        nx = np.clip(u / rr, -1, 1)
        nz = np.sqrt(np.clip(1 - nx * nx, 0, 1))
        nv = (nx[:, None] * right[None] + nz[:, None] * (-vh)[None]) * math.cos(s) + up[None] * math.sin(s)
        return np.repeat(np.asarray(col)[None], len(u), 0), None, nv
    return Face(pts, col, ink=ink, two=True, inkw=inkw, kind='cone', kp=(b, right, up, -vh, R, z1 - z0))


# ---------- Osmanlı revakı ----------
STONE_ARC = np.array([0.72, 0.66, 0.58])
LIME = np.array([0.93, 0.90, 0.84])
SHADE_IN = np.array([0.20, 0.16, 0.14])


def arch_pts(xc, w, z0, zs, zt, n=10):
    """Sivri kemer açıklığı (iki yay): xc merkez, w genişlik, z0 taban, zs üzengi, zt tepe."""
    pts = [(xc - w / 2, z0), (xc + w / 2, z0), (xc + w / 2, zs)]
    hw = w / 2
    for k in range(1, n + 1):
        t = k / n
        x = xc + hw * (1 - t) ** 1.0 * math.cos(t * math.pi / 2) ** 0.15 if False else xc + hw * (1 - t)
        z = zs + (zt - zs) * math.sin(t * math.pi / 2)
        pts.append((x, z))
    for k in range(1, n):
        t = 1 - k / n
        x = xc - hw * (1 - t)
        z = zs + (zt - zs) * math.sin(t * math.pi / 2)
        pts.append((x, z))
    pts.append((xc - w / 2, zs))
    return pts


def arcade(p0, p1, inward, bays, depth=14.0, h=7.2, top=8.4, col=STONE_ARC, dome_col=LIME, rows=2):
    """Revak cephesi (avluya bakan) + kubbe merkezleri. Dönüş: (yüzler, kubbe listesi[(merkez, R)])"""
    p0 = np.asarray(p0, np.float64); p1 = np.asarray(p1, np.float64)
    t = (p1 - p0) / np.hypot(*(p1 - p0))
    L = float(np.hypot(*(p1 - p0)))
    nn = np.asarray(inward, np.float64)
    fs = []
    P = lambda u, z, off=0.0: np.array([p0[0] + t[0] * u + nn[0] * off, p0[1] + t[1] * u + nn[1] * off, z])
    # ön cephe duvarı (çatı korkuluğuna kadar) ve çatı
    fs.append(Face([P(0, 0), P(L, 0), P(L, top), P(0, top)], col, ink=[2], inkw=0.8))
    fs.append(Face([P(0, top), P(L, top), P(L, top, -depth), P(0, top, -depth)], col * 1.05, ink=False))
    bw = L / bays
    domes = []
    for k in range(bays):
        xc = bw * (k + 0.5)
        ap = arch_pts(xc, bw * 0.62, 0, h * 0.62, h * 0.93)
        fs.append(Face([P(u, z, 0.02) for (u, z) in ap], SHADE_IN, ink=True, inkw=0.7))
        for r_ in range(rows):
            domes.append((P(xc, top, -(r_ + 0.5) * depth / rows), bw * 0.4))
    return fs, domes


def house(x, y, w, dpt, h, rot, col, roof=None, seed=0, old=False):
    """Mekke evi: düz damlı kutu + pencere sıraları (piksel başına doku)."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    loc = [(-w / 2, -dpt / 2), (w / 2, -dpt / 2), (w / 2, dpt / 2), (-w / 2, dpt / 2)]
    base = [(x + a * c - b * s, y + a * s + b * c) for a, b in loc]
    fs = []
    colv = np.asarray(col)
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        L = float(np.hypot(b[0] - a[0], b[1] - a[1]))

        def fn(uu, vv, P, L=L, i=i):
            n = len(uu)
            fl = np.floor(vv / 3.2)
            wy = ((vv % 3.2) > 1.1) & ((vv % 3.2) < 2.3)
            wx = ((uu % 2.6) > 0.8) & ((uu % 2.6) < 1.8) & (uu > 0.6) & (uu < L - 0.6)
            win = wy & wx & (vv < h - 0.8)
            if old:
                win = win & (((uu // 2.6) + fl) % 3 == 0)
            alb = np.repeat(colv[None], n, 0) * (0.94 + 0.06 * np.sin(uu * 0.7 + i))[:, None]
            alb = np.where(win[:, None], np.array([0.30, 0.20, 0.13])[None], alb)
            return alb
        fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], colv, mat=(fn, o, u, v), inkw=0.7))
    fs.append(Face([(p[0], p[1], h) for p in base], colv * 1.08, inkw=0.7))
    return Obj(fs, closed=True, layer=1)


# ---------- minare, kandil direkleri, zemin ----------
LEAD = np.array([0.44, 0.47, 0.52])


def minaret(cam, x, y, Hm=40.0, col=STONE_ARC, base_h=9.0):
    fs = []
    sq = [(x - 2.2, y - 2.2), (x + 2.2, y - 2.2), (x + 2.2, y + 2.2), (x - 2.2, y + 2.2)]
    fs += prism(sq, 0, base_h, col, inkw=0.8)
    c = (x, y, 0)
    fs.append(cylinder(cam, c, 1.55, base_h, Hm * 0.6, col))
    fs.append(cylinder(cam, c, 2.35, Hm * 0.6, Hm * 0.63, col * 1.08))
    fs.append(cylinder(cam, c, 1.3, Hm * 0.63, Hm * 0.82, col))
    fs.append(cylinder(cam, c, 2.05, Hm * 0.82, Hm * 0.845, col * 1.08))
    fs.append(cylinder(cam, c, 1.05, Hm * 0.845, Hm * 0.92, col * 1.02))
    fs.append(cone(cam, c, 1.2, Hm * 0.92, Hm, LEAD))
    return Obj(fs, closed=False, sort=False, anchor=(x, y, 6), layer=1)


BRASS = np.array([0.40, 0.31, 0.18])


def lamp_ring(cam, n=28, ru=21.0, rv=24.0, h=4.4, lit=1.0, water=None):
    """Osmanlı dönemi metaf kandil direkleri: direkler, aralarında çubuk ve asılı kandiller."""
    U, V = d(61), d(331)
    objs, lamps = [], []
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        p = U * ru * math.cos(a) + V * rv * math.sin(a)
        pts.append(p)
    for k in range(n):
        p, q = pts[k], pts[(k + 1) % n]
        fs = [cylinder(cam, (p[0], p[1], 0), 0.1, 0, h, BRASS * 0.8, inkw=0.6)]
        a = np.array([p[0], p[1], h - 0.25]); b = np.array([q[0], q[1], h - 0.25])
        fs.append(Face([a, b, b + [0, 0, 0.07], a + [0, 0, 0.07]], BRASS * 0.7, two=True, inkw=0.5))
        m = (a + b) / 2 - np.array([0, 0, 0.55])
        on = lit
        if water is not None and m[2] < water + 0.1:
            on = 0.0
        lamps.append((m, on))
        vh = nrm([m[0] - cam.pos[0], m[1] - cam.pos[1], 0]); rt = nrm(np.cross(vh, [0, 0, 1]))
        glass = [m + rt * 0.0 + [0, 0, 0.28], m + rt * 0.16, m - [0, 0, 0.3], m - rt * 0.16]
        fs.append(Face(glass, np.array([1.0, 0.82, 0.5]) * (0.35 + 0.65 * on), emit=0.6 + 0.4 * on, two=True, inkw=0.5))
        objs.append(Obj(fs, closed=False, sort=False, anchor=np.r_[p, 2.0], layer=2))
    return objs, lamps


def vnoise(x, y, cell, seed=0):
    """Dünya uzayında değer gürültüsü (0..1), vektörel."""
    gx, gy = x / cell, y / cell
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)

    def h(a, b):
        return (np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453) % 1.0
    v00, v10, v01, v11 = h(ix, iy), h(ix + 1, iy), h(ix, iy + 1), h(ix + 1, iy + 1)
    return (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy


def mataf_ground(r_mataf=26.0, tile=1.25, sand=(0.80, 0.72, 0.60), paving=(0.86, 0.83, 0.77), wet=0.0, seed=1,
                 walks=True, q=4, puddle=(0.7, 0.72, 0.78), joint=0.82):
    U, V = d(61), d(331)
    sand = np.asarray(sand); paving = np.asarray(paving)
    jk = joint

    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        pu = x * U[0] + y * U[1]; pv = x * V[0] + y * V[1]
        rr = np.sqrt((pu / (r_mataf * 0.9)) ** 2 + (pv / r_mataf) ** 2)
        iu = np.floor(pu / tile); iv = np.floor(pv / tile)
        h = (np.sin(iu * 12.9898 + iv * 78.233) * 43758.5453) % 1.0
        joint = (np.abs((pu / tile) % 1.0 - 0.5) > 0.47) | (np.abs((pv / tile) % 1.0 - 0.5) > 0.47)
        pav = paving[None] * (0.93 + 0.1 * h)[:, None]
        pav = np.where(joint[:, None], pav * jk, pav)
        g = 0.55 * vnoise(x, y, 2.7, seed) + 0.3 * vnoise(x, y, 0.8, seed + 3) + 0.15 * vnoise(x, y, 9.0, seed + 5)
        sd = sand[None] * (0.82 + 0.3 * g)[:, None]
        peb = vnoise(x, y, 0.35, seed + 7) > 0.8
        sd = np.where(peb[:, None], sd * 0.94, sd)
        inside = rr < 1.0
        if walks:
            inside = inside | ((np.abs(pu) < 1.9) & (np.abs(pv) < 95)) | ((np.abs(pv) < 1.9) & (np.abs(pu) < 70))
        alb = np.where(inside[:, None], pav, sd)
        if wet:
            pm = vnoise(x, y, 4.0, seed + 11) > 0.66
            alb = alb * (1 - 0.3 * wet)
            alb = np.where(pm[:, None], alb * 0.55 + np.asarray(puddle)[None] * 0.45, alb)
        return alb
    return Face([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], sand, mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=q)
