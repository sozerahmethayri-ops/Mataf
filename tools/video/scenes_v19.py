# 19 Registan (Semerkant) Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Kişi çizilmez (Uluğ Bey, Timur, hocalar, talebeler, tüccarlar yok): adlar etiketle anlatılır.
# Şîrdâr taçkapısındaki kaplan ve güneş yalnız orta uzaklıktan; güneş yüzsüz düz disk. Yazı ve yazı taklidi yok.
# Bilgi: TDV İslâm Ansiklopedisi "Uluğ Bey Medresesi", "Şîrdâr Medresesi", "Uluğ Bey", "Semerkant Rasathânesi", "Semerkant".
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v03 as S3  # noqa: E402
import scenes_v06 as S6  # noqa: E402
import scenes_v12 as S12  # noqa: E402
import scenes_v15 as S15  # noqa: E402
from sb.geo import Cam, Light, Obj, nrm  # noqa: E402
from sb import registan as R  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
HERE = os.path.dirname(os.path.abspath(__file__))
V19 = os.path.join(S1.WORK, 'v19')
try:
    TIM = json.load(open(os.path.join(V19, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
line_glow = S12.line_glow
scr, sun_vec = S15.scr, S15.sun_vec
INK8, RED8 = S12.INK8, S12.RED8

FOG_GOLD = (np.array([0.97, 0.87, 0.74]), (300.0, 1500.0))
FOG_DAY = (np.array([0.90, 0.90, 0.88]), (360.0, 1700.0))
FOG_FAR = (np.array([0.88, 0.89, 0.90]), (700.0, 4200.0))
FOG_DUSK = (np.array([0.78, 0.62, 0.56]), (260.0, 1300.0))


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _cl(x):
    return max(0.0, min(1.0, x))


UB, SD, TK = R.MADRASAS['ub'], R.MADRASAS['sd'], R.MADRASAS['tk']


# ---------- gökyüzü: düzlük, uzakta dağlar (güneye bakınca karlı Zerefşan sıradağları) ----------
def _reg_paint(Wb, Hb, hy, stops, cloud, far, mid, haze, seed, snow=False):
    c = PT.sky_gradient(Hb, Wb, stops)
    if cloud is not None:
        cov, ccol, dens = cloud
        m = PT.cloud_mask(Hb, Wb, seed + 21, cover=cov, scale=1.0)
        yy = np.linspace(0, 1, Hb)[:, None]
        m = m * PT.smoothstep(0.58, 0.22, yy)
        PT.over(c, m * dens, ccol, 1.0)
    amp = 320 if snow else 150
    r0 = PT.ridge_mask(Hb, Wb, hy + 6, amp, seed + 5, rough=0.75, peaks=2.6 if snow else 1.8)
    PT.wash(c, r0, far, density=0.55, edge=0.35, seed=seed + 3)
    if snow:
        top = np.argmax(r0 > 0.5, axis=0).astype(np.float32)
        hgt = (hy + 6) - top
        yy = np.arange(Hb, dtype=np.float32)[:, None]
        cap = (yy < top[None] + 0.32 * hgt[None]) & (hgt[None] > 0.42 * amp)
        PT.wash(c, r0 * cap, (0.97, 0.97, 0.98), density=0.82, edge=0.25, seed=seed + 4)
    r1 = PT.ridge_mask(Hb, Wb, hy + 9, 60, seed + 9, rough=0.5, peaks=4.0)
    PT.wash(c, r1, mid, density=0.66, edge=0.35, seed=seed + 7)
    yy = np.arange(Hb, dtype=np.float32)[:, None]
    hz = np.clip(1 - np.abs(yy - hy) / 70.0, 0, 1) * np.ones((1, Wb), np.float32)
    PT.over(c, hz * 0.5, haze, 1.0)
    return c


_BDS = {
    'gold': ([(0, (0.40, 0.50, 0.72)), (0.36, (0.80, 0.74, 0.70)), (0.5, (0.99, 0.86, 0.64)), (0.56, (1.0, 0.89, 0.68)), (1, (0.58, 0.48, 0.34))],
             (0.16, (1.0, 0.90, 0.78), 0.30), (0.78, 0.70, 0.68), (0.66, 0.58, 0.46), (1.0, 0.89, 0.74), 1901),
    'day': ([(0, (0.36, 0.56, 0.84)), (0.4, (0.64, 0.78, 0.92)), (0.53, (0.92, 0.93, 0.90)), (0.56, (0.94, 0.93, 0.88)), (1, (0.62, 0.58, 0.46))],
            (0.18, (0.99, 0.99, 0.97), 0.42), (0.64, 0.70, 0.78), (0.60, 0.60, 0.48), (0.94, 0.93, 0.88), 1903),
    'dusk': ([(0, (0.20, 0.24, 0.44)), (0.34, (0.52, 0.44, 0.58)), (0.5, (0.96, 0.64, 0.46)), (0.56, (0.99, 0.74, 0.52)), (1, (0.38, 0.30, 0.26))],
             (0.20, (0.98, 0.72, 0.62), 0.34), (0.52, 0.44, 0.52), (0.40, 0.33, 0.32), (0.98, 0.74, 0.54), 1905),
}
_CBD = {}


def reg_bd(kind, yaw0=0.0, snow=False):
    key = f'{kind}_{yaw0:.2f}_{int(snow)}'
    if key not in _CBD:
        stops, cloud, far, mid, haze, seed = _BDS[kind]
        Wb, Hb = int(W * 2.4), int(H * 3.0)
        hy = int(Hb * 0.64)
        c = S1.cached_arr(f'bd_reg2_{kind}_{int(snow)}', lambda: _reg_paint(Wb, Hb, hy, stops, cloud, far, mid, haze, seed, snow))
        _CBD[key] = PT.Backdrop(c, hy, yaw0)
    return _CBD[key]


def light_gold(b=100, e=24):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.22, 0.97, 0.72), sky=(0.42, 0.45, 0.56), gnd=(0.46, 0.38, 0.30))


def light_day(b=160, e=50):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.10, 1.02, 0.90), sky=(0.44, 0.49, 0.60), gnd=(0.44, 0.40, 0.33))


def light_dusk(b=250, e=6):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(0.95, 0.62, 0.44), sky=(0.40, 0.38, 0.52), gnd=(0.32, 0.26, 0.24))


_POSTS = {}


def post_for(w, h):
    if (w, h) == (W, H):
        return S1.post()
    if (w, h) not in _POSTS:
        _POSTS[(w, h)] = PT.Post(w, h, ss=SS, wob=1.7)
    return _POSTS[(w, h)]


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0):
    """objs[0] zemin. Avlu zeminleri gölgeden önce çizilir (gölge avluya da düşsün)."""
    pt = R.RPainter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    flat = [objs[0]] + [o for o in objs[1:] if o.name == 'court']
    rest = [o for o in objs[1:] if o.name != 'court']
    for o in flat:
        pt.draw(pt.order([o]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in rest if o.name not in ('hill', 'section', 'halfcyl') for fc in o.faces
              if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(rest), light)
    return np.clip(post_for(cam.W, cam.H).apply(pt.img), 0, 1).astype(np.float32)


def world(cam, extra=(), **kw):
    return R.scene(cam, extra=extra, **kw)


# ---------- harita: Orta Asya ----------
MK = 100.0
LON0, LAT1, LON1, LAT0 = 40.0, 58.0, 82.0, 22.0
COSL = math.cos(math.radians(40))
MW, MH = int((LON1 - LON0) * COSL * MK), int((LAT1 - LAT0) * MK)
ARAL = [(58.3, 45.0), (58.5, 45.9), (59.5, 46.4), (60.5, 46.4), (61.5, 46.3), (61.6, 45.6), (61.0, 44.5), (60.3, 43.6), (59.6, 43.6),
        (59.0, 44.0), (58.6, 44.4)]
RIVERS = [
    [(73.0, 37.3), (70.0, 37.5), (68.3, 37.1), (67.3, 37.2), (65.5, 38.2), (64.4, 38.9), (63.6, 39.1), (62.4, 40.0), (61.2, 41.0),
     (60.6, 41.55), (59.6, 42.5), (59.5, 43.5), (59.8, 44.0)],                                     # Ceyhun (Amuderya)
    [(72.0, 41.0), (69.6, 40.3), (68.8, 40.9), (68.6, 41.3), (68.3, 42.3), (68.3, 43.3), (65.5, 44.8), (62.0, 46.0), (61.0, 46.2)],   # Seyhun
    [(70.0, 39.4), (67.0, 39.65), (64.4, 39.8), (63.8, 39.6)],                                      # Zerefşan
]
SEMERKANT = (66.97, 39.65)
_MAP = {}


def mxy(lon, lat):
    return ((lon - LON0) * COSL * MK, (LAT1 - lat) * MK)


def _ring_area(r):
    a = 0.0
    for i in range(len(r)):
        x0, y0 = r[i]
        x1, y1 = r[(i + 1) % len(r)]
        a += x0 * y1 - x1 * y0
    return a / 2


def _map_canvas():
    data = json.load(open(os.path.join(HERE, 'data', 'coast_v19.json')))
    w, h = MW, MH
    land = Image.new('L', (w, h), 0)
    dl = ImageDraw.Draw(land)
    rings = []
    # büyükten küçüğe: kara (saat yönü), Hazar (delik, ters yön), sonra küçük adalar
    for r in sorted(data['rings'], key=lambda q: -abs(_ring_area(q))):
        a = _ring_area(r)
        pts = [mxy(lo, la) for lo, la in r]
        dl.polygon(pts, fill=255 if a <= 0 else 0)
        rings.append(pts)
    aral = [mxy(lo, la) for lo, la in ARAL]
    dl.polygon(aral, fill=0)
    rings.append(aral)
    lm = np.asarray(land.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
    c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 63)
    c *= (0.95 + 0.08 * st)[..., None]
    sea = 1 - lm
    PT.wash(c, sea, (0.58, 0.70, 0.74), density=0.55, edge=0.5, var=0.12, seed=8, edge_r=9)
    far = PT.fblur(lm, 14)
    for th, a in ((0.22, 0.30), (0.09, 0.2), (0.035, 0.14)):
        band = np.clip(1 - np.abs(far - th) / 0.012, 0, 1) * sea
        PT.wash(c, band, (0.30, 0.45, 0.52), density=a, edge=0.0, var=0.2, seed=int(th * 100) + 1)
    PT.wash(c, lm, (0.86, 0.75, 0.55), density=0.5, edge=0.45, var=0.25, seed=10, edge_r=7)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    for pts in rings:
        if len(pts) > 2:
            d.line(pts + [pts[0]], fill=INK8 + (200,), width=3, joint='curve')
    for rv in RIVERS:
        pts = [mxy(*p) for p in rv]
        d.line(pts, fill=(150, 186, 200, 200), width=9, joint='curve')
        d.line(pts, fill=(60, 104, 136, 230), width=4, joint='curve')
    r = np.random.default_rng(19)
    # dağ işaretleri: Pamir ve Tanrı Dağları, Hindukuş, Kopetdağ, Elburz, Zagros, Kafkaslar (temsilî)
    for (lo0, la0, lo1, la1, n) in ((70.5, 38.2, 75.5, 41.8, 12), (67.5, 35.2, 72.5, 36.4, 8), (54.5, 38.0, 60.0, 37.2, 7),
                                    (50.5, 36.3, 54.5, 36.6, 5), (46.5, 34.5, 53.0, 29.8, 9), (40.5, 43.0, 47.5, 41.6, 8),
                                    (67.5, 39.2, 69.5, 39.0, 3)):
        for k in range(n):
            tt = k / max(1, n - 1)
            x, y = mxy(lo0 + (lo1 - lo0) * tt + r.normal(0, 0.25), la0 + (la1 - la0) * tt + r.normal(0, 0.25))
            sz = r.uniform(16, 24)
            d.line([(x - sz, y + sz * 0.6), (x, y - sz * 0.5), (x + sz, y + sz * 0.6)], fill=INK8 + (150,), width=3, joint='curve')
            d.line([(x + 2, y - sz * 0.45), (x + sz * 0.55, y + sz * 0.45)], fill=INK8 + (70,), width=2)
    for txt, (lo, la), sz in (('Hazar Denizi', (50.6, 41.8), 62), ('Aral Gölü', (60.0, 47.0), 50)):
        f = S1.ft('lora_i', sz)
        x, y = mxy(lo, la)
        tw = f.getlength(txt)
        d.text((x - tw / 2, y - sz / 2), txt, font=f, fill=(40, 80, 100, 190))
    return im


def map_canvas():
    if 'map' not in _MAP:
        _MAP['map'] = S1.cached_img('map_v19b', _map_canvas)
    return _MAP['map']


def map_frame(center, deg, draws):
    im = map_canvas()
    scale = W / (deg * COSL * MK)
    cx, cy = mxy(*center)
    sx, sy = W / 2, H * 0.47
    x0, y0 = cx - sx / scale, cy - sy / scale
    big = im.transform((W * SS, H * SS), Image.AFFINE, (1 / (scale * SS), 0, x0, 0, 1 / (scale * SS), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190)).convert('RGBA')
    d = ImageDraw.Draw(big, 'RGBA')

    def S(lon, lat):
        p = mxy(lon, lat)
        return ((p[0] - cx) * scale * SS + sx * SS, (p[1] - cy) * scale * SS + sy * SS)
    draws(d, S)
    return S1.post().apply(big.convert('RGB'), wobble=False)


def _dot(d, xy, a, big=False):
    if a <= 0:
        return
    x, y = xy
    rr = (13 if big else 9) * Z
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(250, 240, 220, int(255 * a)), outline=INK8 + (int(255 * a),), width=3 * Z)
    if big:
        d.ellipse([x - rr * 0.45, y - rr * 0.45, x + rr * 0.45, y + rr * 0.45], fill=RED8 + (int(255 * a),))


def _ring3(c, r, z, n=48):
    return [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)]


def _part(pts, g):
    """Çoklu çizginin baştan g kesri (0..1)."""
    P = np.asarray(pts, float)
    if g >= 0.999 or len(P) < 2:
        return [tuple(p) for p in P]
    seg = np.linalg.norm(P[1:] - P[:-1], axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    L = cum[-1] * max(0.0, g)
    k = int(np.searchsorted(cum, L, side='right') - 1)
    k = min(max(k, 0), len(P) - 2)
    u = (L - cum[k]) / max(seg[k], 1e-9)
    return [tuple(p) for p in P[:k + 1]] + [tuple(P[k] + (P[k + 1] - P[k]) * u)]


# ---------- 1: kanca: medresenin arka eyvanında ders düzeni ----------
def lesson_group(cam, emit=0.0):
    return [(0.0, [(o, -0.5 if o.name == 'rug' else 0.0) for o in R.lesson_set(cam, 'ub', emit)])]


def s_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    lf = UB['lf']
    cam = Cam(lf.p(lerp(-2.8, -1.4, p), lerp(34.0, 45.0, p), lerp(2.5, 1.8, p)), lf.p(0.0, 58.0, lerp(4.4, 2.7, p)), 58, W, H)
    sun, light = light_gold(108, 42)
    td = cue('s_hook', 'ders', 2.17)
    tq = cue('s_hook', 'soru', 3.59)
    em = 0.35 * fade(t, td - 0.2, 0.6)
    objs = world(cam, which=('ub',), town_on=False, extra=lesson_group(cam, em))
    f = render(cam, reg_bd('gold', math.radians(270)), light, FOG_GOLD, objs, sun, 0.3)
    kx, ky = lf.xy(0.0, UB['court'][2] + 2.2)
    f = glow_on(f, cam, [((kx, ky, 1.4), 1.3, 0.55 * fade(t, tq - 0.2, 0.5))])
    tags = []
    x, y, z = scr(cam, lf.p(0.0, UB['court'][2] + 0.2, 2.6))
    if z > 1:
        tags.append((x, y + 190, 'ders', fade(t, td - 0.1, 0.35), 50))
    x, y, z = scr(cam, (kx, ky, 2.6))
    if z > 1:
        tags.append((x, y - 150, 'soru', fade(t, tq - 0.1, 0.35), 50))
    return tag_on(f, tags)


# ---------- 2: harita: Semerkant ----------
def s_map(t, dur):
    p = ease(t / max(dur, 1e-6))
    deg = lerp(22.0, 8.5, ease(t / max(dur * 0.85, 1e-6)))
    center = (lerp(57.0, 66.6, p), lerp(41.5, 39.9, p))
    ts = cue('s_map', 'semerkant', 0.74)

    def draws(d, S):
        b = fade(t, ts - 0.2, 0.35)
        _dot(d, S(*SEMERKANT), b, big=True)
        x, y = S(*SEMERKANT)
        S12._label(d, (x, y - 56 * Z), 'Semerkant', b, 58, col=INK8)
    return map_frame(center, deg, draws)


# ---------- 3: meydan (registan): güneyden kuşbakışı ----------
SQ_LINE = [(-35.0, -45.0, 0.2), (-35.0, 40.0, 0.2), (35.0, 40.0, 0.2), (35.0, -45.0, 0.2)]


def s_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(192, 185, p), lerp(196, 176, p), lerp(150, 134, p), (0.0, 12.0, 0.0), 56)
    sun, light = light_day(150, 42)
    objs = world(cam, far=650.0)
    f = render(cam, reg_bd('day', 0.0), light, FOG_DAY, objs, sun, 0.24)
    tm = cue('s_name', 'meydan', 0.93)
    f = line_glow(f, cam, SQ_LINE, 0.9 * fade(t, tm - 0.15, 0.5), width=14)
    return f


# ---------- 4: Uluğ Bey zamanında pazar yeri ----------
def s_market(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(148, 156, p), lerp(84, 70, p), lerp(34, 28, p), (-4.0, -2.0, 2.0), 52)
    sun, light = light_gold(118, 32)
    objs = world(cam, which=(), market=True, far=520.0, extra=R.market(cam, n_rows=5, n_cols=9))
    f = render(cam, reg_bd('gold', math.radians(320)), light, FOG_GOLD, objs, sun, 0.3)
    tp = cue('s_market', 'pazar', 1.87)
    x, y, z = scr(cam, (-4.0, 3.0, 6.0))
    return tag_on(f, [(x, y, 'pazar yeri', fade(t, tp - 0.1, 0.35), 50)]) if z > 1 else f


# ---------- 5: üç medresenin ilki: Uluğ Bey Medresesi (1417-1420) ----------
def _fp_line(key, z=0.25):
    fp = R.footprint(key)
    return [(x, y, z) for (x, y) in fp + [fp[0]]]


def s_build(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(126, 118, p), lerp(270, 210, p), lerp(150, 114, p), (-42.0, 16.0, 4.0), 56)
    sun, light = light_gold(135, 34)
    tt = cue('s_build', 'torunu', 0.67)
    tu = cue('s_build', 'uc', 2.54)
    ti = cue('s_build', 'ilkini', 3.36)
    ty = cue('s_build', 'y1417', 3.96)
    tyap = cue('s_build', 'yaptirdi', 6.58)
    g = ease((t - ty + 0.4) / max(tyap - ty + 0.9, 0.5))
    objs = world(cam, which=('ub',), grow={'ub': g}, market=True, far=600.0, extra=R.market(cam, n_rows=5, n_cols=9))
    f = render(cam, reg_bd('gold', math.radians(300)), light, FOG_GOLD, objs, sun, 0.28)
    a3 = fade(t, tu - 0.15, 0.4) * (1 - fade(t, tyap - 0.6, 0.6))
    for k, key in enumerate(R.ORDER):
        a = a3 * (1.0 if key == 'ub' or t < ti else 0.35)
        f = line_glow(f, cam, _fp_line(key), 0.85 * a, width=12, col=(255, 160, 40) if key == 'ub' and t >= ti else (255, 214, 140))
    tags = []
    for k, key in enumerate(R.ORDER):
        cx, cy = R.center(key)
        x, y, z = scr(cam, (cx, cy, 2.0))
        if z > 1:
            a = fade(t, tu + 0.12 * k - 0.1, 0.3) * (1 - fade(t, ty, 0.4))
            tags.append((x, y, str(k + 1), a, 56))
    x, y, z = scr(cam, R.MADRASAS['ub']['lf'].p(0.0, 40.0, 30.0))
    if z > 1:
        tags.append((x, y - 40, "Timur'un torunu", fade(t, tt - 0.1, 0.35) * (1 - fade(t, tu - 0.3, 0.3)), 46))
    return tag_on(f, tags)


# ---------- 6: matematik ve astronomi (kâğıt üstünde mürekkep çizim), sonra medresede ----------
_PAPER = {}


def _paper(w, h, seed=7):
    r = np.random.default_rng(seed)
    base = np.array([0.93, 0.87, 0.74])
    small = r.random((h // 24 + 2, w // 24 + 2)).astype(np.float32)
    n = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    v = 1.0 - 0.16 * np.clip(rr - 0.5, 0, 1)
    return np.clip(base[None, None] * (0.94 + 0.08 * n)[..., None] * v[..., None], 0, 1)


def _circ(cx, cy, r, a0=-90.0, a1=270.0, n=120):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def _draw_part(d, pts, g, col, width):
    if g <= 0.001:
        return
    q = _part(pts, g)
    if len(q) >= 2:
        d.line(q, fill=col, width=width, joint='curve')


def _geometry(d, cx, cy, r, g, a):
    """Pergelle daire, iç içe iki kare (sekiz köşeli yıldız), yarıçap ve dik (sinüs) çizgisi."""
    al = int(255 * a)
    ink = INK8 + (al,)
    red = RED8 + (al,)
    g1, g2, g3, g4 = (_cl(g * 4 - k) for k in range(4))
    _draw_part(d, _circ(cx, cy, r), g1, ink, 5 * Z)
    if g1 > 0:
        d.ellipse([cx - 7 * Z, cy - 7 * Z, cx + 7 * Z, cy + 7 * Z], fill=ink)
    for k, off in enumerate((0.0, 45.0)):
        sq = [(cx + r * math.cos(math.radians(off + 90 * j - 90)), cy + r * math.sin(math.radians(off + 90 * j - 90))) for j in range(5)]
        _draw_part(d, sq, _cl(g2 * 2 - k), ink, 4 * Z)
    ang = math.radians(-35.0)
    px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
    _draw_part(d, [(cx - r, cy), (cx + r, cy)], g3, INK8 + (int(150 * a),), 3 * Z)
    _draw_part(d, [(cx, cy), (px, py)], g3, ink, 4 * Z)
    _draw_part(d, [(px, py), (px, cy)], g4, red, 5 * Z)
    if g4 > 0.98:
        s = 16 * Z
        d.line([(px - s, cy), (px - s, cy - s), (px, cy - s)], fill=red, width=3 * Z)


def _astrolabe(d, cx, cy, r, g, a, rot):
    """Usturlap levhası: halka ve taksimat, ufuk daireleri, ekliptik, yıldız göstergeleri, alidat (yazısız)."""
    al = int(255 * a)
    ink = INK8 + (al,)
    gold = (176, 120, 40, al)
    g1, g2, g3, g4 = (_cl(g * 4 - k) for k in range(4))
    _draw_part(d, _circ(cx, cy, r), g1, ink, 6 * Z)
    _draw_part(d, _circ(cx, cy, r * 0.88), g1, ink, 3 * Z)
    nt = int(72 * g1)
    for k in range(nt):
        th = math.radians(k * 5 - 90)
        L = r * (0.12 if k % 3 == 0 else 0.06)
        d.line([(cx + (r * 0.88) * math.cos(th), cy + (r * 0.88) * math.sin(th)), (cx + (r * 0.88 - L) * math.cos(th),
                                                                                     cy + (r * 0.88 - L) * math.sin(th))],
               fill=ink, width=2 * Z)
    for k, (dy, rr) in enumerate(((0.30, 0.52), (0.22, 0.40), (0.15, 0.28))):
        _draw_part(d, _circ(cx, cy + dy * r, rr * r, -200, 20), _cl(g2 * 3 - k), INK8 + (int(170 * a),), 3 * Z)
    _draw_part(d, [(cx, cy - r * 0.88), (cx, cy + r * 0.88)], g2, INK8 + (int(140 * a),), 2 * Z)
    _draw_part(d, [(cx - r * 0.88, cy), (cx + r * 0.88, cy)], g2, INK8 + (int(140 * a),), 2 * Z)
    _draw_part(d, _circ(cx, cy - 0.20 * r, 0.62 * r), g3, gold, 6 * Z)
    if g4 > 0:
        for k in range(7):
            th = rot + 2 * math.pi * k / 7 + 0.3 * (k % 2)
            rr = r * (0.48 + 0.18 * (k % 3) / 2)
            bx, by = cx + rr * math.cos(th), cy + rr * math.sin(th)
            tx, ty = cx + (rr + r * 0.12 * g4) * math.cos(th + 0.12), cy + (rr + r * 0.12 * g4) * math.sin(th + 0.12)
            d.line([(bx, by), (tx, ty)], fill=gold, width=5 * Z)
            d.ellipse([tx - 5 * Z, ty - 5 * Z, tx + 5 * Z, ty + 5 * Z], fill=gold)
        ar = rot * 0.6 + 0.4
        L = r * 0.95 * g4
        d.line([(cx - L * math.cos(ar), cy - L * math.sin(ar)), (cx + L * math.cos(ar), cy + L * math.sin(ar))], fill=ink, width=9 * Z)
        d.ellipse([cx - 12 * Z, cy - 12 * Z, cx + 12 * Z, cy + 12 * Z], fill=gold, outline=ink, width=3 * Z)


def _science_paper(t, dur):
    if 'bg' not in _PAPER:
        _PAPER['bg'] = Image.fromarray((_paper(W * SS, H * SS) * 255).astype(np.uint8)).convert('RGBA')
    im = _PAPER['bg'].copy()
    d = ImageDraw.Draw(im, 'RGBA')
    tmt = cue('s_science', 'matematikci', 1.98)
    tas = cue('s_science', 'astronom', 2.87)
    ga = _cl((t - 0.15) / max(tmt + 0.4, 0.6))
    _geometry(d, 0.5 * W * Z, 0.36 * H * Z, 0.28 * W * Z, ga, 1.0)
    gb = _cl((t - tas + 0.35) / 1.3)
    if gb > 0:
        _astrolabe(d, 0.5 * W * Z, 0.70 * H * Z, 0.30 * W * Z, gb, 1.0, 0.25 * t)
    return np.clip(S1.post().apply(im.convert('RGB'), wobble=False), 0, 1).astype(np.float32)


def _star8_world(c, r, z):
    lines = []
    for off in (0.0, 45.0):
        lines.append([(c[0] + r * math.cos(math.radians(off + 90 * j)), c[1] + r * math.sin(math.radians(off + 90 * j)), z) for j in range(5)])
    return lines


def _science_court(t, t0):
    lf = UB['lf']
    q = ease((t - t0) / 3.6)
    cam = Cam(lf.p(lerp(-3.0, -2.0, q), lerp(27.0, 30.0, q), lerp(19.0, 17.0, q)), lf.p(0.0, 49.0, 0.5), 58, W, H)
    sun, light = light_gold(112, 34)
    objs = world(cam, which=('ub',), town_on=False, extra=lesson_group(cam, 0.3))
    f = render(cam, reg_bd('gold', math.radians(270)), light, FOG_GOLD, objs, sun, 0.3)
    c = lf.xy(0.0, 44.0)
    g = _cl((t - t0 - 0.2) / 1.6)
    f = line_glow(f, cam, _part(_ring3(c, 8.0, 0.08, 64), g), 0.85, width=10)
    for k, ln in enumerate(_star8_world(c, 8.0, 0.08)):
        gk = _cl((t - t0 - 0.9 - 0.35 * k) / 1.0)
        if gk > 0:
            f = line_glow(f, cam, _part(ln, gk), 0.85, width=10)
    return f


def s_science(t, dur):
    tm = cue('s_science', 'medresesinde', 4.0)
    if t < tm - 0.3:
        return _science_paper(t, dur)
    b = _science_court(t, tm - 0.3)
    k = ease((t - tm + 0.3) / 0.5)
    if k >= 0.999:
        return b
    return np.clip(_science_paper(t, dur) * (1 - k) + b * k, 0, 1).astype(np.float32)


# ---------- 7: şehrin yakınındaki tepede rasathâne ----------
def obs_grow(cam, g):
    if g <= 0.01:
        return []
    zb = R.HILL_H
    zt = zb + R.OBS_H * g
    f = R.rev_face(cam, R.OBS_C, np.array([zb - 2.0, zt]), np.array([R.OBS_R, R.OBS_R]), R.obs_tex, R.BRICK, inkw=0.8)
    top = R.disc(R.OBS_C, zt, R.OBS_R, R.BRICK * 0.95, n=36)
    return [Obj([f, top], closed=False, sort=False, anchor=(R.OBS_C[0], R.OBS_C[1], (zb + zt) / 2), name='obs')]


def s_hill(t, dur):
    p = ease(t / max(dur, 1e-6))
    ox, oy = R.OBS_C
    cam = S3.cam_at(lerp(126, 118, p), lerp(330, 290, p), lerp(9.0, 10.0, p), (ox, oy, 30.0), 44)
    sun, light = light_day(160, 30)
    tr = cue('s_hill', 'rasathane', 1.87)
    tt = cue('s_hill', 'tepeye', 1.34)
    g = ease((t - tr + 0.25) / 1.3)
    hl = R.hill(cam)
    hl.layer = 1e6 - 1          # tepe şehirden önde: şehirden sonra çizilir
    ob = obs_grow(cam, g)
    for o in ob:
        o.layer = 1e6
    objs = world(cam, which=(), town_on=False) + [hl] + ob
    f = render(cam, reg_bd('day', math.radians(300)), light, FOG_FAR, objs, sun, 0.2)
    return glow_on(f, cam, [((ox, oy, R.HILL_H + 2.0), 30.0, 0.6 * fade(t, tt - 0.15, 0.4) * (1 - fade(t, tr + 0.4, 0.6)))])


# ---------- 8: meridyen yayı (kesit) ----------
def s_arc(t, dur):
    p = ease(t / max(dur, 1e-6))
    ox, oy = R.OBS_C
    cam = Cam((ox + lerp(150.0, 128.0, p), oy + lerp(-62.0, -50.0, p), lerp(58.0, 52.0, p)), (ox, oy + 4.0, 24.0), 48, W, H)
    sun, light = light_day(105, 38)
    ty = cue('s_arc', 'yaricap', 1.49)
    tm = cue('s_arc', 'meridyen', 3.21)
    objs = [R.ground()]
    hl = R.hill(cam, cut=True)
    hl.layer = 1
    hc = R.half_cyl(cam)
    hc.layer = 2
    sc = R.section(cam)
    sc.layer = 3
    ga = ease(t / 1.2)
    ar = R.arc_obj(cam, g=max(0.05, ga))
    ar.layer = 4
    objs += [hl, hc, sc, ar]
    f = render(cam, reg_bd('day', math.radians(270)), light, FOG_DAY, objs, sun, 0.0)
    pts, cc = R.arc_pts()
    a = fade(t, ty - 0.15, 0.4)
    if a > 0.01:
        k = len(pts) // 2
        g = _cl((t - ty + 0.15) / 0.7)
        tip = tuple(np.array(cc) + (np.array(pts[k]) - np.array(cc)) * g)
        f = line_glow(f, cam, [cc, tip], 0.9 * a, width=10, col=(230, 70, 50))
        f = glow_on(f, cam, [(cc, 1.2, a)], col=(1.0, 0.5, 0.35))
    b = fade(t, tm - 0.2, 0.5)
    if b > 0.01:
        f = line_glow(f, cam, _part([(x + 1.3, y, z + 0.2) for (x, y, z) in pts], _cl((t - tm + 0.2) / 1.0)), 0.95 * b, width=16)
    return f


# ---------- 9: Şîrdâr Medresesi karşısına yükselir ----------
def _portal_frame(key, z0=0.0):
    pm = R.portal_main(key)
    m = R.MADRASAS[key]
    Wp, Hp, Dp = m['Wp'], m['Hp'], m['Dp'] + 0.15
    return [pm.P(-Wp / 2, Dp, z0), pm.P(-Wp / 2, Dp, Hp), pm.P(Wp / 2, Dp, Hp), pm.P(Wp / 2, Dp, z0)]


def _sd_view(t, dur, g, mirror=False):
    """Karşı medresenin damı üstünden bakış: mirror=False Şîrdâr'a (batıdan), True Uluğ Bey'e (doğudan)."""
    p = ease(t / max(dur, 1e-6))
    sg = -1.0 if mirror else 1.0
    pos = (-sg * lerp(24.0, 15.0, p), lerp(-38.0, -30.0, p), lerp(26.0, 22.0, p))
    tgt = (sg * 37.0, 2.0, lerp(15.0, 16.0, p))
    cam = Cam(pos, tgt, 54, W, H)
    sun, light = light_gold(110, 30) if mirror else light_gold(250, 30)
    objs = world(cam, which=('ub', 'sd'), grow={'sd': g}, far=600.0)
    yaw = math.radians(270) if mirror else math.radians(90)
    return cam, render(cam, reg_bd('gold', yaw), light, FOG_GOLD, objs, sun, 0.28)


def s_sirdar(t, dur):
    ts = cue('s_sirdar', 'sirdar', 1.83)
    to = cue('s_sirdar', 'ornek', 4.74)
    g = ease((t - 0.1) / max(ts + 1.9, 1.0))
    tc = to - 0.35
    if t < tc:
        cam, f = _sd_view(t, dur, g)
        return line_glow(f, cam, _portal_frame('sd'), 0.9 * fade(t, tc - 0.6, 0.4), width=12)
    cam, b = _sd_view(t, dur, 1.0, mirror=True)
    b = line_glow(b, cam, _portal_frame('ub'), 0.9 * fade(t, to - 0.1, 0.4), width=12)
    k = ease((t - tc) / 0.45)
    if k >= 0.999:
        return b
    cam2, a = _sd_view(t, dur, g)
    a = line_glow(a, cam2, _portal_frame('sd'), 0.9, width=12)
    return np.clip(a * (1 - k) + b * k, 0, 1).astype(np.float32)


# ---------- 10: Şîrdâr taçkapısı: kaplan ve güneş (orta uzaklık) ----------
def s_tiger(t, dur):
    p = ease(t / max(dur, 1e-6))
    pm = R.portal_main('sd')
    m = SD
    zc = m['zs'] + m['hr'] * 0.55
    pos = pm.P(lerp(-6.0, -2.0, p), lerp(66.0, 56.0, p), lerp(8.0, 10.0, p))
    tgt = pm.P(lerp(-1.5, 0.0, p), 0.0, zc + 1.0)
    cam = Cam(pos, tgt, 40, W, H)
    sun, light = light_gold(250, 26)
    objs = world(cam, which=('ub', 'sd', 'tk'), far=420.0)
    f = render(cam, reg_bd('gold', math.radians(90)), light, FOG_GOLD, objs, sun, 0.25)
    tk_ = cue('s_tiger', 'kaplan', 1.6)
    tg = cue('s_tiger', 'gunes', 2.09)
    ty = cue('s_tiger', 'yerine', 6.57)
    hw = m['hw']
    Dp = m['Dp'] + 0.1
    tz = m['zs'] + m['hr'] * 0.55
    tags = []
    for sg in (-1, 1):
        # pishtaq_fn: x soldan; kaplan merkezleri (çerçeve yerel x) ±(hw + 1.85) civarı
        P_t = pm.P(sg * (hw + 2.0), Dp, tz - 0.2)
        P_s = pm.P(sg * (hw + 2.1), Dp, tz + 1.75)
        f = glow_on(f, cam, [(P_s, 1.2, 0.45 * fade(t, tg - 0.15, 0.4))])
        if sg < 0:
            x, y, z = scr(cam, P_t)
            if z > 1:
                tags.append((x, y + 120, 'kaplan', fade(t, tk_ - 0.1, 0.35), 46))
            x, y, z = scr(cam, P_s)
            if z > 1:
                tags.append((x, y - 90, 'güneş', fade(t, tg - 0.1, 0.35), 46))
    f = glow_on(f, cam, [(pm.P(-(hw + 2.0), Dp, tz - 0.2), 2.2, 0.5 * fade(t, ty - 0.15, 0.4)),
                         (pm.P(hw + 2.0, Dp, tz - 0.2), 2.2, 0.5 * fade(t, ty - 0.15, 0.4))])
    return tag_on(f, tags)


# ---------- 11: Tillâkârî meydanın bir yanını kapatır ----------
def s_tilla(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(188, 182, p), lerp(176, 160, p), lerp(70, 62, p), (0.0, 22.0, 9.0), 50)
    sun, light = light_day(175, 40)
    tt = cue('s_tilla', 'tillakari', 0.89)
    tc = cue('s_tilla', 'kapatti', 3.62)
    g = ease((t - tt + 0.5) / 2.6)
    objs = world(cam, grow={'tk': g}, far=620.0)
    f = render(cam, reg_bd('day', 0.0), light, FOG_DAY, objs, sun, 0.24)
    lf = TK['lf']
    a = fade(t, tc - 0.15, 0.45)
    f = line_glow(f, cam, [lf.p(-38.0, -1.0, 0.3), lf.p(38.0, -1.0, 0.3)], 0.95 * a, width=16)
    return f


# ---------- 12: plan: dört eyvan, avlu ----------
def _court_line(key, z=17.0):
    m = R.MADRASAS[key]
    lf = m['lf']
    Cs, C0, C1 = m['court']
    return [lf.p(-Cs, C0, z), lf.p(Cs, C0, z), lf.p(Cs, C1, z), lf.p(-Cs, C1, z), lf.p(-Cs, C0, z)]


def s_plan(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(182, 185, p), lerp(196, 186, p), lerp(258, 246, p), (0.0, 12.0, 0.0), 62)
    sun, light = light_day(150, 50)
    td = cue('s_plan', 'dort', 0.71)
    ta = cue('s_plan', 'avlulu', 1.68)
    objs = world(cam, far=700.0)
    f = render(cam, reg_bd('day', 0.0), light, FOG_DAY, objs, sun, 0.22)
    items = []
    for i, key in enumerate(R.ORDER):
        for j, (nm, pc) in enumerate(R.court_portals(key).items()):
            a = fade(t, td - 0.1 + 0.06 * (i * 4 + j), 0.3)
            items.append((pc.P(0.0, -3.5, R.MADRASAS[key]['Hw']), 7.5, 1.0 * a))
    f = glow_on(f, cam, items)
    a = fade(t, ta - 0.15, 0.4)
    for key in R.ORDER:
        f = line_glow(f, cam, _court_line(key, R.MADRASAS[key]['Hw'] + 0.3), 0.85 * a, width=10, col=(255, 214, 120))
    return f


# ---------- 13: çiniler: fîrûze ve lâcivert ----------
def _isolate(f, kind, a):
    """Yalnız bir çini rengini canlı bırakır, gerisini soldurur (kind: 'turq' ya da 'lapis')."""
    if a <= 0.01:
        return f
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    if kind == 'turq':
        m = np.clip((g - r - 0.10) / 0.12, 0, 1) * np.clip((b - r - 0.05) / 0.12, 0, 1)
    else:
        m = np.clip((b - r - 0.12) / 0.12, 0, 1) * np.clip((b - g - 0.02) / 0.10, 0, 1)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255.0
    lum = (f.mean(axis=2, keepdims=True) * np.array([1.0, 0.96, 0.90]) * 0.62 + 0.04).astype(np.float32)
    out = f * m + lum * (1 - m)
    return np.clip(f * (1 - a) + out * a, 0, 1).astype(np.float32)


def s_tiles(t, dur):
    p = ease(t / max(dur, 1e-6))
    pm = R.portal_main('ub')
    pos = pm.P(lerp(-13.0, -10.0, p), lerp(21.0, 17.0, p), lerp(7.0, 8.0, p))
    tgt = pm.P(lerp(-7.5, -6.5, p), 0.0, lerp(13.0, 15.0, p))
    cam = Cam(pos, tgt, 50, W, H)
    sun, light = light_gold(98, 28)
    objs = world(cam, which=('ub',), far=300.0)
    f = render(cam, reg_bd('gold', math.radians(270)), light, FOG_GOLD, objs, sun, 0.25)
    tf = cue('s_tiles', 'firuze', 0.97)
    tl = cue('s_tiles', 'lacivert', 1.72)
    a1 = fade(t, tf - 0.15, 0.3) * (1 - fade(t, tl - 0.2, 0.25))
    a2 = fade(t, tl - 0.1, 0.3) * (1 - fade(t, dur - 0.6, 0.45))
    f = _isolate(f, 'turq', 0.85 * a1)
    return _isolate(f, 'lapis', 0.85 * a2)


# ---------- 14-15: depo, harap; 1930'dan itibaren onarım ----------
def _dist(cam, xy):
    return math.hypot(xy[0] - cam.pos[0], xy[1] - cam.pos[1])


def _ub_cam(t, dur, a0, a1):
    p = ease(t / max(dur, 1e-6))
    return S3.cam_at(lerp(a0, a1, p), lerp(72, 64, p), lerp(17, 15, p), (-38.0, 2.0, 13.0), 54)


def s_ruin(t, dur):
    cam = _ub_cam(t, dur, 126, 132)
    sun, light = light_day(118, 40)
    tdp = cue('s_ruin', 'depo', 1.86)
    th = cue('s_ruin', 'harap', 4.21)
    dec = lerp(0.25, 0.50, fade(t, tdp, 1.0)) + 0.32 * fade(t, th - 0.3, 1.0)
    dp = fade(t, tdp - 0.2, 0.5)
    extra = []
    if dp > 0.05:
        items = R.depot(cam, 'ub')
        nshow = int(len(items) * dp)
        extra = [(_dist(cam, UB['lf'].xy(0.0, -5.0)), [(o, 0.0) for o in items[:nshow]])]
    objs = world(cam, decay={'ub': dec}, far=520.0, extra=extra)
    f = render(cam, reg_bd('day', math.radians(290)), light, FOG_DAY, objs, sun, 0.26)
    gray = 0.25 * fade(t, th - 0.3, 1.0)
    if gray > 0:
        lum = f.mean(axis=2, keepdims=True)
        f = np.clip(f * (1 - gray) + (lum * np.array([1.0, 0.96, 0.90])) * gray, 0, 1).astype(np.float32)
    return f


def s_restore(t, dur):
    cam = _ub_cam(t, dur, 132, 138)
    sun, light = light_gold(104, 30)
    to = cue('s_restore', 'onarildi', 1.87)
    g = fade(t, 0.0, 0.8)
    dec = 0.82 * (1 - ease((t - to + 0.6) / 1.4))
    gray = 0.25 * (1 - fade(t, 0.0, 0.6))
    sc = R.scaffold(cam, 'ub', g * (1 - fade(t, dur - 0.7, 0.5)))
    extra = [(_dist(cam, UB['lf'].xy(0.0, -3.5)), [(o, 2.0) for o in sc])] if sc else []
    objs = world(cam, decay={'ub': dec}, far=520.0, extra=extra)
    f = render(cam, reg_bd('gold', math.radians(290)), light, FOG_GOLD, objs, sun, 0.28)
    if gray > 0:
        lum = f.mean(axis=2, keepdims=True)
        f = np.clip(f * (1 - gray) + (lum * np.array([1.0, 0.96, 0.90])) * gray, 0, 1).astype(np.float32)
    return f


# ---------- 16: soru: akşam, üç medrese ----------
def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(180, 183, p), lerp(150, 172, p), lerp(20, 24, p), (0.0, 30.0, 34.0), 54)
    sun, light = light_dusk(255, 7)
    objs = world(cam, lit=lerp(0.6, 1.0, p), far=600.0)
    return render(cam, reg_bd('dusk', 0.0), light, FOG_DUSK, objs, sun, 0.12)


SCENES = {'s_hook': s_hook, 's_map': s_map, 's_name': s_name, 's_market': s_market, 's_build': s_build, 's_science': s_science,
          's_hill': s_hill, 's_arc': s_arc, 's_sirdar': s_sirdar, 's_tiger': s_tiger, 's_tilla': s_tilla, 's_plan': s_plan,
          's_tiles': s_tiles, 's_ruin': s_ruin, 's_restore': s_restore, 's_question': s_question}
