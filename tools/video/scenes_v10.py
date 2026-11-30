# Short 10 (Süleymaniye: "Kapıyı mimarı açtı") sahneleri; kendi motorumuzla.
# Kişi çizilmez (padişah, Sinan, Ebüssuûd Efendi yok): anahtar, kapı ve taş kendiliğinden hareket eder; kitâbe ve yazı yok.
# Bilgiler: TDV İslâm Ansiklopedisi, "Süleymaniye Camii ve Külliyesi". Çizimler temsilîdir.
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
from sb.geo import Light, nrm  # noqa: E402
from sb import suleymaniye as SL  # noqa: E402
from sb import kuba as K  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
Z = SS
V10 = os.path.join(S1.WORK, 'v10')
try:
    TIM = json.load(open(os.path.join(V10, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK, CREAM, BROWN, GOLD = S6.INK, S6.CREAM, S6.BROWN, S6.GOLD
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def world(cam, lit=0.0, grow=1.0, domes=1.0, mins=1.0, kul=True, portal_open=None, mgrow=None):
    objs = SL.mosque(cam, grow=grow, domes=domes, lit=lit, minarets=mins, mgrow=mgrow) + [SL.water()]
    if kul:
        objs += SL.kulliye(cam, lit=lit)
    if portal_open is not None:
        objs += SL.portal(cam, open_=portal_open, lit=1.0 if portal_open > 0.05 else 0.0)
    objs += S9.surroundings(cam)
    return objs


def render(cam, bg, light, fog, objs, sun=None, shadow=0.0):
    return S9.render(cam, bg, light, fog, objs, sun, shadow, sand=(0.74, 0.72, 0.64))


FOG_D, FOG_G, FOG_N, FOG_DU = S9.FOG_D, S9.FOG_G, S9.FOG_N, S9.FOG_DU


def key_on(f, x, y, a=1.0, ang=0.0, s=1.0):
    """Altın anahtar (2B)."""
    if a <= 0:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', (int(260 * s), int(120 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    gold = (226, 182, 86, 255); dark = (120, 84, 30, 255)
    d.ellipse([6 * s, 26 * s, 74 * s, 94 * s], outline=gold, width=int(14 * s))
    d.rectangle([70 * s, 52 * s, 236 * s, 68 * s], fill=gold, outline=dark)
    for xx in (184, 212):
        d.rectangle([xx * s, 68 * s, (xx + 14) * s, 94 * s], fill=gold, outline=dark)
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    if a < 1:
        al = lay.split()[3].point(lambda v: int(v * a))
        lay.putalpha(al)
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))
    return to_f(im)


# ---------- 1: kanca: avlu taçkapısı açılır ----------
def cam_portal(dist=34.0, hgt=7.0, bear=0.0):
    return S3.cam_at(bear, dist, hgt, (0.0, SL.COURT[3] + 2.0, 5.5), 40)


def light_portal():
    """Akşamüstü kuzeybatıdan ılık ışık: taçkapının kuzey cephesi aydınlansın."""
    sun = nrm((-0.55, 0.70, 0.35))
    return sun, Light(sun=sun, sun_col=(1.22, 0.96, 0.70), sky=(0.42, 0.44, 0.54), gnd=(0.40, 0.36, 0.30))


def scene_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_portal(lerp(30, 24, p), lerp(3.2, 3.0, p), lerp(10, 4, p))
    sun, light = light_portal()
    op = fade(t, 0.9, 1.8)
    f = render(cam, S8.ist_bd('gold').view(cam, SS), light, FOG_G, world(cam, portal_open=op), sun, 0.2)
    return glow_on(f, cam, [((0.0, SL.COURT[3] + 3.0, 2.8), 3.0, 0.8 * op)], col=(1.0, 0.84, 0.52))


# ---------- 2: 1550: temel; ilk taş mihrap duvarının yerine ----------
def scene_1550(t, dur):
    p = ease(t / max(dur, 1e-6))
    tm = cue('s_1550', 'mihrap', 7.4)
    pb = fade(t, tm - 2.2, 1.8)
    bear = lerp(lerp(30, 24, p), 200, pb)
    dist = lerp(lerp(180, 160, p), 46, pb)
    hgt = lerp(lerp(90, 80, p), 14, pb)
    tgt = (0.0, lerp(10.0, -34.5, pb), lerp(0.0, 1.0, pb))
    cam = S3.cam_at(bear, dist, hgt, tgt, 46)
    sun, light = S8.light_day()
    objs = [SL.trench(), SL.water()] + S9.surroundings(cam)
    tl = tm + 0.4
    if t > tl - 0.6:
        e = ease((t - (tl - 0.6)) / 0.6)
        z = 0.02 + 1.6 * (1 - e) ** 2
        objs.append(K.stone(0.0, -34.5, z, 0.0, 77, w=1.4, d=0.9, h=0.7, col=np.array([0.86, 0.82, 0.74])))
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, objs, sun, 0.2)
    if t > tl:
        f = glow_on(f, cam, [((0.0, -34.5, 0.6), 1.2, 0.9 * math.exp(-(t - tl) / 1.4))])
    xy, z = cam.proj(np.array([(0.0, -34.5, 0.5)], float))
    if z[0] > 1:
        f = tag_on(f, [(xy[0][0], xy[0][1] + 100, 'mihrap duvarı', fade(t, tm, 0.4), 38)])
    return f


# ---------- 3: yedi yıl: yapı yükselir; 1557 ----------
def scene_1557(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(36, 30, p), lerp(200, 186, p), lerp(84, 78, p), (0, 20, 12), 46)
    sun, light = S8.light_day()
    gr = fade(t, 0.1, 1.8)
    dm = fade(t, 1.6, 1.6)
    mn = fade(t, 2.4, 1.2)
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, world(cam, grow=gr, domes=dm, mins=mn, kul=gr > 0.98), sun, 0.25)
    return S8.birds_on(f, t, fade(t, cue('s_1557', 'cuma', 3.4), 0.6))


# ---------- 4: anahtar: Sinan'dan padişaha, geri; "Yâ Fettâh" ve kapı açılır ----------
def scene_key(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_portal(lerp(32, 26, p), lerp(3.2, 3.0, p), lerp(-6, 0, p))
    sun, light = light_portal()
    tk, tf = cue('s_key', 'kanuni', 2.45), cue('s_key', 'fettah', 7.0)
    op = fade(t, tf, 1.6)
    f = render(cam, S8.ist_bd('gold').view(cam, SS), light, FOG_G, world(cam, portal_open=op), sun, 0.2)
    xa, xb, y = W * 0.22, W * 0.78, H * 0.30
    if t < tk:
        x = lerp(xa, xb, ease((t - 0.4) / 1.6))
    elif t < tf:
        x = lerp(xb, W * 0.5, ease((t - tk - 0.3) / 1.6))
    else:
        x = W * 0.5
    a = fade(t, 0.2, 0.3) * (1 - fade(t, tf + 0.6, 0.6))
    f = key_on(f, x, y + 10 * math.sin(t * 2.0), a, ang=12 * math.sin(t * 1.3))
    return glow_on(f, cam, [((0.0, SL.COURT[3] + 3.0, 2.8), 3.0, 0.9 * op)], col=(1.0, 0.84, 0.52))


# ---------- 5: kubbe: 27,40 m çap, 50 m'yi aşan yükseklik ----------
def scene_dome(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(96, 92, p), lerp(170, 158, p), lerp(40, 44, p), (0, 0, 26), 46)
    sun, light = S8.light_day()
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, world(cam, kul=False), sun, 0.25)
    im = to_im(f)
    d = ImageDraw.Draw(im, 'RGBA')
    a = fade(t, 0.3, 0.5)
    (xa, ya), (xb, yb) = cam.proj(np.array([(0, -SL.R_MAIN, SL.Z_DRUM + 1.5), (0, SL.R_MAIN, SL.Z_DRUM + 1.5)], float))[0]
    if a > 0:
        for w_, c_ in ((12, (250, 242, 224)), (6, INK)):
            d.line([(xa, ya - 30), (xb, yb - 30)], fill=_a(c_, a), width=w_)
    ty = cue('s_dome', 'yuk', 3.3)
    b = fade(t, ty - 0.1, 0.5)
    items = []
    if b > 0:
        (x0, y0), (x1, y1) = cam.proj(np.array([(0.0, SL.BODY[2] - 10.0, 0.0), (0.0, SL.BODY[2] - 10.0, 50.5)], float))[0]
        s = ease((t - ty + 0.1) / 0.8)
        for w_, c_ in ((12, (250, 242, 224)), (6, INK)):
            d.line([(x0, y0), (x0 + (x1 - x0) * s, y0 + (y1 - y0) * s)], fill=_a(c_, b), width=w_)
        items.append((x0 - 100, (y0 + y1) / 2, '50+ m', b, 44))
    f = to_f(im)
    return tag_on(f, items)


# ---------- 6: on şerefe ----------
def scene_minarets(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(150, 144, p), lerp(240, 226, p), lerp(40, 46, p), (0, 30, 30), 46)
    sun, light = S8.light_day()
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, world(cam), sun, 0.25)
    pts = SL.balcony_points()
    gl, items = [], []
    for k, P in enumerate(pts):
        tk = 0.3 + 0.22 * k
        a = fade(t, tk, 0.2)
        if a > 0:
            gl.append((P, 2.4, 0.8 * a))
    f = glow_on(f, cam, gl, col=(1.0, 0.86, 0.5))
    n = sum(1 for k in range(len(pts)) if t > 0.3 + 0.22 * k)
    items.append((W / 2, H * 0.80, f'{n} şerefe', fade(t, 0.3, 0.2), 52))
    th = cue('s_minarets', 'halk', 2.7)
    items.append((W / 2, H * 0.86, 'halk arasında: onuncu Osmanlı padişahı', fade(t, th, 0.4), 34))
    return tag_on(f, items)


# ---------- 7: is odası (kesit, 2B) ----------
def scene_is(t, dur):
    im = to_im(S8._parch(441))
    d = ImageDraw.Draw(im, 'RGBA')
    cx, by, sc = W / 2, H * 0.62, 15.0
    # kesit: duvarlar, kubbe, girişin üstündeki oda (kuzey = sağ)
    d.line([(cx - 31 * sc, by), (cx + 31 * sc, by)], fill=INK + (255,), width=5)
    for sx in (-1, 1):
        d.line([(cx + sx * 31 * sc, by), (cx + sx * 31 * sc, by - 22 * sc)], fill=INK + (255,), width=6)
    pts = [(cx + x * sc, by - (34 + 13 * math.sqrt(max(0.0, 1 - (x / 13.7) ** 2))) * sc) for x in np.linspace(-13.7, 13.7, 40)]
    d.line(pts, fill=INK + (255,), width=6, joint='curve')
    for sx in (-1, 1):
        hp = [(cx + sx * (13.7 + x) * sc, by - (27 + 10 * math.sqrt(max(0.0, 1 - (x / 13.7) ** 2))) * sc) for x in np.linspace(0, 13.7, 20)]
        d.line(hp, fill=INK + (200,), width=4, joint='curve')
        d.line([(cx + sx * 13.7 * sc, by - 34 * sc), (cx + sx * 13.7 * sc, by - 27 * sc)], fill=INK + (200,), width=4)
    # giriş ve üstündeki oda (sağ duvarda)
    gx = cx + 31 * sc
    d.rectangle([gx - 6, by - 6 * sc, gx + 6, by], fill=(150, 98, 52, 255))
    rx0, ry0, rx1, ry1 = gx - 5.5 * sc, by - 15.5 * sc, gx - 0.5 * sc, by - 10.5 * sc
    to = cue('s_is', 'oda', 4.5)
    hl = fade(t, to - 0.3, 0.4)
    d.rectangle([rx0, ry0, rx1, ry1], fill=(int(lerp(236, 120, hl)), int(lerp(222, 110, hl)), int(lerp(190, 100, hl)), 255), outline=INK + (255,), width=4)
    # kandil halkası ve is akışı
    rng = np.random.default_rng(3)
    lamps = [(cx + x * sc, by - 9.5 * sc + 0.6 * sc * math.cos(x)) for x in np.linspace(-18, 18, 13)]
    for (x, y) in lamps:
        d.line([(x, y), (x, by - 30 * sc)], fill=(90, 70, 50, 90), width=1)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 210, 110, 255), outline=(150, 98, 52, 255))
    for k in range(160):
        ph = (t * 0.22 + k / 160) % 1.0
        x0, y0 = lamps[k % len(lamps)]
        # yukarı yüksel, sonra sağa (girişe) akıp odaya gir
        tx, ty = (rx0 + rx1) / 2, (ry0 + ry1) / 2
        mx, my = x0 + (tx - x0) * 0.3, by - 20 * sc
        if ph < 0.5:
            u = ph / 0.5
            x = x0 + (mx - x0) * u + rng.normal(0, 6); y = y0 + (my - y0) * u
        else:
            u = (ph - 0.5) / 0.5
            x = mx + (tx - mx) * u + rng.normal(0, 5); y = my + (ty - my) * u
        r = 3 + 5 * ph
        d.ellipse([x - r, y - r, x + r, y + r], fill=(70, 64, 62, int(110 * (1 - 0.6 * ph))))
    fnt = S1.ft('lora_sb', 36)
    for (txt, x, y) in (('kandiller', cx - 18 * sc, by - 7.5 * sc), ('giriş', gx - 40, by + 16)):
        tw = fnt.getlength(txt)
        d.text((x - tw / 2, y), txt, font=fnt, fill=BROWN + (255,))
    f = to_f(im)
    xc, yc = (rx0 + rx1) / 2, ry0 - 50
    f2 = S1.ft('lora_i', 30)
    im2 = to_im(f)
    d2 = ImageDraw.Draw(im2, 'RGBA')
    note = 'kesit, temsilî'
    tw = f2.getlength(note)
    d2.text((W / 2 - tw / 2, H * 0.88), note, font=f2, fill=_a(BROWN, 0.85))
    return tag_on(to_f(im2), [(xc - 40, yc, 'is odası', hl, 40)])


# ---------- 8: külliye ----------
def scene_kulliye(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(28, 20, p), lerp(320, 296, p), lerp(170, 160, p), (-6, 40, 0), 46)
    sun, light = S8.light_day()
    f = render(cam, S8.ist_bd('day').view(cam, SS), light, FOG_D, world(cam), sun, 0.2)
    c = TIM.get('cues', {}).get('s_kulliye', {})
    spots = [('medrese', SL.KULLIYE['medrese_d1'], c.get('medrese', 0.8)), ('şifâhane', SL.KULLIYE['sifahane'], c.get('sifa', 1.7)),
             ('imaret', SL.KULLIYE['imaret'], c.get('imaret', 2.8)), ('hamam', (SL.HAMAM[0] - 12, SL.HAMAM[1] - 9, SL.HAMAM[0] + 12, SL.HAMAM[1] + 9), c.get('hamam', 3.5)),
             ('dükkânlar', (-30.0, 98.0, 34.0, 104.0), c.get('dukkan', 4.0))]
    items = []
    for (txt, (x0, y0, x1, y1), t0) in spots:
        xy, z = cam.proj(np.array([((x0 + x1) / 2, (y0 + y1) / 2, 9.0)], float))
        if z[0] > 1:
            items.append((xy[0][0], xy[0][1] - 50, txt, fade(t, t0 - 0.1, 0.35), 36))
    return tag_on(f, items)


# ---------- 9: Sinan'ın türbesi ve sebili ----------
def scene_sinan(t, dur):
    p = ease(t / max(dur, 1e-6))
    sx, sy = SL.SINAN
    cam = S3.cam_at(lerp(150, 140, p), lerp(46, 38, p), lerp(15, 12, p), (sx, sy + 3.0, 2.0), 46)
    sun, light = S8.light_gold()
    f = render(cam, S8.ist_bd('gold').view(cam, SS), light, FOG_G, world(cam), sun, 0.25)
    xy, z = cam.proj(np.array([(sx, sy, 7.5), (sx - 1.0, sy + 6.0, 3.4)], float))
    ts = cue('s_sinan', 'sebil', 3.7)
    return tag_on(f, [(xy[1][0], xy[1][1] - 70, 'Mimar Sinan’ın türbesi', fade(t, 0.5, 0.4), 36), (xy[0][0], xy[0][1] - 40, 'sebil', fade(t, ts, 0.4), 34)])


# ---------- 10-11: Haliç'ten siluet; gece ----------
def scene_kalfa(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(8, 4, p), lerp(420, 395, p), lerp(22, 26, p), (0, 30, 34), 40)
    sun, light = S8.light_dusk()
    return render(cam, S8.ist_bd('dusk').view(cam, SS), light, FOG_DU, world(cam, lit=0.4), sun, 0.15)


def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(4, 0, p), lerp(400, 380, p), lerp(24, 28, p), (0, 30, 34), 40)
    sun, light = S8.light_night(((0.0, 0.0, 30.0), (0.5, 0.4, 0.24), 80.0))
    f = render(cam, S7.sky_img(S8.ist_bd('night'), cam, stars=0.8, t=t), light, FOG_N, world(cam, lit=1.0))
    gl = [(P, 2.2, 0.6) for P in SL.balcony_points()]
    return glow_on(f, cam, gl, col=(1.0, 0.86, 0.5))


SCENES = {'s_hook': scene_hook, 's_1550': scene_1550, 's_1557': scene_1557, 's_key': scene_key, 's_dome': scene_dome,
          's_minarets': scene_minarets, 's_is': scene_is, 's_kulliye': scene_kulliye, 's_sinan': scene_sinan, 's_kalfa': scene_kalfa,
          's_question': scene_question}
