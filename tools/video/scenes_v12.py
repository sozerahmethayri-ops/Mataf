# 12 Kurtuba Ulu Camii Short: sahneler (hepsi kodla çizilir; insan ve yazı taklidi yok, çizimler temsilî).
# Bilgi: TDV İslâm Ansiklopedisi "Kurtuba Ulucamii", "Kurtuba", "Abdurrahman I".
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
import scenes_v07 as S7  # noqa: E402
import scenes_v08 as S8  # noqa: E402
import scenes_v09 as S9  # noqa: E402
from sb.geo import Cam, Light, Painter, nrm  # noqa: E402
from sb import kurtuba as KU  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
V12 = os.path.join(S1.WORK, 'v12')
try:
    TIM = json.load(open(os.path.join(V12, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
FOG_D, FOG_G, FOG_N = S9.FOG_D, S9.FOG_G, S9.FOG_N
SAND = (0.80, 0.75, 0.62)
INK8 = tuple(int(c * 255) for c in S1.INKM)
RED8 = (150, 46, 32)
_CACHE = {}


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def note_on(f, text, y=H * 0.885, size=30):
    im = to_im(f)
    d = ImageDraw.Draw(im, 'RGBA')
    fnt = S1.ft('lora_i', size)
    tw = fnt.getlength(text)
    d.text((W / 2 - tw / 2, y), text, font=fnt, fill=(250, 242, 224, 230), stroke_width=3, stroke_fill=(60, 40, 28, 160))
    return to_f(im)


# ---------- gökyüzü: Kurtuba'nın kuzeyinde alçak Sierra Morena tepeleri ----------
def _kur_paint(Wb, Hb, hy, stops, cloud, ridge_cols, sun, seed):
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
    far, near = ridge_cols
    r1 = PT.ridge_mask(Hb, Wb, hy + 26, 92, seed + 5, rough=0.45, peaks=1.7)
    r2 = PT.ridge_mask(Hb, Wb, hy + 34, 46, seed + 9, rough=0.5, peaks=2.5)
    PT.wash(c, r1, far, density=0.9, edge=0.4, seed=seed + 3)
    PT.wash(c, r2, near, density=0.93, edge=0.45, seed=seed + 4)
    return c


_BDS = {
    'day': ([(0, (0.42, 0.60, 0.82)), (0.4, (0.70, 0.80, 0.88)), (0.53, (0.93, 0.91, 0.84)), (0.56, (0.94, 0.91, 0.84)), (1, (0.62, 0.58, 0.46))],
            (0.22, (0.99, 0.98, 0.96), 0.45), ((0.70, 0.74, 0.70), (0.60, 0.64, 0.54)), None, 1201),
    'gold': ([(0, (0.40, 0.48, 0.70)), (0.36, (0.82, 0.70, 0.64)), (0.5, (0.99, 0.80, 0.56)), (0.56, (1.0, 0.86, 0.62)), (1, (0.52, 0.44, 0.36))],
             (0.2, (1.0, 0.86, 0.74), 0.4), ((0.76, 0.62, 0.54), (0.62, 0.52, 0.44)), (0.70, 0.54, (1.0, 0.78, 0.48)), 1203),
    'eve': ([(0, (0.34, 0.42, 0.64)), (0.38, (0.66, 0.62, 0.72)), (0.52, (0.95, 0.80, 0.70)), (0.56, (0.96, 0.83, 0.70)), (1, (0.52, 0.44, 0.36))],
            (0.22, (1.0, 0.84, 0.78), 0.4), ((0.66, 0.58, 0.62), (0.54, 0.48, 0.50)), None, 1205),
    'night': ([(0, (0.04, 0.06, 0.15)), (0.4, (0.09, 0.12, 0.25)), (0.53, (0.20, 0.22, 0.35)), (0.56, (0.24, 0.24, 0.35)), (1, (0.08, 0.08, 0.11))],
              None, ((0.14, 0.16, 0.22), (0.10, 0.11, 0.16)), None, 1207),
}
_KBD = {}


def kur_bd(kind):
    if kind not in _KBD:
        stops, cloud, ridge, sun, seed = _BDS[kind]
        Wb, Hb = int(W * 2.4), int(H * 1.5)
        hy = int(Hb * 0.56)
        c = S1.cached_arr('bd_kur_' + kind, lambda: _kur_paint(Wb, Hb, hy, stops, cloud, ridge, sun, seed))
        _KBD[kind] = PT.Backdrop(c, hy, 0.0)
    return _KBD[kind]


def light_morning():
    sun = nrm((0.70, 0.45, 0.55))
    return sun, Light(sun=sun, sun_col=(1.12, 0.98, 0.84), sky=(0.46, 0.50, 0.60), gnd=(0.40, 0.38, 0.32))


def line_glow(f, cam, pts3, a, width=16, col=(255, 160, 40)):
    """Dünya noktalarından geçen çizgi boyunca yumuşak altın parıltı (2B katman)."""
    if a <= 0.01:
        return f
    P = np.asarray(pts3, float)
    xy, z = cam.proj(P)
    xy = [tuple(q) for q, zz in zip(xy, z) if zz > 0.5]
    if len(xy) < 2:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line(xy, fill=col + (int(255 * a),), width=width, joint='curve')
    lay = lay.filter(ImageFilter.GaussianBlur(width * 0.45))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(lay)
    d.line(xy, fill=(255, 196, 70, int(255 * a)), width=max(3, width // 3), joint='curve')
    d.line(xy, fill=(255, 246, 214, int(255 * a)), width=max(2, width // 7), joint='curve')
    im.alpha_composite(lay)
    return to_f(im)


def world(cam, stage=987, grow=1.0, roof=1.0, cath=0.0, lit=0.0, hl=None, t=0.0, near=30.0, trees=False, minaret=None):
    objs = KU.mosque(cam, stage=stage, grow=grow, roof=roof, cath=cath, lit=lit, hl=hl, trees=trees, minaret=minaret)
    objs += KU.surroundings(cam, near=near)
    objs += KU.bridge(cam, lit)
    objs.append(KU.river(t))
    return objs


def render(cam, bg, light, fog, objs, sun=None, shadow=0.0):
    return S9.render(cam, bg, light, fog, objs, sun, shadow, sand=SAND)


# ---------- plan çizimi (2B, parşömen; kıble yukarıda, doğu solda) ----------
def _parch_big(seed):
    key = f'parch{seed}'
    if key not in _CACHE:
        _CACHE[key] = to_im(S8._parch(seed)).resize((W * Z, H * Z), Image.BICUBIC).convert('RGBA')
    return _CACHE[key]


def plan_xf(s, xr, yr, cy=H * 0.46):
    return lambda x, y: ((W / 2 - (x - xr) * s) * Z, (cy + (y - yr) * s) * Z)


def _perim(pts, frac):
    """Kapalı olmayan çizginin `frac` kadarı; (çizilen noktalar, uç)."""
    L = [math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(len(pts) - 1)]
    tot = sum(L)
    want = tot * max(0.0, min(1.0, frac))
    out = [pts[0]]
    acc = 0.0
    for k, l in enumerate(L):
        if acc + l <= want:
            out.append(pts[k + 1]); acc += l
            continue
        u = (want - acc) / max(l, 1e-9)
        out.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * u, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * u))
        break
    return out, out[-1]


def _dots(d, X, xs, y0, y1, a, r=3.2, col=INK8, start=0.0, n_lines=None):
    """Sütun noktaları: her kemer dizisi (x) boyunca BAY aralıkla; a: görünürlük (sıra sıra açılır)."""
    if a <= 0:
        return None
    k0, k1 = int(math.ceil(y0 / KU.BAY + 1e-6)), int(math.floor(y1 / KU.BAY - 1e-6))
    nl = len(xs)
    last = None
    for i, x in enumerate(xs):
        ai = max(0.0, min(1.0, a * nl - i))
        if ai <= 0:
            break
        nk = k1 - k0 + 1
        m = int(round(nk * ai))
        for k in range(k0, k0 + m):
            px, py = X(x, k * KU.BAY)
            d.ellipse([px - r * Z, py - r * Z, px + r * Z, py + r * Z], fill=col + (235,))
            last = (px, py)
    return last


def _poly(d, X, pts, fill=None, outline=None, w=0):
    P = [X(*p) for p in pts]
    d.polygon(P, fill=fill)
    if outline is not None:
        d.line(P + [P[0]], fill=outline, width=w, joint='curve')


def _mihrab(d, X, y, a, x=0.0, arrow=True):
    if a <= 0:
        return
    al = int(255 * a)
    pts = [(x + 4.2 * math.cos(math.pi / 8 + k * math.pi / 4), y - 3.6 + 4.2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    _poly(d, X, pts, fill=(196, 150, 96, int(200 * a)), outline=INK8 + (al,), w=3 * Z)
    if arrow:
        ax_, ay_ = X(x, y - 10.0)
        d.line([(ax_, ay_ + 30 * Z), (ax_, ay_ - 34 * Z)], fill=RED8 + (al,), width=5 * Z)
        d.polygon([(ax_, ay_ - 50 * Z), (ax_ - 14 * Z, ay_ - 26 * Z), (ax_ + 14 * Z, ay_ - 26 * Z)], fill=RED8 + (al,))
        fnt = S1.ft('lora_b', 32 * Z)
        d.text((ax_ + 22 * Z, ay_ - 40 * Z), 'kıble', font=fnt, fill=RED8 + (al,))


def _label(d, xy, text, a, size=40, col=RED8, italic=False):
    if a <= 0:
        return
    fnt = S1.ft('lora_i' if italic else 'lora_b', size * Z)
    tw = fnt.getlength(text)
    d.text((xy[0] - tw / 2, xy[1] - size * 0.62 * Z), text, font=fnt, fill=col + (int(255 * a),),
           stroke_width=5 * Z, stroke_fill=(246, 236, 212, int(220 * a)))


def _dim(d, p0, p1, text, a, side=(1, 0)):
    if a <= 0:
        return
    al = int(255 * a)
    d.line([p0, p1], fill=RED8 + (al,), width=4 * Z)
    for (p, q) in ((p0, p1), (p1, p0)):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        d.polygon([p, (p[0] + ux * 22 * Z - uy * 10 * Z, p[1] + uy * 22 * Z + ux * 10 * Z),
                   (p[0] + ux * 22 * Z + uy * 10 * Z, p[1] + uy * 22 * Z - ux * 10 * Z)], fill=RED8 + (al,))
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    _label(d, (mx + side[0] * 70 * Z, my + side[1] * 40 * Z), text, a, 40)


WASH = {786: (214, 182, 132), 848: (222, 160, 118), 961: (206, 146, 142), 987: (176, 168, 120)}


def _region(d, X, x0, x1, y0, y1, stage, a):
    if a > 0:
        _poly(d, X, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=WASH[stage] + (int(120 * a),))


def _court(d, X, x0, x1, y0, y1, a, trees=0.0):
    if a <= 0:
        return
    _poly(d, X, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=(236, 222, 184, int(170 * a)))
    D = 6.0
    pts = [(x1 - D, y0), (x1 - D, y1 - D), (x0 + D, y1 - D), (x0 + D, y0)]
    d.line([X(*p) for p in pts], fill=INK8 + (int(170 * a),), width=2 * Z)


def _walls(d, X, x0, x1, yq, yc, frac=1.0, a=1.0, w=7):
    per = [(x0, yq), (x1, yq), (x1, yc), (x0, yc), (x0, yq)]
    pts, tip = _perim([X(*p) for p in per], frac)
    if len(pts) > 1:
        d.line(pts, fill=INK8 + (int(255 * a),), width=w * Z, joint='curve')
    return tip


def reed_pen(im, tip, ang=-38.0, lift=0.0):
    """Kamış kalem (elsiz): ucu `tip` noktasında; lift: kalkma (0..1)."""
    if tip is None:
        return
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    tx, ty = tip[0] + 24 * Z * lift, tip[1] - 60 * Z * lift
    L, w = 430 * Z, 13 * Z

    def pt(s, o):
        return (tx - ux * s + nx * o, ty - uy * s + ny * o)
    sh = 16 * Z * (1 + lift)
    body = [pt(46 * Z, -w * 0.55), pt(L, -w), pt(L, w), pt(46 * Z, w * 0.55)]
    d.polygon([(x + sh, y + sh * 1.2) for (x, y) in body + [pt(0, 0)]], fill=(40, 28, 20, 60))
    d.polygon(body, fill=(184, 140, 84, 255), outline=(92, 62, 36, 255))
    for s in (150, 260, 360):
        d.line([pt(s * Z, -w), pt(s * Z, w)], fill=(120, 84, 48, 255), width=3 * Z)
    d.line([pt(60 * Z, -w * 0.2), pt(L - 10 * Z, -w * 0.45)], fill=(220, 186, 130, 160), width=3 * Z)
    d.polygon([pt(0, 0), pt(46 * Z, -w * 0.55), pt(46 * Z, w * 0.55)], fill=(52, 36, 26, 255))
    im.alpha_composite(lay)


# ---------- 1: kanca: planı bir emîr kendi çizdi (kalem, elsiz) ----------
def plan_786(d, X, t_out, t_dots, t_mih, court=True):
    x0, x1, yq, yc = KU.extent(786)
    tip = _walls(d, X, x0, x1, yq, yc, t_out)
    if t_out >= 1.0:
        p0, p1 = X(x0, KU.Y_HALL_N), X(x1, KU.Y_HALL_N)
        d.line([p0, p1], fill=INK8 + (230,), width=5 * Z)
    if court:
        _court(d, X, x0 + 0.8, x1 - 0.8, KU.Y_HALL_N + 0.6, yc - 0.8, min(1.0, t_out * 1.2 - 0.2))
    if t_dots > 0:
        _region(d, X, x0 + 0.8, x1 - 0.8, yq + 0.8, KU.Y_HALL_N - 0.6, 786, t_dots)
        tip2 = _dots(d, X, KU.EDGES0[1:-1], yq, KU.Y_HALL_N, t_dots)
        tip = tip2 if tip2 is not None and t_dots < 1 else tip
    _mihrab(d, X, yq, t_mih)
    return tip


def scene_hook(t, dur):
    im = _parch_big(786).copy()
    d = ImageDraw.Draw(im, 'RGBA')
    s = lerp(8.4, 9.0, ease(t / max(dur, 1e-6)))
    X = plan_xf(s, 0.0, 36.0, cy=H * 0.47)
    t_out = ease((t - 0.05) / 1.6)
    t_dots = max(0.0, min(1.0, (t - 1.65) / 1.3))
    tip = plan_786(d, X, t_out, t_dots, fade(t, 2.85, 0.45))
    lift = ease((t - 3.05) / 0.6)
    reed_pen(im, tip, lift=lift)
    return S1.post().apply(im.convert('RGB'), wobble=False)


# ---------- 2: harita: Dımaşk → Fırat → Kuzey Afrika → Endülüs (755) → Kurtuba ----------
MK = 100.0
LON0, LAT1, LON1, LAT0 = -14.0, 54.0, 50.0, 16.0
COSL = math.cos(math.radians(36))
MW, MH = int((LON1 - LON0) * COSL * MK), int((LAT1 - LAT0) * MK)
CITY = {'dimask': (36.30, 33.51), 'firat': (39.0, 35.95), 'kayrevan': (10.10, 35.68), 'munekkeb': (-3.69, 36.73), 'kurtuba': (-4.78, 37.88)}
ROUTE = [(36.30, 33.51), (37.4, 34.6), (38.3, 35.5), (39.0, 35.95),          # Dımaşk → Fırat
         (38.0, 35.0), (36.6, 33.6), (35.2, 32.2), (34.3, 31.2), (32.6, 30.6), (31.25, 30.05),   # Filistin, Mısır
         (29.6, 30.9), (25.0, 31.6), (20.9, 32.3), (15.6, 31.8), (13.2, 32.6), (10.9, 34.6), (10.10, 35.68),   # Kuzey Afrika
         (7.0, 35.9), (3.8, 35.8), (1.32, 35.37), (-0.6, 35.6),               # Tâhert, kıyı
         (-1.9, 36.0), (-3.0, 36.45), (-3.69, 36.73),                        # deniz
         (-4.1, 37.2), (-4.78, 37.88)]
I_FIRAT, I_KAYR, I_COAST, I_MUN = 3, 16, 20, 23


def mxy(lon, lat):
    return ((lon - LON0) * COSL * MK, (LAT1 - lat) * MK)


def _map_canvas():
    data = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'coast_v12.json')))
    w, h = MW, MH
    land = Image.new('L', (w, h), 0)
    dl = ImageDraw.Draw(land)
    rings = []
    for r in data['rings']:
        pts = [mxy(lo, la) for lo, la in r]
        rings.append(pts)
        dl.polygon(pts, fill=255)
    lm = np.asarray(land.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
    c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 62)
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
    blue = (70, 110, 140)
    rivers = [[(31.25, 30.6), (31.05, 30.06), (30.95, 29.0), (30.78, 28.0), (31.2, 27.1), (31.9, 26.4), (32.65, 25.7), (32.9, 24.6), (32.9, 23.6)],
              [(31.25, 30.6), (30.4, 31.5)], [(31.25, 30.6), (31.8, 31.5)],
              [(38.0, 37.4), (38.3, 36.8), (38.6, 36.2), (39.0, 35.95), (40.1, 35.3), (40.9, 34.5), (41.9, 34.4), (43.3, 33.4), (44.4, 32.9), (46.2, 31.3)],
              [(-6.35, 36.8), (-6.0, 37.25), (-5.6, 37.55), (-4.78, 37.88), (-3.9, 38.0), (-3.0, 37.95), (-2.6, 37.9)]]
    for rv in rivers:
        d.line([mxy(*p) for p in rv], fill=blue + (210,), width=4, joint='curve')
    r = np.random.default_rng(12)
    for (lo0, la0, lo1, la1, n) in ((-7.5, 31.2, 9.0, 35.6, 22), (35.8, 33.6, 36.6, 34.6, 4), (32.5, 37.1, 38.5, 37.6, 10), (-5.5, 38.4, -2.0, 38.5, 6)):
        for k in range(n):
            tt = k / max(1, n - 1)
            x, y = mxy(lo0 + (lo1 - lo0) * tt + r.normal(0, 0.18), la0 + (la1 - la0) * tt + r.normal(0, 0.18))
            sz = r.uniform(16, 24)
            d.line([(x - sz, y + sz * 0.6), (x, y - sz * 0.5), (x + sz, y + sz * 0.6)], fill=INK8 + (150,), width=3, joint='curve')
            d.line([(x + 2, y - sz * 0.45), (x + sz * 0.55, y + sz * 0.45)], fill=INK8 + (70,), width=2)
    for txt, (lo, la), sz, col in (('Akdeniz', (17.0, 35.4), 66, (40, 80, 100)), ('MISIR', (28.4, 27.4), 58, (110, 70, 40))):
        f = S1.ft('lora_i' if col[0] < 60 else 'lora_sb', sz)
        x, y = mxy(lo, la)
        sp = ' '.join(txt) if txt.isupper() else txt
        tw = f.getlength(sp)
        d.text((x - tw / 2, y - sz / 2), sp, font=f, fill=col + (190,))
    return im


def map_canvas():
    if 'map' not in _CACHE:
        _CACHE['map'] = S1.cached_img('map_v12', _map_canvas)
    return _CACHE['map']


def _route_len():
    P = np.array([mxy(*p) for p in ROUTE])
    seg = np.hypot(*(P[1:] - P[:-1]).T)
    return P, np.r_[0, np.cumsum(seg)]


def _route_at(dist):
    P, cum = _route_len()
    dist = max(0.0, min(cum[-1], dist))
    k = int(np.searchsorted(cum, dist, side='right') - 1)
    k = min(k, len(P) - 2)
    u = (dist - cum[k]) / max(cum[k + 1] - cum[k], 1e-9)
    return P[k] + (P[k + 1] - P[k]) * u, k


def scene_map(t, dur):
    im = map_canvas()
    P, cum = _route_len()
    tf, tk, t755, te, tkur = (cue('s_map', 'firat', 4.7), cue('s_map', 'kuzey', 6.4), cue('s_map', 'y755', 7.7),
                              cue('s_map', 'endulus', 8.7), cue('s_map', 'kurtuba', 10.4))
    keys = [(0.0, 0.0), (tf - 0.4, 0.0), (tf + 0.7, cum[I_FIRAT]), (tk - 0.3, cum[I_FIRAT]), (t755 + 0.1, cum[I_COAST]),
            (te + 0.3, cum[I_MUN]), (tkur - 0.3, cum[I_MUN]), (tkur + 0.5, cum[-1])]
    dist = keys[-1][1]
    for k in range(len(keys) - 1):
        if t <= keys[k + 1][0]:
            t0, d0 = keys[k]; t1, d1 = keys[k + 1]
            dist = lerp(d0, d1, ease((t - t0) / max(1e-6, t1 - t0)))
            break
    pos, seg = _route_at(dist)
    # kamera: noktayı izler; uzun Kuzey Afrika yolunda uzaklaşır, Kurtuba'da yakınlaşır (görünen boylam genişliği, derece)
    zk = [(0.0, 11.5), (tf - 0.4, 12.5), (tf + 0.7, 13.5), (tk - 0.3, 14.0), (tk + 0.6, 23.0), (t755 + 0.1, 20.0), (te + 0.3, 14.0),
          (tkur + 0.5, 9.5), (dur, 8.6)]
    deg = zk[-1][1]
    for k in range(len(zk) - 1):
        if t <= zk[k + 1][0]:
            deg = lerp(zk[k][1], zk[k + 1][1], ease((t - zk[k][0]) / max(1e-6, zk[k + 1][0] - zk[k][0])))
            break
    scale = W / (deg * COSL * MK)
    lag = [_route_at(max(0.0, dist - 260))[0], pos]
    cx, cy = (lag[0][0] * 0.35 + lag[1][0] * 0.65, lag[0][1] * 0.35 + lag[1][1] * 0.65 - 40)
    sx, sy = W / 2, H * 0.47
    vw, vh = W / scale, H / scale
    x0, y0 = cx - sx / scale, cy - sy / scale
    x0 = min(max(x0, 0.0), MW - vw) if vw < MW else (MW - vw) / 2
    y0 = min(max(y0, 0.0), MH - vh) if vh < MH else (MH - vh) / 2
    cx, cy = x0 + sx / scale, y0 + sy / scale
    big = im.transform((W * SS, H * SS), Image.AFFINE, (1 / (scale * SS), 0, x0, 0, 1 / (scale * SS), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190)).convert('RGBA')
    d = ImageDraw.Draw(big, 'RGBA')

    def S(p):
        return ((p[0] - cx) * scale * SS + sx * SS, (p[1] - cy) * scale * SS + sy * SS)
    # güzergâh (kesik çizgi)
    pts = [S(p) for p in P[:seg + 1]] + [S(pos)]
    acc, on = 0.0, True
    for k in range(len(pts) - 1):
        a, b = pts[k], pts[k + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(L / (14 * Z)))
        for j in range(n):
            if (int((acc + j * L / n) / (18 * Z)) % 2) == 0:
                p0 = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n)
                p1 = (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)
                d.line([p0, p1], fill=RED8 + (235,), width=5 * Z)
        acc += L
    # şehir noktaları ve adlar
    labels = [('dimask', 'Dımaşk', 0.2), ('firat', 'Fırat', tf), ('kurtuba', 'Kurtuba', tkur)]
    for key, txt, ta in labels:
        a = fade(t, ta, 0.35)
        if a <= 0:
            continue
        x, y = S(mxy(*CITY[key]))
        rr = 9 * Z if key != 'kurtuba' else 12 * Z
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(250, 240, 220, int(255 * a)), outline=INK8 + (int(255 * a),), width=3 * Z)
        if key == 'kurtuba':
            d.ellipse([x - rr * 0.45, y - rr * 0.45, x + rr * 0.45, y + rr * 0.45], fill=RED8 + (int(255 * a),))
        _label(d, (x, y - 46 * Z), txt, a, 46, col=INK8)
    for txt, (lo, la), ta in (('Kuzey Afrika', (12.0, 30.6), tk), ('Endülüs', (-4.4, 39.4), te)):
        a = fade(t, ta, 0.4)
        x, y = S(mxy(lo, la))
        _label(d, (x, y), txt, a, 56, col=(110, 70, 40))
    # gezen nokta; denizde küçük yelkenli
    x, y = S(pos)
    if I_COAST <= seg < I_MUN and dist < cum[I_MUN] - 5:
        b = 26 * Z
        d.polygon([(x - b, y + 4 * Z), (x + b, y + 4 * Z), (x + b * 0.6, y + 16 * Z), (x - b * 0.6, y + 16 * Z)], fill=(120, 80, 50, 255))
        d.polygon([(x - 2 * Z, y - 34 * Z), (x - 2 * Z, y), (x - 26 * Z, y)], fill=(244, 236, 214, 255), outline=INK8 + (255,))
        d.polygon([(x + 2 * Z, y - 30 * Z), (x + 2 * Z, y), (x + 20 * Z, y)], fill=(236, 226, 200, 255), outline=INK8 + (255,))
    elif t > tf - 0.4:
        d.ellipse([x - 11 * Z, y - 11 * Z, x + 11 * Z, y + 11 * Z], fill=RED8 + (255,), outline=(250, 240, 220, 255), width=3 * Z)
    return S1.post().apply(big.convert('RGB'), wobble=False)


# ---------- 3: 786: ilk cami yükselir; I. Hişâm tamamlatır; avlu, kıble duvarı, on bir nef ----------
def scene_first(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(32, 44, p), lerp(212, 190, p), lerp(70, 62, p), (0, 24, 4.0), 46)
    sun, light = light_morning()
    to, tr, tq, tn = (cue('s_first', 'oglu', 2.5), cue('s_first', 'revakli', 4.7), cue('s_first', 'doksan', 6.1),
                      cue('s_first', 'onbir', 8.5))
    grow = 0.05 + 0.95 * ease((t - 0.1) / 2.2)
    roof = fade(t, to - 0.1, 0.9)
    hl = None
    if t > tn - 0.2:
        hl = {k: max(0.0, min(1.0, (t - (tn - 0.2) - 0.09 * k) / 0.2)) for k in range(11)}
    f = render(cam, kur_bd('day').view(cam, SS), light, FOG_D, world(cam, stage=786, grow=grow, roof=roof, hl=hl, t=t, minaret=False, near=135.0), sun, 0.25)
    items = []
    ar = fade(t, tr, 0.3) * (1 - fade(t, tq + 0.2, 0.3))
    if ar > 0:
        xy, z = cam.proj(np.array([(0.0, 56.0, 3.0)]))
        items.append((xy[0][0], xy[0][1], 'revaklı avlu', ar, 40))
    aq = fade(t, tq, 0.3) * (1 - fade(t, tn - 0.1, 0.3))
    if aq > 0:
        f = line_glow(f, cam, KU.glow_lines(786, 'qibla'), aq, width=18)
        xy, z = cam.proj(np.array([(0.0, -2.0, 16.0)]))
        items.append((xy[0][0], xy[0][1] - 40, 'kıble duvarı', aq, 40))
    return tag_on(f, items)


# ---------- 4: iç mekân: sütunların üstünde iki kat kemer ----------
def interior_light():
    return Light(sun=nrm((0.35, 0.45, 0.82)), sun_col=(1.0, 0.84, 0.62), sky=(0.40, 0.34, 0.28), gnd=(0.24, 0.19, 0.15))


def scene_arches(t, dur):
    p = ease(t / max(dur, 1e-6))
    pos = np.array([lerp(0.4, -0.4, p), lerp(-2.0, 6.0, p), 1.6])
    ang = math.radians(lerp(38.0, 44.0, p))          # nef ekseninden sola dönüş
    tgt = (pos[0] - 40.0 * math.sin(ang), pos[1] + 40.0 * math.cos(ang), 13.0)
    cam = Cam(pos, tgt, 62, W, H)
    ta, tu = cue('s_arches', 'altta', 2.8), cue('s_arches', 'ustte', 4.1)
    hlo = fade(t, ta - 0.1, 0.3) * (1 - fade(t, tu - 0.1, 0.4))
    hup = fade(t, tu - 0.1, 0.3) * (1 - fade(t, tu + 1.6, 0.5))
    objs = KU.forest(cam, KU.EDGES0[1:-1], pos[1] - 6.0, pos[1] + 62.0, hl_low=hlo, hl_up=hup, rng_far=72.0)
    pt = Painter(cam, ss=SS, bg=(0.18, 0.13, 0.10), ink_a=0.6)
    pt.fog = (np.array([0.30, 0.22, 0.16]), (8.0, 46.0))
    pt.draw(pt.order(objs), interior_light())
    f = np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)
    # avlu kapılarından süzülen ışık (soldan)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    beam = np.clip(1 - np.abs((xx - 0.22 * W) - (yy - 0.25 * H) * 0.42) / (0.20 * W), 0, 1) * 0.09
    f = 1 - (1 - f) * (1 - beam[..., None] * np.array([1.0, 0.86, 0.6], np.float32))
    xa = KU.EDGES0[5]          # soldaki kemer dizisi (x = -4.45)
    yb = (math.floor((pos[1] + 6.0) / KU.BAY) + 0.5) * KU.BAY
    items = []
    if hlo > 0:
        xy, z = cam.proj(np.array([(xa, yb, KU.Z_L - 0.4)]))
        items.append((xy[0][0], xy[0][1], 'at nalı', hlo, 44))
    if hup > 0:
        xy, z = cam.proj(np.array([(xa, yb, KU.Z_U + 0.2)]))
        items.append((xy[0][0], xy[0][1], 'yarım daire', hup, 44))
    return tag_on(f, items)


# ---------- 5: plan: II. Abdurrahman kıble duvarını 25 m ileri taşır (848) ----------
def scene_grow1(t, dur):
    im = _parch_big(848).copy()
    d = ImageDraw.Draw(im, 'RGBA')
    ta, ty = cue('s_grow1', 'abd', 3.2), cue('s_grow1', 'yirmi', 5.1)
    g = ease((t - ta - 0.1) / 1.3)
    yq = lerp(0.0, KU.Y_Q[848], g)
    s = lerp(9.0, 7.6, ease((t - ta + 0.4) / 1.6))
    yr = lerp(36.0, 24.0, ease((t - ta + 0.4) / 1.6))
    X = plan_xf(s, 0.0, yr, cy=H * 0.47)
    x0, x1, _, yc = KU.extent(786)
    # yeni bölüm
    if g > 0:
        _region(d, X, x0 + 0.8, x1 - 0.8, yq + 0.8, -0.6, 848, 1.0)
        _dots(d, X, KU.EDGES0[1:-1], yq, 0.0, min(1.0, g * 1.4))
        # eski kıble duvarı, kemer dizisine dönüşür (noktalı)
        p0, p1 = X(x0, 0.0), X(x1, 0.0)
        d.line([p0, p1], fill=INK8 + (int(230 * (1 - g)),), width=7 * Z)
        for k in range(1, 12):
            px, py = X(KU.EDGES0[k], 0.0)
            d.ellipse([px - 4 * Z, py - 4 * Z, px + 4 * Z, py + 4 * Z], fill=INK8 + (int(230 * g),))
    plan_786(d, X, 1.0, 1.0, 0.0)
    _walls(d, X, x0, x1, yq, yc)
    p0, p1 = X(x0, KU.Y_HALL_N), X(x1, KU.Y_HALL_N)
    d.line([p0, p1], fill=INK8 + (230,), width=5 * Z)
    _mihrab(d, X, yq, 1.0)
    if g > 0.3:
        _label(d, X(0.0, (yq + 0.0) / 2), '848', min(1.0, (g - 0.3) / 0.4), 44)
    da = fade(t, ty, 0.35)
    if da > 0:
        _dim(d, X(x0 - 6.0, 0.0), X(x0 - 6.0, KU.Y_Q[848]), '25 m', da, side=(1, 0))
    _label(d, X(0.0, 18.0), '786', 0.55 * (1 - fade(t, ta, 0.4)) + 0.0, 40, col=(120, 80, 50))
    return S1.post().apply(im.convert('RGB'), wobble=False)


# ---------- 6: II. Hakem: maksûre kubbesi (kaburgalı kemerler) ve mihrap (temsilî, yazısız) ----------
def _oct_pts(cx, cy, R, rot=0.0):
    return [(cx + R * math.cos(rot + math.pi / 8 + k * math.pi / 4), cy + R * math.sin(rot + math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def _mosaic_field(size, seed, base=(30, 54, 90), gold=(214, 172, 86)):
    key = ('mos', size, seed)
    if key in _CACHE:
        return _CACHE[key]
    w, h = size
    im = Image.new('RGBA', size, base + (255,))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(seed)
    step = 54 * Z
    for j in range(-1, h // step + 2):
        for i in range(-1, w // step + 2):
            cx, cy = i * step + (step / 2 if j % 2 else 0), j * step
            for k in range(4):
                a = k * math.pi / 2 + math.pi / 4
                px, py = cx + math.cos(a) * 14 * Z, cy + math.sin(a) * 14 * Z
                d.ellipse([px - 7 * Z, py - 4 * Z, px + 7 * Z, py + 4 * Z], fill=gold + (230,))
            d.ellipse([cx - 5 * Z, cy - 5 * Z, cx + 5 * Z, cy + 5 * Z], fill=(236, 214, 150, 255))
            d.arc([cx - 24 * Z, cy - 24 * Z, cx + 24 * Z, cy + 24 * Z], 200, 340, fill=gold + (200,), width=3 * Z)
    _CACHE[key] = im
    return im


def draw_dome(im, cx, cy, R, rot, hl_rib, hl_mid):
    d = ImageDraw.Draw(im, 'RGBA')
    oc = _oct_pts(cx, cy, R, rot)
    # pencereli kasnak halkası
    oc2 = _oct_pts(cx, cy, R * 1.16, rot)
    d.polygon(oc2, fill=(208, 182, 140, 255), outline=INK8 + (255,))
    for k in range(8):
        a0, a1 = oc2[k], oc2[(k + 1) % 8]
        for j in range(3):
            u = (j + 0.5) / 3
            px, py = a0[0] + (a1[0] - a0[0]) * u, a0[1] + (a1[1] - a0[1]) * u
            qx, qy = cx + (px - cx) * 0.93, cy + (py - cy) * 0.93
            d.ellipse([qx - 13 * Z, qy - 13 * Z, qx + 13 * Z, qy + 13 * Z], fill=(255, 236, 190, 255), outline=(120, 84, 50, 255), width=2 * Z)
    # mozaik zemin (sekizgen maske)
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).polygon(oc, fill=255)
    field = _mosaic_field(im.size, 961)
    im.paste(field, (0, 0), mask)
    d = ImageDraw.Draw(im, 'RGBA')
    d.line(oc + [oc[0]], fill=(120, 84, 50, 255), width=5 * Z)
    # kaburgalar: V_k → V_k+3 (sekiz kollu yıldız)
    rw = R * 0.075
    for k in range(8):
        a, b = oc[k], oc[(k + 3) % 8]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy * rw, ux * rw
        band = [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]
        d.polygon(band, fill=(236, 222, 186, 255))
        nseg = 14
        for j in range(nseg):
            if j % 2:
                continue
            p0 = (a[0] + dx * j / nseg, a[1] + dy * j / nseg)
            p1 = (a[0] + dx * (j + 1) / nseg, a[1] + dy * (j + 1) / nseg)
            d.polygon([(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)], fill=(170, 64, 44, 255))
        d.line([band[0], band[1]], fill=INK8 + (255,), width=3 * Z)
        d.line([band[2], band[3]], fill=INK8 + (255,), width=3 * Z)
    # orta: dilimli küçük kubbe
    rc = R * 0.33
    lobes = 16
    pts = []
    for j in range(lobes * 6 + 1):
        a = rot + 2 * math.pi * j / (lobes * 6)
        rr = rc * (0.92 + 0.08 * abs(math.cos(lobes * a / 2)))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(222, 182, 96, 255), outline=INK8 + (255,))
    for j in range(lobes):
        a = rot + 2 * math.pi * j / lobes
        d.line([(cx, cy), (cx + rc * 0.92 * math.cos(a), cy + rc * 0.92 * math.sin(a))], fill=(150, 104, 50, 255), width=3 * Z)
    d.ellipse([cx - rc * 0.22, cy - rc * 0.22, cx + rc * 0.22, cy + rc * 0.22], fill=(40, 70, 104, 255), outline=(240, 214, 140, 255), width=3 * Z)
    if hl_rib > 0 or hl_mid > 0:
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        if hl_rib > 0:
            for k in range(8):
                a, b = oc[k], oc[(k + 3) % 8]
                dl.line([a, b], fill=(255, 226, 150, int(150 * hl_rib)), width=int(rw * 2.6))
        if hl_mid > 0:
            dl.ellipse([cx - rc * 1.2, cy - rc * 1.2, cx + rc * 1.2, cy + rc * 1.2], fill=(255, 226, 150, int(110 * hl_mid)))
        lay = lay.filter(ImageFilter.GaussianBlur(14 * Z))
        im.alpha_composite(lay)


def draw_mihrab(im, cx, cy):
    """Mihrap cephesi (temsilî): at nalı kemer, almaşık kemer taşları, alfiz, üstte dilimli kör kemerler; yazı yok."""
    d = ImageDraw.Draw(im, 'RGBA')
    r, ring = 190 * Z, 92 * Z
    fx0, fx1, fy0, fy1 = cx - 330 * Z, cx + 330 * Z, cy - 400 * Z, cy + 560 * Z
    d.rectangle([fx0 - 40 * Z, fy0 - 210 * Z, fx1 + 40 * Z, fy1 + 200 * Z], fill=(214, 196, 160, 255))
    # alfiz ve köşelikler: mozaik
    mos = _mosaic_field(im.size, 962, base=(26, 60, 70), gold=(220, 178, 90))
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rectangle([fx0, fy0, fx1, cy + 40 * Z], fill=255)
    im.paste(mos, (0, 0), m)
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(3):
        o = k * 13 * Z
        d.rectangle([fx0 - o, fy0 - o, fx1 + o, fy1 + o], outline=((214, 172, 86) if k % 2 == 0 else (150, 60, 44)) + (255,), width=6 * Z)
    # üstte yedi dilimli kör kemer
    bw = (fx1 - fx0) / 7
    for j in range(7):
        x0 = fx0 + j * bw
        xc = x0 + bw / 2
        top = fy0 - 170 * Z
        d.rectangle([x0 + 8 * Z, top, x0 + bw - 8 * Z, fy0 - 26 * Z], fill=(236, 220, 178, 255), outline=INK8 + (255,), width=2 * Z)
        rr = bw * 0.36
        for (ox, oy, rl) in ((0, -rr * 1.05, rr * 0.62), (-rr * 0.62, -rr * 0.35, rr * 0.5), (rr * 0.62, -rr * 0.35, rr * 0.5)):
            d.ellipse([xc + ox - rl, top + 120 * Z + oy - rl, xc + ox + rl, top + 120 * Z + oy + rl], fill=(40, 84, 96, 255))
        d.rectangle([xc - rr * 0.62, top + 120 * Z - rr * 0.35, xc + rr * 0.62, fy0 - 40 * Z], fill=(40, 84, 96, 255))
    # kemer taşları halkası
    a0, a1 = -0.49, math.pi + 0.49
    nv = 19
    for j in range(nv):
        t0 = a0 + (a1 - a0) * j / nv
        t1 = a0 + (a1 - a0) * (j + 1) / nv
        poly = []
        for tt in np.linspace(t0, t1, 6):
            poly.append((cx + (r + ring) * math.cos(tt), cy - (r + ring) * math.sin(tt)))
        for tt in np.linspace(t1, t0, 6):
            poly.append((cx + r * math.cos(tt), cy - r * math.sin(tt)))
        col = (222, 184, 98) if j % 2 == 0 else (46, 82, 100)
        d.polygon(poly, fill=col + (255,), outline=INK8 + (255,))
        mt = (t0 + t1) / 2
        px, py = cx + (r + ring * 0.5) * math.cos(mt), cy - (r + ring * 0.5) * math.sin(mt)
        d.ellipse([px - 9 * Z, py - 9 * Z, px + 9 * Z, py + 9 * Z], fill=((150, 60, 44) if j % 2 == 0 else (230, 196, 120)) + (255,))
    # niş (açıklık)
    hole = []
    for tt in np.linspace(a0, a1, 40):
        hole.append((cx + r * math.cos(tt), cy - r * math.sin(tt)))
    hole += [(cx - 0.88 * r, fy1), (cx + 0.88 * r, fy1)]
    hole = [hole[-1]] + hole[:-1]
    d.polygon(hole, fill=(52, 36, 28, 255))
    for k in range(6):
        yy = cy + 40 * Z + k * 70 * Z
        d.line([(cx - 0.8 * r, yy), (cx + 0.8 * r, yy)], fill=(70, 50, 38, 255), width=2 * Z)
    # yan sütunçeler ve mermer alt pano
    for sx in (-1, 1):
        x = cx + sx * (r + ring + 32 * Z)
        d.rectangle([x - 16 * Z, cy + 10 * Z, x + 16 * Z, fy1], fill=(70, 94, 80, 255), outline=INK8 + (255,), width=2 * Z)
        d.rectangle([x - 26 * Z, cy - 18 * Z, x + 26 * Z, cy + 12 * Z], fill=(230, 210, 160, 255), outline=INK8 + (255,), width=2 * Z)
    d.rectangle([fx0 - 40 * Z, fy1 + 10 * Z, fx1 + 40 * Z, fy1 + 200 * Z], fill=(232, 224, 204, 255), outline=INK8 + (200,), width=2 * Z)
    for j in range(8):
        x = fx0 - 40 * Z + (j + 0.5) * (fx1 - fx0 + 80 * Z) / 8
        d.arc([x - 40 * Z, fy1 + 40 * Z, x + 40 * Z, fy1 + 120 * Z], 0, 360, fill=(170, 160, 140, 255), width=3 * Z)
        d.line([(x, fy1 + 120 * Z), (x, fy1 + 180 * Z)], fill=(170, 160, 140, 255), width=3 * Z)


def scene_dome(t, dur):
    tk, tb, tm = cue('s_dome', 'kaburga', 2.0), cue('s_dome', 'kubbeler', 3.4), cue('s_dome', 'mihrap', 4.9)
    pan = ease((t - tm + 0.45) / 1.0)
    oy = -1.18 * H * pan
    im = Image.new('RGBA', (W * Z, H * Z), (58, 42, 32, 255))
    if pan < 0.999:
        sc = lerp(1.0, 1.08, ease(t / max(tm, 1e-6)))
        R = 400 * sc * Z
        draw_dome(im, W / 2 * Z, (H * 0.43 + oy) * Z, R, math.radians(4.0 * t),
                  fade(t, tk - 0.1, 0.3) * (1 - fade(t, tk + 1.2, 0.4)), fade(t, tb - 0.1, 0.3) * (1 - fade(t, tm, 0.3)))
    if pan > 0.0:
        draw_mihrab(im, W / 2 * Z, (H * 0.43 + 1.18 * H + oy) * Z)
    # kenar gölgesi
    f = S1.post().apply(im.convert('RGB'), wobble=False)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1 - 0.55 * (((xx - W / 2) / (0.75 * W)) ** 2 + ((yy - 0.45 * H) / (0.75 * H)) ** 2), 0.35, 1)
    f = f * v[..., None]
    return note_on(f, 'maksûre kubbesi, temsilî' if pan < 0.5 else 'mihrap, temsilî')


# ---------- 7: plan: el-Mansûr doğuya sekiz nef ekler; mihrap ortada kalmaz (987) ----------
def scene_grow2(t, dur):
    im = _parch_big(987).copy()
    d = ImageDraw.Draw(im, 'RGBA')
    td, tm = cue('s_grow2', 'doguya', 1.3), cue('s_grow2', 'mihrap', 3.0)
    g = ease((t - td) / 1.2)
    xe = lerp(KU.XW, KU.XE, g)
    s = 5.0
    X = plan_xf(s, lerp(0.0, (KU.XE - KU.XW) / 2, g), lerp(24.0, 24.0, g), cy=H * 0.45)
    x0, x1, yq, yc = KU.extent(961)
    # bölgeler: 786, 848, 961, avlu (951'de genişledi)
    _court(d, X, x0 + 0.8, xe - 0.8, KU.Y_HALL_N + 0.6, yc - 0.8, 1.0)
    _region(d, X, x0 + 0.8, x1 - 0.8, 0.8, KU.Y_HALL_N - 0.6, 786, 0.8)
    _region(d, X, x0 + 0.8, x1 - 0.8, KU.Y_Q[848] + 0.8, -0.6, 848, 0.8)
    _region(d, X, x0 + 0.8, x1 - 0.8, yq + 0.8, KU.Y_Q[848] - 0.6, 961, 1.0)
    if g > 0:
        _region(d, X, x1 + 0.6, xe - 0.8, yq + 0.8, KU.Y_HALL_N - 0.6, 987, 1.0)
        _dots(d, X, [e for e in KU.EDGES1[:-1] if e < xe] + ([KU.XW] if xe > KU.XW + 1 else []), yq, KU.Y_HALL_N, min(1.0, g * 1.3), r=2.4)
    _dots(d, X, KU.EDGES0[1:-1], yq, KU.Y_HALL_N, 1.0, r=2.4)
    for e in KU.EDGES0[1:-1]:
        for yy in (0.0, KU.Y_Q[848]):
            px, py = X(e, yy)
            d.ellipse([px - 2.4 * Z, py - 2.4 * Z, px + 2.4 * Z, py + 2.4 * Z], fill=INK8 + (235,))
    # maksûre kubbeleri
    for (qx, qy) in KU.MAQSURA:
        c0, c1 = X(qx + 3.3, qy - 3.3), X(qx - 3.3, qy + 3.3)
        d.ellipse([c0[0], c0[1], c1[0], c1[1]], outline=RED8 + (255,), width=3 * Z)
    _walls(d, X, x0, xe, yq, yc, w=6)
    p0, p1 = X(x0, KU.Y_HALL_N), X(xe, KU.Y_HALL_N)
    d.line([p0, p1], fill=INK8 + (230,), width=4 * Z)
    mx, my = X(*KU.MINARET)
    d.rectangle([mx - 4.1 * s * Z, my - 4.1 * s * Z, mx + 4.1 * s * Z, my + 4.1 * s * Z], fill=(196, 150, 96, 255), outline=INK8 + (255,), width=3 * Z)
    _mihrab(d, X, yq, 1.0)
    _label(d, X(0.0, (KU.Y_Q[848] + yq) / 2), '961', 1.0 - 0.45 * g, 40)
    if g > 0.3:
        _label(d, X((x1 + xe) / 2, -12.0), '987', min(1.0, (g - 0.3) / 0.4), 44)
    # eksenler: mihrap ekseni ve yapının ortası
    am = fade(t, tm - 0.1, 0.4)
    if am > 0:
        xc = (x0 + KU.XE) / 2
        for (xx, col, lab) in ((0.0, RED8, 'mihrap'), (xc, (60, 90, 120), 'orta')):
            ya, yb = yq - 12.0, yc + 4.0
            n = 26
            for k in range(n):
                if k % 2:
                    continue
                pa = X(xx, ya + (yb - ya) * k / n)
                pb = X(xx, ya + (yb - ya) * (k + 1) / n)
                d.line([pa, pb], fill=col + (int(255 * am),), width=4 * Z)
            _label(d, X(xx, yc + 9.0), lab, am, 38, col=col)
    return S1.post().apply(im.convert('RGB'), wobble=False)


# ---------- 8: 180 × 150 m; 860 sütun (havadan, güneyden) ----------
def _size_cam(u):
    return S3.cam_at(lerp(172, 150, u), lerp(430, 380, u), lerp(170, 150, u), (34, 14, 0), 44)


def scene_size(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = _size_cam(p * 0.5)
    sun, light = S8.light_day()
    f = render(cam, kur_bd('day').view(cam, SS), light, FOG_D, world(cam, stage=987, t=t), sun, 0.25)
    ao = fade(t, cue('s_size', 'olcu', 0.8), 0.4) * (1 - fade(t, cue('s_size', 'sutun', 4.0) + 0.3, 0.5))
    if ao > 0:
        x0, x1, yq, yc = KU.extent(987)
        per = [(x0, yq), (x1, yq), (x1, yc), (x0, yc), (x0, yq)]
        pts = []
        for k in range(4):
            a, b = per[k], per[k + 1]
            n = 14
            pts += [(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n, KU.H_WALL + 0.6) for j in range(n)]
        pts.append((per[0][0], per[0][1], KU.H_WALL + 0.6))
        f = line_glow(f, cam, pts, ao, width=16)
    return f


# ---------- 9: 1236 kilise; XVI. yüzyılda ortasına katedral ----------
def scene_church(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = _size_cam(0.5 + 0.5 * p)
    tx = cue('s_church', 'xvi', 5.1)
    cath = ease((t - tx + 0.1) / 1.9)
    sun, light = S8.light_gold()
    return render(cam, kur_bd('gold').view(cam, SS), light, FOG_G, world(cam, stage=987, cath=cath, t=t), sun, 0.25)


# ---------- 10: halk hâlâ "Mezquita" diyor (batı cephesi, gün batımı) ----------
def light_eve():
    sun = nrm((-0.80, -0.22, 0.26))
    return sun, Light(sun=sun, sun_col=(1.25, 0.92, 0.64), sky=(0.40, 0.40, 0.52), gnd=(0.40, 0.34, 0.28))


def scene_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    pos = (lerp(-154.0, -147.0, p), lerp(-148.0, -137.0, p), lerp(31.0, 29.0, p))
    cam = Cam(pos, (lerp(-16.0, -12.0, p), lerp(0.0, 6.0, p), 21.0), 52, W, H)
    sun, light = light_eve()
    f = render(cam, kur_bd('eve').view(cam, SS), light, FOG_G, world(cam, stage=987, cath=1.0, t=t, trees=True, near=30.0), sun, 0.25)
    return S8.birds_on(f, t, 0.8)


# ---------- 11: gece; soru ----------
def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(36, 30, p), lerp(300, 280, p), lerp(120, 112, p), (34, 30, 4.0), 44)
    sun, light = S8.light_night(((34.0, 70.0, 6.0), (0.40, 0.30, 0.19), 80.0))
    f = render(cam, S7.sky_img(kur_bd('night'), cam, stars=0.8, t=t), light, FOG_N, world(cam, stage=987, cath=1.0, lit=1.0, t=t, trees=True))
    return f


SCENES = {'s_hook': scene_hook, 's_map': scene_map, 's_first': scene_first, 's_arches': scene_arches, 's_grow1': scene_grow1,
          's_dome': scene_dome, 's_grow2': scene_grow2, 's_size': scene_size, 's_church': scene_church, 's_name': scene_name,
          's_question': scene_question}
