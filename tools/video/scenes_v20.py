# 20 İsfahan Mescid-i Şâh (Mescid-i İmâm) Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Kişi çizilmez (Şah Abbas, mimarlar, cemaat yok): adlar etiketle anlatılır. Kitâbe soyut şerit: yazı ve yazı taklidi yok.
# Bilgi: TDV İslâm Ansiklopedisi "Mescid-i Şâh", "İsfahan", "Şeyh Lutfullah Camii", "Safevîler", "Abbas I".
# Kıble yönü İsfahan'dan Mekke'ye büyük daire açısı (≈ 226°), uygulamadaki hesapla aynı.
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
import scenes_v17 as S17  # noqa: E402
import scenes_v19 as S19  # noqa: E402
from sb.geo import Cam, Light  # noqa: E402
from sb import isfahan as I  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
HERE = os.path.dirname(os.path.abspath(__file__))
V20 = os.path.join(S1.WORK, 'v20')
try:
    TIM = json.load(open(os.path.join(V20, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
line_glow = S12.line_glow
scr, sun_vec = S15.scr, S15.sun_vec
INK8, RED8 = S12.INK8, S12.RED8
reg_bd, render, _part = S19.reg_bd, S19.render, S19._part

FOG_DAY = (np.array([0.90, 0.90, 0.88]), (420.0, 1900.0))
FOG_GOLD = (np.array([0.97, 0.87, 0.74]), (360.0, 1700.0))
FOG_DUSK = (np.array([0.78, 0.62, 0.56]), (300.0, 1500.0))
AMBER = (255, 170, 60)
ARC_C = (232, 84, 52)
TEAL = (70, 214, 190)


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _cl(x):
    return max(0.0, min(1.0, x))


def light_day(b=150, e=48):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.10, 1.02, 0.90), sky=(0.44, 0.49, 0.60), gnd=(0.44, 0.40, 0.33))


def light_gold(b=250, e=22):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.22, 0.97, 0.72), sky=(0.42, 0.45, 0.56), gnd=(0.46, 0.38, 0.30))


def light_dusk(b=260, e=5):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(0.92, 0.60, 0.44), sky=(0.40, 0.38, 0.52), gnd=(0.32, 0.26, 0.24))


def world(cam, extra=(), **kw):
    return I.scene(cam, extra=extra, **kw)


def mp(s, d, z=0.0):
    return I.MLF.p(s, d, z)


# ---------- ekran çizimleri ----------
def arrow3d(f, cam, pts3, frac, col, a=1.0, width=11, head=34, label=None, lsize=46):
    """Dünya noktalarından geçen ok (koyu kenarlı), uçta ok başı ve isteğe bağlı etiket."""
    if frac <= 0.01 or a <= 0.01:
        return f
    P = np.asarray(_part(pts3, frac), float)
    xy, z = cam.proj(P)
    keep = z > 0.5
    xy = xy[keep]
    if len(xy) < 2:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = [tuple(q) for q in xy]
    (px, py), (qx, qy) = pts[-2], pts[-1]
    L = math.hypot(qx - px, qy - py) or 1
    ux, uy = (qx - px) / L, (qy - py) / L
    body = pts[:-1] + [(qx - ux * head * 0.7, qy - uy * head * 0.7)]
    for (wd, c) in ((width + 8, (50, 30, 18, int(140 * a))), (width, col + (int(255 * a),))):
        d.line(body, fill=c, width=wd, joint='curve')
        s_ = head + (wd - width) * 0.6
        d.polygon([(qx + ux * (wd - width) * 0.4, qy + uy * (wd - width) * 0.4), (qx - ux * s_ + uy * s_ * 0.55, qy - uy * s_ - ux * s_ * 0.55),
                   (qx - ux * s_ - uy * s_ * 0.55, qy - uy * s_ + ux * s_ * 0.55)], fill=c)
    im.alpha_composite(lay)
    f = to_f(im)
    if label:
        f = tag_on(f, [(qx + ux * 70, qy + uy * 70, label, a, lsize)])
    return f


def arc3d(f, cam, c, r, b0, b1, frac, col, a=1.0, z=0.5, width=9, fill=True):
    """Yerde iki pusula açısı arasındaki yay ve soluk dilim (açı farkını gösterir)."""
    if frac <= 0.01 or a <= 0.01:
        return f
    bs = np.linspace(b0, b0 + (b1 - b0) * frac, 40)
    pts = [(c[0] + r * math.sin(math.radians(b)), c[1] + r * math.cos(math.radians(b)), z) for b in bs]
    xy, zz = cam.proj(np.array(pts))
    xy = [tuple(q) for q, w in zip(xy, zz) if w > 0.5]
    (cx, cy), cz = cam.proj(np.array([(c[0], c[1], z)]))[0][0], cam.proj(np.array([(c[0], c[1], z)]))[1][0]
    if len(xy) < 2:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if fill and cz > 0.5:
        d.polygon([(cx, cy)] + xy, fill=col + (int(105 * a),))
    d.line(xy, fill=(50, 30, 18, int(150 * a)), width=width + 6, joint='curve')
    d.line(xy, fill=col + (int(255 * a),), width=width, joint='curve')
    im.alpha_composite(lay)
    return to_f(im)


def bearing_pt(c, b, r, z=0.5):
    return (c[0] + r * math.sin(math.radians(b)), c[1] + r * math.cos(math.radians(b)), z)


VEST_C = (0.0, -272.0)
QC = I.MLF.xy(0.0, 33.0)
# Meydan ekseni (x = 0) ile caminin kıble ekseninin kesiştiği yer (giriş holünün hemen arkası)
_t = -I.O_M[0] / I.ED[0]
XC = (0.0, I.O_M[1] + _t * I.ED[1])


def axis_overlay(f, cam, ga, gb, gc, a=1.0, zl=0.5, labels=True, r_arc=64.0):
    """Meydan ekseni (kuzeyden taçkapıya, kesik çizgiyle güneye sürer) ve kıble ekseni (Mekke yönü); aralarında açı yayı."""
    f = arrow3d(f, cam, [(0.0, -150.0, zl), (XC[0], XC[1], zl)], ga, AMBER, a)
    if gc > 0.01:
        f = S6.path_on(f, cam, _densify([(XC[0], XC[1], zl), (0.0, XC[1] - r_arc - 40.0, zl)], 1.5), gc, col=AMBER, width=9, dash=20,
                       head=False, a=0.95 * a)
    f = arrow3d(f, cam, [(XC[0], XC[1], zl), bearing_pt(XC, I.QIBLA, 170.0, zl)], gb, TEAL, a)
    if gc > 0.01:
        f = arc3d(f, cam, XC, r_arc, 180.0, I.QIBLA, gc, ARC_C, a, zl)
    if labels:
        tags = []
        x, y, z = scr(cam, (0.0, -205.0, zl))
        if z > 1:
            tags.append((x + 120, y, 'meydan', a * _cl(ga * 3), 46))
        x, y, z = scr(cam, bearing_pt(XC, I.QIBLA, 170.0, zl))
        if z > 1:
            tags.append((x, y - 70, 'Mekke yönü', a * _cl((gb - 0.6) * 3), 46))
        f = tag_on(f, tags)
    return f


# ---------- 1: kanca: kapı meydana, mihrap Mekke'ye ----------
def s_hook(t, dur):
    tk = cue('s_hook', 'kapisi', 0.35)
    tm = cue('s_hook', 'mihrabi', 1.75)
    ti = cue('s_hook', 'ikisi', 3.1)
    q = ease(_cl((t - 0.2) / max(ti + 0.6, 1.0)))
    cam = S3.cam_at(lerp(2.0, 0.0, q), lerp(88.0, 200.0, q), lerp(12.0, 235.0, q),
                    (lerp(-2.0, -40.0, q), lerp(-255.0, -322.0, q), lerp(17.0, 0.0, q)), 54)
    sun, light = light_day(140, 46)
    objs = world(cam, far=820.0)
    f = render(cam, reg_bd('day', 0.0), light, FOG_DAY, objs, sun, 0.24)
    f = glow_on(f, cam, [((0.0, -249.0, 16.0), 14.0, 0.5 * fade(t, tk, 0.4) * (1 - fade(t, tm, 0.6)))])
    return axis_overlay(f, cam, _cl((t - tk) / 1.0), _cl((t - tm) / 1.0), _cl((t - ti) / 0.8))


# ---------- 2: harita: Kazvin'den İsfahan'a ----------
MK = 90.0
LON0, LAT1, LON1, LAT0 = 30.0, 44.0, 64.0, 14.0
COSL = math.cos(math.radians(30))
MW, MH = int((LON1 - LON0) * COSL * MK), int((LAT1 - LAT0) * MK)
CITY = {'Kazvin': (50.00, 36.27), 'İsfahan': (51.67, 32.65), 'Mekke': (39.83, 21.42), 'Tebriz': (46.29, 38.08)}
_MAP = {}


def mxy(lon, lat):
    return ((lon - LON0) * COSL * MK, (LAT1 - lat) * MK)


def _map_canvas():
    data = json.load(open(os.path.join(HERE, 'data', 'coast_v20.json')))
    w, h = MW, MH
    land = Image.new('L', (w, h), 0)
    dl = ImageDraw.Draw(land)
    rings = []
    for r in sorted(data['rings'], key=lambda q: -abs(S19._ring_area(q))):
        a = S19._ring_area(r)
        pts = [mxy(lo, la) for lo, la in r]
        dl.polygon(pts, fill=255 if a <= 0 else 0)
        rings.append(pts)
    lm = np.asarray(land.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
    c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 64)
    c *= (0.95 + 0.08 * st)[..., None]
    sea = 1 - lm
    PT.wash(c, sea, (0.58, 0.70, 0.74), density=0.55, edge=0.5, var=0.12, seed=8, edge_r=9)
    far = PT.fblur(lm, 14)
    for th, a in ((0.22, 0.30), (0.09, 0.2), (0.035, 0.14)):
        band = np.clip(1 - np.abs(far - th) / 0.012, 0, 1) * sea
        PT.wash(c, band, (0.30, 0.45, 0.52), density=a, edge=0.0, var=0.2, seed=int(th * 100) + 1)
    PT.wash(c, lm, (0.86, 0.75, 0.55), density=0.5, edge=0.45, var=0.25, seed=10, edge_r=7)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    for pts in rings:
        if len(pts) > 2:
            d.line(pts + [pts[0]], fill=INK8 + (200,), width=3, joint='curve')
    r = np.random.default_rng(20)
    # dağ işaretleri: Zagros, Elburz, Kafkaslar, Toroslar (temsilî)
    for (lo0, la0, lo1, la1, n) in ((45.5, 35.5, 54.5, 28.5, 12), (48.5, 36.8, 56.0, 36.6, 8), (40.5, 43.0, 47.5, 41.6, 7),
                                    (32.0, 37.2, 40.0, 38.4, 7)):
        for k in range(n):
            tt = k / max(1, n - 1)
            x, y = mxy(lo0 + (lo1 - lo0) * tt + r.normal(0, 0.3), la0 + (la1 - la0) * tt + r.normal(0, 0.3))
            sz = r.uniform(16, 24)
            d.line([(x - sz, y + sz * 0.6), (x, y - sz * 0.5), (x + sz, y + sz * 0.6)], fill=INK8 + (150,), width=3, joint='curve')
            d.line([(x + 2, y - sz * 0.45), (x + sz * 0.55, y + sz * 0.45)], fill=INK8 + (70,), width=2)
    for txt, (lo, la), sz in (('Hazar Denizi', (50.8, 41.0), 54), ('Basra Körfezi', (51.0, 27.2), 48), ('Kızıldeniz', (37.6, 20.6), 44)):
        f = S1.ft('lora_i', sz)
        x, y = mxy(lo, la)
        tw = f.getlength(txt)
        d.text((x - tw / 2, y - sz / 2), txt, font=f, fill=(40, 80, 100, 190))
    return im


def map_canvas():
    if 'map' not in _MAP:
        _MAP['map'] = S1.cached_img('map_v20a', _map_canvas)
    return _MAP['map']


def map_frame(center, deg, draws):
    im = map_canvas()
    scale = W / (deg * COSL * MK)
    cx, cy = mxy(*center)
    sx, sy = W / 2, H * 0.47
    x0, y0 = cx - sx / scale, cy - sy / scale
    big = im.transform((W * SS, H * SS), Image.AFFINE, (1 / (scale * SS), 0, x0, 0, 1 / (scale * SS), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190)).convert('RGBA')
    d = ImageDraw.Draw(big, 'RGBA')

    def S(lon, lat):
        p = mxy(lon, lat)
        return ((p[0] - cx) * scale * SS + sx * SS, (p[1] - cy) * scale * SS + sy * SS)
    draws(d, S)
    return S1.post().apply(big.convert('RGB'), wobble=False)


def s_map(t, dur):
    p = ease(t / max(dur, 1e-6))
    deg = lerp(17.0, 9.0, ease(t / max(dur * 0.9, 1e-6)))
    center = (lerp(47.0, 51.0, p), lerp(30.5, 34.2, p))
    ti = cue('s_map', 'isfahan', 0.35)
    tk = cue('s_map', 'basehri', 2.6)
    tt = cue('s_map', 'tasidi', 4.3)

    def draws(d, S):
        b = fade(t, ti - 0.2, 0.35)
        S19._dot(d, S(*CITY['İsfahan']), b, big=True)
        x, y = S(*CITY['İsfahan'])
        S12._label(d, (x + 10 * Z, y + 64 * Z), 'İsfahan', b, 58, col=INK8)
        bk = fade(t, tk - 0.2, 0.35)
        S19._dot(d, S(*CITY['Kazvin']), bk)
        x2, y2 = S(*CITY['Kazvin'])
        S12._label(d, (x2, y2 - 52 * Z), 'Kazvin', bk, 50, col=INK8)
        g = _cl((t - tk - 0.1) / max(tt - tk + 0.4, 0.6))
        S17._arrow(d, (x2, y2 + 16 * Z), (x + 4 * Z, y - 22 * Z), g, 1.0, col=RED8, w=6, bend=-0.25)
    return map_frame(center, deg, draws)


# ---------- 3: meydan: 512 × 159 m ----------
def _dim3(f, cam, p0, p1, text, a, side=(1, 0)):
    if a <= 0.01:
        return f
    (x0, y0, z0), (x1, y1, z1) = scr(cam, p0), scr(cam, p1)
    if z0 < 1 or z1 < 1:
        return f
    im = to_im(f)
    big = im.resize((W * SS, H * SS), Image.BICUBIC) if SS > 1 else im
    del big
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    al = int(255 * a)
    d.line([(x0, y0), (x1, y1)], fill=(50, 30, 18, int(150 * a)), width=10)
    d.line([(x0, y0), (x1, y1)], fill=(255, 236, 196, al), width=5)
    for (px, py, qx, qy) in ((x0, y0, x1, y1), (x1, y1, x0, y0)):
        L = math.hypot(qx - px, qy - py) or 1
        ux, uy = (qx - px) / L, (qy - py) / L
        d.polygon([(px, py), (px + ux * 24 - uy * 11, py + uy * 24 + ux * 11), (px + ux * 24 + uy * 11, py + uy * 24 - ux * 11)],
                  fill=(255, 236, 196, al))
    im.alpha_composite(lay)
    f = to_f(im)
    mx, my = (x0 + x1) / 2 + side[0] * 80, (y0 + y1) / 2 + side[1] * 60
    return tag_on(f, [(mx, my, text, a, 50)])


def s_meydan(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(26.0, 34.0, p), lerp(560.0, 520.0, p), lerp(230.0, 215.0, p), (0.0, -40.0, 0.0), 50)
    sun, light = light_day(150, 46)
    objs = world(cam, far=900.0)
    f = render(cam, reg_bd('day', 0.0), light, FOG_DAY, objs, sun, 0.24)
    tm = cue('s_meydan', 'metrelik', 0.6)
    g = fade(t, tm - 0.3, 0.5)
    n = int(round(512 * _cl((t - tm + 0.3) / 1.1)))
    f = S12.line_glow(f, cam, [(I.MEY[0], I.MEY[2], 0.3), (I.MEY[1], I.MEY[2], 0.3), (I.MEY[1], I.MEY[3], 0.3), (I.MEY[0], I.MEY[3], 0.3),
                               (I.MEY[0], I.MEY[2], 0.3)], 0.75 * g, width=12)
    f = _dim3(f, cam, (I.MEY[0] - 22.0, I.MEY[3], 0.5), (I.MEY[0] - 22.0, I.MEY[2], 0.5), f'{n} m', g, side=(-1, 0))
    g2 = fade(t, tm + 1.0, 0.5)
    n2 = int(round(159 * _cl((t - tm - 1.0) / 0.8)))
    f = _dim3(f, cam, (I.MEY[0], I.MEY[3] + 24.0, 0.5), (I.MEY[1], I.MEY[3] + 24.0, 0.5), f'{n2} m', g2, side=(0, -1))
    return f


# ---------- 4: 1612: meydanın güneyinde temel ----------
def s_found(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(12.0, 20.0, p), lerp(190.0, 175.0, p), lerp(230.0, 215.0, p), (-36.0, -322.0, 0.0), 52)
    sun, light = light_day(140, 44)
    tl = cue('s_found', 'yapimina', 0.9)
    gl = _cl((t - 0.2) / max(tl + 0.6, 0.8))
    gr = 0.45 * ease((t - tl - 0.4) / max(dur - tl - 0.4, 0.5))
    objs = world(cam, grow=gr, far=760.0)
    f = render(cam, reg_bd('day', 0.0), light, FOG_DAY, objs, sun, 0.22)
    for k, ln in enumerate(I.plan_lines()):
        gk = _cl(gl * 1.6 - 0.12 * k)
        if gk > 0:
            f = line_glow(f, cam, _part(ln, gk), 0.85 * (1 - 0.6 * _cl(gr / 0.3)), width=10)
    return f


# ---------- 5: bugün Mescid-i İmâm ----------
def s_name(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(6.0, 3.0, p), lerp(-132.0, -150.0, p), lerp(9.0, 10.0, p)), (-19.0, -262.0, lerp(21.0, 22.0, p)), 54, W, H)
    sun, light = light_gold(315, 32)
    objs = world(cam, far=700.0)
    return render(cam, reg_bd('gold', math.radians(180)), light, FOG_GOLD, objs, sun, 0.28)


# ---------- 6: meydan kuzey-güney, kıble güneybatı ----------
def compass(f, x, y, a=1.0, r=70):
    if a <= 0.01:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    al = int(255 * a)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 240, 220, int(200 * a)), outline=INK8 + (al,), width=4)
    d.polygon([(x, y - r * 0.85), (x - r * 0.22, y), (x + r * 0.22, y)], fill=RED8 + (al,))
    d.polygon([(x, y + r * 0.85), (x - r * 0.22, y), (x + r * 0.22, y)], fill=INK8 + (int(200 * a),))
    fnt = S1.ft('lora_b', 40)
    tw = fnt.getlength('K')
    d.text((x - tw / 2, y - r - 52), 'K', font=fnt, fill=INK8 + (al,), stroke_width=4, stroke_fill=(246, 236, 212, al))
    im.alpha_composite(lay)
    return to_f(im)


def s_axes(t, dur):
    p = ease(t / max(dur, 1e-6))
    tgt = (-30.0, lerp(-236.0, -262.0, p), 0.0)
    cam = Cam((tgt[0], tgt[1] - lerp(125.0, 115.0, p), lerp(440.0, 410.0, p)), tgt, 56, W, H)
    sun, light = light_day(150, 50)
    objs = world(cam, far=900.0)
    f = render(cam, reg_bd('day', 0.0), light, FOG_DAY, objs, sun, 0.24)
    tn = cue('s_axes', 'kuzey', 0.5)
    tq = cue('s_axes', 'kible', 2.1)
    f = arrow3d(f, cam, [(0.0, -60.0, 0.5), (XC[0], XC[1], 0.5)], _cl((t - tn) / 0.8), AMBER, 1.0, label='kuzey–güney')
    gq = _cl((t - tq) / 0.8)
    f = S6.path_on(f, cam, _densify([(XC[0], XC[1], 0.5), (0.0, XC[1] - 110.0, 0.5)], 1.5), gq, col=AMBER, width=9, dash=20, head=False,
                   a=0.95)
    f = arrow3d(f, cam, [(XC[0], XC[1], 0.5), bearing_pt(XC, I.QIBLA, 190.0)], gq, TEAL, 1.0, label='kıble')
    f = arc3d(f, cam, XC, 64.0, 180.0, I.QIBLA, _cl((t - tq - 0.6) / 0.7), ARC_C)
    return compass(f, W - 120, 200, fade(t, 0.1, 0.4))


# ---------- 7: iki eksen: taçkapı meydana, geçitten sonra kıbleye ----------
PATH = [(0.0, -200.0, 1.0), (0.0, -250.0, 1.0), (0.0, -268.0, 1.0), VEST_C + (1.0,), I.MLF.p(0.0, -36.0, 1.0), I.MLF.p(0.0, -8.0, 1.0),
        I.MLF.p(0.0, 33.0, 1.0), I.MLF.p(0.0, 62.0, 1.0)]


def s_turn(t, dur):
    tt = cue('s_turn', 'tackapi', 1.9)
    tg = cue('s_turn', 'gecitten', 3.9)
    td = cue('s_turn', 'doner', 6.0)
    q = ease(_cl((t - tg + 0.3) / max(td + 1.0 - tg + 0.3, 1.0)))
    b = lerp(0.0, I.QIBLA - 180.0, q)
    tgt = (lerp(-8.0, -44.0, q), lerp(-282.0, -326.0, q), 0.0)
    cam = S3.cam_at(b, lerp(115.0, 125.0, q), lerp(250.0, 240.0, q), tgt, 54)
    sun, light = light_day(140, 46)
    objs = world(cam, far=700.0)
    f = render(cam, reg_bd('day', math.radians(b)), light, FOG_DAY, objs, sun, 0.24)
    f = glow_on(f, cam, [((0.0, -272.0, 16.0), 10.0, 0.6 * fade(t, tg - 0.2, 0.4) * (1 - fade(t, td, 0.8))),
                         ((0.0, -250.0, 14.0), 12.0, 0.5 * fade(t, tt - 0.2, 0.4) * (1 - fade(t, tg, 0.6)))])
    g = _cl((t - tt + 0.2) / max(td + 1.2 - tt, 1.0))
    f = S6.path_on(f, cam, _densify(PATH, 2.0), g, col=(200, 70, 34), width=11, dash=26)
    tags = []
    x, y, z = scr(cam, (0.0, -249.0, 28.0))
    if z > 1:
        tags.append((x, y - 60, 'taçkapı', fade(t, tt - 0.1, 0.35) * (1 - fade(t, tg - 0.2, 0.4)), 46))
    x, y, z = scr(cam, (0.0, -272.0, 22.0))
    if z > 1:
        tags.append((x - 40, y - 70, 'küçük kubbeli geçit', fade(t, tg - 0.1, 0.35) * (1 - fade(t, td, 0.6)), 44))
    x, y, z = scr(cam, I.MLF.p(0.0, 66.0, 34.0))
    if z > 1:
        tags.append((x, y - 60, 'kıble', fade(t, td + 0.4, 0.4), 46))
    return tag_on(f, tags)


def _densify(pts, step):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = max(1, int(np.linalg.norm(b - a) / step))
        for k in range(n):
            out.append(tuple(a + (b - a) * k / n))
    out.append(tuple(pts[-1]))
    return out


# ---------- 8: avlu: havuz, iki katlı revaklar ----------
def s_court(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam(mp(lerp(4.0, 2.5, p), lerp(6.0, 12.0, p), 1.75), mp(0.0, 66.0, lerp(15.0, 16.0, p)), 60, W, H)
    sun, light = light_day(95, 34)
    objs = world(cam, far=600.0, town_on=False)
    f = render(cam, reg_bd('day', math.radians(I.QIBLA)), light, FOG_DAY, objs, sun, 0.3)
    th = cue('s_court', 'havuz', 0.9)
    tr = cue('s_court', 'revaklar', 2.6)
    tags = []
    x, y, z = scr(cam, mp(0.0, 30.0, 0.6))
    if z > 1:
        tags.append((x, y + 40, 'havuz', fade(t, th - 0.1, 0.35), 50))
    x, y, z = scr(cam, mp(-CSX, 36.0, I.HC + 1.0))
    if z > 1:
        tags.append((x + 60, y - 50, 'iki katlı revaklar', fade(t, tr - 0.1, 0.35), 46))
    return tag_on(f, tags)


CSX = I.CS


# ---------- 9: dört eyvan (yukarıdan) ----------
IWAN_PTS = {'north': (0.0, -2.0), 'east': (-I.CS + 2.0, I.C1 / 2), 'west': (I.CS - 2.0, I.C1 / 2), 'qibla': (0.0, I.C1 + 2.0)}


def s_iwans(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(60.0, 70.0, p), lerp(210.0, 196.0, p), lerp(170.0, 160.0, p), mp(0.0, 40.0, 6.0), 52)
    sun, light = light_day(140, 50)
    objs = world(cam, far=700.0)
    f = render(cam, reg_bd('day', math.radians(65.0)), light, FOG_DAY, objs, sun, 0.24)
    te = cue('s_iwans', 'eyvan', 0.4)
    tg = cue('s_iwans', 'gelismis', 3.0)
    glows, tags = [], []
    for k, nm in enumerate(('north', 'east', 'qibla', 'west')):
        s, d = IWAN_PTS[nm]
        a = fade(t, te + 0.25 * k, 0.3)
        z = 30.0 if nm == 'qibla' else 22.0
        glows.append((mp(s, d, z * 0.55), 10.0, 0.55 * a * (1 - 0.5 * fade(t, tg, 0.6))))
        x, y, zz = scr(cam, mp(s, d, z + 4.0))
        if zz > 1:
            tags.append((x, y - 40, 'eyvan', a, 42))
    f = glow_on(f, cam, glows)
    return tag_on(f, tags)


# ---------- 10: iç içe iki kubbe (kesit) ----------
_PAPER = {}


def _paper_bg():
    if 'bg' not in _PAPER:
        _PAPER['bg'] = Image.fromarray((S19._paper(W * SS, H * SS, seed=20) * 255).astype(np.uint8)).convert('RGB')
    return _PAPER['bg']


def _outer_profile(n=48):
    """Dış kabuğun dış yüzü (soğan biçimli; kasnağın üstünde 38,5 m'de başlar, alemsiz tepe 52 m)."""
    t = np.linspace(0, 1, n)
    R = 13.4
    r = R * (1.0 + 0.10 * np.sin(np.pi * np.clip(t * 1.5, 0, 1))) * np.cos(t * np.pi / 2) ** 0.82
    z = 38.5 + 13.5 * (np.sin(t * np.pi / 2) ** 0.95 + 0.10 * t ** 8) / 1.10
    return r, z


def _inner_profile(n=48):
    """İç kubbenin dış yüzü (26 m'de duvardan başlar; iç yüzün tepesi 38 m)."""
    t = np.linspace(0, 1, n)
    R = 12.2
    r = R * np.cos(t * np.pi / 2) ** 0.92
    z = 26.0 + 12.9 * np.sin(t * np.pi / 2)
    return r, z


def _band(r, z, th, k):
    """Profilin ilk k noktası boyunca içe doğru th kalınlığında kabuk (sağ yarı; dış ve iç kenar)."""
    dr, dz = np.gradient(r), np.gradient(z)
    L = np.hypot(dr, dz) + 1e-9
    nr, nz = -dz / L, dr / L
    return list(zip(r[:k], z[:k])), list(zip((r + nr * th)[:k], (z + nz * th)[:k]))


def s_domes(t, dur):
    im = _paper_bg().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    sc = 25.0 * Z                       # px / m
    cx = 0.46 * W * Z
    gy = 0.86 * H * Z                   # zemin

    def P(x, z):
        return (cx + x * sc, gy - z * sc)
    to = cue('s_domes', 'iki_kubbe', 0.5)
    td = cue('s_domes', 'distaki', 2.2)
    ti = cue('s_domes', 'icteki', 4.0)
    ink = INK8 + (255,)
    paper = (236, 224, 196, 255)
    # zemin ve duvarlar (kesit): 26 m'ye dek kalın duvar, üstünde pencereli kasnak
    d.line([P(-19, 0), P(19, 0)], fill=ink, width=5 * Z)
    wall = (226, 204, 168, 255)
    for sg in (-1, 1):
        d.polygon([P(sg * 14.2, 0), P(sg * 11.4, 0), P(sg * 11.4, 26.0), P(sg * 12.4, 30.0), P(sg * 12.4, 38.5), P(sg * 13.6, 38.5),
                   P(sg * 13.6, 30.0), P(sg * 14.2, 26.0)], fill=wall, outline=ink)
        for k in range(14):
            z0 = 1.0 + k * 1.75
            d.line([P(sg * 11.4, z0), P(sg * 14.2, z0 + 1.6)], fill=INK8 + (90,), width=2 * Z)
        # kasnak penceresi (kesitte duvar boşluğu)
        x0, x1 = sorted((sg * 12.3, sg * 13.7))
        d.rectangle([P(x0, 36.0)[0], P(x0, 36.0)[1], P(x1, 32.0)[0], P(x1, 32.0)[1]], fill=paper)
        d.line([P(x0, 32.0), P(x1, 32.0)], fill=ink, width=2 * Z)
        d.line([P(x0, 36.0), P(x1, 36.0)], fill=ink, width=2 * Z)
    go = _cl((t - to) / 1.2)
    gi = _cl((t - ti + 0.6) / 1.1)
    ro, zo = _outer_profile()
    ri, zi = _inner_profile()
    for (r, z, th, g, fill, line) in ((ri, zi, 0.9, gi, (214, 150, 70, 255), (150, 92, 30, 255)),
                                      (ro, zo, 1.2, go, (52, 138, 172, 255), (24, 84, 116, 255))):
        if g <= 0:
            continue
        k = max(2, int(len(r) * g))
        out, inn = _band(r, z, th, k)
        for sg in (-1, 1):
            poly = [P(sg * a_, b_) for a_, b_ in out] + [P(sg * a_, b_) for a_, b_ in inn[::-1]]
            d.polygon(poly, fill=fill)
            d.line([P(sg * a_, b_) for a_, b_ in out], fill=line, width=3 * Z, joint='curve')
            d.line([P(sg * a_, b_) for a_, b_ in inn], fill=line, width=2 * Z, joint='curve')
    if go > 0.99:
        d.line([P(0, 52.0), P(0, 54.0)], fill=(176, 130, 50, 255), width=5 * Z)
        c0 = P(0, 53.0)
        d.ellipse([c0[0] - 0.6 * sc, c0[1] - 0.6 * sc, c0[0] + 0.6 * sc, c0[1] + 0.6 * sc], fill=(176, 130, 50, 255))
    # ölçü cetveli
    rx = cx + 17.0 * sc
    d.line([(rx, gy), (rx, gy - 56 * sc)], fill=INK8 + (200,), width=3 * Z)
    for m in range(0, 56, 2):
        L = (14 if m % 10 == 0 else 7) * Z
        d.line([(rx, gy - m * sc), (rx + L, gy - m * sc)], fill=INK8 + (200,), width=2 * Z)
    f = np.clip(S1.post().apply(im, wobble=False), 0, 1).astype(np.float32)
    # yükseklik etiketleri (sayaç)
    tags = []
    if t > td - 0.2:
        n = int(round(54 * _cl((t - td + 0.2) / 0.9)))
        x, y = (rx / Z + 10, (gy - 54 * sc) / Z)
        f = _hline(f, cx / Z, y, rx / Z, fade(t, td - 0.2, 0.3), (30, 104, 140))
        tags.append((x + 110, y, f'dıştaki {n} m', fade(t, td - 0.2, 0.3), 48))
    if t > ti - 0.2:
        n = int(round(38 * _cl((t - ti + 0.2) / 0.9)))
        x, y = (rx / Z + 10, (gy - 38 * sc) / Z)
        f = _hline(f, cx / Z, y, rx / Z, fade(t, ti - 0.2, 0.3), (170, 100, 30))
        tags.append((x + 110, y, f'içteki {n} m', fade(t, ti - 0.2, 0.3), 48))
    return tag_on(f, tags)


def _hline(f, x0, y, x1, a, col):
    if a <= 0.01:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    xx = x0
    while xx < x1:
        d.line([(xx, y), (min(xx + 14, x1), y)], fill=col + (int(230 * a),), width=4)
        xx += 26
    im.alpha_composite(lay)
    return to_f(im)


# ---------- 11: hemen bütün yüzeyler çinili ----------
def s_tiles(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam(mp(lerp(-14.0, -10.0, p), lerp(14.0, 20.0, p), lerp(14.0, 16.0, p)), mp(0.0, 70.0, lerp(28.0, 30.0, p)), 58, W, H)
    sun, light = light_day(95, 36)
    rad = lerp(-6.0, 95.0, ease(_cl((t + 0.2) / max(dur * 0.85, 0.8))))
    I.COVER['on'] = (mp(0.0, 64.0, 0.0), rad, 7.0)
    try:
        objs = world(cam, far=600.0, town_on=False)
        f = render(cam, reg_bd('day', math.radians(I.QIBLA)), light, FOG_DAY, objs, sun, 0.3)
    finally:
        I.COVER['on'] = None
    return f


# ---------- 12: kapının kitâbesi: mimar Ali Ekber İsfahânî ----------
def s_kitabe(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam((lerp(9.0, 6.0, p), lerp(-205.0, -212.0, p), lerp(9.0, 10.0, p)), (0.0, -250.0, lerp(19.0, 20.0, p)), 46, W, H)
    sun, light = light_gold(300, 26)
    tk = cue('s_kitabe', 'kitabesinde', 0.5)
    I.GLOW['kitabe'] = 0.9 * fade(t, tk - 0.1, 0.5)
    try:
        objs = world(cam, far=700.0)
        f = render(cam, reg_bd('gold', math.radians(180)), light, FOG_GOLD, objs, sun, 0.28)
    finally:
        I.GLOW['kitabe'] = 0.0
    tags = []
    x, y, z = scr(cam, (0.0, -249.0, I.TP_H - 2.4))
    if z > 1:
        tags.append((x, y - 70, 'kitâbe', fade(t, tk, 0.35), 50))
    return tag_on(f, tags)


# ---------- 13: 1844 depremi ----------
def _quake_cam(t, shake):
    jx = shake * (math.sin(t * 37.0) * 0.5 + math.sin(t * 23.0 + 1.0) * 0.3)
    jz = shake * (math.sin(t * 41.0 + 2.0) * 0.4)
    return Cam(mp(2.0 + jx, 18.0, 2.0 + jz), mp(0.0, 70.0, 26.0 + jz * 0.6), 60, W, H)


def _dust(f, cam, pts, a, t):
    if a <= 0.01:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = np.random.default_rng(44)
    for p in pts:
        x, y, z = scr(cam, p)
        if z < 1:
            continue
        for k in range(14):
            ox, oy = r.normal(0, 40), r.normal(0, 30) - 30 * t
            rr = r.uniform(18, 46) * (1 + 0.5 * t)
            d.ellipse([x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr], fill=(214, 196, 168, int(70 * a)))
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(lay)
    return to_f(im)


def s_quake(t, dur):
    tq = cue('s_quake', 'depreminde', 0.2)
    ta = cue('s_quake', 'ayrildi', 2.4)
    sh = 0.9 * fade(t, tq, 0.2) * (1 - fade(t, ta + 0.6, 0.8))
    cam = _quake_cam(t, sh)
    sun, light = light_day(95, 30)
    crack = _cl((t - tq) / 1.6)
    gap = 0.9 * ease((t - ta + 0.5) / 0.9)
    objs = world(cam, far=600.0, town_on=False, crack=crack, gap=gap)
    f = render(cam, reg_bd('day', math.radians(I.QIBLA)), light, FOG_DAY, objs, sun, 0.3)
    pts = [mp(s, d, 33.0) for (s, d) in I.QMIN]
    return _dust(f, cam, pts, 0.8 * fade(t, ta - 0.4, 0.4) * (1 - fade(t, ta + 1.2, 0.8)), _cl((t - ta + 0.4) / 2.0))


# ---------- 14: onarımlar ----------
def s_repair(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam(mp(lerp(2.0, 3.0, p), lerp(18.0, 14.0, p), 2.0), mp(0.0, 70.0, 26.0), 60, W, H)
    sun, light = light_day(95, 34)
    sc = ease(_cl(t / max(dur * 0.45, 0.5)))
    fix = ease(_cl((t - dur * 0.45) / max(dur * 0.4, 0.5)))
    objs = world(cam, far=600.0, town_on=False, crack=1.0 - fix, gap=0.9 * (1 - fix), scaf=sc * (1 - fix * 0.0))
    return render(cam, reg_bd('day', math.radians(I.QIBLA)), light, FOG_DAY, objs, sun, 0.3)


# ---------- 15: kapanış: akşam, iki eksen ----------
def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(18.0, 24.0, p), lerp(330.0, 300.0, p), lerp(185.0, 170.0, p), (-30.0, -318.0, 6.0), 54)
    sun, light = light_dusk(255, 4)
    lit = 0.8
    objs = world(cam, far=800.0, lit=lit)
    f = render(cam, reg_bd('dusk', 0.0), light, FOG_DUSK, objs, sun, 0.12)
    g = _cl((t - 0.4) / 1.4)
    return axis_overlay(f, cam, g, _cl((t - 1.0) / 1.4), _cl((t - 2.0) / 1.0), a=0.95, labels=False)


SCENES = {
    's_hook': s_hook, 's_map': s_map, 's_meydan': s_meydan, 's_found': s_found, 's_name': s_name, 's_axes': s_axes,
    's_turn': s_turn, 's_court': s_court, 's_iwans': s_iwans, 's_domes': s_domes, 's_tiles': s_tiles, 's_kitabe': s_kitabe,
    's_quake': s_quake, 's_repair': s_repair, 's_question': s_question,
}
