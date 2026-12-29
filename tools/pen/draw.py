"""Fotoğraftan kalem ve suluboya çizimi (0.29.0; renkler 0.30.0'da yenilendi): ana sayfadaki İslam eseri çizimleri.

Yapay zeka kullanılmaz; adımlar: kenar yönünü izleyen mürekkep çizgisi (akış tabanlı DoG), leke lekeleşmesi (Kuwahara),
gökyüzünün fotoğraftan ayrılıp suluboya mavisiyle boyanması, gri taşın sıcak ışık ve serin gölgeye ayrılması, boyanın
yoğunluk dalgası ve kenarda birikmesi, düzensiz suluboya kenarı.

Her yapının iki resmi vardır, ikisi de aynı gündüz fotoğrafından:
- `<yapı>-d.webp` gündüz: zemini saydam, açık yerlerde uygulamanın kendi kâğıdı görünür, her palete uyar.
- `<yapı>-n.webp` gece: çivit mavisi gökyüzü, lamba ışığında yapı; her yeri boyalıdır. Koyu temada her zaman bu gösterilir.
`<yapı>-cizgi.webp` yalnız mürekkep çizgileridir: uygulama açılırken önce kalem bunları çeker, sonra boya yayılır
(components/PenDraw).

Kaynak fotoğraflar serbest lisanslıdır; çizim uyarlamadır, aynı lisansı taşır ve ekranda çeken yazılır
(docs/VERI-KAYNAKLARI.md). Edirne Selimiye fotoğraftan değil, ölçülerinden kurulan 3B modelden çizilir (model.mjs).

Kullanım (numpy, opencv-python-headless, pillow gerekir):
  python3 -I tools/pen/draw.py <fotoğraf klasörü> assets/cizim [yapı …]
Klasörde `<yapı>.jpg` beklenir. Yapı verilmezse klasördeki hepsi çizilir.
"""
import math
import multiprocessing
import pathlib
import sys
import zlib

import cv2
import numpy as np
from PIL import Image

W, H = 960, 686
LINE_W = 720  # çizgi dosyasının eni: ekranda bir iki saniye durur, küçük olsun
PAPER = np.array([0.835, 0.941, 0.984], np.float32)  # BGR #FBF0D5 (theme.ts, Kiremit kâğıdı)
INK = np.array([0.105, 0.145, 0.205], np.float32)    # koyu kahve mürekkep
CHALK = np.array([0.62, 0.84, 0.95], np.float32)     # gece resminde karanlık yerin açık altın çizgisi

# Kırpma (x0, y0, x1, y1 oran) ve ayarlar: yapı ortada ve büyük dursun, öndeki yol, inşaat bandı, direk dışarıda kalsın.
# `side`: iki yana gökyüzü payı (oran); kenardaki minare suluboyanın solan kenarına denk gelmesin.
# `calm`: ince çizgiyi azaltma (kalabalık, kayalık); `gold`: Kâbe kuşağı gibi altın kalması gereken yerler (oran).
# `skyline`: gökyüzünün en alçak yeri (oran); `clouds`: içindeki parlak ve sarı olmayan yerin gökyüzü sayılacağı kutular;
# `open`: baştan başa gökyüzü olan kutular (x0, y0, x1, y1) ya da çokgenler; `solid`: gökyüzü rengindeki kubbe (elips: orta x, y, yarıçap x, y);
# `tol`: gökyüzünün komşu noktalar arasında izin verilen renk farkı (yapıyla aynı tondaysa küçük).
# `pad`: sola ve sağa düz uzatma (kenardaki minare tekrarlanmasın); `wipe`: silinecek direk, lamba (fotoğrafta oran);
# `mono`: renk filtresi olan fotoğrafın rengini kısma; `lift`: gölgede kalan yapıyı açma; `ground`: gece karartılacak zemin.
# `sat` canlılık, `line` çizgi gücü, `light` açıklık, `earth` toprak tonu, `lamp` gece ışığının gücü.
# Kareden geniş fotoğrafın üstü gökyüzüyle uzatılır, eni kesilmez.
OPT = {
    'haram': dict(crop=(0, 0.0, 1, 0.952), calm=1.0, gold=[(0.456, 0.285, 0.645, 0.352)], skyline=0.32, lamp=1.35, open=[(0.648, 0.19, 0.70, 0.262), (0.812, 0.20, 0.86, 0.246), (0.085, 0.19, 0.115, 0.248)]),
    'nur': dict(crop=(0.205, 0.03, 0.92, 0.70), sat=1.1, line=0.95, light=0.46, calm=0.9, earth=1.0, lamp=1.5),
    'nebevi': dict(crop=(0.0, 0.0, 1.0, 0.952)),
    'kuba': dict(crop=(0.0, 0.0, 1.0, 0.94), side=0.03),
    'kibleteyn': dict(crop=(0.02, 0.0, 1.0, 0.96)),
    'ayasofya': dict(side=0.01),
    'suleymaniye': dict(crop=(0.0, 0.0, 1.0, 0.952), side=0.02, clouds=[(0, 0, 1, 0.262)]),
    'sultanahmet': dict(side=0.04),
    'eyup': dict(crop=(0.012, 0.02, 0.988, 0.975), clouds=[(0.02, 0.42, 0.68, 0.72)]),
    'camlica': dict(crop=(0.06, 0.0, 0.92, 0.82), tol=1.2, solid=[(0.528, 0.432, 0.074, 0.068)]),
    'bursa-ulu': dict(crop=(0.08, 0.0, 0.94, 0.92)),
    'mevlana': dict(crop=(0.10, 0.0, 1.0, 0.93), wipe=[(0.90, 0.02, 1.0, 0.17)]),
    'kocatepe': dict(mono=0.66, lift=0.4, lamp=1.4, solid=[(0.50, 0.615, 0.075, 0.05)]),
    'hacibayram': dict(crop=(0.0, 0.0, 1.0, 0.98), clouds=[(0, 0, 1, 0.70)]),
    'selimiye': dict(sat=1.3, lamp=1.35),  # fotoğraf değil, 3B modelin görüntüsü (model.mjs)
    'divrigi': dict(crop=(0.0, 0.0, 1.0, 0.93), clouds=[(0, 0, 0.52, 0.45)]),
    'aksa': dict(crop=(0.17, 0.10, 1.0, 0.80), earth=0.35, lift=0.35, ground=0.72),
    'sahra': dict(crop=(0.0, 0.0, 1.0, 0.98), sat=1.45, light=0.36),
    'emevi': dict(crop=(0.0, 0.0, 1.0, 0.95)),
    'ezher': dict(crop=(0.0, 0.0, 1.0, 0.60), pad=(0.10, 0.07), earth=0.5, lift=0.25),
    'muhammedali': dict(crop=(0.17, 0.06, 0.98, 0.96)),
    'kurtuba': dict(crop=(0.03, 0.0, 1.0, 1.0), skyline=0),
    'seyhzayed': dict(crop=(0.0, 0.08, 0.86, 1.0)),
    'faysal': dict(crop=(0.0, 0.0, 1.0, 0.95), side=0.03, open=[  # bulutlu gök, minarelerin arası
        [(0, 0), (0.235, 0), (0.236, 0.10), (0.205, 0.3), (0.186, 0.5), (0.17, 0.62), (0, 0.62)],
        [(0.258, 0.08), (0.30, 0.08), (0.296, 0.42), (0.28, 0.6), (0.27, 0.75), (0.235, 0.76), (0.25, 0.5)],
        [(0.60, 0.02), (0.65, 0.02), (0.65, 0.42), (0.60, 0.42)],
        [(0.30, 0.02), (0.62, 0.02), (0.617, 0.44), (0.612, 0.6), (0.56, 0.55), (0.535, 0.5), (0.465, 0.5), (0.44, 0.56), (0.33, 0.64), (0.318, 0.6), (0.31, 0.44)],
        [(0.633, 0.02), (0.765, 0.02), (0.768, 0.16), (0.772, 0.3), (0.79, 0.5), (0.815, 0.69), (0.72, 0.69), (0.68, 0.65), (0.66, 0.62), (0.65, 0.55), (0.635, 0.44)],
        [(0.79, 0.02), (1, 0.02), (1, 0.66), (0.885, 0.66), (0.855, 0.5), (0.83, 0.3), (0.79, 0.15)]]),
    'badsahi': dict(crop=(0.0, 0.0, 1.0, 0.86)),
    'hasan2': dict(crop=(0.0, 0.0, 1.0, 0.94), side=0.06),
    'isfahan': dict(crop=(0.0, 0.0, 1.0, 0.93), pad=(0.09, 0.02), solid=[(0.823, 0.50, 0.078, 0.105)]),
    'registan': dict(crop=(0.006, 0.01, 0.994, 0.92)),
    'gazihusrev': dict(crop=(0.09, 0.0, 0.98, 0.82)),
    'koln': dict(crop=(0.0, 0.0, 0.985, 0.95)),
    'kulserif': dict(side=0.06, open=[(0, 0, 0.31, 0.72), (0, 0.72, 0.22, 0.88), (0.385, 0, 0.53, 0.32), (0.385, 0.3, 0.44, 0.40), (0.70, 0, 1, 0.55), (0.88, 0.5, 1, 0.62)]),
    'istiklal': dict(crop=(0.0, 0.0, 1.0, 0.9), skyline=0),
    'kayrevan': dict(),
    'cenne': dict(crop=(0.0, 0.0, 1.0, 0.94)),
}


def noise(scales, seed, h=H, w=W):
    """0–1 arası bulutsu gürültü; scales: (leke boyu px, ağırlık)"""
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for s, a in scales:
        g = r.random((max(2, int(h / s) + 2), max(2, int(w / s) + 2))).astype(np.float32)
        out += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


def flow(gray, sigma):
    """Kenar boyunca ve kenara dik birim yönler"""
    gx, gy = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    e, g, f = (cv2.GaussianBlur(x, (0, 0), sigma) for x in (gx * gx, gy * gy, gx * gy))
    lam = 0.5 * (e + g + np.sqrt((e - g) ** 2 + 4 * f * f))
    vx, vy = lam - g, f
    flat = np.abs(vx) + np.abs(vy) < 1e-8
    vx, vy = np.where(flat, 1.0, vx), np.where(flat, 0.0, vy)
    n = np.sqrt(vx * vx + vy * vy) + 1e-9
    nx, ny = (vx / n).astype(np.float32), (vy / n).astype(np.float32)
    return -ny, nx, nx, ny


def strokes(gray, sigma_e, tau, sigma_m, sigma_t):
    """Akış tabanlı DoG: kenara dik fark, kenar boyunca yumuşatma. Küçük (eksi) değer mürekkep demektir"""
    h, w = gray.shape
    tx, ty, nx, ny = flow(gray, sigma_t)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    pick = lambda img, x, y: cv2.remap(img, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    s2 = sigma_e * 1.6
    a1, a2, w1, w2 = np.zeros_like(gray), np.zeros_like(gray), 0.0, 0.0
    R = int(math.ceil(2.4 * s2))
    for i in range(-R, R + 1):
        v = pick(gray, X + i * nx, Y + i * ny)
        g1, g2 = math.exp(-i * i / (2 * sigma_e ** 2)), math.exp(-i * i / (2 * s2 ** 2))
        a1 += g1 * v; a2 += g2 * v; w1 += g1; w2 += g2
    d = a1 / w1 - tau * a2 / w2
    acc, wt = d.copy(), 1.0
    for sgn in (1, -1):
        px, py, cx, cy = X, Y, sgn * tx, sgn * ty
        for j in range(1, int(2 * sigma_m) + 1):
            px, py = px + cx, py + cy
            g = math.exp(-j * j / (2 * sigma_m ** 2))
            acc += g * pick(d, px, py); wt += g
            ux, uy = pick(tx, px, py), pick(ty, px, py)
            s = np.where(ux * cx + uy * cy < 0, -1, 1).astype(np.float32)
            cx, cy = ux * s, uy * s
    return acc / wt


def kuwahara(img, r=7, sectors=8, it=2):
    """Boya lekesi: her noktada en düzgün dilimin ortalaması"""
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    ang, rad = np.arctan2(yy, xx), np.sqrt(xx * xx + yy * yy)
    g = np.exp(-(rad ** 2) / (2 * (r / 2.0) ** 2)) * (rad <= r + 0.3)
    ks = []
    for s in range(sectors):
        da = np.angle(np.exp(1j * (ang - 2 * math.pi * s / sectors)))
        k = (g * np.exp(-(da ** 2) / (2 * (math.pi / sectors * 0.9) ** 2))).astype(np.float32)
        ks.append(k / k.sum())
    for _ in range(it):
        num, den = np.zeros_like(img), np.zeros(img.shape[:2] + (1,), np.float32)
        for k in ks:
            m = cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REFLECT)
            v = cv2.filter2D(img * img, -1, k, borderType=cv2.BORDER_REFLECT) - m * m
            a = 1.0 / (1.0 + (85 * np.sqrt(np.maximum(v.sum(axis=2, keepdims=True), 0))) ** 4)
            num += a * m; den += a
        img = num / np.maximum(den, 1e-9)
    return img


def edge():
    """Suluboyanın düzensiz kenarı: (0–1 maske, kenarda biriken boya); bütün çizimlerde aynı"""
    X, Y = np.meshgrid(np.linspace(0, 1, W, dtype=np.float32), np.linspace(0, 1, H, dtype=np.float32))
    d = np.minimum(np.minimum(X / 0.11, (1 - X) / 0.11), np.minimum((Y + 0.02) / 0.13, (1 - Y) / 0.15))
    raw = (np.minimum(d, 1.6) + (noise([(190, 1.0), (75, 0.6), (30, 0.35), (12, 0.15)], 8) - 0.5) * 1.15 - 0.36) / 0.16
    return np.clip(raw, 0, 1), np.exp(-((raw - 1.0) / 0.55) ** 2)


# ── Renk: algısal uzay (OKLab)
_A = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]], np.float32)
_B = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.4072426305, -0.4331466736]], np.float32)
_Ai, _Bi = np.linalg.inv(_A), np.linalg.inv(_B)


def lab(bgr):
    v = np.clip(bgr[..., ::-1], 0, 1)
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return (np.cbrt(v @ _A.T) @ _B.T).astype(np.float32)


def bgr(x):
    v = np.clip(((x @ _Bi.T) ** 3) @ _Ai.T, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)[..., ::-1].astype(np.float32)


def lch(L, C, h):
    return bgr(np.array([L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h))], np.float32))


def step(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def guided(guide, p, r, eps):
    box = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mi, mp = box(guide), box(p)
    a = (box(guide * p) - mi * mp) / (box(guide * guide) - mi * mi + eps)
    return box(a) * guide + box(mp - a * mi)


def sky_mask(im, tol, skyline, clouds, clear, solid):
    """Gökyüzü (0–1): üst kenardan yayılan düz leke, sınırı GrabCut ile inceltilir"""
    s = cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    h, w = s.shape[:2]
    g = cv2.GaussianBlur(cv2.bilateralFilter(s, 9, 18, 7), (0, 0), 1.6)
    L = cv2.cvtColor(g, cv2.COLOR_BGR2LAB).astype(np.float32)
    med = np.median(L[:max(4, h // 40)].reshape(-1, 3), axis=0)
    m = np.zeros((h + 2, w + 2), np.uint8)
    for x in range(4, w - 4, 8):
        for y in (1, int(h * 0.06)):
            if not m[y + 1, x + 1] and np.abs(L[y, x] - med).max() <= 26:
                cv2.floodFill(g, m, (x, y), 0, (tol,) * 3, (tol,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    f = (m[1:-1, 1:-1] > 0)
    f[int(h * skyline):] = False
    f = cv2.morphologyEx(f.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    if f.mean() < 0.02:
        return np.zeros((H, W), np.float32)
    sure = np.zeros_like(f)
    for q in clear:
        x0, y0, x1, y1 = q if len(q) == 4 and not isinstance(q[0], tuple) else (None,) * 4
        q = q if x0 is None else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        cv2.fillPoly(sure, [np.array([(x * w, y * h) for x, y in q], np.int32)], 1)
    f = np.maximum(f, sure)
    # Göğün rengindeki, çevresi kapalı küçük yerler (projektörlerin arası, minare şerefesinin altı)
    low = np.where(f.any(axis=0), h - 1 - np.argmax(f[::-1], axis=0), 0)
    same = (np.abs(L - cv2.GaussianBlur(np.where(f[..., None] > 0, L, med), (0, 0), 25)).max(axis=2) < 9) & (np.arange(h)[:, None] < np.maximum(low, np.percentile(low, 40)))
    f = np.maximum(f, same.astype(np.uint8))
    gc = np.where((cv2.erode(f, np.ones((5, 5), np.uint8)) > 0) | (sure > 0), cv2.GC_FGD, np.where(f > 0, cv2.GC_PR_FGD,
                  np.where(cv2.dilate(f, np.ones((19, 19), np.uint8)) > 0, cv2.GC_PR_BGD, cv2.GC_BGD))).astype(np.uint8)
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    # Göğe benzeyen gri külah ve âlem yapıda kalsın: taşmayla gelmeyen yer ancak çevresindeki göğün rengindeyse eklenir
    q = f.astype(np.float32)
    near = cv2.GaussianBlur(L * q[..., None], (0, 0), 18) / (cv2.GaussianBlur(q, (0, 0), 18)[..., None] + 1e-4)
    raw = cv2.cvtColor(s, cv2.COLOR_BGR2LAB).astype(np.float32)
    r = (((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)) & ((f > 0) | (np.abs(raw - near).max(axis=2) < 10))).astype(np.uint8)
    for x0, y0, x1, y1 in clouds:
        box = (slice(int(y0 * h), int(y1 * h)), slice(int(x0 * w), int(x1 * w)))
        r[box] |= ((L[box][..., 0] > np.median(L[f > 0][:, 0]) - 6) & (raw[box][..., 2] < 132)).astype(np.uint8)
    for x, y, rx, ry in solid:
        cv2.ellipse(r, (int(x * w), int(y * h)), (int(rx * w), int(ry * h)), 0, 0, 360, 0, -1)
    keep = np.zeros_like(r)
    n, l, st, _ = cv2.connectedComponentsWithStats(r, connectivity=4)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 40:
            keep[l == i] = 1
    n, l, st, _ = cv2.connectedComponentsWithStats(1 - keep, connectivity=4)  # bulut, kuş
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 140:
            keep[l == i] = 1
    keep[int(h * skyline):] = 0
    k = cv2.resize(keep.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip((guided(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255, k, 5, 1e-3) - 0.15) / 0.7, 0, 1)


def frame(path, crop, side, pad, wipe, mono):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    if wipe:
        m = np.zeros((h, w), np.uint8)
        for x0, y0, x1, y1 in wipe:
            m[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 255
        im = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)
    if mono:
        im = cv2.addWeighted(im, 1 - mono, cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), mono, 0)
    im = im[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
    if side:
        sx = int(side * im.shape[1]); im = cv2.copyMakeBorder(im, 0, 0, sx, sx, cv2.BORDER_REFLECT)
    if any(pad):
        a, b = (int(v * im.shape[1]) for v in pad)
        im = np.hstack([cv2.medianBlur(im[:, :5], 5)[:, :1].repeat(a, axis=1), im, cv2.medianBlur(im[:, -5:], 5)[:, -1:].repeat(b, axis=1)])
    h, w = im.shape[:2]
    if w / h > W / H:
        # Üstteki sıranın geniş ortancası: kenara değen minare ucu yukarı doğru uzamasın
        top = cv2.medianBlur(cv2.resize(im[:3], (w // 4, 1), interpolation=cv2.INTER_AREA).repeat(65, axis=0), 63)[32:33]
        im = np.vstack([cv2.resize(top, (w, 1)).repeat(int(w * H / W) - h, axis=0), im])
    else:
        nh = int(w * H / W); y = int((h - nh) * 0.45); im = im[y:y + nh]
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC if im.shape[1] < W else cv2.INTER_AREA)


def pen(den, line, calm, seed):
    """Mürekkep: kalın hat ve ince ayrıntı. Çizginin sıklaştığı yerde (kalabalık, kaya, dal) ince olanlar bırakılır"""
    L = cv2.cvtColor(den, cv2.COLOR_BGR2LAB)[:, :, 0] / 100
    L = cv2.createCLAHE(2.0, (6, 6)).apply((L * 255).astype(np.uint8)).astype(np.float32) / 255
    base = cv2.bilateralFilter(L, 9, 0.12, 5)
    ink = lambda d, lo, hi: np.clip((hi - d) / (hi - lo), 0, 1)
    bold = ink(strokes(base, 1.2, 0.99, 4.0, 2.5), -0.030, 0.000) ** 1.3
    fine = ink(strokes(base, 0.75, 0.985, 2.2, 1.6), -0.032, -0.004) ** 1.4
    busy = step(0.13, 0.30, cv2.GaussianBlur(np.maximum(bold, fine), (0, 0), 13)) * calm
    bold, fine = bold * (1 - 0.42 * busy), fine * (1 - 0.92 * busy)
    lines = 1 - (1 - bold) * (1 - 0.6 * fine)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    wob = lambda s: (noise([(60, 1), (22, 0.5)], seed + s) - 0.5) * 5
    warp = lambda v: cv2.remap(v, X + wob(11), Y + wob(12), cv2.INTER_LINEAR)
    dry = (0.72 + 0.45 * noise([(90, 1), (30, 0.7)], seed + 13)) * line
    return np.clip(warp(lines) * dry, 0, 1), np.clip(warp(bold) * dry, 0, 1)


def soil(a, b, earth):
    """Kaya ve soluk taş hardala kaçmasın: sarı ve renksiz yerler gülkurusuna çalan toprak rengine çekilir"""
    if not earth:
        return a, b
    C = np.hypot(a, b)
    w = earth * np.maximum(np.exp(-((np.degrees(np.arctan2(b, a)) - 80) / 38) ** 2), np.exp(-(C / 0.028) ** 2))
    m = np.clip(C, 0.030, 0.064)
    return a * (1 - w) + 0.61 * m * w, b * (1 - w) + 0.79 * m * w


def paint_day(wash, sky, sat, light, earth, gold, seed):
    """Gündüz: açık yerde kâğıt görünür (boya kâğıdın rengini çarpar), gökyüzü ayrıca boyanır"""
    Y = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    x = lab(wash)
    L, a, b = x[..., 0], x[..., 1], x[..., 2]
    C = np.hypot(a, b)
    k = sat * (1 + 0.45 * np.exp(-(C / 0.055) ** 2))
    a, b = a * k, b * k
    # Gri taş: ışık alan yüz ılık, gölge mora çalan mavi
    grey = np.exp(-(C / 0.045) ** 2)
    hi, lo = step(0.55, 0.92, L), step(0.66, 0.36, L) * step(0.10, 0.34, L) * (1 - earth)
    a += grey * (0.010 * hi + 0.005 * lo)
    b += grey * (0.034 * hi - 0.030 * lo)
    a, b = soil(a, b, earth)
    for x0, y0, x1, y1 in gold:
        zone = np.zeros((H, W), np.float32); zone[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
        g = cv2.GaussianBlur(zone, (0, 0), 3) * step(0.004, 0.030, x[..., 2]) * step(0.22, 0.46, L)
        L = L + g * 0.16 * (1 - L); a = a * (1 - g) + 0.020 * g; b = b * (1 - g) + 0.135 * g
    w = bgr(np.dstack([L, a, b]))
    T = light + (1 - light) * w ** 0.75
    m = T.mean(axis=2, keepdims=True)
    T = 1 - (1 - T) * (0.62 + 0.72 * (1 - np.clip((m - 0.45) / 0.5, 0, 1)))
    T = 1 - (1 - T) * (0.80 + 0.46 * noise([(140, 1), (45, 0.7), (14, 0.35)], seed + 21)[..., None])
    rim = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(wash.mean(axis=2), (0, 0), 2.2), cv2.CV_32F)), (0, 0), 1.1)
    T = T * (1 - 0.10 * np.clip(rim / (np.percentile(rim, 99) + 1e-6), 0, 1)[..., None])
    res = PAPER * np.clip(T, 0, 1)
    if sky.max() > 0:
        low = max(0.25, float(np.percentile(Y[sky > 0.5], 97)))
        y = np.clip(Y / low, 0, 1)
        cloud = step(0.42, 0.86, noise([(300, 1), (130, 0.7), (50, 0.35), (18, 0.12)], seed + 31) + 0.08 * y)
        sL = cv2.GaussianBlur(lab(wash)[..., 0], (0, 0), 6)  # fotoğraftaki bulut da boyasız kalır
        ref = float(np.percentile(sL[sky > 0.5], 35))
        cloud = np.maximum(cloud, step(ref + 0.08, ref + 0.20, sL))
        s = (0.76 - 0.56 * y ** 1.1) * (1 - 0.78 * cloud) * (0.80 + 0.40 * noise([(90, 0.6), (26, 1), (9, 0.6), (4, 0.35)], seed + 32))
        blue = mix(lch(0.74, 0.098, 240), lch(0.87, 0.052, 248), y)
        res = mix(res, mix(np.broadcast_to(PAPER, res.shape), blue, np.clip(s, 0, 0.9)), sky)
    return res


def linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((np.maximum(v, 0) + 0.055) / 1.055) ** 2.4)


def paint_night(wash, sky, sat, earth, lamp, ground, gold, seed):
    """Gece: gündüz fotoğrafının ışığı değiştirilir. Aydınlık yüzler sarı lamba ışığında, gölgeler ay ışığında çivit mavisi"""
    Y, X = (v.astype(np.float32) for v in np.mgrid[0:H, 0:W])
    y0 = max(0.35, float(np.percentile(Y[sky > 0.5], 95)) / H if sky.max() > 0 else 0.6)
    y = np.clip(Y / H / y0, 0, 1)
    grain = noise([(150, 1), (46, 0.7), (12, 0.45), (4, 0.25)], seed + 41) - 0.5
    # Yapının göğe değen kenarına gündüzün parlak göğü karışmıştır: gece açık bir hâle bırakmasın, içteki renk dışa taşınır
    inner = (cv2.dilate(sky, np.ones((9, 9), np.uint8)) < 0.03).astype(np.float32)
    near = cv2.GaussianBlur(inner, (0, 0), 4)[..., None]
    fill = np.where(near > 0.02, cv2.GaussianBlur(wash * inner[..., None], (0, 0), 4) / np.maximum(near, 1e-3), INK)
    wash = mix(np.where((near > 0.02) & (fill < wash), fill, np.where(near > 0.02, wash, INK)).astype(np.float32), wash, inner)
    x = lab(wash)
    k = sat * 0.95
    x = np.dstack([x[..., 0], *soil(x[..., 1] * k, x[..., 2] * k, earth)])
    v = linear(bgr(x))
    lum = cv2.GaussianBlur(x[..., 0], (0, 0), 2)
    lit = np.clip(step(0.34, 0.86, lum) * lamp, 0, 1.25) * (1 - 0.30 * np.clip((Y / H - 0.72) / 0.28, 0, 1)) * (1 + 0.35 * grain)
    if ground:
        lit = lit * (1 - 0.72 * step(ground - 0.03, ground + 0.05, Y / H))
    glow, moon = np.array([0.52, 0.80, 0.98], np.float32), np.array([0.44, 0.27, 0.20], np.float32)
    v = v * (moon * (0.55 + 0.45 * (1 - lit[..., None])) + glow * 0.92 * lit[..., None]) + np.array([0.030, 0.013, 0.009], np.float32)
    res = np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-6) ** (1 / 2.4) - 0.055)
    for x0, y1, x1, y2 in gold:
        zone = np.zeros((H, W), np.float32); zone[int(y1 * H):int(y2 * H), int(x0 * W):int(x1 * W)] = 1
        g = cv2.GaussianBlur(zone, (0, 0), 3) * step(0.004, 0.030, lab(wash)[..., 2]) * step(0.22, 0.46, x[..., 0])
        res = mix(res, bgr(np.dstack([0.40 + 0.55 * x[..., 0], np.full_like(lum, 0.022), np.full_like(lum, 0.125)])), g)
    night = mix(lch(0.235, 0.052, 266), lch(0.415, 0.066, 250), y ** 1.7) * (1 + 0.34 * grain[..., None])
    halo = cv2.GaussianBlur(lit * (1 - sky), (0, 0), 42)
    night = night + np.array([0.06, 0.17, 0.27], np.float32) * halo[..., None]
    r = np.random.default_rng(seed + 51)  # yıldızlar
    star = np.zeros((H, W), np.float32)
    for _ in range(38):
        cx, cy, q = int(r.uniform(0.04, 0.96) * W), int(r.uniform(0.02, 0.8) * y0 * H), r.uniform(0.3, 1.0)
        cv2.circle(star, (cx, cy), 1 if q < 0.85 else 2, float(q), -1, cv2.LINE_AA)
    star = cv2.GaussianBlur(star, (0, 0), 0.8) * (1 - 0.7 * y)
    night = mix(night, np.broadcast_to(CHALK, res.shape), np.clip(star, 0, 0.9))
    return np.clip(mix(res, night, sky), 0, 1)


def draw(path, crop=(0, 0, 1, 1), side=0.0, pad=(0, 0), wipe=(), mono=0.0, line=1.0, sat=1.22, light=0.42, calm=0.35, earth=0.0, lift=0.0,
         lamp=1.0, ground=0.0, gold=(), tol=2.2, skyline=1.0, clouds=(), open=(), solid=()):
    """(gündüz BGRA, gece BGRA, çizgi alfa)"""
    seed = zlib.crc32(path.stem.encode()) % 1000  # her yapının bulutu ayrı
    im = frame(path, crop, side, pad, wipe, mono)
    den = cv2.fastNlMeansDenoisingColored(im, None, 5, 5, 5, 15).astype(np.float32) / 255
    sky = sky_mask(im, tol, skyline, clouds, open, solid)
    if lift:
        x = lab(den); x[..., 0] += lift * (1 - x[..., 0]) * np.exp(-((x[..., 0] - 0.45) / 0.22) ** 2) * (1 - sky)
        den = bgr(x)
    lines, bold = pen(den, line, calm, seed)
    wash = np.clip(kuwahara(cv2.bilateralFilter(den, 11, 0.10, 9)), 0, 1)
    mask, rim = edge()
    ink = lines * 0.92 * (1 - 0.7 * sky * step(0.5, 0.1, bold))
    # ── Gece: aydınlık yerde koyu mürekkep, karanlıkta yalnız yapının gökle sınırında açık çizgi
    res = paint_night(wash, sky, sat, earth, lamp, ground, gold, seed)
    dark = step(0.46, 0.30, lab(cv2.GaussianBlur(res, (0, 0), 1.5))[..., 0])
    rimline = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(sky, (0, 0), 1.3), cv2.CV_32F)), (0, 0), 0.8)
    rimline = np.clip(rimline / (np.percentile(rimline, 99.2) + 1e-6), 0, 1)
    n = mix(res, np.broadcast_to(INK * 0.8, res.shape), ink * 0.86 * (1 - 0.35 * dark))
    n = mix(n, np.broadcast_to(CHALK, res.shape), bold * rimline * 0.55 * dark)
    n = n * (1 - 0.20 * rim[..., None])
    # ── Gündüz
    res = paint_day(wash, sky, sat, light, earth, gold, seed) * (1 - 0.055 * rim[..., None])
    res = np.clip(mix(res, np.broadcast_to(INK, res.shape), ink), 0, 1)
    # Kâğıt rengini saydamlığa çevir: açık yerlerde uygulamanın kâğıdı görünür
    a = np.clip(((PAPER - res) / PAPER).max(axis=2), 0, 1)
    a = np.where(a < 0.035, 0, a)
    c = np.where(a[..., None] > 0, (res - PAPER * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
    return np.dstack([np.clip(c, 0, 1), a * mask]), np.dstack([np.clip(n, 0, 1), mask]), ink * mask


def save(rgba, out, quality, alpha_quality=62):
    im = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)).save(out, 'WEBP', quality=quality, alpha_quality=alpha_quality, method=6)
    print(out.name, out.stat().st_size // 1024, 'KB', flush=True)


def one(job):
    src, out, k = job
    cv2.setNumThreads(1)
    day, night, ink = draw(src / f'{k}.jpg', **OPT.get(k, {}))
    save(day, out / f'{k}-d.webp', 60)
    save(night, out / f'{k}-n.webp', 60, 80)
    a = cv2.resize(ink, (LINE_W, round(LINE_W * H / W)), interpolation=cv2.INTER_AREA)
    save(np.dstack([np.full(a.shape + (3,), INK, np.float32), np.where(a < 0.07, 0, a)]), out / f'{k}-cizgi.webp', 20, 40)


def main():
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    keys = sys.argv[3:] or sorted(p.stem for p in src.glob('*.jpg'))
    with multiprocessing.Pool(min(len(keys), 4)) as pool:
        pool.map(one, [(src, out, k) for k in keys], chunksize=1)


if __name__ == '__main__':
    main()
