# Short 09 (Ayasofya: "Bir kubbenin hikâyesi") sahneleri; kendi motorumuzla.
# Hıristiyan dönemi saygıyla, yalnız mimariyle anlatılır (figürlü mozaik ve dinî simge çizilmez); güncel tartışmada taraf
# tutulmaz, yalnız tarihler verilir. Kişi çizilmez. Levhalar soyut (yazı taklidi yok).
# Bilgiler: TDV İslâm Ansiklopedisi, "Ayasofya". Çizimler temsilîdir.
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v02 as S2  # noqa: E402
import scenes_v03 as S3  # noqa: E402
import scenes_v06 as S6  # noqa: E402
import scenes_v07 as S7  # noqa: E402
import scenes_v08 as S8  # noqa: E402
from sb.geo import Painter, Light, nrm  # noqa: E402
from sb import ayasofya as AY  # noqa: E402
from sb import paint as PT  # noqa: E402
from sb.hira import boulder  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
Z = SS
V9 = os.path.join(S1.WORK, 'v09')
try:
    TIM = json.load(open(os.path.join(V9, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
RISE_OLD, RISE_NEW = 8.35, 14.6


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


_RS = np.random.default_rng(91)
SURR = []
for _k in range(90):
    a = _RS.uniform(0, 2 * math.pi); rr = _RS.uniform(85, 260)
    SURR.append((math.cos(a) * rr, math.sin(a) * rr, _RS.uniform(9, 16), _RS.uniform(8, 14), _RS.uniform(7, 14), _RS.uniform(-15, 15)))
CYP = [(_RS.uniform(-80, 80), _RS.uniform(-80, 80)) for _ in range(30)]
CYP = [(x, y) for (x, y) in CYP if abs(x) > 58 or abs(y) > 48]


def surroundings(cam, modern=False):
    from sb.models import house
    from sb.aqsa import cypress
    objs = []
    for k, (x, y, w, d, h, rot) in enumerate(SURR):
        if S1.visible(cam, (x, y, h / 2), 500):
            col = (0.88, 0.84, 0.76) if (modern or k % 3) else (0.80, 0.64, 0.52)
            objs.append(house(x, y, w, d, h, rot, col, old=not modern))
    for (x, y) in CYP:
        if S1.visible(cam, (x, y, 6), 400):
            objs.append(cypress(cam, x, y, 13.0))
    return objs


def render(cam, bg, light, fog, objs, sun=None, shadow=0.0, extra=None, sand=(0.72, 0.70, 0.62)):
    pt = Painter(cam, ss=SS, bg=bg, ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([S2.ground(sand=sand)]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    f = S1.post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


FOG_D = (np.array([0.92, 0.91, 0.87]), (250.0, 1400.0))
FOG_G = (np.array([0.98, 0.88, 0.74]), (250.0, 1300.0))
FOG_N = (np.array([0.10, 0.11, 0.18]), (200.0, 1000.0))
FOG_DU = (np.array([0.78, 0.60, 0.56]), (250.0, 1300.0))


def cam_se(dist, hgt, tz=34.0, bear=140.0, tgt=(0.0, 0.0)):
    return S3.cam_at(bear, dist, hgt, (tgt[0], tgt[1], tz), 46)


def falling(t, t0, n=26, seed=4):
    """Kubbenin doğu tarafından düşen parçalar."""
    if t < t0:
        return []
    r = np.random.default_rng(seed)
    out = []
    for k in range(n):
        b = r.uniform(-1.1, 1.1); rr = r.uniform(3, 15)
        x0, y0 = rr * math.cos(b), rr * math.sin(b)
        z0 = AY.Z_SPRING + RISE_OLD * math.sqrt(max(0.0, 1 - (rr / 16) ** 2))
        dt = t - t0 - r.uniform(0, 0.5)
        if dt < 0:
            continue
        z = z0 - 0.5 * 9.8 * dt * dt
        if z < 22:
            continue
        out.append(boulder((x0, y0, z), r.uniform(0.6, 1.4), 300 + k, col=AY.LEAD * 0.9, squash=(1.0, 0.8, 0.5), rot=dt * 3))
    return out


# ---------- 1: kanca: 558'de kubbenin doğu tarafı çöker, yenisi daha yüksek ----------
def scene_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(150, 132, p), lerp(52, 56, p), 40.0)
    sun, light = S3.light_golden()
    ty = cue('a_hook', 'yenisi', 2.6)
    miss = fade(t, 0.4, 1.1) * (1 - fade(t, ty - 0.1, 0.25))
    rise = RISE_OLD if t < ty else lerp(RISE_OLD, RISE_NEW, fade(t, ty, 1.6))
    objs = AY.body(cam) + [AY.dome_mesh(rise=rise, missing=miss)] + falling(t, 0.4) + surroundings(cam)
    f = render(cam, S8.ist_bd('gold').view(cam, SS), light, FOG_G, objs, sun, 0.25)
    if 0.3 < t < ty + 0.3:
        f = glow_on(f, cam, [((8.0, 0.0, 46.0), 9.0, 0.45 * math.sin(math.pi * min(1.0, (t - 0.3) / (ty + 0.3 - 0.3))))], col=(0.86, 0.80, 0.72))
    a6 = fade(t, ty + 1.2, 0.4)
    if a6 > 0:
        xy, z = cam.proj(np.array([(0, 0, AY.Z_SPRING + RISE_NEW + 2)], float))
        f = tag_on(f, [(xy[0][0] + 150, xy[0][1] - 30, '+ 6 m', a6, 46)])
    return f


# ---------- 2: 537; önceki iki kilise yandı ----------
def flames_on(f, cam, a, t, pts3, seed=0):
    if a <= 0.02:
        return f
    pts = []
    for P in pts3:
        xy, z = cam.proj(np.array([P], float))
        pts.append((xy[0, 0], xy[0, 1], a))
    g = PT.glow(W, H, pts, 90)
    f = f + g[..., None] * np.array([1.0, 0.52, 0.16]) * 0.8
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(int(t * 12) + seed)
    for i in range(36):
        x, y, _ = pts[i % len(pts)]
        ox = rng.normal(0, 24)
        hh = rng.uniform(40, 110) * a
        d.polygon([(x + ox - 13, y + 18), (x + ox + 13, y + 18), (x + ox + rng.normal(0, 6), y + 18 - hh)],
                  fill=(255, int(rng.uniform(120, 200)), 40, int(170 * a)))
    for i in range(8):
        ph = (t * 0.16 + i / 8) % 1.0
        x, y, _ = pts[(i * 3) % len(pts)]
        r = 30 + ph * 150
        d.ellipse([x - r, y - 80 - ph * 560 - r, x + r, y - 80 - ph * 560 + r], fill=(46, 40, 42, int(100 * (1 - ph) * a)))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.0)))
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


def scene_537(t, dur):
    p = ease(t / max(dur, 1e-6))
    to = cue('a_537', 'onceki', 3.6)
    if t < to:
        cam = cam_se(lerp(190, 176, p), lerp(46, 50, p), 30.0, bear=150)
        sun, light = S8.light_day()
        return render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, AY.hagia(cam, butt=0.4) + surroundings(cam), sun, 0.25)
    cam = cam_se(lerp(150, 140, p), lerp(34, 36, p), 14.0, bear=150)
    sun, light = S8.light_night()
    k = fade(t, to, 0.6)
    objs = AY.basilica(cam, burn=k) + surroundings(cam)
    f = render(cam, S8.ist_bd('night').view(cam, SS), light, FOG_N, objs)
    return flames_on(f, cam, k, t, [(x, 0.0, 22.0) for x in np.linspace(-34, 34, 9)])


# ---------- 3-4: haritalar: mimarlar (Tralles, Milet) ve sütunlar ----------
PLACES = {'Aydın (Tralles)': (27.84, 37.85), 'Milet': (27.28, 37.53), 'İstanbul': (28.98, 41.01), 'Mısır (Heliopolis)': (31.30, 30.13),
          'Efes': (27.34, 37.94), 'Baalbek': (36.20, 34.00)}


def map_frame(center, scale):
    im = S1.map_canvas()
    cx, cy = center
    x0 = cx - (W / 2) / scale
    y0 = cy - (H * 0.52) / scale
    big = im.transform((W * Z, H * Z), Image.AFFINE, (1 / (scale * Z), 0, x0, 0, 1 / (scale * Z), y0), resample=Image.BICUBIC, fillcolor=(236, 222, 190))
    X = S1.map_view_xf(center, scale)
    return big, (lambda q: (X(q)[0] * Z, X(q)[1] * Z))


def _route(d, SZ, a_ll, b_ll, s, col, w, bend=0.14, head=True):
    if s <= 0:
        return None
    pts = S1.arc_pts(S1.mxy(*a_ll), S1.mxy(*b_ll), bend, 50)
    n = max(2, int(len(pts) * min(1.0, s)))
    seg = [SZ(q) for q in pts[:n]]
    acc = 0.0
    for j in range(len(seg) - 1):
        p_, q_ = seg[j], seg[j + 1]
        L = math.hypot(q_[0] - p_[0], q_[1] - p_[1])
        if int(acc / (22 * Z)) % 2 == 0:
            d.line([p_, q_], fill=col + (230,), width=w * Z)
        acc += L
    if head and s >= 1:
        p_, q_ = seg[-3], seg[-1]
        ang = math.atan2(q_[1] - p_[1], q_[0] - p_[0])
        Lh = 24 * Z
        d.polygon([q_, (q_[0] - Lh * math.cos(ang - 0.45), q_[1] - Lh * math.sin(ang - 0.45)),
                   (q_[0] - Lh * math.cos(ang + 0.45), q_[1] - Lh * math.sin(ang + 0.45))], fill=col + (255,))
    return seg[-1]


def _place(d, SZ, name, ll, a=1.0, dy=24, size=44, col=(150, 46, 32)):
    ink = tuple(int(v * 255) for v in S1.INKM)
    x, y = SZ(S1.mxy(*ll))
    d.ellipse([x - 10 * Z, y - 10 * Z, x + 10 * Z, y + 10 * Z], fill=col + (int(255 * a),), outline=ink + (int(255 * a),), width=3 * Z)
    fnt = S1.ft('lora_b', size * Z)
    tw = fnt.getlength(name)
    d.text((x - tw / 2, y + dy * Z), name, font=fnt, fill=(250, 242, 224, int(210 * a)), stroke_width=6 * Z, stroke_fill=(250, 242, 224, int(210 * a)))
    d.text((x - tw / 2, y + dy * Z), name, font=fnt, fill=ink + (int(255 * a),))


def scene_arch(t, dur):
    ist = S1.mxy(*PLACES['İstanbul'])
    ay = S1.mxy(*PLACES['Aydın (Tralles)'])
    center = ((ist[0] + ay[0]) / 2 + 40, (ist[1] + ay[1]) / 2 + 40)
    big, SZ = map_frame(center, lerp(1.25, 1.35, ease(t / max(dur, 1e-6))))
    d = ImageDraw.Draw(big, 'RGBA')
    tm = cue('a_arch', 'milet', 3.3)
    _route(d, SZ, PLACES['Aydın (Tralles)'], PLACES['İstanbul'], ease((t - 0.8) / 1.4), (150, 46, 32), 6, 0.1)
    _route(d, SZ, PLACES['Milet'], PLACES['İstanbul'], ease((t - tm) / 1.4), (150, 46, 32), 6, -0.12)
    _place(d, SZ, 'Aydın (Tralles)', PLACES['Aydın (Tralles)'], fade(t, 0.5, 0.4), dy=-80)
    _place(d, SZ, 'Milet', PLACES['Milet'], fade(t, tm - 0.2, 0.4), dy=26)
    _place(d, SZ, 'İstanbul', PLACES['İstanbul'], 1.0, dy=-84, size=52)
    f = np.clip(S1.post().apply(big, wobble=False), 0, 1).astype(np.float32)
    ti = cue('a_arch', 'isci', 5.7)
    return tag_on(f, [(W / 2, H * 0.84, '10.000 işçi', fade(t, ti - 0.1, 0.4), 48)])


def _column_icon(d, x, y, a, col=(150, 46, 60)):
    ink = tuple(int(v * 255) for v in S1.INKM)
    d.rectangle([x - 9 * Z, y - 40 * Z, x + 9 * Z, y + 10 * Z], fill=col + (int(255 * a),), outline=ink + (int(255 * a),), width=2 * Z)
    d.rectangle([x - 14 * Z, y - 46 * Z, x + 14 * Z, y - 40 * Z], fill=(230, 220, 200, int(255 * a)), outline=ink + (int(255 * a),), width=2 * Z)
    d.rectangle([x - 14 * Z, y + 10 * Z, x + 14 * Z, y + 16 * Z], fill=(230, 220, 200, int(255 * a)), outline=ink + (int(255 * a),), width=2 * Z)


def scene_columns(t, dur):
    ist = S1.mxy(*PLACES['İstanbul'])
    eg = S1.mxy(*PLACES['Mısır (Heliopolis)'])
    center = ((ist[0] + eg[0]) / 2 + 60, (ist[1] + eg[1]) / 2)
    big, SZ = map_frame(center, lerp(0.70, 0.74, ease(t / max(dur, 1e-6))))
    d = ImageDraw.Draw(big, 'RGBA')
    te, tb = cue('a_columns', 'efes', 2.8), cue('a_columns', 'baalbek', 3.6)
    for (name, t0, colr) in (('Mısır (Heliopolis)', 0.2, (150, 46, 60)), ('Efes', te - 0.2, (200, 190, 176)), ('Baalbek', tb - 0.2, (200, 190, 176))):
        s = ease((t - t0) / 1.3)
        end = _route(d, SZ, PLACES[name], PLACES['İstanbul'], s, (150, 46, 32), 5, 0.16 if name != 'Efes' else -0.2, head=False)
        if s > 0:
            _place(d, SZ, name, PLACES[name], fade(t, t0, 0.3), dy=24)
            if end is not None and s < 1:
                _column_icon(d, end[0], end[1], 1.0, colr)
    _place(d, SZ, 'İstanbul', PLACES['İstanbul'], 1.0, dy=-84, size=52)
    f = np.clip(S1.post().apply(big, wobble=False), 0, 1).astype(np.float32)
    return tag_on(f, [(W / 2, H * 0.84, 'sekiz kırmızı porfir sütun', fade(t, 0.6, 0.4) * (1 - fade(t, te - 0.4, 0.3)), 40)])


# ---------- 5: kubbe çapı ----------
def scene_dome(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(96, 86, p), lerp(66, 64, p), 44.0, bear=lerp(180, 172, p))
    sun, light = S8.light_day()
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, AY.hagia(cam, butt=1.0, mins=('sw', 'se', 'ne', 'nw')) + surroundings(cam), sun, 0.25)
    a = fade(t, 0.3, 0.5)
    xy, z = cam.proj(np.array([(-16.0, 0, AY.Z_SPRING + 0.5), (16.0, 0, AY.Z_SPRING + 0.5)], float))
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    (xa, ya), (xb, yb) = xy
    s = ease((t - 0.3) / 0.8)
    xm = (xa + xb) / 2
    d.line([(xm - (xm - xa) * s, ya - 24), (xm + (xb - xm) * s, yb - 24)], fill=(250, 242, 224, int(230 * a)), width=12)
    d.line([(xm - (xm - xa) * s, ya - 24), (xm + (xb - xm) * s, yb - 24)], fill=_a(INK, a), width=6)
    for (xx, yy) in ((xa, ya), (xb, yb)):
        d.line([(xx, yy - 50), (xx, yy)], fill=_a(INK, a * s), width=5)
    im.alpha_composite(lay)
    return to_f(im)


# ---------- 6: kesit: 537 kubbesi (alçak) çöker, 562 kubbesi ≈ 6,25 m daha yüksek ----------
def _profile(cx, base_y, R, rise, scale, n=40, x_from=-1.0, x_to=1.0):
    pts = []
    for s in np.linspace(x_from, x_to, n):
        x = s * R
        z = rise * math.sqrt(max(0.0, 1 - s * s))
        pts.append((cx + x * scale, base_y - z * scale))
    return pts


def scene_558(t, dur):
    bg = S8._parch(431)
    im = to_im(bg)
    d = ImageDraw.Draw(im, 'RGBA')
    sc = 22.0
    cx, by = W / 2, H * 0.50
    td, tyg = cue('a_558', 'dogu', 2.6), cue('a_558', 'yegen', 3.9)
    # ayaklar ve kemerler (kesit)
    for sx in (-1, 1):
        x0 = cx + sx * 16 * sc
        d.rectangle([min(x0, x0 + sx * 3.5 * sc), by, max(x0, x0 + sx * 3.5 * sc), by + 30 * sc * 0.55], fill=(214, 186, 160, 255), outline=INK + (255,), width=4)
    d.line([(cx - 16 * sc, by), (cx + 16 * sc, by)], fill=INK + (255,), width=4)
    # 537 kubbesi (alçak): çökene dek tam, sonra doğu yarısı kesik
    col = (120, 120, 130)
    old = _profile(cx, by, 16, RISE_OLD, sc)
    cut = fade(t, td, 0.8)
    if t < tyg + 0.6:
        a_old = 1.0 if t < tyg else max(0.0, 1 - (t - tyg) / 0.6)
        keep = [q for q in old if q[0] <= cx + (1 - cut) * 16 * sc]
        if len(keep) > 1:
            d.line(keep, fill=col + (int(255 * a_old),), width=10, joint='curve')
        if cut > 0:
            r = np.random.default_rng(3)
            for k in range(12):
                qx = cx + r.uniform(0.05, 0.95) * 16 * sc
                qy = by - RISE_OLD * sc * 0.6 + (t - td) * r.uniform(120, 420) * (t - td)
                if qy < by + 30 * sc * 0.5:
                    d.rectangle([qx - 8, qy - 6, qx + 8, qy + 6], fill=col + (int(220 * a_old),))
    # 562 kubbesi (yüksek)
    s = ease((t - tyg) / 1.4)
    if s > 0:
        new = _profile(cx, by, 16, RISE_NEW, sc, x_from=-1.0, x_to=-1.0 + 2.0 * s)
        if len(new) > 1:
            d.line(new, fill=(70, 72, 84, 255), width=11, joint='curve')
        if t > tyg + 0.2:
            d.line(_profile(cx, by, 16, RISE_OLD, sc), fill=(120, 120, 130, 150), width=4, joint='curve')
    # +6,25 m oku
    a = fade(t, tyg + 1.2, 0.4)
    if a > 0:
        x = cx + 2 * sc
        y_old, y_new = by - RISE_OLD * sc, by - RISE_NEW * sc
        d.line([(x, y_old), (x, y_new)], fill=_a((150, 46, 32), a), width=6)
        d.polygon([(x, y_new - 4), (x - 14, y_new + 22), (x + 14, y_new + 22)], fill=_a((150, 46, 32), a))
        fnt = S1.ft('lora_b', 52)
        d.text((x + 30, (y_old + y_new) / 2 - 30), '≈ 6,25 m', font=fnt, fill=_a((150, 46, 32), a))
    fnt = S1.ft('lora_sb', 38)
    for (txt, xx, al) in (('batı', cx - 16 * sc, 1.0), ('doğu', cx + 16 * sc, 1.0)):
        tw = fnt.getlength(txt)
        d.text((xx - tw / 2, by + 30 * sc * 0.55 + 20), txt, font=fnt, fill=_a(BROWN, al))
    f2 = S1.ft('lora_i', 32)
    note = 'kesit, temsilî ölçek'
    tw = f2.getlength(note)
    d.text((W / 2 - tw / 2, H * 0.86), note, font=f2, fill=_a(BROWN, 0.85))
    return to_f(im)


# ---------- 7: 986 ve 1346: fırtınalı gece, kubbede çatlaklar ----------
CRK = []
_rc = np.random.default_rng(12)
for _k in range(6):
    b = _rc.uniform(-0.9, 0.9); pts = []
    rr = _rc.uniform(2, 6)
    for _j in range(7):
        rr += _rc.uniform(1.0, 1.8); b += _rc.normal(0, 0.12)
        z = AY.Z_SPRING + RISE_NEW * math.sqrt(max(0.0, 1 - (min(rr, 15.9) / 16) ** 2))
        pts.append((rr * math.cos(b), rr * math.sin(b), z + 0.2))
    CRK.append(pts)


def scene_986(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(120, 110, p), lerp(60, 62, p), 40.0, bear=120)
    sun, light = S8.light_night()
    fl = S1.flash_curve(t, [(0.6, 1.0), (2.3, 0.7)])
    if fl > 0:
        light = Light(sun=nrm((-0.2, 0.3, 0.9)), sun_col=(0.4 + 0.9 * fl, 0.44 + 0.9 * fl, 0.6 + 0.9 * fl), sky=(0.15, 0.17, 0.27), gnd=(0.08, 0.08, 0.10))
    objs = AY.hagia(cam, butt=0.5) + surroundings(cam)
    f = render(cam, S8.ist_bd('night').view(cam, SS), light, FOG_N, objs)
    ty = cue('a_986', 'y1346', 1.7)
    im = to_im(f)
    d = ImageDraw.Draw(im, 'RGBA')
    for k, pts in enumerate(CRK):
        s = ease((t - (0.4 if k < 3 else ty)) / 0.8)
        if s <= 0:
            continue
        xy, z = cam.proj(np.array(pts, float))
        n = max(2, int(len(xy) * s))
        d.line([tuple(q) for q in xy[:n]], fill=(30, 22, 20, 230), width=3)
    f = to_f(im)
    rs = PT.rain_streaks(W, H, t, 30, strength=0.8)
    f = f * (1 - 0.25 * rs[..., None]) + 0.25 * rs[..., None] * np.array([0.78, 0.80, 0.86])
    if fl > 0:
        f = np.clip(f + fl * 0.18, 0, 1)
    return f.astype(np.float32)


# ---------- 8: 1453: camiye çevrildi; ilk (ahşap) minare ----------
def scene_1453(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(200, 180, p), lerp(50, 54, p), 32.0, bear=lerp(205, 200, p))
    sun, light = S3.light_golden()
    objs = AY.hagia(cam, butt=0.5, wooden=t > 0.6) + surroundings(cam)
    f = render(cam, S8.ist_bd('gold').view(cam, SS), light, FOG_G, objs, sun, 0.25)
    xy, z = cam.proj(np.array([(-17.0, -26.0, 54.0)], float))
    f = tag_on(f, [(xy[0][0], xy[0][1] - 50, 'ilk minare (ahşap)', fade(t, 1.4, 0.4), 36)])
    return S8.birds_on(f, t, fade(t, cue('a_1453', 'cuma', 4.7) - 0.5, 0.8))


# ---------- 9: dört minare ----------
def scene_minarets(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(265, 250, p), lerp(74, 78, p), 30.0, bear=lerp(146, 154, p), tgt=(-8.0, 0.0))
    sun, light = S8.light_day()
    tb, ts, tm = cue('a_minarets', 'bayezid', 3.9), cue('a_minarets', 'sinan', 5.0), cue('a_minarets', 'murad', 6.2)
    g = {'sw': fade(t, tb - 0.4, 0.9), 'se': fade(t, ts - 0.4, 0.9), 'ne': fade(t, tm - 0.4, 0.9), 'nw': fade(t, tm - 0.2, 0.9)}
    objs = AY.hagia(cam, butt=1.0, mins=tuple(k for k in g if g[k] > 0.02), mgrow=g) + surroundings(cam)
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, objs, sun, 0.25)
    items = []
    for (k, txt, t0) in (('sw', 'II. Bayezid', tb), ('se', 'Mimar Sinan', ts), ('ne', 'III. Murad', tm), ('nw', 'III. Murad', tm)):
        x, y = AY.MIN_POS[k]
        xy, z = cam.proj(np.array([(x, y, 62.0)], float))
        items.append((xy[0][0], xy[0][1] - 40, txt, fade(t, t0 + 0.4, 0.4), 34))
    return tag_on(f, items)


# ---------- 10: Sinan'ın payandaları ----------
def scene_sinan(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(175, 165, p), lerp(78, 74, p), 16.0, bear=lerp(262, 256, p))
    sun, light = S8.light_day()
    tp = cue('a_sinan', 'payanda', 2.5)
    hl = fade(t, tp - 0.4, 0.5) * (1 - fade(t, tp + 1.8, 0.8))
    objs = AY.hagia(cam, butt=lerp(0.5, 1.0, fade(t, tp - 0.4, 0.8)), butt_hl=hl, mins=('sw', 'se', 'ne', 'nw')) + surroundings(cam)
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, objs, sun, 0.25)
    xy, z = cam.proj(np.array([(-40.0, -24.0, 22.0)], float))
    return tag_on(f, [(xy[0][0], xy[0][1] - 60, 'payanda', fade(t, tp, 0.4), 38)])


# ---------- 11: 7,5 m'lik yuvarlak levha (soyut; yazı çizilmez) ----------
def scene_levha(t, dur):
    w, h = W * Z, H * Z
    im = Image.new('RGB', (w, h), (226, 214, 196))
    d = ImageDraw.Draw(im, 'RGBA')
    r = np.random.default_rng(5)
    for k in range(9):          # mermer damarları
        y0 = r.uniform(0, h)
        d.line([(0, y0), (w * 0.4, y0 + r.uniform(-200, 200)), (w, y0 + r.uniform(-300, 300))], fill=(190, 176, 160, 120), width=3 * Z)
    for i in range(3):          # galeri kemerleri
        x0 = (60 + i * 330) * Z
        d.rectangle([x0, 1380 * Z, x0 + 280 * Z, 1920 * Z], fill=(120, 96, 80, 255))
        d.pieslice([x0, 1240 * Z, x0 + 280 * Z, 1520 * Z], 180, 360, fill=(120, 96, 80, 255))
    k = ease(t / max(dur, 1e-6))
    cx, cy, R = W / 2, 760, 330 * (1 + 0.04 * k)
    d.ellipse([(cx - R - 16) * Z, (cy - R - 16) * Z, (cx + R + 16) * Z, (cy + R + 16) * Z], fill=(150, 116, 50, 255))
    d.ellipse([(cx - R) * Z, (cy - R) * Z, (cx + R) * Z, (cy + R) * Z], fill=(34, 84, 58, 255))
    d.ellipse([(cx - R * 0.93) * Z, (cy - R * 0.93) * Z, (cx + R * 0.93) * Z, (cy + R * 0.93) * Z], outline=(214, 172, 84, 255), width=5 * Z)
    for j in range(16):         # soyut süs: altın rozet (yazı yok)
        a = j * math.pi / 8
        px, py = cx + math.cos(a) * R * 0.35, cy + math.sin(a) * R * 0.35
        d.ellipse([(px - 26) * Z, (py - 26) * Z, (px + 26) * Z, (py + 26) * Z], outline=(214, 172, 84, 255), width=4 * Z)
    d.ellipse([(cx - 44) * Z, (cy - 44) * Z, (cx + 44) * Z, (cy + 44) * Z], fill=(214, 172, 84, 255))
    f = np.clip(S1.post().apply(im, wobble=False), 0, 1).astype(np.float32)
    tc = cue('a_levha', 'cap', 2.8)
    a = fade(t, tc - 0.3, 0.5)
    im2 = to_im(f)
    d2 = ImageDraw.Draw(im2, 'RGBA')
    if a > 0:
        x = cx + R + 70
        d2.line([(x, cy - R), (x, cy + R)], fill=_a(INK, a), width=5)
        for yy in (cy - R, cy + R):
            d2.line([(x - 20, yy), (x + 20, yy)], fill=_a(INK, a), width=5)
    fnt = S1.ft('lora_i', 32)
    note = 'levha soyut çizildi; yazı çizilmedi'
    tw = fnt.getlength(note)
    d2.text((W / 2 - tw / 2, cy + R + 60), note, font=fnt, fill=_a(INK, 0.85))
    f = to_f(im2)
    return tag_on(f, [(cx + R + 70, cy, '7,5 m', a, 44)])


# ---------- 12-13: 1934, 2020; soru ----------
def scene_museum(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(210, 196, p), lerp(56, 60, p), 30.0, bear=lerp(160, 152, p))
    sun, light = S8.light_dusk()
    objs = AY.hagia(cam, mins=('sw', 'se', 'ne', 'nw'), lit=0.4 * fade(t, cue('a_museum', 'y2020', 2.5), 0.8)) + surroundings(cam, modern=True)
    return render(cam, S8.ist_bd('dusk').view(cam, SS), light, FOG_DU, objs, sun, 0.2)


def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_se(lerp(190, 176, p), lerp(48, 52, p), 34.0, bear=lerp(130, 124, p))
    sun, light = S8.light_night(((0.0, 0.0, 30.0), (0.5, 0.4, 0.24), 60.0))
    objs = AY.hagia(cam, mins=('sw', 'se', 'ne', 'nw'), lit=1.0) + surroundings(cam, modern=True)
    f = render(cam, S7.sky_img(S8.ist_bd('night'), cam, stars=0.8, t=t), light, FOG_N, objs)
    return glow_on(f, cam, [((x, y, 46.0), 2.4, 0.6) for (x, y) in AY.MIN_POS.values()], col=(1.0, 0.84, 0.5))


SCENES = {'a_hook': scene_hook, 'a_537': scene_537, 'a_arch': scene_arch, 'a_columns': scene_columns, 'a_dome': scene_dome,
          'a_558': scene_558, 'a_986': scene_986, 'a_1453': scene_1453, 'a_minarets': scene_minarets, 'a_sinan': scene_sinan,
          'a_levha': scene_levha, 'a_museum': scene_museum, 'a_question': scene_question}
