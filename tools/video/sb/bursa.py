# Bursa Ulu Camii ve külliyesi modelleri (Bursa, 802/1399-1400; I. Bayezid).
# Harim 55 × 69 m, yirmi kubbeli: doğu-batı beş, kuzey-güney dört sıra; 11 m çaplı kubbeler on iki kare ayakta. Orta aksta onikigen
# mermer havuz; kubbesinin tepesi açık (hava ve ışık). Kuzeyde taçkapı, doğu ve batı cephelerinde birer kapı; cepheler büyük
# silmelerle (kör kemer) hafifletilmiş, altta ve üstte iki sıra pencere. Kuzeybatı ve kuzeydoğu köşelerinde iki minare: kaide ve küp
# mermer, yuvarlak gövde tuğla, şerefe altı sıra stalaktit üstünde, külah taş. Doğudakinin bir süre yarım kaldığı ("güdük minare")
# tahmin ediliyor. Külliye: batıda Vâiziye Medresesi, kuzeybatıda Şengül Hamamı, kuzeyde uzakta bedesten (on dört kubbe, altı ayak,
# etrafında dükkânlar). Ayak yüzlerindeki levhalar soyut (yazı ve yazı taklidi yok).
# Ölçüler TDV "Ulucami" (Bursa Ulucamii) maddesine göre yaklaşık; havuzun yeri ve yükseklikler temsilî.
# Dünya: x doğu, y kuzey; kıble güneyde; Uludağ güneyde.
import math

import numpy as np

from .geo import Face, Obj, frame_uv, prism
from .models import cylinder, cone, dome, vnoise
from .eyup import _box_walls
from .kurtuba import _face
from .selimiye import _ngon, _arch_pts, tiled_house, poplar, round_tree, HOUSE_COLS
from .selimiye import medrese as _sel_medrese
from .ezher import carpet_fn, mihrab_fn, _frustum, _balcony, minber as _ez_minber, minber_cap as _ez_minber_cap

STONE = np.array([0.91, 0.86, 0.75])     # Bursa'nın açık renk kesme taşı
STONE_D = np.array([0.80, 0.74, 0.63])
MARBLE = np.array([0.94, 0.93, 0.90])
BRICK = np.array([0.66, 0.38, 0.28])
LEAD = np.array([0.60, 0.62, 0.66])
PLASTER = np.array([0.95, 0.92, 0.85])
WALNUT = np.array([0.42, 0.27, 0.16])
WALNUT_D = np.array([0.28, 0.17, 0.10])
GOLD = np.array([0.82, 0.66, 0.30])
SHADE = np.array([0.22, 0.18, 0.15])
WARM = np.array([1.0, 0.80, 0.46])
WATER = np.array([0.42, 0.60, 0.62])
SKY_IN = np.array([0.86, 0.92, 0.98])

HALL = (-34.5, 34.5, -27.5, 27.5)
BX = [-34.5 + 13.8 * i for i in range(6)]          # kubbe sıralarının sınırları (doğu-batı)
BY = [-27.5 + 13.75 * j for j in range(5)]         # (kuzey-güney)
CX = [(BX[i] + BX[i + 1]) / 2 for i in range(5)]
CY = [(BY[j] + BY[j + 1]) / 2 for j in range(4)]
BAYS = [(CX[i], CY[j]) for j in range(4) for i in range(5)]     # 20 kubbe; sıra: güneyden kuzeye, doğudan... (x artan)
PIERS = [(BX[i], BY[j]) for j in (1, 2, 3) for i in (1, 2, 3, 4)]  # 12 kare ayak
PS = 1.6                     # ayağın yarı genişliği (3,2 m)
POOL = (CX[2], CY[2])        # havuz: orta aks, kuzeyden ikinci kubbe (yeri temsilî)
OPEN_BAY = 12                # BAYS içinde havuzun kubbesi (j=2, i=2)
WALL_H = 15.5
Z_SPRING = 8.6               # kemer üzengisi
Z_RING = 16.0                # iç kubbe eteği
R_IN = 5.5                   # 11 m çaplı kubbe
RISE_IN = 5.4
R_OUT = 6.1
DRUM = 2.2
MINS = [(-36.6, 25.4), (36.6, 25.4)]    # batı, doğu (güdük)
MIN_H = 46.0
Z_KUP = 14.0
Z_SHAFT = 17.5
Z_SEREFE = 36.0
Z_CAP = 41.5
PORTAL = (0.0, 27.5)
BEDESTEN = (-32.0, 32.0, 86.0, 114.0)
MEDRESE = (-104.0, -66.0, -24.0, 14.0)
HAMAM = (-90.0, -64.0, 42.0, 60.0)


def _cl(x):
    return max(0.0, min(1.0, x))


def _rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------- dokular ----------
def facade_fn(bay=13.8, lit=0.0, doors=(), skip_low=(), n_low=2, n_up=2, base=STONE):
    """Dış cephe: her sırada büyük kör kemer (silme), altta dikdörtgen, üstte sivri kemerli pencereler; doors: kapılı bölmeler."""
    base = np.asarray(base)
    winc = WARM if lit > 0 else SHADE

    def fn(u, v, P):
        n = vnoise(u, v, 1.1, 5)
        c = base[None] * (0.95 + 0.06 * n)[:, None]
        course = (v % 0.62) < 0.05
        c = np.where(course[:, None], c * 0.93, c)
        k = np.floor(u / bay)
        uu = u - (k + 0.5) * bay
        hw = bay / 2 - 1.0
        zs, rise = 10.6, 3.6
        d = np.clip(np.abs(uu) / hw, 0, 1)
        top = zs + rise * np.sqrt(np.clip(1 - d, 0, 1))
        rec = (np.abs(uu) < hw) & (v > 0.6) & (v < top)
        rim = (np.abs(uu) < hw + 0.35) & (v < top + 0.35) & ~rec & (v > 0.3)
        c = np.where(rec[:, None], c * 0.90, c)
        c = np.where(rim[:, None], c * 1.04, c)
        hole = np.zeros(len(u), bool)
        door = np.zeros(len(u), bool)
        for kk in doors:
            dm = (k == kk) & (np.abs(uu) < 1.6) & ((v < 3.8) | (np.hypot(uu, v - 3.8) < 1.6))
            door |= dm
        # alt pencereler (dikdörtgen, üstünde sivri boşaltma kemeri)
        sp = hw * 0.55
        low = np.zeros(len(u), bool)
        for s in ((-sp, sp) if n_low == 2 else (0.0,)):
            low |= (np.abs(uu - s) < 0.72) & (v > 2.2) & (v < 4.7)
            ra = (np.abs(uu - s) < 0.95) & (v > 4.9) & (v < 4.9 + 0.9 * np.sqrt(np.clip(1 - np.abs(uu - s) / 0.95, 0, 1)))
            c = np.where(ra[:, None], c * 0.86, c)
        skip = np.zeros(len(u), bool)
        for kk in tuple(skip_low) + tuple(doors):
            skip |= (k == kk)
        low &= ~skip
        up = np.zeros(len(u), bool)
        for s in ((-sp * 0.7, sp * 0.7) if n_up == 2 else (0.0,)):
            dd = np.clip(np.abs(uu - s) / 0.75, 0, 1)
            up |= (np.abs(uu - s) < 0.75) & (v > 7.4) & (v < 9.6 + 0.8 * np.sqrt(np.clip(1 - dd, 0, 1)))
        hole = low | up
        c = np.where(hole[:, None], winc[None], c)
        c = np.where(door[:, None], np.array([0.36, 0.24, 0.15])[None] * (0.9 + 0.1 * np.sin(uu * 6))[:, None], c)
        cor = v > WALL_H - 0.9
        c = np.where(cor[:, None], c * 1.05, c)
        if lit > 0:
            return c, (hole * lit + door * 0.3 * lit).astype(np.float64)
        return c
    return fn


def portal_fn(w=9.0, h=14.5, lit=0.0):
    """Taçkapı: dikdörtgen çerçeve, sivri kemerli derin niş, nişin tepesinde stalaktit kuşakları, ahşap kanatlar (yazı yok)."""
    def fn(u, v, P):
        uc = u - w / 2
        n = vnoise(u, v, 0.9, 8)
        c = MARBLE[None] * (0.93 + 0.06 * n)[:, None]
        frame = (np.abs(np.abs(uc) - (w / 2 - 0.45)) < 0.18) | (np.abs(v - (h - 0.5)) < 0.16)
        c = np.where(frame[:, None], STONE_D[None] * 0.95, c)
        nw, zs = 2.7, 7.6
        d = np.clip(np.abs(uc) / nw, 0, 1)
        top = zs + 3.4 * np.sqrt(np.clip(1 - d, 0, 1))
        niche = (np.abs(uc) < nw) & (v < top)
        shade = MARBLE * 0.72
        c = np.where(niche[:, None], shade[None] * (0.9 + 0.1 * (v / top))[:, None], c)
        muq = niche & (v > zs - 1.6)
        cell = ((np.floor(uc / 0.55) + np.floor(v / 0.5)) % 2) == 0
        c = np.where((muq & cell)[:, None], c * 1.12, c)
        door = (np.abs(uc) < 1.35) & (v < 4.6)
        dcol = np.array([0.40, 0.27, 0.16]) if lit <= 0 else np.array([0.40, 0.27, 0.16]) * (1 - lit) + WARM * lit
        c = np.where(door[:, None], dcol[None] * (0.88 + 0.12 * (np.abs(np.sin(uc * 5.0)) > 0.3))[:, None], c)
        return c, (door * 0.6 * lit).astype(np.float64)
    return fn


def brick_fn(seed=0):
    """Minare gövdesi: tuğla örgü, açık renkli baklava (zikzak) desen."""
    def fn(u, v, P):
        n = vnoise(u, v, 0.6, 13 + seed)
        c = BRICK[None] * (0.90 + 0.14 * n)[:, None]
        mort = ((v % 0.34) < 0.05)
        c = np.where(mort[:, None], np.array([0.80, 0.74, 0.64])[None], c)
        zz = np.abs(((u * 1.1 + np.abs(((v * 0.55) % 2.0) - 1.0)) % 1.0) - 0.5) < 0.07
        c = np.where(zz[:, None], np.array([0.86, 0.80, 0.70])[None], c)
        return c
    return fn


def kup_fn():
    def fn(u, v, P):
        n = vnoise(u, v, 0.8, 21)
        c = MARBLE[None] * (0.92 + 0.07 * n)[:, None]
        line = (np.abs((v % 1.8) - 0.9) < 0.05)
        return np.where(line[:, None], c * 0.88, c)
    return fn


def pier_fn(panel=1.0, hl=0.0, w=2 * PS, seed=0):
    """Ayak yüzü: açık sıva, büyük çerçeveli levha (koyu zemin, altın çerçeve, ortada gül motifi; yazı yok)."""
    def fn(u, v, P):
        n = vnoise(u, v, 1.0, 3 + seed)
        c = PLASTER[None] * (0.94 + 0.05 * n)[:, None]
        base_b = v < 0.9
        c = np.where(base_b[:, None], STONE_D[None] * 0.95, c)
        cap = (v > Z_SPRING - 0.7)
        c = np.where(cap[:, None], STONE[None] * 1.02, c)
        e = np.zeros(len(u))
        if panel > 0.01:
            uc = u - w / 2
            pz0, pz1 = 2.2, 2.2 + 4.6 * panel
            pw = w / 2 - 0.32
            box = (np.abs(uc) < pw) & (v > pz0) & (v < pz1)
            fr = box & ((np.abs(uc) > pw - 0.16) | (v < pz0 + 0.16) | (v > pz1 - 0.16))
            field = np.array([0.16, 0.20, 0.18]) * (1 - 0.3 * hl) + np.array([0.24, 0.20, 0.12]) * 0.3 * hl
            c = np.where(box[:, None], field[None], c)
            gold = GOLD * (1 + 0.25 * hl)
            c = np.where(fr[:, None], gold[None], c)
            vc = (pz0 + pz1) / 2
            r = np.hypot(uc, (v - vc) * 1.0)
            ang = np.arctan2(v - vc, uc)
            ros = box & (r < 0.62) & (r < 0.38 + 0.22 * np.abs(np.cos(ang * 4)))
            c = np.where(ros[:, None], gold[None] * 0.95, c)
            e = (box * (0.18 + 0.35 * hl) * panel).astype(np.float64)
        return c, e
    return fn


def wall_in_fn(bay=13.8, lit=0.0, doors=(), base=PLASTER):
    """İç duvar: iki sıra pencere (içeriden aydınlık), kapı açıklıkları."""
    base = np.asarray(base)

    def fn(u, v, P):
        n = vnoise(u, v, 1.1, 9)
        c = base[None] * (0.94 + 0.05 * n)[:, None]
        k = np.floor(u / bay)
        uu = u - (k + 0.5) * bay
        sp = (bay / 2 - 1.0) * 0.55
        win = np.zeros(len(u), bool)
        for s in (-sp, sp):
            win |= (np.abs(uu - s) < 0.72) & (v > 2.2) & (v < 4.7)
        for s in (-sp * 0.7, sp * 0.7):
            dd = np.clip(np.abs(uu - s) / 0.75, 0, 1)
            win |= (np.abs(uu - s) < 0.75) & (v > 7.4) & (v < 9.6 + 0.8 * np.sqrt(np.clip(1 - dd, 0, 1)))
        door = np.zeros(len(u), bool)
        for kk in doors:
            door |= (k == kk) & (np.abs(uu) < 1.6) & ((v < 3.8) | (np.hypot(uu, v - 3.8) < 1.6))
        win &= ~door
        wcol = np.array([0.98, 0.95, 0.86])
        c = np.where(win[:, None], wcol[None], c)
        c = np.where(door[:, None], np.array([0.97, 0.93, 0.82])[None], c)
        dado = v < 1.0
        c = np.where(dado[:, None] & ~door[:, None], STONE_D[None], c)
        return c, (win * 0.85 + door * 0.7).astype(np.float64)
    return fn


def dome_in_fn(cx, cy, R=R_IN, paint=1.0):
    """Kubbe içi: beyaz sıva, etekte kırmızı-lacivert kuşak, tepede gül madalyon (soyut)."""
    def fn(u, v, P):
        r = np.hypot(P[:, 0] - cx, P[:, 1] - cy) / R
        n = vnoise(P[:, 0], P[:, 1], 0.9, 4)
        c = PLASTER[None] * (0.96 + 0.04 * n)[:, None]
        if paint > 0:
            band = (r > 0.86) & (r < 0.95)
            ang = np.arctan2(P[:, 1] - cy, P[:, 0] - cx)
            wav = (np.sin(ang * 24) > 0)
            c = np.where((band & wav)[:, None], np.array([0.62, 0.24, 0.18])[None], c)
            c = np.where((band & ~wav)[:, None], np.array([0.20, 0.26, 0.42])[None], c)
            ros = (r < 0.22 + 0.06 * np.abs(np.cos(ang * 6)))
            c = np.where(ros[:, None], np.array([0.70, 0.30, 0.20])[None], c)
            ring = np.abs(r - 0.34) < 0.025
            c = np.where(ring[:, None], np.array([0.20, 0.26, 0.42])[None], c)
        return c
    return fn


def roof_fn():
    def fn(u, v, P):
        n = vnoise(P[:, 0], P[:, 1], 2.0, 17)
        c = LEAD[None] * (0.94 + 0.06 * n)[:, None]
        seam = (np.abs((P[:, 0] % 1.2) - 0.6) < 0.05)
        return np.where(seam[:, None], c * 0.92, c)
    return fn


# ---------- minare ----------
def minaret_b(cam, x, y, grow=1.0, stub=0.0, layer=4, lit=0.0, emit=0.0):
    """Mermer kaide ve küp, tuğla yuvarlak gövde, altı sıra stalaktitli şerefe, petek, taş külah.
    grow: yapım (0..1); stub: 1 ise gövde yarıda düz biter (güdük minare)."""
    Hm = MIN_H * grow
    if Hm < 0.5:
        return []
    top_stub = Z_SHAFT + (Z_SEREFE - Z_SHAFT) * 0.38
    if stub > 0.5:
        Hm = min(Hm, top_stub)
    s = 2.4
    objs = []
    fa = []
    z1 = min(Z_KUP, Hm)
    o = np.array([x - s, y - s, 0.0])
    sq = _rect(x - s, x + s, y - s, y + s)
    for i in range(4):
        a, b = sq[i], sq[(i + 1) % 4]
        oo, uu, vv = frame_uv(a, b)
        fa.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], z1), (a[0], a[1], z1)], MARBLE,
                       mat=(kup_fn(), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.6, emit=emit))
    fa.append(Face([(p[0], p[1], z1) for p in sq], MARBLE * 0.97, inkw=0.5))
    if Hm > Z_KUP:
        z2 = min(Z_SHAFT, Hm)
        # küp: kareden sekizgene pahlı geçiş
        b8 = _ngon(x, y, s * 0.98, 8, math.pi / 8)
        fa += prism(b8, Z_KUP, z2, MARBLE * 0.98, inkw=0.5, emit=emit)
    objs.append(Obj(fa, closed=True, sort=True, layer=layer, anchor=(x, y, min(Hm, Z_KUP) * 0.5)))
    fb = []
    if Hm > Z_SHAFT:
        z3 = min(Z_SEREFE - 1.6, Hm)
        if stub > 0.5:
            z3 = Hm
        b16 = _ngon(x, y, 1.75, 16)
        bf = brick_fn(int(x))
        for i in range(16):
            a, b = b16[i], b16[(i + 1) % 16]
            oo, uu, vv = frame_uv(a, b)
            fb.append(Face([(a[0], a[1], Z_SHAFT), (b[0], b[1], Z_SHAFT), (b[0], b[1], z3), (a[0], a[1], z3)], BRICK,
                           mat=(bf, np.array([oo[0], oo[1], Z_SHAFT]) + np.array([0, 0, 0.0]), uu * 1.0, vv), inkw=0.25, emit=emit))
        fb.append(Face([(p[0], p[1], z3) for p in b16], BRICK * 0.9 if stub > 0.5 else BRICK, inkw=0.4))
        if stub > 0.5 and Hm >= top_stub - 0.01:
            # yarım kalan gövdenin üstünde geçici ahşap örtü
            fb += prism(_ngon(x, y, 1.95, 16), z3, z3 + 0.35, np.array([0.44, 0.32, 0.22]), inkw=0.4)
    if stub <= 0.5 and Hm > Z_SEREFE - 1.6:
        # altı sıra stalaktit (genişleyen kuşaklar) + şerefe
        zz = Z_SEREFE - 1.6
        for kk in range(6):
            r0 = 1.75 + 0.14 * kk
            r1 = 1.75 + 0.14 * (kk + 1)
            if Hm <= zz:
                break
            fb += _frustum(x, y, r0, r1, zz, min(zz + 0.27, Hm), 16, STONE * (0.96 + 0.03 * (kk % 2)), inkw=0.3)
            zz += 0.27
        if Hm > Z_SEREFE:
            fb += _balcony(x, y, 2.75, Z_SEREFE + 0.3, STONE, n=16)
            for f in fb[-18:]:
                f.emit = max(f.emit, 0.4 * lit)
    if stub <= 0.5 and Hm > Z_SEREFE + 0.4:
        z4 = min(Z_CAP, Hm)
        fb += prism(_ngon(x, y, 1.45, 16), Z_SEREFE + 0.3, z4, BRICK * 0.96, inkw=0.3)
    objs.append(Obj(fb, closed=False, sort=True, layer=layer, anchor=(x, y, min(Hm, 40.0) * 0.55)))
    fc = []
    if stub <= 0.5 and Hm > Z_CAP + 0.3:
        fc.append(cone(cam, (x, y, 0), 1.62, Z_CAP, min(Hm, MIN_H - 0.5), STONE * 0.98, inkw=0.6))
    if stub <= 0.5 and grow > 0.995:
        fc.append(cylinder(cam, (x, y, 0), 0.08, MIN_H - 0.7, MIN_H + 1.6, GOLD, inkw=0.4))
        fc.append(dome(cam, (x, y, MIN_H + 0.4), 0.32, GOLD, hr=1.0, point=0.0))
    if fc:
        objs.append(Obj(fc, closed=False, sort=False, layer=layer, anchor=(x, y, Z_CAP + 2)))
    return objs


def min_layer(cam, x, y):
    """Kameraya yapıdan yakın minare öne (5), uzaktaki gövdeyle birlikte (2) çizilir."""
    near = cam.depth(np.array([x, y, 20.0])) < cam.depth(np.array([0.0, 0.0, 20.0])) - 6.0
    return 5 if near else 2


def minaret_top(k):
    x, y = MINS[k]
    return (x, y, Z_SEREFE + 0.8)


# ---------- kubbeler ----------
def _mesh_dome(cx, cy, z0, R, rise, col, emit=0.0, nlat=5, nlon=20):
    """Gerçek kubbe ağı (yukarıdan bakışta da kubbe gibi görünür; ışık yüz başına)."""
    fs = []
    lat = np.linspace(0, math.pi / 2, nlat + 1)
    lon = np.linspace(0, 2 * math.pi, nlon + 1) + math.pi / nlon
    for i in range(nlat):
        for j in range(nlon):
            pts = []
            for (a, b) in ((lat[i], lon[j]), (lat[i], lon[j + 1]), (lat[i + 1], lon[j + 1]), (lat[i + 1], lon[j])):
                rr = R * math.cos(a)
                pts.append((cx + rr * math.cos(b), cy + rr * math.sin(b), z0 + rise * math.sin(a)))
            if i == nlat - 1:
                pts = pts[:3]
            fs.append(Face(pts, col * (0.98 + 0.03 * (j % 2)), ink=[0] if i == 0 else False, inkw=0.4, two=True,
                           emit=emit))
    return fs


def _dome_objs(cam, c, zb, zt, R, rise, col, emit, drum_r, mesh, layer=4, alem=0.0, drum_col=STONE * 0.98):
    """Kasnak + kubbe (+ alem). mesh: kuşbakışı sahnelerde ağ kubbe, alçak bakışta kameraya dönük siluet."""
    drum = prism(_ngon(c[0], c[1], drum_r, 8, math.pi / 8), zb, zt, drum_col, inkw=0.5, emit=emit)
    if not mesh:
        fs = list(drum)
        if rise > 0.03:
            fs.append(dome(cam, (c[0], c[1], zt), R, col, hr=rise / R, point=0.06, emit=emit))
        if alem > 0:
            fs.append(cylinder(cam, (c[0], c[1], 0), 0.09, zt + rise, zt + rise + 1.8 * alem, GOLD, inkw=0.4))
        return [Obj(fs, closed=False, sort=False, layer=layer, anchor=(c[0], c[1], zt + 2.0))]
    objs = [Obj(drum, closed=True, sort=True, layer=layer, anchor=(c[0], c[1], (zb + zt) / 2))]
    if rise > 0.03:
        fs = _mesh_dome(c[0], c[1], zt, R, rise, col, emit)
        if alem > 0:
            fs.append(cylinder(cam, (c[0], c[1], 0), 0.09, zt + rise, zt + rise + 1.8 * alem, GOLD, inkw=0.4))
        objs.append(Obj(fs, closed=False, sort=True, layer=layer, anchor=(c[0], c[1], zt + rise * 0.6)))
    return objs


def dome_out(cam, c, grow=1.0, emit=0.0, layer=4, col=LEAD, mesh=False):
    """Dış kubbe: sekizgen kasnak + kurşun kubbe + alem."""
    if grow <= 0.01:
        return []
    zb = WALL_H
    zt = zb + DRUM * min(1.0, grow * 2.0)
    g = _cl((grow - 0.5) * 2)
    rise = R_OUT * (0.78 * g + 0.02) if grow > 0.5 else 0.0
    return _dome_objs(cam, c, zb, zt, R_OUT, rise, col, emit, R_OUT * 1.06, mesh, layer=layer,
                      alem=1.0 if g > 0.95 else 0.0)


def dome_open_out(cam, grow=1.0, emit=0.0, glow=0.0):
    """Havuzun kubbesi: tepesi açık (açıklık kenarında ince bilezik; içerisi karanlık)."""
    if grow <= 0.01:
        return []
    cx, cy = POOL
    zb = WALL_H
    zt = zb + DRUM * min(1.0, grow * 2.0)
    objs = [Obj(prism(_ngon(cx, cy, R_OUT * 1.06, 8, math.pi / 8), zb, zt, STONE * 0.98, inkw=0.5, emit=emit),
                closed=True, sort=True, layer=4, anchor=(cx, cy, zt - 1.0))]
    if grow > 0.5:
        g = (grow - 0.5) * 2
        rise = R_OUT * 0.78 * g + 0.02
        nlat, nlon = 5, 28
        cut = math.radians(68)
        fs = []
        lat = np.linspace(0, cut, nlat + 1)
        lon = np.linspace(0, 2 * math.pi, nlon + 1)
        hr = rise / R_OUT
        for i in range(nlat):
            for j in range(nlon):
                pts = []
                for (la, lo) in ((lat[i], lon[j]), (lat[i], lon[j + 1]), (lat[i + 1], lon[j + 1]), (lat[i + 1], lon[j])):
                    rr = R_OUT * math.cos(la)
                    pts.append((cx + rr * math.cos(lo), cy + rr * math.sin(lo), zt + R_OUT * hr * math.sin(la)))
                fs.append(Face(pts, LEAD * (0.97 + 0.04 * (j % 2)), ink=False, two=True, emit=emit))
        rr = R_OUT * math.cos(cut)
        zh = zt + R_OUT * hr * math.sin(cut)
        ring = _ngon(cx, cy, rr, nlon)
        hole = np.array([0.10, 0.08, 0.07]) * (1 - glow) + WARM * glow
        fs.append(Face([(p[0], p[1], zh - 0.15) for p in ring], hole, ink=True, inkw=0.5, two=True, emit=0.8 * glow))
        fs += _frustum(cx, cy, rr, rr * 1.02, zh - 0.1, zh + 0.35, nlon, STONE, inkw=0.4)
        objs.append(Obj(fs, closed=False, sort=True, layer=4, anchor=(cx, cy, zt + rise * 0.4)))
    return objs


def bay_order():
    """Yapım sırası: kıbleden kuzeye, her sırada ortadan kenarlara."""
    order = []
    for j in range(4):
        for i in (2, 1, 3, 0, 4):
            order.append(j * 5 + i)
    return order


# ---------- cami: dış görünüş ----------
def mosque(cam, stage=1.0, lit=0.0, west=1.0, east=1.0, east_stub=0.0, mins=True, dome_hl=None, open_glow=0.0,
           hall_emit=0.0, mesh=False):
    """stage: 0..1 yapım (duvarlar → kubbeler sırayla → minareler). west/east: minarelerin büyümesi."""
    g_wall = _cl(stage / 0.3)
    g_dome = _cl((stage - 0.28) / 0.52)
    g_min = _cl((stage - 0.78) / 0.22)
    objs = []
    x0, x1, y0, y1 = HALL
    hh = WALL_H * g_wall
    dome_hl = dome_hl or {}
    if hh > 0.3:
        fns = [facade_fn(lit=lit, skip_low=(2,)),                   # güney (mihrap bölmesi)
               facade_fn(bay=13.75, lit=lit, doors=(2,)),          # doğu (u güneyden kuzeye: kapı kuzeyden ikinci bölme)
               facade_fn(lit=lit, doors=(), skip_low=(2,)),         # kuzey (taçkapı ortada)
               facade_fn(bay=13.75, lit=lit, doors=(1,))]          # batı (u kuzeyden güneye)
        fs = _box_walls(x0, y0, x1, y1, 0, hh, fns, STONE)
        fs[-1].col = LEAD * 0.97 if g_wall > 0.99 else STONE_D
        if g_wall > 0.99:
            fs[-1].mat = (roof_fn(), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))
            fs[-1].ink = False
        for f in fs:
            f.emit = max(f.emit, hall_emit)
        objs.append(Obj(fs, closed=True, layer=2))
        # taçkapı: kuzey cephesinde çıkıntılı kütle
        pw, ph, pd = 9.0, min(14.5, hh + 0.5), 1.2
        px, py = PORTAL
        a, b = (px + pw / 2, py + pd), (px - pw / 2, py + pd)
        oo, uu, vv = frame_uv(a, b)
        pf = [Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], ph), (a[0], a[1], ph)], MARBLE,
                   mat=(portal_fn(lit=lit), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.7)]
        pf += [Face([(px + pw / 2, py, 0), (px + pw / 2, py + pd, 0), (px + pw / 2, py + pd, ph), (px + pw / 2, py, ph)], MARBLE * 0.95, inkw=0.6),
               Face([(px - pw / 2, py + pd, 0), (px - pw / 2, py, 0), (px - pw / 2, py, ph), (px - pw / 2, py + pd, ph)], MARBLE * 0.95, inkw=0.6),
               Face([(px - pw / 2, py, ph), (px + pw / 2, py, ph), (px + pw / 2, py + pd, ph), (px - pw / 2, py + pd, ph)], MARBLE * 0.9, inkw=0.6)]
        north = cam.pos[1] > y1
        objs.append(Obj(pf, closed=True, sort=True, layer=3 if north else 1, anchor=(px, py + pd, ph * 0.5)))
    if g_dome > 0.01:
        order = bay_order()
        nb = len(order)
        for r, bi in enumerate(order):
            gg = _cl(g_dome * nb - r)
            if gg <= 0.01:
                continue
            em = dome_hl.get(bi, 0.0)
            if bi == OPEN_BAY:
                objs += dome_open_out(cam, gg, emit=em, glow=open_glow)
            else:
                objs += dome_out(cam, BAYS[bi], gg, emit=em, mesh=mesh)
    if mins and g_min > 0.01:
        (wx, wy), (ex, ey) = MINS
        objs += minaret_b(cam, wx, wy, g_min * west, layer=min_layer(cam, wx, wy), lit=lit)
        objs += minaret_b(cam, ex, ey, g_min * east, stub=east_stub, layer=min_layer(cam, ex, ey), lit=lit)
    return objs


# ---------- külliye ----------
def bedesten(cam, lit=0.0, glow=0.0, mesh=False):
    """On dört kubbe (7 × 2), dört kapı; etrafında dükkân sırası (sundurmalı)."""
    x0, x1, y0, y1 = BEDESTEN
    objs = []
    h = 9.0
    wf = facade_fn(bay=(x1 - x0) / 7, lit=lit, n_low=1, n_up=1)
    fs = _box_walls(x0, y0, x1, y1, 0, h, wf, STONE * 0.97)
    fs[-1].col = LEAD * 0.96
    objs.append(Obj(fs, closed=True, layer=2))
    for j in range(2):
        for i in range(7):
            c = (x0 + (x1 - x0) * (i + 0.5) / 7, y0 + (y1 - y0) * (j + 0.5) / 2)
            objs += _dome_objs(cam, c, h, h + 0.6, 3.9, 3.9 * 0.72, LEAD, 0.0, 4.0, mesh, drum_col=STONE * 0.96)
    # dükkân sırası
    d = 5.0
    shop_lit = max(lit, glow)

    def shop_fn(u, v, P):
        k = np.floor(u / 3.2)
        uu = u - (k + 0.5) * 3.2
        door = (np.abs(uu) < 1.15) & (v < 2.7)
        n = vnoise(u, v, 0.9, 31)
        c = STONE[None] * (0.93 + 0.06 * n)[:, None]
        awn = (v > 2.85) & (v < 3.25)
        pal = np.array([[0.72, 0.34, 0.24], [0.30, 0.42, 0.44], [0.78, 0.62, 0.30]])
        c = np.where(awn[:, None], pal[(k.astype(int)) % 3], c)
        dc = np.array([0.34, 0.24, 0.16]) * (1 - shop_lit) + WARM * shop_lit
        c = np.where(door[:, None], dc[None], c)
        return c, (door * 0.8 * shop_lit).astype(np.float64)
    ring = [(x0 - d, y0 - d, x1 + d, y0), (x0 - d, y1, x1 + d, y1 + d), (x0 - d, y0, x0, y1), (x1, y0, x1 + d, y1)]
    for (ax, ay, bx, by) in ring:
        fs = _box_walls(ax, ay, bx, by, 0, 3.9, shop_fn, STONE)
        fs[-1].col = LEAD * 0.92
        objs.append(Obj(fs, closed=True, layer=2))
    return objs


def hamam(cam, lit=0.0, mesh=False):
    x0, x1, y0, y1 = HAMAM
    objs = []
    fs = _box_walls(x0, y0, x1, y1, 0, 6.5, facade_fn(bay=6.5, lit=lit, n_low=1, n_up=1), STONE * 0.96)
    fs[-1].col = LEAD * 0.95
    objs.append(Obj(fs, closed=True, layer=2))
    for (cx, cy, R) in (((x0 + x1) / 2 + 4.0, (y0 + y1) / 2, 5.2), ((x0 + x1) / 2 - 7.0, y0 + 4.5, 3.0), ((x0 + x1) / 2 - 7.0, y1 - 4.5, 3.0)):
        objs += _dome_objs(cam, (cx, cy), 6.5, 6.9, R, R * 0.7, LEAD, 0.0, R * 1.04, mesh, drum_col=STONE * 0.95)
    return objs


def kulliye(cam, lit=0.0, bed_glow=0.0, mesh=False):
    return (_sel_medrese(cam, *MEDRESE, lit=lit) + hamam(cam, lit=lit, mesh=mesh) +
            bedesten(cam, lit=lit, glow=bed_glow, mesh=mesh))


def kulliye_points():
    """Etiketler için: medrese, hamam, bedesten merkezleri."""
    mx = ((MEDRESE[0] + MEDRESE[1]) / 2, (MEDRESE[2] + MEDRESE[3]) / 2, 9.0)
    hx = ((HAMAM[0] + HAMAM[1]) / 2, (HAMAM[2] + HAMAM[3]) / 2, 12.0)
    bx = ((BEDESTEN[0] + BEDESTEN[1]) / 2, (BEDESTEN[2] + BEDESTEN[3]) / 2, 14.0)
    return {'medrese': mx, 'hamam': hx, 'bedesten': bx}


# ---------- iç mekân ----------
def pool(cam, emit=0.0, water_glow=0.0, jet=1.0):
    """Onikigen mermer havuz; ortada fıskiyeli küçük kâse (temsilî)."""
    cx, cy = POOL
    objs = []
    R = 3.3
    fs = prism(_ngon(cx, cy, R, 12, math.pi / 12), 0, 0.85, MARBLE, inkw=0.6, emit=emit)
    fs += prism(_ngon(cx, cy, R + 0.25, 12, math.pi / 12), 0.85, 1.0, MARBLE * 1.02, inkw=0.5, emit=emit)
    objs.append(Obj(fs, closed=True, sort=True, layer=2, anchor=(cx, cy, 0.5)))
    wcol = np.clip(WATER + water_glow * np.array([0.3, 0.3, 0.25]), 0, 1)

    def wfn(u, v, P):
        r = np.hypot(P[:, 0] - cx, P[:, 1] - cy)
        rip = 0.5 + 0.5 * np.sin(r * 5.0)
        c = wcol[None] * (0.88 + 0.16 * rip)[:, None]
        return c, (0.15 + 0.5 * water_glow) * np.ones(len(r))
    o = np.zeros(3)
    objs.append(Obj([Face([(p[0], p[1], 0.78) for p in _ngon(cx, cy, R - 0.25, 12, math.pi / 12)], wcol,
                          mat=(wfn, o, np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False)],
                    closed=False, sort=False, layer=2, anchor=(cx, cy, 0.8)))
    fc = [cylinder(cam, (cx, cy, 0), 0.32, 0.78, 2.2, MARBLE * 0.98, inkw=0.5, emit=emit)]
    fc.append(dome(cam, (cx, cy, 2.2), 1.05, MARBLE, hr=0.32, point=0.0, emit=emit))
    fc.append(cylinder(cam, (cx, cy, 0), 0.12, 2.2, 2.9, MARBLE, inkw=0.4, emit=emit))
    objs.append(Obj(fc, closed=False, sort=False, layer=3, anchor=(cx, cy, 1.8)))
    return objs


def jets(t, n=8):
    """Fıskiyenin su yayları (3B noktalar listesi): her biri bir eğri."""
    cx, cy = POOL
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n + 0.15 * math.sin(t * 0.7)
        pts = []
        for s in np.linspace(0, 1, 9):
            r = 0.25 + 1.4 * s
            z = 2.9 + 0.55 * math.sin(math.pi * s * 0.9) - 2.0 * s * s
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), max(0.8, z)))
        out.append(pts)
    return out


def _arch_wall(A, B, axis, zs=Z_SPRING, ztop=Z_RING, side=1.0, col=PLASTER, alpha=1.0, emit=0.0):
    """İki ayak arasında sivri kemer ve üstündeki duvar (iki yüzlü, sıfır kalınlık)."""
    a = np.array(A, float); b = np.array(B, float)
    d = (b - a) / np.linalg.norm(b - a)
    a2 = a + d * PS; b2 = b - d * PS
    span = float(np.linalg.norm(b2 - a2))
    rise = min(span * 0.62, ztop - zs - 0.6)
    arc = _arch_pts(a2, b2, zs, rise, n=12)
    poly = [(a[0], a[1], ztop), (a[0], a[1], zs)] + arc + [(b[0], b[1], zs), (b[0], b[1], ztop)]
    out = (0, side, 0) if axis == 'x' else (side, 0, 0)
    return _face(poly, col, out, two=True, inkw=0.6, alpha=alpha, emit=emit)


def _ceil_ring(cx, cy, hx, hy, z=Z_RING, R=R_IN, col=PLASTER * 0.97, n=6):
    """Kubbe eteği ile kare bölme arasındaki dört köşe (pandantif yerine düz halka parçaları)."""
    fs = []
    corners = [(cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy), (cx - hx, cy - hy)]
    for q in range(4):
        a0 = -math.pi / 4 + q * math.pi / 2
        arc = [(cx + R * math.cos(a0 + math.pi / 2 * s / n), cy + R * math.sin(a0 + math.pi / 2 * s / n)) for s in range(n + 1)]
        A, B = corners[q], corners[(q + 1) % 4]
        pts = [(A[0], A[1], z), (B[0], B[1], z)] + [(p[0], p[1], z) for p in arc[::-1]]
        fs.append(Face(pts[::-1], col, two=True, ink=[len(pts) - 2], inkw=0.4))   # normal aşağı: kubbe eteği gölgede
    return fs


def dome_in(cx, cy, open_top=False, nlat=4, nlon=18, paint=1.0, emit=0.0, sky_emit=1.0):
    fs = []
    top = math.radians(64) if open_top else math.pi / 2
    lat = np.linspace(0, top, nlat + 1)
    lon = np.linspace(0, 2 * math.pi, nlon + 1)
    fn = dome_in_fn(cx, cy, paint=0.0 if open_top else paint)
    o = np.zeros(3)
    for i in range(nlat):
        for j in range(nlon):
            pts = []
            for (la, lo) in ((lat[i], lon[j]), (lat[i], lon[j + 1]), (lat[i + 1], lon[j + 1]), (lat[i + 1], lon[j])):
                rr = R_IN * math.cos(la)
                pts.append((cx + rr * math.cos(lo), cy + rr * math.sin(lo), Z_RING + RISE_IN * math.sin(la)))
            fs.append(Face(pts, PLASTER, mat=(fn, o, np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, two=True, emit=emit, q=3))
    if open_top:
        rr = R_IN * math.cos(top)
        zh = Z_RING + RISE_IN * math.sin(top)
        fs.append(Face([(p[0], p[1], zh + 0.6) for p in _ngon(cx, cy, rr * 1.15, 16)], SKY_IN, ink=False, two=True, emit=sky_emit))
        fs += _frustum(cx, cy, rr, rr, zh, zh + 0.6, 16, STONE, inkw=0.4)
        for f in fs[-16:]:
            f.two = True
    return Obj(fs, closed=False, sort=True, layer=1, anchor=(cx, cy, Z_RING + RISE_IN * 0.6))


def interior(cam, lit=0.0, rng_far=75.0, pier_hl=None, panels=1.0, panel_hl=None, oculus=True, paint=1.0, mihrab_lit=0.0):
    """Harim içi: halı, iç duvarlar (iki sıra pencere), mihrap, 12 ayak (levhalı), kemerler, kubbe etekleri ve kubbeler."""
    objs = []
    x0, x1, y0, y1 = HALL
    cxy = cam.pos[:2]
    o = np.zeros(3); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
    objs.append(Obj([Face([(x0, y0, 0.02), (x1, y0, 0.02), (x1, y1, 0.02), (x0, y1, 0.02)], np.array([0.6, 0.2, 0.16]),
                          mat=(carpet_fn(), o, u, v), ink=False, q=3)], closed=False, layer=0, anchor=(0, 0, 0)))
    # iç duvarlar (içe bakan yüzler)
    walls = [((x1, y0), (x0, y0), 'S'), ((x1, y1), (x1, y0), 'E'), ((x0, y1), (x1, y1), 'N'), ((x0, y0), (x0, y1), 'W')]
    for (a, b, nm) in walls:
        oo, uu, vv = frame_uv(a, b)
        if nm == 'S':
            fn = mihrab_fn(PLASTER, cx=x1, w=1.5, zt=6.0, lit=mihrab_lit)
            fn2 = wall_in_fn()

            def fn_s(uu_, vv_, P, fn=fn, fn2=fn2):
                c1, e1 = fn(uu_, vv_, P)
                c2, e2 = fn2(uu_, vv_, P)
                near = np.abs(uu_ - x1) < 3.2
                return np.where(near[:, None], c1, c2), np.where(near, e1, e2)
            mfn = fn_s
        elif nm == 'N':
            mfn = wall_in_fn(doors=(2,))
        elif nm == 'E':
            mfn = wall_in_fn(bay=13.75, doors=(1,))
        else:
            mfn = wall_in_fn(bay=13.75, doors=(2,))
        objs.append(Obj([Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_RING), (a[0], a[1], Z_RING)], PLASTER,
                              mat=(mfn, np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.5, q=3)],
                        closed=False, layer=0, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 6.0)))
    # ayaklar
    pier_hl = pier_hl or {}
    panel_hl = panel_hl or {}
    for k, (px, py) in enumerate(PIERS):
        P = np.array([px, py, 4.0])
        if cam.depth(P) < -3 or np.hypot(px - cxy[0], py - cxy[1]) > rng_far:
            continue
        h = pier_hl.get(k, 0.0)
        ph = panel_hl.get(k, 0.0)
        col = PLASTER * (1 - 0.4 * h) + np.array([1.0, 0.80, 0.42]) * 0.4 * h
        sq = _rect(px - PS, px + PS, py - PS, py + PS)
        fs = []
        for i in range(4):
            a, b = sq[i], sq[(i + 1) % 4]
            oo, uu, vv = frame_uv(a, b)
            fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_SPRING), (a[0], a[1], Z_SPRING)], col,
                           mat=(pier_fn(panel=panels, hl=ph, seed=k * 4 + i), np.array([oo[0], oo[1], 0.0]), uu, vv), inkw=0.6,
                           emit=0.45 * h))
        fs += prism(_rect(px - PS - 0.15, px + PS + 0.15, py - PS - 0.15, py + PS + 0.15), Z_SPRING - 0.35, Z_SPRING, STONE, inkw=0.5)
        objs.append(Obj(fs, closed=False, sort=True, layer=2, anchor=(px, py, 4.0)))
    # kemerler: ayaklar arası ve ayakla duvar arası
    lines_x = []   # doğu-batı doğrultusunda (y sabit)
    for j in (1, 2, 3):
        xs = [x0 + PS * 0] + [BX[i] for i in (1, 2, 3, 4)] + [x1]
        lines_x.append((BY[j], xs))
    lines_y = []
    for i in (1, 2, 3, 4):
        ys = [y0] + [BY[j] for j in (1, 2, 3)] + [y1]
        lines_y.append((BX[i], ys))
    for (yr, xs) in lines_x:
        side = 1.0 if cam.pos[1] > yr else -1.0
        for xa, xb in zip(xs[:-1], xs[1:]):
            mid = np.array([(xa + xb) / 2, yr, 12.0])
            if cam.depth(mid) < -6 or np.hypot(mid[0] - cxy[0], yr - cxy[1]) > rng_far + 8:
                continue
            A = (xa - (PS if xa == x0 else 0.0), yr)
            B = (xb + (PS if xb == x1 else 0.0), yr)
            objs.append(Obj([_arch_wall(A, B, 'x', side=side)], closed=False, layer=2, anchor=((xa + xb) / 2, yr, 12.0)))
    for (xr, ys) in lines_y:
        side = 1.0 if cam.pos[0] > xr else -1.0
        for ya, yb in zip(ys[:-1], ys[1:]):
            mid = np.array([xr, (ya + yb) / 2, 12.0])
            if cam.depth(mid) < -6 or np.hypot(xr - cxy[0], mid[1] - cxy[1]) > rng_far + 8:
                continue
            A = (xr, ya - (PS if ya == y0 else 0.0))
            B = (xr, yb + (PS if yb == y1 else 0.0))
            objs.append(Obj([_arch_wall(A, B, 'y', side=side)], closed=False, layer=2, anchor=(xr, (ya + yb) / 2, 12.0)))
    # kubbe etekleri ve kubbeler
    for bi, (cx, cy) in enumerate(BAYS):
        P = np.array([cx, cy, Z_RING + 2.0])
        if cam.depth(P) < -8 or np.hypot(cx - cxy[0], cy - cxy[1]) > rng_far + 12:
            continue
        hx, hy = 13.8 / 2, 13.75 / 2
        objs.append(Obj(_ceil_ring(cx, cy, hx, hy), closed=False, sort=False, layer=1, anchor=(cx, cy, Z_RING)))
        objs.append(dome_in(cx, cy, open_top=(bi == OPEN_BAY and oculus), paint=paint))
    return objs


def minber(grow=1.0, emit=0.0):
    """Ceviz minber (mihrabın sağında, yani batısında; merdiveni kuzeye iner)."""
    return _ez_minber(x=-3.0, y_back=HALL[2] + 0.4, L=5.6, grow=grow, emit=emit)


def minber_cap(cam, grow=1.0, emit=0.0):
    return _ez_minber_cap(cam, x=-3.0, y_back=HALL[2] + 0.4, grow=grow, emit=emit)


# ---------- kesit: duvarlar kesik, ayaklar ve kemerler, saydam kubbeler ----------
def ghost_domes(a=0.3, hl=None, col=(0.98, 0.92, 0.80)):
    hl = hl or {}
    objs = []
    colv = np.asarray(col)
    for bi, (cx, cy) in enumerate(BAYS):
        fs = []
        nlat, nlon = 3, 14
        lat = np.linspace(0, math.pi / 2, nlat + 1)
        lon = np.linspace(0, 2 * math.pi, nlon + 1)
        e = hl.get(bi, 0.0)
        for i in range(nlat):
            for j in range(nlon):
                pts = []
                for (la, lo) in ((lat[i], lon[j]), (lat[i], lon[j + 1]), (lat[i + 1], lon[j + 1]), (lat[i + 1], lon[j])):
                    rr = R_IN * math.cos(la)
                    pts.append((cx + rr * math.cos(lo), cy + rr * math.sin(lo), Z_RING + RISE_IN * math.sin(la)))
                fs.append(Face(pts, colv * (1 - 0.3 * e) + WARM * 0.3 * e, ink=[0, 1], inkw=0.3, two=True, alpha=min(1.0, a + 0.4 * e),
                               emit=0.35 + 0.4 * e))
        objs.append(Obj(fs, closed=False, sort=True, layer=5, anchor=(cx, cy, Z_RING + 2.5)))
    return objs


def cutaway(cam, cut=6.0, dome_a=0.3, pier_hl=None, dome_hl=None, arch_a=1.0, floor_glow=0.0):
    x0, x1, y0, y1 = HALL
    t = 1.8
    objs = []
    fl = np.clip(np.array([0.60, 0.20, 0.16]) + floor_glow * np.array([0.3, 0.3, 0.2]), 0, 1)
    o = np.zeros(3)
    objs.append(Obj([Face([(x0, y0, 0.04), (x1, y0, 0.04), (x1, y1, 0.04), (x0, y1, 0.04)], fl,
                          mat=(carpet_fn(), o, np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=3)], closed=False, layer=1, sort=False))
    wf = facade_fn(lit=0.0)
    for (ax, ay, bx, by) in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)):
        fs = _box_walls(ax, ay, bx, by, 0, cut, wf, STONE)
        fs[-1].col = STONE_D
        objs.append(Obj(fs, closed=True, layer=2))
    pier_hl = pier_hl or {}
    for k, (px, py) in enumerate(PIERS):
        h = pier_hl.get(k, 0.0)
        col = PLASTER * (1 - 0.5 * h) + np.array([1.0, 0.78, 0.38]) * 0.5 * h
        fs = prism(_rect(px - PS, px + PS, py - PS, py + PS), 0, Z_SPRING, col, inkw=0.6, emit=0.5 * h)
        objs.append(Obj(fs, closed=True, sort=True, layer=3, anchor=(px, py, 4.0)))
    if arch_a > 0.01:
        for j in (1, 2, 3):
            xs = [x0 + t] + [BX[i] for i in (1, 2, 3, 4)] + [x1 - t]
            for xa, xb in zip(xs[:-1], xs[1:]):
                objs.append(Obj([_arch_wall((xa - (PS if xa == x0 + t else 0), BY[j]), (xb + (PS if xb == x1 - t else 0), BY[j]), 'x',
                                            ztop=Z_SPRING + 6.2, alpha=arch_a)], closed=False, layer=3, anchor=((xa + xb) / 2, BY[j], 12.0)))
        for i in (1, 2, 3, 4):
            ys = [y0 + t] + [BY[j] for j in (1, 2, 3)] + [y1 - t]
            for ya, yb in zip(ys[:-1], ys[1:]):
                objs.append(Obj([_arch_wall((BX[i], ya - (PS if ya == y0 + t else 0)), (BX[i], yb + (PS if yb == y1 - t else 0)), 'y',
                                            ztop=Z_SPRING + 6.2, alpha=arch_a)], closed=False, layer=3, anchor=(BX[i], (ya + yb) / 2, 12.0)))
    if dome_a > 0.01:
        objs += ghost_domes(dome_a, hl=dome_hl)
    return objs


# ---------- şehir: kiremit damlı evler, çınar ve kavaklar ----------
AVOID = [(-52.0, 52.0, -44.0, 46.0), (-44.0, 44.0, 74.0, 126.0), (-112.0, -58.0, -32.0, 22.0), (-96.0, -58.0, 36.0, 66.0),
         (-8.0, 8.0, 40.0, 80.0)]


def _free(x, y):
    for (a0, a1, b0, b1) in AVOID:
        if a0 - 4 < x < a1 + 4 and b0 - 4 < y < b1 + 4:
            return False
    return True


_RC = np.random.default_rng(1399)
HOUSES = []
while len(HOUSES) < 950:
    a = _RC.uniform(0, 2 * math.pi)
    rr = 60.0 + 560.0 * _RC.uniform(0, 1) ** 0.8
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if not _free(x, y):
        continue
    HOUSES.append((x, y, _RC.uniform(8, 14), _RC.uniform(7, 11), _RC.uniform(5.5, 10.0), _RC.uniform(-14, 14) + (0 if _RC.uniform() < 0.5 else 90),
                   int(_RC.integers(0, 1000))))
TREES = []
while len(TREES) < 380:
    a = _RC.uniform(0, 2 * math.pi)
    rr = 60.0 + 560.0 * math.sqrt(_RC.uniform(0, 1))
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if not _free(x, y):
        continue
    TREES.append((x, y, _RC.uniform(10, 18), int(_RC.integers(0, 1000)), _RC.uniform() < 0.35))
# meydandaki çınarlar
for (x, y) in ((-46, -36), (-46, 0), (46, -36), (46, 0), (-46, 36), (46, 36), (-20, 40), (20, 40)):
    TREES.append((float(x), float(y), 16.0, int(abs(x * 7 + y)), False))


def _avoided(x, y, avoid):
    for (a0, a1, b0, b1) in avoid or ():
        if a0 < x < a1 and b0 < y < b1:
            return True
    return False


def city(cam, far=650.0, near=0.0, margin=320, avoid=None, lit=0.0):
    from scenes_v01 import visible
    objs = []
    cp = cam.pos
    for (x, y, w, d, h, rot, seed) in HOUSES:
        dd = math.hypot(x - cp[0], y - cp[1])
        if dd > far or dd < near or _avoided(x, y, avoid):
            continue
        if visible(cam, (x, y, h / 2), margin):
            o = tiled_house(x, y, w, d, h, rot, HOUSE_COLS[seed % 5], seed=seed)
            if lit > 0 and seed % 3 == 0:
                for f in o.faces[:4]:
                    f.emit = 0.25 * lit
            objs.append(o)
    for (x, y, h, seed, pop) in TREES:
        dd = math.hypot(x - cp[0], y - cp[1])
        if dd > far or dd < near or _avoided(x, y, avoid):
            continue
        if visible(cam, (x, y, h / 2), margin):
            objs.append(poplar(cam, x, y, h * 1.15, seed) if pop else round_tree(cam, x, y, h, seed))
    return objs


# ---------- zemin: şehir, taş meydan, bedestene giden çarşı yolu ----------
def ground(seed=11):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 6.0, seed) + 0.4 * vnoise(x, y, 1.3, seed + 3)
        town = np.array([0.72, 0.68, 0.58])[None] * (0.88 + 0.2 * n)[:, None]
        r = np.hypot(x, y)
        green = np.array([0.50, 0.58, 0.36])[None] * (0.9 + 0.16 * vnoise(x, y, 14.0, seed + 5))[:, None]
        m = np.clip((r - 600.0) / 200.0, 0, 1)
        alb = town * (1 - m)[:, None] + green * m[:, None]
        plaza = ((x > -52) & (x < 52) & (y > -44) & (y < 46)) | ((x > -8) & (x < 8) & (y > 40) & (y < 80)) | \
                ((x > -44) & (x < 44) & (y > 74) & (y < 126))
        pav = np.array([0.86, 0.83, 0.77])[None] * (0.94 + 0.06 * ((np.floor(x / 2.2) + np.floor(y / 2.2)) % 2))[:, None]
        return np.where(plaza[:, None], pav, alb)
    return Obj([Face([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], np.array([0.72, 0.68, 0.58]),
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0)
