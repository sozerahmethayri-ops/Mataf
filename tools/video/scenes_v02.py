# Short 02 (Mescid-i Nebevî: "Bu kubbe ilk yapıldığında yeşil değildi") sahneleri; kendi motorumuzla.
# Hücre-i Saâdet ve kabrin içi çizilmez; Peygamberimiz ve ashap çizilmez. Yapı yalnız dıştan.
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402  (ortak yardımcılar: arka plan, gölge, toz, suluboya, yazı tipi)
from sb.geo import Cam, Painter, Light, Obj, Face, nrm, bearing_dir, clip_poly  # noqa: E402
from sb import models as M  # noqa: E402
from sb import medina as MD  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp, post = S1.ease, S1.lerp, S1.post


def cam_at(bearing, dist, height, target, fov=44.0):
    p = bearing_dir(bearing) * dist
    return Cam((target[0] + p[0], target[1] + p[1], height), target, fov, W, H)


# ---------- arka planlar (Medine: kuzeyde Uhud) ----------
def day_bd():
    return S1.sky_backdrop('med_day', [(0, (0.48, 0.64, 0.82)), (0.4, (0.72, 0.80, 0.87)), (0.53, (0.96, 0.89, 0.76)),
                                       (0.56, (0.97, 0.90, 0.77)), (1, (0.6, 0.54, 0.48))],
                           cloud=(0.2, (0.99, 0.97, 0.94), 0.45), ridge_cols=((0.86, 0.76, 0.70), (0.76, 0.62, 0.54)),
                           yaw_deg=20, seed=101)


def dawn_bd():
    return S1.sky_backdrop('med_dawn', [(0, (0.34, 0.44, 0.64)), (0.36, (0.70, 0.64, 0.70)), (0.5, (0.97, 0.80, 0.62)),
                                        (0.56, (0.99, 0.87, 0.68)), (1, (0.55, 0.47, 0.42))],
                           cloud=(0.22, (0.99, 0.86, 0.78), 0.45), ridge_cols=((0.84, 0.70, 0.68), (0.70, 0.56, 0.54)),
                           yaw_deg=20, seed=103)


def dusk_bd():
    return S1.sky_backdrop('med_dusk', [(0, (0.20, 0.24, 0.42)), (0.32, (0.46, 0.38, 0.52)), (0.5, (0.92, 0.56, 0.42)),
                                        (0.56, (0.99, 0.72, 0.48)), (1, (0.42, 0.32, 0.30))],
                           cloud=(0.28, (0.90, 0.54, 0.50), 0.5), ridge_cols=((0.70, 0.50, 0.52), (0.52, 0.38, 0.42)),
                           yaw_deg=20, seed=105)


def ground(sand=(0.85, 0.77, 0.63), paving=None, r=0.01, q=4):
    pv = paving if paving is not None else (0.86, 0.83, 0.77)
    return Obj([M.mataf_ground(r_mataf=r, sand=sand, paving=pv, walks=False, q=q)], closed=False, layer=0)


_PR = np.random.default_rng(7)
PALMS = []
for _k in range(130):
    a = _PR.uniform(0, 2 * math.pi)
    rr = _PR.uniform(45, 170)
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if -70 < x < 40 and -45 < y < 100:
        continue
    PALMS.append((x, y, _PR.uniform(7, 12), int(_PR.integers(0, 10000))))
OLD_HOUSES = []
for _k in range(90):
    a = _PR.uniform(0, 2 * math.pi)
    rr = _PR.uniform(70, 160)
    x, y = math.cos(a) * rr, math.sin(a) * rr
    if -80 < x < 50 and -55 < y < 110:
        continue
    OLD_HOUSES.append((x, y, _PR.uniform(6, 11), _PR.uniform(6, 10), _PR.uniform(4, 9), _PR.uniform(-10, 10)))


def scenery(cam, t, palms=True, houses=True, house_scale=1.0):
    objs = []
    if palms:
        for (x, y, h, sd) in PALMS:
            if S1.visible(cam, (x, y, h / 2), 200):
                objs.append(MD.palm(cam, x, y, h, t, sd))
    if houses:
        for (x, y, w, d, h, rot) in OLD_HOUSES:
            hh = h * house_scale
            if S1.visible(cam, (x, y, hh / 2), 200):
                objs.append(M.house(x, y, w, d, hh, rot, (0.80, 0.68, 0.54), old=True))
    return objs


# ---------- ilk mescit (622) ----------
def first_mosque(cam, s_wall=1.0, s_cols=1.0, s_roof=1.0, s_rooms=1.0, stone=0.0, ext=0.0):
    """s_*: 0..1 yapım ilerlemesi; stone: kerpiçten taşa geçiş; ext: Hz. Ömer/Osman genişlemesi (0..1)."""
    x0, x1, y0, y1 = MD.FIRST
    x0 -= 10 * ext; x1 += 4 * ext; y0 -= 6 * ext; y1 += 14 * ext
    objs = []
    col = MD.MUD * (1 - stone) + MD.STONE_M * stone
    fn = MD.brick_fn(col, course=0.32 if stone < 0.5 else 0.5, length=0.62 if stone < 0.5 else 0.95)
    hgt = (1.9 + 1.6 * ext) * s_wall
    if hgt > 0.05:
        objs += MD.enclosure(x0, x1, y0, y1, hgt, 0.75, fn, col, gaps=[(2, -1.5, 1.5), (3, -2, 1), (1, 6, 8)])
    # gölgelik: hurma kütüğü direkler (kuzey yanı; o gün kıble Kudüs) ve hurma dalı örtü
    rows = [y1 - 2.5, y1 - 6.5]
    xs = np.linspace(x0 + 2.5, x1 - 2.5, 6)
    ch = 3.3
    for j, yy in enumerate(rows):
        for i, xx in enumerate(xs):
            k = j * 6 + i
            sk = ease((s_cols * 13 - k) / 1.5)
            if sk <= 0:
                continue
            objs.append(Obj([M.cylinder(cam, (xx, yy, 0), 0.2, 0, ch * sk, MD.PALM_TRUNK * (0.9 + 0.1 * (k % 3)), inkw=0.5)],
                            closed=False, layer=2, anchor=(xx, yy, 1.5)))
    if s_roof > 0.01:
        ry0 = rows[-1] - 2.0
        ry1 = ry0 + (y1 - ry0) * s_roof
        o = np.array([x0, ry0, ch]); u = np.array([1.0, 0, 0]); v = np.array([0, 1.0, 0])
        objs.append(Obj([Face([(x0, ry0, ch), (x1, ry0, ch), (x1, ry1, ch), (x0, ry1, ch)], np.array([0.62, 0.55, 0.36]),
                              mat=(MD.frond_roof_fn(3), o, u, v), two=True, inkw=0.7)], closed=False, layer=3, anchor=(0, ry0, ch)))
    # odalar: doğu duvarının güney kısmında
    for k, (ry0_, ry1_) in enumerate(((-15.5, -11.5), (-11.0, -7.0))):
        sk = ease((s_rooms * 2 - k) / 1.0)
        if sk <= 0:
            continue
        rx0, rx1 = x1 + 0.75, x1 + 4.4
        objs += [Obj(MD.wall_box(rx0, ry0_, rx1, ry1_, 0, 2.6 * sk, MD.brick_fn(col), col), closed=True, layer=2)]
        if sk > 0.95:
            objs.append(Obj([Face([(rx0 - 0.3, ry0_ - 0.3, 2.62), (rx1 + 0.3, ry0_ - 0.3, 2.62), (rx1 + 0.3, ry1_ + 0.3, 2.62), (rx0 - 0.3, ry1_ + 0.3, 2.62)],
                                  np.array([0.6, 0.53, 0.35]), inkw=0.6)], closed=False, layer=3))
    return objs


def light_day():
    sun = nrm((-0.55, -0.45, 0.70))
    return sun, Light(sun=sun, sun_col=(1.12, 1.0, 0.84), sky=(0.44, 0.48, 0.58), gnd=(0.40, 0.34, 0.28))


def finish(pt, extra=None):
    f = post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- 1: kanca — Yeşil Kubbe, renk kurşun grisine döner ----------
def green_dome_objs(cam, color, hgt_scale=1.0, paint_z=None, under=None, roof=True, size=1.0):
    """Hücre üstündeki kubbe: sekizgen kasnak + kubbe; paint_z: yeşil boyanın indiği yükseklik."""
    hx, hy = MD.HUJRA
    R = 7.0 * size
    zb = 14.0
    objs = []
    octo = [(hx + R * 1.08 * math.cos(math.pi / 8 + k * math.pi / 4), hy + R * 1.08 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    objs.append(Obj(M.prism(octo, zb - 3.2, zb, color * 0.92, inkw=0.7), closed=True, layer=3, anchor=(hx, hy, zb - 1)))
    fs = []
    if under is not None and paint_z is not None:
        fs.append(M.dome(cam, (hx, hy, zb), R, under, hr=1.15 * hgt_scale, point=0.2))
        d2 = M.dome(cam, (hx, hy, zb), R, color, hr=1.15 * hgt_scale, point=0.2)
        P = clip_poly(d2.p, np.array([0, 0, 1.0]), paint_z)
        if P is not None:
            d2.p = P
            fs.append(d2)
    else:
        fs.append(M.dome(cam, (hx, hy, zb), R, color, hr=1.15 * hgt_scale, point=0.2))
    fs.append(M.cylinder(cam, (hx, hy, 0), 0.25, zb + R * 1.15 * hgt_scale * 1.18, zb + R * 1.15 * hgt_scale * 1.18 + 2.6,
                         np.array([0.82, 0.66, 0.30]), inkw=0.4))
    objs.append(Obj(fs, closed=False, sort=False, layer=4, anchor=(hx, hy, zb + 4)))
    return objs


def ottoman_roof(cam, dome_col=MD.LEADC, y_top=4.0):
    """Abdülmecid dönemi kıble bölümü: kurşun kubbeli revaklar (Yeşil Kubbe çevresi)."""
    x0, x1, y0, y1 = MD.OTTOMAN
    objs = []
    hgt = 11.0
    fs = MD.wall_box(x0, y0, x1, y_top, 0, hgt, MD.arcade_fn(np.array([0.80, 0.74, 0.66]), bay=6.0, h=hgt), np.array([0.80, 0.74, 0.66]))
    objs.append(Obj(fs, closed=True, layer=2))
    hx, hy = MD.HUJRA
    for gx in np.arange(x0 + 4, x1 - 2, 7.0):
        for gy in np.arange(y0 + 4, y_top - 2, 7.0):
            if (gx - hx) ** 2 + (gy - hy) ** 2 < 11 ** 2:
                continue
            c = (gx, gy, hgt)
            if S1.visible(cam, c, 100):
                objs.append(Obj([M.dome(cam, c, 2.9, dome_col)], closed=False, layer=3, anchor=c))
    # avlunun çevresinde revak (kuzey bölüm)
    fs = []
    for (ax, ay, bx, by) in ((x0, y_top, x0 + 12, y1), (x1 - 10, y_top, x1, y1), (x0, y1 - 10, x1, y1)):
        fs += MD.wall_box(ax, ay, bx, by, 0, 9, MD.arcade_fn(np.array([0.82, 0.76, 0.68]), bay=5.0, h=9), np.array([0.82, 0.76, 0.68]))
    objs.append(Obj(fs, closed=False, layer=2))
    return objs


MIN_OTTO = [((24.0, -27.0), 60.0), ((-56.0, -24.0), 52.0), ((-56.0, 30.0), 48.0), ((24.0, 83.0), 50.0), ((-56.0, 83.0), 50.0)]


def scene_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    hx, hy = MD.HUJRA
    cam = cam_at(lerp(206, 200, p), lerp(40, 34, p), lerp(16, 18, p), (hx, hy, 18.5), 46)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.91, 0.85]), (60.0, 360.0))
    pt.draw(pt.order([ground(paving=(0.9, 0.88, 0.84), r=200)]), light)
    k = ease((t - 0.9) / 1.6)            # yeşilden kurşun grisine
    col = MD.GREEN_DOME * (1 - k) + MD.LEADC * k
    objs = ottoman_roof(cam) + green_dome_objs(cam, col)
    for (xy, hh) in MIN_OTTO[:1]:
        objs.append(MD.minaret_med(cam, xy[0], xy[1], hh, top_col=MD.GREEN_DOME * (1 - k) + MD.LEADC * k))
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 2: 622, ilk mescit ----------
def scene_first(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_at(lerp(214, 204, p), lerp(44, 38, p), lerp(17, 14, p), (2, 2, 1.2), 46)
    bd = dawn_bd()
    sun = nrm((0.85, -0.25, 0.35))
    light = Light(sun=sun, sun_col=(1.25, 0.95, 0.70), sky=(0.48, 0.48, 0.58), gnd=(0.44, 0.36, 0.30))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.95, 0.86, 0.76]), (60.0, 330.0))
    pt.draw(pt.order([ground(sand=(0.84, 0.74, 0.60))]), light)
    f = t / max(dur, 1e-6)
    objs = first_mosque(cam, s_wall=ease((f - 0.05) / 0.35), s_cols=ease((f - 0.35) / 0.25), s_roof=ease((f - 0.55) / 0.2),
                        s_rooms=ease((f - 0.68) / 0.22))
    sh = [fc for o in objs for fc in o.faces if fc.kind is None]
    S1.cast_shadow(pt, sh, sun, strength=0.35)
    objs += scenery(cam, t, houses=True, house_scale=0.6) + near_palms(cam, t)
    pt.draw(pt.order(objs), light)
    return finish(pt)


NEAR_PALMS = [(-26, 12, 9.5, 11), (-24, -10, 8.0, 12), (24, 22, 10.0, 13), (31, -24, 8.5, 14), (-8, 30, 9.0, 15), (12, 31, 7.5, 16),
              (-30, 26, 10.5, 17), (30, 4, 9.0, 18), (-6, -30, 8.0, 19), (14, -32, 9.5, 20)]


def near_palms(cam, t):
    return [MD.palm(cam, x, y, h, t, sd) for (x, y, h, sd) in NEAR_PALMS if S1.visible(cam, (x, y, h / 2), 200)]


# ---------- 3: Hz. Ömer ve Hz. Osman ----------
def scene_expand(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_at(lerp(206, 200, p), lerp(46, 64, p), lerp(17, 26, p), (-2, 4, 1.2), 46)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.91, 0.85]), (60.0, 360.0))
    pt.draw(pt.order([ground()]), light)
    f = t / max(dur, 1e-6)
    ext = ease((f - 0.05) / 0.45)
    stone = ease((f - 0.55) / 0.35)
    objs = first_mosque(cam, ext=ext, stone=stone)
    sh = [fc for o in objs for fc in o.faces if fc.kind is None]
    S1.cast_shadow(pt, sh, sun, strength=0.35)
    objs += scenery(cam, t, house_scale=0.8) + near_palms(cam, t)
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 4: Emevîler: odalar mescide katılır, ilk minareler ----------
UMY = (-50.0, 24.0, -26.0, 72.0)


def umayyad_mosque(cam, s_wall=1.0, s_min=1.0, roof_col=np.array([0.70, 0.64, 0.56]), stone=MD.STONE_M, burnt=0.0):
    x0, x1, y0, y1 = UMY
    objs = []
    fn = MD.brick_fn(stone, course=0.5, length=0.95, seed=4)
    objs += MD.enclosure(x0, x1, y0, y1, 6.5 * max(0.05, s_wall), 1.0, fn, stone, gaps=[(2, -6, 6), (3, 10, 14), (1, 20, 24)])
    if s_wall > 0.95:
        # kıble tarafında örtülü bölüm (düz dam), avlu kuzeyde
        rc = roof_col * (1 - 0.7 * burnt)
        objs.append(Obj([Face([(x0, y0, 6.0), (x1, y0, 6.0), (x1, -2.0, 6.0), (x0, -2.0, 6.0)], rc * 0.9, inkw=0.7)], closed=False, layer=3))
        # avluya bakan revak cephesi (kemerler)
        o = np.array([x0, -2.0, 0]); u = np.array([1.0, 0, 0]); v_ = np.array([0, 0, 1.0])
        objs.append(Obj([Face([(x0, -2.0, 0), (x1, -2.0, 0), (x1, -2.0, 6.5), (x0, -2.0, 6.5)], stone,
                              mat=(MD.arcade_fn(stone * (1 - 0.6 * burnt), bay=4.4, h=6.5), o, u, v_), inkw=0.7)], closed=False, layer=3,
                        anchor=(0, -2.0, 3)))
    for k, (mx, my) in enumerate(((x0 - 0.5, y0 - 0.5), (x1 + 0.5, y0 - 0.5), (x1 + 0.5, y1 + 0.5), (x0 - 0.5, y1 + 0.5))):
        sk = ease((s_min * 4 - k) / 1.2)
        if sk <= 0:
            continue
        hh = 26 * sk
        fs = M.prism([(mx - 2.2, my - 2.2), (mx + 2.2, my - 2.2), (mx + 2.2, my + 2.2), (mx - 2.2, my + 2.2)], 0, hh, stone * 1.02, inkw=0.7)
        if sk > 0.98:
            fs += M.prism([(mx - 1.4, my - 1.4), (mx + 1.4, my - 1.4), (mx + 1.4, my + 1.4), (mx - 1.4, my + 1.4)], hh, hh + 4, stone * 1.06, inkw=0.6)
        objs.append(Obj(fs, closed=True, layer=2, anchor=(mx, my, hh / 2)))
    return objs


def scene_umayyad(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_at(lerp(16, 24, p), lerp(110, 96, p), lerp(34, 30, p), (-12, 18, 4), 44)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.91, 0.85]), (80.0, 420.0))
    pt.draw(pt.order([ground()]), light)
    f = t / max(dur, 1e-6)
    sw = ease((f - 0.0) / 0.45)
    old = []
    if sw < 1:
        old = first_mosque(cam, ext=1.0, stone=1.0)
    objs = umayyad_mosque(cam, s_wall=sw, s_min=ease((f - 0.45) / 0.45)) + (old if sw < 0.97 else [])
    sh = [fc for o in objs for fc in o.faces if fc.kind is None]
    S1.cast_shadow(pt, sh, sun, strength=0.33)
    objs += scenery(cam, t)
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 5: 1279 Kalavun: ahşap, kurşun kaplı ilk kubbe ----------
def scene_kalavun(t, dur):
    p = ease(t / max(dur, 1e-6))
    hx, hy = MD.HUJRA
    cam = cam_at(lerp(20, 28, p), lerp(70, 52, p), lerp(26, 20, p), (hx - 2, hy + 2, 7), 44)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.91, 0.85]), (80.0, 420.0))
    pt.draw(pt.order([ground()]), light)
    f = t / max(dur, 1e-6)
    objs = umayyad_mosque(cam)
    sd = ease((f - 0.25) / 0.35)
    if sd > 0:
        # ahşap kasnak ve kurşun kaplı küçük kubbe
        R = 4.2
        octo = [(hx + R * 1.1 * math.cos(math.pi / 8 + k * math.pi / 4), hy + R * 1.1 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        objs.append(Obj(M.prism(octo, 6.2, 6.2 + 2.6 * sd, np.array([0.55, 0.42, 0.28]), inkw=0.7), closed=True, layer=3, anchor=(hx, hy, 7)))
        if sd > 0.6:
            k2 = ease((sd - 0.6) / 0.4)
            objs.append(Obj([M.dome(cam, (hx, hy, 8.8), R * k2 + 0.01, MD.LEADC, hr=1.0, point=0.15)], closed=False, layer=4, anchor=(hx, hy, 10)))
    sh = [fc for o in objs for fc in o.faces if fc.kind is None]
    S1.cast_shadow(pt, sh, sun, strength=0.33)
    objs += scenery(cam, t)
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 6: 1481, yıldırım ve yangın (kişi yok) ----------
def scene_fire(t, dur):
    p = ease(t / max(dur, 1e-6))
    hx, hy = MD.HUJRA
    cam = cam_at(lerp(330, 336, p), lerp(96, 86, p), lerp(30, 27, p), (hx, hy - 6, 12), 44)
    bd = S1.storm_backdrop()
    ts = 0.35 * dur
    k = S1.flash_curve(t, [(ts, 1.0)])
    x1, y0 = UMY[1], UMY[2]
    mp = np.array([x1 + 0.5, y0 - 0.5, 30.0])
    xy, _ = cam.proj(mp[None])

    def drawb(im):
        if 0 <= t - ts < 0.3:
            S1.bolt_on(im, xy[0, 0] - 60, xy[0, 0], xy[0, 1], 7)
    img_bg = bd.view(cam, SS, k=k, draw=drawb)
    burn = ease((t - ts) / 1.2)
    light = Light(sun=(0.4, -0.3, 0.85), sun_col=np.array([0.18, 0.2, 0.3]) + np.array([1.2, 1.3, 1.6]) * k,
                  sky=np.array([0.16, 0.18, 0.26]) + k * 0.3, gnd=(0.05, 0.05, 0.06),
                  points=[((x1 - 8, y0 + 8, 8), np.array([1.6, 0.7, 0.25]) * burn, 26.0)])
    pt = Painter(cam, ss=SS, bg=img_bg, ink_a=0.7)
    pt.fog = (np.array([0.12, 0.13, 0.17]), (60.0, 260.0))
    pt.draw(pt.order([ground(sand=(0.42, 0.38, 0.33))]), light)
    objs = umayyad_mosque(cam, burnt=burn * 0.6)
    R = 4.2
    objs.append(Obj([M.dome(cam, (hx, hy, 8.8), R, MD.LEADC, hr=1.0, point=0.15)], closed=False, layer=4, anchor=(hx, hy, 10)))
    objs += scenery(cam, t)
    pt.draw(pt.order(objs), light)

    def fx(f):
        if burn > 0:
            r = np.random.default_rng(int(t * 30) % 7)
            pts = []
            for j in range(26):
                q = np.array([r.uniform(-20, x1), r.uniform(y0, -2), 6.5 + r.uniform(0, 2.5)])
                xy2, z2 = cam.proj(q[None])
                if z2[0] > 2:
                    pts.append((xy2[0, 0], xy2[0, 1], burn * (0.5 + 0.5 * r.random())))
            g = PT.glow(W, H, pts, 30)
            f = f + g[..., None] * np.array([1.0, 0.5, 0.15]) * 1.4
            parts = []
            r2 = np.random.default_rng(5)
            for j in range(90):
                b = ts + r2.random() * 2.0
                age = t - b
                if age <= 0:
                    continue
                o = np.array([r2.uniform(-25, x1), r2.uniform(y0, -2), 7.0])
                parts.append((o + np.array([1.2, 0.4, r2.uniform(2.0, 3.5)]) * age, 1.5 + age * 2.0, 0.35 * math.exp(-age / 3.0)))
            m = S1.dust_layer(cam, parts, None)
            f = f * (1 - m[..., None] * 0.8) + m[..., None] * 0.8 * np.array([0.18, 0.16, 0.16])
        rl = PT.rain_streaks(W, H, t, 30, strength=0.5)[..., None]
        return f * (1 - rl * 0.25) + rl * 0.25 * np.array([0.6, 0.66, 0.76])
    return finish(pt, fx)


# ---------- 7: II. Mahmud: taştan kubbe, kurşun yeşile boyanır ----------
def scene_green(t, dur):
    p = ease(t / max(dur, 1e-6))
    hx, hy = MD.HUJRA
    cam = cam_at(lerp(214, 204, p), lerp(52, 40, p), lerp(22, 19, p), (hx - 2, hy + 2, 15), 46)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.91, 0.85]), (60.0, 360.0))
    pt.draw(pt.order([ground(paving=(0.88, 0.86, 0.82), r=200)]), light)
    f = t / max(dur, 1e-6)
    grow = ease((f - 0.02) / 0.35)
    zb, R, hr = 14.0, 7.0, 1.15
    top = zb + R * hr * 1.15
    pz = top - (top - zb) * ease((f - 0.42) / 0.35)
    objs = ottoman_roof(cam, y_top=4.0)
    if grow < 1:
        objs = [o for o in objs]
        objs += green_dome_objs(cam, MD.LEADC, hgt_scale=max(0.05, grow), size=0.6 + 0.4 * grow)
    else:
        objs += green_dome_objs(cam, MD.GREEN_DOME, paint_z=pz, under=MD.LEADC)
    objs.append(MD.minaret_med(cam, MIN_OTTO[0][0][0], MIN_OTTO[0][0][1], MIN_OTTO[0][1]))
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 8: Abdülmecid'in Osmanlı yapısı ----------
def scene_ottoman(t, dur):
    p = ease(t / max(dur, 1e-6))
    hx, hy = MD.HUJRA
    cam = cam_at(lerp(332, 340, p), lerp(150, 136, p), lerp(62, 56, p), (-6, 8, 6), 44)
    bd = day_bd()
    sun, light = light_day()
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.72)
    pt.fog = (np.array([0.94, 0.91, 0.85]), (90.0, 460.0))
    pt.draw(pt.order([ground(paving=(0.88, 0.86, 0.82), r=1.0)]), light)
    objs = ottoman_roof(cam) + green_dome_objs(cam, MD.GREEN_DOME)
    for (xy, hh) in MIN_OTTO:
        objs.append(MD.minaret_med(cam, xy[0], xy[1], hh))
    sh = [fc for o in objs for fc in o.faces if fc.kind is None]
    S1.cast_shadow(pt, sh, sun, strength=0.3)
    objs += scenery(cam, t)
    pt.draw(pt.order(objs), light)
    return finish(pt)


# ---------- 9: bugün: genişlemeler, şemsiyeler, minareler (akşam) ----------
EXP = (-150.0, 118.0, -30.0, 335.0)
MIN_TODAY = [(-150, -30), (118, -30), (-150, 335), (118, 335), (-150, 152), (118, 152), (-60, 335), (28, 335), (-59, 86), (27, 86)]


def scene_today(t, dur, question=False):
    p = ease(t / max(dur, 1e-6))
    hx, hy = MD.HUJRA
    if question:
        cam = cam_at(lerp(212, 206, p), lerp(70, 60, p), lerp(30, 26, p), (hx - 4, hy + 4, 15), 46)
    else:
        cam = cam_at(lerp(196, 204, p), lerp(330, 290, p), lerp(170, 150, p), (-10, 40, 0), 44)
    bd = dusk_bd()
    sun = nrm((-0.85, -0.2, 0.22))
    light = Light(sun=sun, sun_col=(1.2, 0.8, 0.55), sky=(0.36, 0.34, 0.46), gnd=(0.40, 0.32, 0.28))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.65)
    pt.fog = (np.array([0.86, 0.66, 0.58]), (120.0, 700.0))
    pt.draw(pt.order([ground(paving=(0.90, 0.89, 0.86), sand=(0.90, 0.89, 0.86), r=500, q=4)]), light)
    x0, x1, y0, y1 = EXP
    objs = []
    # büyük genişleme binası (eski yapının doğusu, batısı ve kuzeyi)
    fn = MD.arcade_fn(np.array([0.90, 0.88, 0.84]), bay=6.0, h=13)
    for (ax0, ax1, ay0, ay1) in ((x0, MD.OTTOMAN[0] - 2, y0, y1), (MD.OTTOMAN[1] + 2, x1, y0, y1), (MD.OTTOMAN[0] - 2, MD.OTTOMAN[1] + 2, MD.OTTOMAN[3] + 2, y1)):
        objs.append(Obj(MD.wall_box(ax0, ay0, ax1, ay1, 0, 13, fn, np.array([0.90, 0.88, 0.84])), closed=True, layer=2))
    if not question:
        for k in range(27):
            gx = x0 + 30 + (k % 9) * 26 if k < 18 else MD.OTTOMAN[0] + 15 + (k - 18) * 9
            gy = y0 + 150 + (k // 9) * 40 if k < 18 else y1 - 30
            c = (gx, gy, 13.0)
            if S1.visible(cam, c, 100):
                objs.append(Obj([M.dome(cam, c, 6.0, np.array([0.86, 0.82, 0.74]), hr=0.6)], closed=False, layer=3, anchor=c))
        # şemsiyeler (avlularda)
        for gx in np.arange(x0 - 70, x1 + 70, 27.0):
            for gy in np.arange(y0 - 60, y1 + 60, 27.0):
                if x0 - 4 < gx < x1 + 4 and y0 - 4 < gy < y1 + 4:
                    continue
                if S1.visible(cam, (gx, gy, 14), 60):
                    objs.append(MD.umbrella(gx, gy, 25.0, 14.0, open_=1.0))
    objs += ottoman_roof(cam) + green_dome_objs(cam, MD.GREEN_DOME)
    for (mx, my) in MIN_TODAY:
        if S1.visible(cam, (mx, my, 50), 300):
            objs.append(MD.minaret_med(cam, mx, my, 104.0 if abs(my - 86) > 1 else 72.0, col=np.array([0.88, 0.85, 0.80]), base=4.2))
    pt.draw(pt.order(objs), light)

    def fx(f):
        # akşam ışıkları: minare şerefeleri
        pts = []
        for (mx, my) in MIN_TODAY:
            for hz in (0.55, 0.78):
                q = np.array([mx, my, 104 * hz])
                xy, z = cam.proj(q[None])
                if z[0] > 2:
                    pts.append((xy[0, 0], xy[0, 1], 0.7))
        g = PT.glow(W, H, pts, 9 if not question else 14)
        return f + g[..., None] * np.array([1.0, 0.82, 0.55]) * 0.5
    return finish(pt, fx)


def scene_question(t, dur):
    return scene_today(t, dur, question=True)


SCENES = {'n_hook': scene_hook, 'n_first': scene_first, 'n_expand': scene_expand, 'n_umayyad': scene_umayyad,
          'n_kalavun': scene_kalavun, 'n_fire': scene_fire, 'n_green': scene_green, 'n_ottoman': scene_ottoman,
          'n_today': scene_today, 'n_question': scene_question}
