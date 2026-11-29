# Short 08 (Eyüp Sultan: "Peygamber'in ev sahibi") sahneleri; kendi motorumuzla.
# Sahâbî, Peygamberimiz, padişahlar ve hiçbir kişi çizilmez; kuşatma sahnelerinde savaş gösterilmez (uzakta yelkenliler,
# surlar, çadırlar). Türbenin içi çizilmez. Bilgiler: TDV İslâm Ansiklopedisi, "Ebû Eyyûb el-Ensârî", "Eyüp",
# "Eyüp Sultan Külliyesi". Çizimler temsilîdir.
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v02 as S2  # noqa: E402
import scenes_v03 as S3  # noqa: E402
import scenes_v06 as S6  # noqa: E402
import scenes_v07 as S7  # noqa: E402
from sb.geo import Painter, Light, nrm  # noqa: E402
from sb import eyup as EY  # noqa: E402
from sb import medina as MD  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
Z = SS
V8 = os.path.join(S1.WORK, 'v08')
try:
    TIM = json.load(open(os.path.join(V8, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f, chip = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f, S6.chip


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def ist_bd(kind):
    if kind == 'day':
        return S1.sky_backdrop('ist_day', [(0, (0.44, 0.60, 0.80)), (0.4, (0.70, 0.78, 0.86)), (0.53, (0.92, 0.90, 0.84)),
                                           (0.56, (0.93, 0.91, 0.85)), (1, (0.52, 0.54, 0.46))],
                               cloud=(0.3, (0.99, 0.98, 0.96), 0.5), ridge_cols=((0.72, 0.76, 0.74), (0.58, 0.64, 0.58)), yaw_deg=0, seed=401)
    if kind == 'gold':
        return S1.sky_backdrop('ist_gold', [(0, (0.40, 0.48, 0.70)), (0.36, (0.80, 0.70, 0.66)), (0.5, (0.99, 0.80, 0.56)),
                                            (0.56, (1.0, 0.86, 0.62)), (1, (0.50, 0.44, 0.38))],
                               cloud=(0.24, (1.0, 0.86, 0.74), 0.45), ridge_cols=((0.76, 0.64, 0.58), (0.60, 0.52, 0.46)), yaw_deg=0, seed=403,
                               sun=(0.32, 0.54, (1.0, 0.78, 0.48)))
    if kind == 'dusk':
        return S1.sky_backdrop('ist_dusk', [(0, (0.18, 0.22, 0.42)), (0.32, (0.44, 0.36, 0.54)), (0.5, (0.94, 0.56, 0.42)),
                                            (0.56, (0.99, 0.70, 0.48)), (1, (0.30, 0.26, 0.26))],
                               cloud=(0.26, (0.90, 0.56, 0.52), 0.5), ridge_cols=((0.50, 0.40, 0.46), (0.36, 0.30, 0.36)), yaw_deg=0, seed=405)
    return S1.sky_backdrop('ist_night', [(0, (0.04, 0.06, 0.15)), (0.4, (0.09, 0.12, 0.25)), (0.53, (0.20, 0.22, 0.35)),
                                         (0.56, (0.24, 0.24, 0.35)), (1, (0.08, 0.08, 0.11))],
                           ridge_cols=((0.14, 0.16, 0.22), (0.10, 0.11, 0.16)), yaw_deg=0, seed=407)


def light_gold():
    sun = nrm((0.80, -0.35, 0.30))
    return sun, Light(sun=sun, sun_col=(1.22, 0.96, 0.70), sky=(0.42, 0.44, 0.54), gnd=(0.40, 0.36, 0.30))


def light_day():
    sun = nrm((0.45, -0.60, 0.66))
    return sun, Light(sun=sun, sun_col=(1.10, 1.0, 0.88), sky=(0.44, 0.48, 0.58), gnd=(0.38, 0.38, 0.32))


def light_night(lamp=None):
    sun = nrm((-0.35, 0.45, 0.62))
    pts = [lamp] if lamp is not None else []
    return sun, Light(sun=sun, sun_col=(0.40, 0.44, 0.62), sky=(0.15, 0.17, 0.27), gnd=(0.08, 0.08, 0.10), points=pts)


def light_dusk():
    sun = nrm((-0.80, -0.30, 0.20))
    return sun, Light(sun=sun, sun_col=(1.08, 0.66, 0.46), sky=(0.34, 0.32, 0.44), gnd=(0.30, 0.24, 0.22))


FOG_DAY = (np.array([0.92, 0.91, 0.87]), (250.0, 1400.0))
FOG_GOLD = (np.array([0.98, 0.88, 0.74]), (250.0, 1300.0))
FOG_NIGHT = (np.array([0.10, 0.11, 0.18]), (200.0, 1000.0))
FOG_DUSK = (np.array([0.78, 0.60, 0.56]), (250.0, 1300.0))
GROUND = (0.66, 0.64, 0.52)


def render(cam, bg, light, fog, objs, sun=None, shadow=0.0, water=True, wtint=None, sand=GROUND, extra=None):
    pt = Painter(cam, ss=SS, bg=bg, ink_a=0.7)
    pt.fog = fog
    base = [S2.ground(sand=sand)]
    if water:
        base.append(EY.water_face(tint=wtint))
    pt.draw(pt.order(base), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    f = S1.post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


def bg_of(kind, cam, stars=0.0, t=0.0):
    bd = ist_bd(kind)
    if stars > 0:
        return S7.sky_img(bd, cam, stars=stars, t=t)
    return bd.view(cam, SS)


_RB = np.random.default_rng(81)
BIRDS = [(_RB.uniform(-0.2, 1.0), _RB.uniform(0.08, 0.34), _RB.uniform(0.8, 1.4), _RB.uniform(0, 6.28)) for _ in range(16)]


def birds_on(f, t, a=1.0, col=(50, 40, 40)):
    """Uçan güvercin ve martı sürüsü (2B, uzak)."""
    if a <= 0:
        return f
    im = to_im(f)
    d = ImageDraw.Draw(im, 'RGBA')
    for (x0, y0, s, ph) in BIRDS:
        x = ((x0 + t * 0.045 * s) % 1.3 - 0.15) * W
        y = (y0 + 0.01 * math.sin(t * 1.3 + ph)) * H
        flap = math.sin(t * 9.0 * s + ph)
        w = 13 * s
        d.line([(x - w, y - 4 * flap), (x, y + 2), (x + w, y - 4 * flap)], fill=col + (int(220 * a),), width=3, joint='curve')
    return to_f(im)


def mosque_scene(cam, lit=0.0, trees=True):
    objs = EY.mosque_1800(cam, lit=lit) + EY.turbe(cam, lit=lit) + EY.town(cam, S1.visible)
    if trees:
        objs += EY.plane_tree(cam, -9.0, 47.0, 22.0, 1) + EY.plane_tree(cam, 10.0, 34.0, 20.0, 2)
    return objs


# ---------- 1: kanca: Haliç'ten Eyüp Sultan Camii ----------
def scene_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(130, 124, p), lerp(160, 138, p), lerp(22, 26, p), (6, 16, 13), 46)
    sun, light = light_gold()
    f = render(cam, bg_of('gold', cam), light, FOG_GOLD, mosque_scene(cam), sun, 0.3, wtint=(0.46, 0.52, 0.56))
    return birds_on(f, t, 0.8)


# ---------- 2-3: Medine'de ev; hicret yolu evin yakınında biter ----------
NEAR_P = [(-14, 8, 9.0, 21), (12, 12, 10.0, 22), (-22, -12, 8.5, 23), (16, -8, 9.5, 24), (-20, 4, 10.0, 25), (6, 20, 8.0, 26)]
ROUTE_H = [(lerp(-4, 0.5, s) + 3 * math.sin(s * 4), lerp(-120, -8.5, s), 0.05) for s in np.linspace(0, 1, 50)]


def medina_objs(cam, t):
    objs = [EY.medina_house(cam, 0, 0)]
    for (x, y, h, sd) in NEAR_P:
        if S1.visible(cam, (x, y, h / 2), 200):
            objs.append(MD.palm(cam, x, y, h, t, sd))
    objs += S2.scenery(cam, t, palms=True, houses=True, house_scale=0.7)
    return objs


def scene_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(200, 194, p), lerp(70, 62, p), lerp(26, 22, p), (0, 0, 3), 46)
    sun, light = S3.light_golden()
    return render(cam, S2.dawn_bd().view(cam, SS), light, (np.array([0.96, 0.86, 0.74]), (60.0, 360.0)), medina_objs(cam, t), sun, 0.3,
                  water=False, sand=(0.84, 0.74, 0.60))


def scene_house(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(206, 214, p), lerp(46, 36, p), lerp(14, 11, p), (0, -2, 3), 46)
    sun, light = S3.light_day()
    f = render(cam, S2.day_bd().view(cam, SS), light, (np.array([0.94, 0.91, 0.85]), (60.0, 360.0)), medina_objs(cam, t), sun, 0.3,
               water=False, sand=(0.85, 0.77, 0.63))
    return S6.path_on(f, cam, ROUTE_H, ease((t - 0.4) / 2.4), a=0.9)


# ---------- 4: gazveler ve vahiy kâtipliği (parşömen) ----------
def _parch(seed=411):
    bg = np.ones((H, W, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(H // 4, W // 4, [(120, .6), (40, .4)], seed)
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    return bg * (0.95 + 0.07 * st)[..., None]


def scene_gazve(t, dur):
    im = to_im(_parch())
    d = ImageDraw.Draw(im, 'RGBA')
    tu, th, tb, tv = cue('e_gazve', 'uhud', 0.9), cue('e_gazve', 'hendek', 1.5), cue('e_gazve', 'butun', 2.9), cue('e_gazve', 'vahiy', 4.6)
    rows = [('Bedir', 0.15, 560), ('Uhud', tu, 680), ('Hendek', th, 800), ('Hayber', tb, 920), ('Mekke’nin fethi', tb + 0.25, 1040),
            ('Huneyn', tb + 0.5, 1160)]
    fnt = S1.ft('lora_b', 60)
    for (txt, t0, y) in rows:
        a = fade(t, t0 - 0.1, 0.3)
        if a <= 0:
            continue
        x = W * 0.5 + (1 - a) * 60
        tw = fnt.getlength(txt)
        d.rounded_rectangle([x - tw / 2 - 30, y - 44, x + tw / 2 + 30, y + 44], radius=22, fill=_a(CREAM, 0.95 * a), outline=_a(BROWN, a), width=4)
        d.text((x - tw / 2, y - 38), txt, font=fnt, fill=_a(INK, a))
    # vahiy kâtibi: kamış kalem ve hokka (yazı yok)
    a = fade(t, tv - 0.1, 0.35)
    if a > 0:
        cx, cy = W * 0.5, 1480
        d.ellipse([cx - 150, cy - 30, cx - 70, cy + 40], fill=_a((40, 34, 40), a), outline=_a(INK, a), width=3)
        ang = math.radians(-60)
        tip = (cx - 40, cy + 30)
        end = (tip[0] + 260 * math.cos(ang), tip[1] + 260 * math.sin(ang))
        nx, ny = -math.sin(ang), math.cos(ang)
        d.polygon([tip, (end[0] + 9 * nx, end[1] + 9 * ny), (end[0] - 9 * nx, end[1] - 9 * ny)], fill=_a((158, 112, 62), a), outline=_a(INK, a))
        f2 = S1.ft('lora_b', 58)
        txt = 'vahiy kâtibi'
        tw = f2.getlength(txt)
        d.text((cx + 60 - tw / 2 + 60, cy - 30), txt, font=f2, fill=_a(BROWN, a))
    return to_f(im)


# ---------- 5: her yıl bir sefer (harita) ----------
DEST = [('Şam', (36.3, 33.5)), ('Mısır', (31.24, 30.04)), ('Kıbrıs', (33.4, 35.1)), ('İstanbul', (28.98, 41.01))]
MED = (39.611, 24.468)


def scene_years(t, dur):
    im = S1.map_canvas()
    mp = S1.mxy(*MED)
    ist = S1.mxy(*DEST[3][1])
    center = ((mp[0] + ist[0]) / 2 + 40, (mp[1] + ist[1]) / 2)
    scale = lerp(0.50, 0.53, ease(t / max(dur, 1e-6)))
    cx, cy = center
    x0 = cx - (W / 2) / scale
    y0 = cy - (H * 0.52) / scale
    big = im.transform((W * Z, H * Z), Image.AFFINE, (1 / (scale * Z), 0, x0, 0, 1 / (scale * Z), y0), resample=Image.BICUBIC, fillcolor=(236, 222, 190))
    d = ImageDraw.Draw(big, 'RGBA')
    X = S1.map_view_xf(center, scale)
    SZ = lambda q: (X(q)[0] * Z, X(q)[1] * Z)
    ink = tuple(int(v * 255) for v in S1.INKM)
    red = (150, 46, 32)
    for k, (name, ll) in enumerate(DEST):
        t0 = 0.15 + 0.55 * k
        s = ease((t - t0) / 0.6)
        if s <= 0:
            continue
        pts = S1.arc_pts(mp, S1.mxy(*ll), 0.12 if k < 3 else -0.1, 50)
        n = max(2, int(len(pts) * s))
        col = red if k == 3 else (120, 90, 60)
        w = 7 if k == 3 else 4
        acc = 0.0
        seg = [SZ(q) for q in pts[:n]]
        for j in range(len(seg) - 1):
            p_, q_ = seg[j], seg[j + 1]
            L = math.hypot(q_[0] - p_[0], q_[1] - p_[1])
            if int(acc / (22 * Z)) % 2 == 0:
                d.line([p_, q_], fill=col + (230,), width=w * Z)
            acc += L
        if s >= 1:
            x, y = SZ(S1.mxy(*ll))
            d.ellipse([x - 10 * Z, y - 10 * Z, x + 10 * Z, y + 10 * Z], fill=col + (255,), outline=ink + (255,), width=3 * Z)
            fnt = S1.ft('lora_b', (54 if k == 3 else 42) * Z)
            tw = fnt.getlength(name)
            ty = y + (-90 if k == 3 else 24) * Z
            d.text((x - tw / 2, ty), name, font=fnt, fill=(250, 242, 224, 210), stroke_width=6 * Z, stroke_fill=(250, 242, 224, 210))
            d.text((x - tw / 2, ty), name, font=fnt, fill=ink + (255,))
    x, y = SZ(mp)
    d.ellipse([x - 12 * Z, y - 12 * Z, x + 12 * Z, y + 12 * Z], fill=(214, 168, 70, 255), outline=ink + (255,), width=3 * Z)
    fnt = S1.ft('lora_b', 50 * Z)
    tw = fnt.getlength('Medine')
    d.text((x - tw / 2, y + 26 * Z), 'Medine', font=fnt, fill=(250, 242, 224, 210), stroke_width=6 * Z, stroke_fill=(250, 242, 224, 210))
    d.text((x - tw / 2, y + 26 * Z), 'Medine', font=fnt, fill=ink + (255,))
    f = S1.post().apply(big, wobble=False)
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- 6-9: surlar, 669, kabir, rivayetteki kubbe, 1453 ----------
def walls_scene(cam, t, ships=0.0, tents=0.0, grave=False, canopy=0.0, lamp=0.0):
    objs = EY.land_walls()
    if ships > 0:
        for k, (x, y, rot) in enumerate(((95, -70, 2.2), (120, -10, 2.0), (140, -130, 2.5), (90, 40, 1.9), (150, 70, 2.3))):
            objs.append(EY.ship(cam, x + 3 * math.sin(t * 0.4 + k), y, rot, 1.2))
    if grave:
        objs.append(EY.grave(cam))
    if canopy > 0.01:
        objs.append(EY.canopy(cam, lamp=lamp))
    if tents > 0:
        r = np.random.default_rng(5)
        for k in range(60):
            x = r.uniform(-230, -100); y = r.uniform(-170, 50)
            if math.hypot(x - EY.GRAVE[0], y - EY.GRAVE[1]) < 30:
                continue
            objs.append(EY.tent(cam, x, y, r.uniform(2.6, 3.6), r.uniform(4.0, 5.5), col=(0.94, 0.90, 0.82) if k % 3 else (0.84, 0.30, 0.24)))
    return objs


def walls_water():
    """Surların doğusunda Haliç (bu sahnelerde dünya: surlar x=0, su doğuda)."""
    from sb.geo import Face, Obj
    pts = [(60, -700, 0.02), (900, -700, 0.02), (900, 300, 0.02), (60, 300, 0.02)]
    return Obj([Face(pts, EY.WATER, ink=False)], closed=False, layer=0, sort=False)


def render_walls(cam, bg, light, fog, objs, sun=None, shadow=0.0):
    pt = Painter(cam, ss=SS, bg=bg, ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([S2.ground(sand=GROUND), walls_water()]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def scene_siege(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(176, 170, p), lerp(250, 225, p), lerp(34, 30, p), (55, -110, 10), 46)
    sun, light = light_gold()
    k = fade(t, cue('e_siege', 'kusatma', 3.6), 2.5)
    bg = Image.blend(ist_bd('gold').view(cam, SS).convert('RGB'), ist_bd('dusk').view(cam, SS).convert('RGB'), k)
    return render_walls(cam, bg, light, FOG_GOLD, walls_scene(cam, t, ships=1.0), sun, 0.25)


def scene_grave(t, dur):
    p = ease(t / max(dur, 1e-6))
    gx, gy = EY.GRAVE
    cam = S3.cam_at(lerp(232, 226, p), lerp(16, 13, p), lerp(4.0, 3.4, p), (gx + 2, gy, 0.8), 46)
    sun, light = light_night()
    f = render_walls(cam, S7.sky_img(ist_bd('night'), cam, stars=1.0, t=t), light, FOG_NIGHT, walls_scene(cam, t, grave=True))
    xy, z = cam.proj(np.array([(gx, gy, 1.2)], float))
    return tag_on(f, [(xy[0][0], xy[0][1] - 120, 'surlara yakın', fade(t, 0.8, 0.4), 38)])


def scene_canopy(t, dur):
    p = ease(t / max(dur, 1e-6))
    gx, gy = EY.GRAVE
    cam = S3.cam_at(lerp(244, 236, p), lerp(24, 20, p), lerp(6, 5.5, p), (gx + 3, gy, 2.0), 46)
    tk, tl = cue('e_canopy', 'kubbe', 3.7), cue('e_canopy', 'kandil', 5.7)
    lamp = fade(t, tl - 0.2, 0.6)
    sun, light = light_night(((gx, gy, 2.2), (1.2 * lamp, 0.85 * lamp, 0.45 * lamp), 6.0) if lamp > 0 else None)
    can = fade(t, tk - 0.3, 0.8)
    objs = walls_scene(cam, t, grave=True, canopy=can, lamp=lamp)
    f = render_walls(cam, S7.sky_img(ist_bd('night'), cam, stars=1.0, t=t), light, FOG_NIGHT, objs)
    if lamp > 0:
        f = glow_on(f, cam, [((gx, gy, 2.2), 1.2, 0.9 * lamp)], col=(1.0, 0.80, 0.42))
    xy, z = cam.proj(np.array([(gx, gy, 5.6)], float))
    return tag_on(f, [(xy[0][0], xy[0][1] - 90, 'rivayet', fade(t, 0.6, 0.4), 36)])


def scene_1453(t, dur):
    p = ease(t / max(dur, 1e-6))
    gx, gy = EY.GRAVE
    cam = S3.cam_at(lerp(262, 256, p), lerp(250, 225, p), lerp(46, 40, p), (gx + 30, gy, 2), 46)
    sun, light = light_day()
    f = render_walls(cam, ist_bd('day').view(cam, SS), light, FOG_DAY, walls_scene(cam, t, tents=1.0), sun, 0.25)
    ti = cue('e_1453', 'ilan', 5.3)
    g = fade(t, ti - 0.6, 0.6)
    f = glow_on(f, cam, [((gx, gy, 0.5), 4.0, 0.9 * g)], col=(1.0, 0.82, 0.44))
    xy, z = cam.proj(np.array([(gx, gy, 0.5)], float))
    return tag_on(f, [(xy[0][0], xy[0][1] + 110, 'kabrin yeri', g, 38)])


# ---------- 10: türbe ve 1458 camisi ----------
def scene_1458(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(150, 142, p), lerp(170, 150, p), lerp(60, 52, p), (0, 20, 8), 46)
    sun, light = light_day()
    tc = cue('e_1458', 'cami', 2.2)
    tb = fade(t, 0.1, 0.7)
    objs = EY.turbe_old(cam) if tb > 0.5 else []
    m = fade(t, tc - 0.4, 1.0)
    if m > 0:
        objs += EY.mosque_1458(cam, sink=1 - m)
    objs += [EY.minaret(cam, mx, my, Hm=48.0 * max(0.05, m), col=EY.STONE_W * 0.98, base_h=11.0 * max(0.2, m)) for (mx, my) in EY.MINS] if m > 0.05 else []
    objs += EY.town(cam, S1.visible) + EY.plane_tree(cam, -9.0, 47.0, 18.0, 1)
    f = render(cam, ist_bd('day').view(cam, SS), light, FOG_DAY, objs, sun, 0.3)
    xy, z = cam.proj(np.array([(0.0, 44.0, 9.0)], float))
    return tag_on(f, [(xy[0][0], xy[0][1] - 90, 'türbe', fade(t, 0.6, 0.4), 38)])


# ---------- 11: kılıç kuşanma (2B: çini duvar önünde yastık ve kılıç) ----------
def _sword_base():
    w, h = W * Z, H * Z
    im = Image.new('RGB', (w, h), (236, 236, 230))
    d = ImageDraw.Draw(im, 'RGBA')
    tile = 150 * Z
    for j in range(0, h // tile + 2):
        for i in range(0, w // tile + 2):
            x, y = i * tile, j * tile
            col = (40, 76, 150) if (i + j) % 2 == 0 else (36, 128, 136)
            d.rectangle([x, y, x + tile, y + tile], fill=(240, 240, 234), outline=(150, 160, 170), width=2 * Z)
            cx, cy = x + tile / 2, y + tile / 2
            for k in range(8):
                a = k * math.pi / 4
                px, py = cx + math.cos(a) * tile * 0.26, cy + math.sin(a) * tile * 0.26
                d.ellipse([px - tile * 0.09, py - tile * 0.09, px + tile * 0.09, py + tile * 0.09], fill=col)
            d.ellipse([cx - tile * 0.12, cy - tile * 0.12, cx + tile * 0.12, cy + tile * 0.12], fill=(200, 60, 50))
            for (qx, qy) in ((x, y), (x + tile, y), (x, y + tile), (x + tile, y + tile)):
                d.ellipse([qx - tile * 0.1, qy - tile * 0.1, qx + tile * 0.1, qy + tile * 0.1], fill=col)
    im = Image.blend(im, Image.new('RGB', (w, h), (120, 100, 80)), 0.12)
    return im


def sword_base():
    return S1.cached_img('eyup_tiles_v1', _sword_base)


def scene_sword(t, dur):
    im = sword_base().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    k = ease(t / max(dur, 1e-6))
    # alçak ceviz sehpa ve kadife yastık
    cx, cy = W / 2, 1000 + 10 * (1 - k)
    d.rectangle([(cx - 360) * Z, (cy + 70) * Z, (cx + 360) * Z, (cy + 130) * Z], fill=(104, 66, 42, 255), outline=(60, 36, 22, 255), width=3 * Z)
    for lx in (-330, 300):
        d.rectangle([(cx + lx) * Z, (cy + 130) * Z, (cx + lx + 30) * Z, (cy + 300) * Z], fill=(92, 58, 36, 255))
    d.rounded_rectangle([(cx - 300) * Z, (cy - 40) * Z, (cx + 300) * Z, (cy + 80) * Z], radius=50 * Z, fill=(150, 30, 40, 255), outline=(90, 16, 24, 255), width=4 * Z)
    for (ex, ey) in ((-300, -40), (300, -40), (-300, 80), (300, 80)):
        d.ellipse([(cx + ex - 16) * Z, (cy + ey - 16) * Z, (cx + ex + 16) * Z, (cy + ey + 16) * Z], fill=(214, 168, 70, 255))
    # kılıç (kında), hafif eğri; yastığın üstünde
    a = fade(t, 0.3, 0.6)
    pts_top, pts_bot = [], []
    for s_ in np.linspace(0, 1, 40):
        x = cx - 300 + 700 * s_
        y = cy - 50 - 90 * s_ * s_
        th = 22 * (1 - 0.35 * s_)
        pts_top.append((x * Z, (y - th) * Z)); pts_bot.append((x * Z, (y + th) * Z))
    d.polygon([(q[0] + 6 * Z, q[1] + 14 * Z) for q in pts_top + pts_bot[::-1]], fill=(40, 20, 16, int(90 * a)))
    d.polygon(pts_top + pts_bot[::-1], fill=(46, 32, 30, int(255 * a)), outline=(214, 168, 70, int(255 * a)))
    for s_ in (0.12, 0.5, 0.97):
        x = cx - 300 + 700 * s_
        y = cy - 50 - 90 * s_ * s_
        d.rectangle([(x - 12) * Z, (y - 24) * Z, (x + 12) * Z, (y + 24) * Z], fill=(214, 168, 70, int(255 * a)))
    hx, hy = cx - 300, cy - 50
    d.rectangle([(hx - 20) * Z, (hy - 56) * Z, (hx - 4) * Z, (hy + 56) * Z], fill=(214, 168, 70, int(255 * a)))
    d.rounded_rectangle([(hx - 170) * Z, (hy - 17) * Z, (hx - 20) * Z, (hy + 17) * Z], radius=12 * Z, fill=(96, 54, 32, int(255 * a)))
    for kk in range(6):
        gx_ = hx - 160 + kk * 24
        d.line([(gx_ * Z, (hy - 16) * Z), ((gx_ + 12) * Z, (hy + 16) * Z)], fill=(70, 38, 22, int(255 * a)), width=3 * Z)
    d.ellipse([(hx - 196) * Z, (hy - 24) * Z, (hx - 150) * Z, (hy + 24) * Z], fill=(214, 168, 70, int(255 * a)))
    f = S1.post().apply(im, wobble=False)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = np.clip(1 - 0.55 * (((xx - W / 2) / W) ** 2 + ((yy - H * 0.52) / H) ** 2) * 2.4, 0.45, 1)
    return np.clip(f * vig[..., None], 0, 1).astype(np.float32)


# ---------- 12: 1766 depremi, 1798 yıkım, 1800 yeni cami; eski minareler ----------
def _crack_lines(cam, seed=3):
    r = np.random.default_rng(seed)
    lines = []
    for k in range(7):
        x = r.uniform(-12, 12); z = r.uniform(4, 12)
        pts = [(x, -15.05, z)]
        for _ in range(6):
            x += r.uniform(-1.2, 1.2); z -= r.uniform(0.6, 1.4)
            pts.append((x, -15.05, max(0.2, z)))
        lines.append(pts)
    return lines


CRACK_PTS = _crack_lines(None)


def scene_rebuild(t, dur):
    p = ease(t / max(dur, 1e-6))
    t98, tse, t00, tes = cue('e_rebuild', 'y1798', 2.8), cue('e_rebuild', 'selim', 5.7), cue('e_rebuild', 'y1800', 7.5), cue('e_rebuild', 'eski', 9.4)
    shake = (1 - fade(t, 1.8, 0.5)) * fade(t, 0.1, 0.2)
    jx = shake * 1.6 * math.sin(t * 37.0); jy = shake * 1.2 * math.sin(t * 29.0 + 1)
    cam = S3.cam_at(lerp(164, 156, p), lerp(150, 138, p), lerp(56, 50, p), (jx, 12 + jy, 10), 46)
    sun, light = light_day()
    sink = fade(t, t98, 1.6)
    grow = fade(t, tse - 0.2, 1.8)
    objs = []
    if sink < 1.0:
        objs += EY.mosque_1458(cam, sink=sink)
    if grow > 0:
        objs += EY.mosque_1800(cam, grow=grow, minarets=False, domes=fade(t, tse + 1.5, 1.6))
        objs += EY.turbe(cam)
    else:
        objs += EY.turbe_old(cam)
    objs += [EY.minaret(cam, mx, my, Hm=48.0, col=EY.STONE_W * 0.98, base_h=11.0) for (mx, my) in EY.MINS]
    objs += EY.town(cam, S1.visible) + EY.plane_tree(cam, 10.0, 34.0, 20.0, 2)
    f = render(cam, ist_bd('day').view(cam, SS), light, FOG_DAY, objs, sun, 0.3)
    ca = fade(t, 0.3, 0.4) * (1 - sink)
    if ca > 0:
        im = to_im(f)
        d = ImageDraw.Draw(im, 'RGBA')
        for pts in CRACK_PTS:
            xy, z = cam.proj(np.array(pts, float))
            d.line([tuple(q) for q in xy], fill=(40, 30, 26, int(220 * ca)), width=3)
        f = to_f(im)
    if 0 < sink < 1:
        dust = []
        for k in range(8):
            dust.append(((-12 + 3.4 * k, -4 + 2 * math.sin(k), 3 + 4 * sink), 6.0, 0.35 * math.sin(math.pi * sink)))
        f = glow_on(f, cam, dust, col=(0.86, 0.80, 0.70))
    items = []
    ae = fade(t, tes - 0.1, 0.4)
    if ae > 0:
        for (mx, my) in EY.MINS:
            xy, z = cam.proj(np.array([(mx, my, 50.0)], float))
            items.append((xy[0][0], xy[0][1] - 40, 'eski minare', ae, 34))
        f = glow_on(f, cam, [((mx, my, 30.0), 4.0, 0.5 * ae) for (mx, my) in EY.MINS], col=(1.0, 0.86, 0.52))
    return tag_on(f, items)


# ---------- 13: soru: akşam, Haliç ve güvercinler ----------
def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(118, 112, p), lerp(185, 165, p), lerp(30, 34, p), (0, 22, 16), 46)
    sun, light = light_dusk()
    f = render(cam, bg_of('dusk', cam), light, FOG_DUSK, mosque_scene(cam, lit=0.8), sun, 0.2, wtint=(0.42, 0.36, 0.44))
    f = glow_on(f, cam, [((mx, my, 38.0), 2.5, 0.5) for (mx, my) in EY.MINS], col=(1.0, 0.84, 0.5))
    return birds_on(f, t, 0.9, col=(40, 32, 40))


SCENES = {'e_hook': scene_hook, 'e_name': scene_name, 'e_house': scene_house, 'e_gazve': scene_gazve, 'e_years': scene_years,
          'e_siege': scene_siege, 'e_grave': scene_grave, 'e_canopy': scene_canopy, 'e_1453': scene_1453, 'e_1458': scene_1458,
          'e_sword': scene_sword, 'e_rebuild': scene_rebuild, 'e_question': scene_question}
