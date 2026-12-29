"""Fotoğraftan kalem ve suluboya çizimi (0.29.0): ana sayfadaki İslam eseri çizimleri buradan çıkar.

Yapay zeka kullanılmaz; adımlar: kenar yönünü izleyen mürekkep çizgisi (akış tabanlı DoG), leke lekeleşmesi (Kuwahara),
boyanın yoğunluk dalgası ve kenarda birikmesi, düzensiz suluboya kenarı. Çıktı saydam zeminlidir: açık yerlerde
uygulamanın kendi kâğıdı görünür, her palete uyar. Koyu temada altına `zemin.webp` konur.

Her çizim iki dosyadır: `<anahtar>.webp` (bitmiş resim) ve `<anahtar>-cizgi.webp` (yalnız mürekkep çizgileri). Uygulama
açılırken önce kalem çizgileri çeker, sonra boya yayılır (components/PenDraw).

Kaynak fotoğraflar src/data/landmarks.ts'teki serbest lisanslı fotoğraflardır; çizim uyarlamadır, aynı lisansı taşır ve
ekranda çeken yazılır (docs/VERI-KAYNAKLARI.md).

Kullanım (numpy, opencv-python-headless, pillow gerekir):
  python3 -I tools/pen/draw.py <fotoğraf klasörü> assets/cizim [anahtar …]
Klasörde `<anahtar>.jpg` beklenir (haram-d, haram-n, …; d gündüz, n gece). Anahtar verilmezse klasördeki hepsi çizilir.
"""
import math
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image

W, H = 960, 686
LINE_W = 720  # çizgi dosyasının eni: ekranda bir iki saniye durur, küçük olsun
PAPER = np.array([0.843, 0.929, 0.973], np.float32)  # BGR #F8EDD7
INK = np.array([0.105, 0.145, 0.205], np.float32)    # koyu kahve mürekkep

# Kırpma (x0, y0, x1, y1 oran) ve ayarlar: yapı ortada ve büyük dursun, öndeki yol, inşaat bandı, direk dışarıda kalsın.
# `side`: iki yana gökyüzü payı (oran); kenardaki minare suluboyanın solan kenarına denk gelmesin.
# Kareden geniş fotoğrafın üstü gökyüzüyle uzatılır, eni kesilmez.
OPT = {
    'haram-d': dict(crop=(0, 0.0, 1, 0.952)),
    'haram-n': dict(crop=(0.04, 0.0, 0.96, 1.0)),
    'nur-d': dict(crop=(0.205, 0.03, 0.92, 0.70), sky=0.42, sat=2.6, line=0.95, light=0.46),
    'nebevi-d': dict(crop=(0.0, 0.0, 1.0, 0.952)),
    'nebevi-n': dict(crop=(0.0, 0.0, 1.0, 0.952)),
    'kuba-d': dict(crop=(0.0, 0.0, 1.0, 0.94), side=0.03),
    'kibleteyn-d': dict(crop=(0.02, 0.0, 1.0, 0.96)),
    'ayasofya-d': dict(side=0.01),
    'ayasofya-n': dict(side=0.01),
    'suleymaniye-d': dict(crop=(0.0, 0.0, 1.0, 0.952), side=0.02),
    'sultanahmet-d': dict(side=0.04),
    'sultanahmet-n': dict(side=0.05),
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
    """Suluboyanın düzensiz kenarı; bütün çizimlerde aynı (koyu temadaki zemin lekesi de bu biçimde)"""
    X, Y = np.meshgrid(np.linspace(0, 1, W, dtype=np.float32), np.linspace(0, 1, H, dtype=np.float32))
    d = np.minimum(np.minimum(X / 0.11, (1 - X) / 0.11), np.minimum((Y + 0.02) / 0.13, (1 - Y) / 0.15))
    n = noise([(190, 1.0), (75, 0.6), (30, 0.35), (12, 0.15)], 8)
    return np.clip((np.minimum(d, 1.6) + (n - 0.5) * 1.15 - 0.36) / 0.16, 0, 1)


def draw(path, night, crop=(0, 0, 1, 1), side=0.0, sky=0.0, line=1.0, sat=1.18, light=None, seed=3):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    im = im[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)]
    if side:
        sx = int(side * im.shape[1]); im = cv2.copyMakeBorder(im, 0, 0, sx, sx, cv2.BORDER_REFLECT)
    h, w = im.shape[:2]
    if w / h > W / H:
        im = cv2.copyMakeBorder(im, int(w * H / W) - h, 0, 0, 0, cv2.BORDER_REPLICATE)
    else:
        nh = int(w * H / W); y = int((h - nh) * 0.45); im = im[y:y + nh]
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC if im.shape[1] < W else cv2.INTER_AREA)
    den = cv2.fastNlMeansDenoisingColored(im, None, 5, 5, 5, 15).astype(np.float32) / 255
    # ── Mürekkep: kalın hat ve ince ayrıntı
    lum = cv2.cvtColor(den, cv2.COLOR_BGR2LAB)[:, :, 0] / 100
    lum = cv2.createCLAHE(2.0, (6, 6)).apply((lum * 255).astype(np.uint8)).astype(np.float32) / 255
    base = cv2.bilateralFilter(lum, 9, 0.12, 5)
    ink = lambda d, lo, hi: np.clip((hi - d) / (hi - lo), 0, 1)
    bold = ink(strokes(base, 1.2, 0.99, 4.0, 2.5), -0.030, 0.000) ** 1.3
    fine = ink(strokes(base, 0.75, 0.985, 2.2, 1.6), -0.032, -0.004) ** 1.4
    lines = 1 - (1 - bold) * (1 - 0.6 * fine)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    lines = cv2.remap(lines, X + (noise([(60, 1), (22, 0.5)], seed + 11) - 0.5) * 5, Y + (noise([(60, 1), (22, 0.5)], seed + 12) - 0.5) * 5, cv2.INTER_LINEAR)
    lines = np.clip(lines * (0.72 + 0.45 * noise([(90, 1), (30, 0.7)], seed + 13)) * line, 0, 1)
    # ── Suluboya
    wash = np.clip(kuwahara(cv2.bilateralFilter(den, 11, 0.10, 9)), 0, 1)
    hsv = cv2.cvtColor(wash, cv2.COLOR_BGR2HSV); hsv[:, :, 1] = np.clip(hsv[:, :, 1] * sat, 0, 1)
    wash = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    light = light if light is not None else 0.30 if night else 0.42
    T = light + (1 - light) * wash ** (0.62 if night else 0.75)
    m = T.mean(axis=2, keepdims=True)
    T = 1 - (1 - T) * (0.55 + 0.75 * (1 - np.clip((m - 0.45) / 0.5, 0, 1)))
    T = 1 - (1 - T) * (0.78 + 0.5 * noise([(140, 1), (45, 0.7), (14, 0.35)], seed + 21)[..., None])
    rim = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(wash.mean(axis=2), (0, 0), 2.2), cv2.CV_32F)), (0, 0), 1.1)
    T = T * (1 - 0.10 * np.clip(rim / (np.percentile(rim, 99) + 1e-6), 0, 1)[..., None])
    if sky:  # düz gri gökyüzü boyasız kâğıda döner: `sky` yüksekliğinin üstü tümüyle, altında açık renkli yerler
        clear = np.maximum(np.clip((m - 0.80) / 0.05, 0, 1), np.clip((sky * H - Y) / (0.03 * H), 0, 1)[..., None])
        T = 1 - (1 - T) * (1 - clear)
    res = np.clip(PAPER * np.clip(T, 0, 1) * (1 - lines[..., None] * 0.92) + INK * lines[..., None] * 0.92, 0, 1)
    # ── Kâğıt rengini saydamlığa çevir: açık yerlerde uygulamanın kâğıdı görünür
    a = np.clip(((PAPER - res) / PAPER).max(axis=2), 0, 1)
    a = np.where(a < 0.035, 0, a)
    c = np.where(a[..., None] > 0, (res - PAPER * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
    return np.dstack([np.clip(c, 0, 1), a]), lines * 0.92


def save(rgba, out, quality, alpha_quality=62):
    im = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)).save(out, 'WEBP', quality=quality, alpha_quality=alpha_quality, method=6)
    print(out.name, out.stat().st_size // 1024, 'KB', flush=True)


def main():
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    keys = sys.argv[3:] or sorted(p.stem for p in src.glob('*.jpg'))
    mask = edge()
    for k in keys:
        if k == 'zemin':
            for name, rgb, op in (('zemin', '#D8C49C', 1.0), ('gece', '#16264A', 0.46)):
                bgr = [int(rgb[i:i + 2], 16) / 255 for i in (5, 3, 1)]
                save(np.dstack([np.full((H, W, 3), bgr, np.float32), mask * op]), out / f'{name}.webp', 40)
            continue
        img, lines = draw(src / f'{k}.jpg', k.endswith('-n'), **OPT.get(k, {}))
        img[..., 3] *= mask
        save(img, out / f'{k}.webp', 58)
        a = cv2.resize(lines * mask, (LINE_W, round(LINE_W * H / W)), interpolation=cv2.INTER_AREA)
        save(np.dstack([np.full(a.shape + (3,), INK, np.float32), np.where(a < 0.07, 0, a)]), out / f'{k}-cizgi.webp', 20, 40)


main()
