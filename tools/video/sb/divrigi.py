# Divriği Ulu Camii ve Dârüşşifâsı (626/1229), temsilî model.
# Bilgi: TDV İslâm Ansiklopedisi "Ulucami" (Divriği Ulucamii bölümü) ve "Mengücüklüler" (Mimari bölümü):
# - Cami dikine dikdörtgen; harim mihraba dik beş nefli, ortadaki daha geniş; nefler dörder ayağa oturan kemerlerle beş bölüme
#   ayrılır, üst örtü yirmi beş ayrı tonoz ve kubbeli birim. Ortadaki birim aydınlık fenerli. Mihrap önünde on iki dilimli kubbe,
#   dıştan kırık piramidal külâh. Batı cephesinde dört pencere. Mihrabın sağında abanoz minber (on iki kollu yıldızlar).
# - Caminin kıble yönünde (güneyinde) bitişik dârüşşifâ: örtülü avlu, sekizgen kesitli dört sütun, ortada sekizgen havuz ve
#   üstünde küçük aydınlık feneri; eyvanlar; ana eyvanın kuzeyinde kubbeli türbe (dıştan piramidal külâh, camiye pencereyle açılır).
# - Dört taçkapı: kuzey (barok tasarımı hatırlatan kabarık süsleme), batı ("tekstil kapı"; sağında doğan ve çift başlı kartal),
#   doğu (Selçuklu üslûbu, mukarnaslı yaşmak, üst kotta), dârüşşifâ (batıda, dışa taşkın, iç içe silmeli sivri kemer, "gotik";
#   üstünde süslü sütunçeli, ikiz görünümlü pencere).
# - Minare kuzeybatı köşesinde geniş silindirik payanda üzerinde; kare kaide, sekizgen pabuç, silindirik gövde, tek şerefe, taş külâh.
# Ölçüler maddede yok: hepsi temsilî. Süslemeler soyut (yazı ve yazı taklidi yok). Kişi çizilmez.
# Eksen: x doğu, y kuzey, z yukarı. Kıble güneyde (-y).
import math
import os

import numpy as np
from PIL import Image

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, vnoise, dome
from .kurtuba import _face

# ---------- ölçüler (temsilî) ----------
X0, X1 = -13.0, 13.0                 # dış yüzler (doğu-batı)
YM0, YM1 = 0.0, 32.0                 # caminin güney (ortak duvar) ve kuzey dış yüzü
YD0 = -24.0                          # dârüşşifânın güney dış yüzü
TW = 1.0                             # duvar kalınlığı
Z_M, Z_D, Z_PAR = 11.0, 10.2, 0.7    # cami ve dârüşşifâ damı, korkuluk
NAVES = [-12.0, -7.5, -3.0, 3.0, 7.5, 12.0]    # nef sınırları (iç); orta nef 6 m
BAYS = [1.0, 7.0, 13.0, 19.0, 25.0, 31.0]      # kıbleden kuzeye beş bölüm
PIER_X, PIER_Y = NAVES[1:-1], BAYS[1:-1]
PIER = 0.72                          # ayak yarı genişliği
Z_SPR, Z_V = 4.8, 9.0                # kemer üzengisi, tonoz düzlemi
DOME_C = (0.0, 4.0)                  # mihrap önü kubbesi
LANT_C = (0.0, 16.0)                 # ortadaki birim: aydınlık feneri
TURBE = (6.6, 12.0, -6.8, -1.0)      # türbe (x0, x1, y0, y1)
TURBE_C = (9.3, -3.9)
COURT = (-6.2, 6.2, -18.8, -6.2)     # dârüşşifâ örtülü avlusu
POOL_C = (0.0, -12.5)
D_COLS = [(-2.5, -15.0), (2.5, -15.0), (2.5, -10.0), (-2.5, -10.0)]
MIN_C, MIN_R = (-12.7, 32.7), 2.5    # minare payandası (kuzeybatı köşe)
STONE = np.array([0.80, 0.70, 0.56])
STONE_D = np.array([0.70, 0.60, 0.48])
ROOFC = np.array([0.70, 0.62, 0.50])
RED_ST = np.array([0.62, 0.36, 0.28])
GRAY_ST = np.array([0.52, 0.50, 0.48])
WOOD = np.array([0.36, 0.24, 0.15])
EBONY = np.array([0.17, 0.12, 0.10])
CARPET = np.array([0.56, 0.20, 0.17])
WATER = np.array([0.30, 0.44, 0.46])
HOUSE = np.array([0.86, 0.80, 0.70])
TILE = np.array([0.60, 0.34, 0.24])
POPLAR = np.array([0.40, 0.50, 0.28])
FRUIT = np.array([0.38, 0.48, 0.26])
CACHE = os.environ.get('SB_CACHE') or os.path.join(os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work')), 'sb_cache')


def _rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _ngon(cx, cy, R, n, rot=0.0):
    return [(cx + R * math.cos(rot + 2 * math.pi * k / n), cy + R * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def _cl(x):
    return float(min(1.0, max(0.0, x)))


# ---------- kabartma dokusu: önceden hesaplanan albedo + yerel normal ----------
class Relief:
    """w × h metrelik yüzey; make(S, T) → (yükseklik m, albedo). Satır 0 üst kenar (t = h)."""
    def __init__(self, key, w, h, res, make):
        self.w, self.h, self.res = float(w), float(h), float(res)
        pa = os.path.join(CACHE, f'div_{key}_alb.png')
        pn = os.path.join(CACHE, f'div_{key}_nrm.png')
        if os.path.exists(pa) and os.path.exists(pn):
            self.alb = np.asarray(Image.open(pa).convert('RGB'), np.float32) / 255.0
            self.nrm = np.asarray(Image.open(pn).convert('RGB'), np.float32) / 127.5 - 1.0
        else:
            nx, ny = int(round(w * res)), int(round(h * res))
            s = (np.arange(nx) + 0.5) / res
            t = h - (np.arange(ny) + 0.5) / res
            S, T = np.meshgrid(s, t)
            hgt, alb = make(S, T)
            gy, gx = np.gradient(hgt, 1.0 / res)
            # satırlar t azalarak ilerler: dh/dt = -gy
            n = np.stack([-gx, gy, np.ones_like(hgt)], -1)
            n /= np.linalg.norm(n, axis=-1, keepdims=True)
            self.alb = np.clip(alb, 0, 1).astype(np.float32)
            self.nrm = n.astype(np.float32)
            os.makedirs(CACHE, exist_ok=True)
            for path, arr in ((pa, self.alb), (pn, self.nrm * 0.5 + 0.5)):
                tmp = path + f'.{os.getpid()}.tmp.png'
                Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(tmp)
                os.replace(tmp, path)
        self.ny, self.nx = self.alb.shape[:2]

    def fn(self, u_dir, v_dir, n_dir, s0=0.0, t0=0.0, tint=None, emit_fn=None):
        u_dir = np.asarray(u_dir, np.float64); v_dir = np.asarray(v_dir, np.float64); n_dir = np.asarray(n_dir, np.float64)
        tint = None if tint is None else np.asarray(tint, np.float32)

        def f(u, v, P):
            iu = np.clip(((u + s0) * self.res).astype(np.int32), 0, self.nx - 1)
            iv = np.clip(((self.h - (v + t0)) * self.res).astype(np.int32), 0, self.ny - 1)
            a = self.alb[iv, iu].astype(np.float64)
            nl = self.nrm[iv, iu].astype(np.float64)
            if tint is not None:
                a = a * tint[None]
            nw = nl[:, 0:1] * u_dir[None] + nl[:, 1:2] * v_dir[None] + nl[:, 2:3] * n_dir[None]
            nw /= np.linalg.norm(nw, axis=1, keepdims=True) + 1e-9
            em = emit_fn(u + s0, v + t0) if emit_fn is not None else None
            return a, em, nw
        return f


# ---------- motif yükseklik işlevleri (S, T metre ızgarası) ----------
def _bump(d, r):
    return np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))


def _ridge(d, w):
    return np.clip(1 - np.abs(d) / w, 0, 1) ** 0.55


def arch_d(s, t, cx, a, zs, e):
    """İki merkezli sivri kemer: açıklığın içinde artı işaretli yaklaşık uzaklık (a yarı açıklık, e merkez kayması)."""
    u = s - cx
    r = a + e
    up = np.minimum(r - np.hypot(u - e, t - zs), r - np.hypot(u + e, t - zs))
    return np.where(t < zs, a - np.abs(u), up)


def arch_apex(a, zs, e):
    r = a + e
    return zs + math.sqrt(r * r - e * e)


def star_d(s, t, cs, ct, R, n=8, k=0.55, rot=0.0):
    """n kollu yıldız sınırına uzaklık (içeride +)."""
    x, y = s - cs, t - ct
    r = np.hypot(x, y)
    th = np.arctan2(y, x) - rot
    f = (th / (2 * math.pi / n)) % 1.0
    tri = np.abs(f - 0.5) * 2          # 1 kolun ucunda, 0 iki kol arasında
    rb = R * (k + (1 - k) * tri)
    return rb - r


def interlace(s, t, cell, w=0.05, n=8, k=0.55):
    """Geçmeli geometrik bordür: yıldız çizgileri ve onları bağlayan köşegenler (kabarık şeritler)."""
    cs = (np.floor(s / cell) + 0.5) * cell
    ct = (np.floor(t / cell) + 0.5) * cell
    d = star_d(s, t, cs, ct, cell * 0.42, n, k, rot=math.pi / n)
    h = _ridge(d, w)
    x, y = (s % cell) / cell - 0.5, (t % cell) / cell - 0.5
    diag = np.minimum(np.abs(x - y), np.abs(x + y)) * cell
    corner = (np.abs(x) > 0.3) & (np.abs(y) > 0.3)
    h = np.maximum(h, np.where(corner, _ridge(diag, w * 0.9), 0))
    return h


def scroll_band(s, t, c, width, lam, amp_leaf=1.0, phase=0.0, seed=0):
    """Rûmî kıvrık dal: dikey eksen boyunca dalgalı sap ve her yarım dalgada kıvrılan yaprak (kabarık)."""
    A = width * 0.28
    ph = 2 * math.pi * t / lam + phase
    us = c + A * np.sin(ph)
    stem = _ridge(s - us, width * 0.07)
    k = np.floor((t / lam) * 2 + phase / math.pi)
    side = np.where(k % 2 == 0, 1.0, -1.0)
    tc = (k + 0.5) * lam / 2 - phase / math.pi * lam / 2
    lc = c - side * A * 0.9
    dx, dy = s - lc, t - tc
    rr = np.hypot(dx / (width * 0.30), dy / (lam * 0.22))
    ang = np.arctan2(dy, dx * side)
    lobes = 0.82 + 0.18 * np.cos(3 * ang)
    leaf = _bump(rr, lobes) * amp_leaf
    vein = np.exp(-((rr - 0.55) ** 2) / 0.004)
    leaf = leaf * (1 - 0.35 * vein)
    curl = _ridge(np.hypot(dx, dy) - width * 0.12, width * 0.04) * (rr < 1.2)
    return np.maximum(np.maximum(stem, leaf * 0.9), curl * 0.7)


def rosette(s, t, cs, ct, R, n=12, H=1.0):
    """İri kabarık madalyon: dilimli kabuk, ortada topuz."""
    x, y = s - cs, t - ct
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    pet = 0.86 + 0.14 * np.abs(np.cos(n * th / 2))
    body = _bump(r, R * pet) * H
    groove = np.exp(-((np.abs(((th / (2 * math.pi / n)) % 1.0) - 0.5) * 2 - 1.0) ** 2) / 0.01) * (r < R * 0.92) * (r > R * 0.32)
    body = body - groove * 0.18 * H
    knob = _bump(r, R * 0.3) * H * 0.55
    ring = _ridge(r - R * 0.62, R * 0.05) * H * 0.18
    return body + knob + ring


def palmette(s, t, cs, ct, R, up=1.0, n=7, H=1.0):
    """Yelpaze biçimli palmet: yukarı (up=1) ya da aşağı açılır, dilimleri oluklu."""
    x, y = s - cs, (t - ct) * up
    r = np.hypot(x, y)
    th = np.arctan2(x, y)              # dikeyden sapma
    fan = np.abs(th) < 1.25
    lob = 0.80 + 0.20 * np.abs(np.cos(n * th / 2))
    body = _bump(r, R * lob) * fan * H
    groove = np.exp(-(np.abs(((th * n / math.pi) % 1.0) - 0.5) * 2 - 1.0) ** 2 / 0.02) * fan * (r > R * 0.25)
    base = _bump(np.hypot(x, y + R * 0.05), R * 0.22) * H * 0.8
    return np.maximum(body - groove * 0.25 * H, base)


def shell(s, t, cx, a, zs, e, n=13, H=0.25):
    """Kemer içinde ışınsal oluklu yarım kubbe (istiridye) kabartması."""
    u = s - cx
    th = np.arctan2(u, t - zs)
    r = np.hypot(u, t - zs)
    fl = np.cos(th * n) * 0.5 + 0.5
    return H * fl * np.clip(r / (a * 1.2), 0, 1)


def muqarnas(s, t, cx, a, zs, ztop, rows=5, H=0.35):
    """Mukarnas yaşmak: sıra sıra küçük sivri hücreler (içe çukur)."""
    u = s - cx
    v = t - zs
    span = max(ztop - zs, 0.1)
    rh = span / rows
    row = np.clip(np.floor(v / rh), 0, rows - 1)
    ncell = 2 + (rows - row) * 1.0
    cw = 2 * a / ncell
    off = np.where(row % 2 == 0, 0.0, cw / 2)
    uc = ((u + a + off) % cw) - cw / 2
    vc = v - row * rh
    d = arch_d(uc, vc, 0.0, cw * 0.42, rh * 0.45, cw * 0.12)
    cell = np.clip(d / (cw * 0.42), 0, 1)
    return -H * cell ** 0.5 + H * 0.15 * ((vc % rh) < rh * 0.08)


def textile(s, t, cell=0.42, H=0.035):
    """Dokuma gibi: eşkenar dörtgen ağ, içinde dört yapraklı küçük çiçek (alçak kabartma)."""
    x = (s % cell) / cell - 0.5
    y = (t % cell) / cell - 0.5
    lat = _ridge(np.minimum(np.abs(np.abs(x) + np.abs(y) - 0.5), 0.5), 0.06)
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    fl = _bump(r, 0.22 * (0.6 + 0.4 * np.abs(np.cos(2 * th))))
    dot = _bump(np.hypot(np.abs(x) - 0.5, np.abs(y) - 0.5), 0.07)
    return H * np.maximum(np.maximum(lat * 0.8, fl), dot)


def bird_double(s, t, cs, ct, R, H=0.09):
    """Çift başlı kartal (temsilî kabartma silueti): açık kanatlar, iki yana bakan iki baş, yelpaze kuyruk."""
    x, y = (s - cs) / R, (t - ct) / R
    body = _bump(np.hypot(x / 0.30, (y + 0.05) / 0.55), 1.0)
    wing_shape = (np.abs(x) > 0.15) & (np.abs(x) < 1.0) & (y > -0.15 - 0.25 * (np.abs(x) - 0.15)) & (y < 0.45 - 0.35 * np.abs(x))
    feathers = 0.75 + 0.25 * (np.cos(np.abs(x) * 26) > 0)
    wings = wing_shape * feathers * np.clip((1.0 - np.abs(x)) * 4, 0, 1)
    necks = _bump(np.hypot((np.abs(x) - 0.16) / 0.07, (y - 0.48) / 0.16), 1.0)
    heads = _bump(np.hypot((np.abs(x) - 0.25) / 0.11, (y - 0.66) / 0.09), 1.0)
    tail = ((y < -0.5) & (y > -0.95) & (np.abs(x) < 0.12 + 0.3 * (-0.5 - y))) * (0.8 + 0.2 * (np.cos(x * 30) > 0))
    legs = _ridge(np.abs(x) - 0.12 - 0.15 * (-0.35 - y), 0.03) * ((y < -0.3) & (y > -0.6))
    return H * np.clip(np.maximum.reduce([body, wings * 0.85, necks, heads, tail * 0.8, legs * 0.7]), 0, 1)


def bird_falcon(s, t, cs, ct, R, H=0.09):
    """Doğan (temsilî kabartma silueti): yandan, tünekte dik duruş; kanat kapalı, kanca gaga, dar kuyruk."""
    x, y = (s - cs) / R, (t - ct) / R
    head = _bump(np.hypot((x - 0.16) / 0.19, (y - 0.56) / 0.18), 1.0)
    beak = ((x > 0.30) & (x < 0.47) & (y < 0.63 - (x - 0.30) * 1.1) & (y > 0.50 - (x - 0.30) * 0.6)).astype(float)
    body = _bump(np.hypot((x - 0.02) / 0.30, (y - 0.02) / 0.50), 1.0)
    chest = _bump(np.hypot((x - 0.11) / 0.22, (y - 0.16) / 0.28), 1.0)
    # kapalı kanat: sırta yaslı, ucu aşağı ve geriye
    c, sn = math.cos(0.22), math.sin(0.22)
    wx, wy = (x + 0.10) * c - (y + 0.02) * sn, (x + 0.10) * sn + (y + 0.02) * c
    wing = _bump(np.hypot(wx / 0.21, wy / 0.54), 1.0)
    prim = (wy < -0.05) & (np.cos(wx * 60) > 0.55) & (wing > 0.15)
    cov = (wy >= -0.05) & (np.cos(np.hypot(wx, wy - 0.3) * 40) > 0.6) & (wing > 0.25)
    ta = x + 0.12 + (y + 0.40) * 0.12
    tail = ((y < -0.40) & (y > -0.95) & (np.abs(ta) < 0.09 + (-0.40 - y) * 0.06)).astype(float)
    tail_l = tail * (np.cos(ta * 70) > 0.7)
    legs = _ridge(x - 0.07, 0.035) * ((y < -0.36) & (y > -0.60))
    perch = _ridge(y + 0.64, 0.04) * (np.abs(x - 0.02) < 0.40)
    claws = np.maximum.reduce([_bump(np.hypot((x - 0.07 - dx) / 0.035, (y + 0.60) / 0.03), 1.0) for dx in (-0.06, 0.0, 0.06)])
    h = np.maximum.reduce([body, chest, head, beak * 0.85, wing + 0.12 * (wing > 0.05) - 0.06 * prim - 0.04 * cov,
                           tail * 0.85 - 0.08 * tail_l, legs * 0.6, perch * 0.55, claws * 0.6])
    eye = _bump(np.hypot((x - 0.21) / 0.035, (y - 0.60) / 0.035), 1.0)
    mal = _ridge(x - 0.19 + (y - 0.56) * 0.12, 0.02) * ((y < 0.56) & (y > 0.42))
    h = h - 0.25 * eye * (head > 0.3) - 0.12 * mal * (head > 0.2)
    return H * np.clip(h, 0, 1.2)


def _stone_alb(S, T, base, course=0.45, joint=True, seed=1):
    n = vnoise(S, T, 0.9, seed) * 0.6 + vnoise(S, T, 0.23, seed + 3) * 0.4
    c = base[None, None] * (0.90 + 0.12 * n)[..., None]
    if joint:
        row = np.floor(T / course)
        j = ((T % course) < 0.025) | (((S + 0.37 * (row % 3)) % 0.9) < 0.022)
        c = np.where(j[..., None], c * 0.86, c)
    return c


def _shade(alb, hgt, hmax, ao=0.34):
    k = np.clip(hgt / max(hmax, 1e-6), -1, 1)
    return alb * (1 - ao + ao * (0.5 + 0.5 * k))[..., None]


# ---------- taçkapılar ----------
class PortalSpec:
    def __init__(self, key, c, n, w, h, proj, nw, ns, nd, e, z0=0.0, door=(2.0, 3.6), door_rect=False):
        self.key, self.c, self.n = key, np.asarray(c, float), np.asarray(n, float)
        self.u = np.array([-self.n[1], self.n[0]])
        self.w, self.h, self.proj = w, h, proj
        self.nw, self.ns, self.nd, self.e = nw, ns, nd, e
        self.z0 = z0
        self.door, self.door_rect = door, door_rect
        self.apex = arch_apex(nw / 2, ns, e)

    def P(self, s, t, d):
        """Yerel (s sağa, t yukarı, d dışa) → dünya."""
        o = self.c - self.u * self.w / 2
        xy = o + self.u * s + self.n * d
        return (float(xy[0]), float(xy[1]), float(self.z0 + t))


PORTALS = {
    'north': PortalSpec('north', (0.0, YM1), (0.0, 1.0), 11.0, 14.6, 1.7, 4.2, 8.2, 1.5, 0.7, door=(2.3, 4.3)),
    'west': PortalSpec('west', (X0, 21.0), (-1.0, 0.0), 7.6, 11.6, 0.9, 3.0, 6.4, 0.9, 0.45, door=(1.8, 3.5)),
    'east': PortalSpec('east', (X1, 4.8), (1.0, 0.0), 6.8, 10.4, 0.8, 3.4, 6.2, 1.0, 0.45, z0=1.8, door=(1.6, 3.0), door_rect=True),
    'hosp': PortalSpec('hosp', (X0, -12.0), (-1.0, 0.0), 9.0, 13.2, 2.2, 4.0, 6.6, 1.6, 0.9, door=(2.0, 3.6)),
}


def _door_tex(S, T, cx, dw, dh, base, rect=False):
    """Kapı kanatları: ahşap, çivi sıraları."""
    u = S - cx
    inside = (np.abs(u) < dw / 2) & (T < dh)
    if not rect:
        inside = inside | ((np.abs(u) < dw / 2) & (arch_d(S, T, cx, dw / 2, dh - dw * 0.4, dw * 0.12) > 0))
    wood = WOOD[None, None] * (0.88 + 0.10 * (np.abs(u) % 0.32 < 0.16))[..., None]
    stud = ((np.abs(u) % 0.32) < 0.05) & ((T % 0.4) < 0.05)
    wood = np.where(stud[..., None], wood * 1.7, wood)
    mid = np.abs(u) < 0.025
    wood = np.where(mid[..., None], wood * 0.4, wood)
    return np.where(inside[..., None], wood, base), inside


def _north_front(sp):
    w, h = sp.w, sp.h
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE, seed=11)
        hgt = np.zeros_like(S)
        # dış bordür: geçmeli yıldızlar
        b1 = 0.6
        outer = (S < b1) | (S > w - b1) | (T > h - b1)
        hgt = np.where(outer, 0.07 * interlace(S, T, b1, 0.045), hgt)
        # iç bordür: kıvrık dal, yüksek kabartma
        b2 = b1 + 0.55
        inner_l = (S >= b1) & (S < b2) & (T < h - b1)
        inner_r = (S <= w - b1) & (S > w - b2) & (T < h - b1)
        inner_t = (T <= h - b1) & (T > h - b2) & (S >= b1) & (S <= w - b1)
        sc_l = scroll_band(S, T, (b1 + b2) / 2, b2 - b1, 1.2)
        sc_r = scroll_band(S, T, w - (b1 + b2) / 2, b2 - b1, 1.2, phase=math.pi)
        sc_t = scroll_band(T, S, h - (b1 + b2) / 2, b2 - b1, 1.2)
        hgt = np.where(inner_l, 0.22 * sc_l, hgt)
        hgt = np.where(inner_r, 0.22 * sc_r, hgt)
        hgt = np.where(inner_t, 0.22 * sc_t, hgt)
        # kemer çevresinde kalın silme (torus)
        d = arch_d(S, T, cx, a, zs, e)
        tor = (d < 0) & (d > -0.6)
        hgt = np.where(tor, 0.30 * np.cos(np.clip(-d - 0.3, -0.3, 0.3) / 0.3 * math.pi / 2) + 0.02 * np.cos(-d * 60), hgt)
        # yan ayaklar: iri, kabarık madalyonlar ve palmetler; zemin sık geçmeli
        field = (~outer) & ~(inner_l | inner_r | inner_t) & (d <= -0.6)
        fw = cx - a - 0.6 - b2
        mid_l, mid_r = b2 + fw / 2, w - b2 - fw / 2
        R = min(1.1, fw * 0.5)
        orn = 0.035 * interlace(S, T, 0.36, 0.04, n=8)
        for (ms, sgn) in ((mid_l, 1), (mid_r, -1)):
            orn = np.maximum(orn, 0.16 * _ridge(S - ms, 0.07) * (T > 1.0) * (T < h - b2 - 0.2))
            orn = np.maximum(orn, 0.62 * rosette(S, T, ms, zs + 0.5, R, n=14))
            orn = np.maximum(orn, 0.46 * palmette(S, T, ms, zs - 2.3, R * 1.05, up=1.0))
            orn = np.maximum(orn, 0.46 * palmette(S, T, ms, zs + 3.1, R * 1.05, up=-1.0))
            orn = np.maximum(orn, 0.42 * rosette(S, T, ms, zs - 4.7, R * 0.72, n=10))
            orn = np.maximum(orn, 0.30 * rosette(S, T, ms, 1.5, R * 0.55, n=8))
        # kemer üstü köşelikler: büyük palmetler ve topuz
        sp_l = palmette(S, T, cx - a * 0.95, sp.apex + 0.45, 1.05, up=1.0, n=9)
        sp_r = palmette(S, T, cx + a * 0.95, sp.apex + 0.45, 1.05, up=1.0, n=9)
        top = rosette(S, T, cx, sp.apex + 1.6, 0.75, n=12)
        orn = np.maximum(orn, 0.46 * np.maximum(np.maximum(sp_l, sp_r), top))
        hgt = np.where(field, orn + 0.012 * vnoise(S, T, 0.08, 5), hgt)
        alb = _shade(alb, hgt, 0.5, ao=0.5)
        return hgt, alb
    return make


def _north_niche(sp):
    w, h = sp.nw, sp.apex
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 0.97, seed=12)
        hgt = np.zeros_like(S)
        up = T > zs - 2.2
        dense = 0.13 * scroll_band(S, T, cx - a * 0.5, a * 0.9, 0.9) + 0.13 * scroll_band(S, T, cx + a * 0.5, a * 0.9, 0.9, phase=math.pi)
        dense = np.maximum(dense, 0.18 * rosette(S, T, cx, zs - 0.9, 0.55, n=12))
        hgt = np.where(up, dense, hgt)
        hgt = np.where(T > zs, shell(S, T, cx, a, zs, e) + 0.04 * interlace(S, T, 0.5, 0.05), hgt)
        band = (T > zs - 2.45) & (T < zs - 2.2)
        hgt = np.where(band, 0.05, hgt)
        alb = _shade(alb, hgt, 0.25, ao=0.40)
        alb, door = _door_tex(S, T, cx, sp.door[0], sp.door[1], alb)
        hgt = np.where(door, -0.05, hgt)
        return hgt, alb
    return make


def _west_front(sp):
    w, h = sp.w, sp.h
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 1.02, seed=21)
        hgt = textile(S, T, 0.40)
        b1 = 0.55
        outer = (S < b1) | (S > w - b1) | (T > h - b1)
        hgt = np.where(outer, 0.03 * interlace(S, T, b1, 0.05, n=6, k=0.5), hgt)
        d = arch_d(S, T, cx, a, zs, e)
        frame = (d < 0) & (d > -0.32)
        hgt = np.where(frame, 0.06 + 0.015 * np.cos(-d * 40), hgt)
        # sağ ayakta doğan ve çift başlı kartal (kapının sağı: dışarıdan bakana göre sağ)
        ms = (cx + a + 0.32 + w - b1) / 2
        R = min(0.95, (w - b1 - (cx + a + 0.32)) * 0.47)
        for (ct, fn) in ((zs + 2.1, bird_falcon), (zs - 0.7, bird_double)):
            ring = (np.hypot(S - ms, T - ct) < R * 1.12)
            hgt = np.where(ring, 0.012, hgt)
            hgt = np.maximum(hgt, np.where(ring, fn(S, T, ms, ct, R * 0.92, H=0.13), 0))
            hgt = np.where(np.abs(np.hypot(S - ms, T - ct) - R * 1.12) < 0.04, 0.05, hgt)
        alb = _shade(alb, hgt, 0.1, ao=0.36)
        return hgt, alb
    return make


def _west_niche(sp):
    w, h = sp.nw, sp.apex
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE, seed=22)
        hgt = textile(S + 0.2, T, 0.34)
        hgt = np.where(T > zs, 0.03 * interlace(S, T, 0.45, 0.05), hgt)
        alb = _shade(alb, hgt, 0.05, ao=0.3)
        alb, door = _door_tex(S, T, cx, sp.door[0], sp.door[1], alb)
        return np.where(door, -0.04, hgt), alb
    return make


def _east_front(sp):
    w, h = sp.w, sp.h
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 0.99, seed=31)
        hgt = np.zeros_like(S)
        for (b0, b1_, cell, nn) in ((0.0, 0.7, 0.7, 8), (0.7, 1.25, 0.55, 6)):
            band = ((S >= b0) & (S < b1_)) | ((S <= w - b0) & (S > w - b1_)) | ((T <= h - b0) & (T > h - b1_))
            inner = (S >= b0) & (S <= w - b0) & (T <= h - b0)
            hgt = np.where(band & inner, 0.07 * interlace(S, T, cell, 0.05, n=nn), hgt)
            hgt = np.where(band & inner & ((np.abs(S - b1_) < 0.04) | (np.abs(S - (w - b1_)) < 0.04) | (np.abs(T - (h - b1_)) < 0.04)), 0.09, hgt)
        # kemerin üstünde dikdörtgen çerçeve (mukarnaslı yaşmak çerçevesi)
        d = arch_d(S, T, cx, a, zs, e)
        fr = (d < 0) & (d > -0.25)
        hgt = np.where(fr, 0.08, hgt)
        alb = _shade(alb, hgt, 0.1, ao=0.36)
        return hgt, alb
    return make


def _east_niche(sp):
    w, h = sp.nw, sp.apex
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 0.98, seed=32)
        hgt = np.zeros_like(S)
        hood = T > zs - 1.8
        hgt = np.where(hood, muqarnas(S, T, cx, a, zs - 1.8, h, rows=5, H=0.32), hgt)
        # kapı üstü: kabartma geometrik kompozisyon ve yazısız tek satırlık kuşak
        geo = (T > sp.door[1] + 0.25) & (T < zs - 2.0)
        hgt = np.where(geo, 0.05 * interlace(S, T, 0.4, 0.05, n=8), hgt)
        band = (T > sp.door[1] + 0.02) & (T < sp.door[1] + 0.22)
        hgt = np.where(band, 0.03, hgt)
        alb = _shade(alb, hgt, 0.3, ao=0.5)
        alb, door = _door_tex(S, T, cx, sp.door[0], sp.door[1], alb, rect=True)
        return np.where(door, -0.04, hgt), alb
    return make


def _hosp_front(sp):
    w, h = sp.w, sp.h
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 1.0, seed=41)
        hgt = np.zeros_like(S)
        d = arch_d(S, T, cx, a, zs, e)
        # iç içe kalın silmeler (sivri kemer, "gotik")
        mold = (d < 0) & (d > -2.1)
        k = np.floor(-d / 0.42)
        fr = (-d % 0.42) / 0.42
        roll = np.sin(fr * math.pi) ** 0.7
        deco = np.where(k % 2 == 1, 0.25 * (np.cos(T * 18 + S * 3) > 0.4), 0.0)
        hgt = np.where(mold, (0.22 - 0.02 * k) * roll + 0.03 * deco, hgt)
        # sövelerde sütunçeler
        for side in (-1, 1):
            sc = cx + side * (a + 0.3)
            col = (np.abs(S - sc) < 0.22) & (T < zs)
            hgt = np.where(col, 0.2 * np.sqrt(np.clip(1 - ((S - sc) / 0.22) ** 2, 0, 1)) + 0.03 * (np.cos(T * 9) > 0.6), hgt)
        # köşelikler ve üst alan: sık bitkisel kabartma
        field = (d <= -2.1) & (T < h - 0.6)
        flora = 0.12 * np.maximum(scroll_band(S, T, cx - a - 2.6, 1.4, 1.0), scroll_band(S, T, cx + a + 2.6, 1.4, 1.0, phase=math.pi))
        flora = np.maximum(flora, 0.10 * scroll_band(T, S, (h - 0.6 + sp.apex + 2.1) / 2, 1.2, 1.1))
        hgt = np.where(field, flora, hgt)
        # üstte ikiz görünümlü pencere: sivri açıklık, ortada süslü sütunçe
        wz, wa = h - 3.9, 0.85
        wd = arch_d(S, T, cx, wa, wz + 1.0, 0.2)
        win = (wd > 0) & (T > wz - 0.4)
        winf = (wd <= 0) & (wd > -0.25) & (T > wz - 0.65)
        hgt = np.where(winf, 0.12, hgt)
        hgt = np.where(win, -0.30, hgt)
        colw = win & (np.abs(S - cx) < 0.12)
        hgt = np.where(colw, 0.05 + 0.04 * (np.cos(T * 22) > 0), hgt)
        top = T > h - 0.6
        hgt = np.where(top, 0.05 * interlace(S, T, 0.6, 0.05), hgt)
        alb = _shade(alb, hgt, 0.25, ao=0.42)
        dark = win & ~colw
        alb = np.where(dark[..., None], np.array([0.10, 0.08, 0.07])[None, None], alb)
        return hgt, alb
    return make


def _hosp_niche(sp):
    w, h = sp.nw, sp.apex
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 0.98, seed=42)
        hgt = np.zeros_like(S)
        tym = T > sp.door[1] + 0.3
        hgt = np.where(tym, 0.10 * scroll_band(S, T, cx, w * 0.9, 0.8) + 0.05 * interlace(S, T, 0.45, 0.05), hgt)
        alb = _shade(alb, hgt, 0.15, ao=0.42)
        alb, door = _door_tex(S, T, cx, sp.door[0], sp.door[1], alb)
        return np.where(door, -0.04, hgt), alb
    return make


_MAKERS = {'north': (_north_front, _north_niche), 'west': (_west_front, _west_niche), 'east': (_east_front, _east_niche),
           'hosp': (_hosp_front, _hosp_niche)}
_RELIEFS = {}


def portal_reliefs(key, res=110):
    if key not in _RELIEFS:
        sp = PORTALS[key]
        mf, mn = _MAKERS[key]
        fv = 'v3' if key == 'west' else 'v2'   # batı: doğan kabartması yenilendi
        _RELIEFS[key] = (Relief(f'{key}_front_{fv}', sp.w, sp.h, res, mf(sp)), Relief(f'{key}_niche_v2', sp.nw, sp.apex, res, mn(sp)))
    return _RELIEFS[key]


def _arch_pts(sp, n=16):
    """Niş açıklığının kemer eğrisi (s, t): sol üzengiden tepe noktasına, oradan sağ üzengiye."""
    a, zs, e = sp.nw / 2, sp.ns, sp.e
    r = a + e
    cx = sp.w / 2
    th_top = math.acos(e / r)
    pts = []
    for th in np.linspace(math.pi, th_top, n // 2 + 1):        # sol yay: merkez (cx+e, zs)
        pts.append((cx + e + r * math.cos(th), zs + r * math.sin(th)))
    for th in np.linspace(math.pi - th_top, 0.0, n // 2 + 1)[1:]:   # sağ yay: merkez (cx-e, zs)
        pts.append((cx - e + r * math.cos(th), zs + r * math.sin(th)))
    return pts


def portal(key, cam=None, emit=0.0, alpha=1.0, open_door=0.0, layer=2):
    """Taçkapı: çıkıntılı blok (ön çerçeve kabartmalı), içe çekik niş (arka yüz, söveler, kemer içi)."""
    sp = PORTALS[key]
    rf, rn = portal_reliefs(key)
    up = np.array([0.0, 0.0, 1.0])
    u3 = np.array([sp.u[0], sp.u[1], 0.0])
    n3 = np.array([sp.n[0], sp.n[1], 0.0])
    fs = []
    d1 = sp.proj
    o_f = np.array(sp.P(0.0, 0.0, d1))
    ffn = rf.fn(u3, up, n3)
    a = sp.nw / 2
    sl, sr = sp.w / 2 - a, sp.w / 2 + a
    arch = _arch_pts(sp)
    P = sp.P
    kw = dict(mat=(ffn, o_f, u3, up), inkw=0.6, alpha=alpha, emit=emit)
    fs.append(_face([P(0, 0, d1), P(sl, 0, d1), P(sl, sp.h, d1), P(0, sp.h, d1)], STONE, (n3[0], n3[1], 0), **kw))
    fs.append(_face([P(sr, 0, d1), P(sp.w, 0, d1), P(sp.w, sp.h, d1), P(sr, sp.h, d1)], STONE, (n3[0], n3[1], 0), **kw))
    top = [P(sl, sp.h, d1)] + [P(s, t, d1) for (s, t) in arch] + [P(sr, sp.h, d1)]
    fs.append(_face(top, STONE, (n3[0], n3[1], 0), **kw))
    # niş arka yüzü
    d0 = sp.proj - sp.nd
    o_n = np.array(P(sl, 0.0, d0))
    nfn = rn.fn(u3, up, n3, s0=0.0)
    back = [P(sl, 0, d0), P(sr, 0, d0)] + [P(s, t, d0) for (s, t) in arch[::-1]]
    back = [P(sl, 0, d0), P(sr, 0, d0), P(sr, sp.ns, d0)] + [P(s, t, d0) for (s, t) in arch[::-1][1:-1]] + [P(sl, sp.ns, d0)]
    fs.append(_face(back, STONE, (n3[0], n3[1], 0), mat=(nfn, o_n, u3, up), inkw=0.5, alpha=alpha, emit=emit))
    # söveler ve kemer içi
    jcol = STONE * 0.86
    fs.append(_face([P(sl, 0, d0), P(sl, 0, d1), P(sl, sp.ns, d1), P(sl, sp.ns, d0)], jcol, (u3[0], u3[1], 0), inkw=0.5, alpha=alpha))
    fs.append(_face([P(sr, 0, d0), P(sr, 0, d1), P(sr, sp.ns, d1), P(sr, sp.ns, d0)], jcol, (-u3[0], -u3[1], 0), inkw=0.5, alpha=alpha))
    cxs = sp.w / 2
    for (p, q) in zip(arch[:-1], arch[1:]):
        mid_s = (p[0] + q[0]) / 2
        inward = np.array([cxs - mid_s, 0.0]) if False else None
        quad = [P(p[0], p[1], d0), P(q[0], q[1], d0), P(q[0], q[1], d1), P(p[0], p[1], d1)]
        cen_t = (p[1] + q[1]) / 2
        nvec = -(u3 * (mid_s - cxs) + up * (cen_t - sp.ns) * 0.6)
        fs.append(_face(quad, jcol * 0.95, nvec, inkw=0.35, ink=False, alpha=alpha))
    # bloğun yanları ve üstü
    scol = STONE * 0.95
    fs.append(_face([P(0, 0, 0), P(0, 0, d1), P(0, sp.h, d1), P(0, sp.h, 0)], scol, (-u3[0], -u3[1], 0), inkw=0.6, alpha=alpha))
    fs.append(_face([P(sp.w, 0, 0), P(sp.w, 0, d1), P(sp.w, sp.h, d1), P(sp.w, sp.h, 0)], scol, (u3[0], u3[1], 0), inkw=0.6, alpha=alpha))
    fs.append(_face([P(0, sp.h, 0), P(sp.w, sp.h, 0), P(sp.w, sp.h, d1), P(0, sp.h, d1)], ROOFC, (0, 0, 1), inkw=0.6, alpha=alpha))
    c3 = np.array(P(sp.w / 2, sp.h / 2, d1 / 2))
    return Obj(fs, closed=True, sort=True, layer=layer, anchor=c3, name=key)


def portal_glow_point(key, t=0.5):
    sp = PORTALS[key]
    return sp.P(sp.w / 2, sp.ns * t, sp.proj + 0.3)


def portal_center(key):
    sp = PORTALS[key]
    return sp.P(sp.w / 2, sp.h * 0.5, sp.proj)


# ---------- duvarlar ----------
def wall_fn(base=STONE, course=0.48, wins=(), seed=3, lit=0.0, two_rows=False):
    """Kesme taş duvar; wins: (u_orta, z_alt, genişlik, yükseklik) sivri kemerli pencereler."""
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.1, seed) * 0.6 + vnoise(u, v, 0.3, seed + 4) * 0.4
        c = base[None] * (0.90 + 0.12 * n)[:, None]
        row = np.floor(v / course)
        j = ((v % course) < 0.03) | (((u + 0.41 * (row % 3)) % 0.95) < 0.025)
        c = np.where(j[:, None], c * 0.86, c)
        em = None
        for (wu, wz, ww, wh) in wins:
            d = arch_d(u, v, wu, ww / 2, wz + wh - ww * 0.55, ww * 0.12)
            hole = (d > 0) & (v > wz)
            fr = (d <= 0) & (d > -0.18) & (v > wz - 0.18)
            c = np.where(fr[:, None], c * 1.08, c)
            glass = np.array([0.16, 0.13, 0.11]) if lit <= 0 else np.array([1.0, 0.78, 0.44])
            c = np.where(hole[:, None], glass[None], c)
            if lit > 0:
                e = np.where(hole, 0.9 * lit, 0.0)
                em = e if em is None else np.maximum(em, e)
        return (c, em) if em is not None else c
    return fn


def _vface(a, b, z0, z1, col, fn, out, inkw=0.6, two=False, alpha=1.0):
    o, u, v = frame_uv(a, b)
    o = np.array([a[0], a[1], z0])
    pts = [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]
    return _face(pts, col, (out[0], out[1], 0), mat=(fn, o, u, v) if fn is not None else None, inkw=inkw, two=two, alpha=alpha)


def _wins_on(a, b, items):
    """Duvar boyunca pencere listesi (dünya konumları) → (u, z, w, h)."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    out = []
    for (x, y, z, w, h) in items:
        u = float((np.array([x, y]) - a) @ t)
        out.append((u, z, w, h))
    return out


def exterior_walls(lit=0.0, g=1.0, alpha=1.0):
    """Cami ve dârüşşifânın dış kabuğu (tek kütle), korkuluk ve damlar."""
    objs = []
    zt_m = Z_M * g
    zt_d = Z_D * g
    zb = -0.6
    # pencereler
    w_west = [(X0, y, 5.2, 1.0, 2.0) for y in (5.0, 11.5, 27.0)] + [(X0, 16.0, 5.6, 1.0, 2.0)]
    w_hosp_w = [(X0, y, z, 0.9, 1.7) for y in (-21.5, -18.6, -5.6, -2.5) for z in (1.4, 6.4)]
    w_hosp_s = [(x, YD0, z, 0.9, 1.7) for x in (-9.0, -4.5, 4.5, 9.0) for z in (1.4, 6.4)]
    w_east = [(X1, y, 5.6, 0.9, 1.8) for y in (14.0, 22.0, 28.0)] + [(X1, y, 4.6, 0.9, 1.7) for y in (-17.0, -9.0)]
    w_north = [(x, YM1, 6.4, 0.9, 1.8) for x in (-9.0, 9.0)]
    segs = [((X1, YD0), (X1, YM0), (1, 0), zt_d, w_east[3:]), ((X1, YM0), (X1, YM1), (1, 0), zt_m, w_east[:3]),
            ((X1, YM1), (X0, YM1), (0, 1), zt_m, w_north), ((X0, YM1), (X0, YM0), (-1, 0), zt_m, w_west),
            ((X0, YM0), (X0, YD0), (-1, 0), zt_d, w_hosp_w), ((X0, YD0), (X1, YD0), (0, -1), zt_d, w_hosp_s)]
    for k, (a, b, out, zt, wins) in enumerate(segs):
        fn = wall_fn(STONE, wins=_wins_on(a, b, wins) if g > 0.99 else (), seed=5 + k, lit=lit)
        fs = [_vface(a, b, zb, zt, STONE, fn, out, alpha=alpha)]
        if g > 0.99:
            # korkuluk
            fs.append(_vface(a, b, zt, zt + Z_PAR, STONE * 0.96, None, out, inkw=0.5, alpha=alpha))
        else:
            # yapım sürüyor: duvarın iç yüzü ve üst kesiti (kalınlık görünsün)
            ia = (a[0] - out[0] * TW, a[1] - out[1] * TW)
            ib = (b[0] - out[0] * TW, b[1] - out[1] * TW)
            fs.append(_vface(ib, ia, 0.0, zt, STONE * 0.94, wall_fn(STONE * 0.94, seed=15 + k), (-out[0], -out[1]), alpha=alpha))
            fs.append(_face([(a[0], a[1], zt), (b[0], b[1], zt), (ib[0], ib[1], zt), (ia[0], ia[1], zt)], STONE * 1.06, (0, 0, 1),
                            inkw=0.5, alpha=alpha))
        objs.append(Obj(fs, closed=True, layer=1, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zt / 2), name='wall'))
    # cami ile dârüşşifâ arasındaki dam basamağı (yüksek cami duvarının güney yüzü)
    if g > 0.99:
        fs = [_vface((X0, YM0), (X1, YM0), zt_d, zt_m + Z_PAR, STONE * 0.97, wall_fn(STONE * 0.97, seed=9), (0, -1), alpha=alpha)]
        objs.append(Obj(fs, closed=True, layer=1, anchor=(0, YM0, zt_d + 1), name='step'))
        # damlar
        objs.append(Obj([Face([(X0, YM0, zt_m), (X1, YM0, zt_m), (X1, YM1, zt_m), (X0, YM1, zt_m)], ROOFC, mat=(roof_fn(), np.zeros(3),
                         np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), inkw=0.4, alpha=alpha)], closed=True, layer=1,
                        anchor=(0, 16, zt_m), name='roof_m'))
        objs.append(Obj([Face([(X0, YD0, zt_d), (X1, YD0, zt_d), (X1, YM0, zt_d), (X0, YM0, zt_d)], ROOFC * 0.98, mat=(roof_fn(7), np.zeros(3),
                         np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), inkw=0.4, alpha=alpha)], closed=True, layer=1,
                        anchor=(0, -12, zt_d), name='roof_d'))
        # korkuluğun iç yüzleri (damdan görünür)
        inner = [((X0 + 0.35, YM1 - 0.35), (X1 - 0.35, YM1 - 0.35), (0, -1), zt_m), ((X1 - 0.35, YM0), (X1 - 0.35, YM1 - 0.35), (-1, 0), zt_m),
                 ((X0 + 0.35, YM1 - 0.35), (X0 + 0.35, YM0), (1, 0), zt_m),
                 ((X0 + 0.35, YD0 + 0.35), (X1 - 0.35, YD0 + 0.35), (0, 1), zt_d), ((X1 - 0.35, YD0 + 0.35), (X1 - 0.35, YM0), (-1, 0), zt_d),
                 ((X0 + 0.35, YD0 + 0.35), (X0 + 0.35, YM0), (1, 0), zt_d)]
        for (a, b, out, zt) in inner:
            objs.append(Obj([_vface(a, b, zt, zt + Z_PAR, STONE * 0.9, None, out, inkw=0.4, alpha=alpha)], closed=True, layer=1,
                            anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zt + 0.3), name='par_m' if zt == zt_m else 'par_d'))
    return objs


def roof_fn(seed=3):
    def fn(u, v, P):
        n = vnoise(u, v, 2.5, seed) * 0.6 + vnoise(u, v, 0.6, seed + 2) * 0.4
        c = ROOFC[None] * (0.88 + 0.16 * n)[:, None]
        slab = ((u % 1.6) < 0.04) | ((v % 1.6) < 0.04)
        return np.where(slab[:, None], c * 0.9, c)
    return fn


# ---------- dam üstü: kırık piramit külâh, aydınlık fenerleri, türbe külâhı ----------
def _pyr(cx, cy, n, r0, z0, r1, z1, col, rot=0.0, alpha=1.0, emit=0.0):
    b0 = _ngon(cx, cy, r0, n, rot)
    b1 = _ngon(cx, cy, r1, n, rot) if r1 > 0 else None
    fs = []
    for i in range(n):
        a0, c0 = b0[i], b0[(i + 1) % n]
        if b1 is None:
            pts = [(a0[0], a0[1], z0), (c0[0], c0[1], z0), (cx, cy, z1)]
        else:
            a1, c1 = b1[i], b1[(i + 1) % n]
            pts = [(a0[0], a0[1], z0), (c0[0], c0[1], z0), (c1[0], c1[1], z1), (a1[0], a1[1], z1)]
        mx, my = (a0[0] + c0[0]) / 2 - cx, (a0[1] + c0[1]) / 2 - cy
        fs.append(_face(pts, col * (0.97 + 0.06 * ((i % 2) == 0)), (mx, my, 0.6), inkw=0.55, alpha=alpha, emit=emit))
    return fs


def mihrab_cone(g=1.0, alpha=1.0, hl=0.0):
    """Mihrap önü kubbesinin dış örtüsü: on iki kenarlı kasnak ve kırık piramit külâh."""
    if g <= 0.01:
        return []
    cx, cy = DOME_C
    n = 12
    zb = Z_M
    col = STONE * (1 + 0.25 * hl)
    fs = prism(_ngon(cx, cy, 3.3, n, math.pi / n), zb, zb + 1.9 * g, col, top=False, inkw=0.55, alpha=alpha, emit=0.3 * hl)
    if g > 0.5:
        k = _cl((g - 0.5) * 2)
        fs += _pyr(cx, cy, n, 3.55, zb + 1.9, 2.3, zb + 1.9 + 0.9 * k, col * 0.94, rot=math.pi / n, alpha=alpha, emit=0.3 * hl)
        fs += _pyr(cx, cy, n, 2.3, zb + 1.9 + 0.9 * k, 0.0, zb + 1.9 + (0.9 + 3.6) * k, col * 0.9, rot=math.pi / n, alpha=alpha, emit=0.3 * hl)
    return [Obj(fs, closed=True, sort=True, layer=3, anchor=(cx, cy, zb + 3.0), name='mihrab_cone')]


def lantern(cx, cy, zb, r=1.5, h=1.5, alpha=1.0, lit=0.0):
    """Aydınlık feneri: sekizgen kasnak, pencereli; üstte basık külâh."""
    def fn(u, v, P):
        c = np.repeat(STONE[None], len(u), 0) * 0.98
        seg = 2 * r * math.sin(math.pi / 8)
        uc = (u % seg) - seg / 2
        hole = (np.abs(uc) < seg * 0.22) & (v > 0.35) & (v < h - 0.35)
        c = np.where(hole[:, None], np.array([0.14, 0.12, 0.10])[None] if lit <= 0 else np.array([1.0, 0.8, 0.5])[None], c)
        return c
    base = _ngon(cx, cy, r, 8, math.pi / 8)
    fs = []
    for i in range(8):
        a, b = base[i], base[(i + 1) % 8]
        o, u, v = frame_uv(a, b)
        o = np.array([a[0], a[1], zb])
        fs.append(_face([(a[0], a[1], zb), (b[0], b[1], zb), (b[0], b[1], zb + h), (a[0], a[1], zb + h)], STONE, ((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy, 0),
                        mat=(fn, o, u, v), inkw=0.5, alpha=alpha))
    fs += _pyr(cx, cy, 8, r + 0.2, zb + h, 0.0, zb + h + 0.9, STONE * 0.92, rot=math.pi / 8, alpha=alpha)
    return Obj(fs, closed=True, sort=True, layer=3, anchor=(cx, cy, zb + h / 2), name='lantern')


def roof_features(g=1.0, alpha=1.0, hl_cone=0.0, hl_turbe=0.0):
    if g <= 0.99:
        return []
    objs = mihrab_cone(1.0, alpha, hl_cone)
    objs.append(lantern(LANT_C[0], LANT_C[1], Z_M, 1.5, 1.4, alpha))
    objs.append(lantern(POOL_C[0], POOL_C[1], Z_D, 1.2, 1.1, alpha))
    # türbe: sekizgen kasnak ve piramidal külâh
    cx, cy = TURBE_C
    col = STONE * (1 + 0.25 * hl_turbe)
    fs = prism(_ngon(cx, cy, 2.6, 8, math.pi / 8), Z_D, Z_D + 1.6, col, top=False, inkw=0.55, alpha=alpha)
    fs += _pyr(cx, cy, 8, 2.75, Z_D + 1.6, 0.0, Z_D + 4.6, col * 0.92, rot=math.pi / 8, alpha=alpha)
    objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=(cx, cy, Z_D + 2.0), name='turbe'))
    return objs


# ---------- minare ----------
def minaret(cam, g=1.0, alpha=1.0):
    """Kuzeybatı köşede geniş silindirik payanda; kare kaide, sekizgen pabuç, silindirik gövde, mukarnaslı tek şerefe, taş külâh."""
    cx, cy = MIN_C
    objs = []
    zp = Z_M + 0.2
    objs.append(Obj([cylinder(cam, (cx, cy, 0), MIN_R, -0.6, zp, STONE * 0.97, inkw=0.6)], closed=False, sort=False, layer=2,
                    anchor=(cx, cy, zp / 2), name='min_base'))
    if g <= 0.01:
        return objs
    fs = prism(_rect(cx - 1.5, cx + 1.5, cy - 1.5, cy + 1.5), zp, zp + 2.0, STONE, inkw=0.55, alpha=alpha)
    fs += _pyr(cx, cy, 8, 1.62, zp + 2.0, 1.18, zp + 3.2, STONE * 0.96, rot=math.pi / 8, alpha=alpha)
    objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=(cx, cy, zp + 1.5), name='min_sq'))
    zs0 = zp + 3.2
    zsh = zs0 + 11.0 * g
    parts = [cylinder(cam, (cx, cy, 0), 1.08, zs0, zsh, STONE * 1.02, inkw=0.6)]
    if g > 0.95:
        parts += [cone(cam, (cx, cy, 0), 1.55, zsh + 0.9, zsh - 0.4, STONE * 0.92, inkw=0.5),
                  cylinder(cam, (cx, cy, 0), 1.55, zsh + 0.9, zsh + 1.25, STONE * 0.95, inkw=0.5),
                  cylinder(cam, (cx, cy, 0), 0.92, zsh + 1.25, zsh + 4.0, STONE * 1.02, inkw=0.6),
                  cone(cam, (cx, cy, 0), 1.08, zsh + 4.0, zsh + 7.2, STONE * 0.86, inkw=0.6)]
    objs.append(Obj(parts, closed=False, sort=False, layer=4, anchor=(cx, cy, zsh), name='minaret'))
    return objs


# ---------- doğu kapısının merdiveni ----------
def east_stairs():
    sp = PORTALS['east']
    fs = []
    n = 9
    for k in range(n):
        z1 = sp.z0 * (k + 1) / n
        s0 = -3.4 - (n - k) * 0.45
        a = sp.P(s0, 0, 0.0); b = sp.P(-0.1, 0, 0.0)
        c_ = sp.P(-0.1, 0, 1.6); d_ = sp.P(s0, 0, 1.6)
        fs += prism([(a[0], a[1]), (b[0], b[1]), (c_[0], c_[1]), (d_[0], d_[1])], 0.0, z1, STONE_D, inkw=0.45)
    # sahanlık
    a = sp.P(-0.1, 0, 0.0); b = sp.P(sp.w + 0.1, 0, 0.0); c_ = sp.P(sp.w + 0.1, 0, sp.proj + 0.9); d_ = sp.P(-0.1, 0, sp.proj + 0.9)
    fs += prism([(a[0], a[1]), (b[0], b[1]), (c_[0], c_[1]), (d_[0], d_[1])], 0.0, sp.z0, STONE_D, inkw=0.45)
    return Obj(fs, closed=True, sort=True, layer=1, anchor=sp.P(0, 0.9, 1.0), name='stairs')


def depth_layers(cam, objs):
    """Ressam sırası düzeltmesi: kameraya arkası dönük taçkapı ve merdiven, alçak kamerada çatı öğeleri ve
    yapının arkasında kalan minare duvarlardan ÖNCE çizilir; böylece duvar ve dam onların üstüne boyar,
    yalnız siluetten taşan kısımları görünür."""
    if cam is None:
        return objs
    cx, cy, cz = (float(v) for v in cam.pos)
    dref = math.hypot(cx, cy - 4.0)
    low = cz < Z_M + 1.5
    for o in objs:
        if o.name in PORTALS or o.name == 'stairs':
            sp = PORTALS['east'] if o.name == 'stairs' else PORTALS[o.name]
            if float(np.dot(sp.n, np.array([cx, cy]) - sp.c)) < 0:
                o.layer = 0.8
        elif o.name in ('lantern', 'turbe', 'mihrab_cone'):
            if low:
                o.layer = 0.8
        elif o.name in ('min_base', 'min_sq', 'minaret'):
            if math.hypot(cx - MIN_C[0], cy - MIN_C[1]) > dref + 15.0:
                o.layer = {'min_base': 0.8, 'min_sq': 0.81, 'minaret': 0.82}[o.name]
    return objs


def complex_ext(cam, lit=0.0, g=1.0, hl_cone=0.0, hl_turbe=0.0, portals=True, min_g=1.0, alpha=1.0, portal_hl=None):
    objs = exterior_walls(lit=lit, g=g, alpha=alpha)
    objs += roof_features(g, alpha, hl_cone, hl_turbe)
    objs += minaret(cam, min_g, alpha)
    if portals and g > 0.99:
        for k in PORTALS:
            objs.append(portal(k, emit=(portal_hl or {}).get(k, 0.0), alpha=alpha))
        objs.append(east_stairs())
    return depth_layers(cam, objs)


# ---------- iç mekân: harim ----------
def _pointed_poly(a, b, zs, ztop, e_ratio=0.18, n=14):
    """a→b açıklığında sivri kemerli alın duvarı (kemer altı boş)."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    L = float(np.hypot(*(b - a)))
    tt = (b - a) / L
    half = L / 2
    e = half * e_ratio
    r = half + e
    mid = (a + b) / 2
    th_top = math.acos(e / r)
    pts = [(a[0], a[1], ztop), (a[0], a[1], zs)]
    for th in np.linspace(math.pi, th_top, n // 2 + 1)[1:]:
        p = mid + tt * (e + r * math.cos(th))
        pts.append((p[0], p[1], zs + r * math.sin(th)))
    for th in np.linspace(math.pi - th_top, 0.0, n // 2 + 1)[1:-1]:
        p = mid + tt * (-e + r * math.cos(th))
        pts.append((p[0], p[1], zs + r * math.sin(th)))
    pts += [(b[0], b[1], zs), (b[0], b[1], ztop)]
    return pts


def _arch_face(a, b, zs, ztop, side, col=STONE * 0.96, two=True, inkw=0.55, emit=0.0, mat=None):
    pts = _pointed_poly(a, b, zs, ztop)
    return _face(pts, col, side, two=two, inkw=inkw, emit=emit, mat=mat)


def pier(x, y, col=STONE, emit=0.0):
    """Kalın taş ayak: kare gövde, köşeleri pahlı, üzengide başlık."""
    r = PIER
    c = r * 0.3
    base = [(x - r + c, y - r), (x + r - c, y - r), (x + r, y - r + c), (x + r, y + r - c), (x + r - c, y + r), (x - r + c, y + r),
            (x - r, y + r - c), (x - r, y - r + c)]
    fs = prism(base, 0.0, Z_SPR - 0.35, col, top=False, inkw=0.5, emit=emit)
    fs += prism(_rect(x - r - 0.12, x + r + 0.12, y - r - 0.12, y + r + 0.12), Z_SPR - 0.35, Z_SPR, col * 1.04, inkw=0.45, emit=emit)
    fs += prism(_rect(x - r - 0.08, x + r + 0.08, y - r - 0.08, y + r + 0.08), 0.0, 0.35, col * 0.92, top=True, inkw=0.4)
    return Obj(fs, closed=True, sort=True, layer=2, anchor=(x, y, 2.2), name='pier')


def carpet_fn():
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = vnoise(x, y, 0.9, 3)
        c = CARPET[None] * (0.9 + 0.12 * n)[:, None]
        row = (y % 1.2) < 0.08
        c = np.where(row[:, None], c * 0.7, c)
        med = (np.abs((x % 1.5) - 0.75) < 0.2) & (np.abs((y % 1.2) - 0.62) < 0.25)
        return np.where(med[:, None], c * 1.25 + np.array([0.05, 0.04, 0.0])[None], c)
    return fn


# 25 birimin örtüsü: her biri ayrı desen (temsilî; aşağıdan görünüş)
VAULTS = {}
_KINDS = [('ribs', 8), ('star', 8), ('cross', 0), ('rings', 5), ('coffer', 4), ('spiral', 6), ('muq', 4), ('stones', 10),
          ('ribs', 12), ('star', 6), ('rosette', 16), ('star', 10), ('rings', 3), ('coffer', 3), ('spiral', 8), ('stones', 14),
          ('ribs', 16), ('star', 12), ('cross', 1), ('muq', 3), ('rosette', 10), ('star', 5), ('ribs', 6)]


def _bay_kind(i, j):
    if (i, j) == (2, 0):
        return ('mihrab', 12)
    if (i, j) == (2, 2):
        return ('lantern', 8)
    k = i * 5 + j
    k -= (1 if k > 10 else 0) + (1 if k > 12 else 0)
    return _KINDS[k % len(_KINDS)]


def vault_fn(kind, p, ax, ay, seed=0, lit=0.0, hl=0.0):
    """Tonoz/kubbe birimi aşağıdan: desen (kaburga, yıldız, halka, kaset, mukarnas, renkli taş) ve eğrilik normali."""
    def hfield(X, Y, xx, yy):
        R = np.hypot(X, Y)
        th = np.arctan2(Y, X)
        h = np.zeros_like(X)
        if kind in ('ribs', 'mihrab'):
            seg = ((th / (2 * math.pi / p)) % 1.0)
            h = 0.10 * _ridge((seg - 0.5) * 2, 0.08 if kind == 'ribs' else 0.05) * (R > 0.12)
            h = np.maximum(h, 0.08 * _ridge(R - 0.95, 0.04))
            if kind == 'mihrab':
                h = h + 0.05 * (np.floor(seg * 2) % 2)
        elif kind == 'star':
            d = star_d(X, Y, 0, 0, 0.92, p, 0.5, rot=math.pi / 2)
            h = 0.10 * _ridge(d, 0.05) + 0.06 * _ridge(star_d(X, Y, 0, 0, 0.5, p, 0.45, rot=math.pi / 2 + math.pi / p), 0.05)
            h = np.maximum(h, 0.07 * _ridge(np.abs(X) - np.abs(Y), 0.05) * (R > 0.92))
        elif kind == 'cross':
            h = 0.11 * np.maximum(_ridge(X - Y, 0.06), _ridge(X + Y, 0.06))
            if p == 1:
                h = np.maximum(h, 0.08 * np.maximum(_ridge(X, 0.05), _ridge(Y, 0.05)))
        elif kind == 'rings':
            h = 0.07 * _ridge(((R * p) % 1.0) - 0.5, 0.18)
        elif kind == 'coffer':
            gx = (X * p) % 1.0; gy = (Y * p) % 1.0
            h = -0.08 * (np.minimum(np.minimum(gx, 1 - gx), np.minimum(gy, 1 - gy)) > 0.12)
        elif kind == 'spiral':
            h = 0.08 * _ridge(((th / (2 * math.pi) * p + R * 1.6) % 1.0) - 0.5, 0.12)
        elif kind == 'muq':
            row = np.floor(R * p)
            seg = (th / (2 * math.pi / (6 + 4 * row))) % 1.0
            h = -0.10 * np.clip(np.sin(seg * math.pi) * np.sin(((R * p) % 1.0) * math.pi), 0, 1)
        elif kind == 'stones':
            h = 0.03 * _ridge(((th / (2 * math.pi / p)) % 1.0) - 0.5, 0.08)
        elif kind == 'rosette':
            h = 0.10 * _bump(R, 0.35 * (0.8 + 0.2 * np.abs(np.cos(p * th / 2)))) + 0.06 * _ridge(R - 0.7, 0.05)
        elif kind == 'lantern':
            h = 0.08 * _ridge(R - 0.42, 0.06) + 0.05 * _ridge(((th / (2 * math.pi / 8)) % 1.0) - 0.5, 0.1) * (R > 0.42)
        # kubbemsi eğrilik (merkez yukarıda)
        dome_h = 1.6 * (1 - np.clip(np.maximum(np.abs(X), np.abs(Y)) ** 2 * 0.6 + R ** 2 * 0.4, 0, 1.2))
        return dome_h + h

    def fn(u, v, P):
        xx = u - ax
        yy = v - ay
        X, Y = xx / ax, yy / ay
        e = 0.02
        h0 = hfield(X, Y, xx, yy)
        hx = (hfield((xx + e) / ax, Y, xx + e, yy) - h0) / e
        hy = (hfield(X, (yy + e) / ay, xx, yy + e) - h0) / e
        nv = np.stack([hx * 0.6, hy * 0.6, -np.ones_like(hx)], 1)
        nv /= np.linalg.norm(nv, axis=1, keepdims=True)
        R = np.hypot(X, Y)
        th = np.arctan2(Y, X)
        n = vnoise(u + seed * 3.1, v, 0.5, 31 + seed)
        alb = np.repeat((STONE * 1.06)[None], len(u), 0) * (0.92 + 0.1 * n)[:, None]
        if kind == 'stones' or (kind == 'rings' and seed % 2 == 0):
            seg = np.floor(th / (2 * math.pi / max(p, 6))) + np.floor(R * 5)
            alb = np.where((seg % 2 == 0)[:, None], alb * np.array([0.92, 0.74, 0.66])[None] / 0.92, alb)
        if kind == 'mihrab':
            seg = np.floor((th / (2 * math.pi / p)) % p)
            alb = np.where((seg % 2 == 0)[:, None], alb * 1.06, alb * 0.9)
        shade = 0.72 + 0.28 * np.clip(1 - np.maximum(np.abs(X), np.abs(Y)) ** 3, 0, 1)
        alb = alb * shade[:, None]
        em = None
        if kind == 'lantern':
            hole = R < 0.36
            alb = np.where(hole[:, None], np.array([1.0, 0.96, 0.86])[None], alb)
            em = np.where(hole, 1.0, 0.0)
        if hl > 0:
            alb = alb * (1 + 0.35 * hl)
        return alb, em, nv
    return fn


def harim(cam, rng=80.0, lit=0.0, vault_hl=None, ceil=True, minber_on=True, cartouche=0.0):
    """Harimin içi: halı, ayaklar, iki yönde sivri kemerler, 25 örtü birimi, mihrap, minber, duvarlar."""
    objs = []
    cxy = cam.pos[:2]
    xi0, xi1, yi0, yi1 = NAVES[0], NAVES[-1], BAYS[0], BAYS[-1]
    o = np.zeros(3); ux = np.array([1.0, 0, 0]); uy = np.array([0, 1.0, 0])
    objs.append(Obj([Face([(xi0, yi0, 0.02), (xi1, yi0, 0.02), (xi1, yi1, 0.02), (xi0, yi1, 0.02)], CARPET, mat=(carpet_fn(), o, ux, uy), ink=False)],
                    closed=False, layer=0, anchor=(0, 16, 0)))
    # duvarlar (iç yüzler)
    win_w = [(xi0, y, 5.2, 1.0, 2.0) for y in (5.0, 11.5, 27.0)] + [(xi0, 16.0, 5.6, 1.0, 2.0)]
    segs = [((xi1, yi1), (xi0, yi1), (0, -1), []), ((xi0, yi1), (xi0, yi0), (1, 0), win_w), ((xi1, yi0), (xi1, yi1), (-1, 0), [])]
    for (a, b, out, wins) in segs:
        fn = wall_fn(STONE * 1.02, wins=_wins_on(a, b, wins), seed=13, lit=1.0)
        objs.append(Obj([_vface(a, b, 0.0, Z_V, STONE, fn, out)], closed=True, layer=0, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 4.0)))
    # kıble duvarı (mihrap kendi nesnesi)
    fn = wall_fn(STONE * 1.02, seed=14)
    objs.append(Obj([_vface((xi1, yi0), (xi0, yi0), 0.0, Z_V, STONE, fn, (0, 1))], closed=True, layer=0, anchor=(0, yi0, 4.0)))
    objs.append(mihrab_obj())
    # ayaklar
    for x in PIER_X:
        for y in PIER_Y:
            if cam.depth(np.array([x, y, 2.0])) < -2 or math.hypot(x - cxy[0], y - cxy[1]) > rng:
                continue
            objs.append(pier(x, y))
    # kemerler: nefler boyunca (kıbleye dik) ve enine
    acol = STONE * 0.98
    for x in PIER_X:
        side = (1.0 if cam.pos[0] > x else -1.0, 0, 0)
        ys = [yi0] + PIER_Y + [yi1]
        for ya, yb in zip(ys[:-1], ys[1:]):
            a = (x, ya + (PIER if ya != yi0 else 0.0)); b = (x, yb - (PIER if yb != yi1 else 0.0))
            mid = np.array([x, (ya + yb) / 2, 6.5])
            if cam.depth(mid) < -4:
                continue
            objs.append(Obj([_arch_face(a, b, Z_SPR, Z_V, side, acol)], closed=False, layer=2, anchor=(x, (ya + yb) / 2, 6.6)))
    for y in PIER_Y:
        side = (0, 1.0 if cam.pos[1] > y else -1.0, 0)
        xs = [xi0] + PIER_X + [xi1]
        for xa, xb in zip(xs[:-1], xs[1:]):
            a = (xa + (PIER if xa != xi0 else 0.0), y); b = (xb - (PIER if xb != xi1 else 0.0), y)
            mid = np.array([(xa + xb) / 2, y, 6.5])
            if cam.depth(mid) < -4:
                continue
            objs.append(Obj([_arch_face(a, b, Z_SPR, Z_V, side, acol)], closed=False, layer=2, anchor=((xa + xb) / 2, y, 6.6)))
    # mimarın adının yazılı olduğu kartuş: mihrap kubbesini taşıyan batı kemerinin dış yüzü (soyut; yazı çizilmez)
    if cartouche > 0:
        objs.append(cartouche_obj(cartouche))
    # örtü birimleri
    if ceil:
        for i in range(5):
            for j in range(5):
                x0, x1 = NAVES[i], NAVES[i + 1]
                y0, y1 = BAYS[j], BAYS[j + 1]
                kind, p = _bay_kind(i, j)
                hl = (vault_hl or {}).get((i, j), 0.0)
                fn = vault_fn(kind, p, (x1 - x0) / 2, (y1 - y0) / 2, seed=i * 5 + j, lit=lit, hl=hl)
                oo = np.array([x0, y0, Z_V])
                objs.append(Obj([Face([(x0, y0, Z_V), (x0, y1, Z_V), (x1, y1, Z_V), (x1, y0, Z_V)], STONE, mat=(fn, oo, ux, uy), inkw=0.35,
                                      emit=0.0)], closed=False, layer=1, anchor=((x0 + x1) / 2, (y0 + y1) / 2, Z_V)))
    if minber_on:
        objs.append(minber_obj())
    return objs


CART_C = (NAVES[2] - 0.03, (BAYS[0] + BAYS[1] - PIER) / 2, 8.38)   # batı kemerinin dış yüzü, kilit taşının üstü


def cartouche_obj(a=1.0):
    """Mimarın adının yazılı olduğu kartuş: yalnız çerçeve ve düz pano (yazı ve yazı taklidi çizilmez)."""
    x, yc, zc = CART_C
    w, h = 1.5, 0.62

    def fn(u, v, P):
        c = np.repeat(np.array([0.93, 0.85, 0.66])[None], len(u), 0)
        edge = (u < 0.07) | (u > w - 0.07) | (v < 0.07) | (v > h - 0.07)
        inner = (u > 0.14) & (u < w - 0.14) & (v > 0.14) & (v < h - 0.14)
        c = np.where(edge[:, None], c * 0.72, c)
        c = np.where((~edge & ~inner)[:, None], c * 0.9, c)
        return c, np.where(inner, 0.42 * a, 0.18 * a)
    pts = [(x, yc + w / 2, zc - h / 2), (x, yc - w / 2, zc - h / 2), (x, yc - w / 2, zc + h / 2), (x, yc + w / 2, zc + h / 2)]
    o = np.array([x, yc + w / 2, zc - h / 2])
    return Obj([_face(pts, np.array([0.93, 0.85, 0.66]), (-1, 0, 0), mat=(fn, o, np.array([0, -1.0, 0]), np.array([0, 0, 1.0])),
                      inkw=0.8)], closed=True, layer=3, anchor=(x, yc, zc), name='cartouche')


# ---------- mihrap ve minber ----------
MIHRAB = PortalSpec('mihrab', (0.0, BAYS[0]), (0.0, 1.0), 4.4, 7.6, 0.25, 1.8, 3.4, 1.0, 0.3, door=(0.0, 0.0))


def _mihrab_front(sp):
    w, h = sp.w, sp.h
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 1.04, seed=51, joint=False)
        hgt = np.zeros_like(S)
        fr = (S < 0.35) | (S > w - 0.35) | (T > h - 0.35)
        hgt = np.where(fr, 0.06, hgt)
        d = arch_d(S, T, cx, a, zs, e)
        side = ~fr & (d < -0.25)
        big = 0.20 * np.maximum(scroll_band(S, T, 0.35 + (cx - a - 0.6) / 2, cx - a - 0.6, 1.6),
                                scroll_band(S, T, w - 0.35 - (cx - a - 0.6) / 2, cx - a - 0.6, 1.6, phase=math.pi))
        hgt = np.where(side, big, hgt)
        ring = (d < 0) & (d > -0.25)
        hgt = np.where(ring, 0.10, hgt)
        alb = _shade(alb, hgt, 0.2, ao=0.44)
        return hgt, alb
    return make


def _mihrab_niche(sp):
    w, h = sp.nw, sp.apex
    cx, a, zs, e = w / 2, sp.nw / 2, sp.ns, sp.e

    def make(S, T):
        alb = _stone_alb(S, T, STONE * 1.0, seed=52, joint=False)
        hgt = np.zeros_like(S)
        upper = T > zs - 1.2
        dense = 0.12 * np.maximum(scroll_band(S, T, cx - a * 0.45, a * 0.85, 0.7), scroll_band(S, T, cx + a * 0.45, a * 0.85, 0.7, phase=math.pi))
        dense = np.maximum(dense, 0.14 * palmette(S, T, cx, zs + 0.2, 0.5, up=1.0))
        hgt = np.where(upper, dense, hgt)
        alb = _shade(alb, hgt, 0.15, ao=0.45)
        alb = alb * (0.80 + 0.2 * np.clip(T / h, 0, 1))[..., None]
        return hgt, alb
    return make


_MAKERS['mihrab'] = (_mihrab_front, _mihrab_niche)
PORTALS_ALL = dict(PORTALS, mihrab=MIHRAB)


def mihrab_obj(emit=0.0):
    PORTALS['mihrab'] = MIHRAB
    try:
        o = portal('mihrab', emit=emit, layer=2)
    finally:
        PORTALS.pop('mihrab', None)
    return o


def star12_fn(col=EBONY):
    """Minber yan panosu: on iki kollu yıldızlardan geometrik düzen; alanlar kıvrık dallı rûmîyle dolgulu (soyut)."""
    col = np.asarray(col)

    def fn(u, v, P):
        cell = 0.62
        cs = (np.floor(u / cell) + 0.5) * cell
        ct = (np.floor(v / cell) + 0.5) * cell
        d = star_d(u, v, cs, ct, cell * 0.46, 12, 0.62)
        strip = np.abs(d) < 0.022
        inside = d > 0.022
        n = vnoise(u, v, 0.05, 9)
        c = np.repeat(col[None], len(u), 0) * (0.9 + 0.2 * n)[:, None]
        curl = (np.sin(u * 60 + np.cos(v * 40) * 2) > 0.5) & inside
        c = np.where(curl[:, None], c * 1.35, c)
        c = np.where(strip[:, None], np.array([0.52, 0.40, 0.29])[None], c)
        return c
    return fn


def minber_obj(x=-2.7, y_back=BAYS[0] + 0.2, L=5.4, emit=0.0):
    """Abanoz minber (temsilî): yıldız desenli yan panolar, ajurlu korkuluk, dilimli kemerli köşk."""
    zt = 3.4
    y_f = y_back + L
    w = 0.62
    fs = []
    lat = star12_fn()
    for sx in (-w, w):
        pts = [(x + sx, y_f - 0.2, 0.0), (x + sx, y_back, 0.0), (x + sx, y_back, zt), (x + sx, y_back + 1.0, zt), (x + sx, y_f - 0.2, 0.9)]
        o = np.array([x + sx, y_back, 0.0])
        fs.append(_face(pts, EBONY, (1 if sx > 0 else -1, 0, 0), two=True, inkw=0.6, emit=emit,
                        mat=(lat, o, np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))))
    fs.append(Face([(x - w, y_f - 0.2, 0.9), (x + w, y_f - 0.2, 0.9), (x + w, y_back + 1.0, zt), (x - w, y_back + 1.0, zt)], EBONY * 1.3, two=True, inkw=0.5))
    for (dx, dy) in ((-w, 0.15), (w, 0.15), (-w, 0.95), (w, 0.95)):
        fs += prism(_rect(x + dx - 0.07, x + dx + 0.07, y_back + dy - 0.07, y_back + dy + 0.07), zt, zt + 2.0, EBONY, inkw=0.4)
    fs += _pyr(x, y_back + 0.55, 4, 0.95, zt + 2.0, 0.0, zt + 3.1, EBONY * 1.1, rot=math.pi / 4)
    # giriş kapısı (taç)
    fs += prism(_rect(x - w - 0.12, x - w + 0.02, y_f - 0.35, y_f - 0.15), 0.0, 2.9, EBONY * 1.1, inkw=0.5)
    fs += prism(_rect(x + w - 0.02, x + w + 0.12, y_f - 0.35, y_f - 0.15), 0.0, 2.9, EBONY * 1.1, inkw=0.5)
    fs += prism(_rect(x - w - 0.12, x + w + 0.12, y_f - 0.35, y_f - 0.15), 2.5, 2.9, EBONY * 1.15, inkw=0.5)
    return Obj(fs, closed=False, sort=True, layer=3, anchor=(x, y_back + L / 2, 1.8), name='minber')


# ---------- dârüşşifâ içi: örtülü avlu, havuz, aydınlık feneri ----------
def _oct_col(x, y, r=0.38, z1=4.6, col=STONE):
    fs = prism(_ngon(x, y, r, 8, math.pi / 8), 0.0, z1 - 0.4, col, top=False, inkw=0.5)
    fs += prism(_ngon(x, y, r + 0.12, 8, math.pi / 8), z1 - 0.4, z1, col * 1.05, inkw=0.45)
    fs += prism(_ngon(x, y, r + 0.1, 8, math.pi / 8), 0.0, 0.3, col * 0.92, inkw=0.4)
    return Obj(fs, closed=True, sort=True, layer=2, anchor=(x, y, 2.2), name='col')


def water_fn(t=0.0, lit=1.0):
    def fn(u, v, P):
        x, y = P[:, 0] - POOL_C[0], P[:, 1] - POOL_C[1]
        r = np.hypot(x, y)
        w = np.sin(r * 9 - t * 3.0) * 0.5 + 0.5
        n = vnoise(x * 2 + t * 0.3, y * 2, 0.4, 4)
        c = WATER[None] * (0.85 + 0.15 * w + 0.1 * n)[:, None]
        hl = np.clip(1 - r / 0.9, 0, 1) ** 2 * lit
        c = c + hl[:, None] * np.array([0.5, 0.45, 0.32])[None]
        nv = np.stack([np.cos(r * 9 - t * 3.0) * x / (r + 1e-3) * 0.05, np.cos(r * 9 - t * 3.0) * y / (r + 1e-3) * 0.05, np.ones_like(r)], 1)
        return c, hl * 0.6, nv / np.linalg.norm(nv, axis=1, keepdims=True)
    return fn


def hospital_in(cam, t=0.0, lit=1.0):
    """Örtülü avlu: dört sekizgen sütun, sivri kemerler, tonozlar, sekizgen havuz ve üstünde aydınlık feneri; eyvanlar."""
    objs = []
    x0, x1, y0, y1 = COURT
    zf = 0.0
    o = np.zeros(3); ux = np.array([1.0, 0, 0]); uy = np.array([0, 1.0, 0])

    def floor_fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = vnoise(x, y, 0.7, 5)
        c = (STONE * 0.92)[None] * (0.9 + 0.12 * n)[:, None]
        j = ((x % 0.8) < 0.03) | ((y % 0.8) < 0.03)
        return np.where(j[:, None], c * 0.85, c)
    objs.append(Obj([Face([(-12, -23, zf), (12, -23, zf), (12, -1, zf), (-12, -1, zf)], STONE, mat=(floor_fn, o, ux, uy), ink=False)],
                    closed=False, layer=0, anchor=(0, -12, 0)))
    # havuz: sekizgen bilezik ve su
    cx, cy = POOL_C
    rim = prism(_ngon(cx, cy, 1.55, 8, math.pi / 8), zf, zf + 0.42, STONE * 1.05, top=False, inkw=0.5)
    rim_in = [_face([(a[0], a[1], zf + 0.42), (b[0], b[1], zf + 0.42), (b[0], b[1], zf + 0.1), (a[0], a[1], zf + 0.1)], STONE * 0.8,
                    (cx - (a[0] + b[0]) / 2, cy - (a[1] + b[1]) / 2, 0), inkw=0.3)
              for a, b in zip(_ngon(cx, cy, 1.3, 8, math.pi / 8), _ngon(cx, cy, 1.3, 8, math.pi / 8)[1:] + _ngon(cx, cy, 1.3, 8, math.pi / 8)[:1])]
    top = []
    po = _ngon(cx, cy, 1.55, 8, math.pi / 8); pi = _ngon(cx, cy, 1.3, 8, math.pi / 8)
    for k in range(8):
        a0, a1 = po[k], po[(k + 1) % 8]; b0, b1 = pi[k], pi[(k + 1) % 8]
        top.append(Face([(a0[0], a0[1], zf + 0.42), (a1[0], a1[1], zf + 0.42), (b1[0], b1[1], zf + 0.42), (b0[0], b0[1], zf + 0.42)], STONE * 1.1, inkw=0.35))
    water = Face([(p[0], p[1], zf + 0.30) for p in pi], WATER, mat=(water_fn(t, lit), o, ux, uy), ink=False)
    objs.append(Obj([water] + rim_in, closed=False, sort=True, layer=1, anchor=(cx, cy, 0.3)))
    objs.append(Obj(rim + top, closed=False, sort=True, layer=2, anchor=(cx, cy, 0.4)))
    # sütunlar
    for (x, y) in D_COLS:
        objs.append(_oct_col(x, y))
    # kemerler: sütunlar arası ve duvarlara
    zs, zt = 4.6, 7.6
    acol = STONE * 0.97
    pairs = [(D_COLS[0], D_COLS[1]), (D_COLS[1], D_COLS[2]), (D_COLS[2], D_COLS[3]), (D_COLS[3], D_COLS[0])]
    for (a, b) in pairs:
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        side = (cam.pos[0] - mid[0], cam.pos[1] - mid[1], 0)
        objs.append(Obj([_arch_face(a, b, zs, zt, side, acol)], closed=False, layer=2, anchor=(mid[0], mid[1], 6.0)))
    for (x, y) in D_COLS:
        for (tx, ty) in ((x0 if x < 0 else x1, y), (x, y0 if y < -12.5 else y1)):
            mid = ((x + tx) / 2, (y + ty) / 2)
            side = (cam.pos[0] - mid[0], cam.pos[1] - mid[1], 0)
            objs.append(Obj([_arch_face((x, y), (tx, ty), zs, zt, side, acol)], closed=False, layer=2, anchor=(mid[0], mid[1], 6.0)))
    # tonozlar (düz yüz + desen) ve fener açıklığı
    for (bx0, bx1, by0, by1, kind, p) in ((x0, -2.5, y0, y1, 'rings', 3), (2.5, x1, y0, y1, 'rings', 3), (-2.5, 2.5, y0, -15.0, 'cross', 0),
                                          (-2.5, 2.5, -10.0, y1, 'cross', 0), (-2.5, 2.5, -15.0, -10.0, 'lantern', 8)):
        ax, ay = (bx1 - bx0) / 2, (by1 - by0) / 2
        fn = vault_fn(kind, p, ax, ay, seed=40 + int(bx0), lit=lit)
        oo = np.array([bx0, by0, zt])
        objs.append(Obj([Face([(bx0, by0, zt), (bx0, by1, zt), (bx1, by1, zt), (bx1, by0, zt)], STONE, mat=(fn, oo, ux, uy), inkw=0.35)],
                        closed=False, layer=1, anchor=((bx0 + bx1) / 2, (by0 + by1) / 2, zt)))
    # çevre duvarları ve eyvan açıklıkları
    def iwan_fn(cu, w_, h_, dark=0.12, deco=True):
        def fn(u, v, P):
            n = vnoise(u, v, 0.8, 6)
            c = (STONE * 1.0)[None] * (0.9 + 0.1 * n)[:, None]
            d = arch_d(u, v, cu, w_ / 2, h_ - w_ * 0.55, w_ * 0.12)
            hole = d > 0
            fr = (d <= 0) & (d > -0.35)
            c = np.where(fr[:, None], c * 1.08, c)
            if deco:
                band = (d <= -0.35) & (d > -0.7)
                c = np.where((band & (np.sin(u * 14) * np.sin(v * 14) > 0.2))[:, None], c * 0.85, c)
            depth = np.clip(1 - v / (h_ * 1.1), 0.5, 1)
            # eyvanın içi: karanlık delik değil, loş tonozlu oda (derine doğru koyulaşır, içte bir kemer izi)
            dd = np.clip(d / (w_ * 0.5), 0, 1)
            inner = STONE[None] * ((0.62 - 0.22 * dd) * (0.85 + 0.15 * depth))[:, None]
            ring = hole & (d > 0.3) & (d < 0.42)
            inner = np.where(ring[:, None], inner * 0.84, inner)
            c = np.where(hole[:, None], inner, c)
            return c
        return fn
    walls = [((x1, y0), (x1, y1), (-1, 0), (y1 - y0) / 2, 6.0, 9.0), ((x0, y1), (x0, y0), (1, 0), (y1 - y0) / 2, 3.6, 5.6),
             ((x0, y0), (x1, y0), (0, 1), (x1 - x0) / 2, 4.6, 7.0), ((x1, y1), (x0, y1), (0, -1), (x1 - x0) / 2, 4.6, 7.0)]
    for (a, b, out, cu, w_, h_) in walls:
        objs.append(Obj([_vface(a, b, 0.0, zt, STONE, iwan_fn(cu, w_, h_), out)], closed=True, layer=0,
                        anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 4.0)))
    return objs


def pool_light():
    return (POOL_C[0], POOL_C[1], 7.6)


# ---------- çevre: arazi, kale tepesi, evler, ağaçlar ----------
CASTLE_C, CASTLE_R, CASTLE_H = (150.0, -170.0), 160.0, 92.0


def hill_h(x, y):
    """Kale tepesi yüksekliği (yerel, metre)."""
    r = np.hypot((x - CASTLE_C[0]) / 1.15, y - CASTLE_C[1])
    base = CASTLE_H * np.clip(1 - (r / CASTLE_R) ** 2, 0, 1) ** 1.3
    return base * (0.9 + 0.2 * vnoise(np.asarray(x, float), np.asarray(y, float), 40.0, 3))


def castle_hill(cam, far=900.0):
    """Kale tepesi: ışınsal ağ (kayalık, kuru çayır)."""
    fs = []
    nr, na = 9, 28
    cx, cy = CASTLE_C
    rr = [CASTLE_R * (k / nr) ** 0.8 for k in range(nr + 1)]
    pts = {}
    for i, r in enumerate(rr):
        for j in range(na):
            a = 2 * math.pi * j / na
            x, y = cx + r * 1.15 * math.cos(a), cy + r * math.sin(a)
            pts[(i, j)] = (x, y, float(hill_h(x, y)))
    for i in range(nr):
        for j in range(na):
            p0, p1 = pts[(i, j)], pts[(i, (j + 1) % na)]
            q0, q1 = pts[(i + 1, j)], pts[(i + 1, (j + 1) % na)]
            n = (math.sin(i * 7.3 + j * 3.1) * 0.5 + 0.5)
            col = np.array([0.62, 0.56, 0.42]) * (0.9 + 0.12 * n) if i < nr - 3 else np.array([0.60, 0.58, 0.40]) * (0.92 + 0.1 * n)
            if i == 0:
                fs.append(Face([p0, q0, q1], col, inkw=0.25, ink=False))
                fs.append(Face([p0, q1, p1], col, inkw=0.25, ink=False))
            else:
                fs.append(Face([p0, q0, q1, p1], col, inkw=0.25, ink=False))
    objs = [Obj(fs, closed=False, sort=True, layer=0, anchor=(cx, cy, 30.0), name='hill')]
    # kale surları ve burçlar (tepede, harap)
    wf = []
    ring = [(cx + 62 * 1.15 * math.cos(a), cy + 46 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15, endpoint=False)]
    for k in range(len(ring)):
        if k in (4, 9):
            continue
        a, b = ring[k], ring[(k + 1) % len(ring)]
        za, zb = float(hill_h(*a)), float(hill_h(*b))
        hh = 6.0 + 2.0 * math.sin(k * 1.7)
        wf.append(_face([(a[0], a[1], za - 2), (b[0], b[1], zb - 2), (b[0], b[1], zb + hh), (a[0], a[1], za + hh)], STONE_D,
                        ((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy, 0), two=True, inkw=0.5))
        if k % 2 == 0:
            zz = za
            wf += prism(_rect(a[0] - 3, a[0] + 3, a[1] - 3, a[1] + 3), zz - 2, zz + hh + 3.5, STONE_D * 1.04, inkw=0.5)
    objs.append(Obj(wf, closed=False, sort=True, layer=2, anchor=(cx, cy, CASTLE_H), name='castle'))
    return objs


def house_fn(col, seed=0):
    col = np.asarray(col)

    def fn(u, v, P):
        n = vnoise(u, v, 0.9, seed)
        c = col[None] * (0.92 + 0.08 * n)[:, None]
        beam = (np.abs(v - 3.0) < 0.12)
        c = np.where(beam[:, None], WOOD[None] * 1.2, c)
        wx = ((u % 2.4) > 0.9) & ((u % 2.4) < 1.6)
        wy = ((v > 1.0) & (v < 2.2)) | ((v > 3.8) & (v < 5.0))
        win = wx & wy & (u > 0.5)
        return np.where(win[:, None], np.array([0.26, 0.20, 0.15])[None], c)
    return fn


def town_house(x, y, w, d, h, rot, col, roof_col, seed=0, zb=0.0):
    """İki katlı ev: açık renkli duvar, ahşap hatıl, kırma çatı (kiremit)."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(a, b):
        return (x + a * c - b * s, y + a * s + b * c)
    base = [P(-w / 2, -d / 2), P(w / 2, -d / 2), P(w / 2, d / 2), P(-w / 2, d / 2)]
    fs = []
    fn = house_fn(col, seed)
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        o = np.array([a[0], a[1], zb])
        fs.append(Face([(a[0], a[1], zb - 2.0), (b[0], b[1], zb - 2.0), (b[0], b[1], zb + h), (a[0], a[1], zb + h)], np.asarray(col),
                       mat=(fn, o, u, v), inkw=0.5))
    eave = 0.6
    rb = [P(-w / 2 - eave, -d / 2 - eave), P(w / 2 + eave, -d / 2 - eave), P(w / 2 + eave, d / 2 + eave), P(-w / 2 - eave, d / 2 + eave)]
    rh = min(w, d) * 0.32
    ridge_a, ridge_b = P(-max(0.0, w / 2 - d / 2), 0), P(max(0.0, w / 2 - d / 2), 0)
    zt = zb + h
    rc = np.asarray(roof_col)
    fs.append(_face([(rb[0][0], rb[0][1], zt), (rb[1][0], rb[1][1], zt), (ridge_b[0], ridge_b[1], zt + rh), (ridge_a[0], ridge_a[1], zt + rh)], rc,
                    (-s * -1 * 0 + (-(-s)), -c, 1.2) if False else (s, -c, 1.2), inkw=0.5))
    fs.append(_face([(rb[2][0], rb[2][1], zt), (rb[3][0], rb[3][1], zt), (ridge_a[0], ridge_a[1], zt + rh), (ridge_b[0], ridge_b[1], zt + rh)], rc * 0.9,
                    (-s, c, 1.2), inkw=0.5))
    fs.append(_face([(rb[1][0], rb[1][1], zt), (rb[2][0], rb[2][1], zt), (ridge_b[0], ridge_b[1], zt + rh)], rc * 0.95, (c, s, 1.2), inkw=0.5))
    fs.append(_face([(rb[3][0], rb[3][1], zt), (rb[0][0], rb[0][1], zt), (ridge_a[0], ridge_a[1], zt + rh)], rc * 0.85, (-c, -s, 1.2), inkw=0.5))
    return Obj(fs, closed=True, layer=2, anchor=(x, y, zb + h / 2), name='house')


_R = np.random.default_rng(1229)
HOUSES = []
_TRIES = 0
while len(HOUSES) < 160 and _TRIES < 6000:
    _TRIES += 1
    r = float(_R.uniform(34.0, 330.0))
    a = float(_R.uniform(0, 2 * math.pi))
    x, y = r * math.cos(a), 4.0 + r * math.sin(a) * 0.85
    if (-38 < x < 38) and (-52 < y < 58):
        continue
    if math.hypot((x - CASTLE_C[0]) / 1.15, y - CASTLE_C[1]) < CASTLE_R * 0.55:
        continue
    if y > 150 and abs(x + 40) < 60:      # kuzeyde dere boyu: bahçeler
        continue
    w = float(_R.uniform(7.0, 11.0)); d = float(_R.uniform(6.0, 9.0))
    ok = all(math.hypot(x - hx, y - hy) > 13.0 for (hx, hy, *_r) in HOUSES)
    if not ok:
        continue
    rot = float(_R.uniform(-15, 15)) + (0 if _R.random() < 0.5 else 90)
    HOUSES.append((x, y, w, d, float(_R.uniform(5.6, 6.8)), rot, int(_R.integers(0, 4))))
HOUSE_COLS = [np.array([0.88, 0.83, 0.74]), np.array([0.82, 0.74, 0.62]), np.array([0.90, 0.86, 0.78]), np.array([0.78, 0.70, 0.60])]
ROOF_COLS = [np.array([0.62, 0.36, 0.26]), np.array([0.56, 0.34, 0.26]), np.array([0.66, 0.42, 0.30]), np.array([0.52, 0.40, 0.32])]
TREES = []
for _k in range(280):
    if _k < 70:   # dere boyunca kavaklar (kuzeybatı)
        tt = float(_R.uniform(0, 1))
        x = -260 + tt * 420 + float(_R.normal(0, 9)); y = 170 + 40 * math.sin(tt * 3.0) + float(_R.normal(0, 12))
        TREES.append((x, y, float(_R.uniform(13, 20)), 'poplar'))
    else:
        r = float(_R.uniform(40, 360)); a = float(_R.uniform(0, 2 * math.pi))
        x, y = r * math.cos(a), r * math.sin(a)
        if (-32 < x < 32) and (-48 < y < 54):
            continue
        if math.hypot((x - CASTLE_C[0]) / 1.15, y - CASTLE_C[1]) < CASTLE_R * 0.6:
            continue
        if any(math.hypot(x - hx, y - hy) < 7.5 for (hx, hy, *_r) in HOUSES):
            continue
        TREES.append((x, y, float(_R.uniform(6, 9)) if _R.random() < 0.6 else float(_R.uniform(12, 17)), 'fruit' if _R.random() < 0.6 else 'poplar'))


def tree(cam, x, y, h, kind, zb=0.0):
    if kind == 'poplar':
        return Obj([cylinder(cam, (x, y, 0), 0.18, zb, zb + h * 0.25, np.array([0.40, 0.33, 0.26]), inkw=0.4),
                    cone(cam, (x, y, 0), h * 0.13, zb + h * 0.12, zb + h, POPLAR * (0.92 + 0.12 * math.cos(x)), inkw=0.5)],
                   closed=False, sort=False, anchor=(x, y, zb + h / 2), layer=2)
    return Obj([cylinder(cam, (x, y, 0), 0.22, zb, zb + h * 0.45, np.array([0.42, 0.34, 0.26]), inkw=0.4),
                dome(cam, (x, y, zb + h * 0.38), h * 0.42, FRUIT * (0.92 + 0.12 * math.cos(y)), hr=1.0, point=0.0)],
               closed=False, sort=False, anchor=(x, y, zb + h / 2), layer=2)


def town(cam, far=600.0, near=0.0, avoid=None, trees=True, hill=True):
    objs = []
    cxy = cam.pos[:2]

    def vis(x, y, z=3.0):
        dd = math.hypot(x - cxy[0], y - cxy[1])
        if dd > far or dd < near:
            return False
        if avoid is not None:
            for (ax0, ax1, ay0, ay1) in avoid:
                if ax0 < x < ax1 and ay0 < y < ay1:
                    return False
        return cam.depth(np.array([x, y, z])) > -15
    # külliyenin arkasında kalan (kameraya ondan uzak) evler ve ağaçlar külliyeden önce çizilir
    dref = math.hypot(cxy[0], cxy[1] - 4.0)

    def behind(o, x, y):
        if math.hypot(x - cxy[0], y - cxy[1]) > dref + 8.0:
            o.layer = 0.5
        return o
    for (x, y, w, d, h, rot, ci) in HOUSES:
        if vis(x, y):
            zb = float(hill_h(x, y))
            objs.append(behind(town_house(x, y, w, d, h, rot, HOUSE_COLS[ci], ROOF_COLS[(ci + int(x)) % 4], seed=int(abs(x)) % 7, zb=zb), x, y))
    if trees:
        for (x, y, h, kind) in TREES:
            if vis(x, y, h / 2):
                objs.append(behind(tree(cam, x, y, h, kind, zb=float(hill_h(x, y))), x, y))
    if hill:
        for o in castle_hill(cam):
            objs.append(behind(o, CASTLE_C[0], CASTLE_C[1]) if o.name == 'castle' else o)
    return objs


def ground(seed=7):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 6.0, seed) + 0.4 * vnoise(x, y, 1.4, seed + 3)
        nb = vnoise(x, y, 70.0, seed + 5)
        field = np.array([0.74, 0.68, 0.50])[None] * (0.9 + 0.14 * n)[:, None]
        green = np.array([0.52, 0.58, 0.36])[None] * (0.9 + 0.14 * n)[:, None]
        g = np.clip((nb - 0.45) * 3, 0, 1)
        g = np.maximum(g, np.clip(1 - np.abs(y - 175 - 40 * np.sin((x + 260) / 420 * 3.0)) / 50.0, 0, 1))
        c = field * (1 - 0.7 * g[:, None]) + green * (0.7 * g[:, None])
        # caminin çevresinde taş döşeme
        pav = (x > -22) & (x < 22) & (y > -32) & (y < 42)
        st = (STONE * 0.9)[None] * (0.88 + 0.1 * n)[:, None]
        jt = ((x % 1.2) < 0.05) | ((y % 0.9) < 0.05)
        st = np.where(jt[:, None], st * 0.88, st)
        c = np.where(pav[:, None], st, c)
        # sokaklar
        road = (np.abs(((x + 3) % 60) - 30) < 2.4) | (np.abs(((y - 10) % 55) - 27) < 2.2)
        c = np.where((road & ~pav)[:, None], np.array([0.78, 0.72, 0.60])[None] * (0.95 + 0.05 * n)[:, None], c)
        return c
    return Obj([Face([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], np.array([0.74, 0.68, 0.50]),
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0)
