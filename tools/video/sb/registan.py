# Registan (Semerkant): Uluğ Bey Medresesi (batı, 1417-1420), Şîrdâr Medresesi (doğu, 1619-1636), Tillâkârî Medresesi
# (kuzey, 1646-1660), meydan, çevredeki şehir, pazar yeri ve Uluğ Bey rasathânesi (tepe ve meridyen yayı kesiti). Temsilî model.
# Bilgi: TDV İslâm Ansiklopedisi "Uluğ Bey Medresesi" (≈ 56×81 m, dört eyvanlı, avlulu, köşelerde minare, taçkapı binanın iki
# katı yükseklikte, fîrûze ve lâcivert çini), "Şîrdâr Medresesi" (≈ 57×70 m, Uluğ Bey Medresesi örnek alınmış, iki katlı revaklı
# dört eyvan, yüksek kasnaklı iki yivli kubbe, taçkapı kemer köşeliklerinde lâcivert zemin üzerinde iki kaplan ve güneş),
# "Semerkant Rasathânesi" (tepede silindir bina, ≈ 46 m çap, ≈ 30 m yükseklik, ≈ 40 m yarıçaplı meridyen yayı).
# Çiniler soyut geometrik desen: yazı ve yazı taklidi yok. Güneş yüzsüz, düz disk. Kişi çizilmez.
# Eksen: x doğu, y kuzey, z yukarı. Meydanın ortası (0, 0); güney yanı açık.
import math

import numpy as np

from .geo import Face, Obj, Painter, clip_poly, nrm, prism
from .models import cone, cylinder, dome, vnoise
from . import ezher as EZ

# ---------- renkler ----------
BRICK = np.array([0.80, 0.64, 0.46])
BRICK_D = np.array([0.62, 0.47, 0.34])
LAPIS = np.array([0.13, 0.23, 0.50])
TURQ = np.array([0.16, 0.60, 0.64])
TURQ_L = np.array([0.52, 0.80, 0.78])
WHITE = np.array([0.93, 0.91, 0.85])
YEL = np.array([0.92, 0.70, 0.26])
OCHRE = np.array([0.84, 0.50, 0.18])
GREEN_T = np.array([0.28, 0.52, 0.34])
MARBLE = np.array([0.88, 0.86, 0.80])
SHADE = np.array([0.15, 0.12, 0.11])
WOOD = np.array([0.42, 0.28, 0.17])
ROOF = np.array([0.78, 0.68, 0.54])
PAVE = np.array([0.80, 0.75, 0.66])
COURT = np.array([0.84, 0.76, 0.63])
SQ_PAVE = np.array([0.76, 0.69, 0.58])
DOME_T = np.array([0.15, 0.58, 0.62])
GOLD = np.array([0.82, 0.66, 0.30])
EARTH = np.array([0.76, 0.68, 0.53])
HOUSE = np.array([0.84, 0.75, 0.62])
LEAF = np.array([0.40, 0.50, 0.27])
POPLAR = np.array([0.36, 0.48, 0.26])
WARM = np.array([1.0, 0.80, 0.46])
STRIPE = np.array([0.24, 0.15, 0.10])


def _cl(x):
    return max(0.0, min(1.0, x))


def _fr(x):
    return x - np.floor(x)


def _col(c, n):
    return np.repeat(np.asarray(c, np.float64)[None], n, 0)


# ---------- desenler (u, v metre) ----------
def bannai(u, v, cell=1.5, w=0.075, g1=TURQ, g2=LAPIS, base=BRICK, seed=0):
    """Sırlı tuğlalarla örülmüş baklava ağı (bennâî): tuğla zemin, köşegen çizgiler, ortada küçük baklava."""
    a = _fr((u + v) / cell)
    b = _fr((u - v) / cell)
    da = np.minimum(a, 1 - a) * cell
    db = np.minimum(b, 1 - b) * cell
    row = np.floor(v / 0.22)
    var = 0.93 + 0.07 * np.sin(np.floor(u / 0.44 + 0.5 * row) * 12.9898 + row * 78.233 + seed) ** 2
    c = base[None] * var[:, None]
    jt = (_fr(v / 0.22) < 0.12) | (_fr(u / 0.44 + 0.5 * row) < 0.05)
    c = np.where(jt[:, None], c * 0.86, c)
    line = (da < w) | (db < w)
    c = np.where(line[:, None], g1[None] * var[:, None], c)
    ctr = (np.abs(a - 0.5) < 0.13) & (np.abs(b - 0.5) < 0.13)
    c = np.where(ctr[:, None], g2[None] * var[:, None], c)
    return c


def star8(u, v, cell, star=TURQ, core=TURQ_L, edge=WHITE, ground=LAPIS, acc=YEL, s=0.31, ew=0.03):
    """Sekiz kollu yıldız (iki kare) ve aralarında baklava: geometrik çini paneli."""
    x = _fr(u / cell) - 0.5
    y = _fr(v / cell) - 0.5
    d1 = np.maximum(np.abs(x), np.abs(y))
    d2 = np.maximum(np.abs(x + y), np.abs(x - y)) / math.sqrt(2)
    d = np.minimum(d1, d2)
    c = _col(ground, len(u))
    c = np.where((d < s)[:, None], star[None], c)
    c = np.where((np.maximum(d1, d2) < s * 0.62)[:, None], core[None], c)
    c = np.where((np.abs(d - s) < ew)[:, None], edge[None], c)
    cr = (np.abs(np.abs(x) - 0.5) + np.abs(np.abs(y) - 0.5)) < 0.09
    c = np.where(cr[:, None], acc[None], c)
    return c


def zigzag(u, v, v0, h, period=1.1, ground=LAPIS, line=WHITE, dot=TURQ):
    """Yatay şerit: lâcivert zemin, beyaz zikzak, aralarında fîrûze nokta (yazı değil)."""
    yr = (v - v0) / h
    tri = np.abs(2 * _fr(u / period) - 1)
    c = _col(ground, len(u))
    zz = np.abs(yr - (0.22 + 0.56 * tri)) < 0.085
    c = np.where(zz[:, None], line[None], c)
    dd = (np.hypot(_fr(u / period + 0.5) - 0.5, (yr - 0.5) * h / period * 0.8) < 0.09) & ~zz
    c = np.where(dd[:, None], dot[None], c)
    edge = (yr < 0.07) | (yr > 0.93)
    c = np.where(edge[:, None], TURQ[None], c)
    return c


def rope(u, v, period=0.42, a=TURQ, b=WHITE):
    m = _fr((u + v) / period) < 0.5
    return np.where(m[:, None], a[None], b[None])


def arch_R(hw, hr):
    return (hr * hr + hw * hw) / (2 * hw)


def arch_sd(x, z, xc, hw, zs, hr):
    """Sivri (iki merkezli) kemer açıklığı: içeride pozitif, metre."""
    R = arch_R(hw, hr)
    off = R - hw
    ax = np.abs(x - xc)
    below = hw - ax
    above = R - np.sqrt((ax + off) ** 2 + (z - zs) ** 2)
    return np.where(z <= zs, below, np.minimum(above, below))


def arch_poly(xc, hw, z0, zs, hr, n=12):
    """(x, z) çokgen, saat yönünün tersi: alt sol, alt sağ, sağ üzengi, tepe, sol üzengi."""
    R = arch_R(hw, hr)
    off = R - hw
    a1 = math.atan2(hr, off)
    pts = [(xc - hw, z0), (xc + hw, z0), (xc + hw, zs)]
    for k in range(1, n + 1):
        a = a1 * k / n
        pts.append((xc - off + R * math.cos(a), zs + R * math.sin(a)))
    for k in range(n - 1, -1, -1):
        a = a1 * k / n
        pts.append((xc + off - R * math.cos(a), zs + R * math.sin(a)))
    return pts


def _decay(c, u, v, decay, seed=0):
    """Dökülmüş çini: sırlı yerler kaba tuğlaya döner, kir artar."""
    if decay <= 0.001:
        return c
    n = 0.65 * vnoise(u, v, 2.2, seed) + 0.35 * vnoise(u, v, 0.6, seed + 5)
    glaze = (np.abs(c - BRICK[None]).sum(1) > 0.18) & (c.sum(1) > 0.2)
    lost = glaze & (n < decay * 0.95)
    rough = BRICK_D[None] * (0.82 + 0.25 * vnoise(u, v, 0.35, seed + 9))[:, None]
    c = np.where(lost[:, None], rough, c)
    g = vnoise(u, v, 5.0, seed + 13)
    return c * (1.0 - 0.28 * decay * g)[:, None]


# ---------- Şîrdâr kemer köşeliği: kaplan ve güneş (yüzsüz) ----------
def _seg_d(px, pz, ax, az, bx, bz):
    vx, vz = bx - ax, bz - az
    L2 = vx * vx + vz * vz
    t = np.clip(((px - ax) * vx + (pz - az) * vz) / L2, 0, 1)
    return np.hypot(px - ax - t * vx, pz - az - t * vz)


def tiger_mask(x, z):
    """Sağa (taçkapının ortasına) bakan, yürüyen kaplan; (0,0) gövde ortası, boy ≈ 4,6 m. Dönüş: (gövde, çizgi, göz)."""
    body = ((x / 1.55) ** 2 + (z / 0.60) ** 2) < 1
    chest = (((x - 1.0) / 0.72) ** 2 + ((z - 0.06) / 0.74) ** 2) < 1
    head = np.hypot(x - 1.98, z - 0.42) < 0.52
    ear = (np.hypot(x - 1.80, z - 0.90) < 0.15) | (np.hypot(x - 2.18, z - 0.92) < 0.15)
    muzzle = (((x - 2.42) / 0.30) ** 2 + ((z - 0.24) / 0.24) ** 2) < 1
    legs = np.zeros(len(x), bool)
    for (x0, x1, sl) in ((0.98, 1.30, 0.10), (1.45, 1.75, -0.12), (-1.25, -0.92, 0.12), (-0.78, -0.48, -0.10)):
        zz = np.clip(-z, 0, 1.4)
        xs = x - sl * zz
        legs |= (xs > x0) & (xs < x1) & (z < -0.2) & (z > -1.38)
    tail = (_seg_d(x, z, -1.45, 0.15, -2.05, 0.55) < 0.12) | (_seg_d(x, z, -2.05, 0.55, -2.25, 1.15) < 0.11) | \
           (_seg_d(x, z, -2.25, 1.15, -2.05, 1.55) < 0.10)
    m = body | chest | head | ear | muzzle | legs | tail
    stripe = m & (_fr((x * 1.15 + 0.38 * z) / 0.46) < 0.27) & ~muzzle & ~ear & (np.hypot(x - 2.05, z - 0.5) > 0.16)
    eye = np.hypot(x - 2.12, z - 0.52) < 0.07
    return m, stripe, eye


def sun_mask(x, z, R=0.78):
    r = np.hypot(x, z)
    th = np.arctan2(z, x)
    disc = r < R
    rays = (r < R * (1.55 - 0.45 * np.abs(np.cos(6 * th)) ** 0.35)) & ~disc & (np.abs(np.cos(6 * th)) > 0.55)
    return disc, rays


# ---------- yüzey dokuları ----------
STYLE = {
    'ub': dict(span='star', star=TURQ, core=TURQ_L, acc=TURQ_L, cell=1.55),
    'sd': dict(span='tiger', star=TURQ, core=YEL, acc=YEL, cell=1.5),
    'tk': dict(span='star', star=TURQ, core=YEL, acc=GREEN_T, cell=1.45),
}


def pishtaq_fn(W, H, hw, zs, hr, style='ub', decay=0.0, seed=0):
    """Taçkapı ön yüzü (u: 0..W, v: yükseklik): dış bordür, kemer şeridi, köşelikler, üst şerit, yan panolar."""
    st = STYLE[style]
    za = zs + hr
    bo = 1.25
    fr0, fr1 = za + 1.0, za + 2.7

    def fn(u, v, P):
        n = len(u)
        x = u - W / 2
        ad = arch_sd(x, v, 0.0, hw, zs, hr)
        edge = np.minimum(np.minimum(u, W - u), H - v)
        inb = edge < bo
        c = bannai(u, v, 1.25, seed=seed)
        # yan panolar (kemerin iki yanı, aşağıda)
        pan = (~inb) & (np.abs(x) > hw + 0.75) & (v < zs + 1.2)
        px = np.abs(x) - (hw + 0.75)
        pw = W / 2 - bo - hw - 0.75
        inner = pan & (px > 0.35) & (px < pw - 0.35) & (v > 2.1) & (v < zs + 0.8)
        c = np.where(pan[:, None], _col(BRICK * 0.98, n), c)
        c = np.where(inner[:, None], star8(u, v, 1.05, star=st['star'], core=st['core'], acc=st['acc']), c)
        fl = pan & ~inner & ((np.abs(px - 0.35) < 0.08) | (np.abs(px - pw + 0.35) < 0.08) |
                             (np.abs(v - 2.1) < 0.08) | (np.abs(v - zs - 0.8) < 0.08))
        c = np.where(fl[:, None], _col(WHITE, n), c)
        # köşelikler
        sp = (~inb) & (ad <= -0.75) & (v >= zs - 0.2) & (v < fr0) & ~pan
        if st['span'] == 'tiger':
            c = np.where(sp[:, None], _col(LAPIS, n), c)
            fx = _fr(u / 0.95 + 0.5 * np.floor(v / 0.85)) - 0.5
            fz = _fr(v / 0.85) - 0.5
            flower = sp & (np.hypot(fx, fz) < 0.11)
            c = np.where(flower[:, None], _col(WHITE, n), c)
            c = np.where((sp & (np.hypot(fx, fz) < 0.045))[:, None], _col(YEL, n), c)
            xm = -np.abs(x)                       # sol köşelik; sağdaki aynası
            tx, tz = -hw - 1.85, zs + hr * 0.55
            m, stripe, eye = tiger_mask(xm - tx, v - tz)
            m &= sp
            c = np.where(m[:, None], _col(YEL, n) * (0.92 + 0.1 * np.clip(v - tz, -1, 1))[:, None], c)
            c = np.where((stripe & sp)[:, None], _col(STRIPE, n), c)
            c = np.where((eye & sp)[:, None], _col(STRIPE, n), c)
            disc, rays = sun_mask(xm - (tx - 0.1), v - (tz + 1.75))
            c = np.where((rays & sp & ~m)[:, None], _col(OCHRE, n), c)
            c = np.where((disc & sp)[:, None], _col(np.array([0.98, 0.80, 0.36]), n), c)
        else:
            c = np.where(sp[:, None], star8(u - W / 2, v - za, st['cell'], star=st['star'], core=st['core'], acc=st['acc']), c)
        # kemer şeridi
        ab = (ad < 0) & (ad > -0.75)
        c = np.where(ab[:, None], rope(u, v), c)
        c = np.where((ab & (ad > -0.12))[:, None], _col(WHITE, n), c)
        # kemer üstü şerit ve üst pano
        fz_ = (~inb) & (v >= fr0) & (v <= fr1)
        c = np.where(fz_[:, None], zigzag(u, v, fr0, fr1 - fr0), c)
        top = (~inb) & (v > fr1)
        c = np.where(top[:, None], star8(u, v, 1.2, star=st['star'], core=st['core'], acc=st['acc']), c)
        # dış bordür
        bd = inb & (edge > 0.22)
        c = np.where(bd[:, None], star8(u, v, 0.6, star=TURQ, core=WHITE, acc=TURQ_L, ground=LAPIS), c)
        c = np.where((inb & (edge <= 0.22))[:, None], _col(BRICK, n), c)
        c = np.where((np.abs(edge - bo) < 0.11)[:, None], _col(WHITE, n), c)
        # mermer süpürgelik
        dado = v < 1.6
        c = np.where(dado[:, None], _col(MARBLE, n) * (0.95 + 0.05 * (_fr(u / 1.2) > 0.03))[:, None], c)
        return _decay(c, u, v, decay, seed)
    return fn


def wing_fn(W, H, nb, zsplit, style='ub', decay=0.0, lit=0.0, seed=0, court=False):
    """Kanat cephesi: iki katta kemerli nişler, aralarda bennâî, üstte şerit (u: 0..W)."""
    st = STYLE[style]
    bw = W / nb
    rows = ((0.9, zsplit - 0.4, True), (zsplit + 0.3, H - 2.9, False))

    def fn(u, v, P):
        n = len(u)
        k = np.floor(u / bw)
        lx = u - (k + 0.5) * bw
        if court:
            c = _col(BRICK, n) * (0.94 + 0.06 * vnoise(u, v, 0.5, seed))[:, None]
            jt = _fr(v / 0.22) < 0.1
            c = np.where(jt[:, None], c * 0.88, c)
        else:
            c = bannai(u, v, 1.2, seed=seed)
        em = np.zeros(n)
        for (z0, z1, low) in rows:
            fw = bw * 0.42
            inF = (np.abs(lx) < fw) & (v > z0) & (v < z1)
            hwn = bw * 0.27
            zsn = z0 + (z1 - z0) * (0.50 if low else 0.46)
            hrn = (z1 - z0) * 0.32
            ad = arch_sd(lx, v, 0.0, hwn, zsn, hrn)
            span = inF & (ad < -0.28)
            if court:
                c = np.where(span[:, None], star8(u, v, 0.7, star=TURQ, core=WHITE, acc=TURQ_L), c)
            else:
                c = np.where(span[:, None], star8(u, v, 0.62, star=st['star'], core=st['core'], acc=st['acc']), c)
            band = inF & (ad >= -0.28) & (ad < 0)
            c = np.where(band[:, None], rope(u, v, 0.36), c)
            fr = inF & (np.abs(np.abs(lx) - fw) < 0.11) | (np.abs(lx) < fw) & ((np.abs(v - z0) < 0.1) | (np.abs(v - z1) < 0.1))
            c = np.where(fr[:, None], _col(WHITE * 0.96, n), c)
            ins = inF & (ad >= 0)
            depth = np.clip((v - z0) / (zsn + hrn - z0), 0, 1)
            sh = SHADE[None] * (1.25 + 0.9 * depth)[:, None]
            c = np.where(ins[:, None], sh, c)
            # nişin içi: altta kapı, üstte kafesli pencere
            if low:
                door = ins & (np.abs(lx) < hwn * 0.55) & (v < z0 + (zsn - z0) * 0.78)
                c = np.where(door[:, None], _col(WOOD, n) * (0.85 + 0.15 * (_fr(lx / 0.25) > 0.1))[:, None], c)
                em = np.where(door, lit * 0.55, em)
            else:
                win = ins & (np.abs(lx) < hwn * 0.6) & (v > z0 + 0.8) & (v < zsn + hrn * 0.3)
                lat = win & ((_fr((lx + v) / 0.22) < 0.25) | (_fr((lx - v) / 0.22) < 0.25))
                c = np.where(win[:, None], _col(np.array([0.30, 0.28, 0.26]), n), c)
                c = np.where(lat[:, None], _col(np.array([0.55, 0.48, 0.38]), n), c)
                em = np.where(win & ~lat, lit * 0.8, em)
        # üst şerit, korkuluk, süpürgelik
        fz = (v > H - 2.6) & (v < H - 0.9)
        c = np.where(fz[:, None], zigzag(u, v, H - 2.6, 1.7), c)
        top = v >= H - 0.9
        c = np.where(top[:, None], _col(BRICK, n) * 0.96, c)
        dado = v < 0.9
        c = np.where(dado[:, None], _col(MARBLE, n), c)
        c = _decay(c, u, v, decay, seed + 3)
        if lit > 0.01:
            alb = np.where((em > 0)[:, None], WARM[None] * np.ones((n, 1)), c)
            return alb, em
        return c
    return fn


def plain_fn(W, H, decay=0.0, seed=0, nb=0):
    """Yan ve arka dış duvar: tuğla, üstte şerit, seyrek kör nişler."""
    def fn(u, v, P):
        n = len(u)
        row = np.floor(v / 0.22)
        c = _col(BRICK, n) * (0.93 + 0.07 * vnoise(u, v, 0.45, seed))[:, None]
        jt = (_fr(v / 0.22) < 0.11) | (_fr(u / 0.44 + 0.5 * row) < 0.05)
        c = np.where(jt[:, None], c * 0.87, c)
        if nb > 0:
            bw = W / nb
            lx = u - (np.floor(u / bw) + 0.5) * bw
            ad = arch_sd(lx, v, 0.0, bw * 0.22, H * 0.55, bw * 0.2)
            ins = (ad > 0) & (v > H * 0.30)
            c = np.where(ins[:, None], c * 0.62, c)
        fz = (v > H - 1.9) & (v < H - 0.8)
        c = np.where(fz[:, None], bannai(u, v, 0.9, seed=seed), c)
        c = np.where((v < 0.9)[:, None], _col(MARBLE * 0.96, n), c)
        return _decay(c, u, v, decay * 0.6, seed + 7)
    return fn


def recess_fn(depth_ref, style='ub', decay=0.0, kind='side', W=0.0, door_w=0.0, lit=0.0, seed=0):
    """Eyvan ya da taçkapı nişinin içi: süpürgelik, çini pano, içeri girdikçe kararır. kind: side | back | vault."""
    st = STYLE[style]

    def fn(u, v, P):
        n = len(u)
        if kind == 'back':
            x = u - W / 2
            c = star8(u, v, 0.8, star=st['star'], core=st['core'], acc=st['acc'])
            dw = door_w / 2
            dz = 2.0 * dw + 1.2
            door = arch_sd(x, v, 0.0, dw, dz - dw * 1.2, dw * 1.2) > 0
            frame = (arch_sd(x, v, 0.0, dw + 0.35, dz - dw * 1.2, dw * 1.2 + 0.35) > 0) & ~door
            c = np.where(frame[:, None], rope(u, v, 0.3), c)
            c = np.where(door[:, None], _col(WOOD, n) * (0.8 + 0.2 * (_fr(x / 0.3) > 0.12))[:, None], c)
            win = (np.abs(x) < dw * 0.9) & (v > dz + 1.2) & (v < dz + 1.2 + 2.6)
            lat = win & ((_fr((x + v) / 0.3) < 0.22) | (_fr((x - v) / 0.3) < 0.22))
            c = np.where(win[:, None], _col(np.array([0.24, 0.22, 0.22]), n), c)
            c = np.where(lat[:, None], _col(WHITE * 0.8, n), c)
            c = np.where((v < 1.4)[:, None], _col(MARBLE, n), c)
            k = 0.62
            em = np.where(win & ~lat, lit * 0.8, 0.0) + np.where(door, lit * 0.3, 0.0)
        elif kind == 'vault':
            c = star8(u, v, 0.7, star=LAPIS * 1.2, core=TURQ, edge=WHITE * 0.95, ground=LAPIS * 0.8, acc=GOLD)
            k = 0.70
            em = np.zeros(n)
        else:
            c = star8(u, v, 0.8, star=st['star'], core=st['core'], acc=st['acc'])
            c = np.where((v < 1.4)[:, None], _col(MARBLE, n), c)
            k = np.clip(1.0 - 0.42 * u / max(depth_ref, 1e-3), 0.55, 1.0)
            em = np.zeros(n)
        c = _decay(c, u, v, decay, seed)
        c = c * (k[:, None] if np.ndim(k) else k)
        if lit > 0.01:
            return np.where((em > 0)[:, None], WARM[None] * np.ones((n, 1)), c), em
        return c
    return fn


def roof_fn(seed=0):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 3.0, seed) + 0.4 * vnoise(x, y, 0.8, seed + 2)
        c = ROOF[None] * (0.9 + 0.12 * n)[:, None]
        g = (_fr(x / 6.0) < 0.03) | (_fr(y / 6.0) < 0.03)
        return np.where(g[:, None], c * 0.9, c)
    return fn


def court_floor_fn(seed=0):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = vnoise(x, y, 1.5, seed)
        c = COURT[None] * (0.9 + 0.12 * n)[:, None]
        bd = np.clip((0.5 - np.maximum(np.abs(_fr(x / 2.2) - 0.5), np.abs(_fr(y / 2.2) - 0.5))) / 0.05, 0, 1)
        return c * (0.86 + 0.14 * bd)[:, None]
    return fn


# ---------- yerel çerçeve ----------
class LF:
    """Medrese çerçevesi: s cephe boyunca (meydandan bakınca sağa), d binanın içine, z yukarı."""

    def __init__(self, ox, oy, es, ed):
        self.o = np.array([ox, oy], np.float64)
        self.es = np.array(es, np.float64)
        self.ed = np.array(ed, np.float64)

    def xy(self, s, d):
        q = self.o + self.es * s + self.ed * d
        return float(q[0]), float(q[1])

    def p(self, s, d, z=0.0):
        x, y = self.xy(s, d)
        return (x, y, float(z))

    def v(self, s, d):
        q = self.es * s + self.ed * d
        return np.array([q[0], q[1], 0.0])


def _face(pts, col, out, **kw):
    f = Face(pts, col, **kw)
    if float(np.dot(f.n, out)) < 0:
        f = Face(list(pts)[::-1], col, **kw)
    return f


class CFace(Face):
    """Yalnız bir açıklığın (dışbükey 3B çokgen) ekran izdüşümü içinde görünen yüz: niş ve eyvan içleri."""
    __slots__ = ('clip3',)


def cface(pts, col, out, clip3, **kw):
    f = _face(pts, col, out, **kw)
    g = CFace(f.p, f.col, ink=f.ink, mat=f.mat, alpha=f.alpha, emit=f.emit, two=f.two, tag=f.tag, inkw=f.inkw, q=f.q)
    g.clip3 = np.asarray(clip3, np.float64)
    return g


def _isect(s, e, ds, de):
    t = ds / (ds - de)
    return (s[0] + (e[0] - s[0]) * t, s[1] + (e[1] - s[1]) * t)


def clip2d(subj, clipp):
    cp = np.asarray(clipp, np.float64)
    area = 0.5 * float(np.sum(cp[:, 0] * np.roll(cp[:, 1], -1) - np.roll(cp[:, 0], -1) * cp[:, 1]))
    sg = 1.0 if area > 0 else -1.0
    out = [tuple(p) for p in subj]
    m = len(cp)
    for i in range(m):
        if not out:
            return None
        a, b = cp[i], cp[(i + 1) % m]

        def side(p):
            return sg * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
        inp, out = out, []
        s = inp[-1]
        ds = side(s)
        for e in inp:
            de = side(e)
            if de >= 0:
                if ds < 0:
                    out.append(_isect(s, e, ds, de))
                out.append(e)
            elif ds >= 0:
                out.append(_isect(s, e, ds, de))
            s, ds = e, de
    return np.array(out) if len(out) >= 3 else None


class RPainter(Painter):
    """Painter + CFace: açıklığa kırpılan yüzler (mürekkepsiz)."""

    def draw(self, faces, light, clip=None, mirror=None, tint=None, ink=True, alpha_mul=1.0, flat=False):
        cam = self.cam
        ss = self.ss
        nf, nd = cam.f, float(cam.f @ cam.pos) + self.near
        for fc in faces:
            P = clip_poly(fc.p, nf, nd)
            if P is None:
                continue
            xy, _ = cam.proj(P)
            xy = xy * ss
            c3 = getattr(fc, 'clip3', None)
            if c3 is not None:
                Q = clip_poly(c3, nf, nd)
                if Q is None:
                    continue
                cq, _ = cam.proj(Q)
                xy = clip2d(xy, cq * ss)
                if xy is None:
                    continue
            if fc.kind is not None and not flat:
                self._fast(fc, xy, light, tint, alpha_mul)
            elif fc.mat is not None and not flat:
                self._pp(fc, P, xy, fc.n, light, tint, alpha_mul)
            else:
                L = light.at(fc.n[None], P.mean(0)[None])[0]
                col = fc.col * (L * (1 - fc.emit) + fc.emit)
                col = self._fog(col, P.mean(0))
                if tint is not None:
                    col = col * tint[0] + np.asarray(tint[1]) * (1 - tint[0])
                a = fc.alpha * alpha_mul
                rgba = tuple(int(max(0, min(1, c)) * 255) for c in col) + (int(255 * a),)
                self.d.polygon([tuple(p) for p in xy], fill=rgba)
            if ink and fc.ink is not False and c3 is None:
                self._ink(fc, P, xy)


# ---------- dönel yüzeyler (ekrana dönük, dokulu) ----------
def rev_face(cam, c, zs, rs, tex, col, ink=True, inkw=0.7, alpha=1.0, rib=None):
    """Dönel yüzey: profil (z, r) listeleri; tex(phi, z, nx) → renk (N,3). rib: (sayı, genlik) yiv normal sapması."""
    c = np.asarray(c, np.float64)
    vd = np.array([c[0] - cam.pos[0], c[1] - cam.pos[1], 0.0])
    vh = vd / (np.linalg.norm(vd) + 1e-9)
    right = nrm(np.cross(vh, [0, 0, 1.0]))
    up = np.array([0, 0, 1.0])
    tow = -vh
    zs = np.asarray(zs, np.float64)
    rs = np.asarray(rs, np.float64)
    base = np.array([c[0], c[1], 0.0])
    pts = [base + right * r + up * z for z, r in zip(zs, rs)]
    pts += [base - right * r + up * z for z, r in zip(zs[::-1], rs[::-1])]
    drdz = np.gradient(rs, zs)

    def fn(u, v, P):
        z = v
        r = np.interp(z, zs, rs)
        nx = np.clip(u / np.maximum(r, 1e-3), -1, 1)
        nz = np.sqrt(np.clip(1 - nx * nx, 0, 1))
        Nh = nx[:, None] * right[None] + nz[:, None] * tow[None]
        phi = np.arctan2(Nh[:, 1], Nh[:, 0])
        alb = tex(phi, z, nx)
        if rib is not None:
            nr, amp = rib
            ph = _fr(phi * nr / (2 * math.pi))
            dl = amp * np.sin(2 * math.pi * ph)
            cr, sr = np.cos(dl), np.sin(dl)
            Nh = Nh * cr[:, None] + np.stack([-Nh[:, 1], Nh[:, 0], np.zeros(len(z))], 1) * sr[:, None]
            alb = alb * (0.80 + 0.20 * np.abs(np.sin(math.pi * ph)) ** 0.6)[:, None]
        sl = np.interp(z, zs, drdz)
        N = Nh + up[None] * (-sl)[:, None]
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        return alb, None, N
    edges = list(range(len(zs) - 1)) + list(range(len(zs), 2 * len(zs) - 1)) if ink else False
    return Face(pts, col, mat=(fn, base, right, up), two=True, ink=edges, inkw=inkw, alpha=alpha)


def disc(c, z, R, col, n=20, inkw=0.4):
    pts = [(c[0] + R * math.cos(2 * math.pi * k / n), c[1] + R * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    return Face(pts, col, two=True, inkw=inkw)


def minaret_tex(H, decay=0.0, style='ub', seed=0):
    def tex(phi, z, nx):
        n = len(z)
        s = phi / (2 * math.pi) * 14.0
        a = _fr(s + z / 1.7)
        b = _fr(s - z / 1.7)
        c = _col(BRICK, n) * (0.94 + 0.06 * np.sin(np.floor(z / 0.22) * 7.1 + np.floor(s * 6)) ** 2)[:, None]
        c = np.where((_fr(z / 0.22) < 0.1)[:, None], c * 0.88, c)
        ln = (np.minimum(a, 1 - a) < 0.06) | (np.minimum(b, 1 - b) < 0.06)
        g1 = TURQ if style != 'tk' else GREEN_T
        c = np.where(ln[:, None], g1[None], c)
        ctr = (np.abs(a - 0.5) < 0.12) & (np.abs(b - 0.5) < 0.12)
        c = np.where(ctr[:, None], LAPIS[None], c)
        for zr in (H * 0.32, H * 0.62):
            ring = np.abs(z - zr) < 0.45
            c = np.where(ring[:, None], rope(s * 0.6, z, 0.5), c)
        c = np.where((z < 2.6)[:, None], _col(MARBLE * 0.95, n), c)
        return _decay(c, s * 1.2, z, decay, seed)
    return tex


def cornice_tex(phi, z, nx):
    n = len(z)
    s = phi / (2 * math.pi) * 28.0
    lx = _fr(s) - 0.5
    row = np.floor(z / 0.55)
    c = _col(LAPIS, n)
    arch = (np.abs(lx) < 0.38) & (_fr(z / 0.55) < 0.75 - 1.2 * lx * lx)
    c = np.where(arch[:, None], np.where((row % 2 == 0)[:, None], TURQ[None], WHITE[None]), c)
    return c


def lantern_tex(phi, z, nx):
    n = len(z)
    s = phi / (2 * math.pi) * 8.0
    lx = (_fr(s) - 0.5) * 2.4
    c = _col(BRICK, n)
    op = arch_sd(lx, z, 0.0, 0.42, 0.9, 0.42) > 0
    c = np.where(op[:, None], SHADE[None] * 1.4, c)
    return c


def minaret(cam, x, y, R0, R1, H, style='ub', decay=0.0, Hw=16.0, grow=1.0, broken=0.0):
    """Köşe minaresi: incelen gövde (bennâî), mukarnaslı şerefe, fenerli tepe. Dönüş: (alt, üst) Obj listeleri."""
    if grow <= 0.01:
        return [], []
    Ht = H * grow
    lo, hi = [], []
    zcut = min(Hw, Ht)
    zs = np.linspace(0.0, zcut, 3)
    rs = R0 + (R1 - R0) * zs / H
    lo.append(Obj([rev_face(cam, (x, y), zs, rs, minaret_tex(H, decay, style), BRICK, inkw=0.6)], closed=False, sort=False,
                  anchor=(x, y, zcut / 2), name='min_lo'))
    if Ht <= Hw + 0.05:
        return lo, hi
    top = H - 3.3 if broken < 0.5 else H - 3.3 - 4.0 * broken
    zt = min(Ht, top)
    zs = np.linspace(Hw, zt, 4)
    rs = R0 + (R1 - R0) * zs / H
    fs = [rev_face(cam, (x, y), zs, rs, minaret_tex(H, decay, style), BRICK, inkw=0.6)]
    if Ht >= top + 0.05 and broken < 0.5:
        Rc = R1 * 1.32
        zc = np.array([top, top + 0.5, top + 1.3])
        fs.append(rev_face(cam, (x, y), zc, np.array([R1 * 1.02, Rc * 0.92, Rc]), cornice_tex, LAPIS, inkw=0.5))
        fs.append(disc((x, y), top + 1.3, Rc, BRICK * 1.02))
        if Ht >= top + 1.6:
            zl = np.array([top + 1.3, top + 3.0])
            fs.append(rev_face(cam, (x, y), zl, np.array([R1 * 0.8, R1 * 0.8]), lantern_tex, BRICK, inkw=0.5))
            fs.append(disc((x, y), top + 3.0, R1 * 0.95, BRICK * 0.95))
            if style == 'tk':
                fs.append(dome(cam, (x, y, top + 3.0), R1 * 0.85, DOME_T, hr=1.0, point=0.1))
    elif broken >= 0.5:
        fs.append(disc((x, y), zt, R0 + (R1 - R0) * zt / H, BRICK_D))
    hi.append(Obj(fs, closed=False, sort=False, anchor=(x, y, (Hw + zt) / 2), name='min_hi'))
    return lo, hi


def drum_tex(H0, H1):
    def tex(phi, z, nx):
        n = len(z)
        s = phi / (2 * math.pi) * 20.0
        rel = (z - H0) / max(H1 - H0, 1e-3)
        c = _col(LAPIS, n)
        band = (rel > 0.22) & (rel < 0.86)
        lz = (rel - 0.22) / 0.64
        tri = np.abs(2 * _fr(s) - 1)
        ch = band & (np.abs(lz - (0.2 + 0.6 * tri)) < 0.09)
        ch2 = band & (np.abs(lz - (0.8 - 0.6 * tri)) < 0.09)
        c = np.where((ch | ch2)[:, None], WHITE[None], c)
        dm = band & (np.abs(_fr(s) - 0.5) + np.abs(lz - 0.5) * 0.6 < 0.12)
        c = np.where(dm[:, None], YEL[None], c)
        for zr in (0.18, 0.90):
            c = np.where((np.abs(rel - zr) < 0.035)[:, None], TURQ[None], c)
        c = np.where((rel < 0.14)[:, None], _col(BRICK, n), c)
        return c
    return tex


def melon_tex(col):
    def tex(phi, z, nx):
        return _col(col, len(z)) * (0.97 + 0.03 * np.sin(z * 3.0))[:, None]
    return tex


def melon_dome(cam, c, z0, drum_r, drum_h, R, Hd, nrib=32, grow=1.0, col=DOME_T, decay=0.0):
    """Yüksek kasnak üstünde yivli, şişkin (soğanımsı) kubbe ve alem."""
    if grow <= 0.01:
        return []
    x, y = c
    fs = []
    zd = z0 + drum_h * _cl(grow / 0.5)
    zz = np.array([z0, zd])
    fs.append(rev_face(cam, (x, y), zz, np.array([drum_r, drum_r]), drum_tex(z0, z0 + drum_h), LAPIS, inkw=0.6))
    g2 = _cl((grow - 0.5) / 0.5)
    if g2 > 0.01:
        fs.append(disc((x, y), zd, drum_r * 1.02, BRICK))
        t = np.linspace(0, 1, 12)
        prof_r = R * (1.0 + 0.16 * np.sin(np.pi * np.clip(t * 1.25, 0, 1))) * np.cos(t * np.pi / 2) ** 0.75
        prof_r[-1] = 0.0
        prof_z = zd + Hd * g2 * (np.sin(t * np.pi / 2) ** 0.9 + 0.12 * t ** 6) / 1.12
        prof_r[0] = drum_r * 0.98
        dc = col if decay < 0.3 else col * (1 - 0.35 * decay) + BRICK_D * 0.35 * decay
        fs.append(rev_face(cam, (x, y), prof_z, prof_r, melon_tex(dc), dc, inkw=0.7,
                           rib=(nrib, 0.42) if nrib > 0 else None))
        if g2 > 0.95:
            fs.append(cylinder(cam, (x, y, 0), 0.08, prof_z[-1] - 0.1, prof_z[-1] + 1.6, GOLD, inkw=0.3))
    return [Obj(fs, closed=False, sort=False, anchor=(x, y, z0 + drum_h), name='dome')]


# ---------- taçkapı ve eyvan ----------
class Portal:
    """Cephe düzleminde taçkapı / eyvan: o (x, y) düzlem ortası, en dışa normal (2B). x sağa (dışarıdan bakınca), n dışa."""

    def __init__(self, o, en, W, H, hw, zs, hr, Dp, Tp, rec, roof_z, style='ub', main=False):
        self.o = np.array(o, np.float64)
        self.en = nrm([en[0], en[1], 0.0])[:2]
        self.ex = np.array([-self.en[1], self.en[0]])
        self.W, self.H, self.hw, self.zs, self.hr = W, H, hw, zs, hr
        self.Dp, self.Tp, self.rec, self.roof_z = Dp, Tp, rec, roof_z
        self.style, self.main = style, main

    def P(self, x, n, z):
        q = self.o + self.ex * x + self.en * n
        return (float(q[0]), float(q[1]), float(z))

    def opening(self, n=None):
        nn = self.Dp if n is None else n
        return [self.P(x, nn, z) for (x, z) in arch_poly(0.0, self.hw, 0.0, self.zs, self.hr, 10)]

    def faces(self, decay=0.0, lit=0.0, grow=1.0, seed=0):
        W, H, hw, zs, hr = self.W, self.H, self.hw, self.zs, self.hr
        Dp, Tp, rec, rz = self.Dp, self.Tp, self.rec, self.roof_z
        Hg = H * grow
        ex3 = np.array([self.ex[0], self.ex[1], 0.0])
        en3 = np.array([self.en[0], self.en[1], 0.0])
        up = np.array([0, 0, 1.0])
        out = []
        clip3 = self.opening()
        nb = Dp - rec
        # niş içi (açıklığa kırpılır)
        ztop = min(Hg, zs + hr)
        if Hg > 0.5:
            fl = [self.P(-hw, Dp, 0.02), self.P(hw, Dp, 0.02), self.P(hw, nb, 0.02), self.P(-hw, nb, 0.02)]
            out.append(cface(fl, PAVE, up, clip3, mat=(court_floor_fn(seed + 9), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])),
                             q=3))
            back = [self.P(x, nb, min(z, Hg)) for (x, z) in arch_poly(0.0, hw, 0.0, zs, hr, 10)]
            fnb = recess_fn(rec, self.style, decay, kind='back', W=2 * hw, door_w=hw * (0.9 if self.main else 0.75), lit=lit, seed=seed)
            out.append(cface(back, WOOD, en3, clip3, mat=(fnb, np.array(self.P(-hw, nb, 0.0)), ex3, up), q=2))
            for sg in (-1, 1):
                zz = min(Hg, zs)
                pts = [self.P(sg * hw, Dp, 0.0), self.P(sg * hw, nb, 0.0), self.P(sg * hw, nb, zz), self.P(sg * hw, Dp, zz)]
                fns = recess_fn(rec, self.style, decay, kind='side', seed=seed + 1)
                out.append(cface(pts, BRICK, -sg * ex3, clip3, mat=(fns, np.array(self.P(sg * hw, Dp, 0.0)), -en3, up), q=2))
            if Hg > zs:
                arc = [(x, z) for (x, z) in arch_poly(0.0, hw, 0.0, zs, hr, 10)[2:]]
                fnv = recess_fn(rec, self.style, decay, kind='vault', seed=seed + 2)
                for i in range(len(arc) - 1):
                    (x0, z0), (x1, z1) = arc[i], arc[i + 1]
                    if min(z0, z1) > Hg:
                        continue
                    z0, z1 = min(z0, Hg), min(z1, Hg)
                    pts = [self.P(x0, Dp, z0), self.P(x1, Dp, z1), self.P(x1, nb, z1), self.P(x0, nb, z0)]
                    cx_, cz_ = (x0 + x1) / 2, (z0 + z1) / 2
                    nin = -ex3 * cx_ - up * (cz_ - zs)
                    out.append(cface(pts, LAPIS, nin, clip3, mat=(fnv, np.array(self.P(0.0, Dp, 0.0)), ex3, up), q=2))
        # yanlar, tepe, arka (dam üstü)
        fsd = plain_fn(Dp + Tp, H, decay, seed + 4)
        for sg in (-1, 1):
            xs = sg * W / 2
            pts = [self.P(xs, Dp, 0.0), self.P(xs, 0.0, 0.0), self.P(xs, 0.0, min(rz, Hg)), self.P(xs, -Tp, min(rz, Hg)),
                   self.P(xs, -Tp, Hg), self.P(xs, Dp, Hg)]
            if Hg <= rz:
                pts = [self.P(xs, Dp, 0.0), self.P(xs, 0.0, 0.0), self.P(xs, 0.0, Hg), self.P(xs, Dp, Hg)]
            out.append(_face(pts, BRICK, sg * ex3, mat=(fsd, np.array(self.P(xs, -Tp, 0.0)), en3, up), inkw=0.7))
        if Hg > rz:
            pts = [self.P(-W / 2, -Tp, rz), self.P(W / 2, -Tp, rz), self.P(W / 2, -Tp, Hg), self.P(-W / 2, -Tp, Hg)]
            out.append(_face(pts, BRICK, -en3, mat=(plain_fn(W, H, decay, seed + 5), np.array(self.P(W / 2, -Tp, 0.0)), -ex3, up), inkw=0.7))
        top = [self.P(-W / 2, -Tp if Hg > rz else 0.0, Hg), self.P(W / 2, -Tp if Hg > rz else 0.0, Hg), self.P(W / 2, Dp, Hg),
               self.P(-W / 2, Dp, Hg)]
        out.append(_face(top, BRICK * 1.03, up, inkw=0.5))
        # ön yüz parçaları (açıklık dışında)
        fnf = pishtaq_fn(W, H, hw, zs, hr, self.style, decay, seed)
        mat = (fnf, np.array(self.P(-W / 2, Dp, 0.0)), ex3, up)
        zl = min(Hg, zs)
        out.append(_face([self.P(-W / 2, Dp, 0.0), self.P(-hw, Dp, 0.0), self.P(-hw, Dp, zl), self.P(-hw, Dp, Hg), self.P(-W / 2, Dp, Hg)],
                         BRICK, en3, mat=mat, ink=[1, 3, 4], inkw=0.8))
        out.append(_face([self.P(hw, Dp, 0.0), self.P(W / 2, Dp, 0.0), self.P(W / 2, Dp, Hg), self.P(hw, Dp, Hg), self.P(hw, Dp, zl)],
                         BRICK, en3, mat=mat, ink=[1, 2, 4], inkw=0.8))
        if Hg > zs:
            arc = arch_poly(0.0, hw, 0.0, zs, hr, 10)[2:][::-1]          # sol üzengiden sağa
            pts = [self.P(x, Dp, min(z, Hg)) for (x, z) in arc] + [self.P(hw, Dp, Hg), self.P(-hw, Dp, Hg)]
            k = len(arc)
            out.append(_face(pts, BRICK, en3, mat=mat, ink=list(range(k - 1)) + [k], inkw=0.8))
        return out


# ---------- medreseler ----------
MADRASAS = {
    'ub': dict(lf=LF(-35.0, 0.0, (0.0, 1.0), (-1.0, 0.0)), Wf=56.0, D=81.0, Hw=16.5, Wp=21.0, Hp=33.0, Dp=1.6, Tp=2.6,
               hw=5.4, zs=17.0, hr=7.8, rec=5.5, court=(15.0, 24.0, 56.0), nb=3,
               mins=[(-28.0, 0.0, 2.3, 1.75, 33.0), (28.0, 0.0, 2.3, 1.75, 33.0), (-28.0, 81.0, 2.1, 1.65, 31.0),
                     (28.0, 81.0, 2.1, 1.65, 31.0)], domes=[]),
    'sd': dict(lf=LF(35.0, 0.0, (0.0, -1.0), (1.0, 0.0)), Wf=57.0, D=70.0, Hw=16.0, Wp=21.0, Hp=32.0, Dp=1.6, Tp=2.6,
               hw=5.4, zs=16.5, hr=7.6, rec=5.5, court=(16.0, 22.0, 50.0), nb=3,
               mins=[(-28.5, 0.0, 2.2, 1.7, 31.0), (28.5, 0.0, 2.2, 1.7, 31.0)],
               domes=[(-17.0, 8.0, 5.0, 7.0, 5.6, 8.2, 32), (17.0, 8.0, 5.0, 7.0, 5.6, 8.2, 32)]),
    'tk': dict(lf=LF(0.0, 40.0, (1.0, 0.0), (0.0, 1.0)), Wf=76.0, D=70.0, Hw=14.0, Wp=20.0, Hp=27.0, Dp=1.4, Tp=2.4,
               hw=5.0, zs=13.5, hr=6.8, rec=5.0, court=(22.0, 16.0, 56.0), nb=5,
               mins=[(-38.0, 0.0, 1.9, 1.6, 19.5), (38.0, 0.0, 1.9, 1.6, 19.5)],
               domes=[(-30.0, 36.0, 6.2, 3.0, 7.0, 7.4, 0)]),
}
ORDER = ('ub', 'sd', 'tk')


def footprint(key):
    m = MADRASAS[key]
    lf = m['lf']
    return [lf.xy(-m['Wf'] / 2, 0.0), lf.xy(m['Wf'] / 2, 0.0), lf.xy(m['Wf'] / 2, m['D']), lf.xy(-m['Wf'] / 2, m['D'])]


def center(key):
    m = MADRASAS[key]
    return m['lf'].xy(0.0, m['D'] / 2)


def portal_main(key):
    m = MADRASAS[key]
    lf = m['lf']
    return Portal(lf.xy(0.0, 0.0), -lf.ed, m['Wp'], m['Hp'], m['hw'], m['zs'], m['hr'], m['Dp'], m['Tp'], m['rec'], m['Hw'],
                  style=key, main=True)


def court_portals(key):
    m = MADRASAS[key]
    lf = m['lf']
    Cs, C0, C1 = m['court']
    Hw = m['Hw']
    Hi = Hw + 3.5
    ps = {}
    ps['back'] = Portal(lf.xy(0.0, C1), -lf.ed, 13.0, Hi, 3.8, 8.0, 4.8, 0.8, 1.6, 9.0, Hw, style=key)
    ps['front'] = Portal(lf.xy(0.0, C0), lf.ed, 12.0, Hi, 3.5, 7.6, 4.4, 0.8, 1.6, 7.0, Hw, style=key)
    mid = (C0 + C1) / 2
    ps['left'] = Portal(lf.xy(-Cs, mid), lf.es, 10.0, Hi - 0.5, 3.0, 7.2, 3.8, 0.8, 1.6, 6.0, Hw, style=key)
    ps['right'] = Portal(lf.xy(Cs, mid), -lf.es, 10.0, Hi - 0.5, 3.0, 7.2, 3.8, 0.8, 1.6, 6.0, Hw, style=key)
    return ps


def _block(lf, s0, s1, d0, d1, H, fns, seed=0, spans=None):
    """Kutu: fns = {'front','back','left','right'}: (doku, renk) ya da None (yüz yok). Tavan dam dokusuyla.
    spans: {'back': (s_a, s_b)} gibi: o yüz yalnız bu aralıkta (avluya bakan kısım) çizilir."""
    corners = {'a': (s0, d0), 'b': (s1, d0), 'c': (s1, d1), 'd': (s0, d1)}
    sides = {'front': ('b', 'a', -lf.v(0, 1)), 'right': ('c', 'b', lf.v(1, 0)), 'back': ('d', 'c', lf.v(0, 1)),
             'left': ('a', 'd', -lf.v(1, 0))}
    spans = spans or {}
    fs = []
    up = np.array([0, 0, 1.0])
    for k, (ka, kb, out) in sides.items():
        spec = fns.get(k)
        if spec is None:
            continue
        fn, col = spec
        (sa, da), (sb, db) = corners[ka], corners[kb]
        if k in spans:
            ta, tb = spans[k]
            if k in ('front', 'back'):
                sa, sb = (tb, ta) if k == 'front' else (ta, tb)
            else:
                da, db = (tb, ta) if k == 'right' else (ta, tb)
        A, B = lf.p(sa, da, 0.0), lf.p(sb, db, 0.0)
        u = nrm(np.array(B) - np.array(A))
        pts = [A, B, lf.p(sb, db, H), lf.p(sa, da, H)]
        fs.append(_face(pts, col, out, mat=(fn, np.array(A), u, up) if fn is not None else None, inkw=0.7))
    top = [lf.p(s0, d0, H), lf.p(s1, d0, H), lf.p(s1, d1, H), lf.p(s0, d1, H)]
    fs.append(_face(top, ROOF, up, mat=(roof_fn(seed), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), inkw=0.5, q=3))
    return fs


def tree(cam, x, y, h, kind='round', col=None):
    if kind == 'poplar':
        cc = POPLAR if col is None else col
        return Obj([cylinder(cam, (x, y, 0), 0.18, 0.0, h * 0.25, np.array([0.40, 0.33, 0.26]), inkw=0.4),
                    cone(cam, (x, y, 0), h * 0.12, h * 0.10, h, cc * (0.92 + 0.12 * math.cos(x)), inkw=0.5)],
                   closed=False, sort=False, anchor=(x, y, h / 2), name='tree')
    cc = LEAF if col is None else col
    return Obj([cylinder(cam, (x, y, 0), 0.24, 0.0, h * 0.45, np.array([0.42, 0.34, 0.26]), inkw=0.4),
                dome(cam, (x, y, h * 0.36), h * 0.40, cc * (0.92 + 0.12 * math.cos(y)), hr=1.0, point=0.0)],
               closed=False, sort=False, anchor=(x, y, h / 2), name='tree')


def madrasa(cam, key, decay=0.0, lit=0.0, grow=1.0, trees=True, inside=False, parts=None):
    """Bir medrese: [(Obj, alt katman)]. grow 0..1 inşa (duvarlar, taçkapı, minare, kubbe). inside: avlu içi bakışı."""
    m = MADRASAS[key]
    lf = m['lf']
    Wf, D, Hw = m['Wf'], m['D'], m['Hw']
    Cs, C0, C1 = m['court']
    Wp = m['Wp']
    seed = {'ub': 1, 'sd': 2, 'tk': 3}[key]
    gw = _cl(grow / 0.55)
    Hb = Hw * gw
    res = []
    if Hb < 0.05:
        return res
    zsp = Hw * 0.53
    wing = (Wf / 2 - Wp / 2)
    wl = wing_fn(wing, Hw, m['nb'], zsp, key, decay, lit, seed)
    wr = wing_fn(wing, Hw, m['nb'], zsp, key, decay, lit, seed + 1)
    pf = (plain_fn(D, Hw, decay, seed, nb=8), BRICK)
    cf = lambda Wc, sd_: (wing_fn(Wc, Hw, max(2, int(Wc / 4.6)), zsp, key, decay, lit, sd_, court=True), BRICK)  # noqa: E731
    # ön blok: cephe iki parça (taçkapının iki yanı)
    fsF = _block(lf, -Wf / 2, Wf / 2, 0.0, C0, Hb, {'back': cf(2 * Cs, seed + 2), 'left': pf, 'right': pf}, seed,
                 spans={'back': (-Cs, Cs)})
    up = np.array([0, 0, 1.0])
    for (sa, sb, fn) in ((-Wf / 2, -Wp / 2, wl), (Wp / 2, Wf / 2, wr)):
        A, B = lf.p(sa, 0.0, 0.0), lf.p(sb, 0.0, 0.0)
        u = nrm(np.array(B) - np.array(A))
        fsF.append(_face([A, B, lf.p(sb, 0.0, Hb), lf.p(sa, 0.0, Hb)], BRICK, -lf.v(0, 1), mat=(fn, np.array(A), u, up), inkw=0.8))
    res.append((Obj(fsF, closed=True, sort=True, anchor=lf.p(0.0, C0 / 2, Hb / 2), name='blk'), 0.0))
    fsB = _block(lf, -Wf / 2, Wf / 2, C1, D, Hb, {'front': cf(2 * Cs, seed + 3), 'back': (plain_fn(Wf, Hw, decay, seed + 1, nb=6), BRICK),
                                                  'left': pf, 'right': pf}, seed + 1, spans={'front': (-Cs, Cs)})
    res.append((Obj(fsB, closed=True, sort=True, anchor=lf.p(0.0, (C1 + D) / 2, Hb / 2), name='blk'), 0.0))
    for sg in (-1, 1):
        s0, s1 = (-Wf / 2, -Cs) if sg < 0 else (Cs, Wf / 2)
        fns = {'left': pf, 'right': cf(C1 - C0, seed + 4)} if sg < 0 else {'left': cf(C1 - C0, seed + 5), 'right': pf}
        fsS = _block(lf, s0, s1, C0, C1, Hb, fns, seed + 2)
        res.append((Obj(fsS, closed=True, sort=True, anchor=lf.p((s0 + s1) / 2, (C0 + C1) / 2, Hb / 2), name='blk'), 0.0))
    # avlu zemini
    fl = [lf.p(-Cs, C0, 0.03), lf.p(Cs, C0, 0.03), lf.p(Cs, C1, 0.03), lf.p(-Cs, C1, 0.03)]
    res.append((Obj([_face(fl, PAVE, up, mat=(court_floor_fn(seed), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])),
                           ink=False, q=3)], closed=False, anchor=lf.p(0.0, (C0 + C1) / 2, 0.0), name='court'), -0.5))
    # taçkapı ve eyvanlar
    gp = _cl((grow - 0.25) / 0.5)
    if gp > 0.01:
        pm = portal_main(key)
        res.append((Obj(pm.faces(decay, lit, gp, seed), closed=True, sort=False, anchor=pm.P(0.0, 0.0, m['Hp'] * 0.4), name='portal'), 1.0))
        for nm, pc in court_portals(key).items():
            res.append((Obj(pc.faces(decay, lit, _cl((grow - 0.35) / 0.4), seed + 7), closed=True, sort=False,
                            anchor=pc.P(0.0, 0.0, pc.H * 0.4), name='iwan_' + nm), 1.0))
    # minareler
    gm = _cl((grow - 0.45) / 0.4)
    for (s, d, R0, R1, Hm) in m['mins']:
        x, y = lf.xy(s, d)
        lo, hi = minaret(cam, x, y, R0, R1, Hm, key, decay, Hw, gm, broken=decay if key == 'ub' else 0.0)
        res += [(o, 0.0) for o in lo] + [(o, 1.0) for o in hi]
    # kubbeler
    gd = _cl((grow - 0.7) / 0.3)
    for (s, d, dr, dh, R, Hd, nrib) in m['domes']:
        x, y = lf.xy(s, d)
        for o in melon_dome(cam, (x, y), Hw, dr, dh, R, Hd, nrib, gd, decay=decay):
            res.append((o, 1.0))
    if trees and grow > 0.99 and key in ('sd', 'tk'):
        rr = np.random.default_rng(seed + 40)
        for k in range(5 if key == 'sd' else 9):
            s = float(rr.uniform(-Cs + 4, Cs - 4))
            d = float(rr.uniform(C0 + 5, C1 - 5))
            if abs(s) < 3.5:
                continue
            x, y = lf.xy(s, d)
            res.append((tree(cam, x, y, float(rr.uniform(6.5, 8.5))), 1.0))
    return res


# ---------- şehir ----------
_R = np.random.default_rng(1417)
SQUARE = (-35.0, 35.0, -70.0, 40.0)        # meydan (döşeme), güneyde caddeye açılır
KEEP = [(-118.0, -33.0, -31.0, 31.0), (33.0, 107.0, -31.0, 31.0), (-41.0, 41.0, 38.0, 112.0), (-38.0, 38.0, -95.0, 40.0)]
HOUSES = []
_hx, _hy, _hw = np.zeros(0), np.zeros(0), np.zeros(0)
_tries = 0
while len(HOUSES) < 760 and _tries < 60000:
    _tries += 1
    if _R.random() < 0.86:
        r = 40.0 + 270.0 * math.sqrt(float(_R.uniform(0.0, 1.0)))       # sık şehir dokusu
    else:
        r = 310.0 + 210.0 * float(_R.uniform(0.0, 1.0))                  # dış mahalleler, bahçeler arasında
    a = float(_R.uniform(0, 2 * math.pi))
    x, y = r * math.cos(a), r * math.sin(a)
    if any(x0 - 4 < x < x1 + 4 and y0 - 4 < y < y1 + 4 for (x0, x1, y0, y1) in KEEP):
        continue
    if abs(x + 2.0) < 7.0 and y < -60:        # güneye giden cadde
        continue
    if abs(y + 110.0) < 6.0 or abs(x - 150.0) < 6.0 or abs(x + 170.0) < 6.0 or abs(y - 150.0) < 6.0:
        continue
    w = float(_R.uniform(8.0, 16.0)); d = float(_R.uniform(7.0, 14.0))
    if len(_hx) and np.any(np.hypot(_hx - x, _hy - y) <= 0.52 * (w + _hw) + 1.2):
        continue
    rot = float(_R.uniform(-8, 8)) + (0 if _R.random() < 0.5 else 90)
    HOUSES.append((x, y, w, d, float(_R.uniform(3.4, 6.5)), rot, int(_R.integers(0, 4))))
    _hx, _hy, _hw = np.append(_hx, x), np.append(_hy, y), np.append(_hw, w)
HOUSE_COLS = [np.array([0.86, 0.78, 0.64]), np.array([0.80, 0.70, 0.56]), np.array([0.88, 0.82, 0.70]), np.array([0.76, 0.66, 0.52])]
TREES = []
for _k in range(900):
    r = 45.0 + 520.0 * math.sqrt(float(_R.uniform(0.0, 1.0))); a = float(_R.uniform(0, 2 * math.pi))
    x, y = r * math.cos(a), r * math.sin(a)
    if any(x0 - 2 < x < x1 + 2 and y0 - 2 < y < y1 + 2 for (x0, x1, y0, y1) in KEEP):
        continue
    if np.any(np.hypot(_hx - x, _hy - y) < 0.55 * _hw + 2.5):
        continue
    TREES.append((x, y, float(_R.uniform(14, 22)) if _R.random() < 0.4 else float(_R.uniform(6, 10)),
                  'poplar' if _R.random() < 0.4 else 'round'))


def house_fn(col, seed):
    def fn(u, v, P):
        n = len(u)
        c = col[None] * (0.92 + 0.1 * vnoise(u + seed, v, 0.8, seed))[:, None]
        door = (np.abs(_fr(u / 7.0) - 0.3) < 0.07) & (v < 2.1)
        win = (np.abs(_fr(u / 3.5) - 0.6) < 0.08) & (np.abs(v - 2.9) < 0.45)
        c = np.where(door[:, None], _col(WOOD, n), c)
        c = np.where(win[:, None], _col(np.array([0.26, 0.22, 0.20]), n), c)
        return c
    return fn


def house(x, y, w, d, h, rot, col, near=True, seed=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(a, b):
        return (x + a * c - b * s, y + a * s + b * c)
    base = [P(-w / 2, -d / 2), P(w / 2, -d / 2), P(w / 2, d / 2), P(-w / 2, d / 2)]
    fs = []
    fn = house_fn(col, seed) if near else None
    up = np.array([0, 0, 1.0])
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        u = nrm([b[0] - a[0], b[1] - a[1], 0.0])
        out = np.array([u[1], -u[0], 0.0])
        fs.append(_face([(a[0], a[1], 0.0), (b[0], b[1], 0.0), (b[0], b[1], h), (a[0], a[1], h)], col, out,
                        mat=(fn, np.array([a[0], a[1], 0.0]), u, up) if fn is not None else None, inkw=0.5))
    fs.append(_face([(p[0], p[1], h) for p in base], col * 1.06, up, inkw=0.4))
    pr = [P(-w / 2 + 0.3, -d / 2 + 0.3), P(w / 2 - 0.3, -d / 2 + 0.3), P(w / 2 - 0.3, d / 2 - 0.3), P(-w / 2 + 0.3, d / 2 - 0.3)]
    fs.append(_face([(p[0], p[1], h + 0.02) for p in pr], col * 0.94, up, ink=False))
    return Obj(fs, closed=True, sort=True, anchor=(x, y, h / 2), name='house')


def town(cam, far=600.0, near=0.0, trees=True, houses=True):
    """[(Obj, mesafe)] kameraya göre."""
    res = []
    cxy = cam.pos[:2]
    for (x, y, w, d, h, rot, ci) in (HOUSES if houses else []):
        dd = math.hypot(x - cxy[0], y - cxy[1])
        if dd > far or dd < near or cam.depth(np.array([x, y, h / 2])) < -12:
            continue
        res.append((house(x, y, w, d, h, rot, HOUSE_COLS[ci], near=dd < 160, seed=ci), dd))
    if trees:
        for (x, y, h, kind) in TREES:
            dd = math.hypot(x - cxy[0], y - cxy[1])
            if dd > far or dd < near or cam.depth(np.array([x, y, h / 2])) < -12:
                continue
            res.append((tree(cam, x, y, h, kind), dd))
    return res


def ground(market=False, seed=5):
    """Toprak zemin, sokaklar; bugünkü meydan döşemeli (market=True: Uluğ Bey dönemi, toprak pazar yeri)."""
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 5.0, seed) + 0.4 * vnoise(x, y, 1.3, seed + 3)
        nb = vnoise(x, y, 60.0, seed + 5)
        c = EARTH[None] * (0.9 + 0.12 * n)[:, None]
        g = np.clip((nb - 0.55) * 3, 0, 1)
        c = c * (1 - 0.5 * g[:, None]) + np.array([0.52, 0.58, 0.38])[None] * (0.5 * g[:, None])
        road = (np.abs(x + 2.0) < 6.5) & (y < -60) | (np.abs(y + 110.0) < 5.0) | (np.abs(x - 150.0) < 5.0) | \
               (np.abs(x + 170.0) < 5.0) | (np.abs(y - 150.0) < 5.0)
        c = np.where(road[:, None], np.array([0.80, 0.74, 0.62])[None] * (0.95 + 0.06 * n)[:, None], c)
        sq = (x > SQUARE[0]) & (x < SQUARE[1]) & (y > SQUARE[2]) & (y < SQUARE[3])
        if market:
            mc = np.array([0.80, 0.71, 0.55])[None] * (0.88 + 0.16 * n)[:, None]
            c = np.where(sq[:, None], mc, c)
        else:
            cx_, cy_ = np.floor(x / 9.6), np.floor(y / 9.6)
            cell = vnoise(cx_ * 9.6 + 4.8, cy_ * 9.6 + 4.8, 3.0, seed + 7)          # levha başına ton
            st = SQ_PAVE[None] * (0.86 + 0.10 * cell + 0.06 * n)[:, None]
            bd = np.clip((0.5 - np.maximum(np.abs(_fr(x / 9.6) - 0.5), np.abs(_fr(y / 9.6) - 0.5))) / 0.06, 0, 1)
            st = st * (0.86 + 0.14 * bd)[:, None]
            c = np.where(sq[:, None], st, c)
        return c
    return Obj([Face([(-5000, -5000, 0), (5000, -5000, 0), (5000, 5000, 0), (-5000, 5000, 0)], EARTH,
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0,
               name='ground')


def assemble(cam, groups):
    """groups: [(mesafe, [(Obj, alt katman)])] → katmanları ayarlanmış Obj listesi (uzaktan yakına ressam sırası)."""
    out = []
    for rank, (dd, items) in enumerate(sorted(groups, key=lambda g: -g[0])):
        for o, sub in items:
            o.layer = 1.0 + rank + 0.1 * sub
            out.append(o)
    return out


def scene(cam, which=ORDER, decay=None, lit=0.0, grow=None, far=600.0, town_on=True, market=False, extra=()):
    """Registan + şehir: Obj listesi. decay/grow: {anahtar: değer}. extra: [(mesafe, [(Obj, alt)])]."""
    decay = decay or {}
    grow = grow or {}
    cxy = cam.pos[:2]
    groups = []
    for k in which:
        g = grow.get(k, 1.0)
        if g <= 0.0:
            continue
        cx, cy = center(k)
        fp = footprint(k)
        xs = [p[0] for p in fp]; ys = [p[1] for p in fp]
        nx_ = min(max(cxy[0], min(xs)), max(xs)); ny_ = min(max(cxy[1], min(ys)), max(ys))
        dd = 0.5 * math.hypot(cx - cxy[0], cy - cxy[1]) + 0.5 * math.hypot(nx_ - cxy[0], ny_ - cxy[1])
        groups.append((dd, madrasa(cam, k, decay.get(k, 0.0), lit, g)))
    if town_on:
        for o, dd in town(cam, far=far):
            groups.append((dd, [(o, 0.0)]))
    groups += list(extra)
    return [ground(market)] + assemble(cam, groups)


# ---------- pazar (Uluğ Bey dönemi meydanı) ----------
AWN = [np.array(c) for c in ((0.78, 0.30, 0.22), (0.86, 0.72, 0.42), (0.30, 0.46, 0.58), (0.62, 0.46, 0.30), (0.40, 0.52, 0.34))]
GOODS = [np.array(c) for c in ((0.86, 0.78, 0.36), (0.72, 0.22, 0.18), (0.62, 0.70, 0.34), (0.90, 0.58, 0.22), (0.56, 0.36, 0.52))]


def stall_fn(c1, c2):
    def fn(u, v, P):
        m = _fr(u / 0.55) < 0.5
        return np.where(m[:, None], c1[None], c2[None])
    return fn


def carpet_fn(seed):
    cols = [np.array([0.62, 0.18, 0.16]), np.array([0.20, 0.26, 0.46]), np.array([0.86, 0.74, 0.50])]

    def fn(u, v, P):
        n = len(u)
        c = _col(cols[seed % 2], n)
        bx = np.minimum(u, 1.4 - u); bz = np.minimum(v, 2.0 - v)
        b = np.minimum(bx, bz)
        c = np.where(((b > 0.08) & (b < 0.2))[:, None], cols[2][None], c)
        md = (np.abs(u - 0.7) + np.abs(v - 1.0) * 0.7) < 0.32
        c = np.where(md[:, None], cols[(seed + 1) % 2][None] * 1.1, c)
        return c
    return fn


def stall(cam, x, y, rot, seed):
    """Tezgâh: ahşap tezgâh, dört direk, çizgili tente, üstünde mallar (temsilî)."""
    r = np.random.default_rng(seed)
    c, s = math.cos(rot), math.sin(rot)

    def P(a, b, z):
        return (x + a * c - b * s, y + a * s + b * c, z)
    up = np.array([0, 0, 1.0])
    fs = []
    w, d = 3.2, 1.8
    ext = np.array([c, s, 0.0]); eyy = np.array([-s, c, 0.0])
    # tezgâh
    pts = [P(-w / 2, -d / 2, 0), P(w / 2, -d / 2, 0), P(w / 2, d / 2 - 0.6, 0), P(-w / 2, d / 2 - 0.6, 0)]
    fs += [_face([P(-w / 2, -d / 2, 0), P(w / 2, -d / 2, 0), P(w / 2, -d / 2, 0.9), P(-w / 2, -d / 2, 0.9)], WOOD, -eyy, inkw=0.4)]
    fs += [_face([P(-w / 2, -d / 2, 0.9), P(w / 2, -d / 2, 0.9), P(w / 2, d / 2 - 0.6, 0.9), P(-w / 2, d / 2 - 0.6, 0.9)], WOOD * 1.2, up, inkw=0.4)]
    for sg in (-1, 1):
        fs.append(_face([P(sg * w / 2, -d / 2, 0), P(sg * w / 2, d / 2 - 0.6, 0), P(sg * w / 2, d / 2 - 0.6, 0.9), P(sg * w / 2, -d / 2, 0.9)],
                        WOOD * 0.9, sg * ext, inkw=0.4))
    # direkler
    for (a, b, hh) in ((-w / 2, -d / 2 - 0.3, 2.4), (w / 2, -d / 2 - 0.3, 2.4), (-w / 2, d / 2, 2.9), (w / 2, d / 2, 2.9)):
        fs.append(Face([P(a - 0.05, b, 0), P(a + 0.05, b, 0), P(a + 0.05, b, hh), P(a - 0.05, b, hh)], WOOD * 0.8, two=True, inkw=0.3))
    # tente
    c1, c2 = AWN[seed % len(AWN)], AWN[(seed + 2) % len(AWN)] * 0.6 + WHITE * 0.4
    awn = [P(-w / 2 - 0.2, -d / 2 - 0.5, 2.35), P(w / 2 + 0.2, -d / 2 - 0.5, 2.35), P(w / 2 + 0.2, d / 2 + 0.1, 2.95), P(-w / 2 - 0.2, d / 2 + 0.1, 2.95)]
    fs.append(Face(awn, c1, mat=(stall_fn(c1, c2), np.array(awn[0]), ext, nrm(np.array(awn[3]) - np.array(awn[0]))), two=True, inkw=0.5))
    # mallar
    goods = []
    g = GOODS[int(r.integers(0, len(GOODS)))]
    for k in range(int(r.integers(4, 8))):
        a = float(r.uniform(-w / 2 + 0.3, w / 2 - 0.3)); b = float(r.uniform(-d / 2 + 0.25, d / 2 - 0.85))
        rr = float(r.uniform(0.16, 0.26))
        goods.append(dome(cam, P(a, b, 0.9 + rr * 0.3), rr, g * float(r.uniform(0.88, 1.08)), hr=1.0, point=0.0, ink=True))
    objs = [Obj(fs, closed=False, sort=True, anchor=P(0, 0, 1.2), name='stall'), Obj(goods, closed=False, sort=True, anchor=P(0, -0.2, 1.0), name='goods')]
    # halı (bazı tezgâhlarda arkada asılı)
    if seed % 3 == 0:
        o = np.array(P(-0.7, d / 2 + 0.02, 0.3))
        objs.append(Obj([Face([tuple(o), tuple(o + ext * 1.4), tuple(o + ext * 1.4 + up * 2.0), tuple(o + up * 2.0)], AWN[0],
                              mat=(carpet_fn(seed), o, ext, up), two=True, inkw=0.4)], closed=False, anchor=P(0, d / 2, 1.3), name='carpet'))
    return objs


def market(cam, n_rows=4, seed=3, n_cols=7):
    """[(mesafe, [(Obj, 0)])] tezgâh sıraları (meydanda)."""
    out = []
    r = np.random.default_rng(seed)
    cxy = cam.pos[:2]
    k = 0
    dy = 60.0 / max(n_rows, 1)
    dx = 56.0 / max(n_cols - 1, 1)
    for row in range(n_rows):
        y = 22.0 - row * dy
        for col in range(n_cols):
            x = -28.0 + col * dx + float(r.normal(0, 0.6))
            rot = 0.0 if row % 2 == 0 else math.pi
            dd = math.hypot(x - cxy[0], y - cxy[1])
            out.append((dd, [(o, 0.0) for o in stall(cam, x, y + float(r.normal(0, 0.5)), rot + float(r.normal(0, 0.05)), seed * 31 + k)]))
            k += 1
    return out


# ---------- depo: çuval ve sandıklar ----------
SACK = np.array([0.74, 0.64, 0.46])


def depot(cam, key='ub', n=26, seed=9):
    """Taçkapı önünde ve nişte yığılı çuval ve sandıklar (temsilî)."""
    m = MADRASAS[key]
    lf = m['lf']
    r = np.random.default_rng(seed)
    items = []
    for k in range(n):
        s = float(r.uniform(-9.0, 9.0)); d = float(r.uniform(-9.0, -1.2))
        x, y = lf.xy(s, d)
        if r.random() < 0.6:
            rr = float(r.uniform(0.45, 0.6))
            items.append(Obj([dome(cam, (x, y, 0.0), rr, SACK * float(r.uniform(0.85, 1.05)), hr=1.3, point=0.0)], closed=False,
                             anchor=(x, y, 0.4), name='sack'))
        else:
            a = float(r.uniform(0.5, 0.8))
            pts = [(x - a, y - a * 0.7), (x + a, y - a * 0.7), (x + a, y + a * 0.7), (x - a, y + a * 0.7)]
            fs = prism(pts, 0.0, a * 1.2, WOOD * float(r.uniform(0.9, 1.2)), inkw=0.4)
            items.append(Obj(fs, closed=True, sort=True, anchor=(x, y, 0.5), name='crate'))
    return items


# ---------- iskele ----------
def scaffold(cam, key='ub', g=1.0):
    """Taçkapı önünde ahşap iskele (onarım)."""
    if g <= 0.01:
        return []
    m = MADRASAS[key]
    lf = m['lf']
    Hs = m['Hp'] * g
    fs = []
    col = np.array([0.56, 0.42, 0.28])
    up = np.array([0, 0, 1.0])
    for s in np.linspace(-11.0, 11.0, 7):
        for d in (-2.6, -4.4):
            x, y = lf.xy(float(s), d)
            fs.append(cylinder(cam, (x, y, 0), 0.09, 0.0, Hs, col, inkw=0.3))
    for z in np.arange(2.5, Hs, 3.0):
        for d in (-2.6, -4.4):
            A, B = lf.p(-11.0, d, z), lf.p(11.0, d, z)
            e = np.array([0, 0, 0.09])
            fs.append(Face([A, B, tuple(np.array(B) + e), tuple(np.array(A) + e)], col * 0.9, two=True, inkw=0.3))
        A, B, Cc, Dd = lf.p(-11.0, -2.6, z), lf.p(11.0, -2.6, z), lf.p(11.0, -4.4, z), lf.p(-11.0, -4.4, z)
        fs.append(Face([A, B, Cc, Dd], col * 1.08, two=True, inkw=0.3))
    return [Obj(fs, closed=False, sort=True, anchor=lf.p(0.0, -3.5, Hs / 2), name='scaffold')]


# ---------- ders düzeni (avlunun arka eyvanında) ----------
def lesson_set(cam, key='ub', emit=0.0):
    """Hocanın kürsüsü, önünde yarım halka rahleler, usturlap (kişi çizilmez)."""
    m = MADRASAS[key]
    lf = m['lf']
    Cs, C0, C1 = m['court']
    objs = [rug(lf, -3.2, 3.2, C1 - 0.4, C1 + 4.6)]
    ed = lf.ed
    rot_face = math.atan2(-ed[1], -ed[0])           # avluya bakan yön
    kx, ky = lf.xy(0.0, C1 + 2.2)
    objs.append(EZ.kursu(kx, ky, rot_face - math.pi / 2, emit=emit))
    for k in range(7):
        a = -0.95 + 1.9 * k / 6
        s = 3.0 * math.sin(a)
        d = C1 + 2.2 - 3.0 * math.cos(a)
        x, y = lf.xy(s, d)
        rot = math.atan2(ky - y, kx - x) + math.pi / 2
        objs.append(EZ.rahle(x, y, rot, emit=emit))
    # usturlap: ayak üstünde dikey disk
    ax, ay = lf.xy(2.4, C1 + 2.9)
    objs.append(astrolabe(cam, ax, ay, 1.35, 0.42))
    for o in objs:
        o.layer = 1
    return objs


def rug_fn(Wr, Dr):
    red, blue, cream = np.array([0.62, 0.18, 0.15]), np.array([0.18, 0.24, 0.44]), np.array([0.88, 0.76, 0.52])

    def fn(u, v, P):
        n = len(u)
        c = _col(red, n) * (0.94 + 0.06 * np.sin(u * 9.0) * np.sin(v * 7.0))[:, None]
        b = np.minimum(np.minimum(u, Wr - u), np.minimum(v, Dr - v))
        c = np.where(((b > 0.18) & (b < 0.55))[:, None], _col(blue, n), c)
        c = np.where(((b > 0.26) & (b < 0.32))[:, None] | ((b > 0.42) & (b < 0.47))[:, None], _col(cream, n), c)
        md = (np.abs(u - Wr / 2) / (Wr * 0.24) + np.abs(v - Dr / 2) / (Dr * 0.30)) < 1.0
        c = np.where(md[:, None], _col(blue, n) * 1.05, c)
        md2 = (np.abs(u - Wr / 2) / (Wr * 0.12) + np.abs(v - Dr / 2) / (Dr * 0.15)) < 1.0
        c = np.where(md2[:, None], _col(cream, n), c)
        return c
    return fn


def rug(lf, s0, s1, d0, d1):
    """Eyvan zeminine serili halı (desen geometrik)."""
    pts = [lf.p(s0, d0, 0.05), lf.p(s1, d0, 0.05), lf.p(s1, d1, 0.05), lf.p(s0, d1, 0.05)]
    u = nrm(np.array(pts[1]) - np.array(pts[0]))
    v = nrm(np.array(pts[3]) - np.array(pts[0]))
    f = _face(pts, np.array([0.62, 0.18, 0.15]), np.array([0, 0, 1.0]), mat=(rug_fn(s1 - s0, d1 - d0), np.array(pts[0]), u, v), inkw=0.4)
    return Obj([f], closed=False, anchor=lf.p((s0 + s1) / 2, (d0 + d1) / 2, 0.0), name='rug')


def astro_tex(R):
    def fn(u, v, P):
        n = len(u)
        r = np.hypot(u, v) / R
        th = np.arctan2(v, u)
        c = _col(np.array([0.74, 0.58, 0.30]), n)
        rings = (np.abs(r - 0.92) < 0.04) | (np.abs(r - 0.70) < 0.03) | (np.abs(r - 0.42) < 0.03)
        c = np.where(rings[:, None], np.array([0.40, 0.28, 0.14])[None] * np.ones((n, 1)), c)
        rad = (r > 0.70) & (np.abs(_fr(th / (2 * math.pi) * 24) - 0.5) > 0.42)
        c = np.where(rad[:, None], np.array([0.46, 0.33, 0.17])[None] * np.ones((n, 1)), c)
        ret = (np.abs(r - 0.56 - 0.12 * np.cos(th * 3)) < 0.03) & (r < 0.7)
        c = np.where(ret[:, None], np.array([0.92, 0.80, 0.50])[None] * np.ones((n, 1)), c)
        return c
    return fn


def astrolabe(cam, x, y, z, R):
    vd = np.array([x - cam.pos[0], y - cam.pos[1], 0.0])
    vh = vd / (np.linalg.norm(vd) + 1e-9)
    right = nrm(np.cross(vh, [0, 0, 1.0]))
    up = np.array([0, 0, 1.0])
    c = np.array([x, y, z])
    pts = [tuple(c + right * R * math.cos(2 * math.pi * k / 24) + up * R * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    fs = [Face([(x - 0.05, y, 0.0), (x + 0.05, y, 0.0), (x + 0.05, y, z), (x - 0.05, y, z)], WOOD, two=True, inkw=0.3),
          Face(pts, GOLD, mat=(astro_tex(R), c, right, up), two=True, inkw=0.6)]
    return Obj(fs, closed=False, sort=False, anchor=(x, y, z), name='astro')


# ---------- rasathâne ----------
OBS_C = (980.0, 1240.0)       # şehrin kuzeydoğusunda tepe (temsilî konum)
HILL_R, HILL_H = 120.0, 21.0
OBS_R, OBS_H = 23.0, 30.0
ARC_R = 40.0


def hill_h(x, y):
    r = np.hypot(np.asarray(x) - OBS_C[0], np.asarray(y) - OBS_C[1]) / HILL_R
    return HILL_H * np.clip(1 - r * r, 0, 1) ** 1.4


def hill_fn(seed=11):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 6.0, seed) + 0.4 * vnoise(x, y, 1.6, seed + 2)
        g = vnoise(x, y, 22.0, seed + 6)
        c = np.array([0.74, 0.66, 0.48])[None] * (0.88 + 0.16 * n)[:, None]
        c = c * (1 - 0.35 * g[:, None]) + np.array([0.60, 0.62, 0.40])[None] * (0.35 * g[:, None])
        rock = vnoise(x, y, 5.0, seed + 4) > 0.74
        c = np.where(rock[:, None], np.array([0.70, 0.62, 0.50])[None] * (0.86 + 0.12 * n)[:, None], c)
        return c
    return fn


def hill(cam, cut=False):
    """Tepe ağı (halkalar × dilimler). cut: kesit için doğu yarısı çizilmez (x > OBS_C.x)."""
    fs = []
    nr, na = 7, 28
    fn = hill_fn()
    for i in range(nr):
        r0, r1 = HILL_R * i / nr, HILL_R * (i + 1) / nr
        for j in range(na):
            a0, a1 = 2 * math.pi * j / na, 2 * math.pi * (j + 1) / na
            pts = []
            for (r, a) in ((r0, a0), (r1, a0), (r1, a1), (r0, a1)):
                x, y = OBS_C[0] + r * math.cos(a), OBS_C[1] + r * math.sin(a)
                pts.append((x, y, float(hill_h(x, y))))
            if cut and np.mean([p[0] for p in pts]) > OBS_C[0]:
                continue
            if i == 0:
                pts = [pts[0], pts[1], pts[2]]
            f = Face(pts, np.array([0.70, 0.64, 0.48]), mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)
            if f.n[2] < 0:
                f = Face(pts[::-1], np.array([0.70, 0.64, 0.48]), mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)
            fs.append(f)
    return Obj(fs, closed=False, sort=True, anchor=(OBS_C[0], OBS_C[1], 5.0), name='hill')


def obs_tex(phi, z, nx):
    n = len(z)
    zb = HILL_H
    rel = z - zb
    c = _col(BRICK, n) * (0.94 + 0.06 * np.sin(np.floor(rel / 0.25) * 5.3) ** 2)[:, None]
    s = phi / (2 * math.pi) * 36.0
    lx = (_fr(s) - 0.5) * 3.6
    for (z0, z1) in ((1.0, 9.0), (11.0, 19.0), (21.0, 27.5)):
        ad = arch_sd(lx, rel, 0.0, 0.75, z0 + (z1 - z0) * 0.62, 1.0)
        fr = (np.abs(lx) < 1.25) & (rel > z0) & (rel < z1)
        c = np.where((fr & (ad < -0.12))[:, None], TURQ[None] * 0.95, c)
        c = np.where((fr & (ad >= -0.12) & (ad < 0))[:, None], WHITE[None], c)
        c = np.where(((ad >= 0) & (rel > z0))[:, None], SHADE[None] * 1.5, c)
    for zr in (10.0, 20.0, 28.6):
        c = np.where((np.abs(rel - zr) < 0.5)[:, None], zigzag(s, rel, zr - 0.5, 1.0, 1.0), c)
    return c


def observatory(cam, alpha=1.0):
    zb = HILL_H
    f = rev_face(cam, OBS_C, np.array([zb - 2.0, zb + OBS_H]), np.array([OBS_R, OBS_R]), obs_tex, BRICK, inkw=0.8, alpha=alpha)
    top = disc(OBS_C, zb + OBS_H, OBS_R, BRICK * 0.95, n=36)
    top.alpha = alpha
    return Obj([f, top], closed=False, sort=False, anchor=(OBS_C[0], OBS_C[1], zb + OBS_H / 2), name='obs')


def arc_pts(n=40, a1=72.0):
    """Meridyen yayı (kuzey-güney düzleminde): merkez güney duvarı üstünde, yay kuzeye doğru yükselir."""
    cx, cy = OBS_C
    zc = HILL_H + OBS_H - 1.0
    yc = cy - OBS_R * 0.62
    pts = []
    for k in range(n + 1):
        a = math.radians(a1 * k / n)
        pts.append((cx, yc + ARC_R * math.sin(a), zc - ARC_R * math.cos(a)))
    return pts, (cx, yc, zc)


def arc_obj(cam, w=1.0, g=1.0):
    pts, cc = arc_pts()
    k = max(2, int(len(pts) * g))
    pts = pts[:k]
    fs = []
    marble = np.array([0.94, 0.92, 0.86])
    for sg in (-1, 1):
        x = OBS_C[0] + sg * w
        for i in range(len(pts) - 1):
            (_, y0, z0), (_, y1, z1) = pts[i], pts[i + 1]
            fs.append(Face([(x, y0, z0), (x, y1, z1), (x, y1, z1 - 0.55), (x, y0, z0 - 0.55)], marble, two=True, inkw=0.35))
    for i in range(len(pts) - 1):
        (_, y0, z0), (_, y1, z1) = pts[i], pts[i + 1]
        fs.append(Face([(OBS_C[0] - w, y0, z0), (OBS_C[0] + w, y0, z0), (OBS_C[0] + w, y1, z1), (OBS_C[0] - w, y1, z1)],
                       marble * 0.9, two=True, inkw=0.3))
    return Obj(fs, closed=False, sort=True, anchor=(OBS_C[0], pts[len(pts) // 2][1], pts[len(pts) // 2][2]), name='arc')


def section(cam):
    """Doğu-batı kesit düzlemi (x = OBS_C.x): tepe toprağı, hendek, binanın yarısı."""
    cx, cy = OBS_C
    ys = np.linspace(cy - HILL_R, cy + HILL_R, 40)
    prof = [(cx, float(y), float(hill_h(cx, y))) for y in ys]
    soil = [(cx, cy + HILL_R, -14.0), (cx, cy - HILL_R, -14.0)] + prof
    soil_col = np.array([0.72, 0.58, 0.42])

    def sfn(u, v, P):
        n = len(u)
        z = P[:, 2]
        y = P[:, 1]
        c = soil_col[None] * (0.86 + 0.10 * vnoise(y, z, 2.5, 3) + 0.08 * vnoise(y, z, 0.7, 5))[:, None]
        pb = vnoise(y, z, 0.45, 9) > 0.80                                   # çakıl
        c = np.where(pb[:, None], c * 0.82, c)
        deep = np.clip(-z / 14.0, 0, 1)
        return c * (1 - 0.18 * deep[:, None])
    ex = np.array([1.0, 0, 0])
    fs = [_face(soil, soil_col, ex, mat=(sfn, np.zeros(3), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])), two=True, inkw=0.7)]
    # hendek (yayın yeraltı kısmı)
    pts, cc = arc_pts()
    trench = []
    for (x, y, z) in pts:
        if z < float(hill_h(cx, y)):
            trench.append((y, z))
    if len(trench) > 2:
        poly = [(cx - 0.02, y, z - 1.2) for (y, z) in trench] + [(cx - 0.02, y, float(hill_h(cx, y))) for (y, z) in trench[::-1]]
        fs.append(_face(poly, np.array([0.46, 0.36, 0.28]), ex, two=True, inkw=0.5))
    # bina kesiti: iki duvar ve katlar
    zb = HILL_H
    wall = np.array([0.82, 0.66, 0.48])
    for y0 in (cy - OBS_R, cy + OBS_R - 2.2):
        fs.append(_face([(cx - 0.03, y0, zb), (cx - 0.03, y0 + 2.2, zb), (cx - 0.03, y0 + 2.2, zb + OBS_H), (cx - 0.03, y0, zb + OBS_H)],
                        wall, ex, two=True, inkw=0.7))
    for zf in (zb + 10.0, zb + 20.0):
        for (y0, y1) in ((cy - OBS_R + 2.2, cy - 4.0), (cy + 9.0, cy + OBS_R - 2.2)):
            fs.append(_face([(cx - 0.03, y0, zf), (cx - 0.03, y1, zf), (cx - 0.03, y1, zf + 0.8), (cx - 0.03, y0, zf + 0.8)],
                            wall * 0.92, ex, two=True, inkw=0.5))
    return Obj(fs, closed=False, sort=False, anchor=(cx, cy, 0.0), name='section')


def half_cyl(cam, alpha=1.0):
    """Kesitte binanın arka (batı) yarısı: içi görünen yarım silindir."""
    cx, cy = OBS_C
    zb = HILL_H
    fs = []
    n = 18
    for k in range(n):
        a0 = math.pi / 2 + math.pi * k / n
        a1 = math.pi / 2 + math.pi * (k + 1) / n
        p0 = (cx + OBS_R * math.cos(a0), cy + OBS_R * math.sin(a0))
        p1 = (cx + OBS_R * math.cos(a1), cy + OBS_R * math.sin(a1))
        col = np.array([0.88, 0.80, 0.66])
        am = (a0 + a1) / 2
        inward = np.array([-math.cos(am), -math.sin(am), 0.0])
        for (za, zb_) in ((zb, zb + 10.0), (zb + 10.8, zb + 20.0), (zb + 20.8, zb + OBS_H)):
            fs.append(_face([(p0[0], p0[1], za), (p1[0], p1[1], za), (p1[0], p1[1], zb_), (p0[0], p0[1], zb_)], col, inward, two=True,
                            inkw=0.3, alpha=alpha))
        for zf in (zb + 10.0, zb + 20.0):
            fs.append(_face([(p0[0], p0[1], zf), (p1[0], p1[1], zf), (p1[0], p1[1], zf + 0.8), (p0[0], p0[1], zf + 0.8)], col * 0.8,
                            inward, two=True, inkw=0.3, alpha=alpha))
    return Obj(fs, closed=False, sort=True, anchor=(cx - OBS_R * 0.6, cy, zb + OBS_H / 2), name='halfcyl')
