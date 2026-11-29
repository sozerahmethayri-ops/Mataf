# Short 04 (Kubbetü's-Sahre: "Bir halifenin adı silindi, tarih kaldı") sahneleri; kendi motorumuzla.
# Kitâbe soyut çizilir (yazı taklidi yok); kişiler, Mi'rac ve şiddet çizilmez; güncel siyaset yok.
# Bilgiler: TDV İslâm Ansiklopedisi, "Kubbetü's-Sahre" (Nebi Bozkurt, 2002).
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
import scenes_v03 as S3  # noqa: E402
from sb.geo import Cam, Painter, Light, Obj, Face, nrm, bearing_dir, frame_uv, box  # noqa: E402
from sb import models as M  # noqa: E402
from sb import aqsa as AQ  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
V4 = os.path.join(S1.WORK, 'v04')
try:
    TIM = json.load(open(os.path.join(V4, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK = (72, 40, 18)
CREAM = (247, 238, 217)
BROWN = (150, 98, 52)
ROCK = AQ.ROCK
TOP = (ROCK[0], ROCK[1])


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _a(c, a):
    return tuple(int(v) for v in c[:3]) + (int(255 * max(0.0, min(1.0, a))),)


# ---------- Kubbetü's-Sahre: tepede alem ya da (Haçlı döneminde) haç ----------
def dome_rock(cam, top='alem', top_a=1.0, gold=1.0, cross_a=0.0):
    cx, cy = ROCK
    R = 26.0
    oct_ = [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    fs = []
    for i in range(8):
        a, b = oct_[i], oct_[(i + 1) % 8]
        o, u, v = frame_uv(a, b)
        fs.append(Face([(a[0], a[1], 4.0), (b[0], b[1], 4.0), (b[0], b[1], 15.5), (a[0], a[1], 15.5)], AQ.TILE_BLUE,
                       mat=(AQ.tile_fn(), o, u, v), inkw=0.8))
    fs.append(Face([(p[0], p[1], 15.5) for p in oct_], AQ.LEAD_A * 1.05, inkw=0.7))
    body = Obj(fs, closed=True, layer=2, anchor=(cx, cy, 10))
    col = AQ.GOLD_D * gold + AQ.LEAD_A * (1 - gold)
    drum = [M.cylinder(cam, (cx, cy, 0), 11.0, 15.5, 24.0, AQ.TILE_BLUE * 0.95, inkw=0.8),
            M.dome(cam, (cx, cy, 24.0), 11.2, col, hr=1.05, point=0.12)]
    objs = [body, Obj(drum, closed=False, sort=False, layer=3, anchor=(cx, cy, 25))]
    if top_a > 0.01:
        objs.append(Obj([M.cylinder(cam, (cx, cy, 0), 0.25, 35.5, 39.0, AQ.GOLD_D, inkw=0.4)], closed=False, layer=3.5, anchor=(cx, cy, 37)))
    if cross_a > 0.01:
        c = np.array([0.30, 0.24, 0.16])
        fs = box(cx - 0.22, cy - 0.22, 35.4, cx + 0.22, cy + 0.22, 41.0, c, alpha=cross_a, inkw=0.5)
        fs += box(cx - 1.4, cy - 0.2, 39.0, cx + 1.4, cy + 0.2, 39.45, c, alpha=cross_a, inkw=0.5)
        objs.append(Obj(fs, closed=True, layer=3.6, anchor=(cx, cy, 38)))
    return objs


def scene3d(cam, bd, sun, light, fog, top='alem', cross_a=0.0, top_a=1.0, extra=None):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([S3.ground()]), light)
    objs = S3.haram_env(cam, rock=False) + dome_rock(cam, top_a=top_a, cross_a=cross_a)
    pt.draw(pt.order(objs), light)
    f = S1.post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


def cam_dome(bearing, dist, height, tz=16.0, fov=44.0):
    return S3.cam_at(bearing, dist, height, (ROCK[0], ROCK[1], tz), fov)


# ---------- soyut mozaik kuşak (kitâbe): lâcivert zemin, altın süsleme; yazı taklidi yok ----------
FR_W, FR_H, TS = 4200, 760, 14            # kuşak tuvali, mozaik taşı (px)
NAME = (2280, 2940)                       # silinip yeniden döşenen bölüm (x aralığı)
DATE = (3420, 3720)                       # tarihin bulunduğu bölüm
_FR = {}


def _design(w, h):
    """Mozaiğin tasarımı (renk haritası): sarmaşık, gül madalyonlar, yapraklar, kenar şeritleri."""
    im = Image.new('RGB', (w, h), (22, 38, 98))
    d = ImageDraw.Draw(im)
    gold, gold2, turq, green = (214, 168, 70), (236, 196, 96), (64, 150, 150), (36, 96, 72)
    d.rectangle([0, 0, w, 70], fill=green)
    d.rectangle([0, h - 70, w, h], fill=green)
    for x in range(20, w, 56):
        d.ellipse([x - 12, 23, x + 12, 47], fill=gold2)
        d.ellipse([x - 12, h - 47, x + 12, h - 23], fill=gold2)
    mid = h / 2
    pts = [(x, mid + 150 * math.sin(x / 260.0)) for x in range(0, w + 10, 6)]
    d.line(pts, fill=gold, width=34, joint='curve')
    for k, x in enumerate(range(130, w, 260)):
        y = mid + 150 * math.sin(x / 260.0)
        ang = math.cos(x / 260.0)
        for s in (-1, 1):
            lx, ly = x + 70 * s, y - 95 * s * (1 if ang > 0 else -1)
            d.ellipse([lx - 46, ly - 22, lx + 46, ly + 22], fill=gold2 if k % 2 else gold)
        if k % 2 == 0:
            ry = mid - 190 if math.sin(x / 260.0) > 0 else mid + 190
            for r, c in ((98, gold), (76, turq), (54, gold2), (26, (180, 60, 60))):
                d.ellipse([x - r, ry - r, x + r, ry + r], fill=c)
    return im


def frieze():
    """Mozaik taşlarına ayrılmış kuşak: tuval, taş merkezleri, renkler."""
    if 'img' in _FR:
        return _FR
    des = np.asarray(_design(FR_W, FR_H), np.float32) / 255.0
    rng = np.random.default_rng(4)
    nx, ny = FR_W // TS, FR_H // TS
    xs = (np.arange(nx) * TS + TS / 2)[None, :].repeat(ny, 0)
    ys = (np.arange(ny) * TS + TS / 2)[:, None].repeat(nx, 1)
    jx, jy = rng.normal(0, 1.2, (ny, nx)), rng.normal(0, 1.2, (ny, nx))
    cols = des[np.clip(ys.astype(int), 0, FR_H - 1), np.clip(xs.astype(int), 0, FR_W - 1)]
    cols = np.clip(cols * (0.86 + 0.24 * rng.random((ny, nx, 1))), 0, 1)
    plaster = np.array([0.80, 0.74, 0.62])

    def make():
        im = Image.new('RGB', (FR_W, FR_H), tuple(int(v * 255) for v in plaster * 0.7))
        d = ImageDraw.Draw(im)
        for j in range(ny):
            for i in range(nx):
                x, y = xs[j, i] + jx[j, i], ys[j, i] + jy[j, i]
                c = tuple(int(v * 255) for v in cols[j, i])
                d.rectangle([x - TS / 2 + 1.5, y - TS / 2 + 1.5, x + TS / 2 - 1.5, y + TS / 2 - 1.5], fill=c)
        return im
    _FR['img'] = S1.cached_img('v04_frieze', make)
    _FR.update(xs=xs + jx, ys=ys + jy, cols=cols, plaster=plaster)
    # silinen bölümün taşları: sıra (rastgele), yeni renk (biraz daha açık ve sarımsı)
    m = (xs >= NAME[0]) & (xs < NAME[1])
    idx = np.argwhere(m)
    _FR['seg'] = idx
    _FR['order'] = rng.random(len(idx))
    newc = cols[m] * np.array([1.08, 1.04, 0.92]) + np.array([0.03, 0.02, 0.0])
    _FR['newc'] = np.clip(newc, 0, 1)
    return _FR


def frieze_view(t, x_c, scale, erase, refill, date_glow, band_y=H * 0.5, label=None):
    """Kuşağın x_c merkezli görünümü. erase/refill: (başlangıç, bitiş) sn; date_glow: 0..1."""
    F = frieze()
    img = F['img']
    bw = W / scale
    x0 = x_c - bw / 2
    bh = FR_H * scale
    top = band_y - bh / 2
    # duvar: koyu taş, üst ve altta kemer gölgesi
    c = np.ones((H, W, 3), np.float32) * np.array([0.30, 0.26, 0.22], np.float32)
    st = PT.fbm(H // 4, W // 4, [(60, .5), (20, .3), (8, .2)], 9)
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    c *= (0.85 + 0.25 * st)[..., None]
    base = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
    band = img.crop((int(x0), 0, int(x0 + bw), FR_H)).resize((W, int(bh)), Image.BICUBIC)
    base.paste(band, (0, int(top)))
    d = ImageDraw.Draw(base, 'RGBA')
    for yb, sgn in ((top, -1), (top + bh, 1)):
        for k, (hh, col) in enumerate(((26, (214, 200, 176)), (12, (150, 132, 110)), (18, (226, 214, 192)))):
            off = sum((26, 12, 18)[:k])
            y0 = yb + sgn * off
            y1 = yb + sgn * (off + hh)
            d.rectangle([0, min(y0, y1), W, max(y0, y1)], fill=col + (255,))
        d.line([(0, yb + sgn * 56), (W, yb + sgn * 56)], fill=(90, 70, 52, 255), width=3)
    # silinen ve yeniden döşenen taşlar
    if erase is not None and t >= erase[0]:
        e0, e1 = erase
        r0, r1 = refill
        seg, order = F['seg'], F['order']
        sx0 = (NAME[0] - x0) * scale
        sx1 = (NAME[1] - x0) * scale
        if sx1 > 0 and sx0 < W:
            pl = tuple(int(v * 255) for v in F['plaster'])
            d.rectangle([sx0, top, sx1, top + bh], fill=pl + (255,))
            ts = TS * scale
            for n, (j, i) in enumerate(seg):
                x = (F['xs'][j, i] - x0) * scale
                y = top + F['ys'][j, i] * scale
                te = e0 + order[n] * (e1 - e0)
                tr = r0 + order[n] * (r1 - r0)
                if t < te:
                    col = F['cols'][j, i]
                    a, dy = 1.0, 0.0
                elif t < tr:
                    dt = t - te
                    a = max(0.0, 1 - dt / 0.5)
                    if a <= 0:
                        continue
                    col = F['cols'][j, i]
                    dy = 900 * dt * dt
                else:
                    col = F['newc'][n]
                    a = min(1.0, (t - tr) / 0.25)
                    dy = 0.0
                h2 = ts / 2 - 1.2 * scale
                d.rectangle([x - h2, y - h2 + dy, x + h2, y + h2 + dy], fill=tuple(int(v * 255) for v in col) + (int(255 * a),))
    # tarih bölümü: ışık
    if date_glow > 0:
        dx0, dx1 = (DATE[0] - x0) * scale, (DATE[1] - x0) * scale
        pulse = 0.75 + 0.25 * math.sin(t * 5)
        d.rounded_rectangle([dx0, top, dx1, top + bh], radius=20, fill=(255, 220, 140, int(46 * date_glow)))
        for k in range(4):
            g = 4 + k * 12
            d.rounded_rectangle([dx0 - g, top - g, dx1 + g, top + bh + g], radius=24,
                                outline=(255, 214, 120, int(235 * date_glow * pulse / (k + 1))), width=10 if k == 0 else 6)
    f = np.asarray(base, np.float32) / 255.0
    # kenar kararması
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2
    f *= (1 - 0.35 * np.clip(v - 0.2, 0, 1))[..., None]
    return f, (lambda bx: (bx - x0) * scale), top, bh


def tag_on(f, items):
    """Krem etiketler: (x, y, metin, alfa, boy)."""
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (x, y, txt, a, size) in items:
        if a <= 0.01:
            continue
        fnt = S1.ft('lora_sb', size)
        tw = fnt.getlength(txt)
        d.rounded_rectangle([x - tw / 2 - 18, y - size * 0.75, x + tw / 2 + 18, y + size * 0.75], radius=16,
                            fill=_a(CREAM, 0.92 * a), outline=_a(BROWN, 0.85 * a), width=3)
        d.text((x - tw / 2, y - size * 0.62), txt, font=fnt, fill=_a(INK, a))
    im.alpha_composite(lay)
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


# ---------- 1: kanca: kuşakta bir bölüm silinip yeniden döşenir, tarih kalır ----------
def scene_hook(t, dur):
    x_c = lerp(2610, 3570, ease((t - 3.4) / 1.6))
    f, X, top, bh = frieze_view(t, x_c, 0.92, (0.3, 1.7), (1.9, 3.1), fade(t, 4.2, 0.5), band_y=H * 0.52)
    return tag_on(f, [(W * 0.5, top + bh + 120, 'kitâbe soyut çizildi', fade(t, 0.6, 0.4) * 0.9 * (1 - fade(t, 4.4, 0.3)), 30),
                      (W * 0.5, top + bh + 120, 'tarih: hicrî 72', fade(t, 4.6, 0.4), 40)])


# ---------- 2 ve 8: kubbe, altın saat ----------
def scene_overview(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_dome(lerp(150, 175, p), lerp(118, 100, p), lerp(34, 28, p))
    sun, light = S3.light_golden()
    return scene3d(cam, S3.golden_bd(), sun, light, (np.array([0.98, 0.88, 0.72]), (140.0, 700.0)))


def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_dome(lerp(205, 215, p), lerp(150, 165, p), lerp(46, 52, p), tz=14.0)
    sun, light = S3.light_golden()
    return scene3d(cam, S3.golden_bd(), sun, light, (np.array([0.98, 0.88, 0.72]), (160.0, 800.0)))


# ---------- 3: plan: kaya, dört pâye, on iki sütun; kesit: kubbe ----------
def scene_plan(t, dur):
    c = S1.cached_arr('v04_parch', lambda: _parch())
    im = Image.fromarray((c * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    PY = 0.33                                   # planın merkezi (ekran yüksekliğinin oranı)
    cx, cy = W, H * 2 * PY
    a1 = fade(t, 0.1, 0.5)
    ink = INK

    def octa(R, rot=math.pi / 8):
        return [(cx + R * math.cos(rot + k * math.pi / 4), cy + R * math.sin(rot + k * math.pi / 4)) for k in range(8)]
    # dış sekizgen duvar ve orta sekizgen revak
    o = octa(820)
    fr = ease((t - 0.1) / 1.4)
    n = max(2, int(9 * fr))
    d.line((o + o[:1])[:n], fill=_a(ink, a1), width=26, joint='curve')
    mo = octa(590)
    if fr >= 1:
        d.line(mo + mo[:1], fill=_a((120, 90, 60), a1 * 0.8), width=8, joint='curve')
    # kaya
    rng = np.random.default_rng(7)
    ra = fade(t, 0.9, 0.5)
    pts = [(cx + 250 * (0.82 + 0.18 * rng.random()) * math.cos(k * 2 * math.pi / 24), cy + 200 * (0.82 + 0.18 * rng.random()) * math.sin(k * 2 * math.pi / 24))
           for k in range(24)]
    d.polygon(pts, fill=_a((150, 126, 100), ra), outline=_a(ink, ra), width=6)
    # dört pâye ve on iki sütun
    ka = cue('s_plan', 'paye', 1.6)
    for k in range(16):
        ang = math.pi / 4 + k * 2 * math.pi / 16
        x, y = cx + 360 * math.cos(ang), cy + 360 * math.sin(ang)
        b = fade(t, ka + k * 0.06, 0.25)
        if b <= 0.01:
            continue
        if k % 4 == 0:
            d.rectangle([x - 34, y - 34, x + 34, y + 34], fill=_a((70, 52, 36), b), outline=_a(ink, b), width=5)
        else:
            d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=_a((246, 240, 228), b), outline=_a(ink, b), width=5)
    im.alpha_composite(lay.reduce(2))
    f = np.asarray(im.convert('RGB'), np.float32) / 255.0
    items = [(W * 0.5, H * PY, 'kaya (sahre)', ra, 34),
             (W * 0.5, H * PY + 290, '4 pâye · 12 sütun', fade(t, ka + 0.6, 0.4), 40)]
    # kesit: kubbe çapı ve yükseklik
    kd = cue('s_plan', 'kubbe', 3.6)
    b = fade(t, kd, 0.5)
    if b > 0:
        im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        bx, by, s = W * 0.5, H * 0.86, 11.0
        col = _a(ink, b)
        d.rectangle([bx - 26 * s, by - 11.5 * s, bx + 26 * s, by], outline=col, width=5, fill=_a((214, 220, 232), b))
        d.rectangle([bx - 11 * s, by - 20 * s, bx + 11 * s, by - 11.5 * s], outline=col, width=5, fill=_a((180, 200, 222), b))
        d.pieslice([bx - 11.2 * s, by - 20 * s - 11.8 * s, bx + 11.2 * s, by - 20 * s + 11.8 * s], 180, 360, outline=col, width=5,
                   fill=_a((214, 168, 70), b))
        d.line([(bx, by - 31.8 * s), (bx, by - 35.3 * s)], fill=col, width=5)
        d.line([(bx - 11.2 * s, by - 20 * s - 40), (bx + 11.2 * s, by - 20 * s - 40)], fill=_a((150, 46, 32), b), width=4)
        d.line([(bx + 30 * s, by), (bx + 30 * s, by - 35.3 * s)], fill=_a((150, 46, 32), b), width=4)
        im.alpha_composite(lay)
        f = np.asarray(im.convert('RGB'), np.float32) / 255.0
        items += [(bx - 11.2 * s - 170, by - 26 * s, 'kubbe çapı ≈ 20 m', b, 32), (bx + 30 * s - 10, by - 35.3 * s - 40, '35 m', b, 32)]
    return tag_on(f, items)


def _parch():
    c = np.ones((H, W, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(H, W, [(400, .5), (150, .3), (60, .2)], 63)
    return c * (0.95 + 0.08 * st)[..., None]


# ---------- 4: kuşak: 126 m; Me'mûn adı değiştirir, tarih kalır ----------
def scene_frieze(t, dur):
    tm = cue('s_frieze', 'memun', 3.0)
    tt = cue('s_frieze', 'tarih', 6.5)
    pan = ease(t / max(tm, 0.5))
    x_c = lerp(900, 2610, pan) if t < tt else lerp(2610, 3300, ease((t - tt) / 1.4))
    sc = lerp(0.5, 0.9, ease(t / max(tm, 0.5)))
    f, X, top, bh = frieze_view(t, x_c, sc, (tm + 0.3, tm + 2.0), (tm + 2.4, tm + 3.8), fade(t, tt, 0.5))
    items = [(W * 0.5, top - 120, 'mozaik yazı kuşağı · 126 m', fade(t, 0.3, 0.4) * (1 - fade(t, tm, 0.4)), 38),
             (W * 0.5, top + bh + 120, 'Abdülmelik adı silindi, yerine Me’mûn', fade(t, tm + 0.6, 0.4) * (1 - fade(t, tt, 0.4)), 32),
             (W * 0.5, top + bh + 120, 'tarih kaldı: hicrî 72 (691)', fade(t, tt + 0.4, 0.4), 38)]
    return tag_on(f, items)


# ---------- 5: Haçlılar kubbeye haç diker; 1187'de Selâhaddîn kaldırır ----------
def scene_crusade(t, dur):
    p = ease(t / max(dur, 1e-6))
    ts = cue('s_crusade', 'selahaddin', dur * 0.5)
    k = ease((t - ts) / 1.5)
    cam = cam_dome(lerp(120, 132, p), lerp(96, 86, p), lerp(26, 24, p), tz=20.0)
    bd = S3.dusk_bd() if k < 0.5 else S3.dawn_bd()
    sun = nrm((0.8, -0.3, 0.35))
    light = Light(sun=sun, sun_col=np.array([0.95, 0.62, 0.50]) * (1 - k) + np.array([1.2, 0.95, 0.72]) * k,
                  sky=np.array([0.34, 0.32, 0.44]) * (1 - k) + np.array([0.46, 0.46, 0.56]) * k,
                  gnd=np.array([0.30, 0.26, 0.26]) * (1 - k) + np.array([0.44, 0.38, 0.32]) * k)
    fog = (np.array([0.62, 0.50, 0.52]) * (1 - k) + np.array([0.96, 0.88, 0.80]) * k, (140.0, 700.0))
    return scene3d(cam, bd, sun, light, fog, cross_a=1 - k, top_a=k)


# ---------- 6: 1448: güvercin tutmak isteyen çocuklar yangına yol açtı (çocuklar çizilmez) ----------
BIRDS = [(np.random.default_rng(50 + i).uniform(-1, 1), np.random.default_rng(80 + i).uniform(0.5, 1.4),
          np.random.default_rng(90 + i).uniform(0, 6.28)) for i in range(16)]


def scene_fire(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = cam_dome(lerp(140, 150, p), lerp(80, 72, p), lerp(22, 20, p), tz=24.0)
    sun = nrm((0.2, -0.6, 0.5))
    light = Light(sun=sun, sun_col=(0.20, 0.20, 0.30), sky=(0.16, 0.18, 0.26), gnd=(0.06, 0.06, 0.07))
    fl = 0.7 + 0.3 * math.sin(t * 9) * math.sin(t * 5.3)
    lead = fade(t, cue('s_fire', 'kursun', dur * 0.6), 1.2)

    def fx(f):
        xy, z = cam.proj(np.array([[ROCK[0], ROCK[1], 33.0]]))
        x, y = xy[0]
        a = (1 - lead) * fl
        g = PT.glow(W, H, [(x, y, a), (x - 40, y + 60, a * 0.7), (x + 50, y + 40, a * 0.6)], 170)
        f = f + g[..., None] * np.array([1.0, 0.55, 0.18]) * 0.9
        im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        rng = np.random.default_rng(int(t * 12))
        for i in range(26):
            if a <= 0.05:
                break
            ox = rng.normal(0, 70)
            hgt = rng.uniform(60, 190) * a
            d.polygon([(x + ox - 22, y + 40), (x + ox + 22, y + 40), (x + ox + rng.normal(0, 10), y + 40 - hgt)],
                      fill=(255, int(rng.uniform(120, 200)), 40, int(170 * a)))
        # duman
        for i in range(10):
            ph = (t * 0.18 + i / 10) % 1.0
            r = 40 + ph * 220
            d.ellipse([x - r + ph * 120, y - 120 - ph * 700 - r, x + r + ph * 120, y - 120 - ph * 700 + r],
                      fill=(40, 36, 40, int(110 * (1 - ph) * max(0.15, 1 - lead))))
        # güvercinler: kubbeden uzaklaşır
        for (dx, sp, ph) in BIRDS:
            tb = (t * 0.35 * sp + ph / 6.28) % 1.0
            bx = x + dx * 520 * tb
            by = y - 60 - 900 * tb * sp
            fl2 = math.sin(t * 14 + ph) * 14
            d.line([(bx - 22, by + fl2), (bx, by), (bx + 22, by + fl2)], fill=(235, 232, 224, int(230 * (1 - tb))), width=5)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
        return np.asarray(im.convert('RGB'), np.float32) / 255.0
    return scene3d(cam, S1.storm_backdrop(), sun, light, (np.array([0.10, 0.10, 0.14]), (120.0, 500.0)), extra=fx)


# ---------- 7: Kanûnî: yıpranan dış mozaiklerin yerine çini ----------
def _tile_panel(w, h, seed):
    im = Image.new('RGB', (w, h), (230, 236, 238))
    d = ImageDraw.Draw(im)
    s = 34
    for j in range(0, h, s):
        for i in range(0, w, s):
            k = ((i // s) + (j // s)) % 4
            col = [(32, 84, 150), (52, 140, 170), (236, 240, 242), (32, 84, 150)][k]
            d.rectangle([i, j, i + s - 2, j + s - 2], fill=col)
            if k == 2:
                d.ellipse([i + 7, j + 7, i + s - 9, j + s - 9], fill=(40, 120, 160))
    return im


def _mosaic_worn(w, h, seed):
    rng = np.random.default_rng(seed)
    a = np.ones((h, w, 3), np.float32) * np.array([0.55, 0.58, 0.40])
    a *= (0.75 + 0.35 * rng.random((h, w, 1)))
    holes = PT.fbm(h, w, [(40, .6), (12, .4)], seed) > 0.58
    a[holes] = np.array([0.62, 0.56, 0.46])
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def scene_tiles(t, dur):
    p = ease(t / max(dur, 1e-6))
    W2 = 1000
    base = Image.new('RGB', (W, H), (196, 180, 156))
    d = ImageDraw.Draw(base)
    x0 = (W - W2) / 2
    top, mid, bot = H * 0.18, H * 0.60, H * 0.86
    # mermer alt kısım
    mar = np.ones((int(bot - mid), W2, 3), np.float32) * np.array([0.90, 0.88, 0.84])
    mar *= (0.9 + 0.1 * PT.fbm(int(bot - mid), W2, [(80, .5), (25, .5)], 3))[..., None]
    base.paste(Image.fromarray((mar * 255).astype(np.uint8)), (int(x0), int(mid)))
    # üst: yedi kemerli panel; köşedekiler sağır, ötekilerde pencere
    pw = W2 / 7
    tl = cue('s_tiles', 'cini', 0.8)
    for k in range(7):
        px0 = x0 + k * pw + 8
        px1 = x0 + (k + 1) * pw - 8
        old = _mosaic_worn(int(px1 - px0), int(mid - top - 20), 10 + k)
        new = _tile_panel(int(px1 - px0), int(mid - top - 20), 20 + k)
        a = ease((t - tl - k * 0.45) / 0.7)
        pan = Image.blend(old, new, a)
        m = Image.new('L', pan.size, 0)
        dm = ImageDraw.Draw(m)
        w_, h_ = pan.size
        dm.rectangle([0, w_ / 2, w_, h_], fill=255)
        dm.pieslice([0, 0, w_, w_], 180, 360, fill=255)
        base.paste(pan, (int(px0), int(top + 10)), m)
        if 0 < k < 6:
            wx, wy = px0 + (px1 - px0) / 2, top + 10 + w_ * 0.7
            d.rounded_rectangle([wx - 26, wy - 60, wx + 26, wy + 60], radius=26, fill=(60, 70, 86), outline=(40, 30, 24), width=3)
        d.rectangle([px0, top + 10, px1, mid - 10], outline=(70, 52, 36), width=3)
    # siperlik (soyut desenli şerit)
    d.rectangle([x0, top - 70, x0 + W2, top], fill=(30, 60, 110))
    for i in range(int(x0) + 10, int(x0 + W2), 40):
        d.ellipse([i, top - 48, i + 26, top - 22], fill=(236, 240, 242))
    f = np.asarray(base, np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2
    f *= (1 - 0.3 * np.clip(v - 0.2, 0, 1))[..., None]
    sc = 1.0 + 0.06 * p
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
    im = im.resize((int(W * sc), int(H * sc)), Image.BICUBIC).crop((int((W * sc - W) / 2), int((H * sc - H) / 2), int((W * sc - W) / 2) + W, int((H * sc - H) / 2) + H))
    f = np.asarray(im, np.float32) / 255.0
    return tag_on(f, [(W * 0.5, H * 0.12, 'yıpranan mozaik → çini', 0.0, 34),
                      (W * 0.5, bot + 70, 'mermer kaplama · 4,44 m', fade(t, 0.5, 0.4), 30)])


SCENES = {'s_hook': scene_hook, 's_overview': scene_overview, 's_plan': scene_plan, 's_frieze': scene_frieze,
          's_crusade': scene_crusade, 's_fire': scene_fire, 's_tiles': scene_tiles, 's_question': scene_question}
