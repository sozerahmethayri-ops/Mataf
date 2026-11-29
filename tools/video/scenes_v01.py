# Short 01 (1630: Kâbe'yi sel bastı) sahneleri. Her kare kendi motorumuzla (sb/) çizilir;
# yapay zekâ görseli kullanılmaz. render.py, kurgu planındaki (EDL) 'scene' adıyla buradaki işlevi çağırır.
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sb.geo import Cam, Painter, Light, Obj, Face, nrm, bearing_dir, clip_poly  # noqa: E402
from sb import models as M  # noqa: E402
from sb import paint as PT  # noqa: E402

# Boyut render.py'den (SB_SIZE, ör. 1920x1080); verilmezse Short (1080x1920)
W, H = (int(x) for x in os.environ.get('SB_SIZE', '1080x1920').split('x'))
FPS = 30
SS = 2


def ease(t):
    t = min(1.0, max(0.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def lerp(a, b, t):
    return a + (b - a) * t


def orbit(bearing, dist, height, target=(0, 0, 6.0), fov=44.0):
    p = bearing_dir(bearing) * dist
    return Cam((p[0], p[1], height), target, fov, W, H)


U, V = M.d(61), M.d(331)


def P2(u, v):
    return U * u + V * v


_POST = {}


def post():
    if 'p' not in _POST:
        _POST['p'] = PT.Post(W, H, ss=SS, wob=1.7)
    return _POST['p']


WORK = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
CACHE = os.environ.get('SB_CACHE') or os.path.join(WORK, 'sb_cache')
if (W, H) != (1080, 1920):   # başka boyutun arka planları ayrı klasörde
    CACHE = os.path.join(CACHE, f'{W}x{H}')


def cached_img(key, make):
    """Pahalı çizimi PNG olarak sakla (aynı çizimi her süreç yeniden yapmasın)."""
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, key + '.png')
    if os.path.exists(path):
        return Image.open(path).convert('RGB')
    im = make()
    tmp = path + f'.{os.getpid()}.tmp.png'
    im.save(tmp)
    os.replace(tmp, path)
    return im


def cached_arr(key, make):
    im = cached_img(key, lambda: Image.fromarray((np.clip(make(), 0, 1) * 255).astype(np.uint8)))
    return np.asarray(im, np.float32) / 255.0


# ---------- Osmanlı dönemi Mescid-i Haram çevresi ----------
COURT = (-58.0, 62.0, -92.0, 78.0)   # u0, u1, v0, v1 (Kâbe eksenlerine göre)
_R = np.random.default_rng(4)
HOUSES = []
for _k in range(150):
    side = _R.integers(0, 4)
    if side == 0:
        u, v = _R.uniform(-150, -66), _R.uniform(-170, 140)
    elif side == 1:
        u, v = _R.uniform(-150, 150), _R.uniform(-190, -100)
    elif side == 2:
        u, v = _R.uniform(70, 150), _R.uniform(-170, 140)
    else:
        u, v = _R.uniform(-150, 150), _R.uniform(86, 190)
    HOUSES.append((P2(u, v), _R.uniform(7, 14), _R.uniform(7, 12), _R.uniform(8, 19), 151 + _R.uniform(-10, 10),
                   [(0.88, 0.82, 0.70), (0.82, 0.73, 0.60), (0.92, 0.88, 0.78), (0.78, 0.68, 0.57), (0.86, 0.78, 0.66)][_k % 5]))
MINARETS = [(-58, 78), (62, 78), (-58, -92), (62, -92), (-58, -12), (62, 6), (2, 78)]


def visible(cam, p, margin=300):
    xy, z = cam.proj(np.array([p], np.float64))
    return z[0] > 1 and -margin < xy[0, 0] < W + margin and -margin < xy[0, 1] < H + margin * 2


def ottoman_env(cam, houses=True):
    objs = []
    u0, u1, v0, v1 = COURT
    sides = [((u0, v0), (u0, v1), U), ((u1, v1), (u1, v0), -U), ((u1, v0), (u0, v0), V), ((u0, v1), (u1, v1), -V)]
    for (a, b, inw) in sides:
        pa, pb = P2(*a), P2(*b)
        L = float(np.hypot(*(pb - pa)))
        fs, dm = M.arcade(pa, pb, inw, bays=int(L / 4.6))
        objs.append(Obj(fs, closed=False, layer=1, sort=False, anchor=np.r_[(pa + pb) / 2, 4]))
        for c, R in dm:
            if visible(cam, c, 120):
                objs.append(Obj([M.dome(cam, c, R, M.LIME)], closed=False, layer=1, anchor=c))
    for (u, v) in MINARETS:
        p = P2(u, v)
        if visible(cam, np.r_[p, 20], 400):
            objs.append(M.minaret(cam, p[0], p[1], 42.0))
    if houses:
        for (p, w, dp, h, rot, col) in HOUSES:
            if visible(cam, np.r_[p, h / 2], 250):
                objs.append(M.house(p[0], p[1], w, dp, h, rot, col))
    return objs


# ---------- gece fırtınası arka planı ----------
_BD = {}


def storm_backdrop():
    if 'storm' in _BD:
        return _BD['storm']
    Wb, Hb = int(W * 1.6), int(H * 1.5)
    hy = int(Hb * 0.56)
    cache = {}

    def make():
        cache['v'] = _storm_paint(Wb, Hb, hy)
        return cache['v'][0]
    c = cached_arr('bd_storm', make)
    lit = cached_arr('bd_storm_lit', lambda: cache['v'][1] if 'v' in cache else _storm_paint(Wb, Hb, hy)[1])
    bd = PT.Backdrop(c, hy, math.radians(18 + 180), lit=lit)
    _BD['storm'] = bd
    return bd


def _storm_paint(Wb, Hb, hy):
    c = PT.sky_gradient(Hb, Wb, [(0, (0.05, 0.06, 0.10)), (0.45, (0.10, 0.11, 0.16)), (hy / Hb, (0.22, 0.22, 0.25)), (1, (0.12, 0.12, 0.14))])
    m1 = PT.cloud_mask(Hb, Wb, 21, cover=0.62, scale=1.3)
    m2 = PT.cloud_mask(Hb, Wb, 22, cover=0.4, scale=0.8)
    yy = np.linspace(0, 1, Hb)[:, None]
    m1 = m1 * PT.smoothstep(0.62, 0.3, yy)
    m2 = m2 * PT.smoothstep(0.6, 0.2, yy)
    PT.wash(c, m1, (0.16, 0.18, 0.26), density=0.75, edge=0.5, seed=3)
    lit = c.copy()
    PT.over(c, m2 * 0.5, (0.04, 0.05, 0.08), 1.0)
    # şimşekte bulutların aydınlanmış hâli
    rim = np.clip(m1 - PT.fblur(m1, 18), 0, 1) * 2.5
    lit = c * 0.55 + np.array([0.58, 0.62, 0.78]) * (0.45 + 0.25 * m1[..., None]) + rim[..., None] * np.array([0.5, 0.55, 0.7]) * 0.35
    for img, k in ((c, 1.0), (lit, 1.9)):
        r1 = PT.ridge_mask(Hb, Wb, hy + 30, 300, 5, rough=0.6, peaks=2.2)
        r2 = PT.ridge_mask(Hb, Wb, hy + 40, 190, 9, rough=0.7, peaks=3.4)
        PT.over(img, r1, np.array([0.11, 0.12, 0.16]) * k, 0.96)
        PT.over(img, r2, np.array([0.07, 0.075, 0.09]) * k, 0.98)
    return c, lit


def bolt_on(im, x0, x1, y1, seed):
    """1x arka plan görüntüsüne ışıltılı şimşek çiz."""
    L = Image.new('L', im.size, 0)
    PT.bolt(ImageDraw.Draw(L), x0, -20, x1, y1, seed=seed, ss=1, width=2.4, col=255)
    halo = np.asarray(L.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255.0
    core = np.asarray(L.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
    a = np.asarray(im, np.float32) / 255.0
    a = a + halo[..., None] * np.array([0.55, 0.6, 0.85]) * 1.4 + core[..., None] * 0.9
    im.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))


def flash_curve(t, strikes):
    k = 0.0
    for ts, amp in strikes:
        for dt, a in ((0.0, 1.0), (0.13, 0.7), (0.29, 0.45)):
            x = t - ts - dt
            if x >= 0:
                k += amp * a * math.exp(-x * 9.0)
    return min(1.4, k)


# ---------- su (yükselen sel) ----------
def water_pass(pt, cam, objs, faces, light, h, t, bd_img=None, col=(0.16, 0.15, 0.13), refl_k=0.55, turb=0.18,
               ring_n=160, debris=True):
    """Önce suyun altındaki parçalar çizilmiş olmalı (pt üstünde). Yansıma, yüzey, halkalar; sonra çağıran üst parçaları çizer."""
    W2, H2 = W * SS, H * SS
    # yansıma (1x): aynalanmış sahne + ufka göre ters çevrilmiş gökyüzü
    pr = Painter(cam, ss=1, bg=(0.06, 0.06, 0.07))
    if bd_img is not None:
        a = np.asarray(bd_img.resize((W, H), Image.BILINEAR), np.float32)
        fh = np.array([cam.f[0], cam.f[1], 0.0]); fh /= np.linalg.norm(fh)
        (hxy,), _ = cam.proj((cam.pos + fh * 1e5)[None])
        hz = hxy[1]
        ys = np.clip((2 * hz - np.arange(H)).astype(int), 0, H - 1)
        pr.img = Image.fromarray(a[ys].astype(np.uint8))
        pr.d = ImageDraw.Draw(pr.img, 'RGBA')
    pr.fog = pt.fog
    mf = pr.order_mirror(objs, h)
    pr.draw(mf, light, clip=(np.array([0, 0, -1.0]), -h), mirror=h, ink=False, flat=True)
    R = np.asarray(pr.img, np.float32) / 255.0
    # dalgacık: satıra göre yatay kayma, aşağı doğru sürünme
    yy = np.arange(H)
    amp = 1.5 + 5.0 * np.clip((yy - H * 0.45) / (H * 0.55), 0, 1)
    dx = (amp * np.sin(yy * 0.21 + t * 4.1) + amp * 0.6 * np.sin(yy * 0.057 - t * 2.3)).astype(int)
    xs = np.clip(np.arange(W)[None, :] + dx[:, None], 0, W - 1)
    R = R[yy[:, None], xs]
    R = (R + np.roll(R, 3, 0) + np.roll(R, 6, 0) + np.roll(R, 10, 0)) / 4
    under = np.asarray(pt.img.reduce(SS), np.float32) / 255.0
    base = np.asarray(col, np.float32)
    wcol = base * (1 - turb) + under * turb
    # ufka yaklaştıkça yansıma artar (Fresnel)
    fr = refl_k + (1 - refl_k) * 0.5 * np.clip((H * 0.75 - yy) / (H * 0.5), 0, 1)
    out = wcol * (1 - fr[:, None, None]) + R * fr[:, None, None]
    # rüzgârla oynayan parıltı çizgileri
    gl = PT.noise(H // 4, W // 4, 6, int(t * 7) % 50 + 3)
    gl = np.asarray(Image.fromarray(gl, 'F').resize((W, H), Image.BILINEAR))
    out = out + np.clip(gl - 0.72, 0, 1)[..., None] * 0.35 * R.mean(-1, keepdims=True)
    out = np.asarray(Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((W2, H2), Image.BILINEAR))
    # su yüzeyi maskesi
    quad = np.array([(-900, -900, h), (900, -900, h), (900, 900, h), (-900, 900, h)], np.float64)
    q = clip_poly(quad, cam.f, float(cam.f @ cam.pos) + 0.3)
    m = Image.new('L', (W2, H2), 0)
    if q is not None:
        xy, _ = cam.proj(q)
        ImageDraw.Draw(m).polygon([tuple(p * SS) for p in xy], fill=255)
    pt.img.paste(Image.fromarray(out), (0, 0), m)
    pt.d = ImageDraw.Draw(pt.img, 'RGBA')
    # yağmur halkaları
    r = np.random.default_rng(77)
    n = ring_n
    bx = r.uniform(-45, 45, n); by = r.uniform(-20, 70, n); birth = r.uniform(0, 0.6, n)
    for i in range(n):
        age = (t + birth[i]) % 0.6
        rad = 0.1 + age * 0.8
        a = max(0.0, 1 - age / 0.6) * 0.55
        ring = np.array([(bx[i] + rad * math.cos(k * math.pi / 6), by[i] + rad * math.sin(k * math.pi / 6), h) for k in range(12)])
        z = cam.depth(ring.mean(0))
        if z < 2:
            continue
        xy, _ = cam.proj(ring)
        pt.d.line([tuple(p * SS) for p in np.vstack([xy, xy[:1]])], fill=(190, 198, 210, int(200 * a)), width=max(1, int(0.8 * SS)))
    if debris:
        r = np.random.default_rng(91)
        for i in range(16):
            x0, y0 = r.uniform(-40, 40), r.uniform(-15, 60)
            vx, vy = -0.9 + r.normal(0, 0.2), -0.25 + r.normal(0, 0.1)
            L, wdt = r.uniform(0.8, 2.2), r.uniform(0.15, 0.35)
            ang = r.uniform(0, 6.28) + t * r.normal(0, 0.15)
            cx, cy = x0 + vx * t, y0 + vy * t
            ca, sa = math.cos(ang), math.sin(ang)
            pts = np.array([(cx + ca * L / 2 - sa * wdt / 2, cy + sa * L / 2 + ca * wdt / 2, h + 0.02), (cx - ca * L / 2 - sa * wdt / 2, cy - sa * L / 2 + ca * wdt / 2, h + 0.02),
                            (cx - ca * L / 2 + sa * wdt / 2, cy - sa * L / 2 - ca * wdt / 2, h + 0.02), (cx + ca * L / 2 + sa * wdt / 2, cy + sa * L / 2 - ca * wdt / 2, h + 0.02)])
            if cam.depth(pts.mean(0)) < 2:
                continue
            xy, _ = cam.proj(pts)
            pt.d.polygon([tuple(p * SS) for p in xy], fill=(48, 36, 26, 230))


def kaaba_hull(cam, height=M.HEIGHT):
    pts = np.array([[p[0], p[1], z] for p in M.BASE for z in (0, height)])
    xy, _ = cam.proj(pts)
    # dışbükey zarf
    P = sorted(map(tuple, xy))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])


def inside(poly, p):
    n = len(poly)
    s = 0
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        c = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if c != 0:
            if s == 0:
                s = 1 if c > 0 else -1
            elif (c > 0) != (s > 0):
                return False
    return True


def foam_line(pt, cam, h, walls=(0, 1, 2, 3)):
    """Suyun duvara değdiği yerde ince açık çizgi (görünen yüzlerde)."""
    if h <= 0.05 or h >= M.HEIGHT:
        return
    for i in walls:
        nn = M.wall_normal(i)
        a = M.at_wall(i, 0, h) + nn * 0.05
        b = M.at_wall(i, M.wall_len(i), h) + nn * 0.05
        if np.dot(nn, (a + b) / 2 - cam.pos) > 0:
            continue
        xy, z = cam.proj(np.array([a, b]))
        if min(z) < 1:
            continue
        pt.d.line([tuple(p * SS) for p in xy], fill=(214, 216, 220, 150), width=int(2.2 * SS))


# ---------- A: 1630, gece seli ----------
STRIKES_A = [(0.9, 1.0), (2.7, 0.3), (4.55, 0.95)]


def scene_flood(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(19, 15, p), lerp(76, 61, p), lerp(17.5, 14.5, p), (0, 0, lerp(5.6, 6.3, p)), 44)
    h = 0.35 + 6.05 * ease((t - 0.1) / 5.0) + 0.04 * max(0, t - 5.1)
    k = flash_curve(t, STRIKES_A)
    bd = storm_backdrop()
    act = [ts for ts, a in STRIKES_A if a > 0.5 and 0 <= t - ts < 0.26]
    drawf = None
    if act:
        ts = act[0]
        sx = 250 if ts < 2 else 830
        drawf = lambda im: bolt_on(im, sx, sx + (90 if ts < 2 else -70), 640, int(ts * 10) + 1)
    img_bg = bd.view(cam, SS, k=k, draw=drawf)
    g0 = Face([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], (0.42, 0.38, 0.33), ink=False)
    objs = [Obj([g0], closed=False, layer=0)]
    objs += ottoman_env(cam)
    objs.append(Obj(M.kaaba_kiswa(), closed=True, layer=2, name='kaaba'))
    objs.append(Obj(M.hijr_wall(), closed=False, layer=2, anchor=(-2, 9, 0)))
    objs.append(Obj(M.shadirvan(), closed=False, layer=2))
    objs.append(Obj(M.mizab(), closed=False, layer=2))
    lobjs, lamps = M.lamp_ring(cam, water=h)
    objs += lobjs
    # ışık: gece, şimşek ve kandiller
    pts = []
    near = sorted(lamps, key=lambda l: np.linalg.norm(l[0][:2] - cam.pos[:2]))[:8]
    for m_, on in near:
        if on > 0:
            pts.append((m_, np.array([1.0, 0.68, 0.32]) * 0.9 * on, 7.0))
    light = Light(sun=(0.6, -0.1, 0.8), sun_col=np.array([0.27, 0.31, 0.46]) + np.array([1.25, 1.35, 1.7]) * k,
                  sky=np.array([0.22, 0.25, 0.34]) + k * np.array([0.32, 0.35, 0.46]), gnd=(0.06, 0.06, 0.07), points=pts)
    pt = Painter(cam, ss=SS, bg=img_bg, ink_a=0.7)
    pt.fog = (np.array([0.13, 0.14, 0.18]) + k * 0.25, (45.0, 150.0))
    faces = pt.order(objs)
    pt.draw(faces, light, clip=(np.array([0, 0, -1.0]), -h))
    water_pass(pt, cam, objs, faces, light, h, t, bd_img=img_bg, col=np.array([0.15, 0.145, 0.13]) + k * 0.12)
    pt.draw(faces, light, clip=(np.array([0, 0, 1.0]), h))
    foam_line(pt, cam, h)
    f = post().apply(pt.img)
    # kandil haleleri ve sudaki yansımaları (Kâbe'nin arkasında kalanlar hariç)
    hull = kaaba_hull(cam)
    kd = cam.depth(np.zeros(3))
    gl = []
    for m_, on in lamps:
        if on <= 0:
            continue
        xy, z = cam.proj(np.array([m_]))
        if z[0] > kd and inside(hull, xy[0]):
            continue
        if z[0] > 2:
            gl.append((xy[0, 0], xy[0, 1], on))
            mm = m_.copy(); mm[2] = 2 * h - m_[2]
            xy2, _ = cam.proj(np.array([mm]))
            gl.append((xy2[0, 0], xy2[0, 1], on * 0.45))
    if gl:
        g = PT.glow(W, H, gl, 14)
        f = f + g[..., None] * np.array([1.0, 0.72, 0.38]) * 0.55
    rl = PT.rain_streaks(W, H, t, FPS, strength=0.9)[..., None]
    f = f * (1 - rl * 0.3) + rl * 0.3 * (np.array([0.62, 0.68, 0.78]) + k * 0.3)
    return np.clip(f, 0, 1).astype(np.float32)


SCENES = {
    'flood': scene_flood,
}


# ---------- gündüz ve akşam arka planları ----------
_OLD_BD = {'dusk', 'morning', 'noon', 'dawn', 'afternoon', 'modern_day', 'golden'}   # Short 01'in önbellekli boyutu


def sky_backdrop(key, stops, cloud=None, ridge_cols=None, yaw_deg=20, sun=None, seed=1):
    """stops: gökyüzü renkleri; cloud: (örtü, renk, yoğunluk); ridge_cols: [uzak, yakın]; sun: (x oranı, y oranı, renk)."""
    if key in _BD:
        return _BD[key]
    Wb, Hb = int(W * (1.6 if key in _OLD_BD else 2.4)), int(H * 1.5)
    hy = int(Hb * 0.56)
    c = cached_arr('bd_' + key, lambda: _sky_paint(Wb, Hb, hy, stops, cloud, ridge_cols, sun, seed))
    bd = PT.Backdrop(c, hy, math.radians(yaw_deg))
    _BD[key] = bd
    return bd


def _sky_paint(Wb, Hb, hy, stops, cloud, ridge_cols, sun, seed):
    c = PT.sky_gradient(Hb, Wb, stops)
    if sun is not None:
        sx, sy, scol = sun
        yy, xx = np.mgrid[0:Hb, 0:Wb]
        rr = np.sqrt((xx - sx * Wb) ** 2 + (yy - sy * Hb) ** 2)
        c += np.exp(-rr / 260.0)[..., None] * np.asarray(scol) * 0.55
        c += np.clip(1 - rr / 38.0, 0, 1)[..., None] * np.asarray(scol) * 0.9
    if cloud is not None:
        cov, ccol, dens = cloud
        m = PT.cloud_mask(Hb, Wb, seed + 21, cover=cov, scale=1.0)
        yy = np.linspace(0, 1, Hb)[:, None]
        m = m * PT.smoothstep(0.58, 0.25, yy)
        PT.over(c, m * dens, ccol, 1.0)
        PT.wash(c, np.clip(m - PT.fblur(m, 10), 0, 1) * 1.5, np.asarray(ccol) * 0.8, density=0.35, edge=0.2, seed=seed)
    if ridge_cols is not None:
        far, near = ridge_cols
        r1 = PT.ridge_mask(Hb, Wb, hy + 30, 280, seed + 5, rough=0.7, peaks=2.6)
        r2 = PT.ridge_mask(Hb, Wb, hy + 40, 170, seed + 9, rough=0.8, peaks=3.8)
        PT.wash(c, r1, far, density=0.92, edge=0.4, seed=seed + 3)
        PT.wash(c, r2, near, density=0.95, edge=0.45, seed=seed + 4)
    return c


def cast_shadow(pt, faces, sun, strength=0.42, blur=5, tint=(0.55, 0.6, 0.85)):
    """Güneş yönünde zemine (z=0) düşen yumuşak gölge."""
    cam = pt.cam
    L = nrm(sun)
    if L[2] < 0.05:
        L = nrm([L[0], L[1], 0.05])
    m = Image.new('L', (pt.W2, pt.H2), 0)
    dr = ImageDraw.Draw(m)
    nf, nd = cam.f, float(cam.f @ cam.pos) + 0.3
    for fc in faces:
        P = fc.p
        if P[:, 2].max() < 0.02:
            continue
        G = P - L[None] * (P[:, 2] / L[2])[:, None]
        G[:, 2] = 0.0
        G = clip_poly(G, nf, nd)
        if G is None:
            continue
        xy, _ = cam.proj(G)
        dr.polygon([tuple(p * SS) for p in xy], fill=255)
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur * SS))
    a = np.asarray(m, np.float32)[..., None] / 255.0 * strength
    img = np.asarray(pt.img, np.float32)
    img = img * (1 - a) + img * a * np.asarray(tint, np.float32)
    pt.img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    pt.d = ImageDraw.Draw(pt.img, 'RGBA')


def dust_layer(cam, parts, col, occl=None):
    """parts: [(dünya noktası, yarıçap m, saydamlık)] → 1x yumuşak toz katmanı (renk ve maske)."""
    L = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(L)
    for p, r, a in parts:
        xy, z = cam.proj(np.array([p]))
        if z[0] < 1:
            continue
        rr = cam.foc * r / z[0]
        x, y = xy[0]
        if x < -rr or x > W + rr or y < -rr or y > H + rr:
            continue
        dr.ellipse([x - rr, y - rr * 0.85, x + rr, y + rr * 0.85], fill=int(255 * min(1, a)))
    m = np.asarray(L.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255.0
    if occl is not None:
        m = m * (1 - occl)
    return m


def hull_mask(poly):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=255)
    return np.asarray(m, np.float32) / 255.0


# ---------- taş taş Kâbe ----------
LAYOUT = M.stone_layout()
_SC = {}


def stone_key(k):
    i, c, u0, u1, v0, v1 = LAYOUT[k]
    return i, c, (u0 + u1) / 2, (v0 + v1) / 2


def notch_v(uc):
    """Güneybatı duvarında Şâmî köşesi yanındaki yıkık bölgenin alt sınırı (m)."""
    return 3.8 + uc * (9.3 / 2.8)


def collapsed(k):
    i, c, uc, vc = stone_key(k)
    return i == 2 and uc < 3.2 and vc > notch_v(uc)


def pillar(k):
    i, c, uc, vc = stone_key(k)
    return (i == 3 and uc > M.wall_len(3) - 1.7) or (i == 0 and uc < 1.7)


def worn(k):
    i, c, uc, vc = stone_key(k)
    return M._hash(k, 17) < 0.17


def stone_faces(k, col, lift=(0, 0, 0), alpha=1.0, rot=None, center_to=None, cache=True):
    """Taş kutusunun yüzleri; rot: (eksen, açı) dönme; center_to: taşı başka yere taşı."""
    i, c, u0, u1, v0, v1 = LAYOUT[k]
    if cache and rot is None and center_to is None and alpha >= 1 and not any(lift):
        key = (k, tuple(np.round(col, 3)))
        if key not in _SC:
            _SC[key] = M.stone_box(i, u0, u1, v0, v1, col)
        return _SC[key]
    fs = M.stone_box(i, u0, u1, v0, v1, col, lift=lift, alpha=alpha)
    if rot is not None or center_to is not None:
        pts = np.vstack([f.p for f in fs])
        cen = pts.mean(0)
        R = np.eye(3)
        if rot is not None:
            ax, ang = nrm(rot[0]), rot[1]
            K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
            R = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
        to = cen if center_to is None else np.asarray(center_to)
        out = []
        for f in fs:
            P = (f.p - cen) @ R.T + to
            out.append(Face(P, f.col, alpha=f.alpha, inkw=f.inkw))
        fs = out
    return fs


def kiswa_notched(alpha=1.0, offset=0.04):
    """Yıkıntı sonrası örtü: güneybatı yüzünde Şâmî köşesinde yırtık kenar; güneydoğu yüzü sağlam."""
    fs = []
    for i in (2, 3):
        a, b = M.BASE[i], M.BASE[(i + 1) % 4]
        o, u, v = M.frame_uv(a, b)
        nn = M.wall_normal(i)
        L = M.wall_len(i)
        if i == 2:
            pts_uv = [(0, 0), (L, 0), (L, M.HEIGHT)]
            r = np.random.default_rng(5)
            top_u = 2.8 + 0.5
            pts_uv.append((top_u, M.HEIGHT))
            n = 14
            for k in range(1, n):
                t = k / n
                vv = M.HEIGHT - (M.HEIGHT - 3.4) * t
                uu = max(0.0, (vv - 3.8) * 2.8 / 9.3) + 0.45 + (0.22 if k % 2 else -0.05) + r.normal(0, 0.06)
                pts_uv.append((uu, vv))
            pts_uv.append((0, 3.2))
        else:
            pts_uv = [(0, 0), (L, 0), (L, M.HEIGHT), (0, M.HEIGHT)]
        P3 = [o + u * uu + v * vv + nn * offset for uu, vv in pts_uv]
        fs.append(Face(P3, M.KISWA, mat=(M.kiswa_fn(M.WALLS[i], L), o + nn * offset, u, v), alpha=alpha))
    return fs


def court_ground(wet=0.0):
    return Obj([M.mataf_ground(wet=wet)], closed=False, layer=0)


def env_objs(cam):
    return ottoman_env(cam)


# ---------- B: ertesi akşam, yıkılma ----------
SUN_B = nrm((-0.95, 0.12, 0.22))


def dusk_bd():
    return sky_backdrop('dusk', [(0, (0.27, 0.30, 0.48)), (0.32, (0.55, 0.45, 0.55)), (0.5, (0.93, 0.62, 0.46)),
                                 (0.56, (0.99, 0.78, 0.52)), (1, (0.5, 0.4, 0.35))],
                        cloud=(0.32, (0.86, 0.55, 0.5), 0.55), ridge_cols=((0.52, 0.38, 0.42), (0.36, 0.27, 0.3)),
                        yaw_deg=21, sun=(0.18, 0.555, (1.0, 0.75, 0.45)), seed=31)


_R2 = np.random.default_rng(12)
FALL = {}
for _k in range(len(LAYOUT)):
    if collapsed(_k):
        i, c, uc, vc = stone_key(_k)
        r_out = 0.5 + _R2.random() * 3.6
        along = -1.2 + _R2.random() * 4.6
        p_end = M.at_wall(2, along, 0.25 + _R2.random() * 1.1 * (1 - r_out / 4.2)) + M.wall_normal(2) * r_out
        FALL[_k] = dict(tc=0.95 + (M.HEIGHT - vc) / 9.3 * 0.75 + _R2.random() * 0.25, dur=0.55 + _R2.random() * 0.3,
                        end=p_end, ax=_R2.normal(size=3), ang=_R2.uniform(0.6, 2.2))


def notch_band(k, w=1.1):
    i, c, uc, vc = stone_key(k)
    return i == 2 and uc < 4.6 and not collapsed(k) and vc > notch_v(uc) - w * 9.3 / 2.8 - 0.4


def scene_collapse(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(206, 201, p), lerp(48, 42, p), lerp(2.6, 3.1, p), (0, 0, lerp(6.6, 6.9, p)), 44)
    bd = dusk_bd()
    light = Light(sun=SUN_B, sun_col=(1.3, 0.84, 0.56), sky=(0.36, 0.33, 0.45), gnd=(0.34, 0.25, 0.2))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.75)
    pt.fog = (np.array([0.80, 0.62, 0.55]), (70.0, 320.0))
    ground = [Obj([M.mataf_ground(wet=0.55, puddle=(0.86, 0.62, 0.58))], closed=False, layer=0)]
    objs = env_objs(cam)
    T_TEAR = 0.95
    if t < T_TEAR:
        kfaces = M.kaaba_kiswa(walls=(2, 3))[:2]
    else:
        kfaces = kiswa_notched()
    stones = []
    # düşen örtü parçası
    if T_TEAR <= t < T_TEAR + 1.2:
        s_ = (t - T_TEAR) / 1.2
        i = 2
        o_, u_, v_ = M.frame_uv(M.BASE[2], M.BASE[3])
        nn = M.wall_normal(2)
        pts = []
        for vv in np.linspace(3.4, M.HEIGHT, 9):
            pts.append((max(0.0, (vv - 3.8) * 2.8 / 9.3) + 0.5, vv))
        pts += [(0, M.HEIGHT), (0, 3.3)]
        off = nn * (0.1 + 1.6 * s_) + np.array([0, 0, -7.5 * s_ * s_])
        P3 = [o_ + u_ * uu + v_ * vv + off for uu, vv in pts]
        stones.append(Obj([Face(P3, M.KISWA * 1.3, alpha=max(0.0, 1 - s_ * 1.1), two=True)], closed=False, layer=4))
    for k in range(len(LAYOUT)):
        if notch_band(k) and t >= T_TEAR:
            i, c, uc, vc = stone_key(k)
            stones.append(Obj(stone_faces(k, M.stone_color(i, c, k) * 0.9), closed=True, layer=2))
        elif k in FALL:
            fd = FALL[k]
            i, c, uc, vc = stone_key(k)
            col = M.stone_color(i, c, k) * 0.9
            s = (t - fd['tc']) / fd['dur']
            if s <= 0:
                stones.append(Obj(stone_faces(k, col), closed=True, layer=2))
            else:
                s = min(1.0, s)
                i_, c_, u0, u1, v0, v1 = LAYOUT[k]
                start = M.at_wall(2, (u0 + u1) / 2, (v0 + v1) / 2) - M.wall_normal(2) * 0.45
                e = fd['end']
                pos = start + (e - start) * (s ** 1.6) + M.wall_normal(2) * math.sin(math.pi * s) * 0.6
                pos[2] = start[2] + (e[2] - start[2]) * s * s
                stones.append(Obj(stone_faces(k, col, rot=(fd['ax'], fd['ang'] * s), center_to=pos), closed=True, layer=4))
    kobj = Obj(kfaces + M.shadirvan(), closed=False, layer=3, anchor=(0, 0, 6))
    gf = pt.order(ground)
    pt.draw(gf, light)
    cast_shadow(pt, kfaces + [f for o in stones for f in o.faces], light.sun, strength=0.4)
    rest = pt.order(objs + stones + [kobj])
    pt.draw(rest, light)
    f = post().apply(pt.img)
    # toz: yıkılan köşeden ve arkadan (kuzeybatı duvarı) yükselen bulut; arkadaki toz Kâbe'nin ardında kalır
    front, back = [], []
    r = np.random.default_rng(3)
    for j in range(240):
        b = 0.95 + r.random() * 1.5
        age = t - b
        if age <= 0:
            continue
        if j < 90:
            o = M.at_wall(2, r.uniform(-1.5, 3.0), r.uniform(1, 11)) + M.wall_normal(2) * r.uniform(-0.3, 1.5)
            dst = front
        else:
            o = M.at_wall(1, r.uniform(0, 11), r.uniform(4, 12)) + M.wall_normal(1) * r.uniform(0, 3)
            dst = back
        vel = np.array([r.normal(0, 0.5), r.normal(0, 0.5), r.uniform(0.9, 2.6)])
        q = o + vel * age + np.array([0.7, -0.2, 0]) * age
        rad = 0.8 + age * r.uniform(1.2, 2.4)
        a = 0.36 * math.exp(-age / 2.8) * min(1, age / 0.2)
        dst.append((q, rad, a))
    hm = hull_mask(kaaba_hull(cam))
    m = dust_layer(cam, front, None) + dust_layer(cam, back, None, occl=hm)
    m = np.clip(m, 0, 1)
    if m.max() > 0:
        f = f * (1 - m[..., None] * 0.8) + m[..., None] * 0.8 * np.array([0.92, 0.80, 0.70])
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- D: tahta perde ve yeşil örtü ----------
GREEN = np.array([0.13, 0.40, 0.25])
WOOD = np.array([0.62, 0.45, 0.28])


def morning_bd():
    return sky_backdrop('morning', [(0, (0.50, 0.66, 0.82)), (0.38, (0.70, 0.79, 0.86)), (0.53, (0.95, 0.88, 0.74)),
                                    (0.56, (0.98, 0.90, 0.76)), (1, (0.6, 0.55, 0.5))],
                        cloud=(0.3, (0.98, 0.95, 0.9), 0.6), ridge_cols=((0.70, 0.62, 0.58), (0.60, 0.50, 0.44)),
                        yaw_deg=20, seed=41)


def enclosure_planks(off=1.2, hgt=13.9, sides=(2, 3), pw=0.34):
    """Kâbe'yi çevreleyen tahta perde: görünen iki yüz boyunca dikey tahtalar (dünya noktaları, sıra)."""
    out = []
    for i in sides:
        nn = M.wall_normal(i)
        L = M.wall_len(i)
        a = M.at_wall(i, -off, 0) + nn * off
        b = M.at_wall(i, L + off, 0) + nn * off
        n = int((L + 2 * off) / pw)
        for j in range(n):
            p0 = a + (b - a) * (j / n)
            p1 = a + (b - a) * ((j + 1) / n)
            out.append((i, j, n, p0, p1))
    return out


PLANKS = enclosure_planks()


def plank_col(i, j):
    h = M._hash(i * 131 + j, 7)
    return WOOD * (0.86 + 0.24 * h)


def scene_boards(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(199, 195, p), lerp(50, 60, p), lerp(3.0, 5.0, p), (0, 0, lerp(6.6, 6.4, p)), 44)
    bd = morning_bd()
    sun = nrm((0.85, -0.25, 0.48))
    light = Light(sun=sun, sun_col=(1.15, 1.0, 0.84), sky=(0.42, 0.46, 0.56), gnd=(0.36, 0.31, 0.26))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.75)
    pt.fog = (np.array([0.93, 0.89, 0.82]), (70.0, 360.0))
    kfaces = kiswa_notched()
    band = [Obj(stone_faces(k, M.stone_color(*stone_key(k)[:2], k) * 0.9), closed=True, layer=2) for k in range(len(LAYOUT)) if notch_band(k)]
    HB = 13.9
    planks = []
    N = len(PLANKS)
    for idx, (i, j, n, p0, p1) in enumerate(PLANKS):
        ti = 0.35 + 1.75 * idx / N
        s = ease((t - ti) / 0.5)
        if s <= 0:
            continue
        hh = HB * s
        col = plank_col(i, j)
        planks.append(Face([np.r_[p0[:2], 0], np.r_[p1[:2], 0], np.r_[p1[:2], hh], np.r_[p0[:2], hh]], col, inkw=0.55, two=True))
    # yatay kuşaklar (tahtalar tamamlanınca)
    sb = ease((t - 2.2) / 0.4)
    battens = []
    if sb > 0:
        for i in (2, 3):
            nn = M.wall_normal(i)
            L = M.wall_len(i)
            a = M.at_wall(i, -1.2, 0) + nn * 1.25
            b = M.at_wall(i, L + 1.2, 0) + nn * 1.25
            for z in (2.0, 6.5, 11.0):
                battens.append(Face([np.r_[a[:2], z], np.r_[b[:2], z], np.r_[b[:2], z + 0.35], np.r_[a[:2], z + 0.35]], WOOD * 0.7, alpha=sb, inkw=0.6, two=True))
    # yeşil örtü: üstten aşağı iner
    sc = ease((t - 2.8) / 1.6)
    cloth = []
    if sc > 0:
        hem = HB - (HB - 2.4) * sc
        for i in (2, 3):
            nn = M.wall_normal(i)
            L = M.wall_len(i)
            a = M.at_wall(i, -1.25, 0) + nn * 1.32
            b = M.at_wall(i, L + 1.25, 0) + nn * 1.32
            o = np.r_[a[:2], 0]
            uax = nrm(np.r_[(b - a)[:2], 0])
            LL = float(np.hypot(*(b - a)[:2]))
            pts = [np.r_[a[:2], HB + 0.25], np.r_[b[:2], HB + 0.25]]
            n = 24
            for k in range(n + 1):
                tt = 1 - k / n
                q = a + (b - a) * tt
                zz = hem + 0.35 * math.sin(tt * 19 + t * 2.0) * (1 - sc * 0.6) + 0.18 * math.sin(tt * 47)
                pts.append(np.r_[q[:2], zz])

            def fn(uu, vv, P, LL=LL):
                fold = 0.5 + 0.5 * np.sin(uu * 2.3 + np.sin(uu * 0.7) * 2.0)
                alb = GREEN[None] * (0.82 + 0.32 * fold)[:, None]
                return alb
            cloth.append(Face(pts, GREEN, mat=(fn, o, uax, np.array([0, 0, 1.0])), inkw=0.8, two=True))
        top = [M.at_wall(i_, 0, 0) for i_ in range(4)]
        cen = np.zeros(3)
        rim = [np.r_[(q[:2] + nrm(np.r_[q[:2], 0])[:2] * 1.8), HB + 0.25] for q in top]
        cloth.append(Face(rim, GREEN * 1.1, inkw=0.8, two=True))
    ground = [court_ground()]
    objs = env_objs(cam)
    gf = pt.order(ground)
    pt.draw(gf, light)
    cast_shadow(pt, kfaces + planks + cloth, sun, strength=0.38)
    kob = Obj(kfaces + M.shadirvan(), closed=False, layer=2, anchor=(0, 0, 6))
    front = [Obj([f], closed=False, layer=4, anchor=f.c) for f in planks + battens]
    clo = [Obj([f], closed=False, layer=5, anchor=f.c) for f in cloth]
    rest = pt.order(objs + band + [kob] + front + clo)
    pt.draw(rest, light)
    f = post().apply(pt.img)
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- F: altı buçuk ay, taş taş sökülüp yeniden örülüyor ----------
def noon_bd():
    return sky_backdrop('noon', [(0, (0.52, 0.68, 0.84)), (0.4, (0.74, 0.82, 0.88)), (0.54, (0.95, 0.91, 0.82)),
                                 (0.56, (0.97, 0.92, 0.82)), (1, (0.6, 0.56, 0.5))],
                        cloud=(0.22, (0.99, 0.97, 0.94), 0.5), ridge_cols=((0.74, 0.66, 0.6), (0.64, 0.54, 0.47)),
                        yaw_deg=20, seed=51)


T_DOWN0, T_DOWN_STEP = 0.3, 0.2
T_UP0, T_UP_STEP = 6.35, 0.212
NEW_STONE = np.array([0.60, 0.57, 0.52])


def stone_state(k, t):
    """F sahnesinde taşın durumu: (var mı, kaldırma, saydamlık, renk, parıltı)."""
    i, c, uc, vc = stone_key(k)
    col = M.stone_color(i, c, k)
    wn = worn(k)
    if pillar(k):
        return True, 0.0, 1.0, col * (0.85 if wn else 1.0), 0.0
    if collapsed(k):
        t_rm = -1.0
    else:
        frac = (uc / M.wall_len(i) + (0 if i == 2 else 1)) / 2
        t_rm = T_DOWN0 + (24 - c) * T_DOWN_STEP + frac * 0.15
    frac2 = (uc / M.wall_len(i) + (0 if i == 2 else 1)) / 2
    t_add = T_UP0 + c * T_UP_STEP + frac2 * 0.12
    if t < t_add:
        if t_rm < 0 or t > t_rm + 0.3:
            return False, 0, 0, col, 0
        s = max(0.0, (t - t_rm) / 0.3)
        dark = col * (0.72 if wn else 1.0)
        return True, s, (1 - s) ** 2, dark, 0.0
    s = min(1.0, (t - t_add) / 0.3)
    if wn:
        col = NEW_STONE * (0.95 + 0.1 * M._hash(k, 3))
        glow_ = max(0.0, 1 - (t - t_add) / 1.2)
    else:
        glow_ = 0.0
    return True, -(1 - s), s, col, glow_


def scaffold(cam, off=2.6, hgt=14.2):
    fs = []
    for i in (2, 3):
        nn = M.wall_normal(i)
        L = M.wall_len(i)
        n = int((L + 2 * off) / 4.6) + 1
        a = M.at_wall(i, -off, 0) + nn * off
        b = M.at_wall(i, L + off, 0) + nn * off
        for j in range(n + 1):
            q = a + (b - a) * (j / n)
            fs.append(M.cylinder(cam, (q[0], q[1], 0), 0.06, 0, hgt, WOOD * 1.05, inkw=0.4))
        for z in (4.3, 8.6, 12.9):
            fs.append(Face([np.r_[a[:2], z], np.r_[b[:2], z], np.r_[b[:2], z + 0.08], np.r_[a[:2], z + 0.08]], WOOD * 1.0, two=True, inkw=0.35, alpha=0.85))
    return fs


def fence(off=1.6, hgt=3.1, pw=0.42):
    fs = []
    for i in (2, 3):
        nn = M.wall_normal(i)
        L = M.wall_len(i)
        a = M.at_wall(i, -off, 0) + nn * off
        b = M.at_wall(i, L + off, 0) + nn * off
        n = int((L + 2 * off) / pw)
        for j in range(n):
            p0 = a + (b - a) * (j / n); p1 = a + (b - a) * ((j + 1) / n)
            hh = hgt + 0.12 * math.sin(j * 1.7)
            fs.append(Face([np.r_[p0[:2], 0], np.r_[p1[:2], 0], np.r_[p1[:2], hh], np.r_[p0[:2], hh]], plank_col(i, j), inkw=0.5, two=True))
    return fs


def scene_rebuild(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(196, 204, p), lerp(40, 35, p), lerp(1.8, 2.2, p), (0, 0, lerp(6.4, 6.6, p)), 46)
    bd = noon_bd()
    sun = nrm((0.45, -0.55, 0.72))
    light = Light(sun=sun, sun_col=(1.12, 1.0, 0.85), sky=(0.44, 0.48, 0.58), gnd=(0.38, 0.33, 0.28))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.91, 0.85]), (70.0, 380.0))
    stones, sh_faces, glows = [], [], []
    for k in range(len(LAYOUT)):
        i = LAYOUT[k][0]
        if i not in (2, 3) and not (i == 0 and pillar(k)):
            continue
        ok, lift, a, col, gl = stone_state(k, t)
        if not ok or a <= 0.02:
            continue
        nn = M.wall_normal(i)
        if lift > 0:
            fs = stone_faces(k, col, lift=tuple(nn * 0.5 * lift + np.array([0, 0, 0.45 * lift])), alpha=a)
        elif lift < 0:
            fs = stone_faces(k, col, lift=(0, 0, -lift * 0.6), alpha=a)
        else:
            fs = stone_faces(k, col)
        if gl > 0:
            fs = [Face(f.p, f.col, alpha=f.alpha, emit=0.35 * gl, inkw=f.inkw) for f in fs]
        stones.append(Obj(fs, closed=True, layer=2))
        sh_faces.extend(fs[:1])
    ground = [court_ground()]
    objs = env_objs(cam)
    gf = pt.order(ground)
    pt.draw(gf, light)
    fen = fence()
    scf = scaffold(cam)
    cast_shadow(pt, sh_faces + fen + [f for f in scf if f.kind is None], sun, strength=0.36)
    front = [Obj([f], closed=False, layer=4, anchor=f.c) for f in fen]
    sco = [Obj([f], closed=False, layer=3, anchor=f.c) for f in scf]
    rest = pt.order(objs + stones + sco + front)
    pt.draw(rest, light)
    f = post().apply(pt.img)
    return np.clip(f, 0, 1).astype(np.float32)


SCENES.update({'collapse': scene_collapse, 'boards': scene_boards, 'rebuild': scene_rebuild})


# ---------- yazı tipleri ----------
FONT_DIR = os.environ.get('SB_FONTS') or os.path.join(WORK, 'fonts', 'package')
_FT = {}


def ft(name, size):
    files = {'lora_b': '700Bold/Lora_700Bold.ttf', 'lora_sb': '600SemiBold/Lora_600SemiBold.ttf',
             'lora_i': '600SemiBold_Italic/Lora_600SemiBold_Italic.ttf', 'lora_r': '400Regular/Lora_400Regular.ttf',
             'nunito_b': '800ExtraBold/Nunito_800ExtraBold.ttf'}
    from PIL import ImageFont
    key = (name, int(size))
    if key not in _FT:
        _FT[key] = ImageFont.truetype(os.path.join(FONT_DIR, files[name]), int(size))
    return _FT[key]


# ---------- E: harita (Mekke → İstanbul, Mısır → Mekke) ----------
MAP_K = 120.0
MAP_LON0, MAP_LAT1 = 22.0, 50.0
COSL = math.cos(math.radians(31))
MAP_W, MAP_H = int((48 - 22) * COSL * MAP_K), int((50 - 12) * MAP_K)
CITY = {'mekke': (39.826, 21.423), 'istanbul': (28.98, 41.01), 'kahire': (31.24, 30.04)}


def mxy(lon, lat):
    return ((lon - MAP_LON0) * COSL * MAP_K, (MAP_LAT1 - lat) * MAP_K)


INKM = (0.33, 0.22, 0.14)


def map_canvas():
    if 'map' not in _BD:
        _BD['map'] = cached_img('map_v01', _map_canvas)
    return _BD['map']


def _map_canvas():
    import json
    data = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'coast_v01.json')))
    w, h = MAP_W, MAP_H
    land = Image.new('L', (w, h), 0)
    dl = ImageDraw.Draw(land)
    rings = []
    for r in data['rings']:
        pts = [mxy(lo, la) for lo, la in r]
        rings.append(pts)
        dl.polygon(pts, fill=255)
    lm = np.asarray(land.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
    # parşömen
    c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 61)
    c *= (0.95 + 0.08 * st)[..., None]
    # deniz: mavi yıkama, kıyıya paralel dalga çizgileri
    sea = 1 - lm
    PT.wash(c, sea, (0.58, 0.70, 0.74), density=0.55, edge=0.5, var=0.12, seed=7, edge_r=9)
    far = PT.fblur(lm, 14)
    for th, a in ((0.22, 0.30), (0.09, 0.2), (0.035, 0.14)):
        band = np.clip(1 - np.abs(far - th) / 0.012, 0, 1) * sea
        PT.wash(c, band, (0.30, 0.45, 0.52), density=a, edge=0.0, var=0.2, seed=int(th * 100))
    # kara: toprak tonu, kıyıda koyulaşma
    PT.wash(c, lm, (0.86, 0.75, 0.55), density=0.5, edge=0.45, var=0.25, seed=9, edge_r=7)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    ink = tuple(int(v * 255) for v in INKM)
    for pts in rings:
        if len(pts) > 2:
            d.line(pts + [pts[0]], fill=ink + (200,), width=3, joint='curve')
    # Nil
    nile = [(31.25, 30.6), (31.05, 30.06), (30.95, 29.0), (30.78, 28.0), (31.2, 27.1), (31.9, 26.4), (32.65, 25.7), (32.9, 24.6), (32.9, 23.6), (32.6, 22.4)]
    d.line([mxy(*p) for p in nile], fill=(70, 110, 140, 210), width=4, joint='curve')
    for br in ([(31.25, 30.6), (30.4, 31.5)], [(31.25, 30.6), (31.8, 31.5)]):
        d.line([mxy(*p) for p in br], fill=(70, 110, 140, 200), width=3)
    # dağ işaretleri (Toroslar, Hicaz, Sina)
    r = np.random.default_rng(5)
    for (lo0, la0, lo1, la1, n) in ((32, 37.2, 38.5, 37.6, 14), (38.6, 27.5, 40.6, 22.0, 13), (33.6, 29.0, 34.3, 28.4, 4), (36.0, 39.6, 41.0, 39.2, 9)):
        for k in range(n):
            t = k / max(1, n - 1)
            x, y = mxy(lo0 + (lo1 - lo0) * t + r.normal(0, 0.15), la0 + (la1 - la0) * t + r.normal(0, 0.15))
            s = r.uniform(16, 26)
            d.line([(x - s, y + s * 0.6), (x, y - s * 0.5), (x + s, y + s * 0.6)], fill=ink + (150,), width=3, joint='curve')
            d.line([(x + 2, y - s * 0.45), (x + s * 0.55, y + s * 0.45)], fill=ink + (70,), width=2)
    # deniz ve bölge adları (haritanın üstüne boyalı)
    for txt, (lo, la), sz, col in (('Akdeniz', (25.5, 34.0), 64, (40, 80, 100)), ('Karadeniz', (33.5, 43.0), 58, (40, 80, 100)),
                                   ('Kızıldeniz', (36.6, 24.4), 52, (40, 80, 100)), ('MISIR', (28.4, 26.5), 60, (110, 70, 40)),
                                   ('HİCAZ', (40.6, 24.6), 50, (110, 70, 40)), ('ANADOLU', (32.5, 39.0), 58, (110, 70, 40))):
        f = ft('lora_i' if col[0] < 60 else 'lora_sb', sz)
        x, y = mxy(lo, la)
        sp = ' '.join(txt) if txt.isupper() else txt
        tw = f.getlength(sp)
        d.text((x - tw / 2, y - sz / 2), sp, font=f, fill=col + (190,))
    # pusula gülü
    cx, cy = mxy(44.5, 15.5)
    for ang, L in ((0, 110), (90, 80), (180, 80), (270, 80), (45, 50), (135, 50), (225, 50), (315, 50)):
        a = math.radians(ang)
        tip = (cx + L * math.sin(a), cy - L * math.cos(a))
        l1 = (cx + 14 * math.sin(a + 1.57), cy - 14 * math.cos(a + 1.57))
        l2 = (cx + 14 * math.sin(a - 1.57), cy - 14 * math.cos(a - 1.57))
        d.polygon([tip, l1, (cx, cy), ], fill=ink + (200,))
        d.polygon([tip, l2, (cx, cy)], fill=(200, 170, 120, 200), outline=ink + (200,))
    fK = ft('lora_b', 52)
    d.text((cx - fK.getlength('K') / 2, cy - 180), 'K', font=fK, fill=ink + (230,))
    return im


def arc_pts(a, b, bend=0.18, n=80):
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    m = (a + b) / 2
    dv = b - a
    nv = np.array([-dv[1], dv[0]])
    c = m + nv * bend
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b


def map_view_xf(center, scale):
    """Harita pikselinden ekrana: ekran = (harita - merkez) * ölçek + ekran merkezi."""
    cx, cy = center
    return lambda p: ((p[0] - cx) * scale + W / 2, (p[1] - cy) * scale + H * 0.52)


def scene_map(t, dur):
    im = map_canvas()
    mk, ist, kah = mxy(*CITY['mekke']), mxy(*CITY['istanbul']), mxy(*CITY['kahire'])
    mid1 = ((mk[0] + ist[0]) / 2, (mk[1] + ist[1]) / 2)
    mid2 = ((mk[0] + kah[0]) / 2 + 40, (mk[1] + kah[1]) / 2)
    # kamera yolu: (zaman, merkez, ölçek)
    keys = [(0.0, (mk[0], mk[1] - 150), 1.05), (1.4, mid1, 0.74), (2.8, (ist[0] + 60, ist[1] + 260), 0.9),
            (3.35, (ist[0] + 60, ist[1] + 260), 0.9), (4.3, mid2, 0.88), (dur, (mid2[0] + 20, mid2[1] + 30), 0.92)]
    for k in range(len(keys) - 1):
        if t <= keys[k + 1][0] or k == len(keys) - 2:
            t0, c0, s0 = keys[k]; t1, c1, s1 = keys[k + 1]
            e = ease((t - t0) / max(1e-6, t1 - t0))
            center = (lerp(c0[0], c1[0], e), lerp(c0[1], c1[1], e)); scale = lerp(s0, s1, e)
            break
    cx, cy = center
    x0 = cx - (W / 2) / scale
    y0 = cy - (H * 0.52) / scale
    big = im.transform((W * SS, H * SS), Image.AFFINE, (1 / (scale * SS), 0, x0, 0, 1 / (scale * SS), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190))
    d = ImageDraw.Draw(big, 'RGBA')
    X = map_view_xf(center, scale)
    S2 = lambda p: (X(p)[0] * SS, X(p)[1] * SS)
    ink = tuple(int(v * 255) for v in INKM)
    red = (150, 46, 32)

    def route(a, b, t0, t1, bend):
        s = ease((t - t0) / (t1 - t0))
        if s <= 0:
            return
        pts = arc_pts(a, b, bend)
        n = max(2, int(len(pts) * s))
        seg = [S2(p) for p in pts[:n]]
        # kesik çizgi
        acc = 0.0
        for k in range(len(seg) - 1):
            p, q = seg[k], seg[k + 1]
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            if int(acc / (26 * SS)) % 2 == 0:
                d.line([p, q], fill=red + (235,), width=int(5 * SS))
            acc += L
        hx, hy = seg[-1]
        if s < 1:
            d.ellipse([hx - 9 * SS, hy - 9 * SS, hx + 9 * SS, hy + 9 * SS], fill=red + (255,))
        else:
            # ok başı
            p, q = seg[-3], seg[-1]
            ang = math.atan2(q[1] - p[1], q[0] - p[0])
            L = 26 * SS
            d.polygon([q, (q[0] - L * math.cos(ang - 0.45), q[1] - L * math.sin(ang - 0.45)),
                       (q[0] - L * math.cos(ang + 0.45), q[1] - L * math.sin(ang + 0.45))], fill=red + (255,))

    route(mk, ist, 0.25, 2.65, 0.15)
    route(kah, mk, 3.65, 5.6, 0.1)

    def marker(p, kind, a=1.0):
        x, y = S2(p)
        s = 1.0 * SS
        if kind == 'kaaba':
            d.rectangle([x - 15 * s, y - 15 * s, x + 15 * s, y + 15 * s], fill=(24, 20, 20, int(255 * a)), outline=ink + (int(255 * a),), width=int(2 * s))
            d.rectangle([x - 15 * s, y - 6 * s, x + 15 * s, y - 2 * s], fill=(214, 168, 70, int(255 * a)))
        elif kind == 'mosque':
            d.rectangle([x - 22 * s, y - 4 * s, x + 22 * s, y + 14 * s], fill=(238, 226, 200, int(255 * a)), outline=ink + (int(255 * a),), width=int(2 * s))
            d.pieslice([x - 15 * s, y - 20 * s, x + 15 * s, y + 10 * s], 180, 360, fill=(238, 226, 200, int(255 * a)), outline=ink + (int(255 * a),), width=int(2 * s))
            for mx_ in (-29, 29):
                d.rectangle([x + mx_ * s - 3 * s, y - 30 * s, x + mx_ * s + 3 * s, y + 14 * s], fill=(238, 226, 200, int(255 * a)), outline=ink + (int(255 * a),), width=int(2 * s))
                d.polygon([(x + mx_ * s - 4 * s, y - 30 * s), (x + mx_ * s + 4 * s, y - 30 * s), (x + mx_ * s, y - 42 * s)], fill=ink + (int(255 * a),))
        else:
            d.ellipse([x - 10 * s, y - 10 * s, x + 10 * s, y + 10 * s], fill=red + (int(255 * a),), outline=ink + (int(255 * a),), width=int(2 * s))

    def label(p, txt, dx, dy, a=1.0, size=50):
        x, y = S2(p)
        f = ft('lora_b', size * SS)
        tw = f.getlength(txt)
        tx, ty = x + dx * SS - tw / 2, y + dy * SS
        d.text((tx, ty), txt, font=f, fill=(250, 242, 224, int(200 * a)), stroke_width=int(6 * SS), stroke_fill=(250, 242, 224, int(200 * a)))
        d.text((tx, ty), txt, font=f, fill=ink + (int(255 * a),))

    marker(mk, 'kaaba'); label(mk, 'Mekke', 0, 26)
    ai = ease((t - 2.3) / 0.5)
    if ai > 0:
        marker(ist, 'mosque', ai); label(ist, 'İstanbul', 0, 22, ai)
    ak = ease((t - 3.45) / 0.5)
    if ak > 0:
        marker(kah, 'dot', ak); label(kah, 'Kahire', -10, 18, ak, 46)
    f = post().apply(big, wobble=False)
    return np.clip(f, 0, 1).astype(np.float32)


SCENES['map'] = scene_map


# ---------- eski dönemler: ortak ----------
NW_N = M.wall_normal(1)[:2]
IBRAHIM = [M.C['aswad'], M.C['iraqi'] + NW_N * 3.0, M.C['shami'] + NW_N * 3.0, M.C['yamani']]


def poly_wall(poly, i):
    a, b = np.asarray(poly[i], np.float64), np.asarray(poly[(i + 1) % len(poly)], np.float64)
    L = float(np.hypot(*(b - a)))
    t = (b - a) / L
    return a, t, np.array([t[1], -t[0], 0.0]), L


def wall_stone(poly, i, u0, u1, v0, v1, col, depth=0.8, lift=(0, 0, 0), alpha=1.0, rough=0.0, seed=0, inkw=0.6):
    a, t, nn, L = poly_wall(poly, i)
    A = np.array([a[0] + t[0] * u0, a[1] + t[1] * u0, 0.0])
    B = np.array([a[0] + t[0] * u1, a[1] + t[1] * u1, 0.0])
    inn = -nn * depth
    p = np.array([A, B, B + inn, A + inn])
    r = np.random.default_rng(seed)
    j = r.normal(0, rough, (8, 3)) if rough else np.zeros((8, 3))
    j[:, 2] *= 0.5
    Lf = np.asarray(lift, np.float64)
    bot = p + np.array([0, 0, v0]) + Lf + j[:4]
    top = p + np.array([0, 0, v1]) + Lf + j[4:]
    sh = [1.0, 0.92, 0.85, 0.92, 1.05, 0.8]
    quads = [(bot[0], bot[1], top[1], top[0]), (bot[1], bot[2], top[2], top[1]), (bot[2], bot[3], top[3], top[2]),
             (bot[3], bot[0], top[0], top[3]), (top[0], top[1], top[2], top[3]), (bot[3], bot[2], bot[1], bot[0])]
    return [Face(list(q), col * s, alpha=alpha, inkw=inkw) for q, s in zip(quads, sh)]


def rough_layout(poly, height, courses, seed, doors=()):
    """Harçsız taş dizilişi: [(duvar, sıra, u0, u1, v0, v1)]; doors: [(duvar, u0, u1, yükseklik)] boş kalır."""
    r = np.random.default_rng(seed)
    hs = r.uniform(0.8, 1.2, courses)
    hs = hs / hs.sum() * height
    vb = np.concatenate([[0], np.cumsum(hs)])
    out = []
    for c in range(courses):
        for i in range(len(poly)):
            a, t, nn, L = poly_wall(poly, i)
            u = 0.0 if c % 2 == 0 else -r.uniform(0.2, 0.4)
            while u < L - 0.05:
                w = r.uniform(0.45, 1.0)
                u0, u1 = max(0.0, u), min(L, u + w)
                u = u + w
                if u1 - u0 < 0.15:
                    continue
                skip = False
                for (di, d0, d1, dh) in doors:
                    if di == i and vb[c] < dh - 0.05 and u1 > d0 and u0 < d1:
                        skip = True
                if not skip:
                    out.append((i, c, u0, u1, vb[c], vb[c + 1]))
    return out


def rocks(cam, n=60, seed=8, rmin=24, rmax=95, col=(0.62, 0.55, 0.47)):
    r = np.random.default_rng(seed)
    objs = []
    for k in range(n):
        ang = r.uniform(0, 6.28); rad = r.uniform(rmin, rmax)
        x, y = math.cos(ang) * rad, math.sin(ang) * rad
        if not visible(cam, (x, y, 0.5), 200):
            continue
        s = r.uniform(0.3, 0.9)
        if cam.depth(np.array([x, y, 0.0])) < 14:
            continue
        m = int(r.integers(5, 8))
        base = [(x + s * math.cos(2 * math.pi * j / m) * r.uniform(0.7, 1.2), y + s * math.sin(2 * math.pi * j / m) * r.uniform(0.7, 1.2)) for j in range(m)]
        hgt = s * r.uniform(0.35, 0.8)
        cc = np.asarray(col) * r.uniform(0.85, 1.1)
        objs.append(Obj(M.prism(base, 0, hgt, cc, inkw=0.5), closed=True, layer=1))
    return objs


def old_houses(cam, n=40, seed=6, rmin=34, rmax=95):
    r = np.random.default_rng(seed)
    objs = []
    for k in range(n):
        ang = r.uniform(0, 6.28); rad = r.uniform(rmin, rmax)
        p = (math.cos(ang) * rad, math.sin(ang) * rad)
        h = r.uniform(3.5, 7.5)
        if not visible(cam, (p[0], p[1], h / 2), 250):
            continue
        col = [(0.80, 0.68, 0.52), (0.74, 0.62, 0.48), (0.84, 0.74, 0.60)][k % 3]
        objs.append(M.house(p[0], p[1], r.uniform(5, 9), r.uniform(5, 8), h, r.uniform(0, 90), col, old=True))
    return objs


def dashed_ground(pt, cam, pts, col=(150, 46, 32), a=1.0, w=3.5, dash=0.6, closed=False):
    pts = list(pts) + ([pts[0]] if closed else [])
    for k in range(len(pts) - 1):
        p, q = np.r_[pts[k][:2], 0.03], np.r_[pts[k + 1][:2], 0.03]
        L = float(np.linalg.norm(q - p))
        n = max(1, int(L / dash))
        for j in range(0, n, 2):
            s0, s1 = j / n, min(1.0, (j + 1) / n)
            seg = np.array([p + (q - p) * s0, p + (q - p) * s1])
            if min(cam.depth(seg[0]), cam.depth(seg[1])) < 1:
                continue
            xy, _ = cam.proj(seg)
            pt.d.line([tuple(v * SS) for v in xy], fill=col + (int(255 * a),), width=int(w * SS))


# ---------- G: Hz. İbrâhim dönemi, temeller (Bakara 2:127) ----------
def dawn_bd():
    return sky_backdrop('dawn', [(0, (0.30, 0.40, 0.60)), (0.35, (0.62, 0.62, 0.70)), (0.5, (0.96, 0.78, 0.62)),
                                 (0.56, (0.99, 0.86, 0.66)), (1, (0.55, 0.48, 0.42))],
                        cloud=(0.25, (0.98, 0.84, 0.76), 0.5), ridge_cols=((0.62, 0.52, 0.55), (0.48, 0.40, 0.40)),
                        yaw_deg=196, seed=61)


IB_DOORS = [(0, 1.4, 3.0, 2.6), (2, M.wall_len(2) - 3.0 + 0.0, M.wall_len(2) - 1.4, 2.6)]
IB_LAYOUT = rough_layout(IBRAHIM, 4.5, 9, seed=21, doors=[(0, 1.4, 3.0, 2.6), (2, float(np.hypot(*(IBRAHIM[3] - IBRAHIM[2]))) - 3.0,
                                                          float(np.hypot(*(IBRAHIM[3] - IBRAHIM[2]))) - 1.4, 2.6)])
SANDSTONE = [np.array(c) for c in ([0.66, 0.58, 0.48], [0.58, 0.52, 0.45], [0.70, 0.62, 0.50], [0.55, 0.50, 0.46])]


def scene_foundation(t, dur):
    p = ease(t / max(dur, 1e-6))
    q = ease((t - 1.6) / 4.2)
    cam = orbit(lerp(20, 13, p), lerp(40, 34, p), lerp(11.0, 1.7, q), (0, 0, lerp(2.2, 2.9, q)), 46)
    bd = dawn_bd()
    sun = nrm((0.97, 0.05, 0.2))
    light = Light(sun=sun, sun_col=(1.3, 0.92, 0.66), sky=(0.55, 0.55, 0.64), gnd=(0.46, 0.38, 0.32))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.92, 0.80, 0.70]), (60.0, 300.0))
    g = Obj([M.mataf_ground(r_mataf=0.01, walks=False, sand=(0.82, 0.70, 0.56))], closed=False, layer=0)
    pt.draw(pt.order([g]), light)
    # temel çizgisi
    s_line = ease((t - 0.9) / 1.4)
    if s_line > 0:
        per = [np.asarray(q) for q in IBRAHIM]
        L = [float(np.hypot(*(per[(k + 1) % 4] - per[k]))) for k in range(4)]
        tot = sum(L) * s_line
        pts = [per[0]]
        acc = 0.0
        for k in range(4):
            a, b = per[k], per[(k + 1) % 4]
            if acc + L[k] <= tot:
                pts.append(b); acc += L[k]
            else:
                pts.append(a + (b - a) * ((tot - acc) / L[k])); break
        P3 = np.array([[q[0], q[1], 0.03] for q in pts])
        xy, _ = cam.proj(P3)
        pt.d.line([tuple(v * SS) for v in xy], fill=(232, 190, 110, 120), width=int(14 * SS), joint='curve')
        pt.d.line([tuple(v * SS) for v in xy], fill=(70, 44, 28, 240), width=int(5 * SS), joint='curve')
    stones, sh = [], []
    for k, (i, c, u0, u1, v0, v1) in enumerate(IB_LAYOUT):
        a, tt, nn, L = poly_wall(IBRAHIM, i)
        frac = ((i + (u0 + u1) / 2 / L) / 4.0)
        ta = 2.3 + c * 0.5 + frac * 0.42
        s = (t - ta) / 0.3
        if s <= 0:
            continue
        s = min(1.0, s)
        col = SANDSTONE[int(M._hash(k, 5) * 4) % 4] * (0.92 + 0.16 * M._hash(k, 9))
        fs = wall_stone(IBRAHIM, i, u0 + 0.02, u1 - 0.02, v0 + 0.01, v1 - 0.01, col, depth=0.9,
                        lift=(0, 0, 0.35 * (1 - s)), alpha=s, rough=0.03, seed=k)
        stones.append(Obj(fs, closed=True, layer=2))
        sh.append(fs[0])
    cast_shadow(pt, sh, sun, strength=0.35)
    objs = rocks(cam) + stones
    pt.draw(pt.order(objs), light)
    f = post().apply(pt.img)
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- H: 605, Kureyş: taş ve ahşap hatıl ----------
def afternoon_bd():
    return sky_backdrop('afternoon', [(0, (0.50, 0.64, 0.80)), (0.4, (0.74, 0.80, 0.86)), (0.53, (0.97, 0.88, 0.72)),
                                      (0.56, (0.98, 0.88, 0.72)), (1, (0.6, 0.52, 0.45))],
                        cloud=(0.2, (0.99, 0.95, 0.9), 0.5), ridge_cols=((0.74, 0.64, 0.58), (0.62, 0.52, 0.45)),
                        yaw_deg=196, seed=71)


def course_mat(base, wood=True, seed=0, burnt=0.0, stone_h=0.5, wood_h=0.16, length=0.85):
    """Duvar dokusu (piksel başına): taş sıraları, her sıradan sonra ahşap hatıl; yanık derecesi."""
    base = np.asarray(base, np.float64)
    per = stone_h + (wood_h if wood else 0.0)

    def fn(u, v, P):
        k = np.floor(v / per)
        r_ = v - k * per
        isw = (r_ > stone_h) if wood else np.zeros_like(v, bool)
        off = (k % 2) * length * 0.5
        j = np.floor((u + off) / length)
        h = (np.sin(j * 12.9898 + k * 78.233 + seed) * 43758.5453) % 1.0
        alb = base[None] * (0.86 + 0.24 * h)[:, None]
        jx = np.abs(((u + off) / length) % 1.0 - 0.5) > 0.47
        jy = (r_ < 0.03) | (np.abs(r_ - stone_h) < 0.03)
        alb = np.where((jx & ~isw)[:, None] | jy[:, None], alb * 0.72, alb)
        woodc = np.array([0.45, 0.30, 0.17]) * (0.9 + 0.2 * np.sin(u * 3.1))[:, None]
        alb = np.where(isw[:, None], woodc, alb)
        if burnt:
            soot = np.clip((v - 3.0) / 6.0, 0, 1) * burnt
            alb = alb * (1 - 0.75 * soot)[:, None]
            alb = np.where(isw[:, None], alb * (1 - 0.8 * burnt), alb)
        return alb
    return fn


def block(poly, h, mat_fn, top_col, doors=(), ink=True, alpha=1.0):
    """Yükselen dolu kütle (çatısı hep üstte: iç görünmez). doors: [(duvar, u0, u1, v0, v1, renk)]"""
    fs = []
    n = len(poly)
    for i in range(n):
        a, b = np.asarray(poly[i]), np.asarray(poly[(i + 1) % n])
        o, u, v = M.frame_uv(a, b)
        fs.append(Face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], top_col, mat=(mat_fn, o, u, v), alpha=alpha))
    fs.append(Face([(q[0], q[1], h) for q in poly], top_col, alpha=alpha))
    dfs = []
    for (i, u0, u1, v0, v1, col) in doors:
        if v0 >= h:
            continue
        a, t, nn, L = poly_wall(poly, i)
        A = np.array([a[0] + t[0] * u0, a[1] + t[1] * u0, 0]) + nn * 0.03
        B = np.array([a[0] + t[0] * u1, a[1] + t[1] * u1, 0]) + nn * 0.03
        top = min(v1, h)
        dfs.append(Face([A + [0, 0, v0], B + [0, 0, v0], B + [0, 0, top], A + [0, 0, top]], np.asarray(col), alpha=alpha, inkw=0.7))
    return fs, dfs


QURAYSH_STONE = np.array([0.56, 0.52, 0.48])


def scene_quraysh(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(14, 20, p), lerp(46, 40, p), lerp(1.8, 2.3, p), (0, 0, lerp(4.2, 4.8, p)), 46)
    bd = afternoon_bd()
    sun = nrm((-0.75, 0.35, 0.5))
    light = Light(sun=sun, sun_col=(1.15, 0.98, 0.80), sky=(0.42, 0.46, 0.56), gnd=(0.40, 0.33, 0.27))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.90, 0.84]), (60.0, 320.0))
    g = Obj([M.mataf_ground(r_mataf=0.01, walks=False, sand=(0.82, 0.72, 0.58))], closed=False, layer=0)
    pt.draw(pt.order([g]), light)
    dashed_ground(pt, cam, [M.C['iraqi'], IBRAHIM[1], IBRAHIM[2], M.C['shami']], a=ease((t - 0.2) / 0.5))
    hgt = 0.7 + 8.3 * ease((t - 0.15) / 3.4)
    door = [(0, 2.45, 4.35, 2.1, 5.0, (0.36, 0.22, 0.12))]
    fs, dfs = block(M.BASE, hgt, course_mat(QURAYSH_STONE, wood=True, seed=3), QURAYSH_STONE * 0.95, doors=door)
    cast_shadow(pt, fs, sun, strength=0.35)
    objs = rocks(cam, n=40) + old_houses(cam) + [Obj(fs, closed=True, layer=2), Obj(dfs, closed=True, layer=3)]
    pt.draw(pt.order(objs), light)
    f = post().apply(pt.img)
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- I: 684, Abdullah b. Zübeyr: yanan yapı, İbrâhim temelleri üzerine yeniden ----------
ZUBAYR_STONE = np.array([0.66, 0.62, 0.56])


def scene_zubayr(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(22, 14, p), lerp(52, 47, p), lerp(30, 27, p), (0, 2, lerp(4.0, 5.5, p)), 44)
    bd = afternoon_bd()
    sun = nrm((0.6, -0.35, 0.72))
    light = Light(sun=sun, sun_col=(1.1, 0.97, 0.82), sky=(0.42, 0.46, 0.56), gnd=(0.40, 0.33, 0.27))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.90, 0.84]), (70.0, 330.0))
    g = Obj([M.mataf_ground(r_mataf=0.01, walks=False, sand=(0.82, 0.72, 0.58))], closed=False, layer=0)
    pt.draw(pt.order([g]), light)
    # İbrâhim temelleri: altın kesik çizgi
    a_line = ease((t - 3.2) / 0.7)
    if a_line > 0:
        dashed_ground(pt, cam, IBRAHIM, col=(196, 150, 50), a=a_line, w=4.5, closed=True)
    objs = rocks(cam, n=40) + old_houses(cam)
    sh = []
    # yanmış Kureyş yapısı: is, kor; sonra çöker
    s_out = ease((t - 3.0) / 0.9)
    if s_out < 1:
        h_old = 9.0 * (1 - s_out)
        fs, _ = block(M.BASE, max(0.05, h_old), course_mat(QURAYSH_STONE, wood=True, seed=3, burnt=1.0), np.array([0.12, 0.1, 0.09]))
        objs += [Obj(fs, closed=True, layer=2)]
        sh += fs
    s_new = ease((t - 3.9) / 2.3)
    if s_new > 0:
        h_new = 13.5 * s_new
        doors = [(0, 1.5, 3.3, 0.0, 3.6, (0.34, 0.22, 0.13)), (2, float(np.hypot(*(IBRAHIM[3] - IBRAHIM[2]))) - 3.3,
                                                              float(np.hypot(*(IBRAHIM[3] - IBRAHIM[2]))) - 1.5, 0.0, 3.6, (0.34, 0.22, 0.13))]
        fs, dfs = block(IBRAHIM, max(0.05, h_new), course_mat(ZUBAYR_STONE, wood=False, seed=7), ZUBAYR_STONE * 1.02, doors=doors)
        objs += [Obj(fs, closed=True, layer=2), Obj(dfs, closed=True, layer=3)]
        sh += fs
    cast_shadow(pt, sh, sun, strength=0.35)
    pt.draw(pt.order(objs), light)
    f = post().apply(pt.img)
    # duman ve kor (yanık yapıdan)
    if s_out < 1:
        parts = []
        r = np.random.default_rng(13)
        for j in range(110):
            b = -2.0 + r.random() * 4.0
            age = t - b
            if age <= 0:
                continue
            o = np.array([r.uniform(-6, 6), r.uniform(-6, 6), 9.0 * (1 - s_out)])
            q = o + np.array([0.8, 0.3, r.uniform(2.0, 3.5)]) * age
            parts.append((q, 1.0 + age * 1.3, 0.3 * math.exp(-age / 2.5) * (1 - s_out)))
        m = dust_layer(cam, parts, None)
        f = f * (1 - m[..., None] * 0.7) + m[..., None] * 0.7 * np.array([0.36, 0.33, 0.32])
        emb = []
        r = np.random.default_rng(17)
        for j in range(26):
            q = np.array([r.uniform(-5, 5), r.uniform(-5, 5), 9.0 * (1 - s_out) + 0.05])
            xy, z = cam.proj(np.array([q]))
            fl = 0.5 + 0.5 * math.sin(t * 9 + j)
            emb.append((xy[0, 0], xy[0, 1], (0.5 + 0.5 * fl) * (1 - s_out)))
        gm = PT.glow(W, H, emb, 7)
        f = f + gm[..., None] * np.array([1.0, 0.45, 0.12]) * 0.8
    return np.clip(f, 0, 1).astype(np.float32)


SCENES.update({'foundation': scene_foundation, 'quraysh': scene_quraysh, 'zubayr': scene_zubayr})


# ---------- J: bugün dış yüzde 1614 taş; 1996'da numaralanıp onarıldı ----------
GOLD_DOOR = np.array([0.82, 0.63, 0.28])


def in_door(k):
    i, c, u0, u1, v0, v1 = LAYOUT[k]
    uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
    return i == 0 and M.DOOR_U[0] < uc < M.DOOR_U[1] and M.DOOR_V[0] < vc < M.DOOR_V[1]


def door_recess():
    """Kapı yerinden çıkarılan taşların kapladığı alan: koyu oyuk (arkası görünmesin)."""
    ks = [k for k in range(len(LAYOUT)) if in_door(k)]
    u0 = min(LAYOUT[k][2] for k in ks); u1 = max(LAYOUT[k][3] for k in ks)
    v0 = min(LAYOUT[k][4] for k in ks); v1 = max(LAYOUT[k][5] for k in ks)
    nn = M.wall_normal(0)
    A = M.at_wall(0, u0, v0) - nn * 0.25; B = M.at_wall(0, u1, v0) - nn * 0.25
    return Face([A, B, B + [0, 0, v1 - v0], A + [0, 0, v1 - v0]], np.array([0.2, 0.18, 0.16]), inkw=0.5)


def door_faces(col=GOLD_DOOR):
    i = 0
    nn = M.wall_normal(0)
    A = M.at_wall(0, M.DOOR_U[0], M.DOOR_V[0]) + nn * 0.06
    B = M.at_wall(0, M.DOOR_U[1], M.DOOR_V[0]) + nn * 0.06
    hgt = M.DOOR_V[1] - M.DOOR_V[0]
    fs = [Face([A, B, B + [0, 0, hgt], A + [0, 0, hgt]], col, inkw=0.9, emit=0.12)]
    # iki kanat çizgisi ve süs panelleri
    mid = (A + B) / 2
    for k in range(4):
        z0 = 0.4 + k * 0.7
        for side in (-1, 1):
            c0 = mid + (B - A) * 0.22 * side + nn * 0.01
            w = (B - A) * 0.16
            fs.append(Face([c0 - w + [0, 0, z0], c0 + w + [0, 0, z0], c0 + w + [0, 0, z0 + 0.5], c0 - w + [0, 0, z0 + 0.5]], col * 0.7, inkw=0.5, emit=0.1))
    return fs


def modern_bd():
    return sky_backdrop('modern_day', [(0, (0.46, 0.62, 0.80)), (0.4, (0.70, 0.78, 0.86)), (0.53, (0.95, 0.90, 0.80)),
                                       (0.56, (0.96, 0.91, 0.82)), (1, (0.6, 0.56, 0.52))],
                        cloud=(0.18, (0.99, 0.97, 0.95), 0.45), ridge_cols=((0.76, 0.70, 0.66), (0.68, 0.60, 0.55)),
                        yaw_deg=210, seed=81)


def modern_env(cam):
    """Bugünkü Mescid-i Haram (sade): açık taş revaklar, arkada yüksek genişleme binaları ve minareler, soluk saat kulesi."""
    objs = []
    u0, u1, v0, v1 = COURT
    sides = [((u0, v0), (u0, v1), U), ((u1, v1), (u1, v0), -U), ((u1, v0), (u0, v0), V), ((u0, v1), (u1, v1), -V)]
    for (a, b, inw) in sides:
        pa, pb = P2(*a), P2(*b)
        L = float(np.hypot(*(pb - pa)))
        fs, dm = M.arcade(pa, pb, inw, bays=int(L / 4.6), col=np.array([0.86, 0.82, 0.76]))
        objs.append(Obj(fs, closed=False, layer=1, sort=False, anchor=np.r_[(pa + pb) / 2, 4]))
        for c, R in dm[::2]:
            if visible(cam, c, 120):
                objs.append(Obj([M.dome(cam, c, R, np.array([0.92, 0.9, 0.86]))], closed=False, layer=1, anchor=c))
    # genişleme binaları (çok katlı, beyaz)
    for (a, b, inw, off) in ((( -150, -200), (-150, 170), U, 0), ((150, 170), (150, -200), -U, 0), ((150, -200), (-150, -200), V, 0)):
        pa, pb = P2(*a), P2(*b)
        tvec = (pb - pa) / np.hypot(*(pb - pa))
        n = 10
        for k in range(n):
            q0 = pa + (pb - pa) * (k / n); q1 = pa + (pb - pa) * ((k + 1) / n)
            base = [q0, q1, q1 + inw * -24, q0 + inw * -24]
            hh = 30 + 8 * math.sin(k * 1.3)
            cen = np.r_[(q0 + q1) / 2, hh / 2]
            if visible(cam, cen, 300):
                o, uax, vax = M.frame_uv(q0, q1)

                def fn(uu, vv, P):
                    arch = ((uu % 6.0) > 1.2) & ((uu % 6.0) < 4.8) & ((vv % 10.0) > 2.5) & ((vv % 10.0) < 8.0)
                    alb = np.repeat(np.array([[0.93, 0.92, 0.89]]), len(uu), 0)
                    return np.where(arch[:, None], np.array([0.55, 0.52, 0.5])[None], alb)
                fs = [Face([np.r_[q0, 0], np.r_[q1, 0], np.r_[q1, hh], np.r_[q0, hh]], np.array([0.93, 0.92, 0.89]), mat=(fn, o, uax, vax), inkw=0.6)]
                fs.append(Face([np.r_[b_, hh] for b_ in base], np.array([0.9, 0.89, 0.86]), inkw=0.6))
                objs.append(Obj(fs, closed=False, layer=1, anchor=cen))
    for (u, v) in ((-150, -120), (-150, 60), (150, -40), (150, 120), (-40, -200), (60, -200)):
        p = P2(u, v)
        if visible(cam, np.r_[p, 40], 400):
            objs.append(M.minaret(cam, p[0], p[1], 89.0, col=np.array([0.92, 0.9, 0.86]), base_h=30))
    # saat kulesi: soluk (göz Kâbe'ye gitsin)
    p = P2(-30, -420)
    if visible(cam, np.r_[p, 200], 600):
        fs = M.prism([(p[0] - 22, p[1] - 22), (p[0] + 22, p[1] - 22), (p[0] + 22, p[1] + 22), (p[0] - 22, p[1] + 22)], 0, 400, np.array([0.86, 0.85, 0.83]), inkw=0.4)
        fs += M.prism([(p[0] - 14, p[1] - 14), (p[0] + 14, p[1] - 14), (p[0] + 14, p[1] + 14), (p[0] - 14, p[1] + 14)], 400, 560, np.array([0.86, 0.85, 0.83]), inkw=0.4)
        objs.append(Obj(fs, closed=True, layer=0.5, anchor=np.r_[p, 200]))
    return objs


def stone_numbers(f, cam, t, t0, dur_sweep, fade_out, keys):
    """Görünen taşların yüzüne beyaz numara (sırayla belirir)."""
    from PIL import ImageFont
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    N = len(keys)
    for idx, (k, num) in enumerate(keys):
        ta = t0 + dur_sweep * idx / max(1, N)
        a = min(1.0, (t - ta) / 0.2) * fade_out
        if a <= 0:
            continue
        i, c, u0, u1, v0, v1 = LAYOUT[k]
        nn = M.wall_normal(i)
        p = M.at_wall(i, (u0 + u1) / 2, (v0 + v1) / 2) + nn * 0.05
        q = M.at_wall(i, (u0 + u1) / 2, v1) + nn * 0.05
        xy, z = cam.proj(np.array([p, q]))
        if z[0] < 2:
            continue
        hpx = abs(xy[0, 1] - xy[1, 1]) * 2
        size = int(max(9, min(30, hpx * 0.42)))
        fnt = ft('nunito_b', size)
        txt = str(num)
        tw = fnt.getlength(txt)
        d.text((xy[0, 0] - tw / 2, xy[0, 1] - size * 0.6), txt, font=fnt, fill=(250, 246, 236, int(235 * a)))
    im.alpha_composite(lay)
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


def scene_stones(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(26, 40, p), lerp(38, 27, p), lerp(5.5, 3.6, p), (0, 0, lerp(8.4, 7.6, p)), 44)
    bd = modern_bd()
    sun = nrm((0.55, 0.35, 0.75))
    light = Light(sun=sun, sun_col=(1.1, 1.0, 0.86), sky=(0.44, 0.48, 0.58), gnd=(0.45, 0.42, 0.38))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.94, 0.92, 0.88]), (70.0, 420.0))
    g = Obj([M.mataf_ground(paving=(0.88, 0.86, 0.82), sand=(0.86, 0.84, 0.80), r_mataf=60, tile=1.6, q=4, joint=0.9)], closed=False, layer=0)
    pt.draw(pt.order([g]), light)
    # örtü: başta var, kalkar; sonda geri gelir
    ka = 1 - ease((t - 0.25) / 1.1) + ease((t - (dur - 0.9)) / 0.8)
    ka = max(0.0, min(1.0, ka))
    # taşlar: söküm (dışa kayar) ve onarım
    stones, sh = [], []
    keys = []
    for k in range(len(LAYOUT)):
        i = LAYOUT[k][0]
        if i not in (0, 1) or in_door(k):
            continue
        ic, cc, uc, vc = stone_key(k)
        col = M.stone_color(i, cc, k)
        frac = (i + uc / M.wall_len(i)) / 2
        out = ease((t - (5.2 + frac * 0.8)) / 0.35) - ease((t - (6.4 + frac * 0.8)) / 0.35)
        bad = M._hash(k, 29) < 0.1
        if bad and t > 6.4 + frac * 0.8:
            col = NEW_STONE * (0.95 + 0.1 * M._hash(k, 3))
        if out > 0.001:
            nn = M.wall_normal(i)
            fs = stone_faces(k, col, lift=tuple(nn * 0.55 * out))
        else:
            fs = stone_faces(k, col)
        stones.append(Obj(fs, closed=True, layer=2))
        keys.append(k)
    numbered = [(k, j + 1) for j, k in enumerate(sorted(keys, key=lambda k: (LAYOUT[k][0], LAYOUT[k][1], LAYOUT[k][2])))]
    kis = []
    if ka > 0.01:
        kis = [Obj(M.kaaba_kiswa(alpha=ka)[:4], closed=True, layer=3)]
    extras = [Obj([door_recess()], closed=False, layer=1.5), Obj(door_faces(), closed=False, layer=3), Obj(M.hijr_wall(), closed=False, layer=3, anchor=(-2, 9, 0)),
              Obj(M.shadirvan(), closed=False, layer=3), Obj(M.mizab(), closed=False, layer=3)]
    cast_shadow(pt, M.kaaba_kiswa()[:4], sun, strength=0.33)
    pt.draw(pt.order(modern_env(cam) + stones + extras + kis), light)
    f = post().apply(pt.img)
    fo = 1 - ease((t - 7.2) / 0.5)
    if t > 3.0 and fo > 0:
        # yakındaki görünen yüzlerdeki taşlar numaralanır (alt sıradan başlayarak)
        vd = nrm(cam.pos * np.array([1, 1, 0]))
        vis = [(k, n) for k, n in numbered if np.dot(M.wall_normal(LAYOUT[k][0]), vd) > 0.55]
        vis.sort(key=lambda kn: (LAYOUT[kn[0]][1], LAYOUT[kn[0]][0], LAYOUT[kn[0]][2]))
        f = stone_numbers(f, cam, t, 3.1, 1.9, fo, vis)
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- K: bugün, tavaf; soru ----------
def golden_bd():
    return sky_backdrop('golden', [(0, (0.42, 0.50, 0.70)), (0.36, (0.80, 0.70, 0.66)), (0.5, (0.99, 0.80, 0.55)),
                                   (0.56, (1.0, 0.86, 0.6)), (1, (0.6, 0.5, 0.42))],
                        cloud=(0.25, (1.0, 0.86, 0.72), 0.5), ridge_cols=((0.72, 0.58, 0.55), (0.6, 0.48, 0.45)),
                        yaw_deg=196, sun=(0.92, 0.53, (1.0, 0.8, 0.5)), seed=91)


_PIL = np.random.default_rng(23)
PILGRIMS = []
for _j in range(1100):
    rr = 10.5 + 31.5 * _PIL.random() ** 1.6
    a0 = _PIL.uniform(0, 2 * math.pi)
    PILGRIMS.append((rr, a0, _PIL.uniform(0.8, 1.25), _PIL.random()))
HIJR_OUT, _ = M.hijr_ring()


def in_hijr(x, y):
    m = (M.C['iraqi'] + M.C['shami']) / 2
    nn = M.d(M.AXIS + 180); tt = M.d(M.AXIS + 90)
    dx, dy = x - m[0], y - m[1]
    a = dx * nn[0] + dy * nn[1]; b = dx * tt[0] + dy * tt[1]
    return a > -0.5 and (a / 10.5) ** 2 + (b / 7.4) ** 2 < 1


def maqam_model(cam):
    p = np.r_[M.d(61) * 0 + (M.C['aswad'] + (M.C['iraqi'] - M.C['aswad']) / 12.86 * 4.9 + M.d(61) * 11)]
    fs = M.prism([(p[0] - 0.9, p[1] - 0.9), (p[0] + 0.9, p[1] - 0.9), (p[0] + 0.9, p[1] + 0.9), (p[0] - 0.9, p[1] + 0.9)], 0, 0.6, M.MARBLE, inkw=0.5)
    fs.append(M.cylinder(cam, (p[0], p[1], 0), 0.6, 0.6, 2.2, np.array([0.80, 0.66, 0.36]), inkw=0.5))
    fs.append(M.dome(cam, (p[0], p[1], 2.2), 0.62, np.array([0.86, 0.72, 0.40])))
    return Obj(fs, closed=False, sort=False, layer=2, anchor=(p[0], p[1], 1))


def scene_today(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = orbit(lerp(12, 16, p), lerp(66, 58, p), lerp(24, 21, p), (0, 0, lerp(4.5, 5.2, p)), 44)
    bd = golden_bd()
    sun = nrm((-0.8, -0.1, 0.28))
    light = Light(sun=sun, sun_col=(1.25, 0.92, 0.62), sky=(0.42, 0.42, 0.52), gnd=(0.5, 0.42, 0.36))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.98, 0.86, 0.70]), (80.0, 420.0))
    g = Obj([M.mataf_ground(paving=(0.96, 0.95, 0.93), sand=(0.93, 0.92, 0.89), r_mataf=60, tile=1.6, q=4, joint=0.94)], closed=False, layer=0)
    pt.draw(pt.order([g]), light)
    kf = M.kaaba_kiswa()
    cast_shadow(pt, kf[:4], sun, strength=0.3)
    objs = modern_env(cam)
    objs.append(Obj(kf, closed=True, layer=2, name='kaaba'))
    objs.append(Obj(M.hijr_wall(), closed=False, layer=2, anchor=(-2, 9, 0)))
    objs.append(Obj(M.shadirvan(), closed=False, layer=2))
    objs.append(Obj(M.mizab(), closed=False, layer=2))
    objs.append(maqam_model(cam))
    # tavaf: Kâbe solda kalacak şekilde, yukarıdan bakınca saat yönünün tersine
    for (rr, a0, sp, ph) in PILGRIMS:
        om = 1.05 / rr * sp
        a = a0 + om * (t + 61.0)
        x, y = rr * math.cos(a) * 1.08, rr * math.sin(a)
        if in_hijr(x, y) or rr < 10.5:
            continue
        c = np.array([x, y, 0.0])
        if cam.depth(c) < 3:
            continue
        vh = nrm([x - cam.pos[0], y - cam.pos[1], 0]); rt = nrm(np.cross(vh, [0, 0, 1]))
        w_, h_ = 0.24, 1.45
        col = np.array([0.98, 0.97, 0.94]) if ph > 0.22 else (np.array([0.16, 0.15, 0.16]) if ph > 0.08 else np.array([0.55, 0.42, 0.36]))
        body = [c + rt * w_ * math.sin(a_) * 1.0 + np.array([0, 0, h_ * (0.5 - 0.5 * math.cos(a_))]) for a_ in np.linspace(0, math.pi, 7)]
        body = body + [c - rt * w_ * math.sin(a_) + np.array([0, 0, h_ * (0.5 - 0.5 * math.cos(a_))]) for a_ in np.linspace(math.pi, 0, 7)[1:-1]]
        hc = c + np.array([0, 0, h_ + 0.12])
        head = [hc + rt * 0.11 * math.cos(a_) + np.array([0, 0, 0.12 * math.sin(a_)]) for a_ in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
        hcol = np.array([0.30, 0.22, 0.17]) if ph > 0.22 else col
        objs.append(Obj([Face(body, col, ink=False, two=True), Face(head, hcol, ink=False, two=True)], closed=False, sort=False, layer=2, anchor=c + [0, 0, 0.8]))
    pt.draw(pt.order(objs), light)
    f = post().apply(pt.img)
    return np.clip(f, 0, 1).astype(np.float32)


SCENES.update({'stones': scene_stones, 'today': scene_today})


# ---------- C: ulemâdan fetva (insan çizilmez: kandil ışığında masa, kitap, mühürlenen kâğıt) ----------
LAMP = (905, 1050)
SEAL = (330, 1818)
FET_H = 2400


def _rgb(c, a=255):
    return tuple(int(max(0, min(1, v)) * 255) for v in c) + (a,)


def _fetva_static():
    S2 = SS
    w, h = W * S2, FET_H * S2
    r = np.random.default_rng(5)
    c = np.zeros((h, w, 3), np.float32)
    # duvar (sıva) ve masa
    wall = PT.fbm(h // 4, w // 4, [(60, .5), (20, .3), (6, .2)], 3)
    wall = np.asarray(Image.fromarray(wall, 'F').resize((w, h), Image.BILINEAR))
    c[:] = np.array([0.36, 0.26, 0.19]) * (0.88 + 0.22 * wall[..., None])
    im = Image.fromarray((c * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    ink = _rgb((0.16, 0.10, 0.07), 235)
    # kemerli pencere: gece, minare silueti, hilal
    x0, x1, y0, y1 = 300 * S2, 780 * S2, 150 * S2, 930 * S2
    win = [(x0, y1), (x0, y0 + 240 * S2)]
    for k in range(21):
        a = math.pi * k / 20
        xm = (x0 + x1) / 2; rx = (x1 - x0) / 2
        win.append((xm - rx * math.cos(a), y0 + 240 * S2 - 240 * S2 * math.sin(a) ** 0.85))
    win += [(x1, y0 + 240 * S2), (x1, y1)]
    d.polygon(win, fill=_rgb((0.10, 0.13, 0.26)))
    for k in range(40):
        sx, sy = r.uniform(x0 + 20, x1 - 20), r.uniform(y0 + 60 * S2, y1 - 300 * S2)
        rad = r.uniform(1.5, 3.5) * S2
        d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=(240, 236, 210, int(r.uniform(120, 230))))
    # hilal
    mx, my, mr = 640 * S2, 330 * S2, 34 * S2
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(246, 234, 190, 255))
    d.ellipse([mx - mr + 14 * S2, my - mr - 6 * S2, mx + mr + 14 * S2, my + mr - 6 * S2], fill=_rgb((0.10, 0.13, 0.26)))
    # uzakta minare ve damlar
    sil = _rgb((0.05, 0.06, 0.12))
    d.rectangle([x0, 780 * S2, x1, y1], fill=sil)
    for (bx, bw, bh) in ((330, 90, 60), (430, 120, 95), (560, 70, 40), (650, 120, 80)):
        d.rectangle([bx * S2, (780 - bh) * S2, (bx + bw) * S2, 790 * S2], fill=sil)
    d.rectangle([505 * S2, 470 * S2, 527 * S2, 790 * S2], fill=sil)
    d.rectangle([497 * S2, 560 * S2, 535 * S2, 572 * S2], fill=sil)
    d.polygon([(503 * S2, 470 * S2), (529 * S2, 470 * S2), (516 * S2, 420 * S2)], fill=sil)
    for k in range(8):
        wx, wy = r.uniform(340, 740) * S2, r.uniform(720, 770) * S2
        d.rectangle([wx, wy, wx + 7 * S2, wy + 9 * S2], fill=(230, 170, 90, 200))
    d.line(win + [win[0]], fill=ink, width=int(5 * S2))
    d.rectangle([x0 - 30 * S2, y1, x1 + 30 * S2, y1 + 34 * S2], fill=_rgb((0.42, 0.30, 0.21)), outline=ink, width=int(3 * S2))
    # masa (ahşap)
    ty = 1010 * S2
    d.rectangle([0, ty, w, h], fill=_rgb((0.45, 0.28, 0.16)))
    for k in range(70):
        yy = r.uniform(ty, h)
        amp = r.uniform(2, 8) * S2
        pts = [(x, yy + amp * math.sin(x / (r.uniform(140, 260) * S2) + k)) for x in np.linspace(0, w, 40)]
        d.line(pts, fill=_rgb((0.30, 0.17, 0.09), int(r.uniform(50, 120))), width=int(r.uniform(1.5, 3.5) * S2))
    d.line([(0, ty), (w, ty)], fill=ink, width=int(4 * S2))
    d.rectangle([0, ty - 14 * S2, w, ty], fill=_rgb((0.52, 0.33, 0.19)))
    # açık kitap
    bx, by = 520 * S2, 1430 * S2
    pw, ph = 330 * S2, 400 * S2
    d.polygon([(bx - pw - 14 * S2, by - ph / 2 + 16 * S2), (bx + pw + 14 * S2, by - ph / 2 + 16 * S2), (bx + pw + 20 * S2, by + ph / 2 + 22 * S2),
               (bx - pw - 20 * S2, by + ph / 2 + 22 * S2)], fill=_rgb((0.42, 0.14, 0.10)), outline=ink)
    for side in (-1, 1):
        pts = []
        for k in range(13):
            t = k / 12
            x = bx + side * pw * t
            y = by - ph / 2 - 26 * S2 * math.sin(math.pi * min(1, t * 1.4)) * (1 - t * 0.3)
            pts.append((x, y))
        pts += [(bx + side * pw, by + ph / 2), (bx, by + ph / 2 + 10 * S2)]
        d.polygon(pts, fill=_rgb((0.94, 0.88, 0.75)), outline=ink)
        # yazı bloğu: soyut satırlar (okunur yazı taklidi yok)
        for k in range(15):
            yy = by - ph / 2 + 60 * S2 + k * 21 * S2
            xa = bx + side * 40 * S2; xb = bx + side * (pw - 40 * S2)
            if k in (0, 7):
                d.line([(min(xa, xb) + 40 * S2, yy), (max(xa, xb) - 40 * S2, yy)], fill=(150, 60, 40, 150), width=int(4 * S2))
                continue
            seg = [(x, yy + 1.5 * S2 * math.sin(x / (9 * S2))) for x in np.linspace(min(xa, xb), max(xa, xb), 30)]
            d.line(seg, fill=(90, 60, 40, 70), width=int(3 * S2))
        d.rectangle([min(bx + side * 24 * S2, bx + side * (pw - 24 * S2)), by - ph / 2 + 40 * S2,
                     max(bx + side * 24 * S2, bx + side * (pw - 24 * S2)), by + ph / 2 - 30 * S2], outline=(150, 90, 50, 150), width=int(3 * S2))
    d.line([(bx, by - ph / 2 - 8 * S2), (bx, by + ph / 2 + 10 * S2)], fill=ink, width=int(3 * S2))
    d.polygon([(bx + 30 * S2, by + ph / 2), (bx + 52 * S2, by + ph / 2), (bx + 48 * S2, by + ph / 2 + 120 * S2), (bx + 41 * S2, by + ph / 2 + 104 * S2),
               (bx + 33 * S2, by + ph / 2 + 120 * S2)], fill=_rgb((0.62, 0.12, 0.10)), outline=ink)
    # fetva kâğıdı: açık uç ve rulo, kırmızı kurdele
    fx, fy = 110 * S2, 1735 * S2
    paper = [(fx, fy), (fx + 470 * S2, fy - 40 * S2), (fx + 500 * S2, fy + 190 * S2), (fx + 30 * S2, fy + 230 * S2)]
    d.polygon(paper, fill=_rgb((0.95, 0.90, 0.78)), outline=ink)
    for k in range(5):
        yy = fy + 40 * S2 + k * 30 * S2
        d.line([(fx + 60 * S2, yy - k * 2 * S2), (fx + 300 * S2, yy - 18 * S2 - k * 2 * S2)], fill=(90, 60, 40, 80), width=int(3 * S2))
    rx0 = fx + 470 * S2
    roll = [(rx0, fy - 40 * S2), (rx0 + 60 * S2, fy - 48 * S2), (rx0 + 92 * S2, fy + 186 * S2), (rx0 + 30 * S2, fy + 192 * S2)]
    d.polygon(roll, fill=_rgb((0.88, 0.82, 0.68)), outline=ink)
    d.line([(rx0 + 28 * S2, fy - 44 * S2), (rx0 + 60 * S2, fy + 190 * S2)], fill=(120, 90, 60, 120), width=int(3 * S2))
    d.line([(rx0 - 10 * S2, fy + 70 * S2), (rx0 + 100 * S2, fy + 58 * S2)], fill=_rgb((0.70, 0.13, 0.10)), width=int(7 * S2))
    d.line([(rx0 + 40 * S2, fy + 64 * S2), (rx0 + 70 * S2, fy + 150 * S2)], fill=_rgb((0.70, 0.13, 0.10)), width=int(5 * S2))
    # mürekkep hokkası ve kamış kalem
    ix, iy = 830 * S2, 1790 * S2
    d.ellipse([ix - 78 * S2, iy - 40 * S2, ix + 78 * S2, iy + 70 * S2], fill=_rgb((0.10, 0.18, 0.16)), outline=ink, width=int(3 * S2))
    d.ellipse([ix - 40 * S2, iy - 52 * S2, ix + 40 * S2, iy - 22 * S2], fill=_rgb((0.05, 0.05, 0.06)), outline=ink, width=int(3 * S2))
    d.ellipse([ix - 50 * S2, iy - 20 * S2, ix - 20 * S2, iy + 10 * S2], fill=(220, 230, 220, 60))
    d.line([(ix + 6 * S2, iy - 40 * S2), (ix + 210 * S2, iy - 300 * S2)], fill=_rgb((0.70, 0.55, 0.32)), width=int(12 * S2))
    d.line([(ix + 6 * S2, iy - 40 * S2), (ix + 210 * S2, iy - 300 * S2)], fill=ink, width=int(2 * S2))
    # kandil (pirinç kaide)
    lx, ly = LAMP[0] * S2, LAMP[1] * S2
    d.ellipse([lx - 70 * S2, ly + 120 * S2, lx + 70 * S2, ly + 150 * S2], fill=_rgb((0.50, 0.36, 0.17)), outline=ink, width=int(3 * S2))
    d.polygon([(lx - 16 * S2, ly + 125 * S2), (lx + 16 * S2, ly + 125 * S2), (lx + 10 * S2, ly + 60 * S2), (lx - 10 * S2, ly + 60 * S2)],
              fill=_rgb((0.62, 0.46, 0.22)), outline=ink)
    d.ellipse([lx - 64 * S2, ly + 10 * S2, lx + 64 * S2, ly + 70 * S2], fill=_rgb((0.70, 0.52, 0.24)), outline=ink, width=int(3 * S2))
    d.polygon([(lx + 50 * S2, ly + 34 * S2), (lx + 110 * S2, ly + 18 * S2), (lx + 112 * S2, ly + 30 * S2), (lx + 56 * S2, ly + 52 * S2)],
              fill=_rgb((0.66, 0.49, 0.22)), outline=ink)
    a = np.asarray(im, np.float32) / 255.0
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def scene_fetva(t, dur):
    base = cached_img('fetva_v01', _fetva_static)
    p = ease(t / max(dur, 1e-6))
    sc = lerp(1.04, 1.12, p)
    cx, cy = lerp(548, 528, p), lerp(1230, 1440, p)
    # ekran = (resim - merkez) * ölçek + ekran merkezi
    X = lambda x, y: ((x - cx) * sc + W / 2, (y - cy) * sc + H / 2)
    x0 = cx - (W / 2) / sc; y0 = cy - (H / 2) / sc
    img = base.transform((W * SS, H * SS), Image.AFFINE, (1 / sc, 0, x0 * SS, 0, 1 / sc, y0 * SS), resample=Image.BICUBIC)
    d = ImageDraw.Draw(img, 'RGBA')
    ink = _rgb((0.16, 0.10, 0.07), 235)
    # mühür: pirinç mühür iner, basar, kalkar; kırmızı mühür kalır
    t_press = 2.5
    sx, sy = X(*SEAL)
    k = sc * SS
    if t >= t_press:
        a = min(1.0, (t - t_press) / 0.08)
        R = 40 * k
        d.ellipse([sx * SS - R, sy * SS - R * 0.8, sx * SS + R, sy * SS + R * 0.8], fill=(150, 26, 22, int(250 * a)), outline=(90, 14, 12, int(255 * a)), width=int(3 * k))
        for j in range(8):
            ang = j * math.pi / 4
            d.line([(sx * SS, sy * SS), (sx * SS + 26 * k * math.cos(ang), sy * SS + 21 * k * math.sin(ang))], fill=(205, 70, 55, int(200 * a)), width=int(3 * k))
        d.ellipse([sx * SS - 10 * k, sy * SS - 8 * k, sx * SS + 10 * k, sy * SS + 8 * k], fill=(210, 80, 60, int(220 * a)))
    hgt = None
    if 1.7 <= t < t_press:
        hgt = 260 * (1 - ease((t - 1.7) / (t_press - 1.7)))
    elif t_press <= t < t_press + 0.65:
        hgt = 260 * ease((t - t_press - 0.12) / 0.5)
    if hgt is not None:
        bx, byy = sx * SS, (sy - hgt * sc) * SS
        d.ellipse([bx - 44 * k, byy - 14 * k, bx + 44 * k, byy + 14 * k], fill=_rgb((0.62, 0.47, 0.22)), outline=ink, width=int(3 * k))
        d.rectangle([bx - 36 * k, byy - 70 * k, bx + 36 * k, byy], fill=_rgb((0.66, 0.50, 0.24)), outline=ink, width=int(3 * k))
        d.rectangle([bx - 14 * k, byy - 200 * k, bx + 14 * k, byy - 70 * k], fill=_rgb((0.40, 0.25, 0.13)), outline=ink, width=int(3 * k))
        d.ellipse([bx - 26 * k, byy - 236 * k, bx + 26 * k, byy - 190 * k], fill=_rgb((0.42, 0.26, 0.14)), outline=ink, width=int(3 * k))
    # alev
    lx, ly = X(LAMP[0] + 108, LAMP[1] + 12)
    fl = 0.85 + 0.1 * math.sin(t * 17) + 0.06 * math.sin(t * 31 + 1)
    fh = 46 * fl * sc
    fw = 13 * sc
    flame = [(lx * SS, (ly - fh) * SS), ((lx + fw) * SS, (ly - fh * 0.35) * SS), ((lx + fw * 0.6) * SS, ly * SS), ((lx - fw * 0.6) * SS, ly * SS),
             ((lx - fw) * SS, (ly - fh * 0.35) * SS)]
    d.polygon(flame, fill=(255, 196, 90, 255))
    d.polygon([(lx * SS, (ly - fh * 0.6) * SS), ((lx + fw * 0.45) * SS, (ly - fh * 0.2) * SS), (lx * SS, ly * SS), ((lx - fw * 0.45) * SS, (ly - fh * 0.2) * SS)],
              fill=(255, 245, 200, 255))
    f = post().apply(img)
    # kandil ışığı: sıcak, titrek; köşeler karanlık
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
    L = 0.42 + 0.78 * fl * np.exp(-rr / 900.0)
    f = f * L[..., None] * np.array([1.08, 0.96, 0.82]) + np.exp(-rr / 120.0)[..., None] * np.array([1.0, 0.7, 0.35]) * 0.35 * fl
    return np.clip(f, 0, 1).astype(np.float32)


SCENES['fetva'] = scene_fetva
