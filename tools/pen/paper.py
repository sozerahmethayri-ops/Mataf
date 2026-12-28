"""Parşömen dokusu (0.29.0): yarı saydam leke ve kenar koyulaşması. `C.bg` üstüne biner, bu yüzden her palette çalışır.
Kullanım: python3 -I tools/pen/paper.py  (numpy ve pillow gerekir) → assets/ink/paper-light.webp, paper-dark.webp"""
import pathlib
import numpy as np
from PIL import Image

W, H = 360, 720
OUT = pathlib.Path(__file__).resolve().parents[2] / 'assets' / 'ink'


def noise(scales, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    for s, a in scales:
        g = r.random((int(H / s) + 3, int(W / s) + 3)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((W + int(2 * s), H + int(2 * s)), Image.BICUBIC)
        out += a * np.asarray(im, np.float32)[:H, :W] / 255
    out -= out.min()
    return out / out.max()


def vignette(power):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = np.minimum(x, W - 1 - x) / W
    dy = np.minimum(y, H - 1 - y) / H
    side = np.exp(-dx / 0.07) * 0.75 + np.exp(-dy / 0.05) * 0.55
    return np.clip(side, 0, 1) ** power


def save(name, dark_rgb, light_rgb, dark, light):
    # Koyu lekeler ile açık lekeler tek görüntüde: renk ikisinin ağırlıklı ortası, saydamlık toplamı
    a = np.clip(dark + light, 0, 1)
    w = (dark / np.maximum(a, 1e-5))[..., None]
    rgb = np.array(dark_rgb, np.float32) * w + np.array(light_rgb, np.float32) * (1 - w)
    dither = np.random.default_rng(3).random((H, W)) - 0.5  # bantlaşma olmasın
    alpha = np.clip(a * 255 + dither, 0, 255)
    im = Image.fromarray(np.dstack([rgb, alpha]).round().astype(np.uint8), 'RGBA')
    im.save(OUT / name, 'WEBP', quality=80, alpha_quality=100, method=6)
    print(name, (OUT / name).stat().st_size // 1024, 'KB')


OUT.mkdir(parents=True, exist_ok=True)
cloud = noise([(173, 1), (80, 0.8), (32, 0.45), (13, 0.2)], 11)
spots = noise([(60, 1), (23, 0.7), (8, 0.35)], 12)
edge = vignette(1.0)
save('paper-light.webp', (132, 96, 48), (255, 253, 244),
     dark=0.10 * np.clip(cloud - 0.45, 0, 1) + 0.05 * np.clip(spots - 0.62, 0, 1) + 0.17 * edge,
     light=0.42 * np.clip(0.5 - cloud, 0, 1))
save('paper-dark.webp', (0, 0, 0), (214, 176, 112),
     dark=0.30 * edge + 0.10 * np.clip(0.5 - cloud, 0, 1),
     light=0.055 * np.clip(cloud - 0.4, 0, 1) + 0.03 * np.clip(spots - 0.6, 0, 1))
