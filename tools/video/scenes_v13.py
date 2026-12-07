# 13 Mescid-i Kıbleteyn Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Peygamberimiz, ashap ve cemaat çizilmez: yalnız mekân, yön oku ve haritalar. Âyet meali yalnız seslendirmede ve altyazıda
# (TDV "Kıble" maddesindeki meal); Arapça yazı ve yazı taklidi yok.
# Bilgi: TDV İslâm Ansiklopedisi "Mescid-i Kıbleteyn", "Kıble".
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
import scenes_v12 as S12  # noqa: E402
from sb.geo import Light, Painter, nrm  # noqa: E402
from sb import kibleteyn as Q  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
V13 = os.path.join(S1.WORK, 'v13')
try:
    TIM = json.load(open(os.path.join(V13, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
line_glow = S12.line_glow
INK8 = tuple(int(c * 255) for c in S1.INKM)
RED8 = (150, 46, 32)
GOLD8 = (226, 168, 60)
GRAY8 = (120, 112, 104)

FOG_DAY = (np.array([0.95, 0.91, 0.84]), (160.0, 900.0))
FOG_MORN = (np.array([0.96, 0.88, 0.78]), (160.0, 900.0))
FOG_GOLD = (np.array([0.97, 0.84, 0.68]), (150.0, 850.0))
FOG_DUSK = (np.array([0.70, 0.56, 0.54]), (170.0, 900.0))
GROUND = Q.ground()
GROUND_P = Q.ground(paved=(-62.0, 62.0, -62.0, 62.0))


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def light_noon():
    sun = nrm((0.22, -0.32, 0.92))
    return sun, Light(sun=sun, sun_col=(1.14, 1.04, 0.90), sky=(0.46, 0.50, 0.60), gnd=(0.42, 0.37, 0.31))


def light_morning():
    sun = nrm((0.84, -0.22, 0.42))
    return sun, Light(sun=sun, sun_col=(1.18, 0.98, 0.78), sky=(0.46, 0.48, 0.58), gnd=(0.42, 0.36, 0.30))


def light_gold():
    sun = nrm((-0.82, -0.28, 0.30))
    return sun, Light(sun=sun, sun_col=(1.18, 0.82, 0.56), sky=(0.42, 0.42, 0.54), gnd=(0.40, 0.33, 0.28))


def light_dusk(lit=0.0):
    sun = nrm((-0.88, 0.10, 0.16))
    pts = []
    if lit > 0:
        for (mx, my) in Q.MINS:
            pts.append(((mx, my, 30.0), (0.55 * lit, 0.42 * lit, 0.22 * lit), 24.0))
        pts.append(((0.0, 8.0, 5.0), (0.65 * lit, 0.50 * lit, 0.28 * lit), 46.0))
        pts.append(((0.0, -14.0, 12.0), (0.40 * lit, 0.32 * lit, 0.20 * lit), 40.0))
    return sun, Light(sun=sun, sun_col=(1.02, 0.64, 0.46), sky=(0.34, 0.33, 0.46), gnd=(0.32, 0.26, 0.24), points=pts)


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0, under=None, paved=False):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([GROUND_P if paved else GROUND] + (under or [])), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def scr(cam, p):
    xy, z = cam.proj(np.array([p], float))
    return float(xy[0][0]), float(xy[0][1]), float(z[0])


def rays(f, t, a, cx=W * 0.62, cy=-H * 0.10):
    """Yukarıdan inen yumuşak ışık huzmeleri."""
    if a <= 0:
        return f
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    ang = np.arctan2(yy - cy, xx - cx)
    rr = np.hypot(xx - cx, yy - cy)
    beams = (0.5 + 0.5 * np.sin(ang * 31 + t * 0.5)) ** 6 * np.exp(-rr / 1500)
    g = np.asarray(Image.fromarray((np.clip(beams, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    g = g * a * 0.34
    return 1 - (1 - f) * (1 - g[..., None] * np.array([1.0, 0.90, 0.66], np.float32)[None, None])


def first_world(cam, t, era='first', far=260, stone=False, wall=1.0, canopy=1.0):
    return Q.first(cam, wall=wall, canopy=canopy, stone=stone) + Q.scenery(cam, t, S1.visible, era, far=far)


# ---------- 1: kanca: ilk mescidin avlusunda yön oku kuzeyden (Kudüs) güneye (Kâbe) döner ----------
def s_hook(t, dur):
    tc = cue('s_hook', 'turn', 2.0)
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(198, 186, p), lerp(31, 27, p), lerp(42, 38, p), (0.0, 0.5, 0.0), 54)
    sun, light = light_noon()
    s = ease((t - tc) / 0.95)
    flash = math.exp(-max(0.0, t - tc - 0.95) / 0.7) if s >= 1 else 0.0
    arr, tip = Q.arrow(180.0 * s, emit=0.55 + 0.35 * flash)
    f = render(cam, S2.day_bd(), light, FOG_DAY, first_world(cam, t), sun, 0.35, under=[arr])
    f = glow_on(f, cam, [((tip[0], tip[1], 0.3), 2.2, 0.45 + 0.4 * flash)])
    xn, yn, _ = scr(cam, (0.0, 14.5, 0.5))
    xs, ys, _ = scr(cam, (0.0, -14.5, 0.5))
    return tag_on(f, [(xn, max(yn - 30, H * 0.27), 'Kudüs', 1 - fade(t, tc + 0.1, 0.4), 46),
                      (xs, min(ys + 10, H * 0.58), 'Kâbe', fade(t, tc + 0.7, 0.4), 46)])


# ---------- 2: bugünkü mescit (1987), sabah ----------
def s_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(352, 4, p), lerp(168, 146, p), lerp(44, 38, p), (0.0, -14.0, 14.0), 48)
    sun, light = light_morning()
    objs = Q.modern(cam) + Q.scenery(cam, t, S1.visible, 'modern', far=380)
    f = render(cam, S2.dawn_bd(), light, FOG_MORN, objs, sun, 0.35, paved=True)
    ti = cue('s_name', 'iki', 3.6)
    a = fade(t, ti, 0.5) * 0.55
    return glow_on(f, cam, [((cx, cy, 16.0), 4.0, a) for (cx, cy) in Q.DOMES])


# ---------- 3: Medine haritası: Mescid-i Nebevî'nin 5 km kuzeybatısı, Vebere harresi ----------
KM = 170.0
NEB_M = (770.0, 1080.0)
KIB_M = (NEB_M[0] - 3.26 * KM, NEB_M[1] - 1.89 * KM)
UHUD_M = (NEB_M[0] + 0.6 * KM, NEB_M[1] - 5.0 * KM)


def _harra_edge(y):
    return KIB_M[0] + 34 - 0.12 * (y - KIB_M[1])


def _med_base():
    w, h = W, H
    c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 131)
    c *= (0.95 + 0.08 * st)[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n2 = PT.fbm(h, w, [(260, .6), (90, .4)], 132)
    harra = np.clip((_harra_edge(yy) + 110 * (n2 - 0.5) - xx) / 55, 0, 1)
    PT.wash(c, harra, (0.30, 0.27, 0.26), density=0.62, edge=0.4, var=0.3, seed=133, edge_r=8)
    town = np.clip(1 - np.hypot(xx - NEB_M[0], (yy - NEB_M[1]) * 1.1) / 230, 0, 1)
    PT.wash(c, town, (0.82, 0.70, 0.54), density=0.35, edge=0.3, var=0.3, seed=134)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((w * Z, h * Z), Image.BICUBIC)
    d = ImageDraw.Draw(im, 'RGBA')
    r = np.random.default_rng(135)
    for (gx, gy, gr, n) in ((NEB_M[0] + 170, NEB_M[1] + 120, 150, 140), (NEB_M[0] - 60, NEB_M[1] + 330, 150, 150),
                            (NEB_M[0] + 230, NEB_M[1] - 160, 120, 90), (KIB_M[0] + 140, KIB_M[1] + 60, 90, 60),
                            (KIB_M[0] + 120, KIB_M[1] - 170, 90, 50)):
        for _ in range(n):
            a = r.uniform(0, 2 * math.pi); rr = gr * math.sqrt(r.uniform(0, 1))
            x, y = gx + math.cos(a) * rr, gy + math.sin(a) * rr * 0.8
            if math.hypot(x - NEB_M[0], y - NEB_M[1]) < 50 or math.hypot(x - KIB_M[0], y - KIB_M[1]) < 50 or x < _harra_edge(y) + 10:
                continue
            sz = r.uniform(5, 9)
            d.ellipse([(x - sz) * Z, (y - sz) * Z, (x + sz) * Z, (y + sz) * Z], fill=(84, 118, 62, 200), outline=(56, 80, 42, 200), width=Z)
    for _ in range(1600):
        x = r.uniform(0, w - 1); y = r.uniform(0, h - 1)
        if harra[int(y), int(x)] > 0.5:
            sz = r.uniform(2, 4.5)
            d.ellipse([(x - sz) * Z, (y - sz) * Z, (x + sz) * Z, (y + sz) * Z], fill=(34, 30, 30, 170))
    # Uhud dağı (yön için)
    ux, uy = UHUD_M
    for k in range(5):
        x = ux - 120 + k * 60; s = 30 + 14 * (k % 2)
        d.line([((x - s) * Z, (uy + s * 0.6) * Z), (x * Z, (uy - s * 0.5) * Z), ((x + s) * Z, (uy + s * 0.6) * Z)], fill=INK8 + (170,),
               width=3 * Z, joint='curve')
    f = S1.ft('lora_i', 40 * Z)
    d.text((ux * Z - f.getlength('Uhud') / 2, (uy + 34) * Z), 'Uhud', font=f, fill=INK8 + (200,))
    # pusula
    cx, cy = (w - 110) * Z, 520 * Z
    d.polygon([(cx, cy - 70 * Z), (cx - 14 * Z, cy), (cx, cy - 10 * Z)], fill=INK8 + (210,))
    d.polygon([(cx, cy - 70 * Z), (cx + 14 * Z, cy), (cx, cy - 10 * Z)], fill=(200, 170, 120, 210), outline=INK8 + (210,))
    fK = S1.ft('lora_b', 40 * Z)
    d.text((cx - fK.getlength('K') / 2, cy - 122 * Z), 'K', font=fK, fill=INK8 + (230,))
    fM = S1.ft('lora_sb', 50 * Z)
    sp = ' '.join('MEDİNE')
    d.text((W * Z / 2 - fM.getlength(sp) / 2, 430 * Z), sp, font=fM, fill=(110, 70, 40, 200))
    return im


def med_base():
    return S1.cached_img('kib_med_v2', _med_base)


MPATH = S1.arc_pts(NEB_M, KIB_M, 0.12, 90)


def _marker(d, x, y, top, a=1.0, s=1.0):
    r = 22 * s
    d.rectangle([(x - r) * Z, (y - r) * Z, (x + r) * Z, (y + r) * Z], fill=(238, 226, 200, int(255 * a)), outline=INK8 + (int(255 * a),), width=4 * Z)
    d.rectangle([(x - r) * Z, (y - r) * Z, (x + r) * Z, (y - r + 10 * s) * Z], fill=top + (int(255 * a),))


def _label(d, x, y, txt, a=1.0, size=50, font='lora_b'):
    fnt = S1.ft(font, size * Z)
    tw = fnt.getlength(txt)
    x = min(max(x * Z, tw / 2 + 30 * Z), W * Z - tw / 2 - 30 * Z)
    d.text((x - tw / 2, y * Z), txt, font=fnt, fill=(250, 242, 224, int(210 * a)), stroke_width=7 * Z, stroke_fill=(250, 242, 224, int(210 * a)))
    d.text((x - tw / 2, y * Z), txt, font=fnt, fill=INK8 + (int(255 * a),))


def _dash(d, pts, n, col, width, dash=22, a=1.0):
    acc = 0.0
    for k in range(n - 1):
        p, q = pts[k], pts[k + 1]
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if int(acc / dash) % 2 == 0:
            d.line([(p[0] * Z, p[1] * Z), (q[0] * Z, q[1] * Z)], fill=col + (int(225 * a),), width=width * Z)
        acc += L


def s_map(t, dur):
    im = med_base().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    tb, tk, tv = cue('s_map', 'bes', 1.3), cue('s_map', 'kb', 2.0), cue('s_map', 'kara', 3.3)
    s = ease((t - tb + 0.2) / 1.3)
    if s > 0:
        _dash(d, MPATH, max(2, int(len(MPATH) * s)), RED8, 7)
    pul = 0.5 + 0.5 * math.sin(t * 5.0)
    x, y = NEB_M
    d.ellipse([(x - 40 - 8 * pul) * Z, (y - 40 - 8 * pul) * Z, (x + 40 + 8 * pul) * Z, (y + 40 + 8 * pul) * Z], fill=(240, 200, 110, 70))
    _marker(d, x, y, (60, 128, 80))
    _label(d, x, y + 34, 'Mescid-i Nebevî', 1.0, 48)
    ak = fade(t, tk, 0.4)
    if ak > 0:
        x, y = KIB_M
        g = 1 + 0.5 * math.exp(-max(0.0, t - tk) / 0.8)
        d.ellipse([(x - 46 * g) * Z, (y - 46 * g) * Z, (x + 46 * g) * Z, (y + 46 * g) * Z], fill=(240, 200, 110, int(110 * ak)))
        _marker(d, x, y, GOLD8, ak, 0.7 + 0.3 * ak)
        _label(d, x + 40, y - 96, 'Mescid-i Kıbleteyn', ak, 48)
    if s > 0.5:
        mx, my = MPATH[len(MPATH) // 2]
        a = fade(t, tb + 0.5, 0.4)
        fnt = S1.ft('lora_b', 44 * Z)
        txt = '5 km'
        tw = fnt.getlength(txt)
        bx, by = (mx + 70) * Z, (my + 40) * Z
        d.rounded_rectangle([bx - tw / 2 - 16 * Z, by - 34 * Z, bx + tw / 2 + 16 * Z, by + 34 * Z], radius=14 * Z,
                            fill=_a(CREAM, 0.92 * a), outline=_a(BROWN, 0.85 * a), width=3 * Z)
        d.text((bx - tw / 2, by - 28 * Z), txt, font=fnt, fill=_a(INK, a))
    av = fade(t, tv, 0.5)
    if av > 0:
        im = im.convert('RGBA')
        fnt = S1.ft('lora_b', 46 * Z)
        sp = ' '.join('VEBERE HARRESİ')
        tw = fnt.getlength(sp)
        lay = Image.new('RGBA', (int(tw) + 20 * Z, 72 * Z), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((10 * Z, 6 * Z), sp, font=fnt, fill=(248, 238, 216, int(245 * av)), stroke_width=4 * Z,
                                 stroke_fill=(30, 26, 24, int(200 * av)))
        lay = lay.rotate(90, expand=True)
        im.alpha_composite(lay, (int(84 * Z - lay.width / 2), int(1300 * Z - lay.height / 2)))
        im = im.convert('RGB')
    p = ease(t / max(dur, 1e-6))
    sc = lerp(1.12, 1.0, p)
    cx, cy = lerp(NEB_M[0] - 40, W / 2, p), lerp(NEB_M[1] - 80, H * 0.50, p)
    x0, y0 = cx - (W / 2) / sc, cy - (H / 2) / sc
    im = im.transform((W * Z, H * Z), Image.AFFINE, (1 / sc, 0, x0 * Z, 0, 1 / sc, y0 * Z), resample=Image.BICUBIC, fillcolor=(236, 222, 190))
    return np.clip(S1.post().apply(im, wobble=False), 0, 1).astype(np.float32)


# ---------- 4: bölge haritası: Kudüs kuzeyde, Kâbe güneyde ----------
CITIES = {'Mekke': (39.826, 21.423), 'Medine': (39.611, 24.468), 'Kudüs': (35.235, 31.778)}


def _arrow2d(d, a, b, frac, col, width, alpha=1.0):
    if frac <= 0:
        return
    pts = S1.arc_pts(a, b, 0.06, 60)
    n = max(2, int(len(pts) * min(1.0, frac)))
    q = [(float(x), float(y)) for (x, y) in pts[:n]]
    d.line(q, fill=col + (int(235 * alpha),), width=int(width), joint='curve')
    if n >= 3:
        p0, p1 = q[-3], q[-1]
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        Lh = width * 2.6
        d.polygon([p1, (p1[0] - Lh * math.cos(ang - 0.5), p1[1] - Lh * math.sin(ang - 0.5)),
                   (p1[0] - Lh * math.cos(ang + 0.5), p1[1] - Lh * math.sin(ang + 0.5))], fill=col + (int(245 * alpha),))


def s_region(t, dur):
    im = S1.map_canvas()
    mk, md, kd = (S1.mxy(*CITIES[k]) for k in ('Mekke', 'Medine', 'Kudüs'))
    tk1 = cue('s_region', 'kudus', 3.4)
    tk2, tkb = cue('s_region', 'kudus2', 6.6), cue('s_region', 'kabe', 8.4)
    p = ease(t / max(tk1, 1e-6))
    full = ((md[0] + kd[0]) / 2 + 30, (kd[1] + mk[1]) / 2 + 10)
    center = (lerp(md[0], full[0], p), lerp(md[1] - 60, full[1], p))
    scale = lerp(1.7, 1.0, p)
    x0 = center[0] - (W / 2) / scale
    y0 = center[1] - (H * 0.52) / scale
    big = im.transform((W * SS, H * SS), Image.AFFINE, (1 / (scale * SS), 0, x0, 0, 1 / (scale * SS), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190))
    d = ImageDraw.Draw(big, 'RGBA')
    X = S1.map_view_xf(center, scale)

    def S(q):
        v = X(q)
        return (v[0] * SS, v[1] * SS)
    # Kudüs oku: önce altın (o günkü kıble), Kâbe oku çizilirken soluklaşır
    fk = ease((t - tk1 + 0.3) / 1.1)
    kb = ease((t - tkb + 0.2) / 1.0)
    kcol = tuple(int(lerp(g, c, kb * 0.85)) for g, c in zip(GOLD8, GRAY8))
    _arrow2d(d, S(md), S(kd), fk, kcol, 12 * SS)
    _arrow2d(d, S(md), S(mk), kb, GOLD8, 12 * SS)
    for name, pp, show in (('Medine', md, 1.0), ('Kudüs', kd, fade(t, tk1 - 0.2, 0.5)), ('Mekke', mk, fade(t, tkb - 0.4, 0.5))):
        if show <= 0:
            continue
        x, y = S(pp)
        r = 16 * SS
        hl = 1.0
        if name == 'Kudüs':
            hl += 0.5 * math.exp(-max(0.0, t - tk2) / 0.8) * (t > tk2)
        if name == 'Mekke':
            hl += 0.5 * math.exp(-max(0.0, t - tkb - 0.6) / 0.8) * (t > tkb + 0.6)
        d.ellipse([x - r * 1.8 * hl, y - r * 1.8 * hl, x + r * 1.8 * hl, y + r * 1.8 * hl], fill=(240, 200, 110, int(90 * show)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED8 + (int(255 * show),), outline=INK8 + (int(255 * show),), width=int(3 * SS))
        f = S1.ft('lora_b', 54 * SS)
        tw = f.getlength(name)
        tx = x + 26 * SS if name == 'Medine' else x - tw / 2
        ty = y + 18 * SS if name == 'Medine' else (y - 96 * SS if name == 'Kudüs' else y + 30 * SS)
        d.text((tx, ty), name, font=f, fill=(250, 242, 224, int(210 * show)), stroke_width=int(6 * SS), stroke_fill=(250, 242, 224, int(210 * show)))
        d.text((tx, ty), name, font=f, fill=INK8 + (int(255 * show),))
    # kuzey işareti
    cx, cy = (W - 120) * SS, (H * 0.42) * SS
    a = 0.9
    d.polygon([(cx, cy - 70 * SS), (cx - 14 * SS, cy), (cx, cy - 10 * SS)], fill=INK8 + (int(210 * a),))
    d.polygon([(cx, cy - 70 * SS), (cx + 14 * SS, cy), (cx, cy - 10 * SS)], fill=(200, 170, 120, int(210 * a)), outline=INK8 + (int(210 * a),))
    fK = S1.ft('lora_b', 40 * SS)
    d.text((cx - fK.getlength('K') / 2, cy - 122 * SS), 'K', font=fK, fill=INK8 + (230,))
    return np.clip(S1.post().apply(big, wobble=False), 0, 1).astype(np.float32)


# ---------- 5: Benî Selime'deki mescit, öğle vakti ----------
def s_noon(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(128, 142, p), lerp(66, 54, p), lerp(15, 12, p), (0.0, 0.0, 2.0), 46)
    sun, light = light_noon()
    f = render(cam, S2.day_bd(), light, FOG_DAY, first_world(cam, t, far=280), sun, 0.4)
    tb, to = cue('s_noon', 'beni', 1.6), cue('s_noon', 'ogle', 3.4)
    f = rays(f, t, 0.5 * fade(t, to - 0.3, 0.8))
    x, y, _ = scr(cam, (0.0, 0.0, 6.0))
    return tag_on(f, [(x, y - 40, 'Benî Selime', fade(t, tb, 0.4) * (1 - fade(t, dur - 0.5, 0.3)), 44)])


# ---------- 6: âyet iner: yukarıdan ışık (âyet metni yalnız altyazıda) ----------
def s_ayah(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(150, 172, p), lerp(52, 40, p), lerp(14, 30, p), (0.0, 0.0, 1.5), 48)
    sun, light = light_noon()
    f = render(cam, S2.day_bd(), light, FOG_DAY, first_world(cam, t, far=280), sun, 0.4)
    ti = cue('s_ayah', 'indi', 2.4)
    return rays(f, t, 0.35 + 0.65 * fade(t, ti - 0.3, 1.0))


# ---------- 7: ilk iki rekât Kudüs'e, son iki rekât Kâbe'ye (yalnız ok ve sayaç) ----------
def _rekat_hud(f, t, ti, ts):
    im = to_im(f)
    d = ImageDraw.Draw(im, 'RGBA')
    y = H * 0.30
    xs = [W / 2 - 230, W / 2 - 110, W / 2 + 110, W / 2 + 230]
    a0 = fade(t, ti - 0.3, 0.4)
    for k, x in enumerate(xs):
        on = fade(t, (ti + 0.2 * k) if k < 2 else (ts + 0.2 * (k - 2)), 0.3)
        r = 46
        fill = tuple(int(lerp(c0, c1, on)) for c0, c1 in zip(CREAM, GOLD8))
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill + (int(235 * a0),), outline=_a(BROWN, a0), width=5)
        fnt = S1.ft('lora_b', 54)
        s = str(k + 1)
        d.text((x - fnt.getlength(s) / 2, y - 36), s, font=fnt, fill=_a(INK, a0))
    fnt = S1.ft('lora_b', 46)
    for (txt, xc, tt) in (('Kudüs', (xs[0] + xs[1]) / 2, ti), ('Kâbe', (xs[2] + xs[3]) / 2, ts)):
        a = fade(t, tt, 0.35) * a0
        tw = fnt.getlength(txt)
        d.text((xc - tw / 2, y + 58), txt, font=fnt, fill=(250, 242, 224, int(240 * a)), stroke_width=5, stroke_fill=(60, 40, 28, int(190 * a)))
    return to_f(im)


def s_turn(t, dur):
    ti, ts = cue('s_turn', 'ilk', 0.5), cue('s_turn', 'son', 2.4)
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(240, 226, p), lerp(30, 27, p), lerp(40, 38, p), (0.0, 0.0, 0.0), 54)
    sun, light = light_noon()
    s = ease((t - ts) / 0.95)
    arr, tip = Q.arrow(180.0 * s, emit=0.6)
    f = render(cam, S2.day_bd(), light, FOG_DAY, first_world(cam, t), sun, 0.35, under=[arr])
    f = glow_on(f, cam, [((tip[0], tip[1], 0.3), 2.0, 0.5)])
    return _rekat_hud(f, t, ti, ts)


# ---------- 8: "iki kıblenin imamı": ikindi ışığında mescit ve hurmalar ----------
def s_imam(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(306, 292, p), lerp(58, 50, p), lerp(19, 16, p), (0.0, 1.0, 1.5), 46)
    sun, light = light_gold()
    return render(cam, S2.dusk_bd(), light, FOG_GOLD, first_world(cam, t, far=300), sun, 0.45)


# ---------- 9: Ömer b. Abdülazîz yeniler: kerpiç duvarın yerine taş duvar ----------
def s_omer(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(146, 136, p), lerp(56, 50, p), lerp(20, 18, p), (0.0, 0.0, 2.0), 46)
    sun, light = light_morning()
    ty = cue('s_omer', 'yeniledi', 2.6)
    a = fade(t, 0.5, 1.2)
    f1 = None
    if a > 0:
        g = ease((t - 0.5) / 1.6)
        f1 = render(cam, S2.dawn_bd(), light, FOG_MORN, first_world(cam, t, stone=True, wall=max(0.05, g)), sun, 0.4)
    if a < 1:
        f0 = render(cam, S2.dawn_bd(), light, FOG_MORN, first_world(cam, t), sun, 0.4)
        f = f0 if f1 is None else f0 * (1 - a) + f1 * a
    else:
        f = f1
    x, y, _ = scr(cam, (0.0, 0.0, 5.0))
    return glow_on(f, cam, [((0.0, -9.0, 3.0), 6.0, 0.35 * fade(t, ty, 0.5))])


# ---------- 10: Kanûnî dönemi: iki kıble yönünde revaklar ----------
def s_kanuni(t, dur):
    ti, tr = cue('s_kanuni', 'iki', 1.4), cue('s_kanuni', 'revak', 2.4)
    tx = max(ti + 0.5, tr - 0.45)
    a = fade(t, tx, 0.35)
    sun, light = light_morning()
    sline, nline = Q.porch_lines()
    out = []
    for k, w in enumerate((1 - a, a)):
        if w <= 0.001:
            out.append(None)
            continue
        q = ease(t / max(dur, 1e-6))
        if k == 0:
            cam = S3.cam_at(lerp(160, 150, q), lerp(46, 42, q), lerp(13, 12, q), (0.0, -4.0, 3.0), 50)
        else:
            cam = S3.cam_at(lerp(14, 24, q), lerp(46, 42, q), lerp(13, 12, q), (0.0, 4.0, 3.0), 50)
        objs = Q.kanuni(cam) + Q.scenery(cam, t, S1.visible, 'otto', far=300)
        f = render(cam, S2.dawn_bd(), light, FOG_MORN, objs, sun, 0.4)
        if k == 0:
            f = line_glow(f, cam, sline, 0.8 * fade(t, ti, 0.4), width=16)
        else:
            f = line_glow(f, cam, nline, 0.8 * fade(t, tr, 0.4), width=16)
        out.append(f)
    if out[0] is None:
        return out[1]
    if out[1] is None:
        return out[0]
    return out[0] * (1 - a) + out[1] * a


# ---------- 11: bugünkü yapı: iki kubbe, kıble yönündeki köşelerde iki minare ----------
def s_today(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(138, 126, p), lerp(176, 150, p), lerp(38, 32, p), (0.0, -14.0, 14.0), 46)
    sun, light = light_morning()
    objs = Q.modern(cam) + Q.scenery(cam, t, S1.visible, 'modern', far=380)
    f = render(cam, S2.dawn_bd(), light, FOG_MORN, objs, sun, 0.35, paved=True)
    tk, tm = cue('s_today', 'kubbe', 3.6), cue('s_today', 'minare', 5.0)
    f = glow_on(f, cam, [((cx, cy, 16.0), 4.2, 0.6 * fade(t, tk, 0.4)) for (cx, cy) in Q.DOMES])
    return glow_on(f, cam, [((mx, my, 31.5), 2.6, 0.8 * fade(t, tm, 0.4)) for (mx, my) in Q.MINS])


# ---------- 12: soru: akşam, ışıklar yanar ----------
def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    lit = 0.35 + 0.65 * fade(t, 0.4, 1.6)
    cam = S3.cam_at(lerp(20, 32, p), lerp(170, 205, p), lerp(42, 56, p), (0.0, -6.0, 14.0), 44)
    sun, light = light_dusk(lit)
    objs = Q.modern(cam, lit=lit) + Q.scenery(cam, t, S1.visible, 'modern', far=420)
    f = render(cam, S2.dusk_bd(), light, FOG_DUSK, objs, sun, 0.25, paved=True)
    return glow_on(f, cam, [((mx, my, 31.0), 2.4, 0.45 * lit) for (mx, my) in Q.MINS] +
                   [((cx, cy, 16.0), 4.0, 0.25 * lit) for (cx, cy) in Q.DOMES])


SCENES = {'s_hook': s_hook, 's_name': s_name, 's_map': s_map, 's_region': s_region, 's_noon': s_noon, 's_ayah': s_ayah,
          's_turn': s_turn, 's_imam': s_imam, 's_omer': s_omer, 's_kanuni': s_kanuni, 's_today': s_today, 's_question': s_question}
