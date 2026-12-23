# İsfahan: Meydân-ı Şâh ve Mescid-i Şâh (Mescid-i İmâm). Temsilî model.
# Bilgi: TDV İslâm Ansiklopedisi "Mescid-i Şâh" (yapımına 1612'de başlandı, 1630-31'de bitti; dört eyvanlı plan; meydana bakan
# 27,40 m taçkapı ve iki yanında yüksek minareler; meydanla kıble yönü farklı olduğu için iki eksen: taçkapı meydana, yapı kıbleye;
# küçük kubbeli dikdörtgen geçit; ortasında dikdörtgen havuz olan avlu, eyvan kapılarının yarısı yükseklikte iki katlı sivri kemerli
# revaklar; kare maksure, dış kubbe 54 m, iç kubbe 38 m, minareler 48 m; maksurenin yanlarında kıbleye dik iki nefli, üç taş ayak
# üstünde sekizer küçük kubbeli bölümler; yanlarda 1666-67 ve 1684 tarihli iki medrese; hemen bütün yüzeyler çinili; 1844
# depreminde güneydeki minareler eyvandan ayrıldı), "İsfahan" (meydan 512 × 159 m; Şeyh Lutfullah Camii; yedi katlı Âlî Kapu),
# "Şeyh Lutfullah Camii" (meydanın doğusunda, tek kubbeli, minaresiz, harimi meydana göre çarpık; meydan kuzey-güney ekseninde),
# "Safevîler" (meydan çevresinde dükkânlar; Âlî Kapu'nun yüksek balkonu).
# Çiniler soyut bitki ve dal kıvrımları; kitâbe düz şerit üstünde kartuş ve rozet: yazı ve yazı taklidi yok. Kişi çizilmez.
# Eksen: x doğu, y kuzey, z yukarı. Meydanın ortası (0, 0). Kıble yönü ≈ 226° (İsfahan'dan Mekke'ye büyük daire).
import math

import numpy as np

from .geo import Face, Obj, nrm, prism
from .models import cylinder, dome, vnoise
from .registan import (LF, MARBLE, ROOF, SHADE, WHITE, WOOD, YEL, Portal, _block, _cl, _col, _face, _fr, arch_poly, arch_sd,
                       cface, disc, rev_face, roof_fn, rope, tree)

# ---------- renkler ----------
COBALT = np.array([0.11, 0.22, 0.54])
DEEP = np.array([0.07, 0.13, 0.36])
TURQ = np.array([0.20, 0.62, 0.72])
TURQ_L = np.array([0.56, 0.82, 0.84])
BUFF = np.array([0.86, 0.74, 0.55])
BUFF_D = np.array([0.72, 0.60, 0.44])
DOME_SF = np.array([0.20, 0.58, 0.72])
LUTF = np.array([0.84, 0.72, 0.56])
GOLD = np.array([0.84, 0.68, 0.30])
WATER = np.array([0.40, 0.60, 0.70])
STONE = np.array([0.82, 0.78, 0.70])
MEY_G = np.array([0.84, 0.77, 0.62])
EARTH = np.array([0.78, 0.70, 0.55])
HOUSE_COLS = [np.array([0.86, 0.77, 0.60]), np.array([0.80, 0.70, 0.54]), np.array([0.88, 0.81, 0.66]), np.array([0.76, 0.66, 0.50])]
LEAF = np.array([0.38, 0.50, 0.28])
WARM = np.array([1.0, 0.80, 0.46])

QIBLA = 226.0
_qr = math.radians(QIBLA)
ED = (math.sin(_qr), math.cos(_qr))                                   # kıbleye
ES = (math.sin(_qr + math.pi / 2), math.cos(_qr + math.pi / 2))       # kıbleye bakınca sağ
O_M = (-28.6, -310.0)                                                 # kuzey eyvanının avluya bakan yüzü
MLF = LF(O_M[0], O_M[1], ES, ED)

MEY = (-79.5, 79.5, -256.0, 256.0)
ARC_D, ARC_H = 14.0, 12.0

# Avlu ve bloklar (cami çerçevesi: s sağa, d kıbleye)
CS, C1 = 30.0, 66.0            # avlu yarı genişliği, uzunluğu (d 0..66)
BW = 12.0                      # revak bloklarının derinliği
HC = 13.5                      # avlu revakları (eyvan kapılarının yarısı kadar)
DK0, DK1 = 76.0, 104.0         # maksure ve kışlık bölümler
QX = (-14.0, 14.0)             # maksure (kare)

# taçkapı (meydan) ve geçit
TP_W, TP_H = 26.0, 27.4
TP_Y = -256.0
VEST = (-9.0, 9.0, -282.0, -261.0)

# kaplama (çini) yayılması: None ya da (merkez, yarıçap, yumuşaklık)
COVER = {'on': None}
GLOW = {'kitabe': 0.0}


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _brick(u, v, n, col=BUFF, seed=0):
    row = np.floor(v / 0.22)
    c = _col(col, n) * (0.93 + 0.07 * vnoise(u, v, 0.45, seed))[:, None]
    jt = (_fr(v / 0.22) < 0.11) | (_fr(u / 0.44 + 0.5 * row) < 0.05)
    return np.where(jt[:, None], c * 0.86, c)


def _cov(c, P, u, v):
    """Kaplama yayılması: merkezden uzaktaki noktalar henüz çıplak tuğla."""
    cv = COVER['on']
    if cv is None or P is None:
        return c
    (cx, cy, cz), rad, soft = cv
    dd = np.sqrt((P[:, 0] - cx) ** 2 + (P[:, 1] - cy) ** 2 + (P[:, 2] - cz) ** 2)
    jit = 2.4 * vnoise(P[:, 0] + P[:, 2], P[:, 1] - P[:, 2], 2.2, 11)
    m = smooth(rad + soft, rad - soft, dd + jit)
    b = _brick(u, v, len(u))
    return c * m[:, None] + b * (1 - m[:, None])


# ---------- çini desenleri (soyut) ----------
def arab(u, v, cell, ground=COBALT, vine=TURQ, flower=WHITE, acc=YEL):
    """Bitki ve dal kıvrımları: kaydırmalı sıralarda rozet, çevresinde dal halkası ve yapraklar, köşelerde küçük baklava."""
    n = len(u)
    gy = v / cell
    row = np.floor(gy)
    gx = u / cell + 0.5 * (row % 2)
    fx = _fr(gx) - 0.5
    fy = _fr(gy) - 0.5
    r = np.hypot(fx, fy)
    th = np.arctan2(fy, fx)
    c = _col(ground, n)
    ring = np.abs(r - (0.36 + 0.025 * np.sin(4 * th))) < 0.03
    c = np.where(ring[:, None], vine[None], c)
    lf = np.zeros(n, bool)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        lx, ly = fx - 0.36 * math.cos(a), fy - 0.36 * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        pu = lx * tx + ly * ty
        pv = lx * math.cos(a) + ly * math.sin(a)
        lf |= (pu / 0.10) ** 2 + (pv / 0.045) ** 2 < 1.0
    c = np.where(lf[:, None], (vine * 0.55 + flower * 0.45)[None], c)
    pet = r < 0.19 * (0.60 + 0.40 * np.abs(np.cos(4 * th)))
    c = np.where(pet[:, None], flower[None], c)
    c = np.where((r < 0.06)[:, None], acc[None], c)
    dia = (np.abs(fx) + np.abs(fy)) > 0.86
    c = np.where(dia[:, None], acc[None], c)
    return c


def kband(u, v, v0, h, glow=0.0):
    """Kitâbe şeridi: koyu zemin üstünde beyaz çerçeveli kartuşlar ve aralarda rozet (yazı yok)."""
    n = len(u)
    y = (v - v0) / h - 0.5
    p = 2.6 * h
    x = _fr(u / p) - 0.5
    c = _col(DEEP, n)
    lens = (np.abs(x) / 0.34) ** 2 + (np.abs(y) / 0.36) ** 2
    c = np.where((lens < 1.0)[:, None], (TURQ * 0.35 + DEEP * 0.65)[None], c)
    c = np.where((np.abs(lens - 1.0) < 0.12)[:, None], WHITE[None], c)
    ro = np.hypot((np.abs(x) - 0.5) * p / h, y)
    c = np.where((ro < 0.22)[:, None], YEL[None], c)
    c = np.where((ro < 0.09)[:, None], WHITE[None], c)
    edge = np.abs(y) > 0.44
    c = np.where(edge[:, None], WHITE[None] * 0.95, c)
    if glow > 0.01:
        c = c * (1 - 0.35 * glow) + np.array([1.0, 0.90, 0.62])[None] * 0.35 * glow
    return c


def muq(u, v, zs, top, seed=0):
    """Mukarnas: kademeli küçük kemerli hücreler (yukarı doğru daralır, hücre içi gölgeli)."""
    n = len(u)
    k = np.floor(np.maximum(v - zs, 0.0) / 1.05)
    w = 1.7 * np.maximum(0.45, 1.0 - 0.06 * k)
    gx = u / w + 0.5 * (k % 2)
    ci = np.floor(gx)
    lx = _fr(gx) - 0.5
    ly = _fr(np.maximum(v - zs, 0.0) / 1.05)
    pal = np.stack([COBALT, TURQ, WHITE * 0.92, COBALT * 1.15, YEL * 0.9])
    idx = ((k + ci) % 5).astype(int)
    base = pal[idx]
    cellh = 0.30 + 0.62 * (1 - np.clip(np.abs(2 * lx), 0, 1) ** 1.6)
    inn = ly < cellh
    sh = (0.55 + 0.45 * (1 - ly / np.maximum(cellh, 1e-3)))
    c = np.where(inn[:, None], base * sh[:, None], _col(WHITE * 0.85, n))
    rim = inn & ((cellh - ly) < 0.07)
    c = np.where(rim[:, None], WHITE[None], c)
    c = np.where((v < zs)[:, None], arab(u, v, 1.1), c)
    return c


# ---------- yüzey dokuları ----------
def pishtaq_fn(W, H, hw, zs, hr, seed=0, crack=0.0, kit=True):
    """Taçkapı / eyvan ön yüzü: bordür, kitâbe şeridi (kemerin üç yanında), köşelikler, yan panolar, mermer süpürgelik."""
    za = zs + hr
    bo = 1.2
    kb0 = H - bo - 2.1

    def fn(u, v, P):
        n = len(u)
        x = u - W / 2
        ad = arch_sd(x, v, 0.0, hw, zs, hr)
        edge = np.minimum(np.minimum(u, W - u), H - v)
        inb = edge < bo
        c = arab(u, v, 1.25)
        pan = (~inb) & (np.abs(x) > hw + 0.9) & (v < zs + 0.6)
        px = np.abs(x) - (hw + 0.9)
        pw = W / 2 - bo - hw - 0.9 - (1.6 if kit else 0.0)
        inner = pan & (px > 0.3) & (px < pw - 0.3) & (v > 2.4) & (v < zs + 0.2)
        c = np.where(pan[:, None], arab(u, v, 0.8, ground=DEEP, vine=TURQ_L, flower=WHITE, acc=YEL), c)
        fr = pan & ~inner & ((np.abs(px - 0.3) < 0.07) | (np.abs(px - pw + 0.3) < 0.07) | (np.abs(v - 2.4) < 0.07))
        c = np.where(fr[:, None], _col(WHITE, n), c)
        sp = (~inb) & (ad <= -0.7) & (v >= zs - 0.3) & ~pan
        c = np.where(sp[:, None], arab(u - W / 2, v - za, 1.5, ground=COBALT, vine=TURQ, flower=WHITE, acc=YEL), c)
        ab = (ad < 0) & (ad > -0.7)
        c = np.where(ab[:, None], rope(u, v, 0.36, TURQ, WHITE), c)
        c = np.where((ab & (ad > -0.12))[:, None], _col(WHITE, n), c)
        if kit:
            kt = (~inb) & (v > kb0) & (v < kb0 + 1.9)
            ks = (~inb) & (np.abs(np.abs(x) - (W / 2 - bo - 0.95)) < 0.95) & (v > 2.4) & (v < kb0)
            c = np.where(kt[:, None], kband(u, v, kb0, 1.9, GLOW['kitabe']), c)
            c = np.where(ks[:, None], kband(v, np.abs(x), W / 2 - bo - 1.9, 1.9, GLOW['kitabe']), c)
        bd = inb & (edge > 0.2)
        c = np.where(bd[:, None], rope(u + v, v - u, 0.5, TURQ, COBALT), c)
        c = np.where((inb & (edge <= 0.2))[:, None], _col(BUFF, n), c)
        c = np.where((np.abs(edge - bo) < 0.1)[:, None], _col(WHITE, n), c)
        dado = v < 2.2
        c = np.where(dado[:, None], _col(MARBLE, n) * (0.95 + 0.05 * (_fr(u / 1.4) > 0.03))[:, None], c)
        c = _cov(c, P, u, v)
        if crack > 0.01:
            m = np.zeros(n, bool)
            for k, u0 in enumerate((1.6, W - 1.6, W * 0.36)):
                vt = H - crack * H * (0.62 if k < 2 else 0.35)
                pu = u0 + 0.55 * np.sin(v * 1.3 + k * 2.1) + 0.22 * np.sin(v * 4.3 + k)
                m |= (np.abs(u - pu) < 0.13) & (v > vt)
            c = np.where(m[:, None], SHADE[None] * 0.8, c)
        return c
    return fn


def recess_fn(kind, depth_ref=8.0, W=0.0, door_w=0.0, zs=10.0, top=20.0, lit=0.0, seed=0):
    """Niş ve eyvan içi: yan duvarlar (içeri doğru kararır), arka duvar (kapı ve kafesli pencere), mukarnas tonoz."""
    def fn(u, v, P):
        n = len(u)
        if kind == 'back':
            x = u - W / 2
            c = arab(u, v, 0.9, ground=COBALT * 0.92)
            dw = door_w / 2
            dz = 2.2 * dw + 1.4
            door = arch_sd(x, v, 0.0, dw, dz - dw * 1.2, dw * 1.2) > 0
            frame = (arch_sd(x, v, 0.0, dw + 0.4, dz - dw * 1.2, dw * 1.2 + 0.4) > 0) & ~door
            c = np.where(frame[:, None], rope(u, v, 0.3, TURQ, WHITE), c)
            c = np.where(door[:, None], _col(WOOD, n) * (0.8 + 0.2 * (_fr(x / 0.3) > 0.12))[:, None], c)
            win = (np.abs(x) < dw * 0.9) & (v > dz + 1.0) & (v < dz + 3.4)
            lat = win & ((_fr((x + v) / 0.3) < 0.22) | (_fr((x - v) / 0.3) < 0.22))
            c = np.where(win[:, None], _col(np.array([0.22, 0.22, 0.24]), n), c)
            c = np.where(lat[:, None], _col(WHITE * 0.8, n), c)
            c = np.where((v < 1.8)[:, None], _col(MARBLE, n), c)
            k = 0.66
            em = np.where(win & ~lat, lit * 0.8, 0.0) + np.where(door, lit * 0.3, 0.0)
        elif kind == 'vault':
            c = muq(u, v, zs, top, seed)
            k = 0.78
            em = np.zeros(n)
        else:
            c = arab(u, v, 0.9)
            c = np.where((v < 1.8)[:, None], _col(MARBLE, n), c)
            k = np.clip(1.0 - 0.40 * u / max(depth_ref, 1e-3), 0.56, 1.0)
            em = np.zeros(n)
        c = _cov(c, P, u, v)
        c = c * (k[:, None] if np.ndim(k) else k)
        if lit > 0.01:
            return np.where((em > 0)[:, None], WARM[None] * np.ones((n, 1)), c), em
        return c
    return fn


def arcade_fn(W, H, nb, zsplit, lit=0.0, seed=0):
    """Avlu revakı: iki katta sivri kemerli nişler, aralarda çini, üstte kitâbe şeridi, mermer süpürgelik."""
    bw = W / nb
    rows = ((0.0, zsplit - 0.5, True), (zsplit + 0.5, H - 2.4, False))

    def fn(u, v, P):
        n = len(u)
        k = np.floor(u / bw)
        lx = u - (k + 0.5) * bw
        c = arab(u, v, 0.95)
        em = np.zeros(n)
        for (z0, z1, low) in rows:
            hwn = bw * 0.34
            zsn = z0 + (z1 - z0) * 0.56
            hrn = (z1 - z0) * 0.40
            ad = arch_sd(lx, v, 0.0, hwn, zsn, hrn)
            band = (ad < 0) & (ad > -0.22) & (v > z0) & (v < z1)
            c = np.where(band[:, None], rope(u, v, 0.32, TURQ, WHITE), c)
            ins = (ad >= 0) & (v > z0)
            depth = np.clip((v - z0) / (zsn + hrn - z0), 0, 1)
            back = arab(u * 1.3, v * 1.3, 0.8, ground=COBALT * 0.55, vine=TURQ * 0.6, flower=WHITE * 0.55, acc=YEL * 0.55)
            c = np.where(ins[:, None], back * (0.72 - 0.25 * depth)[:, None], c)
            if low:
                door = ins & (np.abs(lx) < hwn * 0.42) & (v < z0 + (zsn - z0) * 0.72)
                c = np.where(door[:, None], _col(WOOD * 0.8, n), c)
                em = np.where(door, lit * 0.5, em)
        fz = (v > H - 2.2) & (v < H - 0.6)
        c = np.where(fz[:, None], kband(u, v, H - 2.2, 1.6), c)
        c = np.where((v >= H - 0.6)[:, None], _col(BUFF, n), c)
        c = np.where((v < 1.0)[:, None], _col(MARBLE, n), c)
        c = _cov(c, P, u, v)
        if lit > 0.01:
            return np.where((em > 0)[:, None], WARM[None] * np.ones((n, 1)), c), em
        return c
    return fn


def bazaar_fn(W, H, lit=0.0, seed=0):
    """Meydan çevresindeki iki katlı çarşı: altta dükkân kemerleri, üstte kemerli sofalar, köşeliklerde küçük çini."""
    bw = 6.4
    zsplit = H * 0.5

    def fn(u, v, P):
        n = len(u)
        k = np.floor(u / bw)
        lx = u - (k + 0.5) * bw
        c = _brick(u, v, n, BUFF, seed)
        em = np.zeros(n)
        for (z0, z1, low) in ((0.0, zsplit - 0.4, True), (zsplit + 0.4, H - 1.4, False)):
            hwn = bw * 0.33
            zsn = z0 + (z1 - z0) * 0.55
            hrn = (z1 - z0) * 0.40
            ad = arch_sd(lx, v, 0.0, hwn, zsn, hrn)
            ins = (ad >= 0) & (v > z0)
            fr = (ad < 0) & (ad > -0.2) & (v > z0)
            c = np.where(fr[:, None], _col(BUFF_D, n), c)
            sp = (ad < -0.45) & (v > zsn) & (v < z1) & (np.abs(lx) > hwn * 0.55)
            rr = np.hypot(np.abs(lx) - hwn * 1.18, v - (zsn + hrn * 0.55))
            c = np.where((sp & (rr < 0.42))[:, None], _col(TURQ, n), c)
            c = np.where((sp & (rr < 0.16))[:, None], _col(WHITE, n), c)
            dark = SHADE * (1.5 if low else 1.9)
            c = np.where(ins[:, None], dark[None] * (0.9 + 0.2 * (_fr(lx / 0.9) > 0.5))[:, None], c)
            if low:
                em = np.where(ins & (v < z0 + 2.6), lit * 0.55, em)
            else:
                em = np.where(ins, lit * 0.25, em)
        c = np.where(((v > H - 1.2) & (v < H - 0.55))[:, None], _col(TURQ * 0.9, n), c)
        if lit > 0.01:
            return np.where((em > 0)[:, None], WARM[None] * np.ones((n, 1)), c), em
        return c
    return fn


def plain_fn(W, H, nb=0, seed=0):
    def fn(u, v, P):
        n = len(u)
        c = _brick(u, v, n, BUFF, seed)
        if nb > 0:
            bw = W / nb
            lx = u - (np.floor(u / bw) + 0.5) * bw
            ad = arch_sd(lx, v, 0.0, bw * 0.24, H * 0.52, bw * 0.22)
            c = np.where(((ad > 0) & (v > H * 0.22))[:, None], c * 0.66, c)
        fz = (v > H - 1.7) & (v < H - 0.6)
        c = np.where(fz[:, None], arab(u, v, 0.55), c)
        return c
    return fn


def storeys_fn(W, H, rows=7, lit=0.0):
    """Âlî Kapu'nun kat kat kemerli pencereleri."""
    def fn(u, v, P):
        n = len(u)
        c = _brick(u, v, n, BUFF, 4)
        hh = H / rows
        k = np.floor(v / hh)
        ly = v - k * hh
        lx = _fr(u / 4.2) - 0.5
        win = (np.abs(lx) < 0.20) & (ly > hh * 0.25) & (ly < hh * 0.85) & (k >= 1)
        tip = (np.abs(lx) < 0.20 * (1 - (ly - hh * 0.72) / (hh * 0.13))) & (ly >= hh * 0.72)
        win = win & ((ly < hh * 0.72) | tip)
        c = np.where(win[:, None], SHADE[None] * 1.6, c)
        c = np.where((np.abs(ly - hh * 0.06) < 0.12)[:, None], c * 0.85, c)
        if lit > 0.01:
            return np.where(win[:, None], WARM[None] * np.ones((n, 1)), c), np.where(win, lit * 0.7, 0.0)
        return c
    return fn


def court_fn(seed=0, col=STONE):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        a = (x - O_M[0]) * ES[0] + (y - O_M[1]) * ES[1]
        b = (x - O_M[0]) * ED[0] + (y - O_M[1]) * ED[1]
        nz = vnoise(x, y, 1.5, seed)
        c = col[None] * (0.90 + 0.10 * nz)[:, None]
        bd = np.clip((0.5 - np.maximum(np.abs(_fr(a / 2.4) - 0.5), np.abs(_fr(b / 2.4) - 0.5))) / 0.05, 0, 1)
        return c * (0.88 + 0.12 * bd)[:, None]
    return fn


# ---------- dönel yüzey dokuları ----------
def dome_tex(cx, cy, R, col=DOME_SF, vine=YEL, flower=WHITE, acc=YEL, cell=2.4, z0=0.0):
    def tex(phi, z, nx):
        n = len(z)
        u = phi * R
        c = arab(u, z, cell, ground=col, vine=vine, flower=flower, acc=acc)
        c = np.where((z < z0 + 1.1)[:, None], _col(COBALT, n), c)
        c = np.where((np.abs(z - z0 - 1.1) < 0.14)[:, None], _col(WHITE, n), c)
        P = np.stack([np.full(n, cx), np.full(n, cy), z], 1)
        return _cov(c, P, u, z)
    return tex


def drum_tex(cx, cy, R, z0, z1, nwin=16):
    def tex(phi, z, nx):
        n = len(z)
        u = phi * R
        s = phi / (2 * math.pi) * nwin
        lx = (_fr(s) - 0.5) * (2 * math.pi * R / nwin)
        c = arab(u, z, 0.9)
        hh = z1 - z0
        zs_, hr_ = z0 + hh * 0.42, hh * 0.26
        ad = arch_sd(lx, z, 0.0, 0.85, zs_, hr_)
        win = (ad > 0) & (z > z0 + hh * 0.12)
        c = np.where(win[:, None], SHADE[None] * 1.3, c)
        c = np.where(((ad < 0) & (ad > -0.22) & (z > z0 + hh * 0.12))[:, None], TURQ[None], c)
        kb = z > z1 - hh * 0.26
        c = np.where(kb[:, None], kband(u, z, z1 - hh * 0.26, hh * 0.22), c)
        P = np.stack([np.full(n, cx), np.full(n, cy), z], 1)
        return _cov(c, P, u, z)
    return tex


def minaret_tex(cx, cy, R):
    def tex(phi, z, nx):
        n = len(z)
        u = phi * R
        s = phi / (2 * math.pi) * 10.0
        a = _fr(s + z / 1.4)
        b = _fr(s - z / 1.4)
        c = _col(COBALT, n)
        ln = (np.minimum(a, 1 - a) < 0.07) | (np.minimum(b, 1 - b) < 0.07)
        c = np.where(ln[:, None], TURQ[None], c)
        ctr = (np.abs(a - 0.5) < 0.13) & (np.abs(b - 0.5) < 0.13)
        c = np.where(ctr[:, None], YEL[None], c)
        dot = (np.abs(a - 0.5) < 0.05) & (np.abs(b - 0.5) < 0.05)
        c = np.where(dot[:, None], WHITE[None], c)
        P = np.stack([np.full(n, cx), np.full(n, cy), z], 1)
        return _cov(c, P, u, z)
    return tex


def band_tex(cx, cy, R, z0, h):
    def tex(phi, z, nx):
        return kband(phi * R, z, z0, h)
    return tex


def muq_tex(phi, z, nx):
    n = len(z)
    s = phi / (2 * math.pi) * 22.0
    lx = _fr(s) - 0.5
    ly = _fr(z / 0.5)
    c = _col(WHITE * 0.9, n)
    cell = ly < 0.35 + 0.55 * (1 - np.abs(2 * lx) ** 1.5)
    pal = np.stack([COBALT, TURQ, YEL * 0.9])
    idx = (np.floor(s) + np.floor(z / 0.5)).astype(int) % 3
    c = np.where(cell[:, None], pal[idx] * (0.6 + 0.4 * (1 - ly))[:, None], c)
    return c


def lattice_tex(phi, z, nx):
    n = len(z)
    s = phi / (2 * math.pi) * 8.0
    lx = _fr(s) - 0.5
    c = _col(WOOD * 1.1, n)
    op = (np.abs(lx) < 0.33)
    lat = op & ((_fr((lx * 3 + z) / 0.35) < 0.3) | (_fr((lx * 3 - z) / 0.35) < 0.3))
    c = np.where((op & ~lat)[:, None], SHADE[None] * 1.4, c)
    return c


# ---------- minare ----------
def minaret(cam, x, y, z0, R0, R1, H, grow=1.0, split=None):
    """Safevî minaresi: çinili gövde, kitâbe şeridi, mukarnaslı şerefe, kafesli köşk ve küçük kubbe.
    split: bu yükseklikten aşağısı ayrı Obj (önündeki taçkapıdan önce çizilsin). Dönüş: (alt, üst)."""
    if grow <= 0.01:
        return [], []
    top = z0 + H
    Ht = z0 + (H) * grow
    zb = top - 6.2
    lo, hi = [], []
    zcut = z0 if split is None else min(max(split, z0), zb)

    def shaft(za, zb_):
        zs = np.linspace(za, zb_, 4)
        rs = R0 + (R1 - R0) * (zs - z0) / H
        return rev_face(cam, (x, y), zs, rs, minaret_tex(x, y, R0), COBALT, inkw=0.6)
    if zcut > z0 + 0.1:
        lo.append(Obj([shaft(z0, min(zcut, Ht))], closed=False, sort=False, anchor=(x, y, (z0 + zcut) / 2), name='min_lo'))
    if Ht <= zcut + 0.05:
        return lo, hi
    zt = min(Ht, zb)
    fs = [shaft(zcut, zt)]
    if Ht > zb - 2.2:
        kz = zb - 2.2
        fs.append(rev_face(cam, (x, y), np.array([kz, min(zb, Ht)]), np.array([R1 * 1.01, R1 * 1.01]), band_tex(x, y, R1, kz, 2.2),
                           DEEP, inkw=0.5))
    if Ht >= zb + 0.05:
        Rc = R1 * 1.45
        zc = np.array([zb, zb + 0.6, zb + 1.4])
        fs.append(rev_face(cam, (x, y), zc, np.array([R1 * 1.02, Rc * 0.9, Rc]), muq_tex, WHITE, inkw=0.5))
        fs.append(disc((x, y), zb + 1.4, Rc, BUFF * 1.02))
        if Ht >= zb + 1.6:
            zl = np.array([zb + 1.4, zb + 4.0])
            fs.append(rev_face(cam, (x, y), zl, np.array([R1 * 0.85, R1 * 0.85]), lattice_tex, WOOD, inkw=0.5))
            fs.append(rev_face(cam, (x, y), np.array([zb + 4.0, zb + 4.45]), np.array([R1 * 1.05, R1 * 1.05]), muq_tex, WHITE, inkw=0.4))
            if Ht >= zb + 4.4:
                fs.append(dome(cam, (x, y, zb + 4.45), R1 * 0.95, DOME_SF, hr=1.15, point=0.35))
                fs.append(cylinder(cam, (x, y, 0), 0.07, zb + 4.4 + R1 * 1.1, top + 0.4, GOLD, inkw=0.3))
    hi.append(Obj(fs, closed=False, sort=False, anchor=(x, y, (zcut + zt) / 2), name='min_hi'))
    return lo, hi


def bulb_dome(cam, c, z0, R, Hd, col=DOME_SF, grow=1.0, finial=2.2, tex=None, bulge=0.10):
    """Kasnak üstünde şişkin, sivri uçlu kubbe (dış kabuk)."""
    if grow <= 0.01:
        return []
    x, y = c
    t = np.linspace(0, 1, 14)
    r = R * (1.0 + bulge * np.sin(np.pi * np.clip(t * 1.5, 0, 1))) * np.cos(t * np.pi / 2) ** 0.82
    r[-1] = 0.0
    zz = z0 + Hd * grow * (np.sin(t * np.pi / 2) ** 0.95 + 0.10 * t ** 8) / 1.10
    tx = tex if tex is not None else dome_tex(x, y, R, col, z0=z0)
    fs = [rev_face(cam, (x, y), zz, r, tx, col, inkw=0.7)]
    if grow > 0.97 and finial > 0:
        fs.append(cylinder(cam, (x, y, 0), 0.10, zz[-1] - 0.2, zz[-1] + finial, GOLD, inkw=0.3))
        fs.append(dome(cam, (x, y, zz[-1] + finial * 0.45), 0.45, GOLD, hr=1.0, point=0.0))
    return [Obj(fs, closed=False, sort=False, anchor=(x, y, z0 + Hd * 0.4), name='dome')]


# ---------- taçkapılar ----------
class SPortal(Portal):
    """Safevî taçkapısı / eyvanı: çinili ön yüz, kitâbe şeridi, mukarnas tonoz."""

    def __init__(self, *a, crack=0.0, kit=True, **kw):
        super().__init__(*a, **kw)
        self.crack, self.kit = crack, kit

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
        if Hg > 0.5:
            fl = [self.P(-hw, Dp, 0.02), self.P(hw, Dp, 0.02), self.P(hw, nb, 0.02), self.P(-hw, nb, 0.02)]
            out.append(cface(fl, STONE, up, clip3, mat=(court_fn(seed + 9), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])),
                             q=3))
            back = [self.P(x, nb, min(z, Hg)) for (x, z) in arch_poly(0.0, hw, 0.0, zs, hr, 10)]
            fnb = recess_fn('back', rec, 2 * hw, hw * 0.8, lit=lit, seed=seed)
            out.append(cface(back, WOOD, en3, clip3, mat=(fnb, np.array(self.P(-hw, nb, 0.0)), ex3, up), q=2))
            for sg in (-1, 1):
                zz = min(Hg, zs)
                pts = [self.P(sg * hw, Dp, 0.0), self.P(sg * hw, nb, 0.0), self.P(sg * hw, nb, zz), self.P(sg * hw, Dp, zz)]
                out.append(cface(pts, COBALT, -sg * ex3, clip3, mat=(recess_fn('side', rec, seed=seed + 1), np.array(self.P(sg * hw, Dp, 0.0)),
                                                                     -en3, up), q=2))
            if Hg > zs:
                arc = [(x, z) for (x, z) in arch_poly(0.0, hw, 0.0, zs, hr, 10)[2:]]
                fnv = recess_fn('vault', zs=zs, top=zs + hr, seed=seed + 2)
                for i in range(len(arc) - 1):
                    (x0, z0), (x1, z1) = arc[i], arc[i + 1]
                    if min(z0, z1) > Hg:
                        continue
                    z0, z1 = min(z0, Hg), min(z1, Hg)
                    pts = [self.P(x0, Dp, z0), self.P(x1, Dp, z1), self.P(x1, nb, z1), self.P(x0, nb, z0)]
                    cx_, cz_ = (x0 + x1) / 2, (z0 + z1) / 2
                    nin = -ex3 * cx_ - up * (cz_ - zs)
                    out.append(cface(pts, COBALT, nin, clip3, mat=(fnv, np.array(self.P(0.0, Dp, 0.0)), ex3, up), q=2))
        fsd = plain_fn(Dp + Tp, H, seed=seed + 4)
        for sg in (-1, 1):
            xs = sg * W / 2
            pts = [self.P(xs, Dp, 0.0), self.P(xs, 0.0, 0.0), self.P(xs, 0.0, min(rz, Hg)), self.P(xs, -Tp, min(rz, Hg)),
                   self.P(xs, -Tp, Hg), self.P(xs, Dp, Hg)]
            if Hg <= rz:
                pts = [self.P(xs, Dp, 0.0), self.P(xs, 0.0, 0.0), self.P(xs, 0.0, Hg), self.P(xs, Dp, Hg)]
            out.append(_face(pts, BUFF, sg * ex3, mat=(fsd, np.array(self.P(xs, -Tp, 0.0)), en3, up), inkw=0.7))
        if Hg > rz:
            pts = [self.P(-W / 2, -Tp, rz), self.P(W / 2, -Tp, rz), self.P(W / 2, -Tp, Hg), self.P(-W / 2, -Tp, Hg)]
            out.append(_face(pts, BUFF, -en3, mat=(plain_fn(W, H, seed=seed + 5), np.array(self.P(W / 2, -Tp, 0.0)), -ex3, up), inkw=0.7))
        top = [self.P(-W / 2, -Tp if Hg > rz else 0.0, Hg), self.P(W / 2, -Tp if Hg > rz else 0.0, Hg), self.P(W / 2, Dp, Hg),
               self.P(-W / 2, Dp, Hg)]
        out.append(_face(top, BUFF * 1.03, up, inkw=0.5))
        fnf = pishtaq_fn(W, H, hw, zs, hr, seed, self.crack, self.kit)
        mat = (fnf, np.array(self.P(-W / 2, Dp, 0.0)), ex3, up)
        zl = min(Hg, zs)
        out.append(_face([self.P(-W / 2, Dp, 0.0), self.P(-hw, Dp, 0.0), self.P(-hw, Dp, zl), self.P(-hw, Dp, Hg), self.P(-W / 2, Dp, Hg)],
                         BUFF, en3, mat=mat, ink=[1, 3, 4], inkw=0.8))
        out.append(_face([self.P(hw, Dp, 0.0), self.P(W / 2, Dp, 0.0), self.P(W / 2, Dp, Hg), self.P(hw, Dp, Hg), self.P(hw, Dp, zl)],
                         BUFF, en3, mat=mat, ink=[1, 2, 4], inkw=0.8))
        if Hg > zs:
            arc = arch_poly(0.0, hw, 0.0, zs, hr, 10)[2:][::-1]
            pts = [self.P(x, Dp, min(z, Hg)) for (x, z) in arc] + [self.P(hw, Dp, Hg), self.P(-hw, Dp, Hg)]
            k = len(arc)
            out.append(_face(pts, BUFF, en3, mat=mat, ink=list(range(k - 1)) + [k], inkw=0.8))
        return out


def gate_portal(crack=0.0):
    """Meydana bakan taçkapı (27,40 m)."""
    return SPortal((0.0, TP_Y), (0.0, 1.0), TP_W, TP_H, 6.6, 13.8, 8.4, 7.0, 3.0, 12.0, ARC_H, crack=crack, main=True)


def court_iwans(crack=0.0):
    mid = C1 / 2
    return {
        'north': SPortal(MLF.xy(0.0, 0.0), ED, 20.0, 27.0, 5.4, 13.2, 7.0, 1.6, 2.4, 8.0, HC),
        'west': SPortal(MLF.xy(CS, mid), (-ES[0], -ES[1]), 18.0, 24.0, 5.0, 11.6, 6.4, 1.5, 2.4, 9.0, HC),
        'east': SPortal(MLF.xy(-CS, mid), ES, 18.0, 24.0, 5.0, 11.6, 6.4, 1.5, 2.4, 9.0, HC),
        'qibla': SPortal(MLF.xy(0.0, C1), (-ED[0], -ED[1]), 26.0, 33.0, 7.4, 16.6, 9.4, 2.0, 3.0, 12.0, HC, crack=crack, main=True),
    }


QMIN = [(13.6, C1 + 4.0), (-13.6, C1 + 4.0)]          # kıble eyvanının iki minaresi (s, d)
GMIN = [(-11.3, TP_Y - 1.6), (11.3, TP_Y - 1.6)]       # taçkapının iki minaresi (x, y)


# ---------- çarşı halkası ve meydan yapıları ----------
AXF = LF(0.0, 0.0, (1.0, 0.0), (0.0, 1.0))


def bazaar_ring(lit=0.0):
    x0, x1, y0, y1 = MEY
    segs = [  # (s0, s1, d0, d1, meydana bakan yüz)
        (x0 - ARC_D, x0, y0, -55.0, 'right'), (x0 - ARC_D, x0, -15.0, y1, 'right'),
        (x1, x1 + ARC_D, y0, -46.0, 'left'), (x1, x1 + ARC_D, -24.0, y1, 'left'),
        (x0 - ARC_D, -12.0, y1, y1 + ARC_D, 'front'), (12.0, x1 + ARC_D, y1, y1 + ARC_D, 'front'),
        (x0 - ARC_D, -13.0, y0 - ARC_D, y0, 'back'), (13.0, x1 + ARC_D, y0 - ARC_D, y0, 'back'),
    ]
    out = []
    for i, (s0, s1, d0, d1, side) in enumerate(segs):
        L = (d1 - d0) if side in ('left', 'right') else (s1 - s0)
        fns = {k: (plain_fn(max(s1 - s0, d1 - d0), ARC_H, seed=i), BUFF) for k in ('front', 'back', 'left', 'right')}
        fns[side] = (bazaar_fn(L, ARC_H, lit, seed=i), BUFF)
        fs = _block(AXF, s0, s1, d0, d1, ARC_H, fns, seed=i)
        out.append(Obj(fs, closed=True, sort=True, anchor=((s0 + s1) / 2, (d0 + d1) / 2, ARC_H / 2), name='bazaar'))
    return out


def ali_kapu(cam, lit=0.0):
    up = np.array([0, 0, 1.0])
    res = []
    fs = _block(AXF, -93.5, -79.5, -52.0, -18.0, 13.0, {'front': (plain_fn(14, 13), BUFF), 'back': (plain_fn(14, 13), BUFF),
                                                        'right': (storeys_fn(34.0, 13.0, 2, lit), BUFF), 'left': None}, seed=7)
    res.append((Obj(fs, closed=True, sort=True, anchor=(-86.5, -35.0, 6.5), name='alikapu'), 0.0))
    fs = _block(AXF, -106.0, -90.0, -48.0, -22.0, 36.0, {'front': (storeys_fn(16.0, 36.0, 7, lit), BUFF),
                                                         'back': (storeys_fn(16.0, 36.0, 7, lit), BUFF),
                                                         'right': (storeys_fn(26.0, 36.0, 7, lit), BUFF),
                                                         'left': (storeys_fn(26.0, 36.0, 7, lit), BUFF)}, seed=8)
    res.append((Obj(fs, closed=True, sort=True, anchor=(-98.0, -35.0, 18.0), name='alikapu'), 0.0))
    cols = []
    for cx in (-89.0, -84.2, -79.8):
        for cy in np.linspace(-49.5, -20.5, 6):
            cols.append(cylinder(cam, (cx, float(cy), 0), 0.36, 13.0, 24.0, WOOD * 1.15, inkw=0.4))
    res.append((Obj(cols, closed=False, sort=True, anchor=(-84.0, -35.0, 18.0), name='talar'), 0.5))
    roof = [(-91.0, -52.5, 24.0), (-78.6, -52.5, 24.0), (-78.6, -17.5, 24.0), (-91.0, -17.5, 24.0)]
    fs = prism([(p[0], p[1]) for p in roof], 24.0, 25.0, WOOD * 1.2, inkw=0.6)
    res.append((Obj(fs, closed=True, sort=True, anchor=(-85.0, -35.0, 24.5), name='talar'), 1.0))
    fl = [(-90.0, -52.0, 13.05), (-79.5, -52.0, 13.05), (-79.5, -18.0, 13.05), (-90.0, -18.0, 13.05)]
    res.append((Obj([Face(fl, WOOD * 0.9, two=True, inkw=0.4)], closed=False, anchor=(-85.0, -35.0, 13.0), name='talar'), 0.2))
    del up
    return res


LUT_C = (113.0, -36.0)
LUT_ROT = math.radians(QIBLA - 180.0)


def lutfullah(cam, lit=0.0):
    res = []
    p = SPortal((MEY[1], -35.0), (-1.0, 0.0), 20.0, 19.5, 5.0, 9.4, 5.8, 1.5, 2.2, 5.5, ARC_H)
    res.append((Obj(p.faces(lit=lit, seed=31), closed=True, sort=False, anchor=p.P(0.0, 0.0, 8.0), name='lut_portal'), 1.0))
    cx, cy = LUT_C
    hs = 12.0
    ca, sa = math.cos(LUT_ROT), math.sin(LUT_ROT)
    base = [(cx + a * ca - b * sa, cy + a * sa + b * ca) for (a, b) in ((-hs, -hs), (hs, -hs), (hs, hs), (-hs, hs))]
    fs = []
    up = np.array([0, 0, 1.0])
    for i in range(4):
        a, b = base[i], base[(i + 1) % 4]
        u = nrm([b[0] - a[0], b[1] - a[1], 0.0])
        out = np.array([u[1], -u[0], 0.0])
        fs.append(_face([(a[0], a[1], 0.0), (b[0], b[1], 0.0), (b[0], b[1], 16.0), (a[0], a[1], 16.0)], BUFF, out,
                        mat=(plain_fn(24.0, 16.0, nb=3, seed=32 + i), np.array([a[0], a[1], 0.0]), u, up), inkw=0.6))
    fs.append(_face([(q[0], q[1], 16.0) for q in base], ROOF, up, mat=(roof_fn(33), np.zeros(3), np.array([1.0, 0, 0]),
                                                                        np.array([0, 1.0, 0])), inkw=0.5, q=3))
    res.append((Obj(fs, closed=True, sort=True, anchor=(cx, cy, 8.0), name='lut'), 0.0))
    drum = [rev_face(cam, (cx, cy), np.array([16.0, 21.0]), np.array([10.6, 10.6]), drum_tex(cx, cy, 10.6, 16.0, 21.0, 16), COBALT, inkw=0.6)]
    res.append((Obj(drum, closed=False, sort=False, anchor=(cx, cy, 18.5), name='lut_drum'), 1.0))
    tx = dome_tex(cx, cy, 10.6, LUTF, vine=COBALT, flower=WHITE, acc=TURQ, cell=3.2, z0=21.0)
    res += [(o, 1.5) for o in bulb_dome(cam, (cx, cy), 21.0, 10.6, 10.5, LUTF, tex=tx, bulge=0.0, finial=1.4)]
    return res


def gate_north(lit=0.0):
    p = SPortal((0.0, MEY[3]), (0.0, -1.0), 22.0, 21.0, 5.6, 10.2, 6.2, 1.6, 2.4, 6.5, ARC_H, kit=False)
    return [(Obj(p.faces(lit=lit, seed=41), closed=True, sort=False, anchor=p.P(0.0, 0.0, 9.0), name='gate_n'), 1.0)]


# ---------- Mescid-i Şâh ----------
def _mp(s, d, z=0.0):
    return MLF.p(s, d, z)


def mosque_parts(cam, grow=1.0, lit=0.0, crack=0.0, gap=0.0, scaf=0.0, madrasas=True):
    """Bölümler: {ad: (merkez xy, [(Obj, alt katman)])}. grow 0..1 inşa. gap: depremde güneydeki minarelerin eyvandan ayrılması."""
    gw = _cl(grow / 0.5)
    gp = _cl((grow - 0.3) / 0.45)
    gm = _cl((grow - 0.55) / 0.3)
    gd = _cl((grow - 0.75) / 0.25)
    parts = {}
    up = np.array([0, 0, 1.0])
    Hb = HC * gw
    # --- meydan taçkapısı, geçit, koridor ---
    items = []
    if gw > 0.01:
        vx0, vx1, vy0, vy1 = VEST
        fs = _block(AXF, vx0, vx1, vy0, vy1, 14.0 * gw, {'front': (plain_fn(18, 14), BUFF), 'left': (plain_fn(21, 14), BUFF),
                                                          'right': (plain_fn(21, 14), BUFF), 'back': None}, seed=51)
        items.append((Obj(fs, closed=True, sort=True, anchor=(0.0, (vy0 + vy1) / 2, 7.0), name='vest'), 0.0))
        if gd > 0.01:
            items.append((Obj([dome(cam, (0.0, (vy0 + vy1) / 2, 14.0), 6.2 * gd, TURQ * 0.95, hr=0.95, point=0.25)], closed=False,
                               anchor=(0.0, (vy0 + vy1) / 2, 17.0), name='vest_dome'), 0.6))
    if gp > 0.01:
        gpt = gate_portal(crack=0.0)
        items.append((Obj(gpt.faces(lit=lit, grow=gp, seed=21), closed=True, sort=False, anchor=gpt.P(0.0, 0.0, 9.0), name='gate'), 1.0))
    for (x, y) in GMIN:
        lo, hi = minaret(cam, x, y, TP_H, 1.9, 1.65, 15.0, gm)
        items += [(o, 2.0) for o in lo + hi]
    parts['gate'] = ((0.0, TP_Y - 8.0), items)
    items = []
    if gw > 0.01:
        fs = _block(MLF, -5.5, 5.5, -38.0, -12.0, 12.0 * gw, {'left': (plain_fn(26, 12), BUFF), 'right': (plain_fn(26, 12), BUFF)}, seed=52)
        items.append((Obj(fs, closed=True, sort=True, anchor=_mp(0.0, -25.0, 6.0), name='passage'), 0.0))
    parts['passage'] = (MLF.xy(0.0, -25.0), items)
    # --- avlu çevresi ---
    if gw > 0.01:
        Wc = 2 * CS
        cf = lambda L, sd_: (arcade_fn(L, HC, max(3, int(round(L / 6.6))), HC * 0.52, lit, sd_), BUFF)  # noqa: E731
        fsF = _block(MLF, -CS - BW, CS + BW, -BW, 0.0, Hb, {'back': cf(Wc, 1), 'front': (plain_fn(84, HC, nb=10), BUFF),
                                                            'left': (plain_fn(12, HC), BUFF), 'right': (plain_fn(12, HC), BUFF)}, 61,
                     spans={'back': (-CS, CS)})
        parts['blk_n'] = (MLF.xy(0.0, -BW / 2), [(Obj(fsF, closed=True, sort=True, anchor=_mp(0.0, -BW / 2, Hb / 2), name='blk'), 0.0)])
        fsB = _block(MLF, -CS - BW, CS + BW, C1, DK0, Hb, {'front': cf(Wc, 2), 'left': (plain_fn(10, HC), BUFF),
                                                           'right': (plain_fn(10, HC), BUFF)}, 62, spans={'front': (-CS, CS)})
        parts['blk_s'] = (MLF.xy(0.0, (C1 + DK0) / 2), [(Obj(fsB, closed=True, sort=True, anchor=_mp(0.0, (C1 + DK0) / 2, Hb / 2),
                                                             name='blk'), 0.0)])
        fsL = _block(MLF, -CS - BW, -CS, 0.0, C1, Hb, {'right': cf(C1, 3), 'left': (plain_fn(C1, HC, nb=6), BUFF)}, 63)
        parts['blk_e'] = (MLF.xy(-CS - BW / 2, C1 / 2), [(Obj(fsL, closed=True, sort=True, anchor=_mp(-CS - BW / 2, C1 / 2, Hb / 2),
                                                              name='blk'), 0.0)])
        fsR = _block(MLF, CS, CS + BW, 0.0, C1, Hb, {'left': cf(C1, 4), 'right': (plain_fn(C1, HC, nb=6), BUFF)}, 64)
        parts['blk_w'] = (MLF.xy(CS + BW / 2, C1 / 2), [(Obj(fsR, closed=True, sort=True, anchor=_mp(CS + BW / 2, C1 / 2, Hb / 2),
                                                             name='blk'), 0.0)])
        # avlu zemini ve havuz
        fl = [_mp(-CS, 0.0, 0.03), _mp(CS, 0.0, 0.03), _mp(CS, C1, 0.03), _mp(-CS, C1, 0.03)]
        court = [(Obj([_face(fl, STONE, up, mat=(court_fn(3), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=3)],
                      closed=False, anchor=_mp(0.0, C1 / 2, 0.0), name='court'), -0.5)]
        if gw > 0.99:
            ps, pd0, pd1 = 9.0, 25.0, 41.0
            cfs = []
            for (a0, a1, b0, b1) in ((-ps - 0.7, ps + 0.7, pd0 - 0.7, pd0), (-ps - 0.7, ps + 0.7, pd1, pd1 + 0.7),
                                     (-ps - 0.7, -ps, pd0, pd1), (ps, ps + 0.7, pd0, pd1)):
                cfs += _slab(a0, a1, b0, b1, 0.0, 0.6, MARBLE)
            court.append((Obj(cfs, closed=True, sort=True, anchor=_mp(0.0, 33.0, 0.3), name='court'), -0.4))
            wat = [_mp(-ps, pd0, 0.45), _mp(ps, pd0, 0.45), _mp(ps, pd1, 0.45), _mp(-ps, pd1, 0.45)]
            court.append((Obj([Face(wat, WATER, mat=(water_fn(), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False,
                                    two=True, q=2, emit=0.12)], closed=False, anchor=_mp(0.0, 33.0, 0.5), name='court'), -0.3))
        parts['court'] = (MLF.xy(0.0, C1 / 2), court)
    # --- eyvanlar ---
    if gp > 0.01:
        for nm, pc in court_iwans(crack).items():
            g = gp if nm != 'qibla' else _cl((grow - 0.35) / 0.45)
            key = 'iwan_' + nm
            c2 = tuple(pc.o)
            parts[key] = (c2, [(Obj(pc.faces(lit=lit, grow=g, seed=70 + len(nm)), closed=True, sort=False, anchor=pc.P(0.0, 0.0, pc.H * 0.4),
                                    name=key), 1.0)])
    # kıble minareleri (eyvanla aynı bölümde: alt gövde eyvandan önce, üstü sonra)
    if 'iwan_qibla' in parts:
        its = parts['iwan_qibla'][1]
        for k, (s, d) in enumerate(QMIN):
            off = gap * (1.0 if s > 0 else -1.0)
            x, y = MLF.xy(s + off, d + gap * 0.6)
            lo, hi = minaret(cam, x, y, 0.0, 2.4, 2.0, 48.0, gm, split=33.0)
            its += [(o, 0.0) for o in lo] + [(o, 2.0) for o in hi]
            if scaf > 0.01:
                its.append((scaffold(cam, x, y, 2.4, 33.0, 33.0 + 15.0 * scaf), 2.5))
    # --- maksure ve kubbe, kışlık bölümler ---
    items = []
    if gw > 0.01:
        fs = _block(MLF, QX[0], QX[1], DK0, DK1, 26.0 * gw, {k: (plain_fn(28, 26, nb=3, seed=80), BUFF) for k in ('back', 'left', 'right')},
                    seed=80)
        items.append((Obj(fs, closed=True, sort=True, anchor=_mp(0.0, (DK0 + DK1) / 2, 13.0), name='maks'), 0.0))
        if gd > 0.01:
            cxy = MLF.xy(0.0, (DK0 + DK1) / 2)
            oc = [MLF.xy(13.6 * math.cos(math.pi / 8 + k * math.pi / 4), (DK0 + DK1) / 2 + 13.6 * math.sin(math.pi / 8 + k * math.pi / 4))
                  for k in range(8)]
            if not _ccw(oc):
                oc = oc[::-1]
            ofs = prism(oc, 26.0, 30.0, BUFF, inkw=0.6)
            items.append((Obj(ofs, closed=True, sort=True, anchor=(cxy[0], cxy[1], 28.0), name='oct'), 0.5))
            zd1 = 30.0 + 8.5 * _cl(gd / 0.4)
            items.append((Obj([rev_face(cam, cxy, np.array([30.0, zd1]), np.array([12.4, 12.4]), drum_tex(cxy[0], cxy[1], 12.4, 30.0, 38.5),
                                        COBALT, inkw=0.6)], closed=False, sort=False, anchor=(cxy[0], cxy[1], 34.0), name='drum'), 1.0))
            g2 = _cl((gd - 0.4) / 0.6)
            items += [(o, 1.5) for o in bulb_dome(cam, cxy, 38.5, 12.4, 13.5, DOME_SF, grow=g2, finial=2.0)]
    parts['maks'] = (MLF.xy(0.0, (DK0 + DK1) / 2), items)
    for side, (s0, s1) in (('w', (QX[1], CS + BW)), ('e', (-CS - BW, QX[0]))):
        items = []
        if gw > 0.01:
            fs = _block(MLF, s0, s1, DK0, DK1, 14.0 * gw, {'back': (plain_fn(28, 14, nb=4, seed=90), BUFF),
                                                           'left' if side == 'e' else 'right': (plain_fn(28, 14, nb=4, seed=91), BUFF)}, seed=90)
            items.append((Obj(fs, closed=True, sort=True, anchor=_mp((s0 + s1) / 2, (DK0 + DK1) / 2, 7.0), name='winter'), 0.0))
            if gd > 0.01:
                ds = []
                for dd in (DK0 + 7.0, DK1 - 7.0):
                    for k in range(4):
                        s = s0 + (s1 - s0) * (k + 0.5) / 4
                        x, y = MLF.xy(s, dd)
                        ds.append(dome(cam, (x, y, 14.0), 3.1 * gd, ROOF * 1.02, hr=0.85, point=0.1))
                items.append((Obj(ds, closed=False, sort=True, anchor=_mp((s0 + s1) / 2, (DK0 + DK1) / 2, 15.0), name='winter_d'), 1.0))
        parts['winter_' + side] = (MLF.xy((s0 + s1) / 2, (DK0 + DK1) / 2), items)
    if madrasas and gw > 0.99:
        for side, sg in (('w', 1.0), ('e', -1.0)):
            parts['mad_' + side] = (MLF.xy(sg * 58.0, 64.0), madrasa(cam, sg))
    return parts


def _slab(s0, s1, d0, d1, z0, z1, col):
    base = [MLF.xy(s0, d0), MLF.xy(s1, d0), MLF.xy(s1, d1), MLF.xy(s0, d1)]
    if not _ccw(base):
        base = base[::-1]
    return prism(base, z0, z1, col, inkw=0.4)


def _ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i][0], pts[i][1]
        x1, y1 = pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1]
        a += x0 * y1 - x1 * y0
    return a > 0


def water_fn():
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        nz = vnoise(x * 1.7, y * 0.6, 1.2, 4)
        c = WATER[None] * (0.88 + 0.16 * nz)[:, None]
        hl = np.clip((nz - 0.72) * 6, 0, 1)
        return c * (1 - 0.4 * hl[:, None]) + np.array([0.92, 0.95, 0.96])[None] * 0.4 * hl[:, None]
    return fn


def madrasa(cam, sg):
    """Yan medrese: avlu çevresinde tek ya da iki katlı odalar (dam düz), avluda ağaçlar."""
    s0, s1 = (CS + BW, 74.0) if sg > 0 else (-74.0, -CS - BW)
    d0, d1 = 24.0, DK1
    a0, a1 = (s0 + 7.0, s1 - 7.0)
    b0, b1 = d0 + 8.0, d1 - 8.0
    Hm = 10.0
    res = []
    pf = (plain_fn(40, Hm, nb=4, seed=95), BUFF)
    af = lambda L, sd_: (arcade_fn(L, Hm, max(2, int(L / 5.5)), Hm * 0.52, 0.0, sd_), BUFF)  # noqa: E731
    blocks = [(s0, s1, d0, b0, {'back': af(a1 - a0, 96), 'front': pf, 'left': pf, 'right': pf}, {'back': (a0, a1)}),
              (s0, s1, b1, d1, {'front': af(a1 - a0, 97), 'back': pf, 'left': pf, 'right': pf}, {'front': (a0, a1)}),
              (s0, a0, b0, b1, {'right': af(b1 - b0, 98), 'left': pf}, None),
              (a1, s1, b0, b1, {'left': af(b1 - b0, 99), 'right': pf}, None)]
    for i, (q0, q1, e0, e1, fns, spans) in enumerate(blocks):
        fs = _block(MLF, q0, q1, e0, e1, Hm, fns, seed=95 + i, spans=spans)
        res.append((Obj(fs, closed=True, sort=True, anchor=_mp((q0 + q1) / 2, (e0 + e1) / 2, Hm / 2), name='mad'), 0.0))
    fl = [_mp(a0, b0, 0.03), _mp(a1, b0, 0.03), _mp(a1, b1, 0.03), _mp(a0, b1, 0.03)]
    if not _ccw(fl):
        fl = fl[::-1]
    res.append((Obj([Face(fl, STONE, mat=(court_fn(9), np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=3)],
                    closed=False, anchor=_mp((a0 + a1) / 2, (b0 + b1) / 2, 0.0), name='court'), -0.5))
    for k in range(6):
        s = a0 + (a1 - a0) * (0.3 if k % 2 == 0 else 0.7)
        d = b0 + (b1 - b0) * (k // 2 + 0.5) / 3
        x, y = MLF.xy(s, d)
        res.append((tree(cam, x, y, 9.5 + (k % 3)), 1.0))
    return res


def scaffold(cam, x, y, R, z0, z1):
    """Minare çevresinde ahşap iskele: dört dikme ve yatay kuşaklar."""
    fs = []
    a = R + 0.9
    for (dx, dy) in ((-a, -a), (a, -a), (a, a), (-a, a)):
        fs.append(cylinder(cam, (x + dx, y + dy, 0), 0.12, 0.0, z1 + 1.0, WOOD * 1.2, inkw=0.3))
    z = 2.0
    while z < z1:
        for (p, q) in (((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a))):
            P0 = (x + p[0], y + p[1], z)
            P1 = (x + q[0], y + q[1], z)
            fs.append(Face([P0, P1, (P1[0], P1[1], z + 0.2), (P0[0], P0[1], z + 0.2)], WOOD * 1.25, two=True, inkw=0.3))
        z += 2.4
    return Obj(fs, closed=False, sort=True, anchor=(x, y, (z0 + z1) / 2), name='scaf')


def mosque_center():
    return MLF.xy(0.0, 45.0)


def footprint_poly():
    return [MLF.xy(-76.0, -40.0), MLF.xy(76.0, -40.0), MLF.xy(76.0, DK1 + 2.0), MLF.xy(-76.0, DK1 + 2.0)]


def plan_lines():
    """Temel çizgileri (zemin üstünde): taçkapı, geçit, avlu, eyvanlar, maksure."""
    L = []
    L.append([(-13.0, TP_Y + 7.0, 0.3), (13.0, TP_Y + 7.0, 0.3), (13.0, VEST[2], 0.3), (-13.0, VEST[2], 0.3), (-13.0, TP_Y + 7.0, 0.3)])
    rect = lambda s0, s1, d0, d1: [_mp(s0, d0, 0.3), _mp(s1, d0, 0.3), _mp(s1, d1, 0.3), _mp(s0, d1, 0.3), _mp(s0, d0, 0.3)]  # noqa: E731
    L.append(rect(-5.5, 5.5, -38.0, -12.0))
    L.append(rect(-CS - BW, CS + BW, -BW, DK0))
    L.append(rect(-CS, CS, 0.0, C1))
    L.append(rect(QX[0], QX[1], DK0, DK1))
    L.append(rect(-CS - BW, CS + BW, DK0, DK1))
    return L


# ---------- zemin ve şehir ----------
def _in_rect(x, y, r, pad=0.0):
    return r[0] - pad < x < r[1] + pad and r[2] - pad < y < r[3] + pad


KEEP = [(MEY[0] - ARC_D - 2, MEY[1] + ARC_D + 2, MEY[2] - ARC_D - 2, MEY[3] + ARC_D + 2), (-108.0, -76.0, -56.0, -14.0),
        (92.0, 134.0, -60.0, -12.0), (-14.0, 14.0, -285.0, -240.0)]


def in_mosque(x, y, pad=0.0):
    s = (x - O_M[0]) * ES[0] + (y - O_M[1]) * ES[1]
    d = (x - O_M[0]) * ED[0] + (y - O_M[1]) * ED[1]
    return -76.0 - pad < s < 76.0 + pad and -40.0 - pad < d < DK1 + 2.0 + pad


_R = np.random.default_rng(1612)
HOUSES = []
_hx, _hy, _hw = np.zeros(0), np.zeros(0), np.zeros(0)
_tries = 0
while len(HOUSES) < 1500 and _tries < 120000:
    _tries += 1
    r = 30.0 + 600.0 * float(_R.uniform(0.0, 1.0)) ** 0.72
    a = float(_R.uniform(0, 2 * math.pi))
    x, y = r * math.cos(a) * 1.15, r * math.sin(a) * 1.25 - 60.0
    if any(_in_rect(x, y, k, 4.0) for k in KEEP) or in_mosque(x, y, 4.0):
        continue
    if abs(x) < 6.0 and y > MEY[3] + ARC_D:             # kuzeye giden çarşı yolu
        continue
    if abs(y + 110.0) < 5.0 and abs(x) > 100:
        continue
    w = float(_R.uniform(8.0, 15.0))
    d = float(_R.uniform(7.0, 13.0))
    if len(_hx) and np.any(np.hypot(_hx - x, _hy - y) <= 0.52 * (w + _hw) + 1.0):
        continue
    rot = float(_R.uniform(-6, 6)) + (0 if _R.random() < 0.5 else 90)
    HOUSES.append((x, y, w, d, float(_R.uniform(3.6, 7.0)), rot, int(_R.integers(0, 4))))
    _hx, _hy, _hw = np.append(_hx, x), np.append(_hy, y), np.append(_hw, w)
TREES = []
for _k in range(700):
    r = 40.0 + 560.0 * math.sqrt(float(_R.uniform(0.0, 1.0)))
    a = float(_R.uniform(0, 2 * math.pi))
    x, y = r * math.cos(a) * 1.15, r * math.sin(a) * 1.25 - 60.0
    if any(_in_rect(x, y, k, 2.0) for k in KEEP) or in_mosque(x, y, 2.0):
        continue
    if np.any(np.hypot(_hx - x, _hy - y) < 0.55 * _hw + 2.5):
        continue
    TREES.append((x, y, float(_R.uniform(14, 21)) if _R.random() < 0.35 else float(_R.uniform(6, 10)),
                  'poplar' if _R.random() < 0.35 else 'round'))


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
    fs.append(_face([(p[0], p[1], h) for p in base], col * 1.05, up, inkw=0.4))
    return Obj(fs, closed=True, sort=True, anchor=(x, y, h / 2), name='house')


def town(cam, far=700.0, trees=True):
    res = []
    cxy = cam.pos[:2]
    for (x, y, w, d, h, rot, ci) in HOUSES:
        dd = math.hypot(x - cxy[0], y - cxy[1])
        if dd > far or cam.depth(np.array([x, y, h / 2])) < -12:
            continue
        res.append((house(x, y, w, d, h, rot, HOUSE_COLS[ci], near=dd < 180, seed=ci), dd))
    if trees:
        for (x, y, h, kind) in TREES:
            dd = math.hypot(x - cxy[0], y - cxy[1])
            if dd > far or cam.depth(np.array([x, y, h / 2])) < -12:
                continue
            res.append((tree(cam, x, y, h, kind), dd))
    return res


def ground(seed=5):
    def fn(u, v, P):
        x, y = P[:, 0], P[:, 1]
        n = 0.6 * vnoise(x, y, 5.0, seed) + 0.4 * vnoise(x, y, 1.3, seed + 3)
        nb = vnoise(x, y, 70.0, seed + 5)
        c = EARTH[None] * (0.9 + 0.12 * n)[:, None]
        g = np.clip((nb - 0.55) * 3, 0, 1)
        c = c * (1 - 0.5 * g[:, None]) + np.array([0.50, 0.57, 0.36])[None] * (0.5 * g[:, None])
        road = ((np.abs(x) < 5.5) & (y > MEY[3] + ARC_D)) | ((np.abs(y + 110.0) < 4.5) & (np.abs(x) > 100))
        c = np.where(road[:, None], np.array([0.80, 0.74, 0.62])[None] * (0.95 + 0.06 * n)[:, None], c)
        sq = (x > MEY[0]) & (x < MEY[1]) & (y > MEY[2]) & (y < MEY[3])
        mc = MEY_G[None] * (0.92 + 0.08 * n + 0.04 * vnoise(x, y, 18.0, seed + 9))[:, None]
        edge = np.minimum(np.minimum(x - MEY[0], MEY[1] - x), np.minimum(y - MEY[2], MEY[3] - y))
        walk = edge < 6.0
        mc = np.where(walk[:, None], np.array([0.80, 0.75, 0.66])[None] * (0.94 + 0.06 * n)[:, None], mc)
        c = np.where(sq[:, None], mc, c)
        return c
    return Obj([Face([(-5000, -5000, 0), (5000, -5000, 0), (5000, 5000, 0), (-5000, 5000, 0)], EARTH,
                     mat=(fn, np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False, q=4)], closed=False, layer=0,
               name='ground')


def assemble(cam, groups):
    out = []
    for rank, (dd, items) in enumerate(sorted(groups, key=lambda g: -g[0])):
        for o, sub in items:
            o.layer = 1.0 + rank + 0.1 * sub
            out.append(o)
    return out


def scene(cam, grow=1.0, lit=0.0, crack=0.0, gap=0.0, scaf=0.0, far=700.0, town_on=True, square=True, extra=(), mosque_on=True,
          madrasas=True):
    cxy = cam.pos[:2]
    groups = []
    if mosque_on:
        for nm, (c2, items) in mosque_parts(cam, grow, lit, crack, gap, scaf, madrasas).items():
            if items:
                groups.append((math.hypot(c2[0] - cxy[0], c2[1] - cxy[1]), items))
    if square:
        for o in bazaar_ring(lit):
            a = o.anchor
            # uzun bloklarda en yakın nokta
            fs = [f for f in o.faces]
            xs = [p[0] for f in fs for p in f.p]
            ys = [p[1] for f in fs for p in f.p]
            nx_ = min(max(cxy[0], min(xs)), max(xs))
            ny_ = min(max(cxy[1], min(ys)), max(ys))
            dd = 0.5 * math.hypot(a[0] - cxy[0], a[1] - cxy[1]) + 0.5 * math.hypot(nx_ - cxy[0], ny_ - cxy[1])
            groups.append((dd, [(o, 0.0)]))
        groups.append((math.hypot(-90.0 - cxy[0], -35.0 - cxy[1]), ali_kapu(cam, lit)))
        groups.append((math.hypot(100.0 - cxy[0], -36.0 - cxy[1]), lutfullah(cam, lit)))
        groups.append((math.hypot(0.0 - cxy[0], MEY[3] - cxy[1]), gate_north(lit)))
    if town_on:
        for o, dd in town(cam, far=far):
            groups.append((dd, [(o, 0.0)]))
    groups += list(extra)
    return [ground()] + assemble(cam, groups)
