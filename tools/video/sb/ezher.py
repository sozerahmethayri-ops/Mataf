# Ezher Camii ve külliyesi modelleri (Kahire; 970-972, Fâtımîler; sonraki dönemlerin eklemeleri).
# İlk yapı: açık avlu, kıble yönünde kıble duvarına paralel beş nefli harim ve mihraba uzanan biraz daha yüksek orta nef,
# avlunun iki yanında revaklar; kemerler devşirme sütunlara oturur; ana kapının üstünde tuğla minare; harimde biri mihrap
# üstünde, ikisi kıble duvarının köşelerinde üç kubbe (bugün izi yok). Hâfız-Lidînillâh avluyu dört yandan revakla kuşattı ve
# orta nefin başına kubbe ekletti. 1266'da yeni minber; Taybarsiyye (1309) ve Akboğaviyye (1339-40) medreseleri, Kayıtbay
# kapısı ve minaresi (1468-69), Gavri minaresi (1509: üç bölümlü, çifte şerefeli, çift külahlı; birinci ve ikinci bölüm
# arasında saç örgüsü biçiminde çifte merdiven). 1753'te Abdurrahman Kethüdâ harimi mihrabın arkasına doğru yaklaşık bir
# misli genişletti (elli mermer sütun, ahşap tavan, yeni mihrap ve kubbe), iki Osmanlı minaresi ve çift açıklıklı
# Bâbülmüzeyyinîn taçkapısını yaptırdı. Bugün beş minare ayakta; öğrenci revakları çoğunlukla batı cephesi boyunca.
# Ölçüler temsilî (TDV "Ezher"). Dünya: yerel eksen; kıble -y yönünde, avlu +y yönünde.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, dome, vnoise
from .kurtuba import _face, _merlons
from .selimiye import _ngon, _arch_pts, _poly_walls

STONE = np.array([0.86, 0.77, 0.62])     # Kahire kalkeri
STONE_D = np.array([0.74, 0.65, 0.52])
PLASTER = np.array([0.93, 0.89, 0.80])   # badanalı revak cephesi
MARBLE = np.array([0.90, 0.88, 0.84])
WOOD = np.array([0.50, 0.33, 0.20])
WOOD_D = np.array([0.34, 0.22, 0.13])
CARPET = np.array([0.58, 0.19, 0.16])
SHADE = np.array([0.22, 0.18, 0.15])
GOLD = np.array([0.82, 0.66, 0.30])
WARM = np.array([1.0, 0.80, 0.46])
BRICK = np.array([0.70, 0.50, 0.38])
LEAD = np.array([0.60, 0.61, 0.64])

SAHN = (-24.0, 24.0, 0.0, 34.0)
X_W = 30.0                 # harimin yan duvarları ±X_W
Y_Q_F = -30.0              # Fâtımî kıble duvarı
Y_Q_K = -56.0              # 1753'ten sonraki kıble duvarı
Y_NW = 40.0                # kuzeybatı revakının dış yüzü
Z_ARC = 8.6                # avlu revaklarının çatısı
Z_HALL = 10.0              # harim tavanı
Z_TR = 13.0                # orta nef
TR_W = 4.5                 # orta nefin yarı genişliği
Z_K = 11.0                 # Kethüdâ ilâvesinin tavanı
ENTRY = (-26.0, 26.0, 40.0, 58.0)     # medreseler ve giriş holü
MIN_Q = (6.0, 37.5)                   # Kayıtbay minaresi (ana kapının yanında)
MIN_G = (-9.0, 37.5)                  # Gavri minaresi (Taybarsiyye'nin avluya bakan cephesinde)
MIN_A = (20.0, 54.0)                  # Akboğaviyye minaresi
MIN_K = [(-32.0, -57.5), (32.0, -57.5)]   # Abdurrahman Kethüdâ'nın iki Osmanlı minaresi
MIN_F = (0.0, 37.0)                   # ilk tuğla minare (ana kapı üstünde)
G_SEC = (24.0, 36.0)                  # Gavri minaresinin iki şerefesi (z)
G_TOP = 43.6
COLS_F_X = (-27.0, -21.5, -16.0, -10.5, -TR_W, TR_W, 10.5, 16.0, 21.5, 27.0)
ROWS_F = (-6.0, -12.0, -18.0, -24.0)
COLS_K = [(float(x), y) for y in (-34.0, -38.5, -43.0, -47.5, -52.0) for x in range(-27, 28, 6)]   # 50 sütun
REVAK = (-47.0, -31.0, -54.0, 34.0)   # batıdaki öğrenci revakları (üç katlı)
Z_REV = 13.0
COL_PAL = [np.array(c) for c in ((0.90, 0.88, 0.84), (0.74, 0.72, 0.70), (0.80, 0.68, 0.62), (0.66, 0.68, 0.70), (0.88, 0.82, 0.72))]


def _cl(x):
    return max(0.0, min(1.0, x))


# ---------- dokular ----------
def keel_fn(base=PLASTER, bay=4.2, zs=4.4, zt=7.0, w=1.5, top=8.6, lit=0.0, medal=True):
    """Fâtımî avlu cephesi: omurga (keel) kemerli açıklıklar, aralarda yuvarlak madalyonlar, üstte oymalı kuşak."""
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.3, 5)
        c = base[None] * (0.95 + 0.06 * n)[:, None]
        uc = (u % bay) - bay / 2
        t = np.clip((v - zs) / (zt - zs), 0, 1)
        half = w * np.where(v < zs, 1.0, np.sqrt(np.maximum(0.0, 1 - t ** 1.5)))
        hole = (np.abs(uc) < half) & (v < zt)
        ring = (np.abs(uc) < half + 0.28) & (v < zt + 0.32) & ~hole & (v > zs - 0.6)
        c = np.where(ring[:, None], c * 0.88, c)
        if medal:
            um = (u % bay) - 0.0
            um = np.where(um > bay / 2, um - bay, um)
            dm = np.hypot(um, v - (zs + 1.6))
            ang = np.arctan2(v - (zs + 1.6), um)
            petal = dm < 0.42 + 0.07 * np.cos(8 * ang)
            c = np.where((dm < 0.58)[:, None], c * 0.9, c)
            c = np.where(petal[:, None], c * 1.04, c)
        band = (v > top - 1.05) & (v < top - 0.35)
        zig = ((u * 2.2 + (v - top) * 2.2) % 1.0) < 0.5
        c = np.where((band & zig)[:, None], c * 0.86, c)
        c = np.where(((v > top - 1.15) & (v < top - 1.05))[:, None], c * 0.8, c)
        if lit > 0:
            inner = (SHADE * (1 - lit) + WARM * lit)[None]
            return np.where(hole[:, None], inner, c), (hole * lit * 0.8).astype(np.float64)
        return np.where(hole[:, None], SHADE[None], c)
    return fn


def wall_fn(base=STONE, step=6.0, z0=6.2, z1=8.0, ww=0.9, lit=0.0, course=0.6):
    """Taş duvar: yüksekte kafesli küçük pencereler."""
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.5, 3)
        c = base[None] * (0.94 + 0.08 * n)[:, None]
        c = np.where(((v % course) < 0.04)[:, None], c * 0.92, c)
        uc = (u % step) - step / 2
        win = (np.abs(uc) < ww / 2) & (v > z0) & (v < z1)
        bars = win & ((np.abs((uc + 5) % 0.3 - 0.15) < 0.03) | (np.abs(((v - z0) % 0.3) - 0.15) < 0.03))
        inner = SHADE if lit <= 0 else SHADE * (1 - lit) + WARM * lit
        c = np.where(win[:, None], inner[None], c)
        c = np.where(bars[:, None], base[None] * 0.7, c)
        if lit > 0:
            return c, ((win & ~bars) * lit * 0.85).astype(np.float64)
        return c
    return fn


def ablaq_fn(base=STONE, alt=(0.70, 0.50, 0.40), course=0.55, step=5.0, lit=0.0):
    """Memlük medrese cephesi: almaşık taş sıraları, yüksek nişli pencereler."""
    base = np.asarray(base)
    alt = np.asarray(alt)

    def fn(u, v, P):
        n = vnoise(u, v, 1.4, 8)
        k = (np.floor(v / course) % 2) == 1
        c = np.where(((v > 9.0) & k)[:, None], alt[None], base[None]) * (0.94 + 0.08 * n)[:, None]
        uc = (u % step) - step / 2
        niche = (np.abs(uc) < 0.9) & (v > 1.0) & (v < 8.6)
        top = 8.6 - 0.9
        niche = niche & ((v < top) | (np.hypot(uc, v - top) < 0.9))
        c = np.where(niche[:, None], c * 0.84, c)
        win = (np.abs(uc) < 0.5) & (((v > 2.0) & (v < 3.6)) | ((v > 5.2) & (v < 7.0)))
        inner = SHADE if lit <= 0 else SHADE * (1 - lit) + WARM * lit
        c = np.where(win[:, None], inner[None], c)
        if lit > 0:
            return c, (win * lit * 0.8).astype(np.float64)
        return c
    return fn


def carved_fn(base=STONE, niche=True, w=0.55, zs=None):
    """Minare gövdesi: taş sıraları ve her yüzde omurga kemerli sığ niş."""
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 0.8, 4)
        c = base[None] * (0.94 + 0.08 * n)[:, None]
        c = np.where(((v % 0.5) < 0.04)[:, None], c * 0.9, c)
        if niche:
            L = np.max(u) if len(u) else 1.0
            uc = u - L / 2
            hgt = np.max(v) if len(v) else 1.0
            z1 = hgt * 0.78
            nz = (np.abs(uc) < w * np.sqrt(np.clip(1 - np.clip((v - z1 + w) / (2 * w), 0, 1) ** 1.5, 0, 1))) & (v > hgt * 0.18) & (v < z1 + w)
            c = np.where(nz[:, None], c * 0.78, c)
        return c
    return fn


def carpet_fn(seed=0):
    """Harim zemini: kırmızı halı, saf çizgileri."""
    def fn(u, v, P):
        n = vnoise(u, v, 0.9, 11 + seed)
        c = CARPET[None] * (0.92 + 0.12 * n)[:, None]
        row = (v % 1.25) < 0.1
        c = np.where(row[:, None], c * 0.72, c)
        med = (np.abs((u % 1.6) - 0.8) < 0.22) & (np.abs((v % 1.25) - 0.66) < 0.24)
        c = np.where(med[:, None], c * 1.18 + np.array([0.04, 0.03, 0.0])[None], c)
        return c
    return fn


def ceil_fn(w):
    def fn(uu, vv, P):
        beam = (vv % 0.8) < 0.24
        c = np.where(beam[:, None], WOOD_D[None], WOOD[None] * 0.9)
        band = (uu < 0.35) | (uu > w - 0.35)
        pal = np.array([[0.56, 0.22, 0.14], [0.22, 0.36, 0.30], [0.62, 0.50, 0.24]])
        pc = pal[(np.floor(vv / 0.8).astype(int)) % 3]
        return np.where(band[:, None], pc, c)
    return fn


def mihrab_fn(base=PLASTER, cx=0.0, w=1.3, zt=5.2, lit=0.0, old=True):
    """Kıble duvarı: ortada mihrap nişi (altta renkli mermer kuşaklar, üstte alçı süsleme), yüksekte pencereler."""
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.2, 6)
        c = base[None] * (0.95 + 0.06 * n)[:, None]
        uc = u - cx
        top = zt - w
        hole = (np.abs(uc) < w) & ((v < top) | (np.hypot(uc, v - top) < w))
        frame = (np.abs(uc) < w + 0.9) & (v < zt + 0.9) & ~hole
        band = np.floor(v / 0.35).astype(int) % 3
        pal = np.array([[0.86, 0.84, 0.80], [0.42, 0.40, 0.40], [0.66, 0.30, 0.24]])
        lower = frame & (v < 2.6)
        c = np.where(lower[:, None], pal[band], c)
        upper = frame & (v >= 2.6)
        orn = ((np.sin(uc * 9.0) * np.sin(v * 9.0)) > 0.3)
        c = np.where(upper[:, None], np.where(orn[:, None], c * 0.88, c * 1.02), c)
        inner = np.array([0.30, 0.25, 0.22]) if lit <= 0 else np.array([0.30, 0.25, 0.22]) * (1 - lit) + WARM * lit
        c = np.where(hole[:, None], inner[None] * (0.9 + 0.2 * (v / zt))[:, None], c)
        win = (np.abs(((u + 2.0) % 5.0) - 2.5) < 0.45) & (v > 6.4) & (v < 8.2) & (np.abs(uc) > 3.0)
        c = np.where(win[:, None], np.array([0.98, 0.94, 0.82])[None], c)
        e = (win * 0.6 + hole * 0.5 * lit).astype(np.float64)
        return c, e
    return fn


def open_fn(base=PLASTER, bay=5.5, zs=4.6, w=2.0, zt=8.2, sky=(0.98, 0.94, 0.84)):
    """Harimin avluya açılan cephesi (içeriden): kemer açıklıklarında gün ışığı."""
    base = np.asarray(base)
    sky = np.asarray(sky)

    def fn(u, v, P):
        n = vnoise(u, v, 1.3, 2)
        c = base[None] * (0.94 + 0.06 * n)[:, None]
        uc = (u % bay) - bay / 2
        t = np.clip((v - zs) / (zt - zs), 0, 1)
        half = w * np.where(v < zs, 1.0, np.sqrt(np.maximum(0.0, 1 - t ** 1.5)))
        hole = (np.abs(uc) < half) & (v < zt)
        c = np.where(hole[:, None], sky[None] * (0.92 + 0.08 * (v / zt))[:, None], c)
        return c, (hole * 0.9).astype(np.float64)
    return fn


# ---------- yardımcı gövdeler ----------
def _rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _block(x0, x1, y0, y1, z0, z1, fns, col, roof=None, merlons=False, mcol=None):
    """Dikdörtgen kütle: dört cephe (güney, doğu, kuzey, batı sırasıyla), düz dam, isteğe bağlı mazgal dişleri."""
    base = _rect(x0, x1, y0, y1)
    fs = []
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        o, u, v = frame_uv(a, b)
        o = np.array([o[0], o[1], z0])
        fn = fns[i] if isinstance(fns, (list, tuple)) else fns
        fs.append(Face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col,
                       mat=(fn, o, u, v) if fn is not None else None, inkw=0.7))
    fs.append(Face([(p[0], p[1], z1) for p in base], (roof if roof is not None else col * 0.96), inkw=0.6))
    if merlons:
        mc = mcol if mcol is not None else col
        outs = ((0, -1), (1, 0), (0, 1), (-1, 0))
        for i in range(4):
            a, b = base[i], base[(i + 1) % 4]
            fs += _merlons(a, b, z1, outs[i], mc, step=1.6, w=0.9, h=0.95)
    return fs


def _frustum(x, y, r0, r1, z0, z1, n, col, inkw=0.5):
    b0 = _ngon(x, y, r0, n, math.pi / n)
    b1 = _ngon(x, y, r1, n, math.pi / n)
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs.append(Face([(b0[i][0], b0[i][1], z0), (b0[j][0], b0[j][1], z0), (b1[j][0], b1[j][1], z1), (b1[i][0], b1[i][1], z1)], col, inkw=inkw))
    return fs


def _balcony(x, y, R, z, col, n=12):
    fs = prism(_ngon(x, y, R, n, math.pi / n), z - 0.3, z, col * 1.02, inkw=0.5)
    fs += prism(_ngon(x, y, R * 0.97, n, math.pi / n), z, z + 0.95, col * 0.95, top=False, inkw=0.45)
    return fs


# ---------- minareler ----------
def minaret_mamluk(cam, x, y, z0=9.0, H=46.0, col=STONE, grow=1.0, alpha=1.0, layer=4, emit=0.0):
    """Üç bölümlü Memlük minaresi: kare gövde, sekizgen orta bölüm, silindir üst bölüm, tepede soğan başlıklı köşk."""
    if grow <= 0.01:
        return []
    s = (H - z0) / 37.0
    zq, zo, zc, zp = z0 + 13.0 * s, z0 + 23.6 * s, z0 + 30.8 * s, z0 + 33.6 * s
    top = z0 + (H - z0) * grow
    fs = []
    kw = dict(inkw=0.55)

    def clip(a, b):
        return a, min(b, top)
    a, b = clip(z0, zq)
    if b > a:
        fs += _poly_walls(_rect(x - 2.4 * s, x + 2.4 * s, y - 2.4 * s, y + 2.4 * s), a, b, carved_fn(col), col, top=None, inkw=0.55)
    if top > zq:
        fs += _frustum(x, y, 2.4 * s * 1.35, 3.1 * s, zq - 0.9 * s, zq, 12, col * 0.97)
        fs += _balcony(x, y, 3.1 * s, zq, col)
        a, b = clip(zq, zo)
        if b > a:
            fs += _poly_walls(_ngon(x, y, 2.4 * s, 8, math.pi / 8), a, b, carved_fn(col), col, top=None, inkw=0.55)
    if top > zo:
        fs += _frustum(x, y, 2.3 * s, 2.9 * s, zo - 0.8 * s, zo, 12, col * 0.97)
        fs += _balcony(x, y, 2.9 * s, zo, col)
        a, b = clip(zo, zc)
        if b > a:
            fs.append(cylinder(cam, (x, y, 0), 1.75 * s, a, b, col * 1.02, **kw))
    if top > zc:
        fs += _frustum(x, y, 1.7 * s, 2.35 * s, zc - 0.6 * s, zc, 12, col * 0.97)
        fs += _balcony(x, y, 2.35 * s, zc, col)
        fs.append(cylinder(cam, (x, y, 0), 1.05 * s, zc, zp, col * 0.9, **kw))
    if top > zp + 0.5:
        fs.append(dome(cam, (x, y, zp), 1.25 * s, col * 1.03, hr=1.45, point=0.2))
        fs.append(cylinder(cam, (x, y, 0), 0.1, zp + 1.8 * s, H, GOLD, inkw=0.4))
    for f in fs:
        f.alpha = alpha
        if emit:
            f.emit = emit
    return [Obj(fs, closed=False, sort=True, layer=layer, anchor=(x, y, (z0 + H) / 2))]


def minaret_gavri(cam, x, y, z0=9.0, grow=1.0, alpha=1.0, layer=4, head_emit=0.0):
    """Gavri minaresi (1509): kare alt bölüm, sekizgen orta bölüm, iki şerefe; tepede yan yana iki köşk ve iki külah."""
    if grow <= 0.01:
        return []
    top = z0 + (G_TOP - z0) * grow
    col = STONE * 1.01
    fs = []
    z1, z2 = G_SEC
    b = min(z1, top)
    fs += _poly_walls(_rect(x - 2.8, x + 2.8, y - 2.8, y + 2.8), z0, b, carved_fn(col, w=0.7), col, top=None, inkw=0.55)
    if top > z1:
        fs += _frustum(x, y, 3.6, 3.7, z1 - 1.0, z1, 12, col * 0.96)
        fs += _balcony(x, y, 3.7, z1, col)
        fs += _poly_walls(_ngon(x, y, 2.75, 8, math.pi / 8), z1, min(z2, top), carved_fn(col, w=0.6), col, top=None, inkw=0.55)
    heads = []
    if top > z2:
        fs += _frustum(x, y, 2.7, 3.4, z2 - 0.9, z2, 12, col * 0.96)
        fs += _balcony(x, y, 3.4, z2, col)
        fs += prism(_rect(x - 2.7, x + 2.7, y - 1.35, y + 1.35), z2, z2 + 0.5, col * 0.98, inkw=0.5)
        for dx in (-1.35, 1.35):
            hx = x + dx
            hf = prism(_rect(hx - 0.95, hx + 0.95, y - 0.95, y + 0.95), z2 + 0.5, z2 + 4.0, col * 0.97, inkw=0.5)
            hf += _poly_walls(_rect(hx - 0.55, hx + 0.55, y - 0.96, y + 0.96), z2 + 1.2, z2 + 3.2, None, SHADE * 1.4, top=None, inkw=0.3)
            hf.append(dome(cam, (hx, y, z2 + 4.0), 1.0, col * 1.04, hr=1.6, point=0.25))
            hf.append(cylinder(cam, (hx, y, 0), 0.09, z2 + 5.4, G_TOP, GOLD, inkw=0.4))
            if head_emit:
                for f in hf:
                    f.emit = head_emit
            heads += hf
    for f in fs + heads:
        f.alpha = alpha
    return [Obj(fs + heads, closed=False, sort=True, layer=layer, anchor=(x, y, (z0 + G_TOP) / 2))]


def minaret_ottoman(cam, x, y, H=37.0, grow=1.0, alpha=1.0, layer=4):
    """Kethüdâ'nın Osmanlı tarzı minaresi: ince silindir gövde, tek şerefe, kurşun külah."""
    if grow <= 0.01:
        return []
    top = H * grow
    fs = prism(_rect(x - 1.8, x + 1.8, y - 1.8, y + 1.8), 0, min(11.0, top), STONE, inkw=0.55)
    if top > 11.0:
        fs.append(cylinder(cam, (x, y, 0), 1.25, 11.0, min(29.5, top), STONE * 1.03, inkw=0.55))
    if top > 24.0:
        fs += _frustum(x, y, 1.3, 1.95, 23.2, 24.0, 12, STONE * 0.97)
        fs += _balcony(x, y, 1.95, 24.0, STONE)
    if top > 29.5:
        from .models import cone
        fs.append(cone(cam, (x, y, 0), 1.35, 29.5, H - 1.4, LEAD, inkw=0.5))
        fs.append(cylinder(cam, (x, y, 0), 0.08, H - 1.6, H, GOLD, inkw=0.4))
    for f in fs:
        f.alpha = alpha
    return [Obj(fs, closed=False, sort=True, layer=layer, anchor=(x, y, H / 2))]


def minaret_brick(cam, x, y, z0=8.0, grow=1.0):
    """İlk (Fâtımî) minare: ana kapının üstünde tuğla, temsilî."""
    if grow <= 0.01:
        return []
    top = z0 + 9.0 * grow
    fs = prism(_rect(x - 1.9, x + 1.9, y - 1.9, y + 1.9), z0, top, BRICK, inkw=0.55)
    if grow > 0.95:
        fs += prism(_rect(x - 1.3, x + 1.3, y - 1.3, y + 1.3), top, top + 2.6, BRICK * 1.04, inkw=0.5)
        fs.append(dome(cam, (x, y, top + 2.6), 1.2, BRICK * 1.08, hr=0.9, point=0.1))
    return [Obj(fs, closed=False, sort=True, layer=4, anchor=(x, y, top))]


# ---------- cami (dışarıdan) ----------
def mosque(cam, era=2026, lit=0.0, kgrow=1.0, gavri=1.0, qaytbay=1.0, medreses=1.0, revaks=1.0, minarets=True,
           domes_f=None, glow_hall=0.0):
    """era: 972 (ilk yapı) ya da sonraki yıllar; kgrow: Kethüdâ ilâvesinin büyümesi (0-1)."""
    objs = []
    sx0, sx1, sy0, sy1 = SAHN
    first = era < 1100
    k = _cl(kgrow) if era >= 1753 else 0.0
    # harim (Fâtımî bölümü)
    hall_fn = wall_fn(STONE, lit=lit)
    fs = _block(-X_W, X_W, Y_Q_F if k <= 0.01 else Y_Q_F + 0.5, sy0, 0, Z_HALL, [hall_fn, hall_fn, keel_fn(PLASTER, bay=5.5, zs=4.6, zt=7.6, w=2.0, top=Z_HALL, lit=lit), hall_fn],
                STONE, roof=STONE_D * 1.05, merlons=True, mcol=STONE)
    if glow_hall > 0:
        for f in fs:
            f.emit = 0.35 * glow_hall
    objs.append(Obj(fs, closed=True, layer=2))
    # orta nef (daha yüksek)
    tr_fn = keel_fn(PLASTER, bay=2 * TR_W, zs=6.0, zt=10.6, w=2.4, top=Z_TR, lit=lit, medal=False)
    objs.append(Obj(_block(-TR_W, TR_W, Y_Q_F + 0.6, sy0 + 0.4, Z_HALL - 0.2, Z_TR, [None, wall_fn(STONE, step=4.0, z0=1.0, z1=2.6), tr_fn, wall_fn(STONE, step=4.0, z0=1.0, z1=2.6)],
                           STONE, roof=STONE_D * 1.05, merlons=True), closed=True, layer=3))
    # Kethüdâ ilâvesi
    if k > 0.01:
        y0 = Y_Q_F - (Y_Q_F - Y_Q_K) * k
        kfn = wall_fn(STONE, step=5.5, z0=6.8, z1=8.8, lit=lit)
        objs.append(Obj(_block(-X_W, X_W, y0, Y_Q_F + 0.5, 0, Z_K, [kfn, kfn, None, kfn], STONE * 0.99, roof=STONE_D * 1.08, merlons=True),
                        closed=True, layer=2))
        if k > 0.95:
            objs.append(Obj([cylinder(cam, (0, Y_Q_K + 4.5, 0), 4.6, Z_K, Z_K + 1.6, STONE * 1.02),
                             dome(cam, (0, Y_Q_K + 4.5, Z_K + 1.6), 4.4, STONE * 1.04, hr=0.95, point=0.12)],
                            closed=False, sort=False, layer=4, anchor=(0, Y_Q_K + 4.5, Z_K + 3)))
    # Fâtımî kubbeleri (ilk yapı) ya da Hâfız'ın orta nef kubbesi
    if first or domes_f:
        for (dx, dy) in ((0.0, Y_Q_F + 3.5), (-X_W + 3.5, Y_Q_F + 3.5), (X_W - 3.5, Y_Q_F + 3.5)):
            zb = Z_TR if dx == 0.0 else Z_HALL
            objs.append(Obj([cylinder(cam, (dx, dy, 0), 3.3, zb, zb + 1.0, STONE * 1.02), dome(cam, (dx, dy, zb + 1.0), 3.2, STONE * 1.05, hr=0.9, point=0.12)],
                            closed=False, sort=False, layer=4, anchor=(dx, dy, zb + 2)))
    if not first:
        objs.append(Obj([cylinder(cam, (0, sy0 - 3.6, 0), 3.9, Z_TR, Z_TR + 1.4, STONE * 1.02),
                         dome(cam, (0, sy0 - 3.6, Z_TR + 1.4), 3.8, PLASTER * 0.98, hr=0.92, point=0.16)],
                        closed=False, sort=False, layer=4, anchor=(0, sy0 - 3.6, Z_TR + 3)))
    # avlu revakları
    side = keel_fn(PLASTER, bay=(sy1 - sy0) / 8, zs=4.0, zt=6.6, w=1.35, top=Z_ARC, lit=lit)
    objs.append(Obj(_block(-X_W, sx0, sy0, sy1, 0, Z_ARC, [None, side, None, wall_fn(STONE, lit=lit)], STONE, roof=STONE_D * 1.05, merlons=True), closed=True, layer=2))
    objs.append(Obj(_block(sx1, X_W, sy0, sy1, 0, Z_ARC, [None, wall_fn(STONE, lit=lit), None, side], STONE, roof=STONE_D * 1.05, merlons=True), closed=True, layer=2))
    front = keel_fn(PLASTER, bay=(sx1 - sx0) / 11, zs=4.0, zt=6.6, w=1.35, top=Z_ARC, lit=lit)
    if first:
        # ilk yapı: avlunun ön tarafı düz duvar, ortada ana kapı ve üstünde tuğla minare
        objs.append(Obj(_block(-X_W, X_W, sy1, sy1 + 2.5, 0, 7.0, [wall_fn(STONE, step=48.0, z0=0.0, z1=4.2, ww=3.0), None, wall_fn(STONE, lit=lit), None],
                               STONE, roof=STONE_D, merlons=True), closed=True, layer=2))
        if minarets:
            objs += minaret_brick(cam, 0.0, sy1 + 1.25, 7.0)
        return [o for o in objs if o is not None]
    objs.append(Obj(_block(-X_W, X_W, sy1, Y_NW, 0, Z_ARC, [front, None, None, None], STONE, roof=STONE_D * 1.05, merlons=True), closed=True, layer=2))
    # Kayıtbay kapısı
    if qaytbay > 0.01:
        gfn = keel_fn(STONE * 1.02, bay=7.0, zs=6.0, zt=10.4, w=2.0, top=12.5, lit=lit, medal=False)
        objs.append(Obj(_block(-3.5, 3.5, sy1 - 0.6, Y_NW + 0.3, 0, 12.5 * min(1, qaytbay * 1.5), [gfn, None, None, None], STONE * 1.03,
                               merlons=True), closed=True, layer=3))
    # medreseler ve giriş holü
    if medreses > 0.01:
        ex0, ex1, ey0, ey1 = ENTRY
        h = 12.0 * min(1.0, medreses)
        af = ablaq_fn(STONE, lit=lit)
        # kamera kuzeyde (dışarıda) ise giriş kütlesi arkasındaki minarelerin önünde çizilir
        north = cam.pos[1] > ey1
        le = 5 if north else 2
        objs.append(Obj(_block(ex0, -4.0, ey0, ey1, 0, h, [None, af, af, af], STONE, roof=STONE_D, merlons=True), closed=True, layer=le))
        objs.append(Obj(_block(4.0, ex1, ey0, ey1, 0, h, [None, af, af, af], STONE, roof=STONE_D, merlons=True), closed=True, layer=le))
        objs.append(Obj(_block(-4.0, 4.0, ey0, ey1 - 1.5, 0, 9.0, [None, None, None, None], STONE * 0.97, roof=STONE_D), closed=True, layer=le))
        if era >= 1753:
            # Bâbülmüzeyyinîn: çift açıklıklı taçkapı (yazı yok, soyut pano)
            pfn = portal_fn(lit)
            objs.append(Obj(_block(-5.0, 5.0, ey1 - 1.6, ey1 + 0.8, 0, 13.5, [None, None, pfn, None], STONE * 1.03, merlons=True), closed=True,
                            layer=le + 1))
        if minarets:
            objs += minaret_mamluk(cam, MIN_A[0], MIN_A[1], 12.0, 38.0, grow=1.0, layer=7 if north else 4)
    if minarets:
        if qaytbay > 0.01:
            objs += minaret_mamluk(cam, MIN_Q[0], MIN_Q[1], Z_ARC, 47.0, grow=qaytbay)
        if era >= 1509:
            objs += minaret_gavri(cam, MIN_G[0], MIN_G[1], Z_ARC, grow=gavri)
        if era >= 1753 and k > 0.95:
            for (mx, my) in MIN_K:
                objs += minaret_ottoman(cam, mx, my)
    # öğrenci revakları (batı)
    if revaks > 0.01:
        objs += revak_blocks(cam, lit, grow=revaks)
    return [o for o in objs if o is not None]


def portal_fn(lit=0.0):
    """Bâbülmüzeyyinîn dış yüzü: iki kemerli açıklık, üstte soyut pano (servi biçimleri; yazı yok)."""
    def fn(u, v, P):
        n = vnoise(u, v, 1.0, 9)
        c = STONE[None] * 1.03 * (0.94 + 0.08 * n)[:, None]
        for cx in (2.6, 7.4):
            uc = u - cx
            hole = (np.abs(uc) < 1.6) & ((v < 5.4) | (np.hypot(uc, v - 5.4) < 1.6))
            c = np.where(hole[:, None], (SHADE if lit <= 0 else SHADE * (1 - lit) + WARM * lit)[None], c)
        pano = (u > 1.0) & (u < 9.0) & (v > 8.0) & (v < 10.6)
        c = np.where(pano[:, None], np.array([0.16, 0.15, 0.15])[None], c)
        rim = (u > 0.8) & (u < 9.2) & (v > 7.8) & (v < 10.8) & ~pano
        c = np.where(rim[:, None], GOLD[None] * 0.9, c)
        # ortada sekiz kollu yıldız, iki yanda küçük rozetler (geometrik süs; yazı yok)
        du, dv = u - 5.0, v - 9.3
        ang = np.arctan2(dv, du)
        star = np.hypot(du, dv) < 0.55 + 0.22 * np.abs(np.cos(4 * ang))
        c = np.where((pano & star)[:, None], GOLD[None], c)
        for cx in (2.4, 7.6):
            ros = pano & (np.abs(np.hypot(u - cx, v - 9.3) - 0.45) < 0.09)
            c = np.where(ros[:, None], GOLD[None] * 0.95, c)
        return c
    return fn


def revak_blocks(cam, lit=0.0, grow=1.0, hl=None):
    """Batı cephesi boyunca üç katlı öğrenci revakları; hl: vurgulanacak blokların sırası -> parlaklık."""
    rx0, rx1, ry0, ry1 = REVAK
    objs = []
    n = 6
    L = (ry1 - ry0) / n
    for i in range(n):
        y0, y1 = ry0 + i * L + 0.6, ry0 + (i + 1) * L - 0.6
        h = Z_REV * (0.85 + 0.15 * ((i * 37) % 3) / 2) * _cl(grow)
        if h < 0.3:
            continue
        wf = wall_fn(PLASTER * 0.96, step=2.6, z0=2.2, z1=3.4, ww=0.8, lit=lit)
        wf2 = rev_fn(lit)
        fs = _block(rx0, rx1, y0, y1, 0, h, [wf, wf2, wf, wf2], PLASTER * 0.95, roof=STONE_D * 1.08, merlons=False)
        e = (hl or {}).get(i, 0.0)
        if e > 0:
            for f in fs:
                f.emit = 0.45 * e
        objs.append(Obj(fs, closed=True, layer=2))
    return objs


def rev_fn(lit=0.0):
    def fn(u, v, P):
        n = vnoise(u, v, 1.1, 13)
        c = PLASTER[None] * 0.95 * (0.94 + 0.08 * n)[:, None]
        fl = (v % 4.2)
        win = (np.abs((u % 2.4) - 1.2) < 0.42) & (fl > 1.6) & (fl < 3.2)
        mash = win & ((np.abs(((u * 6) % 1.0) - 0.5) < 0.12) | (np.abs(((v * 6) % 1.0) - 0.5) < 0.12))
        inner = SHADE if lit <= 0 else SHADE * (1 - lit) + WARM * lit
        c = np.where(win[:, None], inner[None], c)
        c = np.where(mash[:, None], WOOD[None], c)
        c = np.where(((fl < 0.18))[:, None], c * 0.85, c)
        if lit > 0:
            return c, ((win & ~mash) * lit * 0.8).astype(np.float64)
        return c
    return fn


def minaret_tops(era=2026):
    """Işık ve işaret için minare tepe noktaları."""
    pts = [(MIN_A[0], MIN_A[1], 34.0), (MIN_Q[0], MIN_Q[1], 44.0), (MIN_G[0], MIN_G[1], 41.0)]
    if era >= 1753:
        pts += [(mx, my, 31.0) for (mx, my) in MIN_K]
    return pts


# ---------- iç mekân ----------
def interior(cam, k=1.0, lit=0.0, rng_far=70.0, old_qibla=False, open_sky=(0.98, 0.94, 0.84), cols_hl=None, k_cols=1.0):
    """Harim içi: sütunlar, kıble duvarına paralel kemer dizileri, ahşap tavan, halı, mihrap; k: Kethüdâ ilâvesi var mı."""
    objs = []
    yq = Y_Q_K if (k > 0.5 and not old_qibla) else Y_Q_F
    cam_xy = cam.pos[:2]
    # zemin
    o = np.zeros(3); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
    objs.append(Obj([Face([(-X_W, yq, 0.02), (X_W, yq, 0.02), (X_W, 0.0, 0.02), (-X_W, 0.0, 0.02)], CARPET, mat=(carpet_fn(), o, u, v), ink=False)],
                    closed=False, layer=0, anchor=(0, yq / 2, 0)))
    # tavanlar
    for (x0, x1, y0, y1, z) in ((-X_W, -TR_W, Y_Q_F, 0.0, Z_HALL), (TR_W, X_W, Y_Q_F, 0.0, Z_HALL), (-TR_W, TR_W, Y_Q_F, 0.0, Z_TR)):
        oo = np.array([x0, 0.0, z])
        objs.append(Obj([Face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], WOOD, mat=(ceil_fn(x1 - x0), oo, u, v), inkw=0.4)],
                        closed=False, layer=0, anchor=((x0 + x1) / 2, (y0 + y1) / 2, z)))
    if yq < Y_Q_F:
        oo = np.array([-X_W, 0.0, Z_K])
        objs.append(Obj([Face([(-X_W, yq, Z_K), (X_W, yq, Z_K), (X_W, Y_Q_F, Z_K), (-X_W, Y_Q_F, Z_K)], WOOD, mat=(ceil_fn(2 * X_W), oo, u, v), inkw=0.4)],
                        closed=False, layer=0, anchor=(0, (yq + Y_Q_F) / 2, Z_K)))
        # eski kıble hizasında orta nefin alnı (Kethüdâ tavanı orta neften alçak)
        objs.append(Obj([_face([(-TR_W, Y_Q_F, Z_K), (TR_W, Y_Q_F, Z_K), (TR_W, Y_Q_F, Z_TR), (-TR_W, Y_Q_F, Z_TR)], PLASTER * 0.96, (0, 1, 0),
                               two=True, inkw=0.5)], closed=False, layer=0, anchor=(0, Y_Q_F, (Z_K + Z_TR) / 2)))
    # orta nefin yan duvarları: yan neflerin tavanından orta nefin tavanına
    for xs in (-TR_W, TR_W):
        objs.append(Obj([_face([(xs, Y_Q_F, Z_HALL), (xs, 0.0, Z_HALL), (xs, 0.0, Z_TR), (xs, Y_Q_F, Z_TR)], PLASTER * 0.96, (1, 0, 0),
                               two=True, inkw=0.5)], closed=False, layer=0, anchor=(xs, Y_Q_F / 2, (Z_HALL + Z_TR) / 2)))
    # kıble duvarı ve mihrap
    zq = Z_K if yq < Y_Q_F else Z_HALL
    a, b = (X_W, yq), (-X_W, yq)
    oo, uu, vv = frame_uv(a, b)
    objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], zq + 3.0), (a[0], a[1], zq + 3.0)], PLASTER,
                          mat=(mihrab_fn(PLASTER, cx=X_W, lit=lit), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.6)],
                    closed=False, layer=0, anchor=(0, yq, 5)))
    # yan duvarlar
    for xs, sgn in ((-X_W, 1), (X_W, -1)):
        a, b = ((xs, 0.0), (xs, yq)) if sgn > 0 else ((xs, yq), (xs, 0.0))
        oo, uu, vv = frame_uv(a, b)
        objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_TR), (a[0], a[1], Z_TR)], PLASTER,
                              mat=(wall_fn(PLASTER, step=5.5, z0=6.2, z1=8.0, lit=lit, course=50.0), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.5)],
                        closed=False, layer=0, anchor=(xs, yq / 2, 5)))
    # avluya açılan cephe
    a, b = (-X_W, 0.0), (X_W, 0.0)
    oo, uu, vv = frame_uv(a, b)
    objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_TR), (a[0], a[1], Z_TR)], PLASTER,
                          mat=(open_fn(PLASTER, bay=(2 * X_W) / 11, sky=open_sky), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.5)],
                    closed=False, layer=0, anchor=(0, 0, 5)))
    # sütunlar ve kemerler (Fâtımî bölümü)
    rows = [(y, COLS_F_X, Z_HALL) for y in ROWS_F]
    if yq < Y_Q_F:
        ys = sorted({c[1] for c in COLS_K}, reverse=True)
        nk = int(round(len(ys) * _cl(k_cols) + 0.49))
        rows += [(y, tuple(float(x) for x in range(-27, 28, 6)), Z_K) for y in ys[:nk]]
        rows.append((Y_Q_F, tuple(float(x) for x in range(-27, 28, 6)), Z_K))   # eski kıble duvarı yerinde kemer dizisi
    for (yr, xs, zc) in rows:
        for i, xa in enumerate(xs):
            P = np.array([xa, yr, 3.0])
            if cam.depth(P) < -2 or np.hypot(xa - cam_xy[0], yr - cam_xy[1]) > rng_far:
                continue
            ci = int(abs(i * 7 + int(yr * 3)) % len(COL_PAL))
            hl = (cols_hl or {}).get((xa, yr), 0.0)
            colc = np.clip(COL_PAL[ci] * (1 - 0.4 * hl) + np.array([1.0, 0.82, 0.46]) * 0.4 * hl, 0, 1)
            fs = [cylinder(cam, (xa, yr, 0), 0.3, 0.3, 4.1, colc, inkw=0.5, emit=0.5 * hl)]
            fs += prism(_rect(xa - 0.42, xa + 0.42, yr - 0.42, yr + 0.42), 0.0, 0.32, colc * 0.92, inkw=0.45)
            fs += prism(_rect(xa - 0.46, xa + 0.46, yr - 0.46, yr + 0.46), 4.1, 4.7, np.array([0.90, 0.86, 0.76]), inkw=0.45)
            objs.append(Obj(fs, closed=False, sort=True, layer=2, anchor=(xa, yr, 2.5)))
        # kemer kuşakları
        side = 1.0 if cam.pos[1] > yr else -1.0
        for xa, xb in zip(xs[:-1], xs[1:]):
            mid = np.array([(xa + xb) / 2, yr, 7.0])
            if cam.depth(mid) < -4 or np.hypot(mid[0] - cam_xy[0], yr - cam_xy[1]) > rng_far + 6:
                continue
            ztop = Z_TR if (abs(xa + TR_W) < 0.01 and abs(xb - TR_W) < 0.01 and yr > Y_Q_F) else zc
            span = xb - xa - 0.9
            rise = min(span * 0.62, ztop - 4.9)
            arc = _arch_pts((xa + 0.45, yr), (xb - 0.45, yr), 4.7, rise, n=12)
            poly = [(xa, yr, ztop), (xa, yr, 4.7)] + arc + [(xb, yr, 4.7), (xb, yr, ztop)]
            objs.append(Obj([_face(poly, PLASTER * 0.98, (0, side, 0), two=True, inkw=0.6)], closed=False, layer=2,
                            anchor=((xa + xb) / 2, yr, (4.7 + ztop) / 2)))
    return objs


def kursu(x, y, rot=0.0, col=WOOD, emit=0.0):
    """Hocanın kürsüsü: alçak, arkalıklı ahşap oturak (rot: önün baktığı yön, radyan)."""
    c, s = math.cos(rot), math.sin(rot)

    def P(a, b):
        return (x + a * c - b * s, y + a * s + b * c)
    seat = [P(-0.6, -0.55), P(0.6, -0.55), P(0.6, 0.55), P(-0.6, 0.55)]
    fs = prism(seat, 0, 0.62, col, inkw=0.5, emit=emit)
    back = [P(-0.6, -0.55), P(0.6, -0.55), P(0.6, -0.42), P(-0.6, -0.42)]
    fs += prism(back, 0.62, 1.75, col * 0.9, inkw=0.5, emit=emit)
    fs += prism([P(-0.5, -0.3), P(0.5, -0.3), P(0.5, 0.4), P(-0.5, 0.4)], 0.62, 0.7, np.array([0.62, 0.22, 0.18]), inkw=0.3, emit=emit)
    return Obj(fs, closed=False, sort=True, layer=3, anchor=(x, y, 0.8))


def rahle(x, y, rot=0.0, emit=0.0):
    """Rahle ve üstünde açık kitap (X ayaklı, temsilî)."""
    c, s = math.cos(rot), math.sin(rot)

    def P(a, b, z):
        return (x + a * c - b * s, y + a * s + b * c, z)
    fs = []
    for sg in (-1, 1):
        fs.append(Face([P(-0.24, sg * 0.16, 0.0), P(0.24, sg * 0.16, 0.0), P(0.24, -sg * 0.1, 0.42), P(-0.24, -sg * 0.1, 0.42)], WOOD, two=True, inkw=0.35, emit=emit))
    page = np.array([0.96, 0.93, 0.84])
    fs.append(Face([P(-0.24, -0.02, 0.42), P(0.24, -0.02, 0.42), P(0.24, -0.2, 0.52), P(-0.24, -0.2, 0.52)], page, two=True, inkw=0.3, emit=0.3 + emit))
    fs.append(Face([P(-0.24, 0.02, 0.42), P(0.24, 0.02, 0.42), P(0.24, 0.2, 0.52), P(-0.24, 0.2, 0.52)], page * 0.97, two=True, inkw=0.3, emit=0.3 + emit))
    return Obj(fs, closed=False, sort=True, layer=3, anchor=(x, y, 0.3))


def halka(col_xy, face=(0.0, 1.0), n=9, R=1.9, emit=0.0, grow=1.0):
    """Direk dibinde kürsü ve önünde rahlelerden halka (kişi çizilmez). face: halkanın açıldığı yön."""
    fx, fy = face
    L = math.hypot(fx, fy)
    fx, fy = fx / L, fy / L
    kx, ky = col_xy[0] + fx * 0.85, col_xy[1] + fy * 0.85
    rot = math.atan2(fy, fx) - math.pi / 2
    objs = [kursu(kx, ky, rot, emit=emit)]
    cx, cy = kx + fx * (R + 0.9), ky + fy * (R + 0.9)
    base = math.atan2(-fy, -fx)
    m = int(round(n * _cl(grow)))
    for i in range(m):
        a = base + 2 * math.pi * (i + 1) / (n + 1)
        rx, ry = cx + R * math.cos(a), cy + R * math.sin(a)
        objs.append(rahle(rx, ry, math.atan2(cy - ry, cx - rx) - math.pi / 2, emit=emit))
    return objs, (cx, cy)


def minber(x=-2.7, y_back=Y_Q_F + 0.4, L=5.2, grow=1.0, emit=0.0):
    """Ahşap minber (temsilî): kapı, merdiven yan panoları, tepede köşk ve külah. Merdiven +y yönünden iner."""
    from .models import cylinder as _cyl  # noqa: F401
    if grow <= 0.01:
        return []
    zt = 3.4 * grow
    y_f = y_back + L
    w = 0.6
    fs = []
    lat_fn = lattice_fn()
    for sx in (-w, w):
        pts = [(x + sx, y_f - 0.3, 0.0), (x + sx, y_back, 0.0), (x + sx, y_back, zt), (x + sx, y_back + 1.0, zt), (x + sx, y_f - 0.3, 1.0 * grow)]
        o = np.array([x + sx, y_back, 0.0])
        fs.append(_face(pts, WOOD, (1 if sx > 0 else -1, 0, 0), two=True, inkw=0.6,
                        mat=(lat_fn, o, np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))))
    # basamaklar (eğik yüz)
    fs.append(Face([(x - w, y_f - 0.3, 1.0 * grow), (x + w, y_f - 0.3, 1.0 * grow), (x + w, y_back + 1.0, zt), (x - w, y_back + 1.0, zt)],
                   np.array([0.58, 0.22, 0.18]), two=True, inkw=0.5))
    if grow > 0.6:
        g = _cl((grow - 0.6) / 0.4)
        # kapı
        fs += prism(_rect(x - w - 0.12, x - w + 0.08, y_f - 0.4, y_f - 0.2), 0, 2.9 * g, WOOD_D, inkw=0.5)
        fs += prism(_rect(x + w - 0.08, x + w + 0.12, y_f - 0.4, y_f - 0.2), 0, 2.9 * g, WOOD_D, inkw=0.5)
        fs += prism(_rect(x - w - 0.12, x + w + 0.12, y_f - 0.4, y_f - 0.2), 2.6 * g, 3.1 * g, WOOD_D * 1.1, inkw=0.5)
        # köşk
        for (dx, dy) in ((-w, 0.15), (w, 0.15), (-w, 0.95), (w, 0.95)):
            fs += prism(_rect(x + dx - 0.07, x + dx + 0.07, y_back + dy - 0.07, y_back + dy + 0.07), zt, zt + 2.0 * g, WOOD_D, inkw=0.4)
        fs += prism(_rect(x - w - 0.1, x + w + 0.1, y_back + 0.05, y_back + 1.05), zt + 2.0 * g, zt + 2.25 * g, WOOD_D * 1.1, inkw=0.4)
    for f in fs:
        if emit:
            f.emit = emit
    out = [Obj(fs, closed=False, sort=True, layer=3, anchor=(x, (y_back + y_f) / 2, 2.0))]
    return out


def minber_cap(cam, x=-2.7, y_back=Y_Q_F + 0.4, grow=1.0, emit=0.0):
    if grow < 0.98:
        return []
    zt = 3.4 + 2.25
    return [Obj([dome(cam, (x, y_back + 0.55, zt), 0.62, WOOD * 1.05, hr=1.7, point=0.3)], closed=False, sort=False, layer=4,
                anchor=(x, y_back + 0.55, zt + 0.6))]


def lattice_fn():
    """Minber yan panosu: geometrik geçme (yıldızlı ızgara; yazı yok)."""
    def fn(u, v, P):
        n = vnoise(u, v, 0.5, 2)
        c = WOOD[None] * (0.92 + 0.12 * n)[:, None]
        g1 = np.abs(((u + v) * 1.6) % 1.0 - 0.5) < 0.06
        g2 = np.abs(((u - v) * 1.6) % 1.0 - 0.5) < 0.06
        c = np.where((g1 | g2)[:, None], WOOD_D[None], c)
        st = (np.abs(((u * 1.6) % 1.0) - 0.5) < 0.12) & (np.abs(((v * 1.6) % 1.0) - 0.5) < 0.12)
        return np.where(st[:, None], np.array([0.70, 0.52, 0.30])[None], c)
    return fn


# ---------- şehir ----------
_RC = np.random.default_rng(970)
HOUSE_COLS = [(0.84, 0.74, 0.58), (0.78, 0.66, 0.50), (0.88, 0.80, 0.66), (0.72, 0.60, 0.46), (0.90, 0.84, 0.72)]


def _free(x, y):
    if -50 < x < 34 and -64 < y < 64:
        return False
    if -14 < x < 14 and 60 < y < 110:      # meydan
        return False
    return True


HOUSES = []
while len(HOUSES) < 1100:
    a = _RC.uniform(0, 2 * math.pi)
    rr = 40.0 + 560.0 * _RC.uniform(0, 1) ** 0.75
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if not _free(x, y):
        continue
    HOUSES.append((x, y, _RC.uniform(9, 15), _RC.uniform(8, 13), _RC.uniform(8, 17), _RC.uniform(-6, 6) + (0 if _RC.uniform() < 0.5 else 90),
                   int(_RC.integers(0, 1000))))
FAR_MINS = [(-260.0, 150.0, 40.0), (180.0, 330.0, 44.0), (-420.0, -140.0, 38.0), (330.0, -260.0, 42.0), (-120.0, 420.0, 36.0), (460.0, 120.0, 40.0)]


def house_fn(col, seed):
    col = np.asarray(col)

    def fn(u, v, P):
        n = vnoise(u, v, 1.2, seed % 17)
        c = col[None] * (0.92 + 0.12 * n)[:, None]
        fl = v % 3.4
        win = (np.abs((u % 3.0) - 1.5) < 0.45) & (fl > 1.2) & (fl < 2.6) & (v > 3.0)
        c = np.where(win[:, None], SHADE[None] * 1.3, c)
        mash = (np.abs((u % 9.0) - 4.5) < 1.0) & (fl > 0.8) & (fl < 2.9) & (v > 3.0) & ((seed % 3) == 0)
        c = np.where(mash[:, None], WOOD[None] * (0.9 + 0.2 * ((u * 5 % 1.0) < 0.5))[:, None], c)
        return c
    return fn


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
        fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], np.asarray(col), mat=(fn, o, u, v), inkw=0.55))
    fs.append(Face([(p[0], p[1], h) for p in base], np.asarray(col) * 0.9, inkw=0.5))
    return Obj(fs, closed=True, layer=2, anchor=(x, y, h / 2))


def city(cam, far=650.0, near=0.0, margin=320, avoid=None, far_mins=True, lit=0.0):
    from scenes_v01 import visible
    objs = []
    cp = cam.pos
    for (x, y, w, d, h, rot, seed) in HOUSES:
        dd = math.hypot(x - cp[0], y - cp[1])
        if dd > far or dd < near:
            continue
        if avoid and any(a0 < x < a1 and b0 < y < b1 for (a0, a1, b0, b1) in avoid):
            continue
        if visible(cam, (x, y, h / 2), margin):
            objs.append(flat_house(x, y, w, d, h, rot, HOUSE_COLS[seed % 5], seed))
    if far_mins:
        for (x, y, H) in FAR_MINS:
            if math.hypot(x - cp[0], y - cp[1]) < far + 300:
                objs += minaret_mamluk(cam, x, y, 0.0, H, col=STONE * 0.97, layer=2)
    return objs


def ground(seed=5, era=2026):
    sx0, sx1, sy0, sy1 = SAHN

    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 6.0, seed) + 0.4 * vnoise(x, y, 1.3, seed + 3)
        town = np.array([0.76, 0.68, 0.56])[None] * (0.88 + 0.2 * n)[:, None]
        if era < 1100:
            sand = np.array([0.86, 0.76, 0.58])[None] * (0.9 + 0.16 * vnoise(x, y, 14.0, seed + 9))[:, None]
            r = np.hypot(x, y)
            m = np.clip((r - 120.0) / 200.0, 0, 1)
            town = town * (1 - m)[:, None] + sand * m[:, None]
        if era >= 1100:
            sq = (x > -14) & (x < 14) & (y > 58) & (y < 110)
            town = np.where(sq[:, None], np.array([0.82, 0.78, 0.70])[None] * (0.94 + 0.06 * n)[:, None], town)
        cin = (x > sx0) & (x < sx1) & (y > sy0) & (y < sy1)
        mar = MARBLE[None] * (0.93 + 0.07 * ((np.floor(x / 2.4) + np.floor(y / 2.4)) % 2))[:, None]
        return np.where(cin[:, None], mar, town)
    return Obj([Face([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], np.array([0.76, 0.68, 0.56]),
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0)


# ---------- 969: Kahire'nin kuruluşu ----------
CAIRO_WALL = (-640.0, 420.0, -330.0, 760.0)     # temsilî kare sur (≈ 1 km)


def city_wall(grow=1.0, h=10.0, col=np.array([0.74, 0.60, 0.44])):
    """Kahire'nin ilk kerpiç suru (temsilî): grow ile çevre boyunca çizilir."""
    x0, x1, y0, y1 = CAIRO_WALL
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(corners[:-1], corners[1:])]
    total = sum(L) * _cl(grow)
    objs = []
    acc = 0.0
    for (a, b), l in zip(zip(corners[:-1], corners[1:]), L):
        if total <= acc:
            break
        f = min(1.0, (total - acc) / l)
        bb = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        d = np.array([bb[0] - a[0], bb[1] - a[1]])
        ln = np.linalg.norm(d)
        if ln < 1:
            break
        nx, ny = -d[1] / ln * 3.0, d[0] / ln * 3.0
        base = [a, bb, (bb[0] + nx, bb[1] + ny), (a[0] + nx, a[1] + ny)]
        fs = prism(base, 0, h, col, inkw=0.6)
        # burçlar
        nt = int(ln // 60)
        for k in range(nt + 1):
            tx = a[0] + (bb[0] - a[0]) * k / max(nt, 1)
            ty = a[1] + (bb[1] - a[1]) * k / max(nt, 1)
            fs += prism(_rect(tx - 4.5, tx + 4.5, ty - 4.5, ty + 4.5), 0, h + 3.5, col * 0.96, inkw=0.55)
        objs.append(Obj(fs, closed=False, sort=True, layer=2, anchor=((a[0] + bb[0]) / 2, (a[1] + bb[1]) / 2, h / 2)))
        acc += l
    return objs
