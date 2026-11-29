# Short 05 (Emevî Camii: "Minareler Roma kulelerinin üstünde") sahneleri; kendi motorumuzla.
# Kişiler ve peygamberler çizilmez (Hz. Yahyâ'nın türbesi yalnız planda işaret); Suriye'nin güncel durumu anlatılmaz.
# Bilgiler: TDV İslâm Ansiklopedisi, "Emeviyye Camii". Çizimler temsilîdir.
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v03 as S3  # noqa: E402
from sb.geo import Painter, Light, Obj, nrm  # noqa: E402
from sb import models as M  # noqa: E402
from sb import aqsa as AQ  # noqa: E402
from sb import damascus as DM  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
V5 = os.path.join(S1.WORK, 'v05')
try:
    TIM = json.load(open(os.path.join(V5, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK = (72, 40, 18)
CREAM = (247, 238, 217)
BROWN = (150, 98, 52)


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _a(c, a):
    return tuple(int(v) for v in c[:3]) + (int(255 * max(0.0, min(1.0, a))),)


def city(cam):
    objs = []
    for (x, y, w, d, h, rot) in DM.CITY:
        if S1.visible(cam, (x, y, h / 2), 220):
            objs.append(M.house(x, y, w, d, h, rot, (0.84, 0.78, 0.68), old=True))
    return objs


def trees(cam):
    objs = []
    for k in range(40):
        rng = np.random.default_rng(300 + k)
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(95, 200)
        x, y = math.cos(a) * rr * 1.1, math.sin(a) * rr * 0.9
        if S1.visible(cam, (x, y, 6), 120):
            objs.append(AQ.cypress(cam, x, y, rng.uniform(8, 13)) if k % 2 else AQ.olive(cam, x, y, rng.uniform(5, 7)))
    return objs


def ground():
    return S3.ground((0.80, 0.75, 0.64))


def mosque(cam, grow=1.0, minarets=True, glow=0.0, isa_hl=0.0, roof_col=DM.ROOF):
    objs = DM.outer_walls(13.0 * min(1.0, grow + 0.3))
    objs += DM.prayer_hall(cam, grow=grow, roof_col=roof_col) + DM.court(cam, grow)
    if minarets and grow >= 0.98:
        objs += DM.minaret_west(cam, glow) + DM.minaret_isa(cam, glow, isa_hl) + DM.minaret_arus(cam)
    else:
        objs += [DM.tower('sw', glow=glow), DM.tower('se', glow=glow)]
    return objs


def render(cam, bd, light, fog, objs, extra=None):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([ground()]), light)
    pt.draw(pt.order(objs + city(cam) + trees(cam)), light)
    f = S1.post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


FOG_G = (np.array([0.98, 0.88, 0.72]), (180.0, 900.0))
FOG_D = (np.array([0.95, 0.92, 0.86]), (180.0, 900.0))


# ---------- 1: kanca: güneydoğu köşesi, Roma kulesi ve üstünde Îsâ Minaresi ----------
def scene_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    tx, ty = DM.TOWERS['se']
    cam = S3.cam_at(lerp(150, 160, p), lerp(92, 84, p), lerp(18, 20, p), (tx, ty, lerp(28, 32, p)), 46)
    sun, light = S3.light_golden()
    g = fade(t, 1.6, 0.8)
    f = render(cam, S3.golden_bd(), light, FOG_G, mosque(cam, glow=g))
    return S3.labels(f, cam, [((tx + 4.6, ty - 4.6, 12.0), 'Roma kulesi', 120, g), ((tx, ty, 50.0), 'minare', -120, fade(t, 2.4, 0.6))])


# ---------- 2-4: Roma tapınağı, kilise, 635 ----------
def roman_site(cam, ruin, church_a):
    objs = DM.outer_walls(11.0, DM.ROMAN * 1.05) + [DM.tower(k, h=20.0) for k in ('sw', 'se', 'nw', 'ne')]
    objs += DM.roman_temple(cam, ruin=ruin)
    if church_a > 0.01:
        objs += DM.basilica(cam, alpha=church_a)
    return objs


def scene_temple(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(196, 204, p), lerp(175, 160, p), lerp(72, 66, p), (0, 2, 6), 44)
    sun, light = S3.light_golden()
    return render(cam, S3.dawn_bd(), light, FOG_G, roman_site(cam, 0.0, 0.0))


def scene_church(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(206, 214, p), lerp(225, 210, p), lerp(88, 84, p), (-15, 0, 4), 44)
    sun, light = S3.light_day()
    ruin = ease(t / 1.2)
    return render(cam, S3.day_bd(), light, FOG_D, roman_site(cam, ruin, fade(t, 0.6, 1.2)))


def scene_conquest(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(214, 222, p), lerp(210, 190, p), lerp(84, 78, p), (-10, -10, 4), 44)
    sun, light = S3.light_golden()
    k = fade(t, 1.0, 1.2)

    def fx(f):
        if k <= 0:
            return f
        x0, x1, y0, y1 = DM.OUT
        pts = []
        for i in range(12):
            P = (x0 + 10 + (x1 - x0 - 20) * i / 11, y0 + 6, 6.0)
            xy, z = cam.proj(np.array([P]))
            pts.append((xy[0, 0], xy[0, 1], k * 0.8))
        g = PT.glow(W, H, pts, 70)
        return f + g[..., None] * np.array([1.0, 0.86, 0.55]) * 0.5
    f = render(cam, S3.golden_bd(), light, FOG_G, roman_site(cam, 1.0, 1.0), extra=fx)
    x0, x1, y0, y1 = DM.OUT
    return S3.labels(f, cam, [((-30.0, y0 + 6, 8.0), 'büyük salon: mescit', -170, k)])


# ---------- 5: Velîd'in camisi yükselir; Roma kuleleri korunur ----------
def scene_build(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(125, 128, p), lerp(290, 275, p), lerp(110, 104, p), (-5, -20, 10), 44)
    sun, light = S3.light_day()
    grow = min(1.0, ease(t / (cue('e_build', 'usta', dur * 0.4) + 1.0)))
    tk = cue('e_build', 'kule', dur * 0.7)
    g = fade(t, tk, 0.6)
    f = render(cam, S3.day_bd(), light, FOG_D, mosque(cam, grow=grow, minarets=grow >= 0.98, glow=g))
    items = []
    for key in ('sw', 'se'):
        x, y = DM.TOWERS[key]
        items.append(((x, y, 22.0), 'Roma kulesi', -130, g))
    return S3.labels(f, cam, items)


# ---------- 6: mozaik: altın zemin, ağaçlar, binalar, ırmak (kişi yok) ----------
_MZ = {}


def mosaic_panel():
    if 'img' in _MZ:
        return _MZ['img']
    Wp, Hp, TS = 1600, 1100, 12

    def design():
        im = Image.new('RGB', (Wp, Hp), (206, 164, 74))
        d = ImageDraw.Draw(im)
        d.rectangle([0, int(Hp * 0.80), Wp, Hp], fill=(54, 108, 132))
        for x in range(0, Wp, 80):
            d.arc([x, int(Hp * 0.80) + 20, x + 80, int(Hp * 0.80) + 60], 200, 340, fill=(160, 200, 210), width=8)
        rng = np.random.default_rng(3)
        for k in range(7):
            x = 90 + k * 230 + rng.integers(-20, 20)
            base = int(Hp * 0.80)
            d.rectangle([x - 10, base - 360, x + 10, base], fill=(96, 70, 44))
            d.ellipse([x - 60, base - 620, x + 60, base - 300], fill=(46, 96, 58))
            d.ellipse([x - 40, base - 600, x + 30, base - 420], fill=(70, 130, 74))
        for k in range(4):
            bx = 210 + k * 360
            by = int(Hp * 0.80)
            d.rectangle([bx - 70, by - 230, bx + 70, by - 20], fill=(236, 226, 200))
            d.polygon([(bx - 86, by - 230), (bx + 86, by - 230), (bx, by - 300)], fill=(160, 72, 52))
            for c in range(3):
                cx = bx - 46 + c * 46
                d.rectangle([cx - 8, by - 200, cx + 8, by - 40], fill=(170, 150, 120))
        d.rectangle([0, 0, Wp, 40], fill=(40, 90, 70))
        d.rectangle([0, Hp - 40, Wp, Hp], fill=(40, 90, 70))
        return im

    def make():
        des = np.asarray(design(), np.float32) / 255.0
        rng = np.random.default_rng(8)
        im = Image.new('RGB', (Wp, Hp), (150, 132, 104))
        d = ImageDraw.Draw(im)
        for j in range(Hp // TS):
            for i in range(Wp // TS):
                x, y = i * TS + TS / 2 + rng.normal(0, 1.0), j * TS + TS / 2 + rng.normal(0, 1.0)
                c = des[min(Hp - 1, int(y)), min(Wp - 1, int(x))] * (0.86 + 0.24 * rng.random())
                d.rectangle([x - TS / 2 + 1.3, y - TS / 2 + 1.3, x + TS / 2 - 1.3, y + TS / 2 - 1.3], fill=tuple(int(min(1, v) * 255) for v in c))
        return im
    _MZ['img'] = S1.cached_img('v05_mosaic', make)
    return _MZ['img']


def scene_mosaic(t, dur):
    p = ease(t / max(dur, 1e-6))
    img = mosaic_panel()
    iw, ih = img.size
    s = lerp(1.35, 1.55, p)
    vw, vh = W / s, H / s
    cx = lerp(iw * 0.40, iw * 0.60, p)
    cy = ih * 0.5
    x0, y0 = cx - vw / 2, cy - vh / 2
    bg = Image.new('RGB', (W, H), (60, 50, 42))
    crop = img.transform((W, H), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), resample=Image.BICUBIC, fillcolor=(60, 50, 42))
    bg.paste(crop)
    f = np.asarray(bg, np.float32) / 255.0
    sh = (0.5 + 0.5 * math.sin(t * 2.0)) * 0.08
    f = f * (1 + sh)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2
    f *= (1 - 0.35 * np.clip(v - 0.2, 0, 1))[..., None]
    return f


# ---------- 7-8: yangınlar ve onarımlar ----------
def flames(f, cam, a, t, n=40, seed=0):
    if a <= 0.02:
        return f
    x0, x1, y0, y1 = DM.HALL
    pts = []
    for i in range(10):
        P = (x0 + 8 + (x1 - x0 - 16) * i / 9, (y0 + y1) / 2, 15.0)
        xy, z = cam.proj(np.array([P]))
        pts.append((xy[0, 0], xy[0, 1], a))
    g = PT.glow(W, H, pts, 90)
    f = f + g[..., None] * np.array([1.0, 0.52, 0.16]) * 0.8
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(int(t * 12) + seed)
    for i in range(n):
        x, y, _ = pts[i % len(pts)]
        ox = rng.normal(0, 26)
        hh = rng.uniform(40, 120) * a
        d.polygon([(x + ox - 14, y + 20), (x + ox + 14, y + 20), (x + ox + rng.normal(0, 6), y + 20 - hh)],
                  fill=(255, int(rng.uniform(120, 200)), 40, int(170 * a)))
    for i in range(8):
        ph = (t * 0.16 + i / 8) % 1.0
        x, y, _ = pts[(i * 3) % len(pts)]
        r = 30 + ph * 160
        d.ellipse([x - r, y - 80 - ph * 600 - r, x + r, y - 80 - ph * 600 + r], fill=(46, 40, 42, int(100 * (1 - ph) * a)))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.0)))
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


def fire_scene(t, dur, tr, night=True):
    p = ease(t / max(dur, 1e-6))
    k = ease((t - tr) / 1.4)
    cam = S3.cam_at(lerp(200, 192, p), lerp(200, 185, p), lerp(70, 66, p), (0, -15, 10), 44)
    if night:
        bd = S1.storm_backdrop() if k < 0.5 else S3.dawn_bd()
        c0 = (np.array([0.18, 0.18, 0.28]), np.array([0.16, 0.18, 0.26]), np.array([0.06, 0.06, 0.07]), np.array([0.12, 0.12, 0.16]))
    else:
        bd = S3.dusk_bd() if k < 0.5 else S3.day_bd()
        c0 = (np.array([0.95, 0.60, 0.48]), np.array([0.34, 0.32, 0.44]), np.array([0.30, 0.26, 0.26]), np.array([0.62, 0.50, 0.52]))
    c1 = (np.array([1.15, 1.0, 0.84]), np.array([0.46, 0.48, 0.58]), np.array([0.44, 0.40, 0.34]), np.array([0.95, 0.92, 0.86]))
    sun = nrm((0.4, -0.6, 0.6))
    light = Light(sun=sun, sun_col=c0[0] * (1 - k) + c1[0] * k, sky=c0[1] * (1 - k) + c1[1] * k, gnd=c0[2] * (1 - k) + c1[2] * k)
    fog = (c0[3] * (1 - k) + c1[3] * k, (180.0, 900.0))
    roof = DM.ROOF * (1 - 0.5 * (1 - k)) if night else DM.ROOF * (0.6 + 0.5 * k)
    objs = mosque(cam, roof_col=roof)
    return render(cam, bd, light, fog, objs, extra=lambda f: flames(f, cam, (1 - k), t, seed=7 if night else 9)), cam, k


def scene_fire1(t, dur):
    f, cam, k = fire_scene(t, dur, cue('e_fire1', 'melik', dur * 0.4), night=True)
    cx, cy = DM.NESR
    return S3.labels(f, cam, [((cx, cy, 34.0), 'Kubbetü’n-nesr (Kartal Kubbesi)', -170, k)])


def scene_fire2(t, dur):
    f, cam, k = fire_scene(t, dur, cue('e_fire2', 'hamid', dur * 0.4), night=False)
    x0, x1, y0, y1 = DM.HALL
    return S3.labels(f, cam, [((20.0, (y0 + y1) / 2, 17.0), 'yeni sütunlar ve çatı', -170, k)])


# ---------- 9: plan: Hz. Yahyâ'nın türbesi (yalnız işaret) ----------
def scene_shrine(t, dur):
    c = S1.cached_arr('v04_parch', lambda: np.ones((H, W, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32))
    im = Image.fromarray((c * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s = 6.2 * 2
    ox, oy = W, H * 2 * 0.47
    X = lambda x, y: (ox + x * s, oy - y * s)
    a = fade(t, 0.05, 0.4)
    x0, x1, y0, y1 = DM.OUT
    d.rectangle([X(x0, y1), X(x1, y0)], outline=_a(INK, a), width=10)
    hx0, hx1, hy0, hy1 = DM.HALL
    d.rectangle([X(hx0, hy1), X(hx1, hy0)], fill=_a((226, 214, 192), a), outline=_a(INK, a), width=6)
    for k in range(1, 3):
        yy = hy0 + (hy1 - hy0) * k / 3
        d.line([X(hx0, yy), X(hx1, yy)], fill=_a((150, 120, 90), a), width=4)
    d.rectangle([X(-8, hy1), X(8, hy0)], fill=_a((210, 196, 170), a), outline=_a(INK, a), width=5)
    cx, cy = DM.NESR
    d.ellipse([X(cx - 7.2, cy + 7.2), X(cx + 7.2, cy - 7.2)], outline=_a(INK, a), width=6)
    cx0, cx1, cy0, cy1 = DM.COURT
    d.rectangle([X(cx0, cy1), X(cx1, cy0)], outline=_a((150, 120, 90), a), width=4)
    sx, sy = DM.SHRINE
    b = fade(t, 0.4, 0.4)
    pulse = 0.6 + 0.4 * math.sin(t * 5)
    d.ellipse([X(sx - 4.5, sy + 4.5), X(sx + 4.5, sy - 4.5)], fill=_a((46, 120, 84), b), outline=_a(CREAM, b), width=6)
    rr = 7 + 3 * pulse
    d.ellipse([X(sx - rr, sy + rr), X(sx + rr, sy - rr)], outline=_a((46, 120, 84), b * (1 - 0.5 * pulse)), width=6)
    im.alpha_composite(lay.reduce(2))
    f = np.asarray(im.convert('RGB'), np.float32) / 255.0
    fx, fy = X(sx, sy)
    from scenes_v04 import tag_on
    return tag_on(f, [(fx / 2, fy / 2 - 120, 'Hz. Yahyâ’nın türbesi', b, 38), (W * 0.5, oy / 2 + 360, 'ibadet mekânı (plan)', a, 30),
                      (W * 0.5, H * 0.12, 'kıble: güney ↓', 0.0, 30)])


# ---------- 10: Îsâ Minaresi ----------
def scene_isa(t, dur):
    p = ease(t / max(dur, 1e-6))
    tx, ty = DM.TOWERS['se']
    cam = S3.cam_at(lerp(318, 326, p), lerp(118, 104, p), lerp(24, 26, p), (tx, ty, 44), 46)
    sun, light = S3.light_golden()
    h = fade(t, 0.5, 0.6)
    f = render(cam, S3.golden_bd(), light, FOG_G, mosque(cam, isa_hl=h))
    return S3.labels(f, cam, [((tx, ty, 70.0), 'Îsâ Minaresi', -140, h)])


# ---------- 11: soru ----------
def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(330, 340, p), lerp(260, 280, p), lerp(110, 118, p), (0, -5, 10), 44)
    sun, light = S3.light_golden()
    return render(cam, S3.golden_bd(), light, FOG_G, mosque(cam))


SCENES = {'e_hook': scene_hook, 'e_temple': scene_temple, 'e_church': scene_church, 'e_conquest': scene_conquest,
          'e_build': scene_build, 'e_mosaic': scene_mosaic, 'e_fire1': scene_fire1, 'e_fire2': scene_fire2,
          'e_shrine': scene_shrine, 'e_isa': scene_isa, 'e_question': scene_question}
