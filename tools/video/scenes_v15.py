# 15 Ezher Camii Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Kişi çizilmez (Cevher es-Sıkıllî, Muiz, Gavri, Abdurrahman Kethüdâ, hocalar, öğrenciler, cemaat yok): ders halkası boş kürsü
# ve rahlelerle, öğrenciler ve "elli kavim" renkli ışık noktalarıyla gösterilir. Yazı ve yazı taklidi yok.
# Bilgi: TDV İslâm Ansiklopedisi "Ezher", "Câmiu'l-Ezher", "Cevher es-Sıkıllî", "Kahire".
import colorsys
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v03 as S3  # noqa: E402
import scenes_v06 as S6  # noqa: E402
import scenes_v12 as S12  # noqa: E402
from sb.geo import Cam, Light, Painter, nrm  # noqa: E402
from sb import ezher as EZ  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
V15 = os.path.join(S1.WORK, 'v15')
try:
    TIM = json.load(open(os.path.join(V15, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
line_glow = S12.line_glow
WARM = (1.0, 0.82, 0.50)

FOG_DAY = (np.array([0.93, 0.90, 0.84]), (300.0, 1500.0))
FOG_MORN = (np.array([0.96, 0.90, 0.80]), (300.0, 1400.0))
FOG_GOLD = (np.array([0.98, 0.87, 0.72]), (260.0, 1300.0))
FOG_DUSK = (np.array([0.86, 0.62, 0.50]), (200.0, 900.0))
FOG_HIGH = (np.array([0.93, 0.89, 0.81]), (900.0, 3400.0))
FOG_IN = (np.array([0.30, 0.23, 0.17]), (12.0, 70.0))
GROUND = EZ.ground()
GROUND_972 = EZ.ground(era=972)


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _cl(x):
    return max(0.0, min(1.0, x))


# ---------- gökyüzü: Kahire, doğuda alçak Mukattam sırtları, tozlu ufuk ----------
def _cai_paint(Wb, Hb, hy, stops, cloud, ridge_cols, sun, seed):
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
    far, near = ridge_cols
    r1 = PT.ridge_mask(Hb, Wb, hy + 14, 26, seed + 5, rough=0.2, peaks=0.8)
    r2 = PT.ridge_mask(Hb, Wb, hy + 24, 10, seed + 9, rough=0.3, peaks=1.4)
    PT.wash(c, r1, far, density=0.8, edge=0.4, seed=seed + 3)
    PT.wash(c, r2, near, density=0.85, edge=0.45, seed=seed + 4)
    return c


_BDS = {
    'day': ([(0, (0.46, 0.60, 0.80)), (0.4, (0.72, 0.79, 0.86)), (0.53, (0.94, 0.91, 0.84)), (0.56, (0.95, 0.91, 0.83)), (1, (0.66, 0.58, 0.46))],
            (0.14, (0.99, 0.97, 0.94), 0.35), ((0.82, 0.76, 0.68), (0.76, 0.68, 0.58)), None, 1501),
    'morning': ([(0, (0.46, 0.56, 0.76)), (0.38, (0.78, 0.78, 0.82)), (0.52, (0.99, 0.90, 0.76)), (0.56, (0.99, 0.91, 0.78)), (1, (0.64, 0.56, 0.44))],
                (0.14, (1.0, 0.95, 0.90), 0.32), ((0.84, 0.76, 0.68), (0.76, 0.68, 0.58)), (0.62, 0.53, (1.0, 0.86, 0.62)), 1503),
    'gold': ([(0, (0.40, 0.48, 0.70)), (0.36, (0.84, 0.70, 0.62)), (0.5, (0.99, 0.80, 0.54)), (0.56, (1.0, 0.86, 0.60)), (1, (0.56, 0.46, 0.34))],
             (0.14, (1.0, 0.86, 0.74), 0.3), ((0.86, 0.68, 0.54), (0.74, 0.58, 0.44)), (0.30, 0.54, (1.0, 0.78, 0.48)), 1505),
    'dusk': ([(0, (0.18, 0.22, 0.42)), (0.32, (0.46, 0.36, 0.52)), (0.5, (0.95, 0.58, 0.40)), (0.56, (0.99, 0.72, 0.46)), (1, (0.32, 0.26, 0.24))],
             (0.16, (0.90, 0.56, 0.52), 0.4), ((0.70, 0.52, 0.50), (0.60, 0.46, 0.44)), None, 1507),
}
_CBD = {}


def cai_bd(kind):
    if kind not in _CBD:
        stops, cloud, ridge, sun, seed = _BDS[kind]
        Wb, Hb = int(W * 2.4), int(H * 2.2)     # yukarı bakan çekimlerde gökyüzü yetsin
        hy = int(Hb * 0.56)
        c = S1.cached_arr('bd_cai2_' + kind, lambda: _cai_paint(Wb, Hb, hy, stops, cloud, ridge, sun, seed))
        _CBD[kind] = PT.Backdrop(c, hy, 0.0)
    return _CBD[kind]


def sun_vec(b, e):
    """Güneşin yönü: pusula açısı b (kameranın konumu gibi), yükseklik e (derece)."""
    r, el = math.radians(b), math.radians(e)
    return nrm((math.sin(r) * math.cos(el), math.cos(r) * math.cos(el), math.sin(el)))


def light_day(b=40, e=55):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.10, 1.0, 0.88), sky=(0.44, 0.48, 0.58), gnd=(0.40, 0.38, 0.32))


def light_morning(b=60, e=28):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.16, 1.0, 0.82), sky=(0.46, 0.48, 0.58), gnd=(0.42, 0.38, 0.31))


def light_gold(b=330, e=17):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.22, 0.94, 0.66), sky=(0.42, 0.44, 0.54), gnd=(0.42, 0.36, 0.29))


def light_dusk(b=300, e=8, lit=0.0, extra=()):
    sun = sun_vec(b, e)
    pts = list(extra)
    if lit > 0:
        pts.append(((0.0, 18.0, 6.0), (0.55 * lit, 0.42 * lit, 0.24 * lit), 50.0))
        pts.append(((-38.0, -8.0, 6.0), (0.45 * lit, 0.34 * lit, 0.20 * lit), 40.0))
    return sun, Light(sun=sun, sun_col=(1.0, 0.62, 0.44), sky=(0.34, 0.33, 0.46), gnd=(0.30, 0.25, 0.24), points=pts)


def in_light(points=(), warm=1.0, cool=0.0):
    """İç mekân: avludan gelen ışık (+y) ve kandiller; cool: ışığı soğutup karartır (cuma kılınmayan yıllar)."""
    k = 1.0 - 0.35 * cool
    sc = np.array([0.92, 0.78, 0.58]) * warm * k + np.array([0.0, 0.02, 0.05]) * cool
    return Light(sun=nrm((0.25, 0.75, 0.55)), sun_col=tuple(sc), sky=(0.40 * k, 0.34 * k, 0.28 * k + 0.03 * cool),
                 gnd=(0.25 * k, 0.20 * k, 0.15 * k), points=list(points))


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0, ground=None):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([ground or GROUND]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def in_render(cam, objs, light, fog=FOG_IN, bg=(0.16, 0.12, 0.09), lamps=()):
    pt = Painter(cam, ss=SS, bg=bg, ink_a=0.6)
    pt.fog = fog
    pt.draw(pt.order(objs), light)
    f = np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)
    if lamps:
        f = glow_on(f, cam, list(lamps), col=WARM)
    return f


def rays_on(f, cam, p, a, R=900.0, n=16, phase=0.0, col=(1.0, 0.92, 0.70)):
    """Bir noktadan yayılan yumuşak ışık hüzmeleri (2B, ekran karışımı)."""
    if a <= 0.01:
        return f
    xy, z = cam.proj(np.array([p], float))
    if z[0] < 0.3:
        return f
    x, y = xy[0]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - x, yy - y
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    st = (0.5 + 0.5 * np.cos(np.arctan2(dy, dx) * n + phase)) ** 3
    g = a * np.clip(0.5 * st * np.exp(-r / R) + 0.75 * np.exp(-(r / (0.22 * R)) ** 2), 0, 1)
    c = np.asarray(col, np.float32)
    return 1 - (1 - f) * (1 - g[..., None] * c[None, None] * 0.85)


def scr(cam, p):
    xy, z = cam.proj(np.array([p], float))
    return float(xy[0][0]), float(xy[0][1]), float(z[0])


def world(cam, era=2026, lit=0.0, far=650.0, near=0.0, avoid=None, **kw):
    return EZ.mosque(cam, era=era, lit=lit, **kw) + EZ.city(cam, far=far, near=near, avoid=avoid, lit=lit)


def ring_glow(f, cam, c, R, z, a, width=10, n=40, col=(255, 160, 40)):
    pts = [(c[0] + R * math.cos(2 * math.pi * k / n), c[1] + R * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)]
    return line_glow(f, cam, pts, a, width=width, col=col)


def rect_glow(f, cam, x0, x1, y0, y1, z, a, width=10, col=(255, 160, 40)):
    return line_glow(f, cam, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)], a, width=width, col=col)


# ---------- 972 Kahire'si: surun içinde seyrek yeni evler ----------
_X0, _X1, _Y0, _Y1 = EZ.CAIRO_WALL
T972 = [h for i, h in enumerate(EZ.HOUSES) if i % 3 == 0 and _X0 + 20 < h[0] < _X1 - 20 and _Y0 + 20 < h[1] < _Y1 - 20]


def wall_path(g, z):
    """Surun çevresi boyunca, büyümeye (0-1) göre çizilmiş kısım."""
    c = [(_X0, _Y0), (_X1, _Y0), (_X1, _Y1), (_X0, _Y1), (_X0, _Y0)]
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(c[:-1], c[1:])]
    tot, acc, pts = sum(L) * _cl(g), 0.0, [(c[0][0], c[0][1], z)]
    for (a, b), l in zip(zip(c[:-1], c[1:]), L):
        if tot <= acc:
            break
        f = min(1.0, (tot - acc) / l)
        for s in np.linspace(0, f, max(2, int(24 * f)))[1:]:
            pts.append((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, z))
        acc += l
    return pts


def town972(cam, near=0.0):
    from scenes_v01 import visible
    objs = []
    cp = cam.pos
    for (x, y, w, d, h, rot, seed) in T972:
        if math.hypot(x - cp[0], y - cp[1]) < near:
            continue
        if visible(cam, (x, y, h / 2), 320):
            objs.append(EZ.flat_house(x, y, w, d, h * 0.7, rot, EZ.HOUSE_COLS[seed % 5], seed))
    return objs


# ---------- 1: kanca: altın ışıkta minareler, Bâbülmüzeyyinîn önünden ----------
def s_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(4, 12, p), lerp(72, 62, p), lerp(2.2, 5.0, p), (0.0, 42.0, lerp(25.0, 28.0, p)), 62)
    sun, light = light_gold(330, 17)
    f = render(cam, cai_bd('gold'), light, FOG_GOLD, world(cam, far=480.0, near=22.0, avoid=[(-34.0, 34.0, 56.0, 240.0)]), sun, 0.25)
    tk = cue('s_hook', 'okul', 3.0)
    tops = EZ.minaret_tops()
    return glow_on(f, cam, [(tp, 4.5, 0.55 * fade(t, tk - 0.2 + 0.12 * i, 0.4)) for i, tp in enumerate(tops)], col=(1.0, 0.84, 0.52))


# ---------- 2: Kahire kurulur, ortasında Ezher (972) ----------
def s_found(t, dur):
    p = ease(t / max(dur, 1e-6))
    tz = cue('s_found', 'ezher', 0.7)
    tw = cue('s_found', 'sehri', 1.5)
    tf = cue('s_found', 'fatimi', 4.0)
    g = ease((t - 0.15) / max(1.5, tw + 1.6))
    q = ease((t - (tf - 0.3)) / max(1.0, dur - tf + 0.3))
    cx, cy = (_X0 + _X1) / 2, (_Y0 + _Y1) / 2
    tgt = (lerp(cx, 0.0, q), lerp(cy, 6.0, q), 0.0)
    cam = S3.cam_at(lerp(196, 204, p), lerp(1500, 300, q), lerp(1150, 210, q), tgt, 56)
    sun, light = light_morning(150, 38)
    objs = EZ.mosque(cam, era=972) + EZ.city_wall(g, h=14.0) + town972(cam)
    f = render(cam, cai_bd('morning'), light, FOG_HIGH, objs, sun, 0.15, ground=GROUND_972)
    f = line_glow(f, cam, wall_path(g, 17.0), 0.85 * fade(t, tw - 0.3, 0.3) * (1 - 0.7 * q), width=9)
    a = fade(t, tz - 0.1, 0.4) * (1 - 0.6 * fade(t, tw + 0.8, 0.6))
    f = glow_on(f, cam, [((0.0, 8.0, 6.0), 26.0, 0.8 * a)], col=(1.0, 0.84, 0.52))
    tags = []
    xk, yk, zk = scr(cam, (cx, _Y1 - 60.0, 0.0))
    if zk > 1:
        tags.append((xk, yk, 'Kahire', fade(t, tw + 0.4, 0.5) * (1 - fade(t, tf - 0.2, 0.4)), 44))
    xe, ye, ze = scr(cam, (0.0, 8.0, 0.0))
    if ze > 1:
        tags.append((xe, ye + 60, 'Ezher', fade(t, tz, 0.4) * (1 - fade(t, tw + 0.8, 0.5)) + fade(t, tf + 0.6, 0.5), 40))
    return tag_on(f, tags)


# ---------- 3: 972: ilk cuma; adı "çok parlak" ----------
def s_open(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(12, 18, p), lerp(178, 152, p), lerp(106, 86, p), (0.0, 4.0, 4.0), 50)
    sun, light = light_morning(70, 30)
    tc = cue('s_open', 'cuma', 1.9)
    tp = cue('s_open', 'parlak', 4.1)
    gp = fade(t, tp - 0.25, 0.5)
    objs = EZ.mosque(cam, era=972, glow_hall=0.7 * gp) + town972(cam)
    f = render(cam, cai_bd('morning'), light, FOG_MORN, objs, sun, 0.2, ground=GROUND_972)
    ac = fade(t, tc - 0.15, 0.4) * (1 - 0.6 * gp)
    f = glow_on(f, cam, [((0.0, EZ.Y_Q_F + 3.5, EZ.Z_TR + 3.0), 6.0, 0.85 * ac)], col=(1.0, 0.86, 0.56))
    return rays_on(f, cam, (0.0, 4.0, 8.0), 0.75 * gp, phase=0.6 * t)


# ---------- 4: 975: ilk dersler (tek halka, kandil ışığı) ----------
HALKA1 = ((-10.5, -12.0), (0.0, -1.0))


def _props(hk, layer=2):
    for o in hk:
        o.layer = layer
    return hk


def s_first(t, dur):
    p = ease(t / max(dur, 1e-6))
    pos = np.array([lerp(3.2, 1.4, p), lerp(-1.6, -3.2, p), 2.1])
    cam = Cam(pos, (-10.5, -15.6, 0.7), 52, W, H)
    tl = cue('s_first', 'ders', 1.4)
    g = ease((t - (tl - 0.7)) / 1.3)
    objs = EZ.interior(cam, k=0.0, rng_far=60.0)
    lamp = (HALKA1[0][0], HALKA1[0][1] - 3.25, 4.3)
    pts = []
    if g > 0:
        hk, _ = EZ.halka(HALKA1[0], face=HALKA1[1], n=8, R=1.5, grow=g, emit=0.12 * g)
        objs += _props(hk)
        pts = [(lamp, (0.9 * g, 0.62 * g, 0.30 * g), 9.0)]
    f = in_render(cam, objs, in_light(pts), lamps=[(lamp, 0.45, 0.85 * g), ((0.0, -27.0, 4.6), 0.4, 0.5)])
    return f


# ---------- 5: Memlük devri: her direğin dibinde bir kürsü, önünde halka ----------
HALKALAR = [((10.5, -12.0), (0.0, -1.0)), ((16.0, -18.0), (0.0, 1.0)), ((-10.5, -12.0), (0.0, -1.0)), ((-16.0, -18.0), (0.0, 1.0)),
            ((-21.5, -12.0), (0.0, -1.0)), ((21.5, -12.0), (0.0, -1.0))]


def s_ders(t, dur):
    p = ease(t / max(dur, 1e-6))
    pos = np.array([lerp(27.0, 23.0, p), -15.0, lerp(3.2, 2.8, p)])
    cam = Cam(pos, (-20.0, lerp(-15.8, -15.2, p), 0.4), 56, W, H)
    tk = cue('s_ders', 'hoca', 1.2)
    th = cue('s_ders', 'halka', 5.9)
    hl, pts, lamps = {}, [], []
    objs_p = []
    for i, (cxy, face) in enumerate(HALKALAR):
        a = fade(t, tk - 0.3 + 0.28 * i, 0.35)
        if a <= 0.01:
            continue
        g = ease((t - (th - 1.2 + 0.18 * i)) / 1.0)
        hk, c = EZ.halka(cxy, face=face, n=8, R=1.5, grow=g, emit=0.1 * a)
        objs_p += _props(hk)
        hl[cxy] = 0.8 * a * (1 - 0.6 * g)
        lp = (c[0], c[1], 4.2)
        lamps.append((lp, 0.4, 0.8 * a))
        if len(pts) < 4:
            pts.append((lp, (0.8 * a, 0.56 * a, 0.28 * a), 8.0))
    objs = EZ.interior(cam, k=0.0, rng_far=62.0, cols_hl=hl) + objs_p
    return in_render(cam, objs, in_light(pts), lamps=lamps)


# ---------- 6: Eyyûbîler: cuma kılınmaz; 1266: yeni minber, bir hafta sonra cuma ----------
def s_minber(t, dur):
    p = ease(t / max(dur, 1e-6))
    pos = np.array([lerp(2.6, 1.8, p), lerp(-9.0, -12.5, p), 2.3])
    cam = Cam(pos, (-1.3, EZ.Y_Q_F, lerp(3.4, 3.0, p)), 54, W, H)
    ty = cue('s_minber', 'y1266', 2.8)
    tc = cue('s_minber', 'cuma', 6.6)
    g = ease((t - (ty - 0.2)) / 1.6)
    wc = fade(t, tc - 0.4, 0.8)
    cool = 1.0 - wc
    objs = EZ.interior(cam, k=0.0, rng_far=50.0, lit=0.0)
    if g > 0:
        objs += EZ.minber(grow=g, emit=0.12 * (1 - g) + 0.1 * wc)
        objs += EZ.minber_cap(cam, grow=g)
    lamp = (0.0, EZ.Y_Q_F + 2.0, 5.0)
    pts = [(lamp, (0.9 * wc, 0.66 * wc, 0.34 * wc), 14.0)] if wc > 0.01 else []
    f = in_render(cam, objs, in_light(pts, cool=cool), fog=(np.array([0.30, 0.23, 0.17]) * (1 - 0.35 * cool), (12.0, 64.0)),
                  lamps=[(lamp, 0.6, 0.8 * wc)])
    f = glow_on(f, cam, [((-2.7, EZ.Y_Q_F + 2.5, 2.4), 3.2, 0.5 * fade(t, ty, 0.4) * (1 - fade(t, ty + 1.8, 0.6)))], col=WARM)
    if cool > 0.01:
        f = f * (1 - 0.12 * cool)
    return f


# ---------- 7: 1509: Gavri minaresi; iki şerefe, iki külah ----------
def s_gavri(t, dur):
    ty = cue('s_gavri', 'y1509', 0.3)
    ts = cue('s_gavri', 'seref', 2.4)
    tk = cue('s_gavri', 'kulah', 3.3)
    tb = cue('s_gavri', 'bas', 5.2)
    g = ease((t - (ty - 0.1)) / 1.8)
    q = ease((t - (tb - 0.9)) / 1.6)
    mx, my = EZ.MIN_G
    cam = S3.cam_at(lerp(lerp(196, 190, t / max(dur, 1e-6)), 200, q), lerp(34.0, 15.0, q), lerp(6.0, 34.0, q),
                    (lerp(mx + 6.0, mx, q), my, lerp(25.0, 40.5, q)), lerp(56, 50, q))
    sun, light = light_day(200, 50)
    objs = world(cam, gavri=g, far=420.0, near=20.0)
    f = render(cam, cai_bd('day'), light, FOG_DAY, objs, sun, 0.2)
    for i, z in enumerate(EZ.G_SEC):
        f = ring_glow(f, cam, (mx, my), 3.9 - 0.3 * i, z + 0.4, fade(t, ts - 0.1 + 0.35 * i, 0.3) * (1 - fade(t, tb - 0.5, 0.5)), width=10)
    ak = fade(t, tk - 0.1, 0.35)
    return glow_on(f, cam, [((mx + dx, my, EZ.G_SEC[1] + 5.2), 1.9, 0.7 * ak) for dx in (-1.35, 1.35)], col=(1.0, 0.84, 0.52))


# ---------- 8: saç örgüsü gibi çifte merdiven (saydam gövde) ----------
HX_Z0, HX_Z1 = EZ.Z_ARC + 0.4, EZ.G_SEC[0] - 0.4
HX_R, HX_PITCH = 1.55, 5.2
HX_COLS = [(255, 196, 70), (80, 196, 210)]


def helix_pt(k, z):
    mx, my = EZ.MIN_G
    a = math.pi * k + 2 * math.pi * (z - HX_Z0) / HX_PITCH
    return (mx + HX_R * math.cos(a), my + HX_R * math.sin(a), z)


def _helix_draw(f, cam, k, z_to, a):
    if a <= 0.01 or z_to <= HX_Z0 + 0.2:
        return f
    zs = np.linspace(HX_Z0, z_to, max(8, int((z_to - HX_Z0) * 6)))
    P = np.array([helix_pt(k, z) for z in zs])
    mx, my = EZ.MIN_G
    ax = cam.depth(np.column_stack([np.full(len(zs), mx), np.full(len(zs), my), zs]))
    front = cam.depth(P) < ax
    col = HX_COLS[k]
    runs, cur, cf = [], [P[0]], bool(front[0])
    for i in range(1, len(P)):
        cur.append(P[i])
        if bool(front[i]) != cf:
            runs.append((cf, cur))
            cur = [P[i]]
            cf = bool(front[i])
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
    mx, my = EZ.MIN_G
    cam = S3.cam_at(lerp(204, 214, p), lerp(31, 28, p), lerp(19, 21, p), (mx, my, lerp(16.0, 17.5, p)), 54)
    tm = cue('s_stairs', 'merdiven', 1.5)
    ti = cue('s_stairs', 'inip', 2.5)
    gh = fade(t, 0.1, 0.6)
    sun, light = light_day(200, 50)
    objs = world(cam, gavri=0.0, far=420.0, near=18.0) + EZ.minaret_gavri(cam, mx, my, EZ.Z_ARC, alpha=1.0 - 0.72 * gh)
    f = render(cam, cai_bd('day'), light, FOG_DAY, objs, sun, 0.15)
    for k in range(2):
        zt = HX_Z0 + (HX_Z1 - HX_Z0) * ease((t - (tm - 0.9 + 0.1 * k)) / 1.3)
        f = _helix_draw(f, cam, k, zt, gh)
    s = ease((t - ti) / max(1.0, dur - ti - 0.2))
    if t > ti - 0.2:
        za = HX_Z0 + (HX_Z1 - HX_Z0) * s            # biri çıkar
        zd = HX_Z1 - (HX_Z1 - HX_Z0) * s            # öteki iner
        for k, z in ((0, za), (1, zd)):
            c = np.array(HX_COLS[k], np.float32) / 255.0
            f = glow_on(f, cam, [(helix_pt(k, z), 1.1, 0.95 * fade(t, ti - 0.2, 0.3))], col=tuple(c))
    return f


# ---------- 9: 1753: Abdurrahman Kethüdâ harimi mihrabın arkasına doğru büyütür ----------
def s_kethuda(t, dur):
    p = ease(t / max(dur, 1e-6))
    ty = cue('s_kethuda', 'y1753', 0.2)
    tm = cue('s_kethuda', 'mihrab', 3.6)
    tc = cue('s_kethuda', 'cikardi', 6.3)
    k = ease((t - (tm - 0.3)) / max(1.0, tc - tm + 0.6))
    cam = S3.cam_at(lerp(138, 128, p), lerp(214, 190, p), lerp(132, 116, p), (-6.0, -16.0, 0.0), 46)
    sun, light = light_day(150, 52)
    objs = world(cam, era=2026, kgrow=k, far=520.0, avoid=[(-75.0, 52.0, -112.0, 80.0)])
    f = render(cam, cai_bd('day'), light, FOG_DAY, objs, sun, 0.2)
    ao = fade(t, ty + 0.2, 0.4) * (1 - 0.5 * fade(t, tc + 0.3, 0.5))
    f = rect_glow(f, cam, -EZ.X_W, EZ.X_W, EZ.Y_Q_F, 0.0, EZ.Z_HALL + 0.4, 0.85 * ao, width=10)
    if k > 0.01:
        y0 = EZ.Y_Q_F - (EZ.Y_Q_F - EZ.Y_Q_K) * k
        f = rect_glow(f, cam, -EZ.X_W, EZ.X_W, y0, EZ.Y_Q_F, EZ.Z_K + 0.4, 0.9 * fade(t, tm - 0.3, 0.3), width=11, col=(80, 196, 210))
    return f


# ---------- 10: yeni kısmı elli mermer sütun taşır ----------
def s_cols(t, dur):
    p = ease(t / max(dur, 1e-6))
    pos = np.array([lerp(-28.6, -26.8, p), -36.25, 2.3])
    cam = Cam(pos, (27.0, lerp(-37.4, -36.6, p), lerp(1.7, 2.1, p)), 58, W, H)
    te = cue('s_cols', 'elli', 0.7)
    order = sorted(EZ.COLS_K, key=lambda c: math.hypot(c[0] - pos[0], c[1] - pos[1]))
    hl = {c: 0.85 * fade(t, te - 0.3 + 0.03 * i, 0.25) for i, c in enumerate(order)}
    objs = EZ.interior(cam, k=1.0, rng_far=72.0, cols_hl=hl)
    pts = [((-12.0, -40.0, 6.0), (0.5, 0.36, 0.18), 22.0), ((12.0, -40.0, 6.0), (0.5, 0.36, 0.18), 22.0)]
    lamps = [((c[0], c[1], 4.4), 0.55, 0.9 * hl[c] * (1 - 0.5 * fade(t, te + 1.4, 0.5))) for c in order]
    return in_render(cam, objs, in_light(pts), lamps=lamps)


# ---------- 11: revaklar: memleketlere göre öğrenci yurtları; Türklerin revakı ----------
def s_revak(t, dur):
    p = ease(t / max(dur, 1e-6))
    tr = cue('s_revak', 'revak', 0.8)
    tm = cue('s_revak', 'memleket', 2.0)
    tt = cue('s_revak', 'turk', 3.8)
    cam = S3.cam_at(lerp(262, 268, p), lerp(122, 108, p), lerp(118, 104, p), (-39.0, -8.0, 5.0), 50)
    sun, light = light_gold(250, 24)
    at = fade(t, tt - 0.1, 0.4)
    hl = {}
    for i in range(6):
        a = fade(t, tm - 0.3 + 0.16 * i, 0.3)
        hl[i] = (0.55 * a) * (1 - 0.6 * at) if i != 3 else max(0.55 * a, 1.0 * at)
    objs = world(cam, revaks=0.0, far=520.0, near=8.0, avoid=[(-61.0, -47.0, -62.0, 42.0)]) + EZ.revak_blocks(cam, hl=hl)
    f = render(cam, cai_bd('gold'), light, FOG_GOLD, objs, sun, 0.2)
    rx0, rx1, ry0, ry1 = EZ.REVAK
    f = rect_glow(f, cam, rx0, rx1, ry0, ry1, 0.4, 0.8 * fade(t, tr - 0.1, 0.4) * (1 - fade(t, tm + 0.6, 0.5)), width=10)
    L = (ry1 - ry0) / 6
    for i in range(6):
        if i == 3:
            continue
        a = fade(t, tm - 0.3 + 0.16 * i, 0.3) * (1 - 0.7 * at)
        f = rect_glow(f, cam, rx0 + 0.3, rx1 - 0.3, ry0 + i * L + 0.8, ry0 + (i + 1) * L - 0.8, EZ.Z_REV * 0.86, 0.75 * a, width=8)
    a3 = max(fade(t, tm - 0.3 + 0.48, 0.3) * 0.75, at)
    return rect_glow(f, cam, rx0 + 0.3, rx1 - 0.3, ry0 + 3 * L + 0.8, ry0 + 4 * L - 0.8, EZ.Z_REV * 0.86, a3, width=10 + int(3 * at),
                     col=(236, 96, 72) if at > 0.05 else (255, 160, 40))


# ---------- 12: Evliya Çelebi: elli kavimden öğrenci (elli renkli ışık) ----------
_RK = np.random.default_rng(1672)
KAVIM = []
for _i in range(50):
    _blk = _i % 6
    _L = (EZ.REVAK[3] - EZ.REVAK[2]) / 6
    _y = EZ.REVAK[2] + _blk * _L + 1.6 + _RK.uniform(0, _L - 3.2)
    _fl = int(_RK.integers(0, 3))
    _rgb = colorsys.hsv_to_rgb((_i * 0.618034) % 1.0, 0.55, 1.0)
    KAVIM.append(((EZ.REVAK[1] + 0.5, _y, 2.4 + 4.2 * _fl), _rgb, _RK.uniform(0, 1)))


def s_kavim(t, dur):
    p = ease(t / max(dur, 1e-6))
    te = cue('s_kavim', 'elli', 1.5)
    pos = np.array([lerp(-16.0, -14.0, p), lerp(30.0, 27.0, p), lerp(34.0, 31.0, p)])
    cam = Cam(pos, (-34.0, lerp(-26.0, -22.0, p), 5.0), 54, W, H)
    lit = 0.8
    sun = sun_vec(250, 3)
    light = Light(sun=sun, sun_col=(0.55, 0.36, 0.30), sky=(0.22, 0.22, 0.34), gnd=(0.17, 0.15, 0.17),
                  points=[((-20.0, 10.0, 6.0), (0.40, 0.30, 0.18), 40.0)])
    objs = world(cam, revaks=0.0, far=480.0, near=20.0, lit=0.5) + EZ.revak_blocks(cam, lit=lit)
    f = render(cam, cai_bd('dusk'), light, FOG_DUSK, objs, sun, 0.0)
    for (pt, rgb, r) in KAVIM:
        a = fade(t, te - 1.0 + 1.6 * r, 0.3)
        if a > 0.01:
            f = glow_on(f, cam, [(pt, 0.9, 0.95 * a)], col=rgb)
            f = glow_on(f, cam, [(pt, 0.35, 0.9 * a)], col=(1.0, 1.0, 1.0))
    return f


# ---------- 13: soru: akşam, ışıklı külliye ----------
def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(30, 36, p), lerp(176, 160, p), lerp(66, 58, p), (-6.0, 12.0, 16.0), 50)
    lit = 0.85
    sun, light = light_dusk(300, 6, lit=lit)
    f = render(cam, cai_bd('dusk'), light, FOG_DUSK, world(cam, lit=lit, far=520.0), sun, 0.0)
    return glow_on(f, cam, [(tp, 4.0, 0.45) for tp in EZ.minaret_tops()], col=(1.0, 0.82, 0.50))


SCENES = {'s_hook': s_hook, 's_found': s_found, 's_open': s_open, 's_first': s_first, 's_ders': s_ders, 's_minber': s_minber,
          's_gavri': s_gavri, 's_stairs': s_stairs, 's_kethuda': s_kethuda, 's_cols': s_cols, 's_revak': s_revak, 's_kavim': s_kavim,
          's_question': s_question}
