# Short 11 (Sultanahmet: "Mimarı bir sedef ustasıydı") sahneleri; kendi motorumuzla.
# Kişi çizilmez (padişah, Mehmed Ağa, Sinan yok): sedef kakma pano, sikkeler, su kemeri, plan, çini anlatır; yazı ve kitâbe yok.
# Kâbe yalnız dıştan. Bilgiler: TDV İslâm Ansiklopedisi, "Sultan Ahmed Camii ve Külliyesi", "Mehmed Ağa, Sedefkâr". Çizimler temsilîdir.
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
import scenes_v07 as S7  # noqa: E402
import scenes_v08 as S8  # noqa: E402
import scenes_v09 as S9  # noqa: E402
import scenes_v10 as S10  # noqa: E402
from sb.geo import Cam, Face, Light, Obj, Painter, nrm  # noqa: E402
from sb import sultanahmet as SA  # noqa: E402
from sb import suleymaniye as SL  # noqa: E402
from sb import models as M  # noqa: E402
from sb import paint as PT  # noqa: E402
from sb.eyup import plane_tree  # noqa: E402
from sb.aqsa import cypress  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
V11 = os.path.join(S1.WORK, 'v11')
try:
    TIM = json.load(open(os.path.join(V11, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
FOG_D, FOG_G, FOG_N, FOG_DU = S9.FOG_D, S9.FOG_G, S9.FOG_N, S9.FOG_DU
SAND = (0.74, 0.72, 0.64)


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def world(cam, lit=0.0, grow=1.0, domes=1.0, mins=1.0, mgrow=None, kul=True, hagia=True, near=45.0):
    objs = SA.mosque(cam, grow=grow, domes=domes, lit=lit, minarets=mins, mgrow=mgrow)
    if kul:
        objs += SA.kulliye(cam, lit=lit)
    objs += SA.hippodrome(cam)
    if hagia and S1.visible(cam, (SA.AYASOFYA[0], SA.AYASOFYA[1], 30.0), 700):
        objs += SA.hagia(cam, lit=lit)
    objs += SA.surroundings(cam, near=near)
    objs.append(SA.sea())
    return objs


def render(cam, bg, light, fog, objs, sun=None, shadow=0.0, sand=SAND):
    return S9.render(cam, bg, light, fog, objs, sun, shadow, sand=sand)


def note_on(f, text, y=H * 0.885, size=30):
    im = to_im(f)
    d = ImageDraw.Draw(im, 'RGBA')
    fnt = S1.ft('lora_i', size)
    tw = fnt.getlength(text)
    d.text((W / 2 - tw / 2, y), text, font=fnt, fill=(250, 242, 224, 230), stroke_width=3, stroke_fill=(60, 40, 28, 160))
    return to_f(im)


# ---------- 1-2: sedef kakma pano (kapı kanadı, temsilî): yıldızlar sedef, haçlar bağa, çizgiler ve çerçeve fildişi ----------
PANEL = (70, 420, 1010, 1170)
FR = 34
GRID = 150.0
WOOD = np.array([0.30, 0.19, 0.12])
IVORY = (236, 226, 200)
BAGA = (128, 62, 30)
_CACHE = {}


def _pieces():
    if 'pieces' in _CACHE:
        return _CACHE['pieces']
    x0, y0, x1, y1 = PANEL
    fx0, fy0, fx1, fy1 = x0 + FR, y0 + FR, x1 - FR, y1 - FR
    cx, cy = (fx0 + fx1) / 2, (fy0 + fy1) / 2
    g = GRID
    out = []
    r = np.random.default_rng(1617)
    for i in range(-4, 5):
        for j in range(-4, 5):
            sx, sy = cx + i * g, cy + j * g
            if fx0 - 0.5 * g < sx < fx1 + 0.5 * g and fy0 - 0.5 * g < sy < fy1 + 0.5 * g:
                star = [(sx + (0.46 if k % 2 == 0 else 0.28) * g * math.cos(k * math.pi / 8), sy + (0.46 if k % 2 == 0 else 0.28) * g * math.sin(k * math.pi / 8))
                        for k in range(16)]
                out.append({'kind': 'sedef', 'pts': star, 'c': (sx, sy)})
            hx, hy = sx + g / 2, sy + g / 2
            if fx0 - 0.3 * g < hx < fx1 + 0.3 * g and fy0 - 0.3 * g < hy < fy1 + 0.3 * g:
                a, b = 0.21 * g, 0.065 * g
                cross = []
                for k in range(4):
                    ang = math.pi / 4 + k * math.pi / 2
                    ux, uy = math.cos(ang), math.sin(ang)
                    vx, vy = -uy, ux
                    cross += [(hx + ux * b - vx * b, hy + uy * b - vy * b), (hx + ux * a - vx * b, hy + uy * a - vy * b),
                              (hx + ux * a + vx * b, hy + uy * a + vy * b), (hx + ux * b + vx * b, hy + uy * b + vy * b)]
                out.append({'kind': 'baga', 'pts': cross, 'c': (hx, hy)})
    dmax = max(math.hypot(p['c'][0] - cx, p['c'][1] - cy) for p in out)
    for p in out:
        p['t'] = 0.15 + 2.5 * math.hypot(p['c'][0] - cx, p['c'][1] - cy) / dmax + r.uniform(0, 0.25)
    _CACHE['pieces'] = (out, (fx0, fy0, fx1, fy1))
    return _CACHE['pieces']


def _panel_base():
    """Ahşap zemin, çerçeve şeritleri ve atölyenin koyu arka planı (2×)."""
    if 'base' in _CACHE:
        return _CACHE['base']
    w, h = W * Z, H * Z
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bg = np.array([0.17, 0.12, 0.09], np.float32) * (1 - 0.35 * (yy / h))[..., None]
    lightg = np.exp(-(((xx - w * 0.2) / (w * 0.9)) ** 2 + ((yy - h * 0.1) / (h * 0.6)) ** 2))
    bg = bg + np.array([0.10, 0.07, 0.04], np.float32) * lightg[..., None]
    x0, y0, x1, y1 = [v * Z for v in PANEL]
    pw, ph = int(x1 - x0), int(y1 - y0)
    n = PT.fbm(ph // 4, pw // 4, [(40, .5), (12, .3), (4, .2)], 7)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((pw, ph), Image.BILINEAR), np.float32) / 255.0
    py = np.arange(ph, dtype=np.float32)[:, None]
    px = np.arange(pw, dtype=np.float32)[None, :]
    grain = 0.5 + 0.5 * np.sin(py * 0.09 + 7.0 * n + 0.004 * px)
    wood = WOOD[None, None] * (0.82 + 0.22 * grain[..., None] + 0.10 * (n[..., None] - 0.5))
    bg[int(y0):int(y0) + ph, int(x0):int(x0) + pw] = wood
    im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im, 'RGBA')
    # çerçeve: dış fildişi, bağa şerit (küçük fildişi baklavalarla), iç fildişi
    d.rectangle([x0, y0, x1, y1], outline=IVORY + (255,), width=8 * Z)
    m = 10 * Z
    d.rectangle([x0 + m, y0 + m, x1 - m, y1 - m], outline=BAGA + (255,), width=16 * Z)
    step = 30 * Z
    for (ax, ay, bx, by) in ((x0 + m, y0 + m + 8 * Z, x1 - m, y0 + m + 8 * Z), (x0 + m, y1 - m - 8 * Z, x1 - m, y1 - m - 8 * Z)):
        for k in range(int((bx - ax) / step)):
            cx = ax + step * (k + 0.5)
            d.polygon([(cx - 6 * Z, ay), (cx, ay - 5 * Z), (cx + 6 * Z, ay), (cx, ay + 5 * Z)], fill=IVORY + (255,))
    for (ax, ay, bx, by) in ((x0 + m + 8 * Z, y0 + m, x0 + m + 8 * Z, y1 - m), (x1 - m - 8 * Z, y0 + m, x1 - m - 8 * Z, y1 - m)):
        for k in range(int((by - ay) / step)):
            cy = ay + step * (k + 0.5)
            d.polygon([(ax, cy - 6 * Z), (ax + 5 * Z, cy), (ax, cy + 6 * Z), (ax - 5 * Z, cy)], fill=IVORY + (255,))
    d.rectangle([x0 + FR * Z - 4 * Z, y0 + FR * Z - 4 * Z, x1 - FR * Z + 4 * Z, y1 - FR * Z + 4 * Z], outline=IVORY + (255,), width=4 * Z)
    _CACHE['base'] = im
    return im


def _nacre(x, y, t):
    ph = 0.010 * x + 0.007 * y + 1.2 * t
    return (0.91 + 0.035 * math.sin(ph), 0.90 + 0.03 * math.sin(ph + 2.1), 0.88 + 0.04 * math.sin(ph + 4.2))


def _rgb(c, a=1.0):
    return tuple(int(max(0, min(1, v)) * 255) for v in c) + (int(255 * max(0.0, min(1.0, a))),)


def panel_image(t, t_shift=0.0, gleam=None, all_on=False):
    """Pano (2× PIL RGBA): t: sahne zamanı; parçalar kendi zamanında yerleşir; gleam: parıltı şeridinin konumu (0..1)."""
    im = _panel_base().copy()
    pieces, (fx0, fy0, fx1, fy1) = _pieces()
    lay = Image.new('RGBA', (int((fx1 - fx0) * Z), int((fy1 - fy0) * Z)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, 'RGBA')
    sparks = []
    for p in pieces:
        tp = p['t'] + t_shift
        a = 1.0 if all_on else ease((t - tp) / 0.25)
        if a <= 0.01:
            continue
        cx, cy = p['c']
        s = 1.0 + 0.25 * (1 - a)
        pts = [((cx + (x - cx) * s - fx0) * Z, (cy + (y - cy) * s - fy0) * Z) for (x, y) in p['pts']]
        if p['kind'] == 'sedef':
            col = _nacre(cx, cy, t)
            if gleam is not None:
                gpos = -300 + 2300 * gleam
                gv = math.exp(-(((cx - fx0) + 0.6 * (cy - fy0) - gpos) / 110.0) ** 2)
                col = tuple(min(1.0, c + 0.22 * gv) for c in col)
            d.polygon(pts, fill=_rgb(col, a), outline=IVORY + (int(255 * a),), width=3 * Z)
            inner = [((cx + (x - cx) * s * 0.55 - fx0 - 4) * Z, (cy + (y - cy) * s * 0.55 - fy0 - 4) * Z) for (x, y) in p['pts']]
            d.polygon(inner, fill=_rgb(tuple(min(1.0, c + 0.07) for c in col), 0.55 * a))
        else:
            d.polygon(pts, fill=BAGA + (int(255 * a),), outline=IVORY + (int(255 * a),), width=2 * Z)
            d.ellipse([(cx - fx0 - 6) * Z, (cy - fy0 - 5) * Z, (cx - fx0 + 4) * Z, (cy - fy0 + 3) * Z], fill=(70, 30, 14, int(160 * a)))
        if not all_on and 0 < t - tp < 0.4:
            sparks.append((cx, cy, 1 - (t - tp) / 0.4))
    im.alpha_composite(lay, (int(fx0 * Z), int(fy0 * Z)))
    d2 = ImageDraw.Draw(im, 'RGBA')
    for (cx, cy, a) in sparks:
        L = 26 * Z * (0.6 + 0.4 * a)
        X, Y = cx * Z, cy * Z
        for (dx, dy) in ((1, 0), (0, 1)):
            d2.polygon([(X - dx * L, Y - dy * L), (X + dy * 3 * Z, Y + dx * 3 * Z), (X + dx * L, Y + dy * L), (X - dy * 3 * Z, Y - dx * 3 * Z)],
                       fill=(255, 252, 240, int(220 * a)))
    return im


def _coins(d, t, t0, n=8, cx=W / 2, rim=1655):
    """Gümüş sikkeler (yazısız) düşer; kâsenin ağzında kaybolur."""
    r = np.random.default_rng(42)
    landed = 0
    for k in range(n):
        tk = t0 + 0.16 * k
        x = cx + r.uniform(-70, 70)
        y0 = 1345.0
        spin = r.uniform(4, 9)
        if t < tk:
            continue
        tau = t - tk
        y = y0 + 0.5 * 2600 * tau * tau
        if y > rim:
            landed += 1
            continue
        R = 21
        sq = 0.25 + 0.75 * abs(math.cos(spin * tau + k))
        d.ellipse([(x - R) * Z, (y - R * sq) * Z, (x + R) * Z, (y + R * sq) * Z], fill=(206, 208, 212, 255), outline=(120, 120, 128, 255), width=3 * Z)
        d.ellipse([(x - R * 0.6) * Z, (y - R * 0.6 * sq) * Z, (x + R * 0.6) * Z, (y + R * 0.6 * sq) * Z], outline=(160, 160, 168, 255), width=2 * Z)
    return landed


def _bowl(d, a, landed, cx=W / 2, rim=1655, front=False):
    """Bakır kâse: front=False iç kısım, True ön gövde."""
    if a <= 0.01:
        return
    w2, h2 = 190, 46
    cu = (178, 104, 58)
    if not front:
        d.ellipse([(cx - w2) * Z, (rim - h2) * Z, (cx + w2) * Z, (rim + h2) * Z], fill=(92, 50, 28, int(255 * a)), outline=cu + (int(255 * a),), width=6 * Z)
        r = np.random.default_rng(7)
        for k in range(landed):
            x = cx + r.uniform(-110, 110); y = rim + r.uniform(-14, 22)
            d.ellipse([(x - 20) * Z, (y - 7) * Z, (x + 20) * Z, (y + 7) * Z], fill=(206, 208, 212, int(255 * a)), outline=(120, 120, 128, int(255 * a)), width=2 * Z)
        return
    pts = [(cx - w2, rim)] + [(cx - w2 * math.cos(u), rim + 150 * math.sin(u) ** 0.8) for u in np.linspace(0, math.pi, 24)] + [(cx + w2, rim)]
    pts += [(cx + w2 * math.cos(u), rim + h2 * math.sin(u)) for u in np.linspace(0, math.pi, 16)]
    d.polygon([(x * Z, y * Z) for (x, y) in pts], fill=cu + (int(255 * a),), outline=(90, 46, 22, int(255 * a)))
    d.line([((cx - w2 * 0.8) * Z, (rim + 70) * Z), ((cx + w2 * 0.8) * Z, (rim + 70) * Z)], fill=(214, 150, 96, int(140 * a)), width=4 * Z)


def _zoom(im, s, cy=0.5):
    if abs(s - 1.0) < 1e-3:
        return im
    w, h = im.size
    cw, ch = w / s, h / s
    x0 = (w - cw) / 2
    y0 = (h - ch) * cy
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.BICUBIC)


def scene_hook(t, dur):
    ts, tf = cue('s_hook', 'satip', 4.4), cue('s_hook', 'fakir', 5.3)
    zoom = lerp(1.16, 1.0, ease(t / 3.4))
    im = panel_image(t, gleam=ease((t - 3.0) / 1.6) if t > 3.0 else None)
    im = _zoom(im, zoom, cy=0.40)
    d = ImageDraw.Draw(im, 'RGBA')
    ba = fade(t, ts - 0.5, 0.4)
    landed = 0
    if ba > 0:
        _bowl(d, ba, 0)
        landed = _coins(d, t, ts + 0.05)
        _bowl(d, ba, landed)
        _bowl(d, ba, landed, front=True)
    f = np.clip(S1.post().apply(im.convert('RGB'), wobble=False), 0, 1).astype(np.float32)
    return f


def scene_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    im = panel_image(t + 6.5, all_on=True, gleam=ease((t - 0.3) / 2.0))
    im = _zoom(im, lerp(1.0, 1.10, p), cy=0.42)
    f = np.clip(S1.post().apply(im.convert('RGB'), wobble=False), 0, 1).astype(np.float32)
    pieces, (fx0, fy0, fx1, fy1) = _pieces()
    s = lerp(1.0, 1.10, p)

    def sc(x, y):
        cw, ch = W / s, H / s
        x0 = (W - cw) / 2
        y0 = (H - ch) * 0.42
        return ((x - x0) * s, (y - y0) * s)
    cx, cy = (fx0 + fx1) / 2, (fy0 + fy1) / 2
    a1 = sc(cx, cy)
    a2 = sc(cx + GRID / 2, cy + GRID / 2)
    a3 = sc(PANEL[0] + 18, (PANEL[1] + PANEL[3]) / 2)
    items = [(a1[0], a1[1] - 92, 'sedef', fade(t, 0.5, 0.3), 40), (a2[0] + 40, a2[1] + 70, 'bağa', fade(t, 1.0, 0.3), 40),
             (a3[0] + 120, a3[1] + 130, 'fildişi', fade(t, 1.5, 0.3), 40)]
    f = tag_on(f, items)
    return note_on(f, 'kapı kanadı süslemesi, temsilî', y=H * 0.835, size=30)


# ---------- 3: Mimar Sinan: Süleymaniye ----------
def scene_sinan(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(24, 16, p), lerp(300, 284, p), lerp(66, 60, p), (0, 20, 26), 42)
    sun, light = S8.light_gold()
    f = S10.render(cam, S8.ist_bd('gold').view(cam, SS), light, FOG_G, S10.world(cam), sun, 0.2)
    xy, z = cam.proj(np.array([(0.0, 0.0, SL.Z_DRUM + 18.0)], float))
    return tag_on(f, [(xy[0][0], xy[0][1] - 60, 'Süleymaniye', fade(t, 0.4, 0.4), 40)])


# ---------- 4: su nâzırlığı: su kemeri (temsilî) ----------
_RW = np.random.default_rng(1606)
AQ_TREES = []
while len(AQ_TREES) < 70:
    x, y = _RW.uniform(-200, 200), _RW.uniform(-160, 200)
    if abs(y) > 9 and not (abs(x - 24) < 10):
        AQ_TREES.append((x, y, _RW.uniform(10, 18), _RW.integers(0, 4)))


def stream(flow):
    def fn(u, v, P, flow=flow):
        n = len(u)
        w = np.repeat(np.array([0.36, 0.54, 0.62])[None], n, 0)
        s = 0.5 + 0.5 * np.sin(v * 0.6 - flow * 4.0 + np.sin(u * 0.8) * 1.2)
        return w * (0.86 + 0.28 * s[:, None] ** 5)
    x0, x1 = 19.0, 29.0
    return Obj([Face([(x0, -400, 0.04), (x1, -400, 0.04), (x1, 400, 0.04), (x0, 400, 0.04)], np.array([0.36, 0.54, 0.62]),
                     mat=(fn, np.array([x0, -400, 0.04]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), ink=False)], closed=False, layer=0, sort=False)


def scene_water(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(230, 238, p), lerp(196, 180, p), lerp(24, 22, p), (lerp(-24, -6, p), 0, 14.0), 46)
    sun, light = S8.light_day()
    objs = SA.aqueduct(cam, flow=t) + [stream(t)]
    for (x, y, h, k) in AQ_TREES:
        if not S1.visible(cam, (x, y, h / 2), 200):
            continue
        if k == 0:
            objs += plane_tree(cam, x, y, h, seed=int(x * 7) % 97)
        else:
            objs.append(cypress(cam, x, y, h * 0.85))
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, objs, sun, 0.25, sand=(0.56, 0.60, 0.44))
    ts = cue('s_water', 'sekiz', 1.5)
    return tag_on(f, [(W / 2, H * 0.80, 'su nâzırı: 8 yıl', fade(t, ts - 0.1, 0.4), 44)])


# ---------- 5: 1609 inşaat, 1616 ibadete açılış ----------
def scene_build(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(318, 328, p), lerp(250, 232, p), lerp(118, 106, p), (0, 22, 10), 46)
    sun, light = S8.light_day()
    tc = cue('s_build', 'cami', 4.7)
    gr = fade(t, 0.2, 2.4)
    dm = fade(t, 2.5, max(0.8, tc - 2.3))
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, world(cam, grow=gr, domes=dm, mins=0.0, kul=False), sun, 0.25)
    return S8.birds_on(f, t, fade(t, tc, 0.6))


# ---------- 6: altı minare, on altı şerefe ----------
def scene_minarets(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(346, 340, p), lerp(250, 236, p), lerp(54, 60, p), (0, 26, 32), 46)
    sun, light = S8.light_day()
    mg = {k: ease((t - 0.25 - 0.34 * k) / 0.8) for k in range(6)}
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, world(cam, mgrow=mg, near=125.0), sun, 0.25)
    td, ti = cue('s_minarets', 'dordu', 4.0), cue('s_minarets', 'ikisi', 5.1)
    gl, n = [], 0
    for k, P in enumerate(SA.balcony_points('harim')):
        a = fade(t, td + 0.1 * k, 0.2)
        if a > 0:
            gl.append((P, 2.4, 0.85 * a)); n += 1 if t > td + 0.1 * k else 0
    for k, P in enumerate(SA.balcony_points('avlu')):
        a = fade(t, ti + 0.18 * k, 0.2)
        if a > 0:
            gl.append((P, 2.4, 0.85 * a)); n += 1 if t > ti + 0.18 * k else 0
    f = glow_on(f, cam, gl, col=(1.0, 0.86, 0.5))
    nm = sum(1 for k in range(6) if t > 0.25 + 0.34 * k + 0.4)
    items = []
    if t < td:
        items.append((W / 2, H * 0.80, f'{nm} minare', fade(t, 0.5, 0.3), 52))
    else:
        items.append((W / 2, H * 0.80, f'{max(n, 1)} şerefe', fade(t, td, 0.2), 52))
    return tag_on(f, items)


# ---------- 7: plan: ana kubbe, fil ayakları, yarım kubbeler, eksedralar (2B) ----------
PL_S = 12.8
PL_C = (W / 2, H * 0.43)


def _pp(x, y):
    """Plan (m) → ekran 2×; kıble yukarıda."""
    return ((PL_C[0] + x * PL_S) * Z, (PL_C[1] + y * PL_S) * Z)


def _arc(d, cx, cy, R, a0, a1, frac, col, w):
    if frac <= 0:
        return
    n = max(2, int(60 * abs(a1 - a0) / math.pi * frac))
    pts = [_pp(cx + R * math.cos(a0 + (a1 - a0) * frac * k / n), cy + R * math.sin(a0 + (a1 - a0) * frac * k / n)) for k in range(n + 1)]
    d.line(pts, fill=col, width=w, joint='curve')


def _parch_big(seed):
    key = f'parch{seed}'
    if key not in _CACHE:
        _CACHE[key] = to_im(S8._parch(seed)).resize((W * Z, H * Z), Image.BICUBIC)
    return _CACHE[key]


def scene_plan(t, dur):
    im = _parch_big(1609).copy()
    d = ImageDraw.Draw(im, 'RGBA')
    ink = tuple(int(c) for c in INK) if max(INK) > 1 else tuple(int(c * 255) for c in INK)
    ink = ink[:3]
    tf, ty = cue('s_plan', 'fil', 3.7), cue('s_plan', 'yarim', 5.7)
    wash = (96, 112, 140)
    # duvarlar (çizilerek)
    x0, x1, y0, y1 = SA.BODY
    per = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    fr = ease((t - 0.05) / 0.8)
    L = sum(math.hypot(per[k + 1][0] - per[k][0], per[k + 1][1] - per[k][1]) for k in range(4))
    acc = 0.0
    for k in range(4):
        a, b = per[k], per[k + 1]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        u = max(0.0, min(1.0, (fr * L - acc) / seg))
        if u > 0:
            d.line([_pp(*a), _pp(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)], fill=ink + (255,), width=7 * Z)
        acc += seg
    ga = fade(t, 0.5, 0.5)
    if ga > 0:
        for sx in (-1, 1):
            gx = sx * (x1 + SA.GAL)
            d.line([_pp(sx * x1, y0 + 2), _pp(gx, y0 + 2), _pp(gx, y1 - 2), _pp(sx * x1, y1 - 2)], fill=ink + (int(200 * ga),), width=3 * Z)
            for k in range(10):
                yy = y0 + 4.5 + k * 5.2
                cx_, cy_ = _pp(gx, yy)
                d.ellipse([cx_ - 4 * Z, cy_ - 4 * Z, cx_ + 4 * Z, cy_ + 4 * Z], fill=ink + (int(220 * ga),))
        # mihrap nişi ve kıble oku
        mx, my = _pp(0, y0)
        d.arc([mx - 22 * Z, my - 22 * Z, mx + 22 * Z, my + 22 * Z], 180, 360, fill=ink + (int(255 * ga),), width=5 * Z)
        ax_, ay_ = _pp(0, y0 - 6.0)
        d.line([(ax_, ay_ + 40 * Z), (ax_, ay_ - 30 * Z)], fill=(150, 46, 32, int(255 * ga)), width=5 * Z)
        d.polygon([(ax_, ay_ - 46 * Z), (ax_ - 14 * Z, ay_ - 22 * Z), (ax_ + 14 * Z, ay_ - 22 * Z)], fill=(150, 46, 32, int(255 * ga)))
        fnt = S1.ft('lora_b', 34 * Z)
        tw = fnt.getlength('kıble')
        d.text((ax_ + 26 * Z, ay_ - 30 * Z), 'kıble', font=fnt, fill=(150, 46, 32, int(255 * ga)))
    # ana kubbe
    fd = ease((t - 0.3) / 1.0)
    if fd > 0:
        R = SA.R_MAIN
        c0, c1 = _pp(-R, -R), _pp(R, R)
        d.ellipse([c0[0], c0[1], c1[0], c1[1]], fill=wash + (int(70 * fd),))
        _arc(d, 0, 0, R, -math.pi / 2, 1.5 * math.pi, fd, ink + (255,), 5 * Z)
        da = fade(t, 1.0, 0.4)
        if da > 0:
            (ax0, ay0), (ax1, ay1) = _pp(-R, 0), _pp(R, 0)
            d.line([(ax0, ay0), (ax1, ay1)], fill=(150, 46, 32, int(255 * da)), width=4 * Z)
            for (x, sgn) in ((ax0, 1), (ax1, -1)):
                d.polygon([(x, ay0), (x + sgn * 22 * Z, ay0 - 10 * Z), (x + sgn * 22 * Z, ay0 + 10 * Z)], fill=(150, 46, 32, int(255 * da)))
            fnt = S1.ft('lora_b', 44 * Z)
            txt = '22,40 m'
            tw = fnt.getlength(txt)
            d.text(((ax0 + ax1) / 2 - tw / 2, ay0 - 66 * Z), txt, font=fnt, fill=(150, 46, 32, int(255 * da)),
                   stroke_width=5 * Z, stroke_fill=(246, 236, 212, int(230 * da)))
    # fil ayakları
    for k, (px, py) in enumerate(((-SA.PIER, -SA.PIER), (SA.PIER, -SA.PIER), (SA.PIER, SA.PIER), (-SA.PIER, SA.PIER))):
        a = fade(t, tf - 0.1 + 0.12 * k, 0.3)
        if a <= 0:
            continue
        r = 2.5 * (0.6 + 0.4 * a)
        c0, c1 = _pp(px - r, py - r), _pp(px + r, py + r)
        d.ellipse([c0[0], c0[1], c1[0], c1[1]], fill=(92, 60, 40, int(255 * a)), outline=ink + (int(255 * a),), width=3 * Z)
        for j in range(12):
            ang = j * math.pi / 6
            p0 = _pp(px + r * 0.62 * math.cos(ang), py + r * 0.62 * math.sin(ang))
            p1 = _pp(px + r * 0.95 * math.cos(ang), py + r * 0.95 * math.sin(ang))
            d.line([p0, p1], fill=(214, 190, 150, int(200 * a)), width=2 * Z)
    # yarım kubbeler, eksedralar, köşe kubbeleri
    for k, (cx, cy, f) in enumerate(((0.0, -SA.R_MAIN, -math.pi / 2), (SA.R_MAIN, 0.0, 0.0), (0.0, SA.R_MAIN, math.pi / 2), (-SA.R_MAIN, 0.0, math.pi))):
        fh = ease((t - ty + 0.1 - 0.15 * k) / 0.7)
        if fh > 0:
            _arc(d, cx, cy, SA.R_MAIN, f - math.pi / 2, f + math.pi / 2, fh, ink + (255,), 4 * Z)
    fe = ease((t - ty - 0.7) / 0.6)
    if fe > 0:
        for (cx, cy, f) in SA.exedra_spots():
            _arc(d, cx, cy, 4.4, f - math.pi / 2, f + math.pi / 2, fe, ink + (220,), 3 * Z)
        for (cx, cy) in ((-19.6, -19.6), (19.6, -19.6), (-19.6, 19.6), (19.6, 19.6)):
            _arc(d, cx, cy, 5.0, 0, 2 * math.pi, fe, ink + (170,), 2 * Z)
    f = np.clip(S1.post().apply(im.convert('RGB'), wobble=False), 0, 1).astype(np.float32)
    items = []
    px, py = PL_C[0] + SA.PIER * PL_S, PL_C[1] + SA.PIER * PL_S
    items.append((px + 10, py + 74, 'fil ayağı · 5 m', fade(t, tf + 0.2, 0.3), 36))
    hx, hy = PL_C[0] - (SA.R_MAIN * 1.75) * PL_S, PL_C[1]
    items.append((hx + 60, hy - 120, 'yarım kubbe', fade(t, ty + 0.3, 0.3), 36))
    f = tag_on(f, items)
    return note_on(f, 'plan, temsilî', y=H * 0.80, size=30)


# ---------- 8: çiniler (2B; yazısız, temsilî desenler) ----------
COB = (36, 70, 150)
TURQ = (44, 148, 150)
RED = (178, 54, 40)
GRN = (58, 128, 84)
WHT = (244, 242, 234)
TS = 120   # karo (1×)


def _tile(kind, var):
    key = ('tile', kind, var)
    if key in _CACHE:
        return _CACHE[key]
    s = TS * Z
    im = Image.new('RGBA', (s, s), WHT + (255,))
    d = ImageDraw.Draw(im, 'RGBA')
    c1, c2, c3 = [(COB, TURQ, RED), (TURQ, COB, RED), (COB, RED, TURQ)][var % 3]

    def rosette(cx, cy, R, n=8):
        for k in range(n):
            a = k * 2 * math.pi / n
            pts = [(cx + (R * 0.15) * math.cos(a - 0.35), cy + (R * 0.15) * math.sin(a - 0.35))] + \
                  [(cx + R * (0.5 + 0.5 * math.cos(v)) * math.cos(a + 0.38 * math.sin(v)), cy + R * (0.5 + 0.5 * math.cos(v)) * math.sin(a + 0.38 * math.sin(v)))
                   for v in np.linspace(-math.pi, math.pi, 14)] + [(cx + (R * 0.15) * math.cos(a + 0.35), cy + (R * 0.15) * math.sin(a + 0.35))]
            d.polygon(pts, fill=c1 + (255,), outline=(30, 40, 70, 255))
        d.ellipse([cx - R * 0.26, cy - R * 0.26, cx + R * 0.26, cy + R * 0.26], fill=c2 + (255,), outline=(30, 40, 70, 255), width=2)
        d.ellipse([cx - R * 0.10, cy - R * 0.10, cx + R * 0.10, cy + R * 0.10], fill=c3 + (255,))
    if kind == 'rosette':
        rosette(s / 2, s / 2, s * 0.36)
        for (cx, cy) in ((0, 0), (s, 0), (0, s), (s, s)):
            rosette(cx, cy, s * 0.30)
        for (cx, cy) in ((s / 2, 0), (0, s / 2), (s, s / 2), (s / 2, s)):
            d.ellipse([cx - s * 0.05, cy - s * 0.05, cx + s * 0.05, cy + s * 0.05], fill=c2 + (255,))
    elif kind == 'tulip':
        d.line([(s / 2, s * 0.95), (s / 2, s * 0.40)], fill=GRN + (255,), width=4 * Z)
        for sg in (-1, 1):
            leaf = [(s / 2, s * 0.85)] + [(s / 2 + sg * s * 0.30 * math.sin(u) * (1 - u / math.pi * 0.3), s * 0.85 - s * 0.40 * u / math.pi) for u in np.linspace(0, math.pi, 12)]
            d.polygon(leaf, fill=c2 + (255,), outline=(30, 40, 70, 255))
        cup = [(s / 2 - s * 0.14, s * 0.42), (s / 2 - s * 0.18, s * 0.22), (s / 2 - s * 0.07, s * 0.30), (s / 2, s * 0.14),
               (s / 2 + s * 0.07, s * 0.30), (s / 2 + s * 0.18, s * 0.22), (s / 2 + s * 0.14, s * 0.42), (s / 2, s * 0.47)]
        d.polygon(cup, fill=c3 + (255,), outline=(30, 40, 70, 255))
        for sg in (-1, 1):
            bx, by = s / 2 + sg * s * 0.30, s * 0.30
            d.ellipse([bx - s * 0.06, by - s * 0.09, bx + s * 0.06, by + s * 0.09], fill=c1 + (255,), outline=(30, 40, 70, 255))
            d.line([(bx, by + s * 0.09), (s / 2 + sg * s * 0.05, s * 0.62)], fill=GRN + (255,), width=3 * Z)
    elif kind == 'carnation':
        d.line([(s / 2, s * 0.95), (s / 2, s * 0.45)], fill=GRN + (255,), width=4 * Z)
        fan = [(s / 2, s * 0.46)]
        for k, u in enumerate(np.linspace(math.pi * 1.1, math.pi * 1.9, 17)):
            rr = s * (0.30 if k % 2 == 0 else 0.25)
            fan.append((s / 2 + rr * math.cos(u), s * 0.46 + rr * math.sin(u)))
        d.polygon(fan, fill=c3 + (255,), outline=(30, 40, 70, 255))
        d.polygon([(s / 2 - s * 0.08, s * 0.46), (s / 2 + s * 0.08, s * 0.46), (s / 2, s * 0.58)], fill=c1 + (255,), outline=(30, 40, 70, 255))
        for sg in (-1, 1):
            d.ellipse([s / 2 + sg * s * 0.18 - s * 0.10, s * 0.70 - s * 0.04, s / 2 + sg * s * 0.18 + s * 0.10, s * 0.70 + s * 0.04], fill=c2 + (255,),
                      outline=(30, 40, 70, 255))
    elif kind == 'palmette':
        pts = []
        for u in np.linspace(0, 2 * math.pi, 49):
            rr = s * (0.30 + 0.07 * math.cos(5 * u))
            pts.append((s / 2 + rr * math.sin(u), s / 2 - rr * math.cos(u) * 1.12))
        d.polygon(pts, fill=c1 + (255,), outline=(30, 40, 70, 255))
        inner = [(s / 2 + (x - s / 2) * 0.55, s / 2 + (y - s / 2) * 0.55) for (x, y) in pts]
        d.polygon(inner, fill=c2 + (255,))
        d.ellipse([s / 2 - s * 0.06, s / 2 - s * 0.06, s / 2 + s * 0.06, s / 2 + s * 0.06], fill=c3 + (255,))
        for (cx, cy) in ((0, 0), (s, 0), (0, s), (s, s)):
            d.ellipse([cx - s * 0.12, cy - s * 0.12, cx + s * 0.12, cy + s * 0.12], fill=c2 + (255,))
    else:   # border: firuze zemin, çintemani benzeri üç benek ve dalga
        d.rectangle([0, 0, s, s], fill=c1 + (255,))
        for (cx, cy) in ((s * 0.35, s * 0.30), (s * 0.65, s * 0.30), (s * 0.5, s * 0.52)):
            d.ellipse([cx - s * 0.08, cy - s * 0.08, cx + s * 0.08, cy + s * 0.08], fill=WHT + (255,))
            d.ellipse([cx - s * 0.04, cy - s * 0.04, cx + s * 0.04, cy + s * 0.04], fill=c3 + (255,))
        wav = [(x, s * 0.78 + s * 0.05 * math.sin(x / s * 4 * math.pi)) for x in np.linspace(0, s, 30)]
        d.line(wav, fill=WHT + (255,), width=4 * Z)
    d.rectangle([0, 0, s - 1, s - 1], outline=(196, 200, 206, 255), width=2 * Z)
    _CACHE[key] = im
    return im


def _layout():
    if 'layout' in _CACHE:
        return _CACHE['layout']
    cols, rows = 9, 16
    out = []
    for j in range(rows):
        for i in range(cols):
            if j in (0, 1, 14, 15):
                kind, var = 'palmette', (i + j) % 3
            elif j in (2, 13):
                kind, var = 'border', 0
            elif 2 <= i <= 6:
                kind, var = 'rosette', 0 if (j // 4) % 2 == 0 else 1
            else:
                kind, var = ('tulip' if (i + j) % 2 == 0 else 'carnation'), (j // 3) % 3
            out.append((i, j, kind, var))
    _CACHE['layout'] = out
    return out


def scene_tiles(t, dur):
    p = ease(t / max(dur, 1e-6))
    big = Image.new('RGBA', (W * Z, H * Z), (214, 210, 200, 255))
    lay = _layout()
    cx, cy = 4.0, 7.5
    dmax = math.hypot(4.5, 8.5)
    for (i, j, kind, var) in lay:
        tk = 0.1 + 2.0 * math.hypot(i - cx, j - cy) / dmax
        a = ease((t - tk) / 0.3)
        if a <= 0:
            continue
        tile = _tile(kind, var)
        x, y = i * TS * Z, j * TS * Z
        if a < 1:
            tl = tile.copy()
            tl.putalpha(tl.split()[3].point(lambda v: int(v * a)))
            big.alpha_composite(tl, (int(x), int(y)))
        else:
            big.alpha_composite(tile, (int(x), int(y)))
    big = _zoom(big, lerp(1.0, 1.07, p), cy=0.45)
    f = np.asarray(big.convert('RGB'), np.float32) / 255.0
    yy, xx = np.mgrid[0:H * Z, 0:W * Z].astype(np.float32)
    lightg = 0.80 + 0.30 * np.exp(-(((xx - W * Z * 0.15) / (W * Z * 0.9)) ** 2 + ((yy - H * Z * 0.15) / (H * Z * 0.7)) ** 2))
    f = f * lightg[..., None]
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
    out = np.clip(S1.post().apply(im, wobble=False), 0, 1).astype(np.float32)
    te = cue('s_tiles', 'elliden', 4.0)
    out = tag_on(out, [(W / 2, H * 0.80, '50+ desen', fade(t, te - 0.1, 0.4), 48)])
    return note_on(out, 'çini desenleri, temsilî', y=H * 0.865, size=30)


# ---------- 9: Kâbe (yalnız dıştan; Osmanlı revakları) ----------
def scene_kabe(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S1.orbit(lerp(16, 26, p), lerp(72, 62, p), lerp(20, 17, p), (0, 0, 6.0), 44)
    bd = S1.golden_bd()
    sun = nrm((-0.8, -0.1, 0.28))
    light = Light(sun=sun, sun_col=(1.25, 0.92, 0.62), sky=(0.42, 0.42, 0.52), gnd=(0.5, 0.42, 0.36))
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = (np.array([0.98, 0.86, 0.70]), (80.0, 420.0))
    pt.draw(pt.order([S1.court_ground()]), light)
    kf = M.kaaba_kiswa()
    S1.cast_shadow(pt, kf[:4], sun, strength=0.3)
    objs = S1.ottoman_env(cam)
    objs.append(Obj(kf, closed=True, layer=2, name='kaaba'))
    objs.append(Obj(M.hijr_wall(), closed=False, layer=2, anchor=(-2, 9, 0)))
    objs.append(S1.maqam_model(cam))
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


# ---------- 10: külliye: tepeden bakış, baş çevrilir ----------
KUL_CAM = (170.0, -175.0, 300.0)


def scene_kulliye(t, dur):
    th = cue('s_kulliye', 'hamam', 1.8)
    q = ease((t - (th - 0.7)) / 1.2)
    a_ = np.array([SA.MEDRESE[0] - 30.0, (SA.MEDRESE[1] + SA.MEDRESE[3]) / 2 - 10.0, 0.0])
    b_ = np.array([-150.0, -30.0, 0.0])
    tgt = a_ * (1 - q) + b_ * q
    cam = Cam(KUL_CAM, tuple(tgt), 48, W, H)
    sun, light = S8.light_day()
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, world(cam), sun, 0.2)
    c = TIM.get('cues', {}).get('s_kulliye', {})
    x0, y0, x1, y1 = SA.MEDRESE
    spots = [('medrese', ((x0 + x1) / 2, (y0 + y1) / 2, 8.0), c.get('medrese', 0.9)), ('hamam', (SA.HAMAM[0], SA.HAMAM[1], 10.0), c.get('hamam', 1.8)),
             ('darüşşifâ', (SA.DARUSSIFA[0], SA.DARUSSIFA[1], 8.0), c.get('sifa', 2.5)), ('imaret', (SA.IMARET[0], SA.IMARET[1], 8.0), c.get('imaret', 3.3))]
    items = []
    for (txt, P, t0) in spots:
        xy, z = cam.proj(np.array([P], float))
        if z[0] > 1 and 40 < xy[0][0] < W - 40 and 80 < xy[0][1] < H - 80:
            items.append((xy[0][0], xy[0][1] - 54, txt, fade(t, t0 - 0.1, 0.35), 36))
    return tag_on(f, items)


# ---------- 11: türbe ----------
def scene_turbe(t, dur):
    p = ease(t / max(dur, 1e-6))
    tx, ty = SA.TURBE
    cam = S3.cam_at(lerp(250, 258, p), lerp(62, 54, p), lerp(17, 15, p), (tx + 4.0, ty, 7.0), 46)
    sun, light = S8.light_gold()
    f = render(cam, S8.ist_bd('gold').view(cam, SS), light, FOG_G, world(cam), sun, 0.25)
    xy, z = cam.proj(np.array([(tx, ty, 14.0)], float))
    ta = cue('s_turbe', 'ahmed', 1.8)
    return tag_on(f, [(xy[0][0], xy[0][1], 'türbe', fade(t, 0.4, 0.4) * (1 - fade(t, ta + 0.6, 0.3)), 36)])


# ---------- 12: gece; soru ----------
def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(318, 312, p), lerp(250, 236, p), lerp(38, 44, p), (0, 24, 30), 44)
    sun, light = S8.light_night(((0.0, 0.0, 30.0), (0.5, 0.4, 0.24), 80.0))
    f = render(cam, S7.sky_img(S8.ist_bd('night'), cam, stars=0.8, t=t), light, FOG_N, world(cam, lit=1.0))
    gl = [(P, 2.2, 0.6) for P in SA.balcony_points()]
    return glow_on(f, cam, gl, col=(1.0, 0.86, 0.5))


SCENES = {'s_hook': scene_hook, 's_name': scene_name, 's_sinan': scene_sinan, 's_water': scene_water, 's_build': scene_build,
          's_minarets': scene_minarets, 's_plan': scene_plan, 's_tiles': scene_tiles, 's_kabe': scene_kabe, 's_kulliye': scene_kulliye,
          's_turbe': scene_turbe, 's_question': scene_question}
