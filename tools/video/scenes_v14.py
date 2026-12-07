# 14 Selimiye Camii Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Kişi çizilmez (Mimar Sinan, II. Selim, Dâvud Ağa, cemaat yok): yalnız yapı, kesit, ışık ve renkli izler; "üç kişi" üç ışık
# noktasıyla gösterilir. Yazı ve yazı taklidi yok.
# Bilgi: TDV İslâm Ansiklopedisi "Selimiye Camii ve Külliyesi", "Sinan", "Selim II".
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
from sb.geo import Light, Painter, nrm  # noqa: E402
from sb import selimiye as SE  # noqa: E402
from sb import suleymaniye as SL  # noqa: E402
from sb import sultanahmet as SA  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
V14 = os.path.join(S1.WORK, 'v14')
try:
    TIM = json.load(open(os.path.join(V14, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
line_glow = S12.line_glow

FOG_DAY = (np.array([0.92, 0.91, 0.87]), (300.0, 1500.0))
FOG_MORN = (np.array([0.95, 0.90, 0.82]), (300.0, 1400.0))
FOG_GOLD = (np.array([0.98, 0.88, 0.74]), (280.0, 1300.0))
FOG_DUSK = (np.array([0.74, 0.58, 0.56]), (280.0, 1300.0))
FOG_FAR = (np.array([0.90, 0.89, 0.86]), (900.0, 2600.0))
GROUND = SE.ground()
SUL_AT = (-100.0, 16.0)       # karşılaştırma sahnelerinde Süleymaniye'nin konumu (temsilî yan yana)


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


# ---------- gökyüzü: Edirne ovası, ufukta çok alçak tepeler ----------
def _edr_paint(Wb, Hb, hy, stops, cloud, ridge_cols, sun, seed):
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
    r1 = PT.ridge_mask(Hb, Wb, hy + 22, 40, seed + 5, rough=0.35, peaks=1.3)
    r2 = PT.ridge_mask(Hb, Wb, hy + 30, 18, seed + 9, rough=0.4, peaks=2.0)
    PT.wash(c, r1, far, density=0.85, edge=0.4, seed=seed + 3)
    PT.wash(c, r2, near, density=0.9, edge=0.45, seed=seed + 4)
    return c


_BDS = {
    'day': ([(0, (0.42, 0.60, 0.82)), (0.4, (0.70, 0.80, 0.88)), (0.53, (0.93, 0.92, 0.86)), (0.56, (0.94, 0.92, 0.86)), (1, (0.60, 0.60, 0.48))],
            (0.26, (0.99, 0.98, 0.96), 0.5), ((0.72, 0.76, 0.76), (0.62, 0.68, 0.58)), None, 1401),
    'morning': ([(0, (0.44, 0.56, 0.78)), (0.38, (0.76, 0.78, 0.84)), (0.52, (0.98, 0.90, 0.78)), (0.56, (0.98, 0.91, 0.80)), (1, (0.60, 0.56, 0.46))],
                (0.22, (1.0, 0.95, 0.90), 0.45), ((0.76, 0.74, 0.74), (0.64, 0.66, 0.58)), (0.62, 0.53, (1.0, 0.86, 0.62)), 1403),
    'gold': ([(0, (0.40, 0.48, 0.70)), (0.36, (0.82, 0.70, 0.64)), (0.5, (0.99, 0.80, 0.56)), (0.56, (1.0, 0.86, 0.62)), (1, (0.52, 0.46, 0.36))],
             (0.2, (1.0, 0.86, 0.74), 0.4), ((0.78, 0.66, 0.58), (0.64, 0.56, 0.44)), (0.30, 0.54, (1.0, 0.78, 0.48)), 1405),
    'dusk': ([(0, (0.18, 0.22, 0.42)), (0.32, (0.44, 0.36, 0.54)), (0.5, (0.94, 0.56, 0.42)), (0.56, (0.99, 0.70, 0.48)), (1, (0.30, 0.26, 0.26))],
             (0.24, (0.90, 0.56, 0.52), 0.5), ((0.66, 0.52, 0.54), (0.56, 0.46, 0.48)), None, 1407),
    'night': ([(0, (0.04, 0.06, 0.15)), (0.4, (0.09, 0.12, 0.25)), (0.53, (0.22, 0.22, 0.36)), (0.56, (0.26, 0.24, 0.35)), (1, (0.08, 0.08, 0.11))],
              None, ((0.15, 0.16, 0.22), (0.11, 0.12, 0.16)), None, 1409),
}
_EBD = {}


def edr_bd(kind):
    if kind not in _EBD:
        stops, cloud, ridge, sun, seed = _BDS[kind]
        Wb, Hb = int(W * 2.4), int(H * 1.5)
        hy = int(Hb * 0.56)
        c = S1.cached_arr('bd_edr_' + kind, lambda: _edr_paint(Wb, Hb, hy, stops, cloud, ridge, sun, seed))
        _EBD[kind] = PT.Backdrop(c, hy, 0.0)
    return _EBD[kind]


def light_day():
    sun = nrm((0.45, -0.60, 0.66))
    return sun, Light(sun=sun, sun_col=(1.10, 1.0, 0.88), sky=(0.44, 0.48, 0.58), gnd=(0.38, 0.38, 0.32))


def light_morning():
    sun = nrm((0.86, -0.20, 0.40))
    return sun, Light(sun=sun, sun_col=(1.16, 1.0, 0.82), sky=(0.46, 0.48, 0.58), gnd=(0.40, 0.37, 0.31))


def light_gold():
    sun = nrm((-0.80, -0.38, 0.30))
    return sun, Light(sun=sun, sun_col=(1.22, 0.94, 0.66), sky=(0.42, 0.44, 0.54), gnd=(0.40, 0.35, 0.29))


def light_dusk(lit=0.0, extra=()):
    sun = nrm((-0.90, 0.08, 0.15))
    pts = list(extra)
    if lit > 0:
        pts.append(((0.0, 0.0, 12.0), (0.55 * lit, 0.42 * lit, 0.24 * lit), 60.0))
        pts.append(((0.0, 44.0, 6.0), (0.45 * lit, 0.34 * lit, 0.20 * lit), 40.0))
    return sun, Light(sun=sun, sun_col=(1.0, 0.62, 0.44), sky=(0.34, 0.33, 0.46), gnd=(0.30, 0.25, 0.24), points=pts)


def cut_light():
    sun = nrm((0.30, -0.55, 0.78))
    return sun, Light(sun=sun, sun_col=(1.06, 0.98, 0.86), sky=(0.50, 0.50, 0.56), gnd=(0.42, 0.38, 0.32))


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0, ground=None):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([ground or GROUND]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def scr(cam, p):
    xy, z = cam.proj(np.array([p], float))
    return float(xy[0][0]), float(xy[0][1]), float(z[0])


def world(cam, stage=1.0, lit=0.0, kul=True, davud=1.0, city=True, far=650.0, mgrow=None, ghost=None, avoid=None):
    objs = SE.mosque(cam, stage=stage, lit=lit, mgrow=mgrow, ghost=ghost)
    if kul:
        objs += SE.kulliye(cam, lit=lit, davud=davud)
    if city:
        objs += SE.city(cam, far=far, avoid=avoid)
    return objs


def suleymaniye(cam, lit=0.0):
    return SA.place(lambda c: SL.mosque(c, lit=lit), cam, SUL_AT, 0.0)


def pair_world(cam, lit=0.0):
    """Karşılaştırma: Süleymaniye (solda) ve Selimiye (sağda) aynı ölçekte yan yana (temsilî)."""
    av = [(SUL_AT[0] - 70, SUL_AT[0] + 70, SUL_AT[1] - 60, SUL_AT[1] + 110), (-200.0, 60.0, -300.0, -60.0)]
    return SE.mosque(cam, lit=lit) + SE.city(cam, far=520.0, avoid=av) + suleymaniye(cam, lit)


# ---------- 1: kanca: altın ışıkta aşağıdan ----------
def s_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(207, 214, p), lerp(132, 112, p), lerp(3.5, 8.0, p), (0.0, -2.0, lerp(27.0, 30.0, p)), 50)
    sun, light = light_gold()
    objs = SE.mosque(cam) + SE.city(cam, far=420.0, near=70.0)
    f = render(cam, edr_bd('gold'), light, FOG_GOLD, objs, sun, 0.25)
    tk = cue('s_hook', 'seksen', 2.2)
    return glow_on(f, cam, [((0.0, 0.0, SE.APEX + 1.0), 6.0, 0.6 * fade(t, tk - 0.2, 0.5))], col=(1.0, 0.84, 0.52))


# ---------- 2: Edirne'de külliye (sabah, kuşbakışı) ----------
def s_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(138, 150, p), lerp(390, 340, p), lerp(176, 150, p), (0.0, 12.0, 6.0), 46)
    sun, light = light_morning()
    return render(cam, edr_bd('morning'), light, FOG_MORN, world(cam, far=700.0), sun, 0.2)


# ---------- 3: 1568-1574: yapı yükselir ----------
def s_build(t, dur):
    p = ease(t / max(dur, 1e-6))
    t0 = cue('s_build', 'y1568', 0.9) - 0.4
    t1 = cue('s_build', 'insa', 3.9) + 0.3
    st = _cl((t - t0) / max(0.5, t1 - t0))
    cam = S3.cam_at(lerp(222, 232, p), lerp(205, 185, p), lerp(112, 100, p), (0.0, 14.0, 12.0), 46)
    sun, light = light_day()
    f = render(cam, edr_bd('day'), light, FOG_DAY, world(cam, stage=st, davud=0.0, far=560.0), sun, 0.2)
    year = 1568 + int(round(6 * st))
    a = fade(t, t0, 0.3) * (1 - fade(t, dur - 0.45, 0.3))
    return tag_on(f, [(W * 0.5, H * 0.82, str(year), a, 46)])


def _cl(x):
    return max(0.0, min(1.0, x))


# ---------- 4: "kalfalık eserim": Süleymaniye'den Selimiye'ye kaydırma ----------
def s_kalfa(t, dur):
    tk = cue('s_kalfa', 'en', 3.0)
    q = ease((t - (tk - 1.1)) / 1.6)
    tx = lerp(SUL_AT[0], 0.0, q)
    ty = lerp(SUL_AT[1] + 4.0, 6.0, q)
    cam = S3.cam_at(lerp(196, 188, q), lerp(178, 168, q), 34.0, (tx, ty, 30.0), 48)
    sun, light = light_day()
    f = render(cam, edr_bd('day'), light, FOG_DAY, pair_world(cam), sun, 0.2)
    x1, y1, z1 = scr(cam, (SUL_AT[0], SUL_AT[1] - 40.0, 0.0))
    x2, y2, z2 = scr(cam, (0.0, -32.0, 0.0))
    tags = []
    if z1 > 1:
        tags.append((x1, min(y1 + 40, H * 0.9), 'Süleymaniye · İstanbul', 1.0 - q, 40))
    if z2 > 1:
        tags.append((x2, min(y2 + 40, H * 0.9), 'Selimiye · Edirne', fade(t, tk - 0.3, 0.5), 40))
    ts = cue('s_kalfa', 'selimiye', 3.9)
    f = glow_on(f, cam, [((0.0, 0.0, SE.APEX), 8.0, 0.7 * fade(t, ts - 0.2, 0.4) * math.exp(-max(0.0, t - ts) / 1.6))])
    return tag_on(f, tags)


# ---------- 5: ovadan uzak görünüş: önce minareler, sonra kubbe ----------
_RP = np.random.default_rng(1574)
HEDGE_X = 1320.0   # kameradan ≈ 870 m: kubbeyi başta saklayacak kadar yüksek, kadrajı doldurmayacak kadar uzak
# Kavaklar iki sıra (dar ve uzun taç), önde alçak çalı şeridi. Yuvarlak ağaç telefotoda kadrajın yarısını kaplıyordu.
KAVAK = [(HEDGE_X + (3.0 if i % 2 else -2.5) + _RP.uniform(-0.8, 0.8), -205.0 + 1.35 * i + _RP.uniform(-0.3, 0.3),
          _RP.uniform(19.5, 24.5), i) for i in range(110)]
CALI = [(HEDGE_X + 8.0 + _RP.uniform(-1.2, 1.2), -205.0 + 3.1 * i + _RP.uniform(-0.6, 0.6), _RP.uniform(6.5, 8.5), 300 + i) for i in range(48)]


def kavak(cam, x, y, h, seed=0):
    """Kavak: kısa gövde, dar ve uzun yarım elips taç."""
    from sb.geo import Obj
    from sb.models import cylinder, dome
    g = np.array([0.33, 0.46, 0.24]) * (0.86 + 0.28 * ((seed * 37) % 10) / 10.0)
    R = 1.5 + 0.25 * ((seed * 13) % 5) / 4.0
    return Obj([cylinder(cam, (x, y, 0), 0.24, 0, 2.4, np.array([0.40, 0.32, 0.24]), inkw=0.4),
                dome(cam, (x, y, 1.6), R, g, hr=(h - 1.6) / R, point=0.0)], closed=False, sort=False, anchor=(x, y, h / 2), layer=6)


def hedge(cam):
    """Ova kenarında ağaç perdesi: iki sıra kavak, önde çalı şeridi (hepsi yapının önünde çizilir)."""
    trees = [kavak(cam, x, y, h, sd) for (x, y, h, sd) in KAVAK]
    for (x, y, h, sd) in CALI:
        o = SE.round_tree(cam, x, y, h, sd)
        o.layer = 6
        trees.append(o)
    trees.sort(key=lambda o: -cam.depth(o.anchor))
    return trees


def s_plain(t, dur):
    tk = cue('s_plain', 'kubbe', 5.6)
    tm = cue('s_plain', 'minare', 4.1)
    rise = ease((t - (tk - 1.1)) / 1.4)
    hgt = lerp(1.9, 27.0, rise)
    cam = S3.cam_at(lerp(95.0, 96.5, t / max(dur, 1e-6)), 2200.0, hgt, (0.0, 14.0, lerp(36.0, 30.0, rise)), 3.7)
    sun, light = light_morning()
    objs = world(cam, kul=True, far=2400.0) + hedge(cam)
    f = render(cam, edr_bd('morning'), light, FOG_FAR, objs, sun, 0.0)
    am = fade(t, tm - 0.15, 0.4) * (1 - 0.5 * fade(t, tk + 0.6, 0.6))
    f = glow_on(f, cam, [((mx, my, 64.0), 9.0, 0.75 * am) for (mx, my) in SE.MINS])
    ak = fade(t, tk - 0.1, 0.4)
    return glow_on(f, cam, [((0.0, 0.0, SE.APEX - 4.0), 16.0, 0.7 * ak)], col=(1.0, 0.84, 0.52))


def ring_glow(f, cam, c, R, z, a, width=10, n=40):
    pts = [(c[0] + R * math.cos(2 * math.pi * k / n), c[1] + R * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)]
    return line_glow(f, cam, pts, a, width=width)


def dome_wire(f, cam, a, col=(255, 246, 222)):
    """Saydam kubbenin enlem ve boylam çizgileri (2B katman)."""
    if a <= 0.01:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    R, z0, rise = SE.R_DOME, SE.Z_RING, SE.APEX - SE.Z_RING
    curves = []
    for la in np.linspace(0, math.pi / 2, 6)[:-1]:
        curves.append([(R * math.cos(la) * math.cos(b), R * math.cos(la) * math.sin(b), z0 + rise * math.sin(la)) for b in np.linspace(0, 2 * math.pi, 49)])
    for b in np.linspace(0, 2 * math.pi, 13)[:-1]:
        curves.append([(R * math.cos(la) * math.cos(b), R * math.cos(la) * math.sin(b), z0 + rise * math.sin(la)) for la in np.linspace(0, math.pi / 2, 13)])
    for cv in curves:
        xy, z = cam.proj(np.array(cv, float))
        pts = [tuple(q) for q, zz in zip(xy, z) if zz > 0.5]
        if len(pts) > 1:
            d.line(pts, fill=col + (int(170 * a),), width=3, joint='curve')
    im.alpha_composite(lay)
    return to_f(im)


# ---------- 6: kesit: sekiz ayak, çap ve yükseklik ----------
def cut_cam(t, dur, bear=(184, 194), dist=(118, 104), hgt=(84, 78), tgt=(0.0, -2.0, 12.0), fov=44):
    p = ease(t / max(dur, 1e-6))
    return S3.cam_at(lerp(*bear, p), lerp(*dist, p), lerp(*hgt, p), tgt, fov)


def s_dome(t, dur):
    cam = cut_cam(t, dur)
    sun, light = cut_light()
    ts = cue('s_dome', 'sekiz', 0.75)
    hl = {k: 0.8 * fade(t, ts + 0.09 * k, 0.25) for k in range(8)}
    f = render(cam, edr_bd('day'), light, FOG_DAY, SE.cutaway(cam, pier_hl=hl) + SE.minarets(cam) + SE.kulliye(cam) + SE.city(cam, far=500.0), sun, 0.15)
    if t < 1.05:
        e = ease((t - 0.15) / 0.8)
        if e < 1:
            f0 = render(cam, edr_bd('day'), light, FOG_DAY, world(cam, far=500.0), sun, 0.15)
            f = f0 * (1 - e) + f * e
    f = glow_on(f, cam, [((px, py, SE.PIER_TOP), 3.6, 0.85 * fade(t, ts + 0.09 * k, 0.25)) for k, (px, py) in enumerate(SE.PIERS)])
    f = dome_wire(f, cam, fade(t, 0.5, 0.6))
    tc = cue('s_dome', 'cap', 2.1)
    ty = cue('s_dome', 'yuk', 3.9)
    f = line_glow(f, cam, [(-SE.R_DOME, 0.0, SE.Z_RING), (SE.R_DOME, 0.0, SE.Z_RING)], fade(t, tc - 0.1, 0.35), width=14)
    return line_glow(f, cam, [(0.0, 0.0, 0.2), (0.0, 0.0, SE.APEX)], fade(t, ty - 0.1, 0.35), width=14)


# ---------- 7: yukarıdan: altı serbest ayak, tek mekân ----------
def s_space(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(196, 186, p), lerp(52, 40, p), lerp(108, 116, p), (0.0, -2.0, 0.0), 50)
    sun, light = cut_light()
    ta = cue('s_space', 'alti', 0.75)
    tt = cue('s_space', 'tek', 3.5)
    hl = {k: 0.9 * fade(t, ta + 0.08 * i, 0.25) for i, k in enumerate(SE.FREE)}
    fg = fade(t, tt - 0.1, 0.6)
    da = lerp(0.20, 0.05, ease(t / 0.9))
    objs = SE.cutaway(cam, dome_a=da, pier_hl=hl, floor_glow=0.6 * fg, court=True) + SE.kulliye(cam) + SE.city(cam, far=420.0)
    f = render(cam, edr_bd('day'), light, FOG_DAY, objs, sun, 0.12)
    f = dome_wire(f, cam, 0.6 * (1 - ease(t / 0.9)))
    for i, k in enumerate(SE.FREE):
        f = ring_glow(f, cam, SE.PIERS[k], SE.PIER_R * 1.5, SE.PIER_TOP + 0.3, fade(t, ta + 0.08 * i, 0.25), width=9)
    xs, ys, zs = scr(cam, (0.0, -27.0, 0.0))
    tags = [(xs, ys + 36, 'mihrap', fade(t, ta + 0.6, 0.4), 34)] if zs > 1 else []
    if fg > 0.01:
        im = to_im(f)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        x0, x1, y0, y1 = SE.HALL
        pts, _ = cam.proj(np.array([(x0 + 1.6, y0 + 1.6, 0.1), (x1 - 1.6, y0 + 1.6, 0.1), (x1 - 1.6, y1 - 1.6, 0.1), (x0 + 1.6, y1 - 1.6, 0.1)], float))
        d.polygon([tuple(q) for q in pts], outline=(255, 214, 120, int(220 * fg)), width=6)
        im.alpha_composite(lay)
        f = to_f(im)
    return tag_on(f, tags)


# ---------- 8: dört minare harimin köşelerinde; 70,89 m, üç şerefe ----------
def s_minarets(t, dur):
    th = cue('s_minarets', 'her', 3.9)
    q = ease((t - (th - 0.9)) / 2.0)
    p = ease(t / max(dur, 1e-6))
    bear = lerp(lerp(136, 142, p), 128, q)
    dist = lerp(240, 64, q)
    hgt = lerp(150, 26, q)
    tgt = (lerp(0.0, SE.MINS[1][0], q), lerp(-2.0, SE.MINS[1][1], q), lerp(16.0, 46.0, q))
    cam = S3.cam_at(bear, dist, hgt, tgt, lerp(46, 50, q))
    sun, light = light_day()
    f = render(cam, edr_bd('day'), light, FOG_DAY, world(cam, far=560.0), sun, 0.2)
    tk = cue('s_minarets', 'kose', 2.5)
    ti = cue('s_minarets', 'ilk', 1.0)
    ah = fade(t, ti, 0.4) * (1 - fade(t, th - 0.2, 0.5))
    x0, x1, y0, y1 = SE.HALL
    f = line_glow(f, cam, [(x0, y0, 20.3), (x1, y0, 20.3), (x1, y1, 20.3), (x0, y1, 20.3), (x0, y0, 20.3)], 0.8 * ah, width=10)
    ak = fade(t, tk - 0.1, 0.3) * (1 - fade(t, th - 0.2, 0.5))
    for (mx, my) in SE.MINS:
        f = ring_glow(f, cam, (mx, my), 4.2, 20.6, ak, width=11)
    tsf = cue('s_minarets', 'seref', 6.9)
    for i, bp in enumerate(SE.balcony_points(1)):
        f = ring_glow(f, cam, bp[:2], 3.2, bp[2] - 0.2, fade(t, tsf - 0.5 + 0.18 * i, 0.25), width=9, n=32)
    return f


# ---------- 9: üç ayrı merdiven (kuzeydoğu minaresi, saydam gövde) ----------
HELIX_COLS = [(255, 196, 70), (236, 96, 72), (80, 196, 210)]
HELIX_END = (SE.BAL[2], SE.BAL[1], SE.BAL[2])     # 1. en üst şerefeye, 2. alt ve orta şerefelere, 3. bütün şerefelere
DOT_END = (SE.BAL[2], SE.BAL[1], SE.BAL[0])       # üç ışık üç ayrı şerefeye
HX_R = 1.15
HX_PITCH = 7.2


def helix_pt(k, z):
    mx, my = SE.MINS[3]
    a = 2 * math.pi * k / 3 + 2 * math.pi * (z - 21.0) / HX_PITCH
    return (mx + HX_R * math.cos(a), my + HX_R * math.sin(a), z)


def _helix_draw(f, cam, k, z_to, a):
    if a <= 0.01 or z_to <= 21.2:
        return f
    zs = np.linspace(21.0, z_to, max(8, int((z_to - 21.0) * 6)))
    P = np.array([helix_pt(k, z) for z in zs])
    mx, my = SE.MINS[3]
    ax = cam.depth(np.column_stack([np.full(len(zs), mx), np.full(len(zs), my), zs]))
    front = cam.depth(P) < ax
    col = HELIX_COLS[k]
    runs, cur, cf = [], [P[0]], bool(front[0])
    for i in range(1, len(P)):
        cur.append(P[i])
        if bool(front[i]) != cf:
            runs.append((cf, cur)); cur = [P[i]]; cf = bool(front[i])
    runs.append((cf, cur))
    for (fr, pts) in runs:
        if not fr and len(pts) > 1:
            f = line_glow(f, cam, pts, a * 0.35, width=9, col=col)
    for (fr, pts) in runs:
        if fr and len(pts) > 1:
            f = line_glow(f, cam, pts, a, width=11, col=col)
    return f


def s_stairs(t, dur):
    p = ease(t / max(dur, 1e-6))
    mx, my = SE.MINS[3]
    cam = S3.cam_at(lerp(54, 66, p), lerp(34, 30, p), lerp(40, 44, p), (mx, my, lerp(41.0, 44.0, p)), 52)
    sun, light = light_day()
    tg = cue('s_stairs', 'uc', 1.8) - 0.6
    gh = fade(t, tg, 0.6)
    f = render(cam, edr_bd('day'), light, FOG_DAY, world(cam, far=420.0, ghost={3: gh}), sun, 0.15)
    tm = cue('s_stairs', 'merdiven', 2.3)
    tk = cue('s_stairs', 'kisi', 3.5)
    tc = cue('s_stairs', 'cik', 5.9)
    for k in range(3):
        zt = 21.0 + (HELIX_END[k] - 21.0) * ease((t - (tm - 0.6 + 0.15 * k)) / 1.3)
        f = _helix_draw(f, cam, k, zt, gh)
    items = []
    for k in range(3):
        s = ease((t - tk) / max(0.8, tc + 0.4 - tk))
        if t > tk - 0.2:
            z = 21.0 + (DOT_END[k] - 21.0 + 0.6) * s
            items.append((helix_pt(k, z), 1.2, 0.95))
    for k, (pt, r, a) in enumerate(items):
        c = np.array(HELIX_COLS[k], np.float32) / 255.0
        f = glow_on(f, cam, [(pt, r, a)], col=tuple(c))
    for k in range(3):
        arr = fade(t, tc + 0.35, 0.3)
        if arr > 0:
            c = np.array(HELIX_COLS[k], np.float32) / 255.0
            f = glow_on(f, cam, [((mx, my, DOT_END[k] + 0.6), 3.4, 0.75 * arr)], col=tuple(c))
    return f


# ---------- 10: 1574 ve Dâvud Ağa: akşam; arasta, dua kubbesi, mektep ----------
_RW = np.random.default_rng(1575)
WEST_TOWN = []   # arastanın batısındaki sık çarşı dokusu (yalnız bu sahnede; rastgele evlerin yerine)
for _i in range(7):
    for _j in range(21):
        _x, _y = -214.0 + 17.0 * _i + _RW.uniform(-2, 2), -140.0 + 15.2 * _j + _RW.uniform(-2, 2)
        _u = _RW.uniform()
        if math.hypot(_x - SE.MEKTEP[0], _y - SE.MEKTEP[1]) < 20.0:
            continue
        if _u < 0.82:
            WEST_TOWN.append(('h', _x, _y, _RW.uniform(9, 13), _RW.uniform(8, 11), _RW.uniform(6, 10), _RW.uniform(-8, 8), int(_RW.integers(0, 1000))))
        elif _u < 0.94:
            WEST_TOWN.append(('t', _x, _y, _RW.uniform(10, 14), 0, 0, 0, int(_RW.integers(0, 1000))))


def west_town(cam, near=45.0):
    cp = cam.pos
    objs = []
    for (k, x, y, w, d, h, rot, sd) in WEST_TOWN:
        if math.hypot(x - cp[0], y - cp[1]) < near:
            continue
        if k == 'h':
            objs.append(SE.tiled_house(x, y, w, d, h, rot, SE.HOUSE_COLS[sd % 5], seed=sd))
        else:
            objs.append(SE.round_tree(cam, x, y, w, sd))
    return objs


def s_selim(t, dur):
    td = cue('s_selim', 'davud', 5.9)
    tkl = cue('s_selim', 'kulliye', 3.1)
    q = ease((t - (tkl - 0.4)) / 2.2)
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(lerp(304, 296, p), 238, q), lerp(200, 142, q), lerp(lerp(70, 64, p), 104, q),
                    (lerp(0.0, -78.0, q), lerp(12.0, 24.0, q), lerp(26.0, 4.0, q)), 46)
    dv = ease((t - (td - 0.5)) / 1.5)
    lit = 0.25 + 0.5 * p
    sun, light = light_dusk(lit)
    objs = SE.mosque(cam, lit=lit) + SE.kulliye(cam, lit=lit, davud=dv) + SE.city(cam, far=560.0, near=45.0, avoid=[(-222.0, -100.0, -150.0, 180.0)]) + west_town(cam)
    f = render(cam, edr_bd('dusk'), light, FOG_DUSK, objs, sun, 0.0)
    a = fade(t, td + 0.9, 0.4)
    mx, my = SE.MEKTEP
    return glow_on(f, cam, [((SE.DUA[0], SE.DUA[1], 14.0), 7.0, 0.7 * a), ((mx, my, 13.0), 6.0, 0.6 * a)], col=(1.0, 0.82, 0.50))


# ---------- 11: soru: akşam, iki cami yan yana ----------
def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(189, 186, p), lerp(252, 238, p), lerp(30, 27, p), ((SUL_AT[0]) / 2, 8.0, 30.0), 54)
    lit = 0.85
    sun, light = light_dusk(lit, extra=[((SUL_AT[0], SUL_AT[1], 12.0), (0.5, 0.38, 0.22), 60.0)])
    f = render(cam, edr_bd('dusk'), light, FOG_DUSK, pair_world(cam, lit=lit), sun, 0.0)
    f = glow_on(f, cam, [((0.0, 0.0, SE.APEX), 8.0, 0.45), ((SUL_AT[0], SUL_AT[1], 50.0), 8.0, 0.45)], col=(1.0, 0.82, 0.50))
    x1, y1, z1 = scr(cam, (SUL_AT[0], SUL_AT[1] - 40.0, 0.0))
    x2, y2, z2 = scr(cam, (0.0, -32.0, 0.0))
    tags = []
    if z1 > 1:
        tags.append((x1, min(y1 + 40, H * 0.86), 'Süleymaniye', fade(t, 0.3, 0.5), 40))
    if z2 > 1:
        tags.append((x2, min(y2 + 40, H * 0.86), 'Selimiye', fade(t, 0.5, 0.5), 40))
    return tag_on(f, tags)


SCENES = {'s_hook': s_hook, 's_name': s_name, 's_build': s_build, 's_kalfa': s_kalfa, 's_plain': s_plain, 's_dome': s_dome,
          's_space': s_space, 's_minarets': s_minarets, 's_stairs': s_stairs, 's_selim': s_selim, 's_question': s_question}
