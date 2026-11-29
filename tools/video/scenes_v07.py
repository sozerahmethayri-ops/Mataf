# Short 07 (Nur Dağı ve Hira: "İlk âyetlerin indiği dağ") sahneleri; kendi motorumuzla.
# Peygamberimiz, Cebrâil ve hiçbir kişi çizilmez; mağaranın içi çizilmez (yalnız dıştan kaya blokları ve karanlık ağız).
# Âyet metni yazılmaz; yalnız "Oku" emri (Türkçe anlamı) ve kaynağı gösterilir. Bilgiler: TDV İslâm Ansiklopedisi, "Hira".
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v03 as S3  # noqa: E402
import scenes_v06 as S6  # noqa: E402  (etiket, ışık, kesik çizgi yardımcıları)
from sb.geo import Painter, Light, nrm  # noqa: E402
from sb import hira as HR  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
Z = SS
V7 = os.path.join(S1.WORK, 'v07')
try:
    TIM = json.load(open(os.path.join(V7, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
SUM = HR.summit()
CAVE = HR.CAVE
CIS = HR.CISTERN


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


# ---------- gökyüzü ----------
def night_bd():
    return S1.sky_backdrop('hira_night', [(0, (0.04, 0.06, 0.15)), (0.4, (0.09, 0.12, 0.25)), (0.53, (0.20, 0.22, 0.35)),
                                          (0.56, (0.24, 0.24, 0.35)), (1, (0.08, 0.08, 0.11))],
                           ridge_cols=((0.15, 0.16, 0.24), (0.11, 0.11, 0.17)), yaw_deg=0, seed=301)


def predawn_bd():
    return S1.sky_backdrop('hira_predawn', [(0, (0.10, 0.13, 0.28)), (0.36, (0.32, 0.33, 0.50)), (0.5, (0.88, 0.64, 0.52)),
                                            (0.56, (0.96, 0.76, 0.58)), (1, (0.30, 0.24, 0.24))],
                           cloud=(0.16, (0.92, 0.66, 0.62), 0.35), ridge_cols=((0.46, 0.38, 0.42), (0.34, 0.27, 0.31)), yaw_deg=0, seed=303)


def day_bd():
    return S1.sky_backdrop('hira_day', [(0, (0.46, 0.62, 0.82)), (0.4, (0.70, 0.79, 0.88)), (0.53, (0.95, 0.90, 0.82)),
                                        (0.56, (0.96, 0.91, 0.83)), (1, (0.62, 0.56, 0.50))],
                           cloud=(0.2, (0.99, 0.97, 0.94), 0.4), ridge_cols=None, yaw_deg=0, seed=305)


def dusk_bd():
    return S1.sky_backdrop('hira_dusk', [(0, (0.18, 0.22, 0.40)), (0.32, (0.44, 0.36, 0.52)), (0.5, (0.92, 0.56, 0.42)),
                                         (0.56, (0.99, 0.72, 0.48)), (1, (0.40, 0.30, 0.28))],
                           cloud=(0.24, (0.90, 0.56, 0.50), 0.45), ridge_cols=None, yaw_deg=0, seed=307)


def light_day():
    sun = nrm((0.55, -0.55, 0.6))
    return sun, Light(sun=sun, sun_col=(1.12, 1.0, 0.86), sky=(0.44, 0.48, 0.58), gnd=(0.42, 0.37, 0.31))


def light_night(k=0.0):
    """k: 0 gece (ay ışığı) → 1 tan (doğudan ılık ışık)."""
    s0, s1 = np.array(nrm((-0.35, 0.45, 0.62))), np.array(nrm((0.92, 0.05, 0.14)))
    sun = nrm(s0 * (1 - k) + s1 * k)
    sc = np.array((0.26, 0.30, 0.44)) * (1 - k) + np.array((0.95, 0.62, 0.46)) * k
    sky = np.array((0.11, 0.13, 0.21)) * (1 - k) + np.array((0.34, 0.32, 0.44)) * k
    gnd = np.array((0.07, 0.07, 0.09)) * (1 - k) + np.array((0.26, 0.20, 0.20)) * k
    return sun, Light(sun=sun, sun_col=tuple(sc), sky=tuple(sky), gnd=tuple(gnd))


def light_dusk():
    sun = nrm((-0.9, -0.15, 0.16))
    return sun, Light(sun=sun, sun_col=(1.08, 0.64, 0.44), sky=(0.34, 0.32, 0.44), gnd=(0.30, 0.24, 0.22))


FOG_DAY = (np.array([0.93, 0.90, 0.85]), (900.0, 4200.0))
FOG_NIGHT = (np.array([0.10, 0.11, 0.18]), (900.0, 3600.0))
FOG_DUSK = (np.array([0.78, 0.58, 0.52]), (900.0, 3800.0))

_RS = np.random.default_rng(311)
STARS = [(_RS.uniform(0, 1), _RS.uniform(0, 0.62) ** 1.3, _RS.uniform(0.6, 1.9), _RS.uniform(0, 6.28)) for _ in range(260)]


def sky_img(bd, cam, stars=0.0, t=0.0, moon=None):
    """Arka planı alır; yıldız ve hilal (ramazan) ekler."""
    im = bd.view(cam, SS)
    if stars <= 0 and moon is None:
        return im
    im = im.convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA')
    w, h = im.size
    for (sx, sy, sz, ph) in STARS:
        a = stars * (0.55 + 0.45 * math.sin(t * 2.2 + ph))
        if a <= 0.02:
            continue
        x, y, r = sx * w, sy * h, sz * Z
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 246, 230, int(255 * a)))
    if moon is not None:
        mx, my, mr, ma = moon
        x, y, r = mx * w, my * h, mr * Z
        glow = Image.new('L', (int(r * 8), int(r * 8)), 0)
        ImageDraw.Draw(glow).ellipse([r * 2, r * 2, r * 6, r * 6], fill=int(110 * ma))
        from PIL import ImageFilter
        glow = glow.filter(ImageFilter.GaussianBlur(r * 0.9))
        im.paste((236, 230, 200), (int(x - r * 4), int(y - r * 4)), glow)
        d = ImageDraw.Draw(im, 'RGBA')
        d.ellipse([x - r, y - r, x + r, y + r], fill=(246, 240, 214, int(255 * ma)))
        off = r * 0.55
        bgc = im.getpixel((int(min(w - 1, x + r * 1.8)), int(y)))
        d.ellipse([x - r + off, y - r - off * 0.25, x + r + off, y + r - off * 0.25], fill=tuple(bgc) + (255,))
    return im


def render(cam, bgimg, light, fog, objs, extra=None):
    pt = Painter(cam, ss=SS, bg=bgimg, ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([HR.terrain_obj()] + objs), light)
    f = S1.post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


def cam_sw(dist, hgt, tz, bear=HR.KAABA_BEAR, tgt=(0.0, 0.0), fov=44):
    return S3.cam_at(bear, dist, hgt, (tgt[0], tgt[1], tz), fov)


# ---------- 1: kanca: tan öncesi, zirve ve mağaranın yeri ----------
def scene_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_sw(lerp(1700, 1480, p), lerp(70, 90, p), lerp(250, 262, p))
    k = 0.35 + 0.25 * p
    sun, light = light_night(k)
    bg = Image.blend(night_bd().view(cam, SS).convert('RGB'), predawn_bd().view(cam, SS).convert('RGB'), k)
    bg = sky_img(_Wrap(bg), cam, stars=0.8 * (1 - k), t=t)
    objs = HR.town(cam, S1.visible, lit=0.8)
    f = render(cam, bg, light, FOG_NIGHT, objs)
    return glow_on(f, cam, [(tuple(CAVE + np.array([0, 0, 2.0])), 9.0, 0.55 + 0.15 * math.sin(t * 2.0))], col=(1.0, 0.82, 0.48))


class _Wrap:
    """Hazır bir arka plan görüntüsünü sky_img'e vermek için."""
    def __init__(self, im):
        self.im = im

    def view(self, cam, ss):
        return self.im.copy()


# ---------- 2: Hira, Nur Dağı: gün doğumu ----------
def scene_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_sw(lerp(1450, 1300, p), lerp(95, 120, p), lerp(262, 268, p))
    k = 0.75 + 0.25 * p
    sun, light = light_night(k)
    bg = Image.blend(predawn_bd().view(cam, SS).convert('RGB'), day_bd().view(cam, SS).convert('RGB'), 0.35 * p)
    f = render(cam, bg, light, FOG_DUSK, HR.town(cam, S1.visible, lit=0.4 * (1 - p)))
    return f


# ---------- 3 ve 9: Mekke haritası: Kâbe ↔ Hira; tavaf ----------
KABE = (330.0, 1120.0)
HIRA = (800.0, 610.0)
EV = (240.0, 1040.0)


def _mecca_base():
    w, h = W, H
    c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 321)
    c *= (0.95 + 0.08 * st)[..., None]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((w * Z, h * Z), Image.BICUBIC)
    d = ImageDraw.Draw(im, 'RGBA')
    ink = tuple(int(v * 255) for v in S1.INKM)
    r = np.random.default_rng(322)
    # vadi (Mekke'nin yerleşimi): açık şerit
    val = [(KABE[0] + 520 * math.cos(a) * 0.35, KABE[1] + 300 * math.sin(a) * 0.5) for a in np.linspace(0, 2 * math.pi, 60)]
    d.polygon([(x * Z, y * Z) for x, y in val], fill=(246, 236, 210, 160))
    # dağlar: tarama işaretli tepecikler
    for _ in range(170):
        x = r.uniform(30, w - 30); y = r.uniform(380, h - 120)
        if math.hypot(x - KABE[0], (y - KABE[1]) * 1.3) < 210 or math.hypot(x - HIRA[0], y - HIRA[1]) < 110:
            continue
        if abs((y - KABE[1]) - (HIRA[1] - KABE[1]) / (HIRA[0] - KABE[0]) * (x - KABE[0])) < 60 and KABE[0] < x < HIRA[0]:
            continue
        s = r.uniform(14, 26)
        d.line([((x - s) * Z, (y + s * 0.6) * Z), (x * Z, (y - s * 0.5) * Z), ((x + s) * Z, (y + s * 0.6) * Z)], fill=ink + (130,), width=3 * Z, joint='curve')
    # Hira: belirgin sivri tepe
    x, y = HIRA
    d.polygon([((x - 70) * Z, (y + 40) * Z), (x * Z, (y - 70) * Z), ((x + 60) * Z, (y + 40) * Z)], fill=(150, 112, 84, 230), outline=ink + (255,))
    d.line([(x * Z, (y - 70) * Z), ((x + 14) * Z, (y + 40) * Z)], fill=ink + (120,), width=2 * Z)
    # pusula
    cx, cy = (w - 110) * Z, 470 * Z
    d.polygon([(cx, cy - 70 * Z), (cx - 14 * Z, cy), (cx, cy - 10 * Z)], fill=ink + (210,))
    d.polygon([(cx, cy - 70 * Z), (cx + 14 * Z, cy), (cx, cy - 10 * Z)], fill=(200, 170, 120, 210), outline=ink + (210,))
    fK = S1.ft('lora_b', 40 * Z)
    d.text((cx - fK.getlength('K') / 2, cy - 122 * Z), 'K', font=fK, fill=ink + (230,))
    return im


def mecca_base():
    return S1.cached_img('hira_mecca_v1', _mecca_base)


def _kaaba_icon(d, x, y, s=1.0):
    ink = tuple(int(v * 255) for v in S1.INKM)
    d.rectangle([(x - 22 * s) * Z, (y - 22 * s) * Z, (x + 22 * s) * Z, (y + 22 * s) * Z], fill=(24, 20, 20, 255), outline=ink + (255,), width=3 * Z)
    d.rectangle([(x - 22 * s) * Z, (y - 10 * s) * Z, (x + 22 * s) * Z, (y - 4 * s) * Z], fill=(214, 168, 70, 255))


def _label(d, x, y, txt, size=50, a=1.0):
    ink = tuple(int(v * 255) for v in S1.INKM)
    fnt = S1.ft('lora_b', size * Z)
    tw = fnt.getlength(txt)
    d.text((x * Z - tw / 2, y * Z), txt, font=fnt, fill=(250, 242, 224, int(210 * a)), stroke_width=7 * Z, stroke_fill=(250, 242, 224, int(210 * a)))
    d.text((x * Z - tw / 2, y * Z), txt, font=fnt, fill=ink + (int(255 * a),))


def _dash(d, pts, frac, col=(150, 46, 32), width=7, dash=22, a=1.0, head=True):
    n = max(2, int(len(pts) * min(1.0, frac)))
    acc = 0.0
    for k in range(n - 1):
        p, q = pts[k], pts[k + 1]
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if int(acc / dash) % 2 == 0:
            d.line([(p[0] * Z, p[1] * Z), (q[0] * Z, q[1] * Z)], fill=col + (int(230 * a),), width=width * Z)
        acc += L
    if head and frac > 0.05 and n >= 3:
        p, q = pts[n - 3], pts[n - 1]
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        Lh = 26
        d.polygon([(q[0] * Z, q[1] * Z), ((q[0] - Lh * math.cos(ang - 0.45)) * Z, (q[1] - Lh * math.sin(ang - 0.45)) * Z),
                   ((q[0] - Lh * math.cos(ang + 0.45)) * Z, (q[1] - Lh * math.sin(ang + 0.45)) * Z)], fill=col + (int(255 * a),))


ROUTE = S1.arc_pts(HIRA, KABE, 0.08, 80)


def scene_map(t, dur):
    im = mecca_base().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    _dash(d, list(ROUTE[::-1]), ease((t - 0.2) / 1.4), head=False)
    _kaaba_icon(d, *KABE)
    _label(d, KABE[0], KABE[1] + 34, 'Kâbe')
    _label(d, HIRA[0], HIRA[1] - 140, 'Hira')
    f = S1.post().apply(im, wobble=False)
    mx, my = ROUTE[40]
    return tag_on(np.clip(f, 0, 1).astype(np.float32), [(mx + 120, my + 30, '≈ 5 km', fade(t, 1.0, 0.4), 48)])


def scene_tawaf(t, dur):
    im = mecca_base().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    tk, tt, te = cue('h_tawaf', 'kabe', 2.9), cue('h_tawaf', 'tavaf', 3.4), cue('h_tawaf', 'ev', 1.7)
    _dash(d, list(ROUTE), ease(t / max(0.5, tk)), head=t < tk)
    # ev (temsilî simge)
    ae = fade(t, te - 0.1, 0.4)
    if ae > 0:
        x, y = EV
        ink = tuple(int(v * 255) for v in S1.INKM)
        d.rectangle([(x - 18) * Z, (y - 6) * Z, (x + 18) * Z, (y + 22) * Z], fill=(238, 226, 200, int(255 * ae)), outline=ink + (int(255 * ae),), width=3 * Z)
        d.polygon([((x - 24) * Z, (y - 4) * Z), (x * Z, (y - 26) * Z), ((x + 24) * Z, (y - 4) * Z)], fill=(150, 98, 52, int(255 * ae)))
        _label(d, x, y + 30, 'ev', 40, ae)
    _kaaba_icon(d, *KABE)
    _label(d, HIRA[0], HIRA[1] - 140, 'Hira')
    # tavaf: Kâbe'nin çevresinde saat yönünün tersine dönen ok
    ar = fade(t, tt - 0.2, 0.4)
    if ar > 0:
        R = 62
        ph = -(t - tt) * 2.4
        pts = [(KABE[0] + R * math.cos(ph + a), KABE[1] - R * math.sin(ph + a) * 0.8) for a in np.linspace(0, 5.2, 40)]
        d.line([(x * Z, y * Z) for x, y in pts], fill=(214, 168, 70, int(255 * ar)), width=7 * Z, joint='curve')
        p, q = pts[-3], pts[-1]
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        Lh = 24
        d.polygon([(q[0] * Z, q[1] * Z), ((q[0] - Lh * math.cos(ang - 0.5)) * Z, (q[1] - Lh * math.sin(ang - 0.5)) * Z),
                   ((q[0] - Lh * math.cos(ang + 0.5)) * Z, (q[1] - Lh * math.sin(ang + 0.5)) * Z)], fill=(214, 168, 70, int(255 * ar)))
    # tavaftan sonra eve
    ah = fade(t, tt + 0.6, 0.3)
    if ah > 0:
        _dash(d, [(KABE[0] - 30 + (EV[0] - KABE[0] + 30) * s, KABE[1] - 10 + (EV[1] + 30 - KABE[1] + 10) * s) for s in np.linspace(0, 1, 20)],
              ease((t - tt - 0.6) / 0.6), width=5, a=0.9)
    f = S1.post().apply(im, wobble=False)
    return tag_on(np.clip(f, 0, 1).astype(np.float32), [(KABE[0] + 20, KABE[1] + 150, 'tavaf', ar, 40)])


# ---------- 4: dik ve sivri tepe ----------
def scene_peak(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_sw(lerp(2300, 2050, p), lerp(140, 150, p), lerp(200, 210, p), bear=HR.KAABA_BEAR - 8)
    sun, light = light_day()
    f = render(cam, day_bd().view(cam, SS), light, FOG_DAY, HR.town(cam, S1.visible))
    xy, z = cam.proj(np.array([tuple(SUM)], float))
    return tag_on(f, [(xy[0][0], xy[0][1] - 80, 'sivri tepe', fade(t, 2.2, 0.5), 40)])


# ---------- 5: mağara zirvenin ≈ 20 m altında ----------
def scene_cave(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_sw(lerp(330, 290, p), lerp(330, 326, p), 305.0, tgt=(CAVE[0] * 0.5, CAVE[1] * 0.5))
    sun, light = light_day()
    objs = HR.cave_mouth() + HR.scatter_rocks(CAVE[:2], 18, 26, 7)
    f = render(cam, day_bd().view(cam, SS), light, FOG_DAY, objs)
    xy, z = cam.proj(np.array([tuple(SUM), tuple(CAVE + np.array([0, 0, 2.0]))], float))
    a = fade(t, 0.4, 0.4)
    if a > 0:
        im = to_im(f)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        x0 = max(xy[0][0], xy[1][0]) + 70
        for yy in (xy[0][1], xy[1][1]):
            d.line([(x0 - 16, yy), (x0 + 16, yy)], fill=_a(INK, a), width=4)
            d.line([(x0 - 40, yy), (x0 - 18, yy)], fill=_a(INK, 0.5 * a), width=2)
        d.line([(x0, xy[0][1]), (x0, xy[1][1])], fill=_a(INK, a), width=4)
        im.alpha_composite(lay)
        f = to_f(im)
    f = glow_on(f, cam, [(tuple(CAVE + np.array([0, 0, 2.0])), 3.0, 0.5 * a)])
    return tag_on(f, [(max(xy[0][0], xy[1][0]) + 170, (xy[0][1] + xy[1][1]) / 2, '≈ 20 m', a, 44),
                      (xy[1][0], xy[1][1] + 90, 'mağara', fade(t, 0.9, 0.4), 38)])


# ---------- 6: kaya blokları arasında tünel gibi boşluk (dıştan) ----------
def scene_rocks(t, dur):
    p = ease(t / max(dur, 1e-6))
    dx, dy = math.sin(math.radians(HR.KAABA_BEAR)), math.cos(math.radians(HR.KAABA_BEAR))
    cam = S3.cam_at(HR.KAABA_BEAR + lerp(-16, -6, p), lerp(34, 27, p), CAVE[2] + lerp(6.0, 5.0, p),
                    (CAVE[0] + dx * 1.0, CAVE[1] + dy * 1.0, CAVE[2] + 3.0), 46)
    sun, light = light_day()
    objs = HR.cave_mouth() + HR.scatter_rocks(CAVE[:2], 14, 14, 9, size=(0.5, 1.3))
    f = render(cam, day_bd().view(cam, SS), light, FOG_DAY, objs)
    xy, z = cam.proj(np.array([(CAVE[0] + dx * 1.6, CAVE[1] + dy * 1.6, CAVE[2] + 1.4), (CAVE[0], CAVE[1], CAVE[2] + 6.5)], float))
    f = tag_on(f, [(xy[1][0], xy[1][1] - 90, 'üst üste kaya blokları', fade(t, 0.5, 0.4), 38),
                   (xy[0][0], xy[0][1] + 150, 'tünel gibi boşluk', fade(t, 2.6, 0.4), 38)])
    im = to_im(f)
    d = ImageDraw.Draw(im, 'RGBA')
    fnt = S1.ft('lora_i', 30)
    note = 'yalnız dıştan, temsilî; içi çizilmedi'
    tw = fnt.getlength(note)
    d.text((W / 2 - tw / 2, H * 0.86), note, font=fnt, fill=(250, 242, 224, 230), stroke_width=4, stroke_fill=(60, 40, 26, 160))
    return to_f(im)


# ---------- 7: inziva: ramazan gecesi, hilal ----------
def scene_retreat(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_sw(lerp(1250, 1150, p), lerp(160, 170, p), lerp(250, 258, p), bear=HR.KAABA_BEAR + 6)
    sun, light = light_night(0.0)
    tp = cue('h_retreat', 'peygamber', 4.3)
    bg = sky_img(night_bd(), cam, stars=1.0, t=t, moon=(0.70, 0.17, 30, fade(t, tp - 0.6, 0.8)))
    f = render(cam, bg, light, FOG_NIGHT, HR.town(cam, S1.visible, lit=0.5 * (1 - p)))
    return glow_on(f, cam, [(tuple(CAVE + np.array([0, 0, 2.0])), 6.0, 0.35 + 0.1 * math.sin(t * 1.7))], col=(1.0, 0.80, 0.46))


# ---------- 8: azık: süt, kuru et, zeytinyağı, kuru ekmek (2B natürmort) ----------
def _cloth():
    w, h = W, H
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.array([0.80, 0.66, 0.50], np.float32)
    stripe = (np.sin(xx / 18.0) * 0.5 + 0.5) ** 6 * 0.10 + ((yy // 180) % 2) * 0.04
    c = base[None, None] * (0.94 + stripe[..., None])
    st = PT.fbm(h, w, [(200, .5), (60, .3), (14, .2)], 331)
    c *= (0.93 + 0.1 * st)[..., None]
    for (y0, col) in ((300, (0.56, 0.24, 0.18)), (1620, (0.56, 0.24, 0.18))):
        band = np.clip(1 - np.abs(yy - y0) / 40.0, 0, 1)
        c = c * (1 - band[..., None] * 0.6) + band[..., None] * np.array(col, np.float32)[None, None] * 0.6
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((w * Z, h * Z), Image.BICUBIC)


def cloth_base():
    return S1.cached_img('hira_cloth_v1', _cloth)


class _Scaled:
    """ImageDraw sarmalayıcı: ss kat koordinatları bir merkez çevresinde ölçekler (natürmort nesnelerini büyütmek için)."""
    def __init__(self, d, k, c):
        self.d, self.k, self.cx, self.cy = d, k, c[0] * Z, c[1] * Z

    def _p(self, x, y):
        return self.cx + (x - self.cx) * self.k, self.cy + (y - self.cy) * self.k

    def _xy(self, xy):
        if len(xy) == 4 and not isinstance(xy[0], (tuple, list)):
            a = self._p(xy[0], xy[1]); b = self._p(xy[2], xy[3])
            return [a[0], a[1], b[0], b[1]]
        return [self._p(*q) for q in xy]

    def _kw(self, kw):
        if 'width' in kw:
            kw = dict(kw); kw['width'] = int(kw['width'] * self.k)
        return kw

    def ellipse(self, xy, **kw):
        self.d.ellipse(self._xy(xy), **self._kw(kw))

    def rectangle(self, xy, **kw):
        self.d.rectangle(self._xy(xy), **self._kw(kw))

    def polygon(self, xy, **kw):
        self.d.polygon(self._xy(xy), **self._kw(kw))

    def line(self, xy, **kw):
        self.d.line(self._xy(xy), **self._kw(kw))

    def arc(self, xy, a0, a1, **kw):
        self.d.arc(self._xy(xy), a0, a1, **self._kw(kw))


def _shadow(d, cx, cy, rx, ry, a):
    for k in range(6):
        s = 1 + k * 0.08
        d.ellipse([(cx - rx * s) * Z, (cy - ry * s + 18) * Z, (cx + rx * s) * Z, (cy + ry * s + 18) * Z], fill=(60, 40, 26, int(22 * a)))


def scene_food(t, dur):
    im = cloth_base().copy()
    d = _Scaled(ImageDraw.Draw(im, 'RGBA'), 1.22, (540, 860))
    ink = tuple(int(v * 255) for v in S1.INKM)
    ts, te, ty, tb = cue('h_food', 'sut', 1.3), cue('h_food', 'et', 2.1), cue('h_food', 'yag', 2.8), cue('h_food', 'ekmek', 3.8)
    # süt: toprak kâse
    a = fade(t, ts - 0.15, 0.3)
    if a > 0:
        cx, cy = 330, 640
        _shadow(d, cx, cy, 150, 70, a)
        d.ellipse([(cx - 150) * Z, (cy - 70) * Z, (cx + 150) * Z, (cy + 80) * Z], fill=(150, 92, 58, int(255 * a)), outline=ink + (int(255 * a),), width=3 * Z)
        d.ellipse([(cx - 130) * Z, (cy - 62) * Z, (cx + 130) * Z, (cy + 40) * Z], fill=(248, 244, 232, int(255 * a)), outline=(120, 74, 44, int(255 * a)), width=2 * Z)
        d.arc([(cx - 100) * Z, (cy - 50) * Z, (cx + 60) * Z, (cy + 10) * Z], 200, 300, fill=(255, 255, 255, int(200 * a)), width=4 * Z)
    # kuru et: şeritler
    a = fade(t, te - 0.15, 0.3)
    if a > 0:
        for k, (x0, y0, ang) in enumerate(((620, 560, 0.25), (650, 640, 0.05), (600, 720, -0.15))):
            L, w_ = 250, 46
            c, s = math.cos(ang), math.sin(ang)
            pts = [(x0 + c * u - s * v, y0 + s * u + c * v) for (u, v) in ((0, -w_ / 2), (L, -w_ / 2 + 6), (L + 10, 0), (L, w_ / 2 - 4), (0, w_ / 2), (-8, 0))]
            d.polygon([(x * Z, y * Z) for x, y in pts], fill=(124 - 10 * k, 58, 40, int(255 * a)), outline=ink + (int(220 * a),))
            d.line([((x0 + 20 * c) * Z, (y0 + 20 * s) * Z), ((x0 + (L - 30) * c) * Z, (y0 + (L - 30) * s) * Z)], fill=(170, 96, 70, int(160 * a)), width=4 * Z)
    # zeytinyağı: küçük toprak testi
    a = fade(t, ty - 0.15, 0.3)
    if a > 0:
        cx, cy = 370, 1010
        _shadow(d, cx, cy + 60, 90, 40, a)
        d.ellipse([(cx - 95) * Z, (cy - 60) * Z, (cx + 95) * Z, (cy + 110) * Z], fill=(176, 112, 70, int(255 * a)), outline=ink + (int(255 * a),), width=3 * Z)
        d.rectangle([(cx - 34) * Z, (cy - 120) * Z, (cx + 34) * Z, (cy - 50) * Z], fill=(170, 106, 66, int(255 * a)), outline=ink + (int(255 * a),), width=3 * Z)
        d.ellipse([(cx - 44) * Z, (cy - 136) * Z, (cx + 44) * Z, (cy - 108) * Z], fill=(120, 110, 40, int(255 * a)), outline=ink + (int(255 * a),), width=3 * Z)
        d.arc([(cx + 60) * Z, (cy - 70) * Z, (cx + 140) * Z, (cy + 20) * Z], 270, 90, fill=ink + (int(255 * a),), width=6 * Z)
    # kuru ekmek: yuvarlak, kızarmış benekli
    a = fade(t, tb - 0.15, 0.3)
    if a > 0:
        cx, cy = 720, 1000
        _shadow(d, cx, cy, 190, 120, a)
        d.ellipse([(cx - 190) * Z, (cy - 120) * Z, (cx + 190) * Z, (cy + 120) * Z], fill=(214, 168, 108, int(255 * a)), outline=ink + (int(255 * a),), width=3 * Z)
        r = np.random.default_rng(5)
        for _ in range(26):
            u, v = r.uniform(-1, 1), r.uniform(-1, 1)
            if u * u + v * v > 0.8:
                continue
            x, y, s = cx + u * 170, cy + v * 100, r.uniform(8, 18)
            d.ellipse([(x - s) * Z, (y - s * 0.7) * Z, (x + s) * Z, (y + s * 0.7) * Z], fill=(150, 96, 52, int(150 * a)))
    f = S1.post().apply(im, wobble=False)
    sp = lambda x, y: (540 + (x - 540) * 1.22, 860 + (y - 860) * 1.22)
    items = [(*sp(330, 790), 'süt', fade(t, ts, 0.3), 38), (*sp(640, 830), 'kuru et', fade(t, te, 0.3), 38),
             (*sp(370, 1180), 'zeytinyağı', fade(t, ty, 0.3), 38), (*sp(720, 1170), 'kuru ekmek', fade(t, tb, 0.3), 38)]
    return tag_on(np.clip(f, 0, 1).astype(np.float32), items)


# ---------- 10: Kadir Gecesi, sabaha karşı ----------
def scene_night(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_sw(lerp(1500, 1300, p), lerp(110, 130, p), lerp(258, 266, p))
    tsb = cue('h_night', 'sabah', 6.7)
    k = 0.6 * ease((t - tsb + 0.5) / 4.0)
    sun, light = light_night(k)
    bg = Image.blend(night_bd().view(cam, SS).convert('RGB'), predawn_bd().view(cam, SS).convert('RGB'), k)
    bg = sky_img(_Wrap(bg), cam, stars=1.0 - k, t=t)
    f = render(cam, bg, light, FOG_NIGHT, HR.town(cam, S1.visible, lit=0.0))
    ta = cue('h_night', 'alak', 9.3)
    g = 0.4 + 0.5 * fade(t, ta - 0.6, 1.2)
    return glow_on(f, cam, [(tuple(CAVE + np.array([0, 0, 2.0])), 8.0 + 6.0 * fade(t, ta - 0.6, 1.4), g)], col=(1.0, 0.84, 0.52))


# ---------- 11: "Oku" ----------
def scene_oku(t, dur):
    cam = cam_sw(1300, 130, 266)
    sun, light = light_night(0.62)
    bg = Image.blend(night_bd().view(cam, SS).convert('RGB'), predawn_bd().view(cam, SS).convert('RGB'), 0.62)
    bg = sky_img(_Wrap(bg), cam, stars=0.35, t=t)
    f = render(cam, bg, light, FOG_NIGHT, HR.town(cam, S1.visible, lit=0.0))
    f = glow_on(f, cam, [(tuple(CAVE + np.array([0, 0, 2.0])), 14.0, 0.9)], col=(1.0, 0.84, 0.52))
    to = cue('h_oku', 'oku', 1.1)
    a = fade(t, to - 0.2, 0.45)
    if a <= 0:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fnt = S1.ft('lora_b', 230)
    txt = '“Oku”'
    tw = fnt.getlength(txt)
    y = H * 0.36
    d.text((W / 2 - tw / 2, y), txt, font=fnt, fill=(255, 232, 170, int(255 * a)), stroke_width=8, stroke_fill=(70, 44, 24, int(200 * a)))
    f2 = S1.ft('lora_i', 40)
    s2 = 'Alak sûresi, 1'
    tw2 = f2.getlength(s2)
    d.text((W / 2 - tw2 / 2, y + 290), s2, font=f2, fill=(250, 242, 224, int(235 * a)), stroke_width=4, stroke_fill=(40, 28, 20, int(180 * a)))
    im.alpha_composite(lay)
    return to_f(im)


# ---------- 12: 23 yıl ----------
def scene_23(t, dur):
    bg = np.ones((H, W, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(H // 4, W // 4, [(120, .6), (40, .4)], 341)
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    bg *= (0.95 + 0.07 * st)[..., None]
    im = to_im(bg)
    d = ImageDraw.Draw(im, 'RGBA')
    x0, x1, y = 120, 960, int(H * 0.46)
    s = ease((t - 0.2) / 2.0)
    d.rounded_rectangle([x0, y - 22, x1, y + 22], radius=22, fill=(236, 222, 190, 255), outline=BROWN + (255,), width=4)
    if s > 0:
        d.rounded_rectangle([x0, y - 22, x0 + (x1 - x0) * s, y + 22], radius=22, fill=(214, 168, 70, 255))
    for k in range(24):
        xx = x0 + (x1 - x0) * k / 23
        d.line([(xx, y + 30), (xx, y + (52 if k % 5 == 0 else 40))], fill=INK + (200,), width=3)
    f1 = S1.ft('lora_b', 64)
    d.text((x0 - 10, y - 120), '610', font=f1, fill=INK + (255,))
    f2 = S1.ft('lora_b', 92)
    txt = '23 yıl'
    tw = f2.getlength(txt)
    a = fade(t, 1.0, 0.5)
    d.text((W / 2 - tw / 2, y + 90), txt, font=f2, fill=_a(INK, a))
    f3 = S1.ft('lora_i', 40)
    sub = 'Kur’an’ın inişi'
    tw3 = f3.getlength(sub)
    d.text((W / 2 - tw3 / 2, y + 205), sub, font=f3, fill=_a(BROWN, a))
    return to_f(im)


# ---------- 13: Osmanlı sarnıcı kalıntısı ----------
def scene_cistern(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(HR.KAABA_BEAR + lerp(30, 18, p), lerp(70, 56, p), SUM[2] + lerp(14, 10, p), (CIS[0], CIS[1], CIS[2] - 4), 46)
    sun, light = light_day()
    objs = HR.cistern() + HR.cave_mouth() + HR.scatter_rocks(CIS[:2], 16, 22, 11, size=(0.4, 1.1))
    f = render(cam, day_bd().view(cam, SS), light, FOG_DAY, objs)
    xy, z = cam.proj(np.array([tuple(CIS + np.array([0, 0, 1.5])), tuple(CAVE + np.array([0, 0, 2.0]))], float))
    to = cue('h_cistern', 'osmanli', 1.9)
    return tag_on(f, [(xy[0][0], xy[0][1] - 110, 'sarnıç kalıntısı', fade(t, to + 0.4, 0.4), 38),
                      (xy[1][0], xy[1][1] + 100, 'mağara', fade(t, 0.5, 0.4), 36)])


# ---------- 14: soru: akşam, eteklerde bugünkü yerleşim ----------
def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_sw(lerp(2100, 1950, p), lerp(240, 250, p), lerp(170, 180, p), bear=HR.KAABA_BEAR + 10)
    sun, light = light_dusk()
    f = render(cam, dusk_bd().view(cam, SS), light, FOG_DUSK, HR.town(cam, S1.visible, lit=0.9))
    return f


SCENES = {'h_hook': scene_hook, 'h_name': scene_name, 'h_map': scene_map, 'h_peak': scene_peak, 'h_cave': scene_cave,
          'h_rocks': scene_rocks, 'h_retreat': scene_retreat, 'h_food': scene_food, 'h_tawaf': scene_tawaf, 'h_night': scene_night,
          'h_oku': scene_oku, 'h_23': scene_23, 'h_cistern': scene_cistern, 'h_question': scene_question}
