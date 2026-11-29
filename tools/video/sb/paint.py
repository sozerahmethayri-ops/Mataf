# Boyama araçları: gürültü, bulanıklaştırma, suluboya yıkaması, mürekkep çizgisi, kare sonrası suluboya.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _box(a, r, axis):
    if r < 1:
        return a
    a = np.moveaxis(a, axis, 0)
    n = a.shape[0]
    p = np.concatenate([np.repeat(a[:1], r + 1, 0), a, np.repeat(a[-1:], r, 0)], 0)
    c = np.cumsum(p, 0, dtype=np.float32)
    out = (c[2 * r + 1:] - c[:n]) / np.float32(2 * r + 1)
    return np.moveaxis(out, 0, axis)


def fblur(a, sigma):
    """Kayan noktalı dizi için Gauss'a yakın bulanıklaştırma (üç kutu)."""
    if sigma <= 0.3:
        return a
    w = math.sqrt(4 * sigma * sigma + 1)
    r = max(1, int(round((w - 1) / 2)))
    a = a.astype(np.float32, copy=False)
    for _ in range(3):
        a = _box(a, r, 0)
        a = _box(a, r, 1)
    return a


def noise(h, w, cell, seed):
    """[0,1] düzgün değer gürültüsü; hücre boyu piksel."""
    r = np.random.default_rng(seed)
    gh, gw = h // cell + 4, w // cell + 4
    small = r.random((gh, gw)).astype(np.float32)
    im = Image.fromarray(small, 'F').resize((gw * cell, gh * cell), Image.BICUBIC)
    a = np.asarray(im, np.float32)[cell:cell + h, cell:cell + w]
    return a


def fbm(h, w, octaves, seed):
    acc = np.zeros((h, w), np.float32)
    tot = 0.0
    for i, (cell, amp) in enumerate(octaves):
        acc += noise(h, w, max(1, int(cell)), seed * 31 + i) * amp
        tot += amp
    acc /= tot
    # 0..1 aralığına yay
    lo, hi = np.percentile(acc, 1), np.percentile(acc, 99)
    return np.clip((acc - lo) / max(1e-6, hi - lo), 0, 1)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def hexrgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


# ---------- 2B boyama ----------
def poly_mask(size, pts, ss=2, wobble=0.0, seed=0, blur=0.0):
    """Çokgen maskesi (0..1), ss kat örnekleme; wobble: kenar titremesi (piksel)."""
    w, h = size
    pts = np.asarray(pts, np.float64)
    if wobble > 0:
        # kenarları böl ve dik yönde gürültüyle oynat
        out = []
        r = np.random.default_rng(seed)
        ph = r.random(4) * 10
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            L = np.hypot(*(b - a))
            k = max(1, int(L / 10))
            for j in range(k):
                t = j / k
                p = a + (b - a) * t
                nx, ny = -(b - a)[1] / (L + 1e-9), (b - a)[0] / (L + 1e-9)
                s = p[0] * 0.031 + p[1] * 0.027
                d = wobble * (0.6 * math.sin(s + ph[0]) + 0.4 * math.sin(2.7 * s + ph[1]) + 0.3 * math.sin(6.1 * s + ph[2]))
                out.append((p[0] + nx * d, p[1] + ny * d))
        pts = np.array(out)
    im = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts * ss], fill=255)
    if ss > 1:
        im = im.resize((w, h), Image.BOX)
    m = np.asarray(im, np.float32) / 255.0
    if blur > 0:
        m = fblur(m, blur)
    return m


def wash(canvas, mask, color, density=0.85, edge=0.35, var=0.18, seed=0, gran=0.12, edge_r=5):
    """Suluboya yıkaması: çarpma kipi, kenarda pigment birikmesi, düzensiz yoğunluk."""
    h, w = mask.shape
    col = np.asarray(color, np.float32)
    lf = noise(h, w, 90, seed) * 0.6 + noise(h, w, 31, seed + 1) * 0.4
    hf = noise(h, w, 3, seed + 2)
    e = np.clip(mask - fblur(mask, edge_r), 0, 1) * 2.2
    d = mask * (1 - var + 2 * var * lf) + edge * e
    d = d * (1 + gran * (hf - 0.5) * 2)
    d = np.clip(d * density, 0, 1)[..., None]
    canvas *= (1 - d) + d * col
    return canvas


def over(canvas, mask, color, alpha=1.0):
    a = (mask * alpha)[..., None]
    canvas *= (1 - a)
    canvas += a * np.asarray(color, np.float32)
    return canvas


def ink_polyline(draw, pts, width, color, alpha=0.85, ss=2, seed=0, jitter=0.0, closed=False):
    """Elle çizilmiş görünümlü mürekkep çizgisi (PIL Draw RGBA üstüne, ss ölçekli)."""
    pts = [tuple(p) for p in pts]
    if closed:
        pts = pts + [pts[0]]
    if len(pts) < 2:
        return
    r = np.random.default_rng(seed)
    col = tuple(int(c * 255) for c in color) + (int(alpha * 255),)
    out = []
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i]), np.array(pts[i + 1])
        L = np.hypot(*(b - a))
        k = max(1, int(L / (14 * ss)))
        nrm_ = np.array([-(b - a)[1], (b - a)[0]]) / (L + 1e-9)
        for j in range(k):
            t = j / k
            p = a + (b - a) * t + nrm_ * jitter * ss * (r.random() - 0.5)
            out.append(tuple(p))
    out.append(pts[-1])
    draw.line([(x * ss, y * ss) for x, y in out], fill=col, width=max(1, int(round(width * ss))), joint='curve')


# ---------- kare sonrası suluboya ----------
class Post:
    """Çizilmiş kareye (ss kat) suluboya etkisi: kenar titremesi, kenarda koyulaşma, pigment dalgası, granülasyon."""

    def __init__(self, W, H, ss=2, seed=7, wob=2.2, edge=0.55, pig=0.22, gran=0.14):
        self.W, self.H, self.ss = W, H, ss
        W2, H2 = W * ss, H * ss
        self.edge, self.pig, self.gran = edge, pig, gran
        dx = (noise(H2 // 2, W2 // 2, 22, seed) - 0.5) * 2 * wob * ss
        dy = (noise(H2 // 2, W2 // 2, 22, seed + 5) - 0.5) * 2 * wob * ss
        dx = np.asarray(Image.fromarray(dx, 'F').resize((W2, H2), Image.BILINEAR))
        dy = np.asarray(Image.fromarray(dy, 'F').resize((W2, H2), Image.BILINEAR))
        yy, xx = np.mgrid[0:H2, 0:W2]
        sx = np.clip(np.rint(xx + dx), 0, W2 - 1).astype(np.int32)
        sy = np.clip(np.rint(yy + dy), 0, H2 - 1).astype(np.int32)
        self.idx = (sy * W2 + sx).ravel()
        self.lf = (fbm(H, W, [(260, .5), (110, .3), (45, .2)], seed + 11) - 0.5) * 2
        self.hf = (fbm(H, W, [(2, .5), (5, .3), (11, .2)], seed + 13) - 0.5) * 2

    def apply(self, img, wobble=True):
        a = np.asarray(img, np.uint8)
        H2, W2 = a.shape[:2]
        if wobble:
            a = a.reshape(-1, 3)[self.idx].reshape(H2, W2, 3)
        im = Image.fromarray(a)
        if self.ss > 1:
            im = im.reduce(self.ss)
        c = np.asarray(im, np.float32) / 255.0
        b = np.asarray(im.filter(ImageFilter.GaussianBlur(2.6)), np.float32) / 255.0
        e = np.abs(c - b).mean(-1)
        e = np.clip(e * 6.0, 0, 1)
        d = 1 + self.edge * e + self.pig * self.lf + self.gran * self.hf
        d = d[..., None]
        c = c - (c - c * c) * (d - 1)
        return np.clip(c, 0, 1)


# ---------- arka plan (gökyüzü, bulut, dağ sırtı) ----------
def sky_gradient(h, w, stops):
    """stops: [(y oranı, renk)], yukarıdan aşağı."""
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, w, 3), np.float32)
    col = np.zeros((h, 3), np.float32)
    for k in range(3):
        col[:, k] = np.interp(ys, [s[0] for s in stops], [s[1][k] for s in stops])
    out[:] = col[:, None, :]
    return out


def cloud_mask(h, w, seed, cover=0.5, scale=1.0, flat=1.0):
    n = fbm(h, w, [(int(300 * scale), .45), (int(130 * scale), .3), (int(55 * scale), .17), (int(22 * scale), .08)], seed)
    m = smoothstep(1 - cover - 0.06, 1 - cover + 0.10, n)
    return m


def ridge_mask(h, w, base_y, amp, seed, rough=0.5, peaks=3.0):
    """Dağ silueti maskesi: base_y taban hizası (px), amp yükseklik (px)."""
    r = np.random.default_rng(seed)
    x = np.arange(w)
    prof = np.zeros(w)
    for k, (f, a) in enumerate(((peaks / w, 1.0), (peaks * 2.3 / w, 0.45 * rough + 0.2), (peaks * 6 / w, 0.22 * rough),
                                (peaks * 17 / w, 0.08 * rough))):
        ph = r.random() * 6.28
        prof += a * (0.5 + 0.5 * np.sin(2 * np.pi * f * x + ph + 0.6 * np.sin(2 * np.pi * f * 0.37 * x + ph * 1.7)))
    prof = prof / prof.max()
    top = base_y - amp * prof
    yy = np.arange(h)[:, None]
    m = np.clip(yy - top[None, :] + 0.5, 0, 1).astype(np.float32)
    return m


def bolt(draw, x0, y0, x1, y1, seed, ss=1, width=3.0, col=(255, 255, 250, 255), branches=3):
    r = np.random.default_rng(seed)

    def seg(a, b, w, depth):
        pts = [a]
        n = 9
        for k in range(1, n):
            t = k / n
            p = (a[0] + (b[0] - a[0]) * t + r.normal(0, 16 * (1 - t * 0.5)), a[1] + (b[1] - a[1]) * t)
            pts.append(p)
        pts.append(b)
        draw.line([(x * ss, y * ss) for x, y in pts], fill=col, width=max(1, int(w * ss)), joint='curve')
        if depth > 0:
            for _ in range(branches if depth == 2 else 1):
                i = int(r.integers(2, n - 2))
                p = pts[i]
                q = (p[0] + r.normal(0, 60), p[1] + abs(r.normal(90, 30)))
                seg(p, q, w * 0.55, depth - 1)
    seg((x0, y0), (x1, y1), width, 2)


class Backdrop:
    """Elle boyanmış gökyüzü + dağ; kameranın ufkuna ve yönüne göre kaydırılır."""

    def __init__(self, img, horizon_y, yaw0, lit=None):
        self.img = img          # float (Hb, Wb, 3)
        self.hy = horizon_y
        self.yaw0 = yaw0
        self.u8 = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        self.lit = None if lit is None else Image.fromarray((np.clip(lit, 0, 1) * 255).astype(np.uint8))

    def view(self, cam, ss=2, k=0.0, draw=None):
        """Kameraya göre kırpılmış arka plan (ss kat); k: şimşek aydınlığı (0..1)."""
        import math as _m
        Hb, Wb = self.img.shape[:2]
        fh = np.array([cam.f[0], cam.f[1], 0.0]); fh /= np.linalg.norm(fh)
        P = cam.pos + fh * 1e5
        (xy,), _ = cam.proj(P[None])
        yaw = _m.atan2(fh[0], fh[1])
        dyaw = (yaw - self.yaw0 + _m.pi) % (2 * _m.pi) - _m.pi
        x0 = Wb / 2 - cam.W / 2 + cam.foc * dyaw
        x0 = min(max(x0, 0.0), Wb - cam.W)   # kenardan taşmasın (siyah şerit olmasın)
        y0 = self.hy - xy[1]
        T = (1, 0, x0, 0, 1, y0)
        im = self.u8.transform((cam.W, cam.H), Image.AFFINE, T, resample=Image.BILINEAR)
        if k > 0.01 and self.lit is not None:
            im2 = self.lit.transform((cam.W, cam.H), Image.AFFINE, T, resample=Image.BILINEAR)
            im = Image.blend(im, im2, min(1.0, k))
        if draw is not None:
            draw(im)
        return im.resize((cam.W * ss, cam.H * ss), Image.BILINEAR) if ss != 1 else im


def rain_streaks(W, H, t, fps, strength=1.0, slant=-0.22, seed=11):
    r = np.random.default_rng(int(t * fps) % 7 + seed)
    im = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(im)
    for i in range(int(380 * strength)):
        x = int(r.integers(-200, W + 200)); y = int(r.integers(-200, H))
        L = int(r.integers(50, 150))
        dr.line([(x, y), (x + L * slant, y + L)], fill=int(r.integers(50, 120)), width=int(r.integers(1, 3)))
    for i in range(int(60 * strength)):
        x = int(r.integers(-200, W + 200)); y = int(r.integers(-200, H))
        L = int(r.integers(160, 320))
        dr.line([(x, y), (x + L * slant, y + L)], fill=int(r.integers(40, 90)), width=int(r.integers(3, 5)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255.0


def glow(W, H, pts, rad, ss=1):
    """Işık halesi maskesi: pts [(x, y, şiddet)]."""
    im = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(im)
    for x, y, a in pts:
        rr = rad * (0.6 + 0.4 * a)
        dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=int(255 * min(1, a)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(rad * 0.9)), np.float32) / 255.0
