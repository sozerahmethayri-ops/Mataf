# Short 03 (Mescid-i Aksâ: "Kapılarının altını paraya çevrildi") sahneleri; kendi motorumuzla.
# Güncel siyaset yok; İsrâ, Mi'rac ve kişiler çizilmez; deprem ve Haçlı döneminde şiddet gösterilmez.
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
from sb.geo import Cam, Painter, Light, Obj, Face, nrm, bearing_dir  # noqa: E402
from sb import models as M  # noqa: E402
from sb import aqsa as AQ  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp, post = S1.ease, S1.lerp, S1.post


def cam_at(bearing, dist, height, target, fov=44.0):
    p = bearing_dir(bearing) * dist
    return Cam((target[0] + p[0], target[1] + p[1], height), target, fov, W, H)


def golden_bd():
    return S1.sky_backdrop('aq_golden', [(0, (0.42, 0.52, 0.72)), (0.36, (0.80, 0.72, 0.68)), (0.5, (0.99, 0.82, 0.58)),
                                         (0.56, (1.0, 0.88, 0.64)), (1, (0.6, 0.52, 0.44))],
                           cloud=(0.22, (1.0, 0.88, 0.76), 0.45), ridge_cols=((0.82, 0.72, 0.64), (0.70, 0.60, 0.50)),
                           yaw_deg=0, seed=201, sun=(0.2, 0.53, (1.0, 0.8, 0.5)))


def dawn_bd():
    return S1.sky_backdrop('aq_dawn', [(0, (0.34, 0.44, 0.64)), (0.36, (0.70, 0.66, 0.72)), (0.5, (0.97, 0.82, 0.66)),
                                       (0.56, (0.99, 0.88, 0.70)), (1, (0.55, 0.48, 0.42))],
                           cloud=(0.2, (0.99, 0.88, 0.80), 0.45), ridge_cols=((0.82, 0.72, 0.70), (0.68, 0.58, 0.54)),
                           yaw_deg=0, seed=203)


def day_bd():
    return S1.sky_backdrop('aq_day', [(0, (0.48, 0.64, 0.82)), (0.4, (0.72, 0.80, 0.87)), (0.53, (0.96, 0.90, 0.80)),
                                      (0.56, (0.97, 0.91, 0.81)), (1, (0.6, 0.55, 0.5))],
                           cloud=(0.22, (0.99, 0.97, 0.94), 0.45), ridge_cols=((0.84, 0.78, 0.72), (0.72, 0.66, 0.58)),
                           yaw_deg=0, seed=205)


def dusk_bd():
    return S1.sky_backdrop('aq_dusk', [(0, (0.20, 0.24, 0.42)), (0.32, (0.46, 0.38, 0.52)), (0.5, (0.92, 0.58, 0.44)),
                                       (0.56, (0.99, 0.74, 0.50)), (1, (0.42, 0.32, 0.30))],
                           cloud=(0.26, (0.90, 0.56, 0.50), 0.5), ridge_cols=((0.70, 0.52, 0.54), (0.52, 0.40, 0.42)),
                           yaw_deg=0, seed=207)


def ground(col=(0.80, 0.74, 0.62), q=4):
    return Obj([M.mataf_ground(r_mataf=0.01, sand=col, walks=False, q=q)], closed=False, layer=0)


_R = np.random.default_rng(31)
TREES = []
for _k in range(110):
    x, y = _R.uniform(-140, 150), _R.uniform(-150, 230)
    if AQ.UPPER[0] - 4 < x < AQ.UPPER[1] + 4 and AQ.UPPER[2] - 4 < y < AQ.UPPER[3] + 4:
        continue
    TREES.append((x, y, _R.uniform(9, 15) if _R.random() < 0.55 else _R.uniform(4, 6), _R.random() < 0.55))
CITY = []
for _k in range(160):
    a = _R.uniform(0, 2 * math.pi)
    rr = _R.uniform(270, 480)
    CITY.append((math.cos(a) * rr * 0.9, math.sin(a) * rr, _R.uniform(8, 16), _R.uniform(8, 14), _R.uniform(6, 14), _R.uniform(-15, 15)))


def haram_env(cam, rock=True, trees=True, upper=True, walls=True, city=True):
    objs = [Obj(AQ.platform_faces(0.02), closed=False, layer=0.5)]
    if upper:
        x0, x1, y0, y1 = AQ.UPPER
        fs = AQ.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0, 4.0, AQ.LIME_STONE * 1.02, inkw=0.6)
        objs.append(Obj(fs, closed=True, layer=1))
    if rock:
        objs += AQ.dome_of_rock(cam)
    if trees:
        for (x, y, h, cyp) in TREES:
            if S1.visible(cam, (x, y, h / 2), 150):
                objs.append(AQ.cypress(cam, x, y, h) if cyp else AQ.olive(cam, x, y, h))
    if walls:
        hp = AQ.HARAM
        for i in range(4):
            fc = AQ.city_wall(hp[i], hp[(i + 1) % 4])
            objs.append(Obj([fc], closed=False, layer=1.5, anchor=fc.c))
        for (mx, my) in ((-148, 120), (-150, -40), (155, 200), (-60, 243)):
            if S1.visible(cam, (mx, my, 20), 300):
                objs.append(AQ.minaret_sq(cam, mx, my))
    if city:
        for (x, y, w, d, h, rot) in CITY:
            if S1.visible(cam, (x, y, h / 2), 200):
                objs.append(M.house(x, y, w, d, h, rot, (0.84, 0.78, 0.66), old=True))
    return objs


def labels(f, cam, items):
    """Yapıların adı: ekranda küçük krem şerit ve mürekkep çizgisi (dünya noktasından)."""
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (p, txt, dy, a) in items:
        if a <= 0.01:
            continue
        xy, z = cam.proj(np.array([p], float))
        if z[0] < 2:
            continue
        x, y = xy[0]
        fnt = S1.ft('lora_sb', 40)
        tw = fnt.getlength(txt)
        ty = y + dy
        d.line([(x, y), (x, ty + (24 if dy < 0 else -4))], fill=(60, 40, 26, int(220 * a)), width=3)
        d.rounded_rectangle([x - tw / 2 - 16, ty - 4, x + tw / 2 + 16, ty + 52], radius=14, fill=(247, 238, 217, int(225 * a)),
                            outline=(150, 98, 52, int(200 * a)), width=2)
        d.text((x - tw / 2, ty), txt, font=fnt, fill=(72, 40, 18, int(255 * a)))
    im.alpha_composite(lay)
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


def light_golden():
    sun = nrm((-0.75, -0.35, 0.40))
    return sun, Light(sun=sun, sun_col=(1.25, 0.95, 0.68), sky=(0.42, 0.44, 0.54), gnd=(0.46, 0.38, 0.30))


def light_day():
    sun = nrm((0.35, -0.6, 0.72))
    return sun, Light(sun=sun, sun_col=(1.12, 1.0, 0.86), sky=(0.44, 0.48, 0.58), gnd=(0.44, 0.40, 0.34))


def finish(pt, extra=None):
    f = post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- 1 ve 6: kapı kaplamaları sikkeye döner (2B) ----------
GOLD = (0.86, 0.68, 0.30)
SILVER = (0.80, 0.82, 0.86)
DOOR_PLATES = [(leaf, r, c) for leaf in (0, 1) for r in range(5) for c in range(3)]


def _rgb(c, a=255):
    return tuple(int(max(0, min(1, v)) * 255) for v in c) + (a,)


def _door_static():
    S2 = SS
    w, h = W * S2, H * S2
    c = np.zeros((h, w, 3), np.float32)
    n = PT.fbm(h // 4, w // 4, [(60, .5), (20, .3), (6, .2)], 7)
    n = np.asarray(Image.fromarray(n, 'F').resize((w, h), Image.BILINEAR))
    c[:] = np.array([0.80, 0.73, 0.60]) * (0.88 + 0.2 * n[..., None])
    im = Image.fromarray((c * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    ink = _rgb((0.20, 0.13, 0.08), 235)
    # sivri kemerli kapı açıklığı
    x0, x1, y0, y1 = 150 * S2, 930 * S2, 300 * S2, 1650 * S2
    arch = [(x0, y1), (x0, y0 + 300 * S2)]
    for k in range(1, 20):
        t = k / 20
        xa = x0 + (x1 - x0) / 2 * t
        arch.append((xa, y0 + 300 * S2 - 300 * S2 * math.sin(t * math.pi / 2)))
    arch.append(((x0 + x1) / 2, y0 - 20 * S2))
    for k in range(19, 0, -1):
        t = k / 20
        xa = x1 - (x1 - x0) / 2 * t
        arch.append((xa, y0 + 300 * S2 - 300 * S2 * math.sin(t * math.pi / 2)))
    arch += [(x1, y0 + 300 * S2), (x1, y1)]
    d.polygon(arch, fill=_rgb((0.36, 0.22, 0.13)), outline=ink)
    d.line(arch, fill=ink, width=int(6 * S2))
    # iki kanat
    mid = (x0 + x1) / 2
    for leaf in (0, 1):
        lx0 = x0 + 30 * S2 if leaf == 0 else mid + 8 * S2
        lx1 = mid - 8 * S2 if leaf == 0 else x1 - 30 * S2
        d.rectangle([lx0, y0 + 300 * S2, lx1, y1 - 10 * S2], fill=_rgb((0.42, 0.26, 0.15)), outline=ink, width=int(4 * S2))
        for k in range(14):
            yy = y0 + 320 * S2 + k * 90 * S2
            d.line([(lx0 + 10 * S2, yy), (lx1 - 10 * S2, yy)], fill=_rgb((0.30, 0.18, 0.10), 120), width=int(2 * S2))
    d.rectangle([0, y1, w, h], fill=_rgb((0.70, 0.63, 0.52)))
    d.line([(0, y1), (w, y1)], fill=ink, width=int(4 * S2))
    return im


def plate_rect(leaf, r, c):
    S2 = SS
    x0, x1, y0 = 150, 930, 300
    mid = (x0 + x1) / 2
    lx0 = x0 + 30 if leaf == 0 else mid + 8
    lx1 = mid - 8 if leaf == 0 else x1 - 30
    pw = (lx1 - lx0 - 40) / 3
    ph = 200
    px = lx0 + 20 + c * pw
    py = y0 + 330 + r * (ph + 28)
    return px + 8, py, px + pw - 8, py + ph


def draw_plate(d, rect, col, a=1.0, ang=0.0, s=1.0):
    S2 = SS
    x0, y0, x1, y1 = rect
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 * s, (y1 - y0) / 2 * s
    ca, sa = math.cos(ang), math.sin(ang)
    R = lambda px, py: ((cx + px * ca - py * sa) * S2, (cy + px * sa + py * ca) * S2)
    ink = (60, 40, 20, int(230 * a))
    d.polygon([R(-hw, -hh), R(hw, -hh), R(hw, hh), R(-hw, hh)], fill=_rgb(col, int(255 * a)), outline=ink)
    rr = min(hw, hh) * 0.62
    for base in (0, math.pi / 4):
        pts = [R(rr * math.cos(base + k * math.pi / 2), rr * math.sin(base + k * math.pi / 2)) for k in range(4)]
        d.polygon(pts, outline=_rgb(tuple(v * 0.7 for v in col), int(230 * a)))
    q = rr * 0.25 * S2
    d.ellipse([cx * S2 - q, cy * S2 - q, cx * S2 + q, cy * S2 + q], fill=_rgb(tuple(v * 0.8 for v in col), int(255 * a)))


def draw_coin(d, x, y, r, col, a=1.0):
    S2 = SS
    d.ellipse([(x - r) * S2, (y - r * 0.55) * S2, (x + r) * S2, (y + r * 0.55) * S2], fill=_rgb(col, int(255 * a)),
              outline=(70, 50, 20, int(220 * a)), width=max(1, int(2 * S2)))
    d.ellipse([(x - r * 0.6) * S2, (y - r * 0.33) * S2, (x + r * 0.6) * S2, (y + r * 0.33) * S2],
              outline=_rgb(tuple(v * 0.75 for v in col), int(200 * a)), width=max(1, int(2 * S2)))


def scene_doors(t, dur, phase='hook'):
    base = S1.cached_img('aq_doors_v1', _door_static)
    p = ease(t / max(dur, 1e-6))
    sc = lerp(1.0, 1.08, p) if phase == 'hook' else lerp(1.06, 1.16, p)
    cx, cy = (540, lerp(960, 1080, p)) if phase == 'hook' else (540, lerp(1080, 1240, p))
    cy = min(cy, H - (H / 2) / sc)      # tuvalin altından taşmasın
    x0 = cx - (W / 2) / sc; y0 = cy - (H / 2) / sc
    img = base.transform((W * SS, H * SS), Image.AFFINE, (1 / sc, 0, x0 * SS, 0, 1 / sc, y0 * SS), resample=Image.BICUBIC)
    d = ImageDraw.Draw(img, 'RGBA')

    def tr(x, y):
        return ((x - cx) * sc + W / 2, (y - cy) * sc + H / 2)
    f = t / max(dur, 1e-6)
    start, span = (0.25, 0.55) if phase == 'hook' else (0.0, 0.5)
    r = np.random.default_rng(3)
    n_land = 0
    for k, (leaf, rr_, c) in enumerate(DOOR_PLATES):
        col = GOLD if (rr_ + c + leaf) % 2 == 0 else SILVER
        tk = start + span * (k / len(DOOR_PLATES))
        s = (f - tk) / 0.16
        rect = plate_rect(leaf, rr_, c)
        if s <= 0:
            a, b = tr(rect[0], rect[1]), tr(rect[2], rect[3])
            draw_plate(d, (a[0], a[1], b[0], b[1]), col)
            continue
        if s < 1:
            # levha düşerken küçülür, döner, sikkeye dönüşür
            cxp, cyp = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
            ty = cyp + (1720 - cyp) * s * s
            a, b = tr(cxp - 60, ty - 80), tr(cxp + 60, ty + 80)
            draw_plate(d, (a[0], a[1], b[0], b[1]), col, a=1 - s * 0.6, ang=s * 2.4 * (1 if k % 2 else -1), s=1 - 0.7 * s)
        else:
            n_land += 1
    # sikke yığını
    rr2 = np.random.default_rng(9)
    for j in range(n_land * 9):
        x = 540 + rr2.normal(0, 150 + j * 0.4)
        y = 1735 - abs(rr2.normal(0, 18 + j * 0.25)) * (1 - min(1, abs(x - 540) / 420))
        col = GOLD if rr2.random() < 0.5 else SILVER
        X, Y = tr(x, y)
        draw_coin(d, X, Y, 22 * sc, tuple(v * (0.9 + 0.2 * rr2.random()) for v in col))
    fr = post().apply(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rad = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.55) ** 2)
    L = 0.55 + 0.6 * np.exp(-rad / 900.0)
    return np.clip(fr * L[..., None] * np.array([1.06, 0.98, 0.86]), 0, 1).astype(np.float32)


def scene_hook(t, dur):
    return scene_doors(t, dur, 'hook')


def scene_mansur(t, dur):
    return scene_doors(t, dur, 'mansur')


# ---------- 2: Harem-i şerif, akşamüstü; yapıların adları ----------
def scene_overview(t, dur, question=False):
    p = ease(t / max(dur, 1e-6))
    if question:
        cam = cam_at(lerp(196, 190, p), lerp(330, 300, p), lerp(120, 105, p), (-15, -90, 0), 44)
        bd = dusk_bd()
        sun = nrm((-0.85, -0.15, 0.22))
        light = Light(sun=sun, sun_col=(1.2, 0.8, 0.55), sky=(0.36, 0.34, 0.46), gnd=(0.40, 0.32, 0.28))
    else:
        cam = cam_at(lerp(200, 192, p), lerp(380, 330, p), lerp(150, 130, p), (-15, -80, 0), 44)
        bd = golden_bd()
        sun, light = light_golden()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.66)
    pt.fog = (np.array([0.98, 0.86, 0.72]) if not question else np.array([0.80, 0.62, 0.58]), (150.0, 900.0))
    pt.draw(pt.order([ground()]), light)
    objs = haram_env(cam) + AQ.qibli_mosque(cam)
    pt.draw(pt.order(objs), light)
    la = ease((t - 0.25 * dur) / 0.5)
    x0, x1, y0, y1 = AQ.QIBLI
    return finish(pt, lambda f: labels(f, cam, [(((x0 + x1) / 2, y0 + 12, 22), 'Kıble Mescidi', -150, la),
                                                ((AQ.ROCK[0], AQ.ROCK[1], 38), "Kubbetü's-Sahre", -150, la)]))


def scene_question(t, dur):
    return scene_overview(t, dur, question=True)


# ---------- 3: Hz. Ömer: moloz temizlenir, yalın mescit ----------
_RB = np.random.default_rng(41)
RUBBLE = [(_RB.uniform(-100, 90), _RB.uniform(-228, -120), _RB.uniform(4, 10), _RB.uniform(2, 5)) for _ in range(60)]


def scene_omer(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_at(lerp(190, 186, p), lerp(150, 128, p), lerp(52, 44, p), (-18, -185, 0), 44)
    bd = dawn_bd()
    sun = nrm((0.85, -0.2, 0.32))
    light = Light(sun=sun, sun_col=(1.25, 0.95, 0.72), sky=(0.48, 0.48, 0.58), gnd=(0.44, 0.38, 0.32))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.96, 0.88, 0.80]), (120.0, 700.0))
    pt.draw(pt.order([ground()]), light)
    f = t / max(dur, 1e-6)
    clear = ease((f - 0.1) / 0.5)
    objs = haram_env(cam, rock=False, upper=False, city=True)
    for k, (x, y, r, h) in enumerate(RUBBLE):
        sk = 1 - ease((clear * 1.4 - k / len(RUBBLE) * 0.4))
        if sk <= 0.02:
            continue
        m = 7
        base = [(x + r * math.cos(2 * math.pi * j / m) * (0.8 + 0.3 * math.sin(j * 3 + k)), y + r * math.sin(2 * math.pi * j / m)) for j in range(m)]
        objs.append(Obj(M.prism(base, 0, h * sk, np.array([0.74, 0.68, 0.58]), inkw=0.5), closed=True, layer=2))
    sw = ease((f - 0.6) / 0.35)
    if sw > 0:
        # kalaslarla örtülü yalın mescit
        x0, x1, y0, y1 = -60, 25, -233, -175
        objs.append(Obj(AQ.wall_box(x0, y0, x1, y1, 0, 4.5 * sw, AQ.brick_fn(np.array([0.78, 0.72, 0.62]), 0.5, 1.0), np.array([0.78, 0.72, 0.62])),
                        closed=True, layer=2))
        if sw > 0.9:
            objs.append(Obj([Face([(x0, y0, 4.6), (x1, y0, 4.6), (x1, y1, 4.6), (x0, y1, 4.6)], np.array([0.58, 0.44, 0.30]), inkw=0.6)],
                            closed=False, layer=3))
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 4: Emevî Velîd: geniş yapı yükselir ----------
def scene_velid(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_at(lerp(196, 188, p), lerp(190, 165, p), lerp(66, 56, p), (-18, -180, 4), 44)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.95, 0.92, 0.86]), (120.0, 700.0))
    pt.draw(pt.order([ground()]), light)
    s = ease((t / max(dur, 1e-6) - 0.05) / 0.75)
    objs = haram_env(cam) + AQ.qibli_mosque(cam, s=max(0.02, s), wide=True)
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 5: 747 depremi (sarsıntı, çöküntü, toz; kişi yok) ----------
def scene_quake(t, dur):
    p = ease(t / max(dur, 1e-6))
    shake = 0.0
    tq = 0.2 * dur
    if t > tq:
        shake = 1.6 * math.exp(-(t - tq) * 1.6) * math.sin((t - tq) * 38)
    tgt = (-18 + shake, -180 + shake * 0.5, 4)
    cam = cam_at(lerp(188, 184, p), lerp(165, 150, p), lerp(56, 52, p) + shake * 0.4, tgt, 44)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.95, 0.92, 0.86]), (120.0, 700.0))
    pt.draw(pt.order([ground()]), light)
    col = ease((t - tq) / 1.0)
    objs = haram_env(cam) + AQ.qibli_mosque(cam, wide=True, collapse=col)
    pt.draw(pt.order(objs), light)

    def fx(f):
        parts = []
        r = np.random.default_rng(6)
        for j in range(120):
            b = tq + r.random() * 0.8
            age = t - b
            if age <= 0:
                continue
            o = np.array([r.uniform(-70, 30), r.uniform(-232, -155), r.uniform(2, 12)])
            parts.append((o + np.array([0.5, 0.3, r.uniform(1.0, 2.6)]) * age, 4 + age * 5.0, 0.45 * math.exp(-age / 2.5)))
        m = S1.dust_layer(cam, parts, None)
        return f * (1 - m[..., None] * 0.8) + m[..., None] * 0.8 * np.array([0.90, 0.84, 0.74])
    return finish(pt, fx)


# ---------- 7: 1034 sonrası Zâhir: daha dar (yedi nef), bugünkü yapının çoğu ----------
def scene_zahir(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_at(lerp(200, 190, p), lerp(170, 140, p), lerp(56, 48, p), (-18, -185, 6), 44)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.95, 0.92, 0.86]), (120.0, 700.0))
    pt.draw(pt.order([ground()]), light)
    s = ease((t / max(dur, 1e-6) - 0.05) / 0.6)
    objs = haram_env(cam) + AQ.qibli_mosque(cam, s=max(0.02, s), porch=False)
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 8: Haçlı dönemi gece; 1187 sabah (şiddet yok) ----------
def scene_saladin(t, dur):
    p = ease(t / max(dur, 1e-6))
    dawn = ease((t / max(dur, 1e-6) - 0.45) / 0.35)
    cam = cam_at(lerp(196, 188, p), lerp(160, 135, p), lerp(52, 46, p), (-18, -185, 8), 44)
    bd = S1.storm_backdrop() if dawn < 0.5 else dawn_bd()
    sun = nrm((0.85, -0.2, 0.30))
    k = dawn
    light = Light(sun=sun, sun_col=np.array([0.12, 0.14, 0.22]) * (1 - k) + np.array([1.25, 0.95, 0.72]) * k,
                  sky=np.array([0.14, 0.16, 0.24]) * (1 - k) + np.array([0.48, 0.48, 0.58]) * k,
                  gnd=np.array([0.05, 0.05, 0.06]) * (1 - k) + np.array([0.44, 0.38, 0.32]) * k)
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.14, 0.15, 0.2]) * (1 - k) + np.array([0.96, 0.88, 0.80]) * k, (120.0, 600.0))
    pt.draw(pt.order([ground()]), light)
    objs = haram_env(cam) + AQ.qibli_mosque(cam)
    pt.draw(pt.order(objs), light)

    def fx(f):
        # sabah: Kıble Mescidi'nin üstünde ışık
        if k > 0:
            x0, x1, y0, y1 = AQ.QIBLI
            xy, z = cam.proj(np.array([((x0 + x1) / 2, y0 + 12, 20.0)]))
            g = PT.glow(W, H, [(xy[0, 0], xy[0, 1], k)], 140)
            f = f + g[..., None] * np.array([1.0, 0.85, 0.55]) * 0.35
        return f
    return finish(pt, fx)


# ---------- 9: 1922, Mimar Kemâleddin Bey'in onarımı (iskele ve çizim) ----------
def scene_kemaleddin(t, dur):
    p = ease(t / max(dur, 1e-6))
    x0, x1, y0, y1 = AQ.QIBLI
    cam = cam_at(lerp(4, 12, p), lerp(85, 70, p), lerp(16, 14, p), ((x0 + x1) / 2, y1 - 6, 9), 46)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.95, 0.92, 0.86]), (120.0, 700.0))
    pt.draw(pt.order([ground()]), light)
    objs = haram_env(cam) + AQ.qibli_mosque(cam)
    # kuzey cephesinde ahşap iskele
    sc = []
    for j in range(9):
        xx = x0 + 4 + j * (x1 - x0 - 8) / 8
        sc.append(M.cylinder(cam, (xx, y1 + 2.5, 0), 0.08, 0, 13.0, S1.WOOD * 1.05, inkw=0.4))
    for z in (3.0, 6.0, 9.0, 12.0):
        sc.append(Face([(x0 + 4, y1 + 2.5, z), (x1 - 4, y1 + 2.5, z), (x1 - 4, y1 + 2.5, z + 0.12), (x0 + 4, y1 + 2.5, z + 0.12)], S1.WOOD, two=True, inkw=0.4))
    objs.append(Obj(sc, closed=False, layer=4, anchor=((x0 + x1) / 2, y1 + 2.5, 6)))
    pt.draw(pt.order(objs), light)

    def fx(f):
        # mimarın çizimi: köşede beliren mavi kâğıt (plan) — yazısız
        a = ease((t - 0.3 * dur) / 0.6)
        if a <= 0:
            return f
        im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        bx0, by0, bx1, by1 = 90, 1290, 520, 1660
        d.rectangle([bx0, by0, bx1, by1], fill=(40, 70, 120, int(225 * a)), outline=(230, 236, 245, int(220 * a)), width=4)
        for j in range(8):
            xx = bx0 + 40 + j * (bx1 - bx0 - 80) / 7
            d.line([(xx, by0 + 60), (xx, by1 - 40)], fill=(220, 230, 245, int(160 * a)), width=2)
        d.rectangle([bx0 + 40, by0 + 60, bx1 - 40, by1 - 40], outline=(235, 240, 250, int(220 * a)), width=3)
        d.ellipse([(bx0 + bx1) / 2 - 40, by1 - 150, (bx0 + bx1) / 2 + 40, by1 - 70], outline=(235, 240, 250, int(220 * a)), width=3)
        im.alpha_composite(lay)
        return np.asarray(im.convert('RGB'), np.float32) / 255.0
    return finish(pt, fx)


# ---------- 10: üç mescit (harita) ----------
THREE = {'Mekke': (39.826, 21.423), 'Medine': (39.611, 24.468), 'Kudüs': (35.235, 31.778)}


def scene_three(t, dur):
    im = S1.map_canvas()
    mk, md, kd = (S1.mxy(*THREE[k]) for k in ('Mekke', 'Medine', 'Kudüs'))
    p = ease(t / max(dur, 1e-6))
    center = (lerp(md[0] - 40, (mk[0] + kd[0]) / 2, p), lerp(md[1], (mk[1] + kd[1]) / 2, p))
    scale = lerp(1.0, 0.78, p)
    x0 = center[0] - (W / 2) / scale
    y0 = center[1] - (H * 0.52) / scale
    big = im.transform((W * SS, H * SS), Image.AFFINE, (1 / (scale * SS), 0, x0, 0, 1 / (scale * SS), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190))
    d = ImageDraw.Draw(big, 'RGBA')
    X = S1.map_view_xf(center, scale)
    S2 = lambda q: (X(q)[0] * SS, X(q)[1] * SS)
    ink = (84, 56, 36)
    red = (150, 46, 32)
    pts = [mk, md, kd]
    for i, (a, b) in enumerate(((mk, md), (md, kd), (kd, mk))):
        s = ease((t / max(dur, 1e-6) - 0.15 - i * 0.18) / 0.3)
        if s <= 0:
            continue
        seg = S1.arc_pts(a, b, 0.08)
        n = max(2, int(len(seg) * s))
        q = [S2(v) for v in seg[:n]]
        acc = 0.0
        for k in range(len(q) - 1):
            L = math.hypot(q[k + 1][0] - q[k][0], q[k + 1][1] - q[k][1])
            if int(acc / (24 * SS)) % 2 == 0:
                d.line([q[k], q[k + 1]], fill=red + (225,), width=int(5 * SS))
            acc += L
    for name, pp in zip(('Mekke', 'Medine', 'Kudüs'), pts):
        x, y = S2(pp)
        r = 16 * SS
        d.ellipse([x - r * 1.8, y - r * 1.8, x + r * 1.8, y + r * 1.8], fill=(240, 200, 110, 90))
        d.ellipse([x - r, y - r, x + r, y + r], fill=red + (255,), outline=ink + (255,), width=int(3 * SS))
        f = S1.ft('lora_b', 52 * SS)
        tw = f.getlength(name)
        tx, ty = x - tw / 2, y + 26 * SS
        d.text((tx, ty), name, font=f, fill=(250, 242, 224, 210), stroke_width=int(6 * SS), stroke_fill=(250, 242, 224, 210))
        d.text((tx, ty), name, font=f, fill=ink + (255,))
    return np.clip(post().apply(big, wobble=False), 0, 1).astype(np.float32)


SCENES = {'a_hook': scene_hook, 'a_overview': scene_overview, 'a_omer': scene_omer, 'a_velid': scene_velid,
          'a_quake': scene_quake, 'a_mansur': scene_mansur, 'a_zahir': scene_zahir, 'a_saladin': scene_saladin,
          'a_kemal': scene_kemaleddin, 'a_three': scene_three, 'a_question': scene_question}
