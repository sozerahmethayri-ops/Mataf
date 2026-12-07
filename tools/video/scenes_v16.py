# 16 Bursa Ulu Camii Short: sahneler (hepsi kodla çizilir; çizimler temsilî).
# Kişi çizilmez (Yıldırım Bayezid, mimarlar, hattatlar, cemaat yok). Ayaklardaki levhalar soyut: yazı ve yazı taklidi yok.
# Kündekârî yakın çekimi geometrik geçmeden ibaret (yıldız ve sekizgen parçalar).
# Bilgi: TDV İslâm Ansiklopedisi "Ulucami" (Bursa Ulucamii), "Bayezid I", "Bursa", "Kündekârî".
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
from sb.geo import Cam, Light, Painter, nrm  # noqa: E402
from sb import bursa as BU  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
Z = SS
ease, lerp = S1.ease, S1.lerp
V16 = os.path.join(S1.WORK, 'v16')
try:
    TIM = json.load(open(os.path.join(V16, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
_a, tag_on, glow_on, to_im, to_f = S6._a, S6.tag_on, S6.glow_on, S6.to_im, S6.to_f
CREAM, BROWN, INK = S6.CREAM, S6.BROWN, S6.INK
line_glow = S12.line_glow
rays_on, scr, ring_glow, rect_glow = S15.rays_on, S15.scr, S15.ring_glow, S15.rect_glow
sun_vec = S15.sun_vec
WARM = (1.0, 0.82, 0.50)

FOG_DAY = (np.array([0.90, 0.91, 0.88]), (320.0, 1500.0))
FOG_MORN = (np.array([0.95, 0.91, 0.84]), (300.0, 1400.0))
FOG_GOLD = (np.array([0.98, 0.88, 0.74]), (260.0, 1300.0))
FOG_DUSK = (np.array([0.70, 0.56, 0.56]), (220.0, 1000.0))
FOG_NIGHT = (np.array([0.16, 0.18, 0.26]), (200.0, 900.0))
FOG_HIGH = (np.array([0.92, 0.92, 0.88]), (900.0, 3400.0))
FOG_IN = (np.array([0.34, 0.28, 0.22]), (16.0, 90.0))
GROUND = BU.ground()


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _cl(x):
    return max(0.0, min(1.0, x))


# ---------- gökyüzü: güneyde Uludağ (karlı doruk, ormanlı yamaçlar) ----------
def _bur_paint(Wb, Hb, hy, stops, cloud, mtn, sun, seed, mountain=True, stars=False):
    c = PT.sky_gradient(Hb, Wb, stops)
    if stars:
        r = np.random.default_rng(seed + 77)
        for _ in range(900):
            x, y = int(r.integers(0, Wb)), int(r.integers(0, int(hy * 0.92)))
            b = float(r.uniform(0.35, 0.95))
            c[y, x] = np.clip(c[y, x] + b * np.array([0.9, 0.92, 1.0]), 0, 1)
    if sun is not None:
        sx, sy, scol = sun
        yy, xx = np.mgrid[0:Hb, 0:Wb]
        rr = np.sqrt((xx - sx * Wb) ** 2 + (yy - sy * Hb) ** 2)
        c += np.exp(-rr / 260.0)[..., None] * np.asarray(scol) * 0.55
        c += np.clip(1 - rr / 38.0, 0, 1)[..., None] * np.asarray(scol) * 0.9
    if cloud is not None:
        cov, ccol, dens = cloud
        m = PT.cloud_mask(Hb, Wb, seed + 21, cover=cov, scale=1.0)
        yy = np.linspace(0, 1, Hb)[:, None]
        m = m * PT.smoothstep(0.58, 0.25, yy)
        PT.over(c, m * dens, ccol, 1.0)
    far, base, top, snow, haze = mtn
    r1 = PT.ridge_mask(Hb, Wb, hy + 14, 24, seed + 5, rough=0.2, peaks=0.9)
    PT.wash(c, r1, far, density=0.75, edge=0.35, seed=seed + 3)
    if mountain:
        x = np.arange(Wb, dtype=np.float32)
        xc = Wb * 0.5
        env = 0.26 + 0.74 * np.exp(-((x - xc) / (Wb * 0.30)) ** 2)
        rng = np.random.default_rng(seed)
        det = np.zeros(Wb, np.float32)
        for (f, a) in ((2.2, 0.10), (5.3, 0.06), (13.0, 0.03), (31.0, 0.012)):
            ph = rng.random() * 6.28
            det += a * np.sin(2 * np.pi * f * x / Wb + ph + 0.5 * np.sin(2 * np.pi * f * 0.31 * x / Wb + ph * 1.3))
        A = Hb * 0.095
        prof = np.clip(env + det, 0.05, 1.2)
        top_y = hy + 6 - A * prof
        yy = np.arange(Hb, dtype=np.float32)[:, None]
        m = np.clip(yy - top_y[None, :] + 0.5, 0, 1).astype(np.float32)
        hgt = np.clip((hy + 6 - yy) / (A * np.maximum(prof, 0.2)[None, :]), 0, 1)
        M = np.asarray(base, np.float32)[None, None, :] * (1 - hgt[..., None]) + np.asarray(top, np.float32)[None, None, :] * hgt[..., None]
        nb = PT.noise(Hb, Wb, 60, seed + 9)
        M = M * (0.95 + 0.08 * nb)[..., None]
        PT.over(c, m, (0, 0, 0), 1.0)
        c += M * m[..., None]
        # kar: doruk çizgisinin hemen altı, yalnız yüksek kısımlarda (yumuşak kenar)
        depth = yy - top_y[None, :]
        sd = A * 0.16 * np.clip((prof - 0.6) / 0.4, 0, 1)[None, :]
        nn = PT.noise(Hb, Wb, 26, seed + 11)
        sn = np.clip((sd * (0.7 + 0.6 * nn) - depth) / 6.0, 0, 1) * m
        PT.over(c, sn.astype(np.float32) * 0.85, snow, 1.0)
        # tabanda şehir pusu
        hz = np.clip(1 - hgt / 0.35, 0, 1) * m
        PT.over(c, hz * 0.55, haze, 1.0)
    return c


_BDS = {
    'day': ([(0, (0.42, 0.58, 0.80)), (0.4, (0.70, 0.79, 0.88)), (0.53, (0.92, 0.92, 0.88)), (0.56, (0.93, 0.92, 0.88)), (1, (0.60, 0.58, 0.48))],
            (0.16, (0.99, 0.98, 0.96), 0.4), ((0.72, 0.76, 0.74), (0.38, 0.48, 0.38), (0.62, 0.68, 0.70), (0.96, 0.97, 0.99), (0.86, 0.88, 0.86)),
            None, 1601),
    'morning': ([(0, (0.44, 0.56, 0.78)), (0.38, (0.78, 0.80, 0.86)), (0.52, (0.99, 0.92, 0.80)), (0.56, (0.99, 0.92, 0.82)), (1, (0.62, 0.56, 0.46))],
                (0.15, (1.0, 0.96, 0.92), 0.34), ((0.76, 0.76, 0.74), (0.40, 0.48, 0.38), (0.66, 0.68, 0.72), (0.98, 0.96, 0.94), (0.92, 0.88, 0.82)),
                None, 1603),
    'gold': ([(0, (0.40, 0.48, 0.70)), (0.36, (0.84, 0.72, 0.64)), (0.5, (0.99, 0.82, 0.58)), (0.56, (1.0, 0.86, 0.62)), (1, (0.56, 0.46, 0.34))],
             (0.15, (1.0, 0.86, 0.74), 0.3), ((0.84, 0.70, 0.58), (0.46, 0.44, 0.32), (0.76, 0.62, 0.56), (1.0, 0.90, 0.80), (0.96, 0.82, 0.66)),
             None, 1605),
    'dusk': ([(0, (0.18, 0.22, 0.42)), (0.32, (0.44, 0.36, 0.54)), (0.5, (0.92, 0.58, 0.44)), (0.56, (0.98, 0.70, 0.50)), (1, (0.30, 0.26, 0.26))],
             (0.16, (0.90, 0.58, 0.56), 0.36), ((0.60, 0.46, 0.50), (0.26, 0.24, 0.28), (0.46, 0.40, 0.50), (0.86, 0.74, 0.80), (0.76, 0.56, 0.52)),
             None, 1607),
    'night': ([(0, (0.05, 0.07, 0.16)), (0.38, (0.10, 0.13, 0.26)), (0.53, (0.24, 0.24, 0.36)), (0.56, (0.28, 0.26, 0.34)), (1, (0.10, 0.09, 0.10))],
              None, ((0.16, 0.18, 0.26), (0.08, 0.10, 0.14), (0.16, 0.18, 0.26), (0.62, 0.66, 0.78), (0.26, 0.24, 0.28)), None, 1609),
}
_CBD = {}


def bur_bd(kind, mountain=True, yaw0=math.pi):
    key = f'{kind}_{int(mountain)}_{yaw0:.2f}'
    if key not in _CBD:
        stops, cloud, mtn, sun, seed = _BDS[kind]
        Wb, Hb = int(W * 2.4), int(H * 2.2)
        hy = int(Hb * 0.56)
        c = S1.cached_arr(f'bd_bur2_{kind}_{int(mountain)}',
                          lambda: _bur_paint(Wb, Hb, hy, stops, cloud, mtn, sun, seed, mountain=mountain, stars=(kind == 'night')))
        _CBD[key] = PT.Backdrop(c, hy, yaw0)
    return _CBD[key]


def light_day(b=110, e=50):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.10, 1.0, 0.88), sky=(0.44, 0.48, 0.58), gnd=(0.40, 0.38, 0.32))


def light_morning(b=95, e=26):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.16, 1.0, 0.82), sky=(0.46, 0.48, 0.58), gnd=(0.42, 0.38, 0.31))


def light_gold(b=285, e=16):
    sun = sun_vec(b, e)
    return sun, Light(sun=sun, sun_col=(1.22, 0.94, 0.66), sky=(0.42, 0.44, 0.54), gnd=(0.42, 0.36, 0.29))


def light_dusk(b=290, e=6, lit=0.0):
    sun = sun_vec(b, e)
    pts = []
    if lit > 0:
        pts.append(((0.0, 30.0, 6.0), (0.55 * lit, 0.42 * lit, 0.24 * lit), 40.0))
    return sun, Light(sun=sun, sun_col=(1.0, 0.64, 0.46), sky=(0.34, 0.33, 0.46), gnd=(0.30, 0.25, 0.24), points=pts)


def light_night(lit=1.0):
    sun = nrm((0.3, -0.4, 0.8))
    pts = [((0.0, 34.0, 5.0), (0.70 * lit, 0.52 * lit, 0.28 * lit), 36.0), ((0.0, -34.0, 6.0), (0.30 * lit, 0.22 * lit, 0.12 * lit), 30.0)]
    return sun, Light(sun=sun, sun_col=(0.22, 0.25, 0.36), sky=(0.20, 0.22, 0.32), gnd=(0.12, 0.10, 0.10), points=pts)


def in_light(points=(), warm=1.0):
    """İç mekân: tepedeki açıklıktan ve pencerelerden gelen ışık; kandiller."""
    sc = np.array([0.80, 0.74, 0.62]) * warm
    return Light(sun=nrm((0.15, -0.25, 0.95)), sun_col=tuple(sc), sky=(0.46, 0.42, 0.36), gnd=(0.30, 0.25, 0.20), points=list(points))


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0, k=0.0):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    pt.draw(pt.order([GROUND]), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def in_render(cam, objs, light, fog=FOG_IN, bg=(0.20, 0.16, 0.12)):
    pt = Painter(cam, ss=SS, bg=bg, ink_a=0.55)
    pt.fog = fog
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def world(cam, far=650.0, near=0.0, avoid=None, lit=0.0, kul=True, **kw):
    objs = BU.mosque(cam, lit=lit, **kw) + BU.city(cam, far=far, near=near, avoid=avoid, lit=lit)
    if kul:
        objs += BU.kulliye(cam, lit=lit)
    return objs


def beam_on(f, cam, top, bot, r_top, r_bot, a, n=12, col=(1.0, 0.95, 0.80)):
    """Tepedeki açıklıktan inen yumuşak ışık sütunu (ekran karışımlı ışık lekeleri)."""
    if a <= 0.01:
        return f
    items = []
    for k in range(n):
        s = (k + 0.5) / n
        p = tuple(np.asarray(top) * (1 - s) + np.asarray(bot) * s)
        items.append((p, r_top * (1 - s) + r_bot * s, a * (0.30 + 0.25 * (1 - s))))
    return glow_on(f, cam, items, col=col)


def dust_on(f, cam, items, col=(0.74, 0.66, 0.56)):
    """Toz bulutu: dünya noktalarında yarı saydam kahverengi lekeler (alfa karışımı)."""
    col = np.asarray(col, np.float32)
    out = f.copy()
    for (p, r, a) in items:
        if a <= 0.01:
            continue
        xy, z = cam.proj(np.array([p, (p[0] + r, p[1], p[2])], float))
        if z[0] < 0.5:
            continue
        x, y = xy[0]
        rp = max(6.0, float(np.hypot(*(xy[1] - xy[0]))))
        R = int(rp * 2.2)
        x0, x1 = max(0, int(x - R)), min(W, int(x + R))
        y0, y1 = max(0, int(y - R)), min(H, int(y + R))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        g = a * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (rp * 0.8) ** 2))
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - g[..., None]) + col[None, None] * g[..., None]
    return out


TITLE_AVOID = None


# ---------- 1: kanca: havuz ve tepesi açık kubbe (içeriden) ----------
def s_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cx, cy = BU.POOL
    tk = cue('s_hook', 'kubbe', 2.6)
    q = ease((t - (tk - 1.2)) / 2.2)
    pos = np.array([cx + lerp(1.4, 1.0, p), cy - lerp(13.0, 10.6, p), lerp(1.7, 1.5, p)])
    tgt = (cx + lerp(0.0, 0.3, q), cy + lerp(0.0, 0.6, q), lerp(1.2, 20.0, q))
    cam = Cam(pos, tgt, lerp(58, 66, q), W, H)
    ta = cue('s_hook', 'acik', 3.4)
    gb = 0.55 + 0.45 * fade(t, ta - 0.3, 0.5)
    pts = [((cx, cy, 19.0), (0.5 * gb, 0.46 * gb, 0.38 * gb), 11.0), ((cx, cy, 3.0), (0.30, 0.26, 0.18), 6.0)]
    objs = BU.interior(cam, rng_far=55.0) + BU.pool(cam, emit=0.12, water_glow=0.25 * gb)
    f = in_render(cam, objs, in_light(pts))
    f = beam_on(f, cam, (cx, cy, BU.Z_RING + 4.0), (cx, cy, 1.0), 2.0, 3.4, 0.55 * gb)
    f = rays_on(f, cam, (cx, cy, BU.Z_RING + BU.RISE_IN * 0.92), 0.55 * fade(t, ta - 0.2, 0.5), R=700.0, phase=0.4 * t)
    for k, jp in enumerate(BU.jets(t)):
        f = line_glow(f, cam, jp, 0.35, width=5, col=(200, 226, 240))
    return f


# ---------- 2: Bursa'da Ulu Cami (kuzeyden, arkada Uludağ) ----------
def s_build(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(352, 358, p), lerp(70, 84, p), lerp(22, 32, p), (0.0, -6.0, lerp(17.0, 19.0, p)), 56)
    sun, light = light_morning(95, 28)
    objs = world(cam, far=520.0, near=20.0)
    f = render(cam, bur_bd('morning'), light, FOG_MORN, objs, sun, 0.22)
    ty = cue('s_build', 'yildirim', 1.2)
    a = fade(t, ty - 0.2, 0.5)
    return glow_on(f, cam, [((0.0, 0.0, 20.0), 40.0, 0.35 * a)], col=(1.0, 0.86, 0.58))


# ---------- 3: 1399-1400: yirmi kubbe sırayla tamamlanır (doğu minaresi yarım) ----------
def s_date(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(28, 40, p), lerp(150, 132, p), lerp(96, 84, p), (0.0, 0.0, 8.0), 50)
    sun, light = light_morning(95, 30)
    tb = cue('s_date', 'bitti', dur - 1.0)
    stage = lerp(0.35, 1.0, ease((t - 0.1) / max(1.0, tb - 0.1)))
    order = BU.bay_order()
    g_dome = _cl((stage - 0.28) / 0.52)
    hl = {}
    pops = []
    for r, bi in enumerate(order):
        gg = _cl(g_dome * 20 - r)
        if 0.0 < gg < 1.0 or (gg >= 1.0 and g_dome * 20 - r < 1.6):
            e = max(0.0, 1.0 - abs(g_dome * 20 - r - 0.8))
            hl[bi] = 0.45 * e
            cx, cy = BU.BAYS[bi]
            pops.append(((cx, cy, BU.WALL_H + 5.0), 8.0, 0.55 * e))
    objs = BU.mosque(cam, stage=stage, east_stub=1.0, dome_hl=hl, mesh=True) + BU.city(cam, far=420.0, near=20.0)
    f = render(cam, bur_bd('morning'), light, FOG_MORN, objs, sun, 0.2)
    return glow_on(f, cam, pops, col=(1.0, 0.86, 0.56))


# ---------- 4: mimar kesin bilinmiyor: parşömende plan (kıble yukarıda, doğu solda) ----------
def _plan(d, X, a_out, a_piers, a_domes, a_pool, a_mins):
    x0, x1, y0, y1 = BU.HALL
    tip = S12._walls(d, X, x0, x1, y0, y1, a_out, w=7)
    if a_out >= 1.0:
        S12._poly(d, X, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=(222, 190, 140, 90))
    if a_piers > 0:
        n = len(BU.PIERS)
        for k, (px, py) in enumerate(BU.PIERS):
            ak = _cl(a_piers * n - k)
            if ak <= 0:
                break
            s = BU.PS * ak
            S12._poly(d, X, [(px - s, py - s), (px + s, py - s), (px + s, py + s), (px - s, py + s)], fill=S12.INK8 + (int(235 * ak),))
            tip = X(px, py)
    if a_domes > 0:
        order = BU.bay_order()
        for r, bi in enumerate(order):
            ak = _cl(a_domes * 20 - r)
            if ak <= 0:
                break
            cx, cy = BU.BAYS[bi]
            R = BU.R_IN * ak
            P = [X(cx + R * math.cos(2 * math.pi * s / 36), cy + R * math.sin(2 * math.pi * s / 36)) for s in range(37)]
            d.line(P, fill=S12.INK8 + (int(200 * ak),), width=3 * Z, joint='curve')
    if a_pool > 0:
        cx, cy = BU.POOL
        pts = [(cx + 3.3 * math.cos(math.pi / 12 + k * math.pi / 6), cy + 3.3 * math.sin(math.pi / 12 + k * math.pi / 6)) for k in range(12)]
        S12._poly(d, X, pts, fill=(120, 170, 180, int(220 * a_pool)), outline=S12.INK8 + (int(255 * a_pool),), w=3 * Z)
    if a_mins > 0:
        for (mx, my) in BU.MINS:
            r = 2.4 * a_mins
            S12._poly(d, X, [(mx - r, my - r), (mx + r, my - r), (mx + r, my + r), (mx - r, my + r)], fill=(150, 46, 32, int(200 * a_mins)))
        px, py = BU.PORTAL
        S12._poly(d, X, [(px - 4.5, py), (px + 4.5, py), (px + 4.5, py + 1.6), (px - 4.5, py + 1.6)], fill=S12.INK8 + (int(230 * a_mins),))
    S12._mihrab(d, X, y0, a_out if a_out >= 1.0 else 0.0)
    return tip


def s_mimar(t, dur):
    im = S12._parch_big(1399).copy()
    d = ImageDraw.Draw(im, 'RGBA')
    s = lerp(11.0, 11.6, ease(t / max(dur, 1e-6)))
    X = S12.plan_xf(s, 0.0, 0.0, cy=H * 0.47)
    a_out = ease((t - 0.05) / 1.1)
    a_piers = _cl((t - 1.1) / 0.9)
    a_domes = _cl((t - 1.9) / 1.3)
    a_pool = fade(t, 3.0, 0.35)
    a_mins = fade(t, 3.3, 0.35)
    tip = _plan(d, X, a_out, a_piers, a_domes, a_pool, a_mins)
    lift = ease((t - 3.3) / 0.6)
    S12.reed_pen(im, tip, lift=lift)
    # soru işareti (kimin çizdiği belirsiz)
    aq = fade(t, cue('s_mimar', 'bilinmiyor', 1.6) - 0.1, 0.4) * (1 - 0.5 * fade(t, cue('s_mimar', 'ali', 2.4), 0.5))
    if aq > 0:
        fnt = S1.ft('lora_b', 260 * Z)
        cx, cy = X(0.0, 0.0)
        tw = fnt.getlength('?')
        d.text((cx - tw / 2, cy - 200 * Z), '?', font=fnt, fill=(150, 46, 32, int(150 * aq)), stroke_width=6 * Z,
               stroke_fill=(246, 236, 212, int(200 * aq)))
    return S1.post().apply(im.convert('RGB'), wobble=False)


# ---------- 5: külliye: medrese, hamam, bedesten (bedesten bugün de çarşı) ----------
def s_kulliye(t, dur):
    p = ease(t / max(dur, 1e-6))
    tb = cue('s_kulliye', 'bedesten2', dur - 1.6)
    q = ease((t - (tb - 0.5)) / 1.6)
    tgt = (lerp(-28.0, 0.0, q), lerp(28.0, 100.0, q), 4.0)
    cam = S3.cam_at(lerp(lerp(150, 156, p), 98, q), lerp(270, 150, q), lerp(170, 72, q), tgt, 50)
    sun, light = light_day(120, 48)
    objs = BU.mosque(cam, mesh=True) + BU.city(cam, far=520.0, near=20.0)
    bg = fade(t, tb - 0.2, 0.6)
    objs += BU._sel_medrese(cam, *BU.MEDRESE) + BU.hamam(cam, mesh=True) + BU.bedesten(cam, glow=0.7 * bg, mesh=True)
    f = render(cam, bur_bd('day', mountain=False), light, FOG_DAY, objs, sun, 0.22)
    pts = BU.kulliye_points()
    tags = []
    for (nm, key, label) in (('medrese', 'medrese', 'medrese'), ('hamam', 'hamam', 'hamam'), ('bedesten', 'bedesten', 'bedesten')):
        tc = cue('s_kulliye', key, 1.0)
        a = fade(t, tc - 0.1, 0.35)
        if nm != 'bedesten':
            a *= 1 - fade(t, tb - 0.4, 0.4)
        x, y, z = scr(cam, pts[nm])
        if z > 1 and a > 0:
            tags.append((x, y - 70, label, a, 42))
    f = glow_on(f, cam, [((pts['bedesten'][0], pts['bedesten'][1], 6.0), 36.0, 0.5 * bg)], col=(1.0, 0.82, 0.50))
    for nm in ('medrese', 'hamam', 'bedesten'):
        tc = cue('s_kulliye', nm, 1.0)
        a = fade(t, tc - 0.1, 0.3) * (1 - fade(t, tc + 0.9, 0.5))
        x0_, x1_, y0_, y1_ = {'medrese': BU.MEDRESE, 'hamam': BU.HAMAM, 'bedesten': BU.BEDESTEN}[nm]
        f = rect_glow(f, cam, x0_ - 2, x1_ + 2, y0_ - 2, y1_ + 2, 1.0, 0.8 * a, width=9)
    return tag_on(f, tags)


# ---------- 6: 55 × 69 m, yirmi kubbe (havadan) ----------
def s_size(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(18, 26, p), lerp(84, 78, p), lerp(146, 138, p), (0.0, -4.0, 6.0), 54)
    sun, light = light_day(120, 50)
    tm = cue('s_size', 'metre', 1.5)
    ty = cue('s_size', 'yirmi', 2.4)
    order = BU.bay_order()
    hl, pops = {}, []
    for r, bi in enumerate(order):
        tk = ty - 0.15 + 0.07 * r
        e = fade(t, tk, 0.15) * (1 - 0.6 * fade(t, tk + 0.35, 0.4))
        if e > 0:
            hl[bi] = 0.5 * e
            cx, cy = BU.BAYS[bi]
            pops.append(((cx, cy, BU.WALL_H + 4.5), 6.5, 0.6 * e))
    objs = BU.mosque(cam, dome_hl=hl, mesh=True) + BU.city(cam, far=360.0, near=10.0)
    f = render(cam, bur_bd('day'), light, FOG_DAY, objs, sun, 0.25)
    x0, x1, y0, y1 = BU.HALL
    z = BU.WALL_H + 0.5
    a1 = fade(t, tm - 1.1, 0.4)
    a2 = fade(t, tm - 0.6, 0.4)
    f = line_glow(f, cam, [(x0, y1 + 4, z), (x1, y1 + 4, z)], 0.9 * a1, width=10)
    f = line_glow(f, cam, [(x0 - 4, y0, z), (x0 - 4, y1, z)], 0.9 * a2, width=10)
    f = glow_on(f, cam, pops, col=(1.0, 0.86, 0.56))
    tags = []
    xa, ya, za = scr(cam, (0.0, y1 + 9, z))
    if za > 1:
        tags.append((xa, ya + 40, '69 m', a1, 44))
    xb, yb, zb = scr(cam, (x0 - 9, 0.0, z))
    if zb > 1:
        tags.append((xb - 30, yb, '55 m', a2, 44))
    return tag_on(f, tags)


# ---------- 7: 11 m kubbeler, 12 kare ayak (kesit) ----------
def s_piers(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(318, 326, p), lerp(92, 84, p), lerp(56, 50, p), (0.0, 0.0, 6.0), 54)
    sun, light = light_day(120, 50)
    to = cue('s_piers', 'onbir', 0.0)
    ta = cue('s_piers', 'oniki', 1.6)
    ph = {k: fade(t, ta - 0.1 + 0.07 * k, 0.2) for k in range(12)}
    dh = {BU.OPEN_BAY - 5: fade(t, to, 0.3) * (1 - 0.5 * fade(t, ta, 0.4))}
    objs = BU.cutaway(cam, cut=6.0, dome_a=0.34, pier_hl=ph, dome_hl=dh) + BU.city(cam, far=360.0, near=40.0)
    f = render(cam, bur_bd('day', mountain=False), light, FOG_DAY, objs, sun, 0.18)
    bi = BU.OPEN_BAY - 5
    cx, cy = BU.BAYS[bi]
    a = fade(t, to, 0.3) * (1 - 0.4 * fade(t, ta, 0.4))
    f = ring_glow(f, cam, (cx, cy), BU.R_IN, BU.Z_RING, 0.9 * a, width=9)
    f = line_glow(f, cam, [(cx - BU.R_IN, cy, BU.Z_RING), (cx + BU.R_IN, cy, BU.Z_RING)], 0.8 * a, width=7)
    tags = []
    x, y, z = scr(cam, (cx, cy, BU.Z_RING + 7.5))
    if z > 1:
        tags.append((x, y, '11 m', a, 42))
    return tag_on(f, tags)


# ---------- 8: onikigen mermer havuz; kubbesi açık: hava ve ışık ----------
def s_pool(t, dur):
    p = ease(t / max(dur, 1e-6))
    cx, cy = BU.POOL
    th = cue('s_pool', 'hava', 2.4)
    q = ease((t - (th - 0.6)) / 1.8)
    pos = np.array([cx - lerp(1.6, 1.0, p), cy + lerp(11.5, 9.5, p), lerp(2.2, 2.0, p)])
    tgt = (cx, cy, lerp(1.6, 9.0, q))
    cam = Cam(pos, tgt, 60, W, H)
    pts = [((cx, cy, 19.0), (0.55, 0.50, 0.42), 11.0), ((cx, cy, 3.0), (0.30, 0.26, 0.18), 6.0)]
    objs = BU.interior(cam, rng_far=55.0) + BU.pool(cam, emit=0.15, water_glow=0.35)
    f = in_render(cam, objs, in_light(pts))
    f = beam_on(f, cam, (cx, cy, BU.Z_RING + 4.0), (cx, cy, 1.0), 2.0, 3.4, 0.6 + 0.2 * q)
    f = rays_on(f, cam, (cx, cy, BU.Z_RING + BU.RISE_IN * 0.92), 0.5 * q, R=700.0, phase=0.4 * t)
    for jp in BU.jets(t):
        f = line_glow(f, cam, jp, 0.4, width=5, col=(200, 226, 240))
    # hava: yukarı süzülen ışık zerreleri
    motes = []
    r = np.random.default_rng(16)
    for k in range(26):
        ph = r.uniform(0, 1)
        sp = r.uniform(0.10, 0.18)
        s = (ph + t * sp) % 1.0
        ang = r.uniform(0, 2 * math.pi)
        rad = r.uniform(0.3, 2.6) * (1 - 0.5 * s)
        mp = (cx + rad * math.cos(ang + s * 2), cy + rad * math.sin(ang + s * 2), 2.0 + s * 19.0)
        motes.append((mp, 0.12, 0.55 * q * math.sin(math.pi * s)))
    return glow_on(f, cam, motes, col=(1.0, 0.95, 0.82))


# ---------- 9: ayaklarda levhalar (soyut): âdeta hat müzesi ----------
def s_hat(t, dur):
    p = ease(t / max(dur, 1e-6))
    # güneybatı köşesinden salonun çaprazına: ayaklar farklı derinliklerde, levhalar sıra sıra
    pos = np.array([lerp(-31.0, -24.0, p), lerp(-25.2, -24.0, p), lerp(2.0, 2.2, p)])
    cam = Cam(pos, (lerp(-8.0, 8.0, p), lerp(3.0, 8.0, p), lerp(5.0, 5.6, p)), 64, W, H)
    ty = cue('s_hat', 'yuzune', 0.8)
    tm = cue('s_hat', 'muze', 4.2)
    order = sorted(range(12), key=lambda k: math.hypot(BU.PIERS[k][0] - pos[0], BU.PIERS[k][1] - pos[1]))
    phl = {}
    for r, k in enumerate(order):
        a = fade(t, ty - 0.2 + 0.22 * r, 0.3) * (1 - 0.5 * fade(t, ty + 0.7 + 0.22 * r, 0.6))
        phl[k] = max(a, 0.8 * fade(t, tm - 0.3, 0.6))
    lamps = [((x, y, 6.0), (0.30, 0.24, 0.14), 9.0) for (x, y) in BU.PIERS[:6]]
    objs = BU.interior(cam, rng_far=70.0, panel_hl=phl)
    f = in_render(cam, objs, in_light(lamps))
    gl = []
    for k, (px, py) in enumerate(BU.PIERS):
        a = phl.get(k, 0.0)
        if a > 0.05:
            gl.append(((px, py, 4.5), 2.6, 0.30 * a))
    return glow_on(f, cam, gl, col=(1.0, 0.86, 0.56))


# ---------- 10: kündekârî: ceviz minber, parçalar çivisiz ve tutkalsız birbirine geçer (2B) ----------
E8 = 1.0 / (1.0 + math.sqrt(2.0))
WAL = (126, 82, 49)
WAL_L = (172, 118, 70)
WAL_D = (58, 36, 20)
MINBER_L, MINBER_HK, MINBER_HD = 24.0, 16.0, 3.0


def _tri_inside(x, y):
    """Minber yan aynası (merdiven altı üçgen) içinde mi (desen birimi)."""
    if x < 0.3 or x > MINBER_L - 0.3 or y < 0.3:
        return False
    ytop = MINBER_HD + (MINBER_HK - MINBER_HD) * x / MINBER_L
    return y < ytop - 0.6


def _pieces():
    out = []
    for i in range(-1, int(MINBER_L) + 2):
        for j in range(-1, int(MINBER_HK) + 2):
            cx, cy = i + 0.5, j + 0.5
            if _tri_inside(cx, cy):
                out.append(('oct', cx, cy, (i * 31 + j * 17) % 7))
            sx, sy = i + 1.0, j + 1.0
            if _tri_inside(sx, sy):
                out.append(('sq', sx, sy, (i * 13 + j * 7) % 5))
    return out


PIECES = _pieces()


def _oct_pts(cx, cy, k=0.94):
    R = 0.5 / math.cos(math.pi / 8) * k
    return [(cx + R * math.cos(math.pi / 8 + m * math.pi / 4), cy + R * math.sin(math.pi / 8 + m * math.pi / 4)) for m in range(8)]


def _star_pts(cx, cy, R=0.36, r=0.17):
    pts = []
    for m in range(16):
        rr = R if m % 2 == 0 else r
        a = m * math.pi / 8
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _sq_pts(cx, cy, k=0.86):
    h = E8 / math.sqrt(2.0) * k
    return [(cx + h, cy), (cx, cy + h), (cx - h, cy), (cx, cy - h)]


def _rot(pts, c, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for (x, y) in pts]


def s_minber(t, dur):
    # zemin: caminin açık renkli sıvalı duvarı (yukarıdan aşağı hafif koyulaşır)
    gy = np.linspace(0, 1, H * Z)[:, None, None]
    bg = np.array([226, 211, 184])[None, None] * (1.0 - 0.16 * gy) + np.array([0, 0, 0])[None, None] * gy
    bg = np.repeat(bg, W * Z, 1).astype(np.uint8)
    im = Image.fromarray(np.concatenate([bg, np.full((H * Z, W * Z, 1), 255, np.uint8)], 2), 'RGBA')
    d = ImageDraw.Draw(im, 'RGBA')
    tp = cue('s_minber', 'parcalar', 2.9)
    tg = cue('s_minber', 'gecer', 4.6)
    zq = ease((t - 0.3) / max(1.0, tp - 0.6))
    s = lerp(36.0, 120.0, zq)
    fx, fy = lerp(MINBER_L * 0.46, MINBER_L * 0.62, zq), lerp(MINBER_HK * 0.50, MINBER_HK * 0.30, zq)
    cy0 = H * 0.50

    def X(x, y):
        return ((W / 2 + (x - fx) * s) * Z, (cy0 - (y - fy) * s) * Z)
    ex = ease((t - tp + 0.05) / 0.7) * (1 - ease((t - (tg - 0.75)) / 0.75))
    # halı: minberin oturduğu zemin
    d.polygon([X(-60, 0), X(90, 0), X(90, -40), X(-60, -40)], fill=(150, 54, 42, 255))
    for k in range(1, 6):
        d.line([X(-60, -1.6 * k), X(90, -1.6 * k)], fill=(122, 40, 32, 255), width=max(1, int(0.08 * s * Z)))
    # arka tahta (çivi yok, tutkal yok: parçaların ardında yalnız koyu zemin)
    back = [X(0, 0), X(MINBER_L, 0), X(MINBER_L, MINBER_HK), X(0, MINBER_HD)]
    d.polygon(back, fill=WAL_D + (255,))
    rng = np.random.default_rng(1400)
    jit = rng.uniform(-1, 1, (len(PIECES), 3))
    for k, (kind, cx, cy, var) in enumerate(PIECES):
        dx, dy = cx - fx, cy - fy
        L = math.hypot(dx, dy) + 1e-6
        off = 0.55 * ex * (1.0 + 0.25 * jit[k, 0])
        ox, oy = dx / L * off * min(1.0, L / 3.0) + 0.12 * ex * jit[k, 1], dy / L * off * min(1.0, L / 3.0) + 0.12 * ex * jit[k, 2]
        ang = 0.35 * ex * jit[k, 0]
        c = (cx + ox, cy + oy)
        lift = ex
        if kind == 'oct':
            pts = _rot([(x + ox, y + oy) for (x, y) in _oct_pts(cx, cy)], c, ang)
            if lift > 0.02:
                d.polygon([(X(x, y)[0] + 10 * Z * lift, X(x, y)[1] + 14 * Z * lift) for (x, y) in pts], fill=(10, 6, 4, int(120 * lift)))
            shade = 0.9 + 0.08 * (var % 3) + 0.08 * lift
            fill = tuple(int(min(255, ch * shade)) for ch in WAL)
            d.polygon([X(x, y) for (x, y) in pts], fill=fill + (255,), outline=WAL_D + (255,))
            st = _rot([(x + ox, y + oy) for (x, y) in _star_pts(cx, cy)], c, ang)
            d.polygon([X(x, y) for (x, y) in st], fill=tuple(int(ch * 0.72) for ch in WAL) + (255,), outline=WAL_L + (200,))
            inner = _rot([(x + ox, y + oy) for (x, y) in _oct_pts(cx, cy, 0.30)], c, ang)
            d.polygon([X(x, y) for (x, y) in inner], fill=WAL_L + (255,))
        else:
            pts = _rot([(x + ox, y + oy) for (x, y) in _sq_pts(cx, cy)], c, ang)
            if lift > 0.02:
                d.polygon([(X(x, y)[0] + 8 * Z * lift, X(x, y)[1] + 12 * Z * lift) for (x, y) in pts], fill=(10, 6, 4, int(110 * lift)))
            d.polygon([X(x, y) for (x, y) in pts], fill=WAL_L + (255,), outline=WAL_D + (255,))
            dot = _rot([(x + ox, y + oy) for (x, y) in _sq_pts(cx, cy, 0.35)], c, ang)
            d.polygon([X(x, y) for (x, y) in dot], fill=tuple(int(ch * 0.8) for ch in WAL) + (255,))
    # çerçeve: merdiven korkuluğu, alt kuşak, köşk ayağı, kapı
    fr = WAL_D + (255,)
    fw = int(0.55 * s * Z)
    d.line([X(0, MINBER_HD), X(MINBER_L, MINBER_HK)], fill=fr, width=fw)
    d.line([X(0, 0.0), X(MINBER_L, 0.0)], fill=fr, width=fw)
    d.line([X(MINBER_L, 0), X(MINBER_L, MINBER_HK)], fill=fr, width=fw)
    rail = [X(0, MINBER_HD + 3.2), X(MINBER_L, MINBER_HK + 3.2)]
    d.line(rail, fill=WAL + (255,), width=int(0.35 * s * Z))
    for m in range(1, 12):
        xx = MINBER_L * m / 12
        yy = MINBER_HD + (MINBER_HK - MINBER_HD) * xx / MINBER_L
        d.line([X(xx, yy), X(xx, yy + 3.2)], fill=WAL + (255,), width=int(0.18 * s * Z))
    # kapı (önde) ve köşk (arkada): sade, külahlı
    d.rectangle([X(-3.4, 13.0)[0], X(-3.4, 13.0)[1], X(0, 0)[0], X(0, 0)[1]], fill=WAL + (255,), outline=WAL_D + (255,), width=max(1, int(0.12 * s * Z)))
    d.polygon([X(-3.8, 13.0), X(0.4, 13.0), X(-1.7, 15.6)], fill=WAL_L + (255,), outline=WAL_D + (255,))
    for xx in (MINBER_L - 3.4, MINBER_L):
        d.line([X(xx, MINBER_HK), X(xx, MINBER_HK + 7.0)], fill=WAL + (255,), width=int(0.3 * s * Z))
    d.polygon([X(MINBER_L - 4.0, MINBER_HK + 7.0), X(MINBER_L + 0.6, MINBER_HK + 7.0), X(MINBER_L - 1.7, MINBER_HK + 13.0)],
              fill=WAL_L + (255,), outline=WAL_D + (255,))
    # yumuşak ışık (yandan)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([W * Z * 0.1, H * Z * 0.15, W * Z * 0.9, H * Z * 0.75], fill=(255, 220, 160, 38))
    lay = lay.filter(ImageFilter.GaussianBlur(160))
    im.alpha_composite(lay)
    return S1.post().apply(im.convert('RGB'), wobble=False)


# ---------- 11: güdük minare: doğu minaresi bir süre yarım (tahmin), sonra tamamlanır ----------
def s_minare(t, dur):
    p = ease(t / max(dur, 1e-6))
    # kuzeydoğudan, minare kadrajın içinde boydan boya (bedesten görüş hattında değil)
    cam = S3.cam_at(lerp(40, 48, p), lerp(78, 72, p), lerp(8.0, 9.0, p), (33.0, 21.0, lerp(21.0, 22.0, p)), 56)
    sun, light = light_morning(95, 26)
    ts = cue('s_minare', 'sonra', dur - 1.2)
    ge = ease((t - ts + 0.15) / 0.85)
    stub = 1.0 if ge <= 0.0 else 0.0
    east = 1.0 if ge <= 0 else lerp(0.42, 1.0, ge)
    objs = world(cam, far=480.0, near=20.0, avoid=[(38.0, 160.0, 28.0, 160.0)], east_stub=stub, east=east)
    f = render(cam, bur_bd('morning'), light, FOG_MORN, objs, sun, 0.22)
    ex, ey = BU.MINS[1]
    tg = cue('s_minare', 'guduk', 2.4)
    a = fade(t, tg - 0.15, 0.35) * (1 - fade(t, ts, 0.4))
    zt = BU.Z_SHAFT + (BU.Z_SEREFE - BU.Z_SHAFT) * 0.38
    f = glow_on(f, cam, [((ex, ey, zt + 0.6), 3.0, 0.7 * a)], col=(1.0, 0.86, 0.56))
    tags = []
    x, y, z = scr(cam, (ex, ey, zt + 6.0))
    if z > 1:
        tags.append((x, y - 30, 'güdük minare', a, 40))
    ag = ge * (1 - fade(t, ts + 1.6, 0.5))
    if ag > 0:
        f = glow_on(f, cam, [((ex, ey, BU.Z_SEREFE + 2.0), 4.0, 0.6 * ag)], col=(1.0, 0.86, 0.56))
    return tag_on(f, tags)


# ---------- 12: 1855 depremi; en kapsamlı onarım; 1862'de yeniden ibadete ----------
def s_quake(t, dur):
    p = ease(t / max(dur, 1e-6))
    tq = cue('s_quake', 'deprem', 0.9)
    t62 = cue('s_quake', 'y1862', dur - 3.0)
    sh = math.exp(-max(0.0, t - tq) / 0.9) * (1.0 if t >= tq - 0.05 else 0.0)
    jx = sh * 1.6 * math.sin(t * 61.0) + sh * 0.9 * math.sin(t * 37.0 + 1.0)
    jz = sh * 1.0 * math.sin(t * 53.0 + 2.0)
    base = S3.cam_at(lerp(326, 332, p), lerp(165, 150, p), lerp(44, 38, p), (0.0, 0.0, 16.0), 54)
    cam = Cam(base.pos + np.array([jx, 0.0, jz]), (0.0, 0.0, 16.0 + 0.5 * jz), 54, W, H)
    lit = fade(t, t62 + 0.2, 1.0)
    sun, light = light_dusk(290, 7, lit=lit)
    objs = world(cam, far=480.0, near=40.0, lit=lit)
    f = render(cam, bur_bd('dusk'), light, FOG_DUSK, objs, sun, 0.15)
    # toz: sarsıntıyla kubbelerin üstünden kalkar, sonra çöker
    ad = math.exp(-max(0.0, t - tq - 0.3) / 1.6) * fade(t, tq, 0.25)
    if ad > 0.01:
        items = []
        for k, (cx, cy) in enumerate(BU.BAYS):
            if k % 2:
                continue
            rise = (t - tq) * 3.0
            items.append(((cx, cy, BU.WALL_H + 6.0 + rise), 7.0 + rise, 0.30 * ad))
        f = dust_on(f, cam, items)
    if lit > 0:
        f = glow_on(f, cam, [((0.0, BU.HALL[3] + 1.5, 3.0), 5.0, 0.7 * lit)] +
                    [(BU.minaret_top(k), 3.4, 0.6 * lit) for k in range(2)], col=(1.0, 0.82, 0.50))
    return f


# ---------- 13: soru: gece, ışıkları yanan cami, arkada Uludağ ----------
def s_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(328, 334, p), lerp(170, 158, p), lerp(50, 46, p), (0.0, 0.0, 17.0), 54)
    sun, light = light_night(1.0)
    objs = world(cam, far=480.0, near=40.0, lit=1.0, open_glow=0.8)
    f = render(cam, bur_bd('night'), light, FOG_NIGHT, objs, sun, 0.0)
    return glow_on(f, cam, [((0.0, BU.HALL[3] + 1.5, 3.0), 5.0, 0.7)] + [(BU.minaret_top(k), 3.4, 0.7) for k in range(2)] +
                   [((BU.POOL[0], BU.POOL[1], BU.WALL_H + 6.5), 3.0, 0.6)], col=(1.0, 0.82, 0.50))


SCENES = {'s_hook': s_hook, 's_build': s_build, 's_date': s_date, 's_mimar': s_mimar, 's_kulliye': s_kulliye, 's_size': s_size,
          's_piers': s_piers, 's_pool': s_pool, 's_hat': s_hat, 's_minber': s_minber, 's_minare': s_minare, 's_quake': s_quake,
          's_question': s_question}
