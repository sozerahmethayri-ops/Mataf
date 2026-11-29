# Short 06 (Kubâ Mescidi: "İlk taş") sahneleri; kendi motorumuzla.
# Peygamberimiz ve ashap çizilmez: taşlar, duvarlar ve yol kendiliğinden belirir (temsilî). Âyet ve hadis metni yazılmaz,
# yalnız kaynağı gösterilir; kitâbe ve kuşak yazısı soyut süsleme olarak çizilir (yazı taklidi yok).
# Bilgiler: TDV İslâm Ansiklopedisi, "Mescid-i Kubâ" ve "Kubâ". Çizimler temsilîdir.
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
from sb.geo import Painter, Light, nrm  # noqa: E402
from sb import kuba as K  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp = S1.ease, S1.lerp
V6 = os.path.join(S1.WORK, 'v06')
try:
    TIM = json.load(open(os.path.join(V6, 'timing.json'), encoding='utf-8'))
except OSError:
    TIM = {'cues': {}}
INK = (72, 40, 18)
CREAM = (247, 238, 217)
BROWN = (150, 98, 52)
GOLD = (214, 168, 70)


def cue(shot, name, default):
    return TIM.get('cues', {}).get(shot, {}).get(name, default)


def fade(t, a, fin=0.4):
    return ease((t - a) / fin)


def _a(c, a):
    return tuple(int(v) for v in c[:3]) + (int(255 * max(0.0, min(1.0, a))),)


def to_im(f):
    return Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert('RGBA')


def to_f(im):
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


FOG_DAWN = (np.array([0.96, 0.86, 0.74]), (70.0, 420.0))
FOG_DAY = (np.array([0.95, 0.91, 0.84]), (90.0, 520.0))
FOG_DUSK = (np.array([0.80, 0.62, 0.55]), (120.0, 620.0))


def light_dawn():
    sun = nrm((0.85, -0.25, 0.35))
    return sun, Light(sun=sun, sun_col=(1.25, 0.95, 0.70), sky=(0.48, 0.48, 0.58), gnd=(0.44, 0.36, 0.30))


def light_day():
    sun = nrm((-0.45, -0.55, 0.70))
    return sun, Light(sun=sun, sun_col=(1.10, 1.0, 0.86), sky=(0.44, 0.48, 0.58), gnd=(0.42, 0.37, 0.31))


def light_dusk(lit=0.0):
    sun = nrm((-0.85, 0.15, 0.22))
    pts = []
    if lit > 0:
        for (mx, my) in K.MIN_K:
            pts.append(((mx, my, 30.0), (0.55 * lit, 0.42 * lit, 0.22 * lit), 22.0))
        pts.append(((0.0, 5.0, 4.0), (0.6 * lit, 0.46 * lit, 0.25 * lit), 40.0))
    return sun, Light(sun=sun, sun_col=(1.05, 0.66, 0.46), sky=(0.36, 0.34, 0.46), gnd=(0.34, 0.27, 0.24), points=pts)


def render(cam, bd, light, fog, objs, sun=None, shadow=0.0, sand=(0.84, 0.74, 0.60), under=None, extra=None):
    pt = Painter(cam, ss=SS, bg=bd.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    base = [S2.ground(sand=sand)] + (under or [])
    pt.draw(pt.order(base), light)
    if shadow > 0 and sun is not None:
        sh = [fc for o in objs for fc in o.faces if fc.kind is None and fc.alpha > 0.5]
        S1.cast_shadow(pt, sh, sun, strength=shadow)
    pt.draw(pt.order(objs), light)
    f = S1.post().apply(pt.img)
    if extra is not None:
        f = extra(f)
    return np.clip(f, 0, 1).astype(np.float32)


def glow_on(f, cam, items, col=(1.0, 0.80, 0.42)):
    """Dünya noktasında yumuşak altın ışık: items [(nokta, yarıçap_m, alfa)]."""
    col = np.asarray(col, np.float32)
    for (p, r, a) in items:
        if a <= 0.01:
            continue
        xy, z = cam.proj(np.array([p, (p[0] + r, p[1], p[2])], float))
        if z[0] < 0.3:
            continue
        x, y = xy[0]
        rp = max(6.0, float(np.hypot(*(xy[1] - xy[0]))))
        R = int(rp * 2.6)
        x0, x1 = max(0, int(x - R)), min(W, int(x + R))
        y0, y1 = max(0, int(y - R)), min(H, int(y + R))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d2 = ((xx - x) ** 2 + (yy - y) ** 2) / (rp * rp)
        g = np.exp(-d2) * a
        sub = f[y0:y1, x0:x1]
        f[y0:y1, x0:x1] = 1 - (1 - sub) * (1 - g[..., None] * col[None, None] * 0.85)
    return f


def path_on(f, cam, pts3, frac, col=(150, 46, 32), width=7, dash=26, head=True, a=1.0):
    """Zemine çizilmiş kesik çizgi yol (ilerleme frac), uçta ok başı."""
    if frac <= 0 or a <= 0:
        return f
    P = np.asarray(pts3, float)
    seg = np.linspace(0, 1, len(P))
    n = max(2, int(len(P) * min(1.0, frac)))
    xy, z = cam.proj(P[:n])
    keep = z > 1.0
    xy = xy[keep]
    if len(xy) < 2:
        return f
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    acc = 0.0
    for k in range(len(xy) - 1):
        p, q = tuple(xy[k]), tuple(xy[k + 1])
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if int(acc / dash) % 2 == 0:
            d.line([p, q], fill=_a(col, 0.92 * a), width=width)
        acc += L
    if head and len(xy) >= 3:
        p, q = xy[-3], xy[-1]
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        Lh = 26
        d.polygon([tuple(q), (q[0] - Lh * math.cos(ang - 0.45), q[1] - Lh * math.sin(ang - 0.45)),
                   (q[0] - Lh * math.cos(ang + 0.45), q[1] - Lh * math.sin(ang + 0.45))], fill=_a(col, a))
    del seg
    im.alpha_composite(lay)
    return to_f(im)


def tag_on(f, items):
    """Krem etiketler (ekran konumu): (x, y, metin, alfa, boy); kadraj dışına taşmaz."""
    im = to_im(f)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (x, y, txt, a, size) in items:
        if a <= 0.01:
            continue
        fnt = S1.ft('lora_sb', size)
        tw = fnt.getlength(txt)
        x = min(max(x, tw / 2 + 40), W - tw / 2 - 40)
        d.rounded_rectangle([x - tw / 2 - 18, y - size * 0.75, x + tw / 2 + 18, y + size * 0.75], radius=16,
                            fill=_a(CREAM, 0.92 * a), outline=_a(BROWN, 0.85 * a), width=3)
        d.text((x - tw / 2, y - size * 0.62), txt, font=fnt, fill=_a(INK, a))
    im.alpha_composite(lay)
    return to_f(im)


# ---------- 1: kanca: ilk taş, ardından üç taş; sonra temel çevresi tamamlanır ----------
HERO = np.array([0.64, 0.56, 0.47])   # ilk dört taş: sıcak tonlu


def stone_drop(k, t, t_land, dur=0.6, emit=0.0, h0=1.5, hero=False):
    x, y, ang = K.SLOTS[k]
    if t < t_land - dur:
        return None
    e = ease((t - (t_land - dur)) / dur)
    z = 0.02 + h0 * (1 - e) ** 2
    rot = ang + 0.35 * (1 - e) * (1 if k % 2 else -1)
    return K.stone(x, y, z, rot, 500 + k, emit=emit, col=HERO if hero else K.BASALT)


N_SOUTH = sum(1 for (x, y, a) in K.SLOTS if abs(a) < 0.1)        # güney kenarındaki taş sayısı
HERO_K = [N_SOUTH - 1 - i for i in range(4)]                       # güneydoğu köşesinden batıya dört taş
REST_K = [k for k in list(range(N_SOUTH, len(K.SLOTS))) + list(range(0, N_SOUTH - 4))]


def hook_objs(cam, t, land, tg, wave=2.8):
    objs = [K.trench()] + K.pegs(cam)
    for i, k in enumerate(HERO_K):
        o = stone_drop(k, t, land[i], emit=0.12 * math.exp(-max(0.0, t - land[i]) / 1.5), hero=True)
        if o is not None:
            objs.append(o)
    n = len(REST_K)
    for j, k in enumerate(REST_K):
        tl = tg + 0.35 + wave * j / n
        o = stone_drop(k, t, tl, dur=0.4, h0=1.0)
        if o is not None:
            objs.append(o)
    return objs


def scene_hook(t, dur):
    land = cue('q_hook', 'land', [1.3, 5.8, 7.1, 8.2])
    tg = cue('q_hook', 'gelenek', 9.4)
    xa, ya, _ = K.SLOTS[HERO_K[0]]
    xb, yb, _ = K.SLOTS[HERO_K[3]]
    pa = ease(t / max(1e-6, tg))
    pb = ease((t - tg) / max(1e-6, dur - tg))
    tgt_a = (lerp(xa, (xa + xb) / 2, pa), lerp(ya, (ya + yb) / 2, pa), 0.2)
    bear = lerp(lerp(112, 120, pa), 158, pb)
    dist = lerp(lerp(4.0, 8.0, pa), 40.0, pb)
    hgt = lerp(lerp(1.5, 2.6, pa), 38.0, pb)
    tgt = (lerp(tgt_a[0], 0.0, pb), lerp(tgt_a[1], -2.0, pb), lerp(0.2, 0.0, pb))
    cam = S3.cam_at(bear, dist, hgt, tgt, 46)
    sun, light = light_dawn()
    objs = hook_objs(cam, t, land, tg) + K.village(cam, t, S1.visible, near=False, houses=pb > 0.2)
    f = render(cam, S2.dawn_bd(), light, FOG_DAWN, objs, sun, 0.3)
    gl = []
    for i, k in enumerate(HERO_K):
        if t >= land[i]:
            x, y, _ = K.SLOTS[k]
            a = 0.85 * math.exp(-(t - land[i]) / 1.4) + (0.25 if i == 0 else 0.0) * (1 - pb)
            gl.append(((x, y, 0.3), 0.55, a))
    return glow_on(f, cam, gl)


# ---------- 2: Kubâ köyü: kuyular ve hurmalar; Mekke yolundan gelen yol, Medine'ye devam ----------
ROUTE_S = [(lerp(-6, 0, s) + 8 * math.sin(s * 3.0), lerp(-300, -16, s), 0.05) for s in np.linspace(0, 1, 60)]
ROUTE_N = [(lerp(0, 22, s) + 6 * math.sin(s * 2.4), lerp(16, 330, s), 0.05) for s in np.linspace(0, 1, 60)]


def site_objs(cam, t, wall_h=0.9):
    """Yapım sürerken: temel taşları + alçak duvarlar."""
    objs = [K.trench()] + K.walls([wall_h * 1.0, wall_h * 0.7, wall_h * 0.5, wall_h * 0.8])
    return objs


def scene_oasis(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(184, 178, p), lerp(150, 132, p), lerp(84, 74, p), (0, 26, 0), 46)
    sun, light = light_day()
    objs = site_objs(cam, t, 0.7) + K.village(cam, t, S1.visible, far=330)
    f = render(cam, S2.day_bd(), light, FOG_DAY, objs, sun, 0.25)
    th = cue('q_oasis', 'hicret', 1.4)
    tm = cue('q_oasis', 'medine', 2.4)
    f = path_on(f, cam, ROUTE_S, ease((t - th + 0.6) / 1.3), head=False)
    f = path_on(f, cam, ROUTE_N, ease((t - tm) / 1.4), col=(150, 46, 32), a=0.75)
    xy, z = cam.proj(np.array([(0, 0, 0), (ROUTE_N[-14][0], ROUTE_N[-14][1], 0), (ROUTE_S[50][0], ROUTE_S[50][1], 0)], float))
    items = [(xy[0][0], xy[0][1] + 120, 'Kubâ', fade(t, 0.5, 0.5), 44)]
    if z[1] > 1:
        items.append((xy[1][0] + 10, xy[1][1] - 40, 'Medine yönü', fade(t, tm + 0.8, 0.5), 36))
    if z[2] > 1:
        items.append((min(W - 170, xy[2][0] + 150), min(H - 120, xy[2][1]), 'Mekke yolu', fade(t, th, 0.5), 36))
    return tag_on(f, items)


# ---------- 3: yapım: taşlar sıra sıra dizilir, duvarlar yükselir, yığın azalır ----------
_RP = np.random.default_rng(91)
PILE = []
for _lv, _rmax, _n in ((0, 1.9, 26), (1, 1.3, 14), (2, 0.8, 7), (3, 0.3, 2)):
    for _k in range(_n):
        _pr = _rmax * math.sqrt(_RP.uniform(0, 1)); _pa = _RP.uniform(0, 2 * math.pi)
        PILE.append((-3.0 + _pr * math.cos(_pa), -18.8 + _pr * math.sin(_pa) * 0.75, 0.28 * _lv, _RP.uniform(0, 3.1), _lv))
_ORDER = list(_RP.permutation(len(PILE)))
COURSE = 0.36


def laying(side, hk, t_head):
    """Bir kenarın en üst sırası: taşlar baştan sona dizilir; en yeni taş yukarıdan iner. Dönüş: (nesneler, toz noktası)."""
    ax, ay, bx, by = K.side_segments()[side]
    hq = math.floor(hk / COURSE + 1e-6) * COURSE
    frac = (hk - hq) / COURSE
    if frac <= 0.02:
        return [], None
    L = (bx - ax) if side in (0, 2) else (by - ay)
    n = int(L / 0.72)
    m = int(n * frac)
    objs, dust = [], None
    for k in range(m + 1):
        u = (k + 0.5) / n
        if u > 1:
            break
        if side in (0, 2):
            x, y, rot = ax + L * u, (ay + by) / 2, 0.0
        else:
            x, y, rot = (ax + bx) / 2, ay + L * u, math.pi / 2
        z = hq
        if k == m:
            e = (n * frac - m)
            z = hq + 0.7 * (1 - e) ** 2
            dust = (x, y, hq + 0.2)
        objs.append(K.stone(x, y, z, rot + 0.05 * math.sin(k * 3.1), 700 + side * 100 + k, h=0.34))
    return objs, dust


def scene_build(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(206, 198, p), lerp(30, 25, p), lerp(7.5, 6.0, p), (0, -7, 0.9), 46)
    sun, light = light_day()
    ty = cue('q_build', 'yardim', 5.5)
    f0 = t / max(dur, 1e-6)
    hS = lerp(0.40, 2.16, f0)
    hW = lerp(0.30, 1.80, f0)
    hE = lerp(0.10, 0.55, min(1.0, f0 / 0.6)) + 1.2 * max(0.0, min(1.0, (t - ty) / max(0.5, dur - ty)))
    hN = lerp(0.00, 0.35, f0) + 1.0 * max(0.0, min(1.0, (t - ty - 0.4) / max(0.5, dur - ty)))
    hs = [hS, hE, hN, hW]
    objs = [K.trench()] + K.walls(hs)
    dust = []
    for side in range(4):
        o, dp = laying(side, hs[side], t)
        objs += o
        if dp is not None:
            dust.append((dp, 0.5, 0.35))
    gone = set()
    for j in _ORDER[:int(len(PILE) * 0.5 * f0)]:
        lv = PILE[j][4]
        if all(PILE[q][4] <= lv or q in gone for q in range(len(PILE))):   # üstünde taş kalmadıysa alınır
            gone.add(j)
    for k, (x, y, z, a, lv) in enumerate(PILE):
        if k not in gone:
            objs.append(K.stone(x, y, z, a, 900 + k, w=0.56, d=0.5, h=0.3))
    objs += K.village(cam, t, S1.visible, houses=True, far=240)
    f = render(cam, S2.day_bd(), light, FOG_DAY, objs, sun, 0.3)
    return glow_on(f, cam, dust, col=(0.92, 0.84, 0.70))


# ---------- 4: kare avluyu çeviren dört duvar; sonra yedi sütun ve çatı ----------
def scene_first(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(24, 34, p), lerp(64, 56, p), lerp(36, 30, p), (0, -3, 1.0), 46)
    sun, light = light_day()
    ty = cue('q_first', 'yedi', 5.4)
    tc = cue('q_first', 'cati', 6.6)
    ts = cue('q_first', 'sonra', 4.0)
    cols = ease((t - ty + 0.5) / 1.4)
    roof = ease((t - tc) / 0.9)
    objs = K.walls([2.2, 2.2, 2.2, 2.2]) + K.canopy(cam, cols, roof)
    objs += K.village(cam, t, S1.visible, far=260)
    f = render(cam, S2.day_bd(), light, FOG_DAY, objs, sun, 0.35)
    x0, x1, y0, y1 = K.FIRST
    xy, z = cam.proj(np.array([(0, y0 - 0.4, 2.2), (0, 0, 0.0), (x1 - 2.0, y0 + K.THICK + 4.6, 3.0)], float))
    items = [(xy[1][0], xy[1][1] + 30, 'kare avlu', fade(t, 1.2, 0.5) * (1 - fade(t, ts, 0.4)), 38),
             (xy[0][0], xy[0][1] - 70, 'ön duvar · kıble', fade(t, ts + 0.2, 0.5), 36),
             (xy[2][0] - 40, xy[2][1] + 90, 'yedi sütun', fade(t, ty + 0.9, 0.5), 36)]
    return tag_on(f, items)


# ---------- 5: Tevbe 108: sabah ışığında mescit ----------
def rays(f, t, a, cx=W * 0.86, cy=H * 0.30):
    if a <= 0:
        return f
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    ang = np.arctan2(yy - cy, xx - cx)
    rr = np.hypot(xx - cx, yy - cy)
    beams = (0.5 + 0.5 * np.sin(ang * 23 + t * 0.6)) ** 6 * np.exp(-rr / 900)
    g = np.asarray(Image.fromarray((np.clip(beams, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    g = g * a * 0.30
    return 1 - (1 - f) * (1 - g[..., None] * np.array([1.0, 0.86, 0.6], np.float32)[None, None])


def scene_ayah(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(52, 44, p), lerp(46, 38, p), lerp(9.0, 7.5, p), (0, -4, 2.0), 46)
    sun, light = light_dawn()
    objs = K.walls([2.2, 2.2, 2.2, 2.2]) + K.canopy(cam, 1.0, 1.0) + K.village(cam, t, S1.visible, far=260)
    f = render(cam, S2.dawn_bd(), light, FOG_DAWN, objs, sun, 0.4)
    f = rays(f, t, 0.6 + 0.4 * fade(t, cue('q_ayah', 'rivayet', 4.6) - 0.5, 1.0))
    return glow_on(f, cam, [((0, -6, 2.5), 7.0, 0.22 + 0.18 * fade(t, 1.0, 2.0))])


# ---------- 6: Medine ile Kubâ arası (harita): cumartesi ziyaretleri, umre sevabı ----------
NEB = (470.0, 560.0)
KUBA = (610.0, 1060.0)
Z = SS   # 2B sahneler ss kat çizilir, Post küçültür (yumuşak kenar)


def _visit_base():
    w, h = W, H
    c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
    st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 71)
    c *= (0.95 + 0.08 * st)[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n2 = PT.fbm(h, w, [(260, .6), (90, .4)], 72)
    harra_e = np.clip((xx - 820 - 120 * (n2 - 0.5) - 0.08 * (yy - 900)) / 60, 0, 1)
    harra_w = np.clip((220 + 120 * (n2 - 0.5) + 0.05 * (yy - 900) - xx) / 60, 0, 1)
    PT.wash(c, np.maximum(harra_e, harra_w), (0.36, 0.32, 0.30), density=0.55, edge=0.4, var=0.3, seed=73, edge_r=8)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((w * Z, h * Z), Image.BICUBIC)
    d = ImageDraw.Draw(im, 'RGBA')
    ink = tuple(int(v * 255) for v in S1.INKM)
    r = np.random.default_rng(74)
    vad = [((330 + 50 * math.sin(k * 0.35)) * Z, (1900 - k * 22) * Z) for k in range(88)]
    d.line(vad, fill=(80, 120, 150, 170), width=7 * Z, joint='curve')
    for (gx, gy, gr, n) in ((KUBA[0], KUBA[1], 170, 240), (NEB[0], NEB[1] + 40, 150, 150), (760, 900, 120, 110), (420, 1400, 140, 120),
                            (690, 1500, 120, 90)):
        for _ in range(n):
            a = r.uniform(0, 2 * math.pi); rr = gr * math.sqrt(r.uniform(0, 1))
            x, y = gx + math.cos(a) * rr, gy + math.sin(a) * rr * 0.8
            if math.hypot(x - KUBA[0], y - KUBA[1]) < 46 or math.hypot(x - NEB[0], y - NEB[1]) < 46:
                continue
            sz = r.uniform(5, 9)
            d.ellipse([(x - sz) * Z, (y - sz) * Z, (x + sz) * Z, (y + sz) * Z], fill=(84, 118, 62, 200), outline=(56, 80, 42, 200), width=Z)
    for _ in range(900):
        x = r.uniform(0, w - 1); y = r.uniform(0, h - 1)
        if harra_e[int(y), int(x)] > 0.5 or harra_w[int(y), int(x)] > 0.5:
            sz = r.uniform(2, 4)
            d.ellipse([(x - sz) * Z, (y - sz) * Z, (x + sz) * Z, (y + sz) * Z], fill=(40, 34, 32, 160))
    cx, cy = (w - 110) * Z, 520 * Z
    d.polygon([(cx, cy - 70 * Z), (cx - 14 * Z, cy), (cx, cy - 10 * Z)], fill=ink + (210,))
    d.polygon([(cx, cy - 70 * Z), (cx + 14 * Z, cy), (cx, cy - 10 * Z)], fill=(200, 170, 120, 210), outline=ink + (210,))
    fK = S1.ft('lora_b', 40 * Z)
    d.text((cx - fK.getlength('K') / 2, cy - 122 * Z), 'K', font=fK, fill=ink + (230,))
    im = im.convert('RGBA')
    for txt, (x, y), sz, col in (('KARA TAŞLIK', (960, 1700), 34, (60, 50, 46)), ('KARA TAŞLIK', (110, 760), 34, (60, 50, 46))):
        f = S1.ft('lora_sb', sz * Z)
        sp = ' '.join(txt)
        tw = f.getlength(sp)
        lay = Image.new('RGBA', (int(tw) + 20 * Z, (sz + 20) * Z), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((10 * Z, 4 * Z), sp, font=f, fill=col + (170,))
        lay = lay.rotate(90 if x < 500 else -90, expand=True)
        im.alpha_composite(lay, (int(x * Z - lay.width / 2), int(y * Z - lay.height / 2)))
    return im.convert('RGB')


def visit_base():
    return S1.cached_img('kuba_visit_v1', _visit_base)


VPATH = S1.arc_pts(NEB, KUBA, -0.10, 90)
DAYS = ['Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt', 'Paz']


def chip(d, x, y, txt, a, size=40, font='lora_i', fill=CREAM):
    fnt = S1.ft(font, size * Z)
    tw = fnt.getlength(txt)
    d.rounded_rectangle([x * Z - tw / 2 - 16 * Z, (y - 30) * Z, x * Z + tw / 2 + 16 * Z, (y + 30) * Z], radius=14 * Z,
                        fill=_a(fill, 0.9 * a), outline=_a(BROWN, 0.8 * a), width=3 * Z)
    d.text((x * Z - tw / 2, (y - 26) * Z), txt, font=fnt, fill=_a(INK, a))


def scene_visit(t, dur):
    im = visit_base().copy()
    d = ImageDraw.Draw(im, 'RGBA')
    ink = tuple(int(v * 255) for v in S1.INKM)
    red = (150, 46, 32)
    s = ease(t / 1.2)
    n = max(2, int(len(VPATH) * s))
    acc = 0.0
    for k in range(n - 1):
        p, q = VPATH[k], VPATH[k + 1]
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if int(acc / 22) % 2 == 0:
            d.line([(p[0] * Z, p[1] * Z), (q[0] * Z, q[1] * Z)], fill=red + (225,), width=7 * Z)
        acc += L
    tc = cue('q_visit', 'cumartesi', 1.9)
    if t > tc:
        u = ((t - tc) / 2.6) % 1.0
        k = min(len(VPATH) - 1, int(u * (len(VPATH) - 1)))
        x, y = VPATH[k]
        d.ellipse([(x - 13) * Z, (y - 13) * Z, (x + 13) * Z, (y + 13) * Z], fill=(214, 168, 70, 255), outline=ink + (255,), width=3 * Z)
    for (x, y), txt, dy in ((NEB, 'Mescid-i Nebevî', -84), (KUBA, 'Kubâ', 46)):
        d.rectangle([(x - 22) * Z, (y - 22) * Z, (x + 22) * Z, (y + 22) * Z], fill=(238, 226, 200, 255), outline=ink + (255,), width=4 * Z)
        d.rectangle([(x - 22) * Z, (y - 22) * Z, (x + 22) * Z, (y - 12) * Z], fill=(150, 98, 52, 255))
        fnt = S1.ft('lora_b', 52 * Z)
        tw = fnt.getlength(txt)
        d.text((x * Z - tw / 2, (y + dy) * Z), txt, font=fnt, fill=(250, 242, 224, 210), stroke_width=7 * Z, stroke_fill=(250, 242, 224, 210))
        d.text((x * Z - tw / 2, (y + dy) * Z), txt, font=fnt, fill=ink + (255,))
    ty, tb = cue('q_visit', 'yuruyerek', 3.5), cue('q_visit', 'binekle', 4.6)
    for (tt, txt, (x, y)) in ((ty, 'yürüyerek', (760, 760)), (tb, 'binekle', (330, 880))):
        a = fade(t, tt - 0.1, 0.35)
        if a > 0:
            chip(d, x, y, txt, a)
    a = fade(t, tc - 0.4, 0.4)
    if a > 0:
        fnt = S1.ft('nunito_b', 34 * Z)
        cw, gap = 118, 14
        x0 = (W - (7 * cw + 6 * gap)) / 2
        y = 1500
        hl = fade(t, tc, 0.3)
        for k, dname in enumerate(DAYS):
            x = x0 + k * (cw + gap)
            on = (k == 5)
            col = tuple(int(lerp(CREAM[i], GOLD[i], hl)) for i in range(3)) if on else CREAM
            d.rounded_rectangle([x * Z, (y - 40) * Z, (x + cw) * Z, (y + 40) * Z], radius=18 * Z, fill=_a(col, 0.92 * a),
                                outline=_a(BROWN, 0.9 * a), width=(5 if on and hl > 0.5 else 3) * Z)
            tw = fnt.getlength(dname)
            d.text(((x + cw / 2) * Z - tw / 2, (y - 24) * Z), dname, font=fnt, fill=_a(INK, a))
    f = S1.post().apply(im, wobble=False)
    tu = cue('q_visit', 'umre', 6.1)
    g = fade(t, tu, 0.6)
    if g > 0:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.hypot(xx - KUBA[0], yy - KUBA[1])
        ring = np.exp(-((rr - 60 - 30 * ((t - tu) % 1.6)) / 10) ** 2) * g * 0.8 + np.exp(-(rr / 70) ** 2) * g * 0.35
        f = 1 - (1 - f) * (1 - ring[..., None] * np.array([1.0, 0.78, 0.36], np.float32)[None, None])
    return np.clip(f, 0, 1).astype(np.float32)


# ---------- 7: Osmanlı: Kanûnî'nin tavanı ve minaresi; II. Mahmud'un kubbeleri ----------
def scene_ottoman(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(212, 202, p), lerp(100, 88, p), lerp(50, 44, p), (0, 2, 5), 46)
    sun, light = light_day()
    tm, tk = cue('q_ottoman', 'minare', 3.9), cue('q_ottoman', 'kubbe', 8.0)
    tmh = cue('q_ottoman', 'mahmud', 5.7)
    mn = 0.25 + 0.75 * ease((t - tm + 0.3) / 1.2)
    dm = ease((t - tmh - 0.2) / max(0.6, tk + 0.8 - tmh))
    objs = K.ottoman(cam, roof=1.0, domes=dm, minaret=mn) + K.village(cam, t, S1.visible, palms=True, near=False, houses=True, wells=False, far=330)
    f = render(cam, S2.day_bd(), light, FOG_DAY, objs, sun, 0.3)
    xy, z = cam.proj(np.array([(K.OTTO[0] - 0.6, K.OTTO[3] + 0.6, 26.0), (0, -13, 7.0)], float))
    items = [(xy[0][0], xy[0][1] - 40, 'minare', fade(t, tm + 0.8, 0.4) * (1 - fade(t, tmh, 0.4)), 36),
             (xy[1][0], xy[1][1] + 150, 'düz çatı', fade(t, 1.5, 0.4) * (1 - fade(t, tmh + 0.3, 0.4)), 36),
             (xy[1][0], xy[1][1] + 150, 'kubbeler', fade(t, tk, 0.4), 36)]
    return tag_on(f, items)


# ---------- 8: 1985: alan beş kat, dört köşede 47 m minare ----------
def outline_on(f, cam, rect, a, col=(150, 46, 32), width=6, dash=24):
    if a <= 0:
        return f
    x0, x1, y0, y1 = rect
    pts = []
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        for s in np.linspace(0, 1, 30):
            pts.append((lerp(ax, bx, s), lerp(ay, by, s), 0.1))
    return path_on(f, cam, pts, 1.0, col=col, width=width, dash=dash, head=False, a=a)


def scene_modern(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(206, 198, p), lerp(214, 196, p), lerp(104, 92, p), (0, 2, 10), 46)
    sun, light = light_day()
    tb, tm, t47 = cue('q_modern', 'bes', 3.3), cue('q_modern', 'minare', 4.8), cue('q_modern', 'mt', 5.7)
    ex = ease((t - tb + 0.4) / 1.1)
    grow = ease((t - tb - 0.4) / 1.3)
    domes = ease((t - tb - 1.4) / 1.4)
    mins = ease((t - tm) / 1.1)
    objs = K.modern(cam, grow=grow, minarets=mins, domes=domes) + K.village(cam, t, S1.visible, near=False, houses=False, wells=False, far=380)
    objs += K.city_modern(cam, S1.visible)
    under = [K.plaza()] + ([K.court_floor()] if grow > 0.3 else [])
    f = render(cam, S2.day_bd(), light, FOG_DAY, objs, sun, 0.3, sand=(0.84, 0.76, 0.64), under=under)
    f = outline_on(f, cam, K.OTTO, 1.0 - fade(t, tb + 1.6, 0.5), col=(120, 90, 60))
    r0, r1 = K.OTTO, K.MODERN
    rect = tuple(lerp(r0[i], r1[i], ex) for i in range(4))
    f = outline_on(f, cam, rect, fade(t, tb - 0.4, 0.3) * (1 - fade(t, tb + 1.8, 0.5)))
    mx, my = K.MIN_K[2]
    xy, z = cam.proj(np.array([(mx + 4, my, 0.0), (mx + 4, my, 47.0), (0, 0, 0)], float))
    items = [(xy[2][0], xy[2][1] - 10, '× 5', fade(t, tb + 0.6, 0.3) * (1 - fade(t, tb + 1.9, 0.4)), 48)]
    a47 = fade(t, t47 - 0.1, 0.35)
    if a47 > 0:
        im = to_im(f)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        (xa, ya), (xb, yb) = xy[0], xy[1]
        d.line([(xa + 26, ya), (xb + 26, yb)], fill=_a(INK, a47), width=4)
        for (xx, yy) in ((xa + 26, ya), (xb + 26, yb)):
            d.line([(xx - 14, yy), (xx + 14, yy)], fill=_a(INK, a47), width=4)
        im.alpha_composite(lay)
        f = to_f(im)
        items.append((xb + 96, (ya + yb) / 2, '47 m', a47, 44))
    return tag_on(f, items)


# ---------- 9: mermerler Türkiye'den ----------
TR_P = S1.mxy(32.6, 39.1)
MED_P = S1.mxy(39.611, 24.468)


def scene_marble(t, dur):
    im = S1.map_canvas()
    p = ease(t / max(dur, 1e-6))
    center = (lerp(1430, 1450, p), lerp(2310, 2337, p))
    scale = lerp(0.555, 0.575, p)
    cx, cy = center
    x0 = cx - (W / 2) / scale
    y0 = cy - (H * 0.52) / scale
    big = im.transform((W * Z, H * Z), Image.AFFINE, (1 / (scale * Z), 0, x0, 0, 1 / (scale * Z), y0), resample=Image.BICUBIC,
                       fillcolor=(236, 222, 190))
    d = ImageDraw.Draw(big, 'RGBA')
    X = S1.map_view_xf(center, scale)
    S2_ = lambda q: (X(q)[0] * Z, X(q)[1] * Z)
    ink = tuple(int(v * 255) for v in S1.INKM)
    red = (150, 46, 32)
    pts = S1.arc_pts(TR_P, MED_P, -0.22)
    s = ease((t - 0.15) / 1.6)
    n = max(2, int(len(pts) * s))
    seg = [S2_(q) for q in pts[:n]]
    acc = 0.0
    for k in range(len(seg) - 1):
        a_, b_ = seg[k], seg[k + 1]
        L = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        if int(acc / (24 * Z)) % 2 == 0:
            d.line([a_, b_], fill=red + (230,), width=6 * Z)
        acc += L
    hx, hy = seg[-1]
    bw = 30 * Z
    d.rounded_rectangle([hx - bw, hy - bw * 0.7, hx + bw, hy + bw * 0.7], radius=6 * Z, fill=(244, 242, 236, 255), outline=ink + (255,), width=3 * Z)
    d.line([(hx - bw * 0.6, hy - 6 * Z), (hx + bw * 0.2, hy + 8 * Z)], fill=(170, 168, 170, 255), width=2 * Z)
    d.line([(hx - bw * 0.1, hy - bw * 0.5), (hx + bw * 0.7, hy + 2 * Z)], fill=(170, 168, 170, 255), width=2 * Z)
    for (pp, txt, dy) in ((TR_P, 'Türkiye', -96), (MED_P, 'Medine', 34)):
        x, y = S2_(pp)
        d.ellipse([x - 11 * Z, y - 11 * Z, x + 11 * Z, y + 11 * Z], fill=red + (255,), outline=ink + (255,), width=3 * Z)
        fnt = S1.ft('lora_b', 54 * Z)
        tw = fnt.getlength(txt)
        d.text((x - tw / 2, y + dy * Z), txt, font=fnt, fill=(250, 242, 224, 210), stroke_width=7 * Z, stroke_fill=(250, 242, 224, 210))
        d.text((x - tw / 2, y + dy * Z), txt, font=fnt, fill=ink + (255,))
    f = S1.post().apply(big, wobble=False)
    return tag_on(np.clip(f, 0, 1).astype(np.float32), [(hx / Z + 110, hy / Z - 10, 'mermer', fade(t, cue('q_marble', 'tr', 0.9), 0.3), 38)])


# ---------- 10: kuşak yazısı (soyut süsleme) ve 1.400 m sayacı ----------
BAND_H = 300


def _band_strip():
    """Uzun kuşak: lacivert zemin, altın kenar ve rûmî kıvrım dalı (yazı yok)."""
    L = 5200
    im = Image.new('RGBA', (L, BAND_H), (28, 44, 86, 255))
    d = ImageDraw.Draw(im, 'RGBA')
    gold = (214, 172, 84, 255)
    for (y0, y1) in ((10, 22), (BAND_H - 22, BAND_H - 10)):
        d.rectangle([0, y0, L, y1], fill=gold)
    for x in range(0, L, 36):
        d.ellipse([x + 8, 30, x + 20, 42], fill=gold)
        d.ellipse([x + 8, BAND_H - 42, x + 20, BAND_H - 30], fill=gold)
    cy = BAND_H / 2
    per = 260.0
    pts = [(x, cy + 52 * math.sin(2 * math.pi * x / per)) for x in range(0, L, 4)]
    d.line(pts, fill=gold, width=9, joint='curve')
    for k in range(int(L / per) * 2 + 2):
        x = k * per / 2 + per / 4
        up = (k % 2 == 0)
        yb = cy + (52 if not up else -52) * 1.0
        sgn = -1 if up else 1
        # kıvrım (spiral)
        sp = []
        for j in range(60):
            a = j / 59 * 4.2
            r = 46 * (1 - j / 70)
            sp.append((x + r * math.cos(a + (0 if up else math.pi)), yb + sgn * (30 + r * math.sin(a))))
        d.line(sp, fill=gold, width=6, joint='curve')
        # yaprak (rûmî)
        lx, ly = x + 70, yb + sgn * 8
        d.polygon([(lx - 30, ly), (lx, ly + sgn * 44), (lx + 34, ly + sgn * 10), (lx + 6, ly + sgn * 16)], fill=gold)
    return im


def band_strip():
    return S1.cached_img('kuba_band_v1', _band_strip)


def scene_hat(t, dur):
    """Kuşak sağdan sola akar; kamış kalem sabit noktada altın süslemeyi 'yazar'; sayaç 1.400 m'ye çıkar."""
    bg = np.ones((H, W, 3), np.float32) * np.array([0.95, 0.94, 0.90], np.float32)
    st = PT.fbm(H // 4, W // 4, [(120, .6), (40, .4)], 81)
    st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    bg *= (0.95 + 0.06 * st)[..., None]
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    vig = np.clip(1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2) * 2.2, 0.6, 1)
    vig = np.asarray(Image.fromarray((vig * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    bg *= vig[..., None]
    im = to_im(bg)
    strip = band_strip()
    sc = 1.08
    bw, bh = W, int(BAND_H * sc)
    speed = 260.0
    off = int(t * speed)
    crop = strip.crop((off, 0, off + int(W / sc) + 2, BAND_H)).resize((bw, bh), Image.BICUBIC)
    empty = Image.new('RGBA', (bw, bh), (28, 44, 86, 255))
    ImageDraw.Draw(empty).rectangle([0, int(10 * sc), bw, int(22 * sc)], fill=(214, 172, 84, 255))
    ImageDraw.Draw(empty).rectangle([0, bh - int(22 * sc), bw, bh - int(10 * sc)], fill=(214, 172, 84, 255))
    y0 = int(H * 0.40)
    pen_x = int(lerp(W * 0.12, W * 0.64, ease(t / 0.9)))
    im.paste(empty, (0, y0))
    mask = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(mask).rectangle([0, 0, pen_x, bh], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6))
    im.paste(crop, (0, y0), mask)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, y0 - 4, W, y0], fill=(150, 120, 70, 120))
    d.rectangle([0, y0 + bh, W, y0 + bh + 4], fill=(150, 120, 70, 120))
    # kamış kalem: ucu çizginin başında, hafif inip kalkar
    hx = pen_x
    hy = y0 + bh * 0.5 + 56 * math.sin(2 * math.pi * (off / sc) / 260.0) * 0.9
    ang = math.radians(-58)
    L = 320
    tip = (hx, hy)
    end = (hx + L * math.cos(ang), hy + L * math.sin(ang))
    nx, ny = -math.sin(ang), math.cos(ang)
    d.polygon([tip, (tip[0] + 20 * math.cos(ang) + 10 * nx, tip[1] + 20 * math.sin(ang) + 10 * ny),
               (end[0] + 12 * nx, end[1] + 12 * ny), (end[0] - 12 * nx, end[1] - 12 * ny),
               (tip[0] + 20 * math.cos(ang) - 10 * nx, tip[1] + 20 * math.sin(ang) - 10 * ny)], fill=(158, 112, 62, 255), outline=INK + (255,))
    for k in range(5):
        u = 0.25 + 0.15 * k
        px, py = tip[0] + L * u * math.cos(ang), tip[1] + L * u * math.sin(ang)
        d.line([(px - 11 * nx, py - 11 * ny), (px + 11 * nx, py + 11 * ny)], fill=(110, 74, 40, 200), width=2)
    d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=(236, 196, 110, 220))
    val = int(round(1400 * ease(t / max(1.0, dur - 0.9)) / 10.0) * 10)
    txt = f'{val:,}'.replace(',', '.') + ' m'
    fnt = S1.ft('lora_b', 120)
    tw = fnt.getlength(txt)
    d.text((W / 2 - tw / 2, H * 0.80), txt, font=fnt, fill=(250, 242, 224, 230), stroke_width=10, stroke_fill=(250, 242, 224, 230))
    d.text((W / 2 - tw / 2, H * 0.80), txt, font=fnt, fill=INK + (255,))
    f2 = S1.ft('lora_sb', 38)
    sub = 'kûfî ≈ 1.200 m · celî sülüs ≈ 200 m'
    a = fade(t, 1.2, 0.5)
    tw2 = f2.getlength(sub)
    d.text((W / 2 - tw2 / 2, H * 0.80 + 150), sub, font=f2, fill=_a(BROWN, a))
    f3 = S1.ft('lora_i', 30)
    note = 'süsleme temsilîdir; yazı çizilmedi'
    tw3 = f3.getlength(note)
    d.text((W / 2 - tw3 / 2, y0 + bh + 26), note, font=f3, fill=_a(BROWN, 0.85))
    return to_f(im)


# ---------- 11: soru: akşam ışığında bugünkü yapı ----------
def scene_question(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = S3.cam_at(lerp(30, 40, p), lerp(240, 228, p), lerp(110, 104, p), (0, 0, 10), 46)
    sun, light = light_dusk(1.0)
    objs = K.modern(cam, lit=1.0) + K.village(cam, t, S1.visible, near=False, houses=False, wells=False, far=380) + K.city_modern(cam, S1.visible)
    under = [K.plaza(), K.court_floor()]
    f = render(cam, S2.dusk_bd(), light, FOG_DUSK, objs, sun, 0.2, sand=(0.74, 0.62, 0.52), under=under)
    return glow_on(f, cam, [((mx, my, 44.0), 3.0, 0.7) for (mx, my) in K.MIN_K])


SCENES = {'q_hook': scene_hook, 'q_oasis': scene_oasis, 'q_build': scene_build, 'q_first': scene_first, 'q_ayah': scene_ayah,
          'q_visit': scene_visit, 'q_ottoman': scene_ottoman, 'q_modern': scene_modern, 'q_marble': scene_marble,
          'q_hat': scene_hat, 'q_question': scene_question}
