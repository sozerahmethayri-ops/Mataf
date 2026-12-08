# 17 Kayrevan Ulu Camii (Sîdî Ukbe Camii) Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Kişi çizilmez (Ukbe b. Nâfi', Ziyâdetullah, cemaat, öğrenciler yok). Ordugâh çadırlarla, ilim şehri haritada okla anlatılır.
# Mihraptaki çiniler soyut motifli: yazı ve yazı taklidi yok.
# Bilgi: TDV İslâm Ansiklopedisi "Sîdî Ukbe Camii", "Kayrevan", "Ukbe b. Nâfi'".
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v03 as S3  # noqa: E402
import scenes_v06 as S6  # noqa: E402
import scenes_v12 as S12  # noqa: E402
import scenes_v15 as S15  # noqa: E402
from sb.geo import Cam, Light, Painter, nrm  # noqa: E402
from sb import kayrevan as K  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
V17 = os.path.join(S1.WORK, 'v17')
try:
    TIM = json.load(open(os.path.join(V17, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
line_glow = S12.line_glow
rays_on, scr = S15.rays_on, S15.scr
sun_vec = S15.sun_vec
INK8, RED8 = S12.INK8, S12.RED8

FOG_DAY = (np.array([0.92, 0.90, 0.85]), (360.0, 1600.0))
FOG_MORN = (np.array([0.96, 0.90, 0.80]), (320.0, 1500.0))
FOG_GOLD = (np.array([0.98, 0.86, 0.70]), (280.0, 1400.0))
FOG_DUSK = (np.array([0.72, 0.56, 0.54]), (240.0, 1100.0))
FOG_NIGHT = (np.array([0.16, 0.18, 0.26]), (220.0, 1000.0))
FOG_IN = (np.array([0.34, 0.28, 0.22]), (18.0, 95.0))
GROUND = K.ground()
GROUND_OLD = K.ground(town=False)


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _cl(x):
    return max(0.0, min(1.0, x))


# ---------- gökyüzü: düz ova ufku (uzakta alçak tepeler) ----------
def _kay_paint(Wb, Hb, hy, stops, cloud, far, haze, sun, seed, stars=False):
    c = PT.sky_gradient(Hb, Wb, stops)
    if stars:
        r = np.random.default_rng(seed + 77)
        for _ in range(900):
            x, y = int(r.integers(0, Wb)), int(r.integers(0, int(hy * 0.92)))
            b = float(r.uniform(0.35, 0.95))
            c[y, x] = np.clip(c[y, x] + b * np.array([0.9, 0.92, 1.0]), 0, 1)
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
    r1 = PT.ridge_mask(Hb, Wb, hy + 10, 16, seed + 5, rough=0.25, peaks=0.6)
    PT.wash(c, r1, far, density=0.55, edge=0.35, seed=seed + 3)
    yy = np.arange(Hb, dtype=np.float32)[:, None]
    hz = np.clip(1 - np.abs(yy - hy) / 60.0, 0, 1) * np.ones((1, Wb), np.float32)
    PT.over(c, hz * 0.45, haze, 1.0)
    return c


_BDS = {
    'day': ([(0, (0.40, 0.58, 0.82)), (0.4, (0.68, 0.79, 0.90)), (0.53, (0.94, 0.93, 0.88)), (0.56, (0.95, 0.92, 0.86)), (1, (0.66, 0.60, 0.46))],
            (0.14, (0.99, 0.98, 0.96), 0.4), (0.80, 0.78, 0.72), (0.94, 0.92, 0.86), None, 1701),
    'morning': ([(0, (0.44, 0.56, 0.78)), (0.38, (0.78, 0.80, 0.86)), (0.52, (0.99, 0.92, 0.80)), (0.56, (0.99, 0.92, 0.82)), (1, (0.66, 0.58, 0.46))],
                (0.14, (1.0, 0.96, 0.92), 0.34), (0.84, 0.78, 0.72), (0.98, 0.92, 0.84), None, 1703),
    'gold': ([(0, (0.40, 0.48, 0.70)), (0.36, (0.84, 0.72, 0.64)), (0.5, (0.99, 0.82, 0.58)), (0.56, (1.0, 0.86, 0.62)), (1, (0.58, 0.48, 0.34))],
             (0.15, (1.0, 0.86, 0.74), 0.3), (0.88, 0.72, 0.60), (1.0, 0.88, 0.72), None, 1705),
    'dusk': ([(0, (0.18, 0.22, 0.42)), (0.32, (0.44, 0.36, 0.54)), (0.5, (0.92, 0.58, 0.44)), (0.56, (0.98, 0.70, 0.50)), (1, (0.30, 0.26, 0.26))],
             (0.16, (0.90, 0.58, 0.56), 0.36), (0.58, 0.44, 0.48), (0.86, 0.62, 0.54), None, 1707),
    'night': ([(0, (0.05, 0.07, 0.16)), (0.38, (0.10, 0.13, 0.26)), (0.53, (0.24, 0.24, 0.36)), (0.56, (0.28, 0.26, 0.34)), (1, (0.10, 0.09, 0.10))],
              None, (0.16, 0.18, 0.26), (0.26, 0.24, 0.30), None, 1709),
}
_CBD = {}


def kay_bd(kind, yaw0=math.pi):
    key = f'{kind}_{yaw0:.2f}'
    if key not in _CBD:
        stops, cloud, far, haze, sun, seed = _BDS[kind]
        Wb, Hb = int(W * 2.4), int(H * 2.2)
        hy = int(Hb * 0.56)
        c = S1.cached_arr(f'bd_kay_{kind}', lambda: _kay_paint(Wb, Hb, hy, stops, cloud, far, haze, sun, seed, stars=(kind == 'night')))
        _CBD[key] = PT.Backdrop(c, hy, yaw0)
    return _CBD[key]


def light_day(b=120, e=52):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.10, 1.0, 0.88), sky=(0.44, 0.48, 0.58), gnd=(0.42, 0.38, 0.32))


def light_morning(b=100, e=24):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.16, 1.0, 0.82), sky=(0.46, 0.48, 0.58), gnd=(0.44, 0.38, 0.31))


def light_gold(b=280, e=15):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.22, 0.94, 0.66), sky=(0.42, 0.44, 0.54), gnd=(0.44, 0.36, 0.29))


def light_dusk(b=285, e=5, lit=0.0):
    sun = sun_vec(b, e)
    pts = []
    if lit > 0:
        pts.append(((0.0, K.Y_POR_S + 3.0, 5.0), (0.55 * lit, 0.42 * lit, 0.24 * lit), 40.0))
    return sun, Light(sun=sun, sun_col=(1.0, 0.64, 0.46), sky=(0.34, 0.33, 0.46), gnd=(0.30, 0.25, 0.24), points=pts)


def in_light(points=(), warm=1.0):
    sc = np.array([0.80, 0.74, 0.62]) * warm
    return Light(sun=nrm((0.15, 0.45, 0.88)), sun_col=tuple(sc), sky=(0.48, 0.44, 0.38), gnd=(0.32, 0.26, 0.20), points=list(points))


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0, ground=None):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([ground or GROUND]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def in_render(cam, objs, light, fog=FOG_IN, bg=(0.20, 0.16, 0.12)):
    pt = Painter(cam, ss=SS, bg=bg, ink_a=0.55)
    pt.fog = fog
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def world(cam, far=650.0, near=0.0, avoid=None, lit=0.0, **kw):
    return K.mosque(cam, lit=lit, **kw) + K.city(cam, far=far, near=near, avoid=avoid)


def dust_on(f, cam, items, col=(0.76, 0.68, 0.56)):
    """Toz bulutu: dünya noktalarında yarı saydam lekeler (alfa karışımı)."""
    col = np.asarray(col, np.float32)
    out = f.copy()
    for (p, r, a) in items:
        if a <= 0.01:
            continue
        xy, z = cam.proj(np.array([p, (p[0] + r, p[1], p[2])], float))
        if z[0] < 0.5:
            continue
        x, y = xy[0]
        rp = max(6.0, float(np.hypot(*(xy[1] - xy[0]))))
        R = int(rp * 2.2)
        x0, x1 = max(0, int(x - R)), min(W, int(x + R))
        y0, y1 = max(0, int(y - R)), min(H, int(y + R))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        g = a * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (rp * 0.8) ** 2))
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - g[..., None]) + col[None, None] * g[..., None]
    return out


def tier_lines(k, inset=0.0):
    """Minare kademesinin dış çerçevesi (vurgu çizgisi için dünya noktaları)."""
    cx, cy = K.MIN_C
    if k == 0:
        b0, b1, z0, z1 = K.MIN_B, K.MIN_T1, 0.0, K.Z_T1
    elif k == 1:
        b0, b1, z0, z1 = K.MIN_B2, K.MIN_B2, K.Z_T1, K.Z_T2
    else:
        b0, b1, z0, z1 = K.MIN_B3, K.MIN_B3, K.Z_T2, K.MIN_H - 0.4
    b0 += inset; b1 += inset
    return [(cx - b0, cy - b0, z0), (cx - b1, cy - b1, z1), (cx + b1, cy - b1, z1), (cx + b0, cy - b0, z0)]


def dim_on(f, cam, p0, p1, text, a, side=1, size=46):
    """Dünya noktaları arasında ölçü çizgisi ve yazısı (ekranda)."""
    if a <= 0.01:
        return f
    (x0, y0, z0), (x1, y1, z1) = scr(cam, p0), scr(cam, p1)
    if z0 < 1 or z1 < 1:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    al = int(255 * a)
    col = (255, 238, 200, al)
    d.line([(x0, y0), (x1, y1)], fill=col, width=5)
    for (p, q) in (((x0, y0), (x1, y1)), ((x1, y1), (x0, y0))):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        d.polygon([p, (p[0] + ux * 26 - uy * 12, p[1] + uy * 26 + ux * 12), (p[0] + ux * 26 + uy * 12, p[1] + uy * 26 - ux * 12)], fill=col)
        d.line([(p[0] - uy * 22, p[1] + ux * 22), (p[0] + uy * 22, p[1] - ux * 22)], fill=col, width=4)
    lay2 = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d2 = ImageDraw.Draw(lay2)
    d2.line([(x0, y0), (x1, y1)], fill=(60, 36, 20, int(140 * a)), width=11)
    im.alpha_composite(lay2)
    im.alpha_composite(lay)
    mx, my = (x0 + x1) / 2 + side * 80, (y0 + y1) / 2
    return tag_on(to_f(im), [(mx, my, text, a, size)])


# ---------- harita ----------
def map_frame(center, deg, draws):
    im = S12.map_canvas()
    scale = W / (deg * S12.COSL * S12.MK)
    cx, cy = S12.mxy(*center)
    sx, sy = W / 2, H * 0.47
    x0, y0 = cx - sx / scale, cy - sy / scale
    big = im.transform((W * SS, H * SS), Image.AFFINE, (1 / (scale * SS), 0, x0, 0, 1 / (scale * SS), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190)).convert('RGBA')
    d = ImageDraw.Draw(big, 'RGBA')

    def S(lon, lat):
        p = S12.mxy(lon, lat)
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


def _arrow(d, a, b, prog, a_=1.0, col=RED8, w=6, bend=0.2, dash=True):
    """Kavisli kesik ok (ilerleme prog 0..1)."""
    if prog <= 0.01 or a_ <= 0.01:
        return
    ax, ay = a; bx, by = b
    mx, my = (ax + bx) / 2, (ay + by) / 2
    dx, dy = bx - ax, by - ay
    cx, cy = mx - dy * bend, my + dx * bend
    n = 80
    m = max(2, int(n * prog))
    pts = []
    for k in range(m + 1):
        s = k / n
        pts.append(((1 - s) ** 2 * ax + 2 * (1 - s) * s * cx + s * s * bx, (1 - s) ** 2 * ay + 2 * (1 - s) * s * cy + s * s * by))
    al = int(235 * a_)
    for k in range(len(pts) - 1):
        if dash and (k // 3) % 2 == 1:
            continue
        d.line([pts[k], pts[k + 1]], fill=col + (al,), width=w * Z)
    (px, py), (qx, qy) = pts[-2], pts[-1]
    L = math.hypot(qx - px, qy - py) or 1
    ux, uy = (qx - px) / L, (qy - py) / L
    s_ = 26 * Z
    d.polygon([(qx + ux * s_ * 0.5, qy + uy * s_ * 0.5), (qx - ux * s_ + uy * s_ * 0.6, qy - uy * s_ - ux * s_ * 0.6),
               (qx - ux * s_ - uy * s_ * 0.6, qy - uy * s_ + ux * s_ * 0.6)], fill=col + (al,))


def _tower(d, xy, a, s=1.0):
    """Kare gövdeli, kademeli minare simgesi (temsilî)."""
    if a <= 0:
        return
    x, y = xy
    al = int(255 * a)
    fill = (226, 196, 150, al)
    ol = INK8 + (al,)
    u = 9 * Z * s
    for (w_, y0, y1) in ((3.0, 0.0, -7.0), (2.1, -7.0, -9.4), (1.4, -9.4, -11.2)):
        d.rectangle([x - w_ * u, y + y1 * u, x + w_ * u, y + y0 * u], fill=fill, outline=ol, width=2 * Z)
    d.pieslice([x - 1.4 * u, y - 12.6 * u, x + 1.4 * u, y - 9.8 * u], 180, 360, fill=fill, outline=ol, width=2 * Z)


# ---------- 1: kanca: avludan minare ----------
def s_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(9.0, 6.0, p), lerp(36.0, 31.0, p), lerp(1.7, 4.5, p)), (lerp(1.0, 0.0, p), K.MIN_C[1], lerp(13.0, 16.5, p)), 58, W, H)
    sun, light = light_morning(105, 20)
    objs = world(cam, far=420.0, near=10.0)
    f = render(cam, kay_bd('morning'), light, FOG_MORN, objs, sun, 0.25)
    te = cue('s_hook', 'eski', 1.2)
    a = fade(t, te - 0.1, 0.5)
    f = glow_on(f, cam, [(K.minaret_top(), 4.0, 0.55 * a)], col=(1.0, 0.86, 0.56))
    return rays_on(f, cam, (K.MIN_C[0], K.MIN_C[1], K.MIN_H - 1.0), 0.35 * a, R=600.0, phase=0.3 * t)


# ---------- 2: harita: Tunus, Kayrevan ----------
KAY = S12.CITY['kayrevan']


def s_map(t, dur):
    p = ease(t / max(dur, 1e-6))
    deg = lerp(20.0, 7.5, ease(t / max(dur * 0.8, 1e-6)))
    center = (lerp(12.0, KAY[0], p), lerp(37.0, 35.0, p))
    tk = cue('s_map', 'kayrevan', dur * 0.45)

    def draws(d, S):
        S12._label(d, S(9.4, 33.9), 'Tunus', fade(t, 0.1, 0.4), 60, col=(110, 70, 40))
        a = fade(t, tk - 0.2, 0.35)
        _dot(d, S(*KAY), a, big=True)
        x, y = S(*KAY)
        S12._label(d, (x, y - 50 * Z), 'Kayrevan', a, 50, col=INK8)
    return map_frame(center, deg, draws)


# ---------- 3: Kayrevan Ulu Camii / Sîdî Ukbe Camii: kuşbakışı, Medine surlarının köşesinde ----------
def s_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(338, 348, p), lerp(205, 185, p), lerp(84, 76, p), (3.0, 16.0, 6.0), 50)
    sun, light = light_morning(110, 30)
    objs = world(cam, far=560.0, near=0.0)
    f = render(cam, kay_bd('morning'), light, FOG_MORN, objs, sun, 0.22)
    tags = []
    x, y, z = scr(cam, (0.0, 15.0, 22.0))
    if z > 1:
        tags.append((x, y - 40, 'Kayrevan Ulu Camii', fade(t, 0.2, 0.4) * (1 - fade(t, cue('s_name', 'sidi', 2.5) - 0.2, 0.3)), 44))
        tags.append((x, y - 40, 'Sîdî Ukbe Camii', fade(t, cue('s_name', 'sidi', 2.5), 0.4), 44))
    return tag_on(f, tags)


# ---------- 4: kervan, ordugâh: ovada çadırlar ----------
def s_camp(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(-6.0, -2.0, p), lerp(-118.0, -104.0, p), lerp(5.0, 6.5, p)), (lerp(4.0, 0.0, p), -30.0, 2.0), 54, W, H)
    sun, light = light_morning(98, 16)
    objs = K.camp_rows(cam, far=360.0)
    objs += [K.olive(cam, x, y, h) for (x, y, h) in K.TREES if math.hypot(x - cam.pos[0], y - cam.pos[1]) < 500]
    return render(cam, kay_bd('morning'), light, FOG_MORN, objs, sun, 0.25, ground=GROUND_OLD)


# ---------- 5: 670: Ukbe b. Nâfi' şehri kurar; önce cami ve hükümet konağı ----------
def s_found(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(150, 162, p), lerp(120, 100, p), lerp(46, 40, p), (0.0, -34.0, 2.0), 50)
    sun, light = light_day(115, 40)
    t0 = cue('s_found', 'kurdu', 0.6)
    ti = cue('s_found', 'ise', 2.2)
    g = ease((t - t0 + 0.3) / 1.6)
    gd = ease((t - ti + 0.1) / 1.4)
    objs = K.early(cam, '670', g=max(g, 0.02 if t > t0 - 0.3 else 0.0)) if g > 0 else []
    objs += K.dar_imara(cam, gd)
    objs += K.tents(cam, n=90, seed=5, r0=40.0, r1=170.0, far=360.0)
    f = render(cam, kay_bd('day'), light, FOG_DAY, objs, sun, 0.25, ground=GROUND_OLD)
    tags = []
    a = fade(t, ti + 0.4, 0.4)
    for (pt3, txt) in (((0.0, K.YQ + 22.0, 6.0), 'cami'), ((0.0, K.YQ - 23.0, 10.0), 'hükümet konağı')):
        x, y, z = scr(cam, pt3)
        if z > 1:
            tags.append((x, y - 30, txt, a, 40))
    return tag_on(f, tags)


# ---------- 6: cami birkaç kez yıkılıp yeniden yapılır ----------
def _cycles(t, marks, td=0.35, tu=0.6):
    """Yıkılma ve yeniden yapılma: marks [(t_yıkıl, t_kalk)] → collapse 0..1."""
    c = 0.0
    for (ta, tb) in marks:
        if t < ta:
            break
        down = ease((t - ta) / td)
        up = ease((t - tb) / tu)
        c = down * (1 - up)
    return c


def s_rebuild(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(212, 222, p), lerp(150, 140, p), lerp(62, 56, p), (0.0, -14.0, 3.0), 50)
    sun, light = light_day(125, 44)
    m1 = (0.15, 0.62)
    m2 = (max(1.45, dur * 0.48), max(1.95, dur * 0.48 + 0.5))
    col = _cycles(t, [m1, m2])
    objs = K.early(cam, 'mid', g=1.0, collapse=col, seed=int(t > m2[0]))
    objs += K.dar_imara(cam, 1.0, col=K.STONE * 0.93)
    objs += K.city(cam, far=460.0, walls=False, outside=False, trees=True)
    f = render(cam, kay_bd('day'), light, FOG_DAY, objs, sun, 0.22, ground=GROUND_OLD)
    items = []
    for (ta, tb) in (m1, m2):
        ad = math.exp(-max(0.0, t - ta - 0.15) / 0.6) * fade(t, ta, 0.15)
        if ad > 0.01:
            for (x, y) in ((-24, -30), (24, -30), (-24, 10), (24, 10), (0, 18), (0, -40)):
                items.append(((x, y + K.YQ / 3, 5.0 + (t - ta) * 2.5), 7.0 + (t - ta) * 4, 0.30 * ad))
    return dust_on(f, cam, items)


# ---------- 7: Ukbe'nin mihrabı yıkılmaz, duvarla çevrilip korunur ----------
def s_mihrab0(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(24, 36, p), lerp(36, 30, p), lerp(13, 10, p), (0.0, K.YQ, 2.6), 52)
    sun, light = light_day(150, 42)
    tc = cue('s_mihrab0', 'yikilmadi', 0.9)
    tg = cue('s_mihrab0', 'duvarla', dur * 0.6)
    col = ease((t - tc + 0.2) / 0.6)
    guard = ease((t - tg + 0.1) / 0.9)
    me = 0.35 * fade(t, tc - 0.4, 0.6)
    objs = K.early(cam, 'mid', g=1.0, collapse=col, seed=3, mihrab_emit=me, guard=guard)
    objs += K.dar_imara(cam, 1.0, col=K.STONE * 0.93)
    objs += K.city(cam, far=400.0, walls=False, outside=False, trees=True)
    f = render(cam, kay_bd('day'), light, FOG_DAY, objs, sun, 0.22, ground=GROUND_OLD)
    ad = math.exp(-max(0.0, t - tc) / 0.9) * fade(t, tc - 0.1, 0.2)
    if ad > 0.01:
        f = dust_on(f, cam, [((x, K.YQ + 4.0, 3.0 + (t - tc) * 2.0), 5.0 + (t - tc) * 3, 0.30 * ad) for x in (-14, -6, 6, 14)])
    f = glow_on(f, cam, [((0.0, K.YQ + 0.4, 2.4), 3.0, 0.55 * fade(t, tc - 0.4, 0.6))], col=(1.0, 0.86, 0.56))
    return f


# ---------- 8: 836: Ziyâdetullah camiyi mihrabıyla birlikte yeniden yaptırır; bugünkü yapı ----------
def s_836(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(138, 156, p), lerp(200, 186, p), lerp(74, 70, p), (0.0, 12.0, 6.0), 48)
    sun, light = light_day(120, 46)
    tc = cue('s_836', 'camiyi', 3.6)
    tz = cue('s_836', 'yeniden', 5.2)
    tb = cue('s_836', 'bugunku', dur - 2.4)
    dem = ease((t - tc + 0.1) / 0.9)
    g = (t - tz + 0.3) / max(tb + 1.2 - tz + 0.3, 0.6)
    gw, gr, gp, gd = _cl(g / 0.35), _cl((g - 0.3) / 0.25), _cl((g - 0.5) / 0.25), _cl((g - 0.7) / 0.3)
    gm = 1.0 + 2.0 * ease((t - tb - 0.4) / 1.4)
    objs = []
    if dem < 0.999:
        objs += K.early(cam, '724', g=1.0, collapse=dem, seed=5, min1=0.0, mihrab_keep=False)
    if gw > 0:
        objs += K.outer_walls(gw, merl=gw > 0.99)
    objs += K.hall_roof(gr) + K.porticoes(gp)
    objs += K.dome_block(cam, K.DOME_M, 4.0, 13.8, 3.5, 15.6, 3.5, 3.4, grow=gd, nrib=16)
    objs += K.dome_block(cam, K.DOME_B, 3.4, 13.0, 2.9, 14.4, 2.9, 2.9, grow=_cl(gd * 1.1 - 0.1), nrib=14)
    objs += K.minaret(cam, gm)
    if gp > 0.9:
        objs += [K.wellhead(cam, x, y) for (x, y) in K.WELLS]
    objs += K.city(cam, far=560.0)
    f = render(cam, kay_bd('day'), light, FOG_DAY, objs, sun, 0.22, ground=K.ground(court=gp > 0.5))
    ad = math.exp(-max(0.0, t - tc - 0.2) / 0.9) * fade(t, tc, 0.2)
    if ad > 0.01:
        tt = t - tc
        f = dust_on(f, cam, [((x, y, 5.0 + tt * 2.5), 8.0 + tt * 4, 0.28 * ad) for (x, y) in ((-26, -20), (26, -20), (-26, 30), (26, 30), (0, 60), (0, -44))])
    return f


# ---------- 9: payandalı yüksek duvarlar: dıştan kale ----------
def s_fortress(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(51.0, 50.0, p), lerp(-40.0, -30.0, p), lerp(1.7, 2.2, p)), (lerp(32.0, 30.0, p), lerp(14.0, 22.0, p), lerp(8.0, 9.0, p)), 58, W, H)
    sun, light = light_morning(95, 22)
    objs = world(cam, far=480.0, near=6.0, avoid=[(39.0, 75.0, -80.0, 100.0)])
    return render(cam, kay_bd('morning'), light, FOG_MORN, objs, sun, 0.25)


# ---------- 10: minarenin 19 m'lik alt kısmı 724'ten ----------
def s_minaret(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(-15.0, -12.0, p), lerp(36.0, 40.0, p), lerp(2.2, 3.2, p)), (0.0, K.MIN_C[1], lerp(13.0, 14.0, p)), 56, W, H)
    sun, light = light_morning(110, 26)
    t19 = cue('s_minaret', 'ondokuz', 1.6)
    a = fade(t, t19 - 0.25, 0.4)
    objs = world(cam, far=420.0, near=10.0, hl_min=(a, 0.0, 0.0))
    f = render(cam, kay_bd('morning'), light, FOG_MORN, objs, sun, 0.25)
    f = line_glow(f, cam, tier_lines(0, 0.15), 0.9 * a, width=14)
    cx, cy = K.MIN_C
    return dim_on(f, cam, (cx - K.MIN_B - 2.2, cy - K.MIN_B, 0.3), (cx - K.MIN_T1 - 2.2, cy - K.MIN_T1, K.Z_T1), '19 m', a, side=-1)


# ---------- 11: üç katlı kare gövde, 31,5 m ----------
def s_tiers(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(-30.0, -26.0, p), lerp(52.0, 56.0, p), lerp(12.0, 15.0, p)), (0.0, K.MIN_C[1], lerp(16.0, 17.0, p)), 54, W, H)
    sun, light = light_morning(112, 28)
    tu = cue('s_tiers', 'otuz', dur * 0.5)
    hs = [fade(t, 0.1 + 0.45 * k, 0.3) * (1 - fade(t, tu - 0.1, 0.4)) for k in range(3)]
    objs = world(cam, far=420.0, near=10.0, hl_min=tuple(hs))
    f = render(cam, kay_bd('morning'), light, FOG_MORN, objs, sun, 0.25)
    tags = []
    for k in range(3):
        f = line_glow(f, cam, tier_lines(k, 0.15), 0.8 * hs[k], width=12)
        zc = ((0.0, K.Z_T1), (K.Z_T1, K.Z_T2), (K.Z_T2, K.MIN_H - 1.0))[k]
        x, y, z = scr(cam, (K.MIN_C[0] + 6.5, K.MIN_C[1] - 6.5, (zc[0] + zc[1]) / 2))
        if z > 1:
            tags.append((x + 40, y, f'{k + 1}. kat', hs[k] if hs[k] > 0 else 0.0, 40))
    f = tag_on(f, tags)
    a = fade(t, tu - 0.1, 0.4)
    cx, cy = K.MIN_C
    return dim_on(f, cam, (cx + K.MIN_B + 2.4, cy - K.MIN_B, 0.3), (cx + 3.0, cy - 3.0, K.MIN_H), '31,5 m', a, side=1)


# ---------- 12: Kuzey Afrika ve Endülüs minarelerine örnek ----------
def s_influence(t, dur):
    p = ease(t / max(dur, 1e-6))
    center = (lerp(6.0, 2.5, p), lerp(36.0, 35.8, p))
    deg = lerp(17.0, 21.0, p)
    tk = cue('s_influence', 'kuzey', 0.2)
    te = cue('s_influence', 'endulus', 1.4)

    def draws(d, S):
        _dot(d, S(*KAY), 1.0, big=True)
        x, y = S(*KAY)
        _tower(d, (x + 4 * Z, y - 20 * Z), 1.0, 1.3)
        S12._label(d, (x + 30 * Z, y + 64 * Z), 'Kayrevan', 1.0, 44, col=INK8)
        for (tt, dest, lab, lp) in ((tk, (-3.5, 32.6), 'Kuzey Afrika', (-2.5, 31.0)), (te, (-4.6, 38.2), 'Endülüs', (-4.4, 39.9))):
            pr = ease((t - tt + 0.1) / 1.0)
            _arrow(d, S(KAY[0] - 0.6, KAY[1] + 0.1), S(*dest), pr, bend=-0.18 if lab == 'Endülüs' else 0.12)
            a = fade(t, tt + 0.6, 0.4)
            _tower(d, S(*dest), a, 1.1)
            S12._label(d, S(*lp), lab, a, 54, col=(110, 70, 40))
    return map_frame(center, deg, draws)


# ---------- 13: harim: on yedi nef (kesit: çatısız kuşbakışı) ----------
def s_hall(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(70.0, 64.0, p), lerp(-20.0, -23.0, p), lerp(84.0, 80.0, p)), (lerp(2.0, 0.0, p), lerp(-22.0, -23.0, p), 0.0), 56, W, H)
    sun, light = light_day(150, 60)
    base = K.outer_walls(1.0) + K.porticoes(1.0)
    base += [K.wellhead(cam, x, y) for (x, y) in K.WELLS] + [K.sundial()]
    base += K.city(cam, far=420.0)
    objs = K.interior(cam, rng_far=95.0, shine=-9.0, minber=True, ceil=False, facade=False) + base
    f = render(cam, kay_bd('day'), light, FOG_DAY, objs, sun, 0.22)
    # açılış: çatı ve kubbeler erir, içerisi görünür (kesit)
    ar = 1.0 - ease((t - 0.05) / 0.7)
    if ar > 0.01:
        roof = K.hall_roof(1.0) + K.dome_block(cam, K.DOME_M, 4.0, 13.8, 3.5, 15.6, 3.5, 3.4, nrib=16)
        roof += K.dome_block(cam, K.DOME_B, 3.4, 13.0, 2.9, 14.4, 2.9, 2.9, nrib=14)
        fr = render(cam, kay_bd('day'), light, FOG_DAY, base + roof, sun, 0.22)
        f = f * (1 - ar) + fr * ar
    tn = cue('s_hall', 'onyedi', 0.8)
    tags = []
    pts = sorted([scr(cam, (x, -3.0, 1.0)) for x in K.NAVE_CX], key=lambda q: q[1])
    for k, (xx, yy, z) in enumerate(pts):
        a = fade(t, tn - 0.15 + 0.07 * k, 0.25)
        if a > 0 and z > 1 and 0 < yy < H:
            tags.append((xx, yy, str(k + 1), a, 30))
    return tag_on(f, tags)


# ---------- 14: mihrap: sarı tonlu, parıltılı çiniler ----------
def s_mihrab(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(1.0, 0.4, p), K.YQ + lerp(14.0, 11.5, p), lerp(1.7, 1.8, p)), (lerp(-0.4, -0.2, p), K.YQ, lerp(4.4, 4.6, p)), 56, W, H)
    shine = lerp(-1.0, 9.5, _cl(t / max(dur, 1e-6)))
    pts = [((0.0, K.YQ + 3.0, 5.0), (0.55, 0.44, 0.26), 9.0), ((0.0, K.YQ + 8.0, 6.5), (0.40, 0.32, 0.18), 10.0)]
    objs = K.interior(cam, rng_far=30.0, shine=shine)
    f = in_render(cam, objs, in_light(pts, warm=1.05))
    # çinilerde parıltı noktaları
    rng = np.random.default_rng(int(t * 30) // 4)
    items = []
    for k in range(7):
        u = rng.uniform(-2.5, 2.5)
        v = rng.uniform(3.4, 8.4)
        if abs(u) < 1.6 and v < 6.2:
            continue
        items.append(((u, K.YQ + 0.05, v), 0.16, 0.5 * fade(t, 0.3, 0.5)))
    return glow_on(f, cam, items, col=(1.0, 0.94, 0.70))


# ---------- 15: avlu: su kuyuları ve güneş saati ----------
def s_court(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(-15.5, -14.5, p), lerp(53.0, 50.0, p), lerp(2.4, 2.8, p)), (lerp(-3.0, -3.5, p), lerp(8.0, 9.0, p), lerp(6.0, 5.0, p)), 58, W, H)
    sun, light = light_gold(310, 28)
    objs = world(cam, far=420.0, near=6.0)
    f = render(cam, kay_bd('gold'), light, FOG_GOLD, objs, sun, 0.28)
    tw = cue('s_court', 'kuyu', 0.4)
    ts = cue('s_court', 'gunes', 1.4)
    tags = []
    wx_, wy_ = K.WELLS[2]
    x, y, z = scr(cam, (wx_, wy_, 0.8))
    if z > 1:
        tags.append((x, y - 70, 'su kuyusu', fade(t, tw, 0.4), 40))
    x, y, z = scr(cam, (K.SUNDIAL[0], K.SUNDIAL[1], 2.8))
    if z > 1:
        tags.append((x, y - 50, 'güneş saati', fade(t, ts, 0.4), 40))
    f = glow_on(f, cam, [((K.SUNDIAL[0], K.SUNDIAL[1], 2.0), 1.4, 0.5 * fade(t, ts, 0.4)),
                         ((wx_, wy_, 0.9), 1.2, 0.45 * fade(t, tw, 0.4))], col=(1.0, 0.86, 0.56))
    return tag_on(f, tags)


# ---------- 16: ilim şehri: Endülüs'ten ve Sicilya'dan öğrenciler ----------
def s_learning(t, dur):
    p = ease(t / max(dur, 1e-6))
    center = (lerp(4.4, 4.8, p), lerp(37.0, 36.8, p))
    deg = lerp(26.0, 24.0, p)
    te = cue('s_learning', 'endulus', 0.6)
    ts = cue('s_learning', 'sicilya', 1.4)

    def draws(d, S):
        a0 = fade(t, 0.0, 0.3)
        x, y = S(*KAY)
        _dot(d, (x, y), a0, big=True)
        S12._label(d, (x, y + 56 * Z), 'Kayrevan', a0, 46, col=INK8)
        for (tt, src, lab, lp, bend) in ((te, (-4.78, 37.88), 'Endülüs', (-4.4, 39.6), 0.16), (ts, (14.2, 37.5), 'Sicilya', (14.0, 38.9), -0.25)):
            a = fade(t, tt, 0.35)
            _dot(d, S(*src), a)
            S12._label(d, S(*lp), lab, a, 54, col=(110, 70, 40))
            pr = ease((t - tt - 0.1) / 1.0)
            _arrow(d, S(*src), S(KAY[0] + (-0.3 if lab == 'Endülüs' else 0.25), KAY[1] + 0.3), pr, col=(60, 96, 120), bend=bend)
    return map_frame(center, deg, draws)


# ---------- 17: soru: gün batımı, ışıkları yanan cami ----------
def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(346, 352, p), lerp(132, 120, p), lerp(30, 26, p), (0.0, 30.0, 12.0), 50)
    sun, light = light_gold(292, 16)
    objs = world(cam, far=520.0, near=0.0, lit=0.6)
    f = render(cam, kay_bd('gold'), light, FOG_GOLD, objs, sun, 0.2)
    return glow_on(f, cam, K.glow_points(0.6), col=(1.0, 0.82, 0.50))


SCENES = {'s_hook': s_hook, 's_map': s_map, 's_name': s_name, 's_camp': s_camp, 's_found': s_found, 's_rebuild': s_rebuild,
          's_mihrab0': s_mihrab0, 's_836': s_836, 's_fortress': s_fortress, 's_minaret': s_minaret, 's_tiers': s_tiers,
          's_influence': s_influence, 's_hall': s_hall, 's_mihrab': s_mihrab, 's_court': s_court, 's_learning': s_learning,
          's_question': s_question}
