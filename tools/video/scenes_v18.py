# 18 Divriği Ulu Camii ve Dârüşşifâsı Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Kişi çizilmez (Ahmed Şah, Turan Melek Hatun, Mimar Hürremşah, minber ustası, cemaat, hasta yok): adlar etiketle anlatılır.
# Kitâbe, kartuş ve vakfiye soyut: yazı ve yazı taklidi yok.
# Bilgi: TDV İslâm Ansiklopedisi "Ulucami" (Divriği Ulucamii bölümü), "Mengücüklüler".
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
from sb.geo import Cam, Face, Light, Obj, Painter, nrm, prism  # noqa: E402
from sb import divrigi as D  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
V18 = os.path.join(S1.WORK, 'v18')
try:
    TIM = json.load(open(os.path.join(V18, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
line_glow = S12.line_glow
scr, sun_vec = S15.scr, S15.sun_vec
INK8, RED8 = S12.INK8, S12.RED8

FOG_GOLD = (np.array([0.97, 0.86, 0.72]), (320.0, 1500.0))
FOG_DAY = (np.array([0.90, 0.89, 0.86]), (380.0, 1700.0))
FOG_IN = (np.array([0.30, 0.25, 0.20]), (22.0, 95.0))
GROUND = D.ground()


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _cl(x):
    return max(0.0, min(1.0, x))


# ---------- gökyüzü: dağlarla çevrili vadi ----------
def _div_paint(Wb, Hb, hy, stops, cloud, far, mid, haze, seed):
    c = PT.sky_gradient(Hb, Wb, stops)
    if cloud is not None:
        cov, ccol, dens = cloud
        m = PT.cloud_mask(Hb, Wb, seed + 21, cover=cov, scale=1.0)
        yy = np.linspace(0, 1, Hb)[:, None]
        m = m * PT.smoothstep(0.58, 0.22, yy)
        PT.over(c, m * dens, ccol, 1.0)
    r0 = PT.ridge_mask(Hb, Wb, hy + 8, 300, seed + 5, rough=0.7, peaks=2.2)
    PT.wash(c, r0, far, density=0.6, edge=0.35, seed=seed + 3)
    r1 = PT.ridge_mask(Hb, Wb, hy + 10, 170, seed + 9, rough=0.55, peaks=3.6)
    PT.wash(c, r1, mid, density=0.72, edge=0.35, seed=seed + 7)
    yy = np.arange(Hb, dtype=np.float32)[:, None]
    hz = np.clip(1 - np.abs(yy - hy) / 80.0, 0, 1) * np.ones((1, Wb), np.float32)
    PT.over(c, hz * 0.5, haze, 1.0)
    return c


_BDS = {
    'gold': ([(0, (0.40, 0.48, 0.70)), (0.36, (0.82, 0.72, 0.66)), (0.5, (0.99, 0.84, 0.62)), (0.56, (1.0, 0.88, 0.66)), (1, (0.58, 0.48, 0.34))],
             (0.16, (1.0, 0.88, 0.76), 0.32), (0.80, 0.68, 0.64), (0.66, 0.52, 0.42), (1.0, 0.88, 0.72), 1801),
    'day': ([(0, (0.40, 0.58, 0.82)), (0.4, (0.68, 0.79, 0.90)), (0.53, (0.92, 0.92, 0.88)), (0.56, (0.94, 0.92, 0.86)), (1, (0.62, 0.58, 0.46))],
            (0.16, (0.99, 0.98, 0.96), 0.38), (0.66, 0.70, 0.76), (0.58, 0.56, 0.46), (0.94, 0.92, 0.86), 1803),
}
_CBD = {}


def div_bd(kind, yaw0=math.pi):
    key = f'{kind}_{yaw0:.2f}'
    if key not in _CBD:
        stops, cloud, far, mid, haze, seed = _BDS[kind]
        Wb, Hb = int(W * 2.4), int(H * 2.2)
        hy = int(Hb * 0.56)
        c = S1.cached_arr(f'bd_div_{kind}', lambda: _div_paint(Wb, Hb, hy, stops, cloud, far, mid, haze, seed))
        _CBD[key] = PT.Backdrop(c, hy, yaw0)
    return _CBD[key]


def light_gold(b=285, e=22):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.22, 0.96, 0.70), sky=(0.42, 0.44, 0.54), gnd=(0.44, 0.36, 0.29))


def light_day(b=210, e=55):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.10, 1.0, 0.88), sky=(0.44, 0.48, 0.58), gnd=(0.42, 0.38, 0.32))


def in_light(points=(), warm=1.0):
    sc = np.array([0.78, 0.72, 0.60]) * warm
    return Light(sun=nrm((0.15, 0.45, 0.88)), sun_col=tuple(sc), sky=(0.46, 0.42, 0.36), gnd=(0.34, 0.28, 0.22), points=list(points))


_POSTS = {}


def post_for(w, h):
    if (w, h) == (W, H):
        return S1.post()
    if (w, h) not in _POSTS:
        _POSTS[(w, h)] = PT.Post(w, h, ss=SS, wob=1.7)
    return _POSTS[(w, h)]


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0, ground=None):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([ground or GROUND]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs if o.name != 'hill' for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    return np.clip(post_for(cam.W, cam.H).apply(pt.img), 0, 1).astype(np.float32)


def in_render(cam, objs, light, fog=FOG_IN, bg=(0.20, 0.16, 0.12)):
    pt = Painter(cam, ss=SS, bg=bg, ink_a=0.55)
    pt.fog = fog
    pt.draw(pt.order(objs), light)
    return np.clip(post_for(cam.W, cam.H).apply(pt.img), 0, 1).astype(np.float32)


def world(cam, far=600.0, near=0.0, avoid=None, lit=0.0, hill=True, **kw):
    return D.complex_ext(cam, lit=lit, **kw) + D.town(cam, far=far, near=near, avoid=avoid, hill=hill)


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


def arrow_on(f, p0, p1, a, text=None, size=44, col=(255, 236, 196)):
    """Ekranda kalın ok (iki ekran noktası) ve ucunda yazı."""
    if a <= 0.01:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for (wd, c) in ((16, (60, 36, 20, int(150 * a))), (8, col + (int(255 * a),))):
        d.line([(x0, y0), (x1 - ux * 30, y1 - uy * 30)], fill=c, width=wd)
        s_ = 34 + wd
        d.polygon([(x1 + ux * wd * 0.4, y1 + uy * wd * 0.4), (x1 - ux * s_ + uy * s_ * 0.6, y1 - uy * s_ - ux * s_ * 0.6),
                   (x1 - ux * s_ - uy * s_ * 0.6, y1 - uy * s_ + ux * s_ * 0.6)], fill=c)
    im.alpha_composite(lay)
    f = to_f(im)
    if text:
        f = tag_on(f, [(x1 + ux * 60, y1 + uy * 60, text, a, size)])
    return f


# ---------- yardımcı: kesit kabuğu (harimin damı kaldırılmış) ----------
def cut_shell(cam):
    zc = D.Z_V
    objs = []
    fn = D.wall_fn(D.STONE, seed=5)
    for (a, b, out) in (((D.X1, D.YM0), (D.X1, D.YM1), (1, 0)), ((D.X1, D.YM1), (D.X0, D.YM1), (0, 1)), ((D.X0, D.YM1), (D.X0, D.YM0), (-1, 0))):
        objs.append(Obj([D._vface(a, b, -0.6, zc, D.STONE, fn, out)], closed=True, layer=1, anchor=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 4.0)))
    cut = np.array([0.88, 0.80, 0.66])
    xi0, xi1, yi0, yi1 = D.NAVES[0], D.NAVES[-1], D.BAYS[0], D.BAYS[-1]
    for (x0, x1, y0, y1) in ((D.X0, xi0, D.YM0, D.YM1), (xi1, D.X1, D.YM0, D.YM1), (xi0, xi1, yi1, D.YM1), (xi0, xi1, D.YM0, yi0)):
        objs.append(Obj([Face([(x0, y0, zc), (x1, y0, zc), (x1, y1, zc), (x0, y1, zc)], cut, inkw=0.6)], closed=False, layer=2,
                        anchor=((x0 + x1) / 2, (y0 + y1) / 2, zc)))
    # dârüşşifâ: tam kabuk, dam, korkuluk
    for o in D.exterior_walls():
        if o.name in ('roof_m', 'par_m', 'step'):
            continue
        if o.name == 'wall' and o.anchor[1] > 0.5:
            continue
        objs.append(o)
    objs.append(Obj([D._vface((D.X1, D.YM0), (D.X0, D.YM0), zc, D.Z_D + D.Z_PAR, D.STONE * 0.97, D.wall_fn(D.STONE * 0.97, seed=9), (0, 1))],
                    closed=True, layer=1, anchor=(0, D.YM0, zc + 0.8)))
    for o in D.roof_features(1.0):
        if o.name in ('mihrab_cone',) or (o.name == 'lantern' and o.anchor[1] > 0):
            continue
        objs.append(o)
    objs += D.minaret(cam)
    for k in D.PORTALS:
        objs.append(D.portal(k))
    objs.append(D.east_stairs())
    return D.depth_layers(cam, objs)


# ---------- yardımcı: alçak kesit (plan gibi): cami duvarları ve ayaklar zc'de kesik, kemer ve örtü yok ----------
CUT_COL = np.array([0.90, 0.82, 0.68])


def _cut_box(x0, x1, y0, y1, zc, col=D.STONE):
    """Kesik dikdörtgen kütle: yan yüzler taş, üst yüz kesit rengi."""
    base = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    sides = Obj(prism(base, 0.0, zc, col, top=False, inkw=0.55), closed=True, layer=1, anchor=((x0 + x1) / 2, (y0 + y1) / 2, zc / 2))
    top = Obj([Face([(x0, y0, zc), (x1, y0, zc), (x1, y1, zc), (x0, y1, zc)], CUT_COL, inkw=0.6)], closed=False, layer=1.5,
              anchor=((x0 + x1) / 2, (y0 + y1) / 2, zc))
    return [sides, top]


def plan_cut(cam, zc=2.6, hl_mid=0.0):
    objs = []
    xi0, xi1, yi0, yi1 = D.NAVES[0], D.NAVES[-1], D.BAYS[0], D.BAYS[-1]
    o = np.zeros(3); ux = np.array([1.0, 0, 0]); uy = np.array([0, 1.0, 0])
    cf = D.carpet_fn()
    # nefler: her biri ayrı halı şeridi (dönüşümlü ton); ortadaki vurgulanabilir
    for i in range(5):
        x0, x1 = D.NAVES[i], D.NAVES[i + 1]
        tone = (1.0 if i % 2 == 0 else 0.8) * (1.0 + (0.22 * hl_mid if i == 2 else 0.0))

        def fn(u, v, P, tone=tone):
            return np.clip(cf(u, v, P) * tone, 0, 1)
        objs.append(Obj([Face([(x0, yi0, 0.02), (x1, yi0, 0.02), (x1, yi1, 0.02), (x0, yi1, 0.02)], D.CARPET, mat=(fn, o, ux, uy), inkw=0.5)],
                        closed=False, layer=0, anchor=((x0 + x1) / 2, 16.0, 0.0)))
    # cami duvarları (kesik)
    for (x0, x1, y0, y1) in ((D.X0, xi0, D.YM0, D.YM1), (xi1, D.X1, D.YM0, D.YM1), (xi0, xi1, yi1, D.YM1), (xi0, xi1, D.YM0, yi0)):
        objs += _cut_box(x0, x1, y0, y1, zc)
    # ayaklar (kesik)
    for x in D.PIER_X:
        for y in D.PIER_Y:
            objs += _cut_box(x - D.PIER, x + D.PIER, y - D.PIER, y + D.PIER, zc, D.STONE * 1.02)
    # dârüşşifâ: tam kabuk; ortak duvarın dârüşşifâ damına kadar yükselen kuzey yüzü
    for ob in D.exterior_walls():
        if ob.name in ('roof_m', 'par_m', 'step'):
            continue
        if ob.name == 'wall' and ob.anchor[1] > 0.5:
            continue
        objs.append(ob)
    objs.append(Obj([D._vface((D.X1, D.YM0), (D.X0, D.YM0), zc, D.Z_D + D.Z_PAR, D.STONE * 0.97, D.wall_fn(D.STONE * 0.97, seed=9), (0, 1))],
                    closed=True, layer=1, anchor=(0, D.YM0, zc + 0.8)))
    for ob in D.roof_features(1.0):
        if ob.name in ('mihrab_cone',) or (ob.name == 'lantern' and ob.anchor[1] > 0):
            continue
        objs.append(ob)
    objs.append(D.portal('hosp'))
    objs.append(D.mihrab_obj())
    return D.depth_layers(cam, objs)


# ---------- 1: kanca: aynı duvarın iki yanında cami ve hastane ----------
def s_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(226, 234, p), lerp(132, 116, p), lerp(66, 58, p), (-2.0, 2.0, 3.0), 46)
    sun, light = light_gold(258, 24)
    objs = world(cam, far=560.0)
    f = render(cam, div_bd('gold'), light, FOG_GOLD, objs, sun, 0.26)
    th = cue('s_hook', 'hastane', 1.3)
    tc = cue('s_hook', 'cami', 2.4)
    tw = cue('s_hook', 'duvar', 3.2)
    a = fade(t, tw - 0.1, 0.5)
    zt = D.Z_M + D.Z_PAR
    f = line_glow(f, cam, [(D.X0 - 0.05, D.YM0, 0.0), (D.X0 - 0.05, D.YM0, zt), (D.X1, D.YM0, zt)], 0.95 * a, width=16)
    tags = []
    for (pt3, txt, tt) in (((0.0, -12.0, D.Z_D + 7.0), 'hastane', th), ((0.0, 17.0, D.Z_M + 7.0), 'cami', tc)):
        x, y, z = scr(cam, pt3)
        if z > 1:
            tags.append((x, y, txt, fade(t, tt - 0.1, 0.35), 48))
    return tag_on(f, tags)


# ---------- 2: harita: Sivas, Divriği ----------
SIVAS, DIVRIGI = (37.015, 39.75), (38.12, 39.37)


def s_map(t, dur):
    p = ease(t / max(dur, 1e-6))
    deg = lerp(15.0, 6.0, ease(t / max(dur * 0.85, 1e-6)))
    center = (lerp(35.2, 37.7, p), lerp(39.0, 39.5, p))
    ts = cue('s_map', 'sivas', 0.5)
    td = cue('s_map', 'divrigi', 1.1)

    def draws(d, S):
        a = fade(t, ts - 0.2, 0.35)
        _dot(d, S(*SIVAS), a)
        x, y = S(*SIVAS)
        S12._label(d, (x - 10 * Z, y + 56 * Z), 'Sivas', a, 52, col=(110, 70, 40))
        b = fade(t, td - 0.2, 0.35)
        _dot(d, S(*DIVRIGI), b, big=True)
        x, y = S(*DIVRIGI)
        S12._label(d, (x, y - 52 * Z), 'Divriği', b, 56, col=INK8)
    return map_frame(center, deg, draws)


# ---------- 3: Divriği: kale tepesinin eteğinde külliye ----------
def s_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(316, 324, p), lerp(250, 215, p), lerp(118, 98, p), (24.0, -40.0, 12.0), 50)
    sun, light = light_gold(272, 26)
    objs = world(cam, far=760.0)
    f = render(cam, div_bd('gold'), light, FOG_GOLD, objs, sun, 0.24)
    tu = cue('s_name', 'ulu', 0.5)
    td = cue('s_name', 'darussifa', 1.4)
    tags = []
    for (pt3, txt, tt) in (((0.0, 18.0, D.Z_M + 9.0), 'Ulu Cami', tu), ((0.0, -14.0, D.Z_D + 9.0), 'Dârüşşifâ', td)):
        x, y, z = scr(cam, pt3)
        if z > 1:
            tags.append((x, y, txt, fade(t, tt - 0.1, 0.35), 44))
    return tag_on(f, tags)


# ---------- 4: 1229: duvarlar yükselir; cami Ahmed Şah'ın, dârüşşifâ Turan Melek Hatun'un ----------
def s_found(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(300, 310, p), lerp(120, 106, p), lerp(54, 46, p), (0.0, 4.0, 4.0), 48)
    sun, light = light_gold(282, 30)
    tdone = cue('s_found', 'yaptirdi', dur - 0.8)
    g = lerp(0.06, 0.985, ease((t - 0.1) / max(tdone - 0.5, 0.6)))
    mix = ease((t - (tdone - 0.45)) / 0.5)
    town = D.town(cam, far=560.0)
    bd = div_bd('gold')
    if mix < 0.999:
        f = render(cam, bd, light, FOG_GOLD, D.exterior_walls(g=g) + town, sun, 0.24)
    if mix > 0.001:
        f2 = render(cam, bd, light, FOG_GOLD, D.complex_ext(cam) + town, sun, 0.24)
        f = f2 if mix >= 0.999 else f * (1 - mix) + f2 * mix
    ta = cue('s_found', 'ahmed', 2.6)
    tt_ = cue('s_found', 'turan', 4.0)
    tags = []
    for (pt3, txt, tq) in (((-2.0, 26.0, D.Z_M + 5.0), 'cami · Ahmed Şah', ta), ((-2.0, -19.0, D.Z_D + 10.0), 'dârüşşifâ · Turan Melek Hatun', tt_)):
        x, y, z = scr(cam, pt3)
        if z > 1:
            tags.append((x, y, txt, fade(t, tq - 0.1, 0.35), 40))
    return tag_on(f, tags)


# ---------- 5: plan: dârüşşifâ caminin kıble yönüne bitişik ----------
def s_plan(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(2.0, 0.0, p), lerp(-48.0, -42.0, p), lerp(150.0, 140.0, p)), (lerp(1.0, 0.0, p), 3.0, 0.0), 36, W, H)
    sun, light = light_day(205, 58)
    objs = world(cam, far=320.0, hill=False)
    f = render(cam, div_bd('day'), light, FOG_DAY, objs, sun, 0.2)
    tk = cue('s_plan', 'kible', 2.6)
    ttm = cue('s_plan', 'turan', 4.4)
    zt = D.Z_M + D.Z_PAR
    f = line_glow(f, cam, [(D.X0, D.YM0, zt), (D.X1, D.YM0, zt)], 0.9 * fade(t, tk + 0.6, 0.5), width=16)
    a = fade(t, tk - 0.15, 0.4)
    p0 = scr(cam, (D.X1 + 9.0, 22.0, 0.0))
    p1 = scr(cam, (D.X1 + 9.0, lerp(22.0, -30.0, ease((t - tk + 0.15) / 0.8)), 0.0))
    if p0[2] > 1 and p1[2] > 1:
        f = arrow_on(f, p0[:2], p1[:2], a, 'kıble' if a > 0.5 else None, 46)
    tags = []
    for (pt3, txt, tq, sz) in (((0.0, 18.0, D.Z_M + 2.0), 'cami', 0.1, 48), ((0.0, -12.0, D.Z_D + 2.0), 'dârüşşifâ', 0.3, 48),
                               ((0.0, -18.5, D.Z_D + 2.0), 'Turan Melek Hatun', ttm, 38)):
        x, y, z = scr(cam, pt3)
        if z > 1:
            tags.append((x, y, txt, fade(t, tq, 0.35), sz))
    return tag_on(f, tags)


# ---------- 6: mimar Ahlatlı Hürremşah: adı mihrap kubbesini taşıyan batı kemerinde ----------
def s_architect(t, dur):
    p = ease(t / max(dur, 1e-6))
    tk = cue('s_architect', 'kemerde', dur * 0.62)
    cx_, cy_, cz_ = D.CART_C
    # batı nefinden, göz hizasından: önde bir kemer çerçeve, arkada mihrap kubbesini taşıyan kemer ve kartuş
    cam = Cam((lerp(-10.8, -9.7, p), lerp(3.2, 3.55, p), lerp(1.65, 1.8, p)), (cx_, lerp(3.45, cy_, p), lerp(6.0, 7.1, p)), 58, W, H)
    ca = fade(t, tk - 0.35, 0.5)
    pts = [((-5.2, 4.0, 6.8), (0.55, 0.46, 0.30), 8.0), ((0.0, 4.0, 4.0), (0.45, 0.38, 0.24), 9.0), ((-9.6, 4.0, 3.5), (0.34, 0.29, 0.20), 8.0)]
    objs = D.harim(cam, rng=40.0, cartouche=max(ca, 0.05))
    f = in_render(cam, objs, in_light(pts))
    f = glow_on(f, cam, [((cx_ - 0.1, cy_, cz_), 0.9, 0.45 * ca)], col=(1.0, 0.86, 0.56))
    x, y, z = scr(cam, (cx_, cy_, cz_ + 0.9))
    tags = []
    if z > 1:
        tags.append((x, y - 30, 'adı burada yazılı', fade(t, tk - 0.1, 0.35), 42))
    return tag_on(f, tags)


# ---------- 7: dört taçkapı ----------
PORTAL_NAMES = [('north', 'Kuzey'), ('west', 'Batı'), ('east', 'Doğu'), ('hosp', 'Dârüşşifâ')]


def s_portals(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(300, 307, p), lerp(96, 88, p), lerp(72, 66, p), (0.0, 6.0, 4.0), 50)
    sun, light = light_gold(282, 32)
    t4 = cue('s_portals', 'dort', 0.6)
    al = [fade(t, t4 - 0.15 + 0.3 * k, 0.3) for k in range(4)]
    hl = {key: 0.3 * al[k] for k, (key, _) in enumerate(PORTAL_NAMES)}
    objs = world(cam, far=560.0, portal_hl=hl)
    f = render(cam, div_bd('gold'), light, FOG_GOLD, objs, sun, 0.24)
    items, tags = [], []
    for k, (key, name) in enumerate(PORTAL_NAMES):
        sp = D.PORTALS[key]
        c = D.portal_center(key)
        items.append((c, 4.0, 0.55 * al[k]))
        top = sp.P(sp.w / 2, sp.h + 2.5, sp.proj + 1.0)
        x, y, z = scr(cam, top)
        if z > 1:
            tags.append((x, y, f'{k + 1} · {name}', al[k], 40))
    f = glow_on(f, cam, items, col=(1.0, 0.86, 0.56))
    return tag_on(f, tags)


# ---------- 8: kuzey taçkapısı: kabarık süslemeler ----------
def s_north(t, dur):
    p = ease(t / max(dur, 1e-6))
    sp = D.PORTALS['north']
    cam = Cam((lerp(3.4, 1.6, p), D.YM1 + lerp(27.0, 19.5, p), lerp(2.0, 2.8, p)), (lerp(0.9, 0.3, p), D.YM1, lerp(7.0, 7.3, p)), 54, W, H)
    sun, light = light_gold(320, 20)
    objs = world(cam, far=420.0, near=6.0)
    f = render(cam, div_bd('gold'), light, FOG_GOLD, objs, sun, 0.25)
    tk = cue('s_north', 'kabarik', 0.9)
    a = fade(t, tk - 0.1, 0.5) * (1 - fade(t, dur - 0.6, 0.5))
    fw = sp.w / 2 - sp.nw / 2 - 0.6 - 1.15
    items = []
    for ms in (1.15 + fw / 2, sp.w - 1.15 - fw / 2):
        items.append((sp.P(ms, sp.ns + 0.5, sp.proj + 0.4), 1.3, 0.42 * a))
        items.append((sp.P(ms, sp.ns - 2.3, sp.proj + 0.4), 1.1, 0.30 * a))
    return glow_on(f, cam, items, col=(1.0, 0.88, 0.62))


# ---------- 9: batı (tekstil) kapı; sağında doğan ve çift başlı kartal ----------
def _west_med():
    sp = D.PORTALS['west']
    a = sp.nw / 2
    ms = (sp.w / 2 + a + 0.32 + sp.w - 0.55) / 2
    R = min(0.95, (sp.w - 0.55 - (sp.w / 2 + a + 0.32)) * 0.47)
    return sp, ms, R


def s_west(t, dur):
    p = ease(t / max(dur, 1e-6))
    sp, ms, R = _west_med()
    ty = cue('s_west', 'yaninda', dur * 0.6)
    m = ease((t - ty + 0.5) / 1.5)
    fpos = np.array([D.X0 - lerp(24.0, 20.0, p), 21.0 + lerp(3.0, 1.5, p), lerp(2.2, 2.6, p)])
    ftgt = np.array([D.X0, 21.0, lerp(5.6, 5.9, p)])
    mc = np.array(sp.P(ms, sp.ns + 0.7, sp.proj))
    cpos = mc + np.array([-7.2, 1.6, -1.2])
    pos = fpos * (1 - m) + cpos * m
    tgt = ftgt * (1 - m) + mc * m
    cam = Cam(tuple(pos), tuple(tgt), 54, W, H)
    sun, light = light_gold(236, 16)
    objs = world(cam, far=420.0, near=5.0)
    f = render(cam, div_bd('gold'), light, FOG_GOLD, objs, sun, 0.25)
    td = cue('s_west', 'dogan', ty + 0.5)
    tc = cue('s_west', 'cift', ty + 1.2)
    items, tags = [], []
    for (ct, tq, txt, side) in ((sp.ns + 2.1, td, 'doğan', -1), (sp.ns - 0.7, tc, 'çift başlı kartal', -1)):
        a = fade(t, tq - 0.1, 0.35)
        c3 = sp.P(ms, ct, sp.proj + 0.2)
        items.append((c3, R * 1.3, 0.38 * a))
        x, y, z = scr(cam, sp.P(ms - R * 1.6, ct, sp.proj + 0.2))
        if z > 1:
            tags.append((x - 120, y, txt, a, 42))
    f = glow_on(f, cam, items, col=(1.0, 0.88, 0.62))
    return tag_on(f, tags)


# ---------- 10: dârüşşifâ kapısı: sivri kemer, iç içe silmeler ----------
def _arch_curve(sp, off=0.0, n=28):
    """Taçkapı ön yüzünde niş kemerinin (off kadar dışa kaydırılmış) eğrisi: (s, t) noktaları, sövelerden tepeye."""
    a, zs, e = sp.nw / 2, sp.ns, sp.e
    r = a + e + off
    cx = sp.w / 2
    th_top = math.acos(min(1.0, e / r))
    pts = [(cx - a - off, 0.0)]
    for th in np.linspace(math.pi, th_top, n // 2 + 1):
        pts.append((cx + e + r * math.cos(th), zs + r * math.sin(th)))
    for th in np.linspace(math.pi - th_top, 0.0, n // 2 + 1)[1:]:
        pts.append((cx - e + r * math.cos(th), zs + r * math.sin(th)))
    pts.append((cx + a + off, 0.0))
    return pts


def s_gothic(t, dur):
    p = ease(t / max(dur, 1e-6))
    sp = D.PORTALS['hosp']
    cam = Cam((D.X0 - lerp(26.0, 19.0, p), -12.0 - lerp(6.0, 3.5, p), lerp(2.0, 2.6, p)), (D.X0, -12.0, lerp(6.4, 6.8, p)), 54, W, H)
    sun, light = light_gold(238, 18)
    objs = world(cam, far=420.0, near=5.0)
    f = render(cam, div_bd('gold'), light, FOG_GOLD, objs, sun, 0.25)
    ts = cue('s_gothic', 'sivri', 1.2)
    for k in range(5):
        a = fade(t, ts - 0.1 + 0.18 * k, 0.3) * (1 - 0.55 * fade(t, ts + 1.6 + 0.1 * k, 0.6))
        if a > 0.01:
            pts = [sp.P(s, tt, sp.proj + 0.08) for (s, tt) in _arch_curve(sp, 0.21 + 0.42 * k)]
            f = line_glow(f, cam, pts, 0.85 * a, width=10)
    return f


# ---------- 11: harim: beş nef (kesit, damı kaldırılmış) ----------
def s_naves(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(8.0, 3.0, p), lerp(48.0, 44.0, p), lerp(70.0, 66.0, p), (0.0, 10.0, 0.0), 44)
    sun, light = light_day(328, 58)
    tn = cue('s_naves', 'bes', 0.4)
    hm = fade(t, tn + 0.45, 0.35)
    objs = plan_cut(cam, hl_mid=hm) + D.town(cam, far=400.0)
    f = render(cam, div_bd('day'), light, FOG_DAY, objs, sun, 0.2)
    # ortadaki nef daha geniş: kenar çizgileri
    if hm > 0.01:
        for xx in (D.NAVES[2], D.NAVES[3]):
            f = line_glow(f, cam, [(xx, D.BAYS[0] + 0.2, 0.05), (xx, D.BAYS[-1] - 0.2, 0.05)], 0.8 * hm, width=9)
    tags = []
    pts = sorted([scr(cam, ((D.NAVES[i] + D.NAVES[i + 1]) / 2, 16.0, 0.4)) for i in range(5)], key=lambda q: q[0])
    for k, (xx, yy, z) in enumerate(pts):
        a = fade(t, tn - 0.15 + 0.08 * k, 0.22)
        if z > 1:
            tags.append((xx, yy, str(k + 1), a, 46))
    return tag_on(f, tags)


# ---------- 12: tavan: yirmi beş ayrı örtü (aşağıdan bakış) ----------
def s_vaults(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((0.0, 16.4, lerp(-56.0, -50.0, p)), (0.0, 16.0, D.Z_V), 38, W, H)
    t25 = cue('s_vaults', 'yirmi', 0.5)
    th = cue('s_vaults', 'her', 1.6)
    hl = {}
    for i in range(5):
        for j in range(5):
            k = j * 5 + i
            w = math.exp(-((t - th - 0.08 * k) / 0.25) ** 2) if t > th - 0.6 else 0.0
            hl[(i, j)] = 0.6 * w
    light = Light(sun=nrm((0.25, -0.35, -0.9)), sun_col=(0.86, 0.78, 0.64), sky=(0.24, 0.22, 0.20), gnd=(0.52, 0.46, 0.38))
    objs = [o for o in D.harim(cam, ceil=True, minber_on=False) if o.layer == 1 and abs(o.anchor[2] - D.Z_V) < 0.01]
    pt = Painter(cam, ss=SS, bg=(0.22, 0.17, 0.13), ink_a=0.8)
    # ayakların izi: kemer çizgileri (koyu ızgara)
    for o in objs:
        for fc in o.faces:
            fc.inkw = 1.6
    pt.draw(pt.order(objs), light)
    f = np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)
    # numaralar okuma sırasıyla (soldan sağa, yukarıdan aşağı)
    cells = []
    for j in range(5):
        for i in range(5):
            x, y, z = scr(cam, ((D.NAVES[i] + D.NAVES[i + 1]) / 2, (D.BAYS[j] + D.BAYS[j + 1]) / 2, D.Z_V))
            if z > 1:
                cells.append((round(y / 40.0), x, y))
    cells.sort()
    tags = []
    for k, (_r, x, y) in enumerate(cells):
        tags.append((x, y, str(k + 1), fade(t, t25 - 0.1 + 0.055 * k, 0.18), 34))
    return tag_on(f, tags)


# ---------- 13: mihrap önündeki on iki dilimli kubbe; dıştan kırık piramit külah ----------
def s_dome(t, dur):
    td = cue('s_dome', 'distan', dur * 0.5)
    mix = ease((t - td + 0.25) / 0.45)
    f = None
    if mix < 0.999:
        q = ease(t / max(td, 1e-6))
        cam = Cam((lerp(0.6, 0.2, q), lerp(9.4, 8.6, q), lerp(1.6, 1.8, q)), (0.0, lerp(4.4, 4.0, q), lerp(7.6, 8.4, q)), 66, W, H)
        pts = [((0.0, 4.0, 6.0), (0.62, 0.52, 0.34), 7.0), ((0.0, 9.0, 3.0), (0.40, 0.34, 0.22), 9.0)]
        a = fade(t, 0.5, 0.6)
        hl = {(2, 0): 0.25 * a}
        f = in_render(cam, D.harim(cam, rng=30.0, vault_hl=hl), in_light(pts))
    if mix > 0.001:
        q = ease((t - td + 0.25) / max(dur - td + 0.25, 1e-6))
        cam2 = S3.cam_at(lerp(168, 176, q), lerp(36, 31, q), lerp(21.0, 19.0, q), (0.0, 4.0, 13.4), 46)
        sun, light = light_gold(215, 30)
        hc = fade(t, cue('s_dome', 'kirik', td + 0.6) - 0.1, 0.4)
        objs = world(cam2, far=420.0, near=4.0, hl_cone=0.8 * hc)
        f2 = render(cam2, div_bd('gold'), light, FOG_GOLD, objs, sun, 0.22)
        f2 = glow_on(f2, cam2, [((0.0, 4.0, D.Z_M + 3.5), 3.5, 0.4 * hc)], col=(1.0, 0.86, 0.56))
        f = f2 if f is None or mix >= 0.999 else f * (1 - mix) + f2 * mix
    return f


# ---------- 14: abanoz minber: Tiflisli Ahmed Usta ----------
def s_minber(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(-6.4, -5.8, p), lerp(10.6, 9.6, p), lerp(2.6, 2.4, p)), (lerp(-2.6, -2.8, p), lerp(4.4, 3.8, p), lerp(2.2, 2.4, p)), 56, W, H)
    pts = [((-5.0, 6.0, 4.5), (0.55, 0.46, 0.30), 8.0), ((-1.0, 3.0, 3.5), (0.48, 0.40, 0.26), 7.0), ((-9.0, 5.0, 4.0), (0.40, 0.34, 0.22), 8.0),
           ((-4.6, 4.6, 2.4), (0.50, 0.42, 0.30), 4.5)]
    objs = D.harim(cam, rng=30.0)
    f = in_render(cam, objs, in_light(pts, warm=1.05))
    tu = cue('s_minber', 'tiflisli', 1.1)
    x, y, z = scr(cam, (-2.7, 3.0, 5.9))
    tags = []
    if z > 1:
        tags.append((x, y, 'Tiflisli Ahmed Usta', fade(t, tu - 0.1, 0.35), 44))
    return tag_on(f, tags)


# ---------- 15: kitâbelere göre yaklaşık on beş yıl ----------
def _paper(w, h, seed=5):
    r = np.random.default_rng(seed)
    base = np.array([0.93, 0.87, 0.74])
    small = r.random((h // 24 + 2, w // 24 + 2)).astype(np.float32)
    n = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    v = 1.0 - 0.16 * np.clip(rr - 0.5, 0, 1)
    return np.clip(base[None, None] * (0.94 + 0.08 * n)[..., None] * v[..., None], 0, 1)


def _tablet(d, x, y, s, a):
    """Soyut kitâbe levhası: çerçeve ve düz alan (yazı yok)."""
    al = int(255 * a)
    d.rounded_rectangle([x - 70 * s, y - 42 * s, x + 70 * s, y + 42 * s], radius=10 * s, fill=(214, 196, 160, al), outline=INK8 + (al,), width=int(4 * s))
    d.rounded_rectangle([x - 56 * s, y - 29 * s, x + 56 * s, y + 29 * s], radius=6 * s, outline=(150, 118, 80, al), width=int(3 * s))


def _minber_icon(d, x, y, s, a):
    al = int(255 * a)
    col = (70, 48, 34, al)
    d.polygon([(x - 66 * s, y + 46 * s), (x + 40 * s, y + 46 * s), (x + 40 * s, y - 30 * s), (x + 22 * s, y - 30 * s)], fill=col)
    d.rectangle([x + 22 * s, y - 62 * s, x + 46 * s, y - 30 * s], outline=col, width=int(5 * s))
    d.polygon([(x + 18 * s, y - 62 * s), (x + 50 * s, y - 62 * s), (x + 34 * s, y - 88 * s)], fill=col)


def _scroll_icon(d, x, y, s, a):
    al = int(255 * a)
    d.rectangle([x - 50 * s, y - 34 * s, x + 50 * s, y + 34 * s], fill=(232, 216, 180, al), outline=INK8 + (al,), width=int(4 * s))
    for yy in (y - 34 * s, y + 34 * s):
        d.ellipse([x - 60 * s, yy - 12 * s, x + 60 * s, yy + 12 * s], fill=(204, 180, 136, al), outline=INK8 + (al,), width=int(4 * s))


_BG_YEARS = {}


def s_years(t, dur):
    if 'bg' not in _BG_YEARS:
        _BG_YEARS['bg'] = Image.fromarray((_paper(W * SS, H * SS) * 255).astype(np.uint8)).convert('RGBA')
    im = _BG_YEARS['bg'].copy()
    d = ImageDraw.Draw(im, 'RGBA')
    t1 = cue('s_years', 'kitabe', 0.2)
    t2 = cue('s_years', 'yapimi', 1.2)
    t3 = cue('s_years', 'acilisi', 2.0)
    t4 = cue('s_years', 'onbes', 3.2)
    xl = 0.30 * W * Z
    ys = [0.30 * H * Z, 0.43 * H * Z, 0.56 * H * Z]
    grow = ease((t - t1 + 0.2) / max(t3 - t1 + 0.4, 0.5))
    y_end = ys[0] + (ys[2] - ys[0]) * grow
    d.line([(xl, ys[0]), (xl, y_end)], fill=(110, 70, 40, 230), width=7 * Z)
    rows = [(t1, '1229', 'kapı kitâbesi', _tablet), (t2, '1240-41', 'minber kitâbesi', _minber_icon), (t3, '1243', 'vakfiye', _scroll_icon)]
    for (yy, (tq, year, lab, icon)) in zip(ys, rows):
        a = fade(t, tq - 0.1, 0.35)
        if a <= 0:
            continue
        _dot(d, (xl, yy), a, big=True)
        icon(d, xl - 0.16 * W * Z, yy, Z * 0.9, a)
        S12._label(d, (xl + 0.27 * W * Z, yy - 26 * Z), year, a, 76, col=INK8)
        S12._label(d, (xl + 0.27 * W * Z, yy + 52 * Z), lab, a, 46, col=(110, 70, 40), italic=True)
    a = fade(t, t4 - 0.15, 0.4)
    if a > 0:
        xb = 0.86 * W * Z
        al = int(255 * a)
        d.line([(xb - 24 * Z, ys[0]), (xb, ys[0]), (xb, ys[2]), (xb - 24 * Z, ys[2])], fill=RED8 + (al,), width=6 * Z)
        S12._label(d, (xb - 2 * Z, (ys[0] + ys[2]) / 2 + 150 * Z), '≈ 15 yıl', a, 58, col=RED8)
    return np.clip(S1.post().apply(im.convert('RGB'), wobble=False), 0, 1).astype(np.float32)


# ---------- 16: dârüşşifâ: örtülü avlu, aydınlık feneri, sekizgen havuz ----------
def shaft_on(f, cam, top, r_top, bot, r_bot, a, col=(1.0, 0.92, 0.74)):
    """Tepedeki açıklıktan havuza inen yumuşak ışık hüzmesi."""
    if a <= 0.01:
        return f
    (xt, yt, zt), (xb, yb, zb) = scr(cam, top), scr(cam, bot)
    if zt < 0.5 or zb < 0.5:
        return f
    rt = abs(scr(cam, (top[0] + r_top, top[1], top[2]))[0] - xt)
    rb = abs(scr(cam, (bot[0] + r_bot, bot[1], bot[2]))[0] - xb)
    lay = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(lay)
    d.polygon([(xt - rt, yt), (xt + rt, yt), (xb + rb, yb), (xb - rb, yb)], fill=255)
    d.ellipse([xb - rb, yb - rb * 0.35, xb + rb, yb + rb * 0.35], fill=255)
    m = np.asarray(lay.filter(ImageFilter.GaussianBlur(max(rt, rb) * 0.45)), np.float32) / 255.0
    yy = np.arange(H, dtype=np.float32)[:, None]
    fall = np.clip(1 - (yy - yt) / max(yb - yt, 1) * 0.45, 0.4, 1)
    g = (m * fall * a)[..., None]
    return np.clip(f + g * np.asarray(col)[None, None] * 0.55, 0, 1)


def s_pool(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(-6.1, -5.8, p), lerp(-12.8, -12.6, p), lerp(2.3, 2.5, p)), (0.0, -12.5, lerp(3.5, 3.3, p)), 76, W, H)
    cx, cy = D.POOL_C
    pts = [((cx, cy, 6.5), (1.0, 0.92, 0.74), 6.0), ((cx, cy, 1.0), (0.45, 0.40, 0.30), 4.0), ((-4.0, -9.0, 4.0), (0.30, 0.26, 0.20), 8.0)]
    objs = D.hospital_in(cam, t=t, lit=1.0)
    f = in_render(cam, objs, in_light(pts, warm=0.9))
    f = shaft_on(f, cam, (cx, cy, 7.55), 0.85, (cx, cy, 0.35), 1.25, 0.8)
    ta = cue('s_pool', 'aydinlik', 2.6)
    ts = cue('s_pool', 'sekizgen', 4.2)
    tags = []
    x, y, z = scr(cam, (cx, cy, 7.9))
    if z > 1:
        tags.append((x, y - 40, 'aydınlık feneri', fade(t, ta - 0.1, 0.35), 42))
    x, y, z = scr(cam, (cx, cy - 1.6, 0.5))
    if z > 1:
        tags.append((x, y + 70, 'sekizgen havuz', fade(t, ts - 0.1, 0.35), 42))
    return tag_on(f, tags)


# ---------- 17: soru: dört taçkapıdan hangisi? ----------
CELL_W, CELL_H = 490, 470
CELLS = [(40, 902), (550, 902), (40, 1392), (550, 1392)]


def _cell_cam(key, q):
    sp = D.PORTALS[key]
    c = np.array(sp.P(sp.w / 2, 0.0, sp.proj))
    n = np.array([sp.n[0], sp.n[1], 0.0])
    u = np.array([sp.u[0], sp.u[1], 0.0])
    dist = {'north': 26.0, 'west': 20.0, 'east': 19.0, 'hosp': 23.0}[key] - 1.5 * q
    pos = c + n * dist + u * 2.0 + np.array([0.0, 0.0, 2.0 + sp.z0])
    tgt = c + np.array([0.0, 0.0, sp.h * 0.5 + sp.z0 * 0.5])
    return Cam(tuple(pos), tuple(tgt), 44, CELL_W, CELL_H)


_CELL_LIGHT = {'north': (322, 20), 'west': (240, 18), 'east': (80, 24), 'hosp': (238, 18)}


def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(300, 306, p), lerp(150, 138, p), lerp(64, 58, p), (0.0, 2.0, 8.0), 50)
    sun, light = light_gold(286, 14)
    f = render(cam, div_bd('gold'), light, FOG_GOLD, world(cam, far=600.0, lit=0.4), sun, 0.2)
    im = to_im(f)
    for k, (key, name) in enumerate(PORTAL_NAMES):
        a = fade(t, 0.1 + 0.18 * k, 0.3)
        if a <= 0.01:
            continue
        cc = _cell_cam(key, p)
        b, e = _CELL_LIGHT[key]
        s2, l2 = light_gold(b, e)
        objs = D.complex_ext(cc) + D.town(cc, far=160.0, hill=False)
        cf = render(cc, div_bd('gold'), l2, FOG_GOLD, objs, s2, 0.22)
        cell = Image.fromarray((cf * 255).astype(np.uint8)).convert('RGBA')
        x0, y0 = CELLS[k]
        frame = Image.new('RGBA', (CELL_W + 16, CELL_H + 16), (246, 236, 212, 255))
        frame.paste(cell, (8, 8))
        dd = ImageDraw.Draw(frame)
        fnt = S1.ft('lora_b', 40)
        lab = f'{k + 1} · {name}'
        tw = fnt.getlength(lab)
        dd.rounded_rectangle([14, CELL_H - 56, 14 + tw + 28, CELL_H + 2], radius=10, fill=(246, 236, 212, 235))
        dd.text((28, CELL_H - 52), lab, font=fnt, fill=INK8 + (255,))
        if a < 0.999:
            alpha = frame.getchannel('A').point(lambda v: int(v * a))
            frame.putalpha(alpha)
        im.alpha_composite(frame, (x0 - 8, y0 - 8))
    return to_f(im)


SCENES = {'s_hook': s_hook, 's_map': s_map, 's_name': s_name, 's_found': s_found, 's_plan': s_plan, 's_architect': s_architect,
          's_portals': s_portals, 's_north': s_north, 's_west': s_west, 's_gothic': s_gothic, 's_naves': s_naves, 's_vaults': s_vaults,
          's_dome': s_dome, 's_minber': s_minber, 's_years': s_years, 's_pool': s_pool, 's_question': s_question}
