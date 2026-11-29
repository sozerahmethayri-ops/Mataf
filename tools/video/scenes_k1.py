# Kâbe uzun video, 1. bölüm (16:9): "Kâbe'yi tanıyalım". render.py, EDL'deki sahne adıyla buradaki işlevi çağırır.
# 3B sahneler, planlar, kartlar ve haritalar kendi motorumuzla çizilir (sb/, scenes_v01). Pahalı 3B kareler bir kez
# 1,25 kat büyük çizilip saklanır; sahnede yavaş kaydırma ve üstüne çizilen etiketlerle oynar. Tam hareketli 3B yalnız
# giriş ve tavaf sahnesinde. Dört atmosfer görseli (vadi, Safâ-Merve, kumla örtülü kuyu, altın ve gümüş tel) ElevenLabs'te
# üretildi (proje sahibinin uzun video izni): yalnız manzara ve nesne; insan, Kâbe ve yazı yok; ekranda "temsilî" notu var.
# Kâbe'nin içi çizilmez: kaynaklara (TDV) göre yalnız plan.
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_v01 as S1  # noqa: E402
from sb.geo import Cam, Painter, Light, Obj, Face, nrm, bearing_dir  # noqa: E402
from sb import models as M  # noqa: E402
from sb import paint as PT  # noqa: E402

W, H, SS = S1.W, S1.H, S1.SS
ease, lerp, ft = S1.ease, S1.lerp, S1.ft
K1 = os.environ.get('SB_K1') or os.path.join(S1.WORK, 'k1')
TIM = json.load(open(os.path.join(K1, 'timing.json'), encoding='utf-8'))
AI = os.path.join(K1, 'ai')
STILLS = os.path.join(S1.CACHE, 'k1')
BIG = 1.25
BW, BH = int(W * BIG), int(H * BIG)
SCENES = {}

INK = (72, 40, 18)
CREAM = (247, 238, 217)
BROWN = (150, 98, 52)
RED = (150, 46, 32)
GREEN = (46, 120, 84)
GOLDC = (214, 168, 70)
BLUEC = (52, 104, 146)
GREY = (128, 120, 112)
SILVER = (205, 208, 212)


def cue(shot, name):
    return TIM['cues'][shot][name]


def fade(t, a, fin=0.45):
    return ease((t - a) / fin)


def win(t, a, b, fin=0.45, fout=0.45):
    return min(fade(t, a, fin), 1 - ease((t - b) / fout))


def _a(c, a):
    return tuple(int(v) for v in c[:3]) + (int(255 * max(0.0, min(1.0, a))),)


# ---------- üst katman: 2 kat çözünürlükte yazı, çizgi, işaret ----------
class Lay:
    def __init__(self):
        self.im = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def over(self, frame):
        lay = self.im.reduce(2)
        base = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        base.alpha_composite(lay)
        return np.asarray(base.convert('RGB'), np.float32) / 255.0


def blendpoly(L, pts, fill, outline=None, width=0):
    """Yarı saydam çokgen (2x koordinat): alttaki katmanla karıştırır (ImageDraw RGBA'da üzerine yazıyor)."""
    P = [(float(x), float(y)) for x, y in pts]
    xs, ys = [q[0] for q in P], [q[1] for q in P]
    x0, y0 = int(max(0, min(xs) - width - 2)), int(max(0, min(ys) - width - 2))
    x1, y1 = int(min(L.im.width, max(xs) + width + 3)), int(min(L.im.height, max(ys) + width + 3))
    if x1 <= x0 or y1 <= y0:
        return
    lay = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon([(x - x0, y - y0) for x, y in P], fill=fill, outline=outline, width=width)
    L.im.alpha_composite(lay, dest=(x0, y0))


def blend_draw(L, box, fn):
    """Kutu (2x koordinat) içinde ayrı katmana çizip karıştırır; fn(draw, ox, oy). Sonradan beliren yazı ve şekiller
    alttakini silmesin diye (ImageDraw RGBA'da saydam boyayı üzerine yazar, kartta delik açar)."""
    x0, y0 = int(max(0, box[0])), int(max(0, box[1]))
    x1, y1 = int(min(L.im.width, box[2])), int(min(L.im.height, box[3]))
    if x1 <= x0 or y1 <= y0:
        return
    lay = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay), x0, y0)
    L.im.alpha_composite(lay, dest=(x0, y0))


def text_blend(L, xy, text, font, fill):
    """Karıştırarak yazı (2x koordinat)."""
    if fill[3] <= 2:
        return
    x, y = xy
    tw = font.getlength(text)
    blend_draw(L, (x - 4, y - 4, x + tw + 8, y + font.size * 1.5), lambda d, ox, oy: d.text((x - ox, y - oy), text, font=font, fill=fill))


TAGK = 1.22   # telefonda okunsun diye etiketler biraz büyük


def tag(L, x, y, text, a, size=34, sub=None, anchor='c', fill=CREAM, col=INK, font='nunito_b', subcol=BROWN):
    """Krem zeminli etiket; anchor: c, l, r, t, b (etiketin hangi noktası x, y'de)."""
    if a <= 0.01:
        return None
    s2 = int(size * TAGK) * 2
    f = ft(font, s2)
    fs = ft('lora_i', int(s2 * 0.72)) if sub else None
    tw = f.getlength(text)
    sw = fs.getlength(sub) if sub else 0
    bw = max(tw, sw) + s2 * 1.0
    bh = s2 * (1.5 if not sub else 2.45)
    X, Y = x * 2, y * 2
    x0, y0 = {'c': (X - bw / 2, Y - bh / 2), 'l': (X, Y - bh / 2), 'r': (X - bw, Y - bh / 2),
              't': (X - bw / 2, Y), 'b': (X - bw / 2, Y - bh)}[anchor]
    d = L.d
    d.rounded_rectangle([x0 + 6, y0 + 10, x0 + bw + 6, y0 + bh + 10], radius=int(s2 * 0.5), fill=(25, 14, 6, int(80 * a)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(s2 * 0.5), fill=_a(fill, 0.95 * a), outline=_a(BROWN, 0.9 * a), width=4)
    d.text((x0 + (bw - tw) / 2, y0 + s2 * 0.16), text, font=f, fill=_a(col, a))
    if sub:
        d.text((x0 + (bw - sw) / 2, y0 + s2 * 1.38), sub, font=fs, fill=_a(subcol, a))
    return (x0 / 2, y0 / 2, (x0 + bw) / 2, (y0 + bh) / 2)


def dot(L, x, y, a, t=0.0, col=RED, r=9, ring=True):
    if a <= 0.01:
        return
    X, Y, R = x * 2, y * 2, r * 2
    if ring:
        pulse = 0.5 + 0.5 * math.sin(t * 4.0)
        rr = R * (1.7 + 0.9 * pulse)
        L.d.ellipse([X - rr, Y - rr, X + rr, Y + rr], outline=_a(col, 0.6 * a * (1 - 0.5 * pulse)), width=5)
    L.d.ellipse([X - R, Y - R, X + R, Y + R], fill=_a(col, a), outline=_a(CREAM, a), width=4)


def line(L, pts, a, col=INK, w=3.0, dash=0.0, head=False, frac=1.0, phase=0.0):
    """Çizgi (1x koordinat); dash: kesik boyu (px); frac: çizilen oran (0..1, ilerleyen çizgi)."""
    if a <= 0.01 or len(pts) < 2 or frac <= 0:
        return
    P = np.array(pts, np.float64) * 2
    seg = np.diff(P, axis=0)
    cum = np.r_[0, np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))]
    total = cum[-1] * min(1.0, frac)
    if not np.isfinite(total) or total > 30000:   # kameranın arkasına düşen nokta
        return
    n = max(2, int(total / 3))
    s = np.linspace(0, total, n)
    Q = np.c_[np.interp(s, cum, P[:, 0]), np.interp(s, cum, P[:, 1])]
    wd = max(1, int(w * 2))
    if dash:
        on = ((s + phase * 2) // (dash * 2 * 2)) % 2 == 0
        k = 0
        while k < n - 1:
            if on[k]:
                j = k
                while j < n - 1 and on[j + 1]:
                    j += 1
                if j > k:
                    L.d.line([tuple(q) for q in Q[k:j + 1]], fill=_a(col, a), width=wd, joint='curve')
                k = j + 1
            else:
                k += 1
    else:
        L.d.line([tuple(q) for q in Q], fill=_a(col, a), width=wd, joint='curve')
    if head and n > 4:
        q = Q[-1]
        p = Q[max(0, n - 8)]
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        Lh = wd * 5.5
        L.d.polygon([tuple(q), (q[0] - Lh * math.cos(ang - 0.45), q[1] - Lh * math.sin(ang - 0.45)),
                     (q[0] - Lh * math.cos(ang + 0.45), q[1] - Lh * math.sin(ang + 0.45))], fill=_a(col, a))


def callout(L, target, at, text, a, t=0.0, sub=None, size=32, col=RED, anchor='c'):
    """Hedefe ince çizgiyle bağlı etiket."""
    if a <= 0.01:
        return
    line(L, [at, target], a * 0.9, INK, 2.5)
    dot(L, target[0], target[1], a, t, col, r=7)
    tag(L, at[0], at[1], text, a, size=size, sub=sub, anchor=anchor)


def dim(L, p0, p1, text, a, off=(0, 0), size=30, sub=None):
    """Ölçü çizgisi: iki uçta dik çentik, ortada etiket."""
    if a <= 0.01:
        return
    line(L, [p0, p1], a, INK, 3)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    for p in (p0, p1):
        line(L, [(p[0] - nx * 13, p[1] - ny * 13), (p[0] + nx * 13, p[1] + ny * 13)], a, INK, 3)
    tag(L, (p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text, a, size=size, sub=sub)


def wrap_lines(text, f, maxw):
    out, cur = [], ''
    for w_ in text.split(' '):
        s = (cur + ' ' + w_).strip()
        if cur and f.getlength(s) > maxw:
            out.append(cur)
            cur = w_
        else:
            cur = s
    if cur:
        out.append(cur)
    return out


def note(L, text, a, size=26):
    """Sol altta küçük not (ör. temsilî görsel)."""
    if a <= 0.01:
        return
    f = ft('lora_i', size * 2)
    tw = f.getlength(text)
    x0, y0 = 36 * 2, (H - 36) * 2 - size * 2 * 1.5
    L.d.rounded_rectangle([x0, y0, x0 + tw + size * 2, y0 + size * 2 * 1.5], radius=size, fill=(25, 14, 6, int(120 * a)))
    L.d.text((x0 + size, y0 + size * 0.2 * 2), text, font=f, fill=(250, 244, 230, int(235 * a)))


def source(L, text, a, size=25, y=None):
    """Sağ altta kaynak satırı."""
    if a <= 0.01:
        return
    f = ft('lora_i', size * 2)
    tw = f.getlength(text)
    yb = (H - 36 if y is None else y) * 2
    x1 = (W - 36) * 2
    L.d.rounded_rectangle([x1 - tw - size * 2, yb - size * 2 * 1.5, x1, yb], radius=size, fill=(25, 14, 6, int(120 * a)))
    L.d.text((x1 - tw - size, yb - size * 2 * 1.3), text, font=f, fill=(250, 244, 230, int(235 * a)))


def ribbon(L, top, bottom, a, cy=H * 0.5, size=78):
    if a <= 0.01:
        return
    f1, f2 = ft('lora_b', size * 2), ft('lora_sb', int(size * 0.5) * 2)
    w1 = f1.getlength(top)
    w2 = f2.getlength(bottom) if bottom else 0
    bw = max(w1, w2) + 140 * 2
    bh = (size * 2.45 if bottom else size * 1.6) * 2
    x0, y0 = W - bw / 2, cy * 2 - bh / 2
    d = L.d
    d.rounded_rectangle([x0 + 10, y0 + 16, x0 + bw + 10, y0 + bh + 16], radius=56, fill=(20, 12, 5, int(100 * a)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=56, fill=_a(CREAM, 0.95 * a), outline=_a(BROWN, 0.9 * a), width=6)
    d.text((W - w1 / 2, y0 + size * 0.22 * 2), top, font=f1, fill=_a(INK, a))
    if bottom:
        d.text((W - w2 / 2, y0 + size * 1.55 * 2), bottom, font=f2, fill=_a((128, 66, 30), a))


# ---------- görüntü kaydırma (Ken Burns) ----------
def kb(img, p, z0, z1, c0=(0.5, 0.5), c1=(0.5, 0.5)):
    """img: PIL (16:9); z: yakınlık (1 = görüntünün tamamı); c: merkez (0..1). Kare ve görüntü→kare dönüşümü."""
    iw, ih = img.size
    z = lerp(z0, z1, p)
    vw, vh = iw / z, ih / z
    cx, cy = lerp(c0[0], c1[0], p) * iw, lerp(c0[1], c1[1], p) * ih
    x0 = min(max(cx - vw / 2, 0), iw - vw)
    y0 = min(max(cy - vh / 2, 0), ih - vh)
    k = W / vw
    out = img.transform((W, H), Image.AFFINE, (1 / k, 0, x0, 0, 1 / k, y0), resample=Image.BICUBIC)
    return np.asarray(out, np.float32) / 255.0, (lambda q: ((q[0] - x0) * k, (q[1] - y0) * k))


_MEM = {}


def ai_img(name):
    if name not in _MEM:
        _MEM[name] = Image.open(os.path.join(AI, name + '.png')).convert('RGB')
    return _MEM[name]


# ---------- 3B: ortak çizim ----------
def crowd(cam, t, n):
    objs = []
    for (rr, a0, sp, ph) in S1.PILGRIMS[:n]:
        om = 1.05 / rr * sp
        a = a0 + om * (t + 61.0)
        x, y = rr * math.cos(a) * 1.08, rr * math.sin(a)
        if S1.in_hijr(x, y) or rr < 10.5:
            continue
        c = np.array([x, y, 0.0])
        if cam.depth(c) < 3:
            continue
        vh = nrm([x - cam.pos[0], y - cam.pos[1], 0])
        rt = nrm(np.cross(vh, [0, 0, 1]))
        w_, h_ = 0.24, 1.45
        col = np.array([0.98, 0.97, 0.94]) if ph > 0.22 else (np.array([0.16, 0.15, 0.16]) if ph > 0.08 else np.array([0.55, 0.42, 0.36]))
        body = [c + rt * w_ * math.sin(q) + np.array([0, 0, h_ * (0.5 - 0.5 * math.cos(q))]) for q in np.linspace(0, math.pi, 7)]
        body = body + [c - rt * w_ * math.sin(q) + np.array([0, 0, h_ * (0.5 - 0.5 * math.cos(q))]) for q in np.linspace(math.pi, 0, 7)[1:-1]]
        hc = c + np.array([0, 0, h_ + 0.12])
        head = [hc + rt * 0.11 * math.cos(q) + np.array([0, 0, 0.12 * math.sin(q)]) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
        hcol = np.array([0.30, 0.22, 0.17]) if ph > 0.22 else col
        objs.append(Obj([Face(body, col, ink=False, two=True), Face(head, hcol, ink=False, two=True)], closed=False, sort=False, layer=2,
                        anchor=c + [0, 0, 0.8]))
    return objs


def stone_objs():
    objs = []
    for k in range(len(S1.LAYOUT)):
        if S1.in_door(k):
            continue
        i = S1.LAYOUT[k][0]
        _, cc, _, _ = S1.stone_key(k)
        objs.append(Obj(S1.stone_faces(k, M.stone_color(i, cc, k)), closed=True, layer=2))
    roof = Face([(p[0], p[1], M.HEIGHT) for p in M.BASE], np.array([0.44, 0.42, 0.40]))
    objs += [Obj([roof], closed=False, layer=2), Obj([S1.door_recess()], closed=False, layer=1.5), Obj(S1.door_faces(), closed=False, layer=3)]
    return objs


def render3d(cam, bd='modern', kiswa=None, band=True, stones=False, pilgrims=0, t=0.0, maqam=True, env=True, gold_door=False, door=True):
    if bd == 'golden':
        bdo = S1.golden_bd()
        sun = nrm((-0.8, -0.1, 0.28))
        light = Light(sun=sun, sun_col=(1.25, 0.92, 0.62), sky=(0.42, 0.42, 0.52), gnd=(0.5, 0.42, 0.36))
        fog = (np.array([0.98, 0.86, 0.70]), (80.0, 420.0))
        pav = ((0.96, 0.95, 0.93), (0.93, 0.92, 0.89))
    elif bd == 'rain':
        bdo = S1.sky_backdrop('k1_rain', [(0, (0.46, 0.50, 0.56)), (0.4, (0.62, 0.65, 0.68)), (0.53, (0.78, 0.78, 0.77)),
                                          (0.56, (0.80, 0.79, 0.77)), (1, (0.5, 0.48, 0.46))], cloud=(0.6, (0.70, 0.72, 0.75), 0.6),
                              ridge_cols=((0.58, 0.56, 0.55), (0.50, 0.48, 0.47)), yaw_deg=150, seed=33)
        sun = nrm((0.3, 0.5, 0.8))
        light = Light(sun=sun, sun_col=(0.62, 0.62, 0.66), sky=(0.55, 0.57, 0.62), gnd=(0.40, 0.40, 0.40))
        fog = (np.array([0.74, 0.75, 0.77]), (50.0, 300.0))
        pav = ((0.66, 0.66, 0.66), (0.64, 0.64, 0.64))
    else:
        bdo = S1.modern_bd()
        sun = nrm((0.55, 0.35, 0.75))
        light = Light(sun=sun, sun_col=(1.0, 0.93, 0.80), sky=(0.42, 0.46, 0.56), gnd=(0.42, 0.40, 0.36))
        fog = (np.array([0.90, 0.88, 0.84]), (70.0, 420.0))
        pav = ((0.80, 0.78, 0.74), (0.78, 0.76, 0.72))
    pt = Painter(cam, ss=SS, bg=bdo.view(cam, SS), ink_a=0.7)
    pt.fog = fog
    g = Obj([M.mataf_ground(paving=pav[0], sand=pav[1], r_mataf=60, tile=1.6, q=4, joint=0.94)], closed=False, layer=0)
    pt.draw(pt.order([g]), light)
    kf = M.kaaba_kiswa(band=band, color=kiswa, door=door)
    S1.cast_shadow(pt, kf[:4], sun, strength=0.3)
    objs = S1.modern_env(cam) if env else []
    if stones:
        objs += stone_objs()
    else:
        objs.append(Obj(kf, closed=True, layer=2, name='kaaba'))
        if gold_door:
            objs.append(Obj(S1.door_faces(), closed=False, layer=3))
    objs.append(Obj(M.hijr_wall(), closed=False, layer=2, anchor=(-2, 9, 0)))
    objs.append(Obj(M.shadirvan(), closed=False, layer=2))
    objs.append(Obj(mizab_faces(), closed=False, layer=2))
    if maqam:
        objs.append(S1.maqam_model(cam))
    if pilgrims:
        objs += crowd(cam, t, pilgrims)
    pt.draw(pt.order(objs), light)
    return np.clip(S1.post().apply(pt.img), 0, 1).astype(np.float32)


def mizab_faces():
    """Altın oluk: yandan da görünsün diye taban ve iki yan yüzlü oluk (models.mizab tek yüz)."""
    i = 1
    nn = M.wall_normal(i)
    tt = nrm(np.r_[M.BASE[2] - M.BASE[1], 0.0])
    b0 = M.at_wall(i, M.wall_len(i) / 2, 12.55)
    w, out, drop, dep = 0.24, nn * 2.0, np.array([0, 0, -0.3]), np.array([0, 0, 0.28])
    L0, R0 = b0 - tt * w, b0 + tt * w
    L1, R1 = L0 + out + drop, R0 + out + drop
    return [Face([L0, R0, R1, L1], M.GOLD * 0.85, two=True, inkw=0.6),
            Face([L0, L1, L1 + dep, L0 + dep], M.GOLD, two=True, inkw=0.6),
            Face([R0, R1, R1 + dep, R0 + dep], M.GOLD * 1.05, two=True, inkw=0.6)]


def cam_of(c, big=True):
    """c: (pusula açısı, hedeften uzaklık, kamera yüksekliği, hedef, görüş açısı)."""
    b, dist, h, tgt, fov = c
    p = bearing_dir(b) * dist
    return Cam((tgt[0] + p[0], tgt[1] + p[1], h), tgt, fov, BW if big else W, BH if big else H)


def wall_pt(i, u, z, out=0.0):
    return M.at_wall(i, u, z) + M.wall_normal(i) * out


ASWAD_DIR = nrm(np.r_[M.C['aswad'], 0])
ZAMZAM = M.C['aswad'] + ASWAD_DIR[:2] * 19.0
MAQAM = M.C['aswad'] + (M.C['iraqi'] - M.C['aswad']) / 12.86 * 4.9 + M.d(61) * 11
_t_door = wall_pt(0, 3.4, 3.4)
_t_multa = wall_pt(0, 1.6, 2.2)
_t_aswad = np.r_[M.C['aswad'], 1.5]
_t_shad = wall_pt(3, M.wall_len(3) - 2.2, 0.35)
_t_mizab = wall_pt(1, M.wall_len(1) / 2, 6.5, 3.0)
STILL_SPECS = {
    'dims_k': {'cam': (100, 34, 9.0, (0, 0, 6.2), 42)},
    'dims_s': {'cam': (100, 34, 9.0, (0, 0, 6.2), 42), 'kw': {'stones': True}},
    'shad': {'cam': (176, 6.5, 1.25, tuple(_t_shad), 40), 'kw': {'maqam': False}},
    'aswad_c': {'cam': (112, 6.8, 2.1, tuple(_t_aswad), 38), 'kw': {'maqam': False}},
    'door_c': {'cam': (74, 15, 3.6, tuple(_t_door), 40), 'kw': {'gold_door': True, 'maqam': False}},
    'multa_c': {'cam': (86, 10, 2.8, tuple(_t_multa), 42), 'kw': {'gold_door': True, 'maqam': False}},
    'hijr_c': {'cam': (322, 30, 17, (-4.0, 7.0, 1.0), 42)},
    'mizab_c': {'cam': (282, 22, 9.0, tuple(_t_mizab), 46), 'kw': {'bd': 'rain', 'maqam': False}},
    'maqam_c': {'cam': (58, 33, 9.0, (2.5, 1.0, 3.5), 42)},
    'kis_black': {'cam': (96, 29, 5.5, (0, 0, 7.0), 44)},
    'kis_white': {'cam': (96, 29, 5.5, (0, 0, 7.0), 44), 'kw': {'kiswa': (0.93, 0.91, 0.86), 'band': False, 'door': False}},
    'kis_red': {'cam': (96, 29, 5.5, (0, 0, 7.0), 44), 'kw': {'kiswa': (0.58, 0.13, 0.11), 'band': False, 'door': False}},
    'kis_green': {'cam': (96, 29, 5.5, (0, 0, 7.0), 44), 'kw': {'kiswa': (0.17, 0.38, 0.24), 'band': False, 'door': False}},
    'wide_gold': {'cam': (14, 62, 22, (0, 0, 5.0), 44), 'kw': {'bd': 'golden', 'pilgrims': 1100, 't': 2.0}},
    'crowd': {'cam': (118, 24, 5.5, (6.0, -2.0, 2.0), 44), 'kw': {'pilgrims': 1100, 't': 1.0}},
}


class Big:
    """Saklanacak kare 1,25 kat büyük çizilir (scenes_v01'in boyut ve önbellek değişkenleri geçici değişir)."""

    def __enter__(self):
        self.sv = (S1.W, S1.H, S1.CACHE, dict(S1._POST), dict(S1._BD))
        S1.W, S1.H = BW, BH
        S1.CACHE = os.path.join(self.sv[2], f'{BW}x{BH}')
        S1._POST.clear()
        S1._BD.clear()
        return self

    def __exit__(self, *a):
        S1.W, S1.H, S1.CACHE = self.sv[:3]
        S1._POST.clear()
        S1._POST.update(self.sv[3])
        S1._BD.clear()
        S1._BD.update(self.sv[4])


def still(key):
    if key in _MEM:
        return _MEM[key]
    os.makedirs(STILLS, exist_ok=True)
    path = os.path.join(STILLS, key + '.png')
    if not os.path.exists(path):
        spec = STILL_SPECS[key]
        with Big():
            f = render3d(cam_of(spec['cam']), **spec.get('kw', {}))
        tmp = path + f'.{os.getpid()}.tmp.png'
        Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).save(tmp)
        os.replace(tmp, path)
    _MEM[key] = Image.open(path).convert('RGB')
    return _MEM[key]


def sproj(key, pts):
    """Saklanmış karenin kamerasıyla dünya noktası → kare pikseli (BW×BH)."""
    xy, z = cam_of(STILL_SPECS[key]['cam']).proj(np.array(pts, np.float64))
    return [tuple(p) for p in xy]


def blurred(key, k=0.55):
    nm = 'blur_' + key
    if nm not in _MEM:
        im = still(key).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9))
        _MEM[nm] = np.asarray(im, np.float32) / 255.0 * k
    return _MEM[nm]


# ---------- parşömen ve plan ----------
def parchment():
    if 'parch' not in _MEM:
        def make():
            c = np.ones((H, W, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
            st = PT.fbm(H, W, [(400, .5), (150, .3), (60, .2)], 61)
            c *= (0.95 + 0.08 * st)[..., None]
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            v = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
            c *= (1 - 0.12 * np.clip(v - 0.3, 0, 1))[..., None]
            return c
        _MEM['parch'] = S1.cached_arr('k1_parch', make)
    return _MEM['parch']


def PX(s, c=(0.0, 0.0), at=(W * 0.5, H * 0.53)):
    return lambda p: (at[0] + (p[0] - c[0]) * s, at[1] - (p[1] - c[1]) * s)


def _pp(X, pts):
    return [tuple(np.array(X(p)) * 2) for p in pts]


def plan_kaaba(L, X, a=1.0, hijr=True, door=True, aswad=True):
    d = L.d
    P = _pp(X, M.BASE)
    if hijr:
        o, i = M.hijr_ring()
        poly = _pp(X, o) + _pp(X, i[::-1])
        d.polygon(poly, fill=_a((238, 233, 222), a), outline=_a(INK, a), width=4)
    blendpoly(L, [(x + 10, y + 14) for x, y in P], (40, 25, 10, int(60 * a)))
    d.polygon(P, fill=_a((24, 22, 24), a), outline=_a(INK, a), width=5)
    if door:
        A = M.at_wall(0, M.DOOR_U[0])[:2] + M.wall_normal(0)[:2] * 0.35
        B = M.at_wall(0, M.DOOR_U[1])[:2] + M.wall_normal(0)[:2] * 0.35
        d.line(_pp(X, [A, B]), fill=_a(GOLDC, a), width=12)
    if aswad:
        x, y = np.array(X(M.C['aswad'])) * 2
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=_a((70, 30, 26), a), outline=_a(SILVER, a), width=5)


def compass(L, a, cx=W - 120, cy=130, R=62):
    if a <= 0.01:
        return
    d = L.d
    X, Y = cx * 2, cy * 2
    for ang, ln in ((0, R), (90, R * 0.7), (180, R * 0.7), (270, R * 0.7)):
        r_ = math.radians(ang)
        tip = (X + 2 * ln * math.sin(r_), Y - 2 * ln * math.cos(r_))
        l1 = (X + 24 * math.sin(r_ + 1.57), Y - 24 * math.cos(r_ + 1.57))
        l2 = (X + 24 * math.sin(r_ - 1.57), Y - 24 * math.cos(r_ - 1.57))
        d.polygon([tip, l1, (X, Y)], fill=_a(INK, 0.9 * a))
        d.polygon([tip, l2, (X, Y)], fill=_a((200, 170, 120), 0.9 * a), outline=_a(INK, 0.9 * a))
    f = ft('lora_b', 52)
    for txt, ang in (('K', 0), ('D', 90), ('G', 180), ('B', 270)):
        r_ = math.radians(ang)
        tx, ty = X + 2 * (R + 30) * math.sin(r_), Y - 2 * (R + 30) * math.cos(r_)
        tw = f.getlength(txt)
        d.text((tx - tw / 2, ty - 34), txt, font=f, fill=_a(INK, a))


CORNER_TXT = {'aswad': ('Hacerülesved köşesi', 'doğu'), 'yamani': ('Rükn-i Yemânî', 'güney'),
              'shami': ('Rükn-i Şâmî', 'batı'), 'iraqi': ('Rükn-i Irâkî', 'kuzey')}


def corner_at(X, k, out=4.6):
    c = M.C[k]
    return X(c + nrm(c) * out), X(c)


def plan_frame():
    return parchment().copy()


# ---------- sahneler ----------
# hook: tam hareketli 3B, altın saat; dört köşe, ikisi parlar
def scene_hook(t, dur):
    p = ease(t / max(dur, 1e-6))
    cam = Cam(np.r_[bearing_dir(lerp(28, 46, p)) * lerp(64, 54, p), lerp(29, 23, p)], (0, 0, lerp(4.0, 5.0, p)), 44, W, H)
    f = render3d(cam, bd='golden', pilgrims=1100, t=t)
    L = Lay()
    c = lambda k: tuple(cam.proj(np.array([np.r_[M.C[k], M.HEIGHT + 0.1]]))[0][0])
    t0 = cue('hook', 'dort')
    t1 = cue('hook', 'iki')
    fo = 1 - ease((t - cue('hook', 'bolum') - 0.4) / 0.6)
    for j, k in enumerate(('aswad', 'iraqi', 'shami', 'yamani')):
        a = fade(t, t0 + j * 0.28, 0.3) * fo
        on = k in ('aswad', 'yamani')
        col = RED if t < t1 else (GREEN if on else GREY)
        sc = 1.0 if t < t1 or on else 0.75
        x, y = c(k)
        dot(L, x, y, a * (1.0 if on or t < t1 else 0.6), t, col, r=int(11 * sc))
    if t > t1:
        a = fade(t, t1, 0.4) * fo
        x, y = c('aswad')
        tag(L, x - 34, y + 20, 'Hacerülesved', a, size=28, anchor='r')
        x, y = c('yamani')
        tag(L, x, y - 40, 'Rükn-i Yemânî', a, size=28, anchor='b')
    qa = win(t, cue('hook', 'neden'), cue('hook', 'bolum') + 0.2, 0.3, 0.4)
    if qa > 0:
        f2 = ft('lora_b', 260)
        x, y = cam.proj(np.array([[0, 0, M.HEIGHT + 7.5]]))[0][0]
        L.d.text((x * 2 - f2.getlength('?') / 2 + 8, y * 2 - 200 + 10), '?', font=f2, fill=(25, 14, 6, int(90 * qa)))
        L.d.text((x * 2 - f2.getlength('?') / 2, y * 2 - 200), '?', font=f2, fill=_a(CREAM, qa), stroke_width=8, stroke_fill=_a(INK, qa))
    ribbon(L, "Kâbe'yi Tanıyalım", '1. Bölüm · Köşe köşe, taş taş', win(t, cue('hook', 'bolum'), cue('hook', 'kapi') - 0.3, 0.5, 0.5), cy=H * 0.2)
    items = [('kapi', 'Kapı', wall_pt(0, 3.4, 5.4, 0.2)), ('oluk', 'Altın Oluk', wall_pt(1, M.wall_len(1) / 2, 12.5, 1.6)),
             ('hicr', 'Hicr', np.r_[(M.C['iraqi'] + M.C['shami']) / 2 + M.wall_normal(1)[:2] * 6.0, 1.3]),
             ('makam', 'Makam-ı İbrâhim', np.r_[MAQAM, 2.4]), ('zemzem', 'Zemzem', np.r_[ZAMZAM, 0.2])]
    for j, (cn, txt, P) in enumerate(items):
        ta = cue('hook', cn)
        a = win(t, ta, ta + 2.6, 0.3, 0.5) if j < len(items) - 1 else win(t, ta, dur - 0.2, 0.3, 0.4)
        if a <= 0:
            continue
        xy, z = cam.proj(np.array([P]))
        if z[0] < 1:
            continue
        x, y = float(xy[0][0]), float(xy[0][1])
        callout(L, (x, y), (x, y - 120), txt, a, t, size=30)
    return L.over(f)


# Kâbe = küp: mürekkeple çizilen küp, kâbeye dönüşür; adları
def iso(p, o=(W * 0.32, H * 0.6), s=26.0):
    x, y, z = p
    return (o[0] + (x - y) * s * 0.866, o[1] + (x + y) * s * 0.5 - z * s)


def scene_cube(t, dur):
    f = plan_frame()
    L = Lay()
    a0 = fade(t, 0.1, 0.4)
    bx, by, bz = 12.0, 10.7, 15.0
    V = {k: iso(v) for k, v in {'000': (0, 0, 0), '100': (bx, 0, 0), '010': (0, by, 0), '110': (bx, by, 0), '001': (0, 0, bz),
                                  '101': (bx, 0, bz), '011': (0, by, bz), '111': (bx, by, bz)}.items()}
    fill = fade(t, cue('cube', 'kup') + 0.8, 1.2)
    d = L.d
    if fill > 0:
        for face, sh in ((('100', '110', '111', '101'), 0.75), (('010', '110', '111', '011'), 0.55), (('001', '101', '111', '011'), 1.0)):
            col = (int(30 * sh) + 8, int(28 * sh) + 8, int(30 * sh) + 10)
            d.polygon([tuple(np.array(V[k]) * 2) for k in face], fill=_a(col, fill))
        # altın kuşak (soyut)
        for (pa, pb) in ((('100', '110'), ('101', '111')), (('010', '110'), ('011', '111'))):
            z0, z1 = 0.65, 0.72
            q = [np.array(V[pa[0]]) + (np.array(V[pb[0]]) - np.array(V[pa[0]])) * z0, np.array(V[pa[1]]) + (np.array(V[pb[1]]) - np.array(V[pa[1]])) * z0,
                 np.array(V[pa[1]]) + (np.array(V[pb[1]]) - np.array(V[pa[1]])) * z1, np.array(V[pa[0]]) + (np.array(V[pb[0]]) - np.array(V[pa[0]])) * z1]
            d.polygon([tuple(v * 2) for v in q], fill=_a(GOLDC, fill))
    edges = [('000', '100'), ('100', '110'), ('110', '010'), ('010', '000'), ('000', '001'), ('100', '101'), ('110', '111'), ('010', '011'),
             ('001', '101'), ('101', '111'), ('111', '011'), ('011', '001')]
    hidden = {('000', '100'), ('010', '000'), ('000', '001')}
    for j, e in enumerate(edges):
        fr = ease((t - 0.3 - j * 0.12) / 0.5)
        line(L, [V[e[0]], V[e[1]]], a0 * (0.45 if e in hidden else 1.0), INK, 4, dash=6 if e in hidden else 0, frac=fr)
    f1, f2 = ft('lora_b', 58 * 2), ft('lora_i', 40 * 2)
    xT = W * 0.58
    a = fade(t, cue('cube', 'kup') - 0.3, 0.5)
    d.text((xT * 2, H * 0.2 * 2), 'ka‘be', font=f1, fill=_a(INK, a))
    d.text((xT * 2, H * 0.2 * 2 + 150), '«küp şeklinde nesne»', font=f2, fill=_a(BROWN, a))
    a = fade(t, cue('cube', 'iki'), 0.45)
    tag(L, xT, H * 0.47, "Kur'an'da adı iki kez geçer", a, size=30, sub='Mâide 5/95, 97', anchor='l')
    a = fade(t, cue('cube', 'beyt'), 0.45)
    tag(L, xT, H * 0.64, 'Beyt · Beytullah', a, size=30, sub='Bakara 2/125 ve başka yerler', anchor='l')
    a = fade(t, cue('cube', 'atik'), 0.45)
    tag(L, xT, H * 0.8, 'Beyt-i Atîk · «Eski Ev»', a, size=30, sub='Hac 22/29, 33', anchor='l')
    source(L, "TDV İslâm Ansiklopedisi, «Kâbe»", fade(t, 1.0, 0.6))
    return L.over(f)


# kartlar (âyet, hadis): bulanık arka plan üstünde parşömen kart
def card(t, dur, text, src, bgkey='wide_gold', extra=(), size=50, bg=None):
    f = blurred(bgkey) if bg is None else bg
    L = Lay()
    a = fade(t, 0.15, 0.6)
    d = L.d
    fT = ft('lora_i', size * 2)
    lines = wrap_lines(text, fT, (W * 0.66) * 2)
    lh = size * 2 * 1.32
    ex_h = sum(110 * 2 if e[3] else 80 * 2 for e in extra)
    bh = lh * len(lines) + 150 * 2 + ex_h
    bw = W * 0.76 * 2
    x0, y0 = W - bw / 2, H - bh / 2
    d.rounded_rectangle([x0 + 12, y0 + 18, x0 + bw + 12, y0 + bh + 18], radius=60, fill=(10, 6, 2, int(110 * a)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=60, fill=_a((248, 240, 222), 0.97 * a), outline=_a(BROWN, a), width=6)
    d.rounded_rectangle([x0 + 22, y0 + 22, x0 + bw - 22, y0 + bh - 22], radius=46, outline=_a((196, 160, 110), a), width=3)
    y = y0 + 70
    for ln in lines:
        tw = fT.getlength(ln)
        d.text((W - tw / 2, y), ln, font=fT, fill=_a(INK, a))
        y += lh
    fS = ft('nunito_b', 26 * 2)
    tw = fS.getlength(src)
    d.text((W - tw / 2, y + 16), src, font=fS, fill=_a(BROWN, a))
    y += 120
    for (ta, txt, sub, big) in extra:
        b = fade(t, ta, 0.5)
        fE = ft('nunito_b', (34 if big else 28) * 2)
        tw = fE.getlength(txt)
        text_blend(L, (W - tw / 2, y + 24), txt, fE, _a(INK, b))
        if sub:
            fsb = ft('lora_i', 24 * 2)
            sw = fsb.getlength(sub)
            text_blend(L, (W - sw / 2, y + 24 + 88), sub, fsb, _a(BROWN, b))
        y += 110 * 2 if big else 80 * 2
    return L.over(f)


def scene_ayah396(t, dur):
    return card(t, dur, "Doğrusu insanlar için ilk kurulan ev, Mekke'de, dünyalar için mübarek ve doğru yol gösteren Kabe'dir.",
                'Âl-i İmrân 3/96 · Diyanet İşleri meali')


def scene_aisha(t, dur):
    return card(t, dur, "«Kavmin küfür dönemine yakın olmasaydı, Kâbe'yi yıktırır, İbrâhim'in temelleri üzerine yeniden yaptırırdım.»",
                'Peygamberimizin Hz. Âişe’ye sözü · Buhârî, Hac, 42 (TDV, «Hicr»)')


def scene_omar(t, dur):
    return card(t, dur, "«Senin zarar ya da fayda vermeyen bir taş olduğunu biliyorum. Resûlullah'ı seni öperken görmeseydim, seni öpmezdim.»",
                'Hz. Ömer · Buhârî, Hac, 57; Müslim, Hac, 249-250 (TDV, «Hacerülesved»)', bgkey='aswad_c')


def scene_ayah2125(t, dur):
    ex = [(cue('ayah2125', 'veda'), 'Vedâ haccında: tavaftan sonra Makam’ın arkasında iki rekât', 'Buhârî, Salât, 30 (TDV, «Makām-ı İbrâhim»)', True),
          (cue('ayah2125', 'mustehap'), 'Orada kılmak müstehap; kalabalıkta Mescid-i Harâm’ın her yerinde kılınır', None, False)]
    return card(t, dur, "İbrâhim'in makamını namaz yeri edinin.", 'Bakara 2/125 · Diyanet İşleri meali', bgkey='maqam_c', extra=ex, size=56)


def ripple_bg(t):
    c = np.ones((H, W, 3), np.float32) * np.array([0.10, 0.24, 0.30], np.float32)
    im = Image.fromarray((c * 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(9):
        ph = (t * 0.22 + k / 9) % 1.0
        r = 80 + ph * 1100
        a = int(110 * (1 - ph))
        d.ellipse([W / 2 - r, H * 0.5 - r * 0.45, W / 2 + r, H * 0.5 + r * 0.45], outline=(170, 215, 225, a), width=5)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


def scene_zamzam_hadith(t, dur):
    return card(t, dur, "«Allah İsmâil'in annesine rahmet eylesin; eğer suyun önünü kapatmasaydı Zemzem, şarıl şarıl akıp giden bir ırmak olurdu.»",
                'Buhârî, Enbiyâ, 9 (TDV, «Zemzem»)', bg=ripple_bg(t))


# ölçüler: örtülü kare → taşlar; ölçü çizgileri, 1614 taş
def scene_dims(t, dur):
    p = ease(t / dur)
    tb = cue('dims', 'bazalt')
    k = ease((t - tb) / 1.6)
    A, xf = kb(still('dims_k'), p, 1.0, 1.1, (0.5, 0.56), (0.52, 0.52))
    if k > 0:
        B, _ = kb(still('dims_s'), p, 1.0, 1.1, (0.5, 0.56), (0.52, 0.52))
        A = A * (1 - k) + B * k
    L = Lay()
    key = 'dims_k'
    q = lambda P: xf(sproj(key, [P])[0])
    fo = 1 - ease((t - tb) / 0.6)
    out0, out3 = M.wall_normal(0) * 1.6, M.wall_normal(3) * 1.6
    a = fade(t, cue('dims', 'uzun'), 0.4) * fo
    dim(L, q(np.r_[M.C['aswad'], 0] + out0), q(np.r_[M.C['iraqi'], 0] + out0), '≈ 12 m', a, off=(0, 0))
    a = fade(t, cue('dims', 'kisa'), 0.4) * fo
    dim(L, q(np.r_[M.C['yamani'], 0] + out3), q(np.r_[M.C['aswad'], 0] + out3), '≈ 10,7 m', a)
    a = fade(t, cue('dims', 'yuk'), 0.4) * fo
    oa = np.r_[ASWAD_DIR[:2] * 1.8, 0]
    dim(L, q(np.r_[M.C['aswad'], 0] + oa), q(np.r_[M.C['aswad'], M.HEIGHT] + oa), '15 m', a, off=(70, 0))
    a = win(t, cue('dims', 'temel'), cue('dims', 'uzun') - 0.2, 0.4, 0.4)
    P = q(np.r_[(M.C['aswad'] + M.C['yamani']) / 2, 0] + out3 * 0.4)
    callout(L, P, (P[0] + 40, P[1] + 110), 'temeller ≈ 1,5 m genişliğinde', a, t, size=28)
    a = win(t, cue('dims', 'kalin'), tb, 0.4, 0.4)
    P = q(np.r_[M.C['aswad'], M.HEIGHT])
    tag(L, P[0], P[1] - 70, 'duvar kalınlığı 1,25 m', a, size=28, anchor='b')
    a = fade(t, tb + 0.6, 0.5)
    tag(L, W * 0.5, H * 0.1, 'Mekke dağlarının bazalt taşı', a, size=32, anchor='c')
    ta = cue('dims', 'tas')
    a = fade(t, ta - 0.3, 0.4)
    if a > 0:
        n = int(1614 * ease((t - ta + 0.3) / 1.4))
        tag(L, W * 0.5, H * 0.86, f'{n:,}'.replace(',', '.') + ' taş', a, size=54, sub='dış yüzlerde, değişik boyutlarda')
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe»', fade(t, 0.8, 0.6), y=H - 36 if a <= 0 else 70)
    return L.over(A)


def scene_shadirvan(t, dur):
    p = ease(t / dur)
    f, xf = kb(still('shad'), p, 1.0, 1.12, (0.5, 0.6), (0.48, 0.62))
    L = Lay()
    key = 'shad'
    q = lambda P: xf(sproj(key, [P])[0])
    i = 3
    Lw = M.wall_len(i)
    nn = M.wall_normal(i)
    P = q(M.at_wall(i, Lw - 3.4, 0.16) + nn * 0.25)
    callout(L, P, (P[0] - 260, P[1] - 180), 'Şâzervân', fade(t, cue('shadirvan', 'sazervan') - 0.3, 0.4), t, sub='45° eğimli mermer etek', size=36)
    a = fade(t, cue('shadirvan', 'halka'), 0.4)
    for u in np.arange(Lw - 6.5, Lw - 0.5, 0.75):
        x, y = q(M.at_wall(i, u, 0.33) + nn * 0.02)
        dot(L, x, y, a, 0, (176, 120, 60), r=5, ring=False)
    P = q(M.at_wall(i, Lw - 1.7, 0.33))
    tag(L, P[0] + 120, P[1] + 120, 'örtünün bakır halkaları', a, size=28)
    return L.over(f)


def scene_corners(t, dur):
    s = lerp(22.5, 24.5, ease(t / dur))
    X = PX(s, (0.0, 0.0), at=(W * 0.5, H * 0.49))
    f = plan_frame()
    L = Lay()
    a0 = fade(t, 0.1, 0.5)
    tc = cue('corners', 'cizgi')
    for k in ('aswad', 'yamani', 'shami', 'iraqi'):
        c = M.C[k]
        fr = ease((t - tc) / 1.2)
        line(L, [X((0, 0)), X(c * 2.1)], a0 * 0.85, RED, 2.5, dash=5, frac=fr)
    plan_kaaba(L, X, a0)
    compass(L, fade(t, tc, 0.6))
    for k in ('aswad', 'yamani', 'shami', 'iraqi'):
        a = fade(t, cue('corners', k), 0.4)
        at, c = corner_at(X, k, 6.8)
        txt, sub = CORNER_TXT[k]
        dot(L, c[0], c[1], a, t, RED, r=8)
        tag(L, at[0], at[1], txt, a, size=30, sub=sub)
    a = fade(t, cue('corners', 'yemen'), 0.4)
    yt, _ = corner_at(X, 'yamani', 6.8)
    line(L, [(yt[0] + 210, yt[1] - 40), (yt[0] + 210, yt[1] + 40)], a, BLUEC, 4, head=True)
    tag(L, yt[0] + 250, yt[1], "Yemen'e bakar", a, size=26, col=BLUEC, anchor='l')
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe»', fade(t, 1.0, 0.6))
    return L.over(f)


def plan_corner_tags(L, X, a, dim_k=()):
    for k in ('aswad', 'yamani', 'shami', 'iraqi'):
        at, c = corner_at(X, k, 6.8)
        txt, sub = CORNER_TXT[k]
        b = a * (0.45 if k in dim_k else 1.0)
        tag(L, at[0], at[1], txt, b, size=30, sub=sub)


def scene_istilam(t, dur):
    X = PX(24.5, (0.0, 0.0), at=(W * 0.5, H * 0.49))
    f = plan_frame()
    L = Lay()
    plan_kaaba(L, X)
    compass(L, 1.0)
    to = cue('istilam', 'oteki')
    OFF = {'aswad': (0, 100, 'c'), 'yamani': (150, 0, 'l'), 'shami': (0, 100, 'c'), 'iraqi': (150, 0, 'l')}
    plan_corner_tags(L, X, 1.0, dim_k=('shami', 'iraqi') if t > to else ())
    for k, cn, txt in (('aswad', 'selam', 'selamlanır (istilâm)'), ('yamani', 'yemani', 'imkân varsa el sürülür')):
        a = fade(t, cue('istilam', cn), 0.35)
        at, c = corner_at(X, k, 6.8)
        dot(L, c[0], c[1], a, t, GREEN, r=11)
        ox, oy, an = OFF[k]
        tag(L, at[0] + ox, at[1] + oy, txt, a, size=27, fill=(225, 240, 228), col=(30, 80, 56), anchor=an)
    a = fade(t, to, 0.4)
    for k in ('shami', 'iraqi'):
        at, c = corner_at(X, k, 6.8)
        dot(L, c[0], c[1], a, 0, GREY, r=8, ring=False)
        ox, oy, an = OFF[k]
        tag(L, at[0] + ox, at[1] + oy, 'dokunulmaz', a, size=27, fill=(232, 228, 222), col=(90, 84, 78), anchor=an)
    return L.over(f)


def ibrahim_line(L, X, a, frac=1.0, col=RED):
    P = [X(p) for p in S1.IBRAHIM] + [X(S1.IBRAHIM[0])]
    line(L, P, a, col, 4, dash=7, frac=frac)


def scene_foundation(t, dur):
    e0 = ease(t / 2.5)
    X = PX(lerp(26.0, 22.0, e0), (lerp(0.0, -2.2, e0), lerp(0.0, 3.2, e0)))
    f = plan_frame()
    L = Lay()
    plan_kaaba(L, X)
    compass(L, 1.0)
    plan_corner_tags(L, X, 1.0 - ease((t - 1.0) / 0.6))
    tt = cue('foundation', 'temel')
    a = fade(t, tt, 0.4)
    ibrahim_line(L, X, a, ease((t - tt) / 1.6))
    for k, kk in (('iraqi', 1), ('shami', 2)):
        cur = X(M.C[k])
        org = X(S1.IBRAHIM[kk])
        b = fade(t, tt + 1.4, 0.4)
        line(L, [cur, org], b, RED, 3, head=True)
        dot(L, org[0], org[1], b, t, RED, r=8)
    lm = X((S1.IBRAHIM[1] + S1.IBRAHIM[2]) / 2)
    mid = X((S1.IBRAHIM[1] + S1.IBRAHIM[2]) / 2 + M.wall_normal(1)[:2] * 12.5)
    line(L, [mid, lm], a * 0.9, INK, 2.5)
    tag(L, mid[0], mid[1], "Hz. İbrâhim'in temelleri", a, size=30, col=RED)
    tk = cue('foundation', 'kureys')
    tag(L, W * 0.2, H * 0.84, '605 · Kureyş yeniden yaptı', fade(t, tk, 0.4), size=30, sub='topladığı para yetmedi')
    ts_ = cue('foundation', 'kisa')
    b = fade(t, ts_, 0.6)
    if b > 0:
        poly = [M.C['iraqi'], S1.IBRAHIM[1], S1.IBRAHIM[2], M.C['shami']]
        blendpoly(L, _pp(X, poly), (150, 46, 32, int(70 * b)))
        c = X(sum(poly) / 4)
        line(L, [(c[0] - 250, c[1] + 170), c], b * 0.9, INK, 2.5)
        tag(L, c[0] - 250, c[1] + 170, 'dışarıda kalan kısım', b, size=26, fill=(250, 226, 214), col=RED)
    source(L, "İbn Ömer'in yorumu: Buhârî, Hac, 42", fade(t, tt, 0.6))
    return L.over(f)


# Hacerülesved: yakın plan, gümüş çerçeve üstte 2B
def draw_aswad(L, x, y, r, a, cracks=0.0, split=0.0, frame=1.0, seed=3):
    """x, y: merkez (1x), r: yarıçap (px). Taş: koyu kırmızımsı siyah, parçalı; gümüş çerçeve."""
    if a <= 0.01:
        return
    d = L.d
    X, Y, R = x * 2, y * 2, r * 2
    rng = np.random.default_rng(seed)
    if frame > 0:
        fr = R * 1.55
        d.ellipse([X - fr * 0.82, Y - fr, X + fr * 0.82, Y + fr], fill=_a((70, 72, 78), a * frame), outline=_a((235, 236, 238), a * frame), width=int(R * 0.12))
        d.ellipse([X - fr * 0.62, Y - fr * 0.8, X + fr * 0.62, Y + fr * 0.8], fill=_a((150, 152, 158), a * frame))
    pieces = [(-0.35, -0.1), (0.3, -0.25), (0.05, 0.38)]
    for j, (ox, oy) in enumerate(pieces):
        ddx, ddy = ox * split * R * 0.6, oy * split * R * 0.6
        pts = []
        for k in range(14):
            ang = (j * 2.1 + k * 2 * math.pi / 14)
            rr = R * (0.42 + 0.1 * rng.random())
            pts.append((X + R * ox * 0.9 + ddx + rr * math.cos(ang) * 0.8, Y + R * oy * 0.9 + ddy + rr * math.sin(ang)))
        d.polygon(pts, fill=_a((48 + j * 6, 26, 24), a), outline=_a((20, 12, 10), a), width=3)
        for k in range(6):
            px_, py_ = X + R * ox * 0.9 + ddx + rng.normal(0, R * 0.12), Y + R * oy * 0.9 + ddy + rng.normal(0, R * 0.14)
            d.ellipse([px_ - R * 0.06, py_ - R * 0.05, px_ + R * 0.06, py_ + R * 0.05], fill=_a((90, 52, 46), a * 0.8))
    if cracks > 0:
        for (p0, p1) in (((-0.1, -0.6), (0.05, 0.1)), ((0.05, 0.1), (-0.5, 0.35)), ((0.05, 0.1), (0.55, 0.2))):
            d.line([(X + p0[0] * R, Y + p0[1] * R), (X + (p0[0] + (p1[0] - p0[0]) * cracks) * R, Y + (p0[1] + (p1[1] - p0[1]) * cracks) * R)],
                   fill=_a((230, 200, 120), a), width=6)


def scene_aswad(t, dur):
    p = ease(t / dur)
    key = 'aswad_c'
    f, xf = kb(still(key), p, 1.0, 1.22, (0.5, 0.5), (0.5, 0.48))
    L = Lay()
    q = lambda P: xf(sproj(key, [P])[0])
    c3 = np.r_[M.C['aswad'] + ASWAD_DIR[:2] * 0.05, 1.5]
    x, y = q(c3)
    top = q(c3 + [0, 0, 0.15])
    r = abs(y - top[1])
    draw_aswad(L, x, y, r, 1.0)
    tag(L, x - 330, y - 170, 'Hacerülesved', fade(t, 0.4, 0.5), size=40, sub='«siyah taş»')
    a = fade(t, cue('aswad', 'yer'), 0.4)
    g0 = q(np.r_[M.C['aswad'] + ASWAD_DIR[:2] * 0.9, 0])
    g1 = q(np.r_[M.C['aswad'] + ASWAD_DIR[:2] * 0.9, 1.5])
    dim(L, g0, g1, '≈ 1,5 m', a, off=(90, 0))
    a = fade(t, cue('aswad', 'cap'), 0.4)
    tag(L, x + 300, y - 60, '≈ 30 cm · yumurta biçimli', a, size=30)
    a = fade(t, cue('aswad', 'renk'), 0.4)
    tag(L, x + 300, y + 50, 'siyaha yakın koyu kırmızı', a, size=30)
    a = fade(t, cue('aswad', 'baslangic'), 0.5)
    if a > 0:
        g2 = q(np.r_[M.C['aswad'] + ASWAD_DIR[:2] * 3.2, 0.02])
        line(L, [q(np.r_[M.C['aswad'], 0.02]), g2], a, GREEN, 6, frac=ease((t - cue('aswad', 'baslangic')) / 1.0))
        tag(L, g2[0], g2[1] - 40, 'tavafın başlangıç noktası', a, size=30, anchor='b', fill=(225, 240, 228), col=(30, 80, 56))
    source(L, 'TDV İslâm Ansiklopedisi, «Hacerülesved»', fade(t, 1.0, 0.6))
    return L.over(f)


# 605: taş örtünün içinde, dört ucu birlikte kaldırılır (insan çizilmez)
def iso_corner(L, x, y, a, s=1.0):
    """Taş duvarlı köşe (605'te yeniden yapılan Kâbe; soyut)."""
    if a <= 0.01:
        return
    d = L.d
    lf = [(x - 170 * s, y - 250 * s), (x, y - 190 * s), (x, y + 150 * s), (x - 170 * s, y + 90 * s)]
    rf = [(x, y - 190 * s), (x + 170 * s, y - 250 * s), (x + 170 * s, y + 90 * s), (x, y + 150 * s)]
    for poly, col in ((lf, (128, 116, 104)), (rf, (104, 94, 84))):
        d.polygon([(px * 2, py * 2) for px, py in poly], fill=_a(col, a), outline=_a(INK, a), width=5)
    for k in range(1, 8):
        v = k / 8
        for poly in (lf, rf):
            p0 = (poly[0][0] + (poly[3][0] - poly[0][0]) * v, poly[0][1] + (poly[3][1] - poly[0][1]) * v)
            p1 = (poly[1][0] + (poly[2][0] - poly[1][0]) * v, poly[1][1] + (poly[2][1] - poly[1][1]) * v)
            d.line([(p0[0] * 2, p0[1] * 2), (p1[0] * 2, p1[1] * 2)], fill=_a((70, 60, 50), a * 0.6), width=3)


def scene_cloth(t, dur):
    f = parchment() * np.array([1.0, 0.95, 0.86], np.float32)
    L = Lay()
    d = L.d
    lift = ease((t - cue('cloth', 'kaldir')) / 2.2)
    ty = cue('cloth', 'yerlestir')
    gone = ease((t - ty - 0.4) / 1.0)
    cx, cy = W * 0.42, H * 0.56 - 70 * lift
    s = 1.0 + 0.1 * lift
    cw, ch = 560 * s, 380 * s
    a = fade(t, 0.15, 0.5) * (1 - gone)
    corners = [(cx - cw / 2, cy - ch / 2), (cx + cw / 2, cy - ch / 2), (cx + cw / 2, cy + ch / 2), (cx - cw / 2, cy + ch / 2)]
    sag = 26 * (1 - lift) + 40 * lift
    poly = []
    for j in range(4):
        p0, p1 = corners[j], corners[(j + 1) % 4]
        for k in range(12):
            u = k / 12
            mx, my = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
            inward = math.sin(math.pi * u) * sag * lift
            vx, vy = cx - mx, cy - my
            n_ = math.hypot(vx, vy) + 1e-6
            poly.append(((mx + vx / n_ * inward) * 2, (my + vy / n_ * inward) * 2))
    sh = 16 + 80 * lift
    blendpoly(L, [(x + sh * 2, y + sh * 2.6) for x, y in poly], (60, 36, 16, int((70 - 30 * lift) * a)))
    d.polygon(poly, fill=_a((176, 72, 52), a))
    for k in range(1, 9):
        yk = cy - ch / 2 + ch * k / 9
        d.line([((cx - cw / 2 + 14) * 2, yk * 2), ((cx + cw / 2 - 14) * 2, yk * 2)], fill=_a((236, 214, 170), a * 0.8), width=10 if k % 3 == 0 else 4)
    d.polygon(poly, outline=_a(INK, a), width=4)
    tens = fade(t, cue('cloth', 'anlasma'), 0.5)
    cols = [(46, 120, 84), (52, 104, 146), (150, 46, 32), (196, 140, 40)]
    for j, (x0, y0) in enumerate(corners):
        dx, dy = x0 - cx, y0 - cy
        far = (x0 + dx * 0.9, y0 + dy * 1.1 - 220 * lift)
        line(L, [(x0, y0), far], a, (110, 80, 50), 4)
        dot(L, far[0], far[1], a * tens, t + j, cols[j], r=13)
    gx, gy = W * 0.8, H * 0.5
    ia = fade(t, ty - 0.6, 0.6)
    iso_corner(L, gx, gy, ia)
    m = ease((t - ty) / 1.6)
    draw_aswad(L, lerp(cx, gx, m), lerp(cy, gy + 40, m), lerp(64, 30, m), fade(t, 0.3, 0.5), frame=0.0)
    tag(L, gx, gy + 230, 'yerine yerleştirildi', fade(t, ty + 1.0, 0.5), size=30)
    tag(L, W * 0.2, H * 0.1, '605 · Kâbe yeniden yapılıyor', fade(t, 0.4, 0.5), size=32)
    tag(L, W * 0.2, H * 0.21, 'kabileler anlaşamadı', tens, size=28)
    tag(L, W * 0.42, H * 0.9, 'Hakem: Hz. Muhammed (el-Emîn)', fade(t, cue('cloth', 'hakem'), 0.5), size=32, sub='taşı örtüye koydu; reisler birlikte kaldırdı')
    return L.over(f)


# yangın, gümüş çerçeve; Karmatîler: harita
def _ar_xy(lon, lat):
    return ((lon - 32.0) * math.cos(math.radians(24)) * 95.0, (33.0 - lat) * 95.0)


def arabia_canvas():
    if 'arabia' in _MEM:
        return _MEM['arabia']

    def make():
        data = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'coast_v01.json')))
        w, h = int(24 * math.cos(math.radians(24)) * 95.0), int(19 * 95.0)
        land = Image.new('L', (w, h), 0)
        dl = ImageDraw.Draw(land)
        rings = []
        for r in data['rings']:
            pts = [_ar_xy(lo, la) for lo, la in r]
            rings.append(pts)
            dl.polygon(pts, fill=255)
        lm = np.asarray(land.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
        c = np.ones((h, w, 3), np.float32) * np.array([0.94, 0.88, 0.75], np.float32)
        st = PT.fbm(h, w, [(400, .5), (150, .3), (60, .2)], 62)
        c *= (0.95 + 0.08 * st)[..., None]
        sea = 1 - lm
        PT.wash(c, sea, (0.58, 0.70, 0.74), density=0.55, edge=0.5, var=0.12, seed=7, edge_r=9)
        far = PT.fblur(lm, 14)
        for th, al in ((0.22, 0.30), (0.09, 0.2), (0.035, 0.14)):
            band = np.clip(1 - np.abs(far - th) / 0.012, 0, 1) * sea
            PT.wash(c, band, (0.30, 0.45, 0.52), density=al, edge=0.0, var=0.2, seed=int(th * 100))
        PT.wash(c, lm, (0.86, 0.75, 0.55), density=0.5, edge=0.45, var=0.25, seed=9, edge_r=7)
        im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im, 'RGBA')
        ink = tuple(int(v * 255) for v in S1.INKM)
        for pts in rings:
            if len(pts) > 2:
                d.line(pts + [pts[0]], fill=ink + (200,), width=3, joint='curve')
        rng = np.random.default_rng(5)
        for (lo0, la0, lo1, la1, n) in ((38.6, 27.5, 40.6, 20.0, 15), (42.0, 19.5, 43.5, 16.0, 6)):
            for k in range(n):
                tt = k / max(1, n - 1)
                x, y = _ar_xy(lo0 + (lo1 - lo0) * tt + rng.normal(0, 0.12), la0 + (la1 - la0) * tt + rng.normal(0, 0.12))
                s = rng.uniform(15, 24)
                d.line([(x - s, y + s * 0.6), (x, y - s * 0.5), (x + s, y + s * 0.6)], fill=ink + (150,), width=3, joint='curve')
        for txt, (lo, la), sz, col in (('Kızıldeniz', (37.6, 20.3), 46, (40, 80, 100)), ('Basra Körfezi', (51.6, 27.6), 42, (40, 80, 100)),
                                       ('HİCAZ', (40.9, 25.4), 44, (110, 70, 40)), ('NECİD', (45.0, 24.6), 44, (110, 70, 40))):
            f = ft('lora_i' if col[0] < 60 else 'lora_sb', sz)
            x, y = _ar_xy(lo, la)
            sp = ' '.join(txt) if txt.isupper() else txt
            tw = f.getlength(sp)
            d.text((x - tw / 2, y - sz / 2), sp, font=f, fill=col + (190,))
        return im
    _MEM['arabia'] = S1.cached_img('k1_arabia', make)
    return _MEM['arabia']


def map_view(canvas, center, scale):
    """Harita tuvalinden kare; center: tuval pikseli; scale: büyütme."""
    cx, cy = center
    x0, y0 = cx - (W / 2) / scale, cy - (H / 2) / scale
    out = canvas.transform((W, H), Image.AFFINE, (1 / scale, 0, x0, 0, 1 / scale, y0), resample=Image.BICUBIC, fillcolor=(236, 222, 190))
    return np.asarray(out, np.float32) / 255.0, (lambda p: ((p[0] - x0) * scale, (p[1] - y0) * scale))


def city(L, p, name, a, kind='dot', sub=None, dx=0, dy=40):
    if a <= 0.01:
        return
    x, y = p
    if kind == 'kaaba':
        L.d.rectangle([x * 2 - 26, y * 2 - 26, x * 2 + 26, y * 2 + 26], fill=_a((24, 20, 20), a), outline=_a(INK, a), width=4)
        L.d.rectangle([x * 2 - 26, y * 2 - 10, x * 2 + 26, y * 2 - 3], fill=_a(GOLDC, a))
    else:
        dot(L, x, y, a, 0, RED, r=10, ring=False)
    tag(L, x + dx, y + dy, name, a, size=30, sub=sub, anchor='t')


def scene_karmati(t, dur):
    T1 = cue('karmati', 'karmati') - 0.5
    if t < T1 + 0.6:
        f = parchment().copy()
        L = Lay()
        cr = ease((t - cue('karmati', 'yangin')) / 1.0)
        sp = ease((t - cue('karmati', 'yangin') - 0.8) / 1.0) * (1 - ease((t - cue('karmati', 'gumus')) / 1.0))
        fr = ease((t - cue('karmati', 'gumus')) / 1.2)
        draw_aswad(L, W * 0.5, H * 0.5, 120, fade(t, 0.0, 0.3), cracks=cr * (1 - fr), split=sp, frame=fr)
        tag(L, W * 0.5, H * 0.14, 'bir yangında üç parça', win(t, cue('karmati', 'yangin') + 0.4, cue('karmati', 'gumus'), 0.4, 0.3), size=32)
        tag(L, W * 0.5, H * 0.86, 'parçalar birleştirildi · gümüş çerçeve', fade(t, cue('karmati', 'gumus') + 0.4, 0.4), size=32)
        A = L.over(f)
        if t < T1:
            return A
    cv = arabia_canvas()
    mk, hc = _ar_xy(39.826, 21.423), _ar_xy(49.59, 25.38)
    tl = t - T1
    center = (lerp((mk[0] + hc[0]) / 2, (mk[0] + hc[0]) / 2 + 20, ease(tl / 14)), lerp((mk[1] + hc[1]) / 2 + 40, (mk[1] + hc[1]) / 2 + 10, ease(tl / 14)))
    B, xf = map_view(cv, center, lerp(1.08, 1.0, ease(tl / 14)))
    L = Lay()
    M_, Hc = xf(mk), xf(hc)
    city(L, M_, 'Mekke', 1.0, 'kaaba', dy=46)
    city(L, Hc, 'Hecer', 1.0, sub='Bahreyn bölgesi', dy=30)
    ta = cue('karmati', 'karmati')
    fr = ease((t - ta) / 2.0)
    path = S1.arc_pts(M_, Hc, -0.16)
    line(L, path, 1.0, RED, 5, dash=9, head=fr >= 1, frac=fr)
    tag(L, (M_[0] + Hc[0]) / 2, min(M_[1], Hc[1]) - 150, "930 · Karmatîler taşı söküp götürdü", fade(t, ta + 0.3, 0.4), size=32)
    tag(L, W * 0.5, H * 0.88, "yirmi yılı aşkın süre: hacılar taşın yerini selamlayarak tavaf etti", fade(t, cue('karmati', 'bos'), 0.5), size=28)
    tg = cue('karmati', 'geri')
    fr2 = ease((t - tg) / 1.6)
    line(L, S1.arc_pts(Hc, M_, -0.16), 1.0, GREEN, 5, dash=9, head=fr2 >= 1, frac=fr2)
    tag(L, (M_[0] + Hc[0]) / 2, max(M_[1], Hc[1]) + 120, '950-51 · yerine geri kondu', fade(t, tg + 0.4, 0.4), size=30, fill=(225, 240, 228), col=(30, 80, 56))
    source(L, 'TDV İslâm Ansiklopedisi, «Hacerülesved»', fade(t - T1, 0.6, 0.6))
    Bf = L.over(B)
    if t < T1 + 0.6:
        k = ease((t - T1) / 0.6)
        return A * (1 - k) + Bf * k
    return Bf


def hand_icon(L, x, y, s, a):
    """Uzaktan selam (istilâm) için açık avuç simgesi (soyut)."""
    if a <= 0.01:
        return
    d = L.d
    X, Y, S = x * 2, y * 2, s * 2
    d.rounded_rectangle([X - S * 0.5, Y - S * 0.2, X + S * 0.5, Y + S * 0.75], radius=int(S * 0.3), fill=_a((236, 206, 170), a), outline=_a(INK, a), width=5)
    for k, (dx, h) in enumerate(((-0.36, 0.55), (-0.12, 0.72), (0.12, 0.7), (0.34, 0.55))):
        d.rounded_rectangle([X + S * (dx - 0.1), Y - S * h, X + S * (dx + 0.1), Y + S * 0.05], radius=int(S * 0.1), fill=_a((236, 206, 170), a), outline=_a(INK, a), width=5)
    d.rounded_rectangle([X + S * 0.42, Y + S * 0.05, X + S * 0.8, Y + S * 0.28], radius=int(S * 0.1), fill=_a((236, 206, 170), a), outline=_a(INK, a), width=5)


def scene_crowd_tip(t, dur):
    f = blurred('crowd', 0.6)
    L = Lay()
    a = fade(t, 0.15, 0.5)
    d = L.d
    bw, bh = W * 0.62 * 2, H * 0.5 * 2
    x0, y0 = W - bw / 2, H - bh / 2
    d.rounded_rectangle([x0 + 12, y0 + 18, x0 + bw + 12, y0 + bh + 18], radius=60, fill=(10, 6, 2, int(110 * a)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=60, fill=_a((248, 240, 222), 0.97 * a), outline=_a(BROWN, a), width=6)
    hand_icon(L, W * 0.5 - W * 0.31 + 150, H * 0.5 - 10, 90, a)
    fT = ft('lora_b', 52 * 2)
    fB = ft('nunito_b', 34 * 2)
    xT = (W * 0.5 - W * 0.31 + 290) * 2
    d.text((xT, y0 + 90), 'Kalabalıkta itmeyin', font=fT, fill=_a(INK, a))
    d.text((xT, y0 + 260), 'Uzaktan elle işaret etmek yeter.', font=fB, fill=_a(INK, a))
    b = fade(t, cue('crowd_tip', 'sunnet'), 0.5)
    fC = ft('nunito_b', 30 * 2)
    text_blend(L, (xT, y0 + 420), 'Taşa dokunmak sünnet;', fC, _a(GREEN, b))
    text_blend(L, (xT, y0 + 520), 'başkasına zarar vermemek vâcip.', fC, _a(RED, b))
    source(L, 'TDV İslâm Ansiklopedisi, «Hacerülesved»', b)
    return L.over(f)


def scene_door(t, dur):
    p = ease(t / dur)
    key = 'door_c'
    f, xf = kb(still(key), p, 1.0, 1.1, (0.48, 0.55), (0.46, 0.55))
    L = Lay()
    q = lambda P: xf(sproj(key, [P])[0])
    P = q(wall_pt(0, 3.4, 5.4, 0.1))
    tag(L, P[0], P[1] - 60, 'Kapı', fade(t, 0.3, 0.4), size=40, sub='kuzeydoğu duvarı', anchor='b')
    a = fade(t, cue('door', 'iki'), 0.4)
    dim(L, q(wall_pt(0, 0.0, 1.0, 0.3)), q(wall_pt(0, M.DOOR_U[0], 1.0, 0.3)), '2 m', a, off=(0, 60), sub="Hacerülesved'e")
    a = fade(t, cue('door', 'yer'), 0.4)
    dim(L, q(wall_pt(0, M.DOOR_U[1] + 0.5, 0.0, 0.3)), q(wall_pt(0, M.DOOR_U[1] + 0.5, M.DOOR_V[0], 0.3)), '≈ 2 m', a, off=(110, 0), sub='yerden')
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe»', fade(t, 0.8, 0.6))
    return L.over(f)


# kapının tarihi: ön (kuzeydoğu) ve arka (güneybatı) yüz, dönem dönem
ERAS = [('ibrahim', 'Hz. İbrâhim'), ('kureys', 'Kureyş · 605'), ('zubeyr', 'İbn Zübeyr · 684'), ('haccac', 'Haccâc')]


def scene_door_hist(t, dur):
    f = parchment().copy()
    L = Lay()
    d = L.d
    times = [cue('door_hist', k) for k, _ in ERAS]
    e = 0
    for j, tj in enumerate(times):
        if t >= tj - 0.2:
            e = j
    blend = lambda j: ease((t - times[j]) / 0.8) if j > 0 else 1.0
    st = [  # (duvar yüksekliği m, ön kapı alt, arka kapı var, arka kapı örülü, üstü açık)
        (4.5, 0.0, 1.0, 0.0, 1.0), (9.0, 2.0, 0.0, 0.0, 0.0), (13.5, 0.0, 1.0, 0.0, 0.0), (13.5, 2.0, 1.0, 1.0, 0.0)]
    cur = list(st[0])
    for j in range(1, 4):
        b = blend(j)
        cur = [lerp(cur[k], st[j][k], b) for k in range(5)]
    hgt, fd, back, brick, openr = cur
    sc = 34.0
    gy = H * 0.84
    for side, (cx, label) in enumerate(((W * 0.3, 'Ön yüz (kuzeydoğu)'), (W * 0.7, 'Arka yüz (güneybatı)'))):
        wl = 12.0 * sc
        x0, x1 = cx - wl / 2, cx + wl / 2
        top = gy - hgt * sc
        d.rectangle([x0 * 2, top * 2, x1 * 2, gy * 2], fill=_a((150, 140, 128), 1), outline=_a(INK, 1), width=5)
        for k in range(int(hgt / 0.75)):
            yk = gy - (k + 1) * 0.75 * sc
            if yk > top:
                d.line([(x0 * 2, yk * 2), (x1 * 2, yk * 2)], fill=(110, 100, 90, 140), width=2)
        if openr > 0.02:
            d.line([(x0 * 2, top * 2), (x1 * 2, top * 2)], fill=_a(CREAM, openr), width=10)
            tag(L, cx, top - 46, 'üstü açık', openr, size=24, anchor='b')
        dw, dh = 1.9 * sc, 3.1 * sc
        if side == 0:
            dx0 = x0 + 2.45 * sc
            dz = fd * sc
            d.rectangle([dx0 * 2, (gy - dz - dh) * 2, (dx0 + dw) * 2, (gy - dz) * 2], fill=_a(GOLDC if e >= 3 else (90, 60, 34), 1), outline=_a(INK, 1), width=5)
            if fd > 0.2:
                dim(L, (dx0 + dw + 40, gy), (dx0 + dw + 40, gy - dz), 'yerden', min(1.0, fd), off=(70, 0), size=22)
        else:
            dx0 = x1 - 2.45 * sc - dw
            if back > 0.02:
                col = (90, 60, 34) if brick < 0.5 else (150, 140, 128)
                d.rectangle([dx0 * 2, (gy - dh) * 2, (dx0 + dw) * 2, gy * 2], fill=_a(col, back), outline=_a(INK, back), width=5)
                if brick > 0.02:
                    for k in range(5):
                        yk = gy - (k + 1) * dh / 5
                        d.line([(dx0 * 2, yk * 2), ((dx0 + dw) * 2, yk * 2)], fill=_a(INK, brick * 0.7), width=3)
                    tag(L, dx0 + dw / 2, gy - dh - 36, 'örüldü', brick, size=24, anchor='b', col=RED)
        f2 = ft('lora_sb', 30 * 2)
        tw = f2.getlength(label)
        d.text((cx * 2 - tw / 2, (gy + 16) * 2), label, font=f2, fill=_a(INK, 1))
        d.line([((x0 - 60) * 2, gy * 2), ((x1 + 60) * 2, gy * 2)], fill=_a(INK, 1), width=6)
    for j, (k, txt) in enumerate(ERAS):
        on = 1.0 if j == e else 0.0
        x = W * (0.2 + j * 0.2)
        tag(L, x, H * 0.09, txt, 1.0, size=28, fill=(250, 226, 160) if on else (238, 230, 214), col=INK if on else GREY)
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe»', 1.0, y=H * 0.96 + 16)
    return L.over(f)


def scene_multazam(t, dur):
    p = ease(t / dur)
    key = 'multa_c'
    f, xf = kb(still(key), p, 1.0, 1.12, (0.45, 0.55), (0.42, 0.55))
    L = Lay()
    q = lambda P: xf(sproj(key, [P])[0])
    P = q(wall_pt(0, 3.4, 4.2, 0.1))
    callout(L, P, (P[0] + 330, P[1] + 40), 'Bugünkü kapı', fade(t, cue('multazam', 'altin'), 0.4), t, sub='altın kaplı', size=32)
    a = fade(t, cue('multazam', 'multazam'), 0.5)
    if a > 0:
        poly = [q(wall_pt(0, 0.15, 0.9, 0.12)), q(wall_pt(0, M.DOOR_U[0] - 0.1, 0.9, 0.12)), q(wall_pt(0, M.DOOR_U[0] - 0.1, 2.5, 0.12)),
                q(wall_pt(0, 0.15, 2.5, 0.12))]
        blendpoly(L, [(x * 2, y * 2) for x, y in poly], (232, 190, 90, int(110 * a)), outline=_a(GOLDC, a), width=5)
        c = ((poly[0][0] + poly[2][0]) / 2, (poly[0][1] + poly[2][1]) / 2)
        tag(L, c[0] - 220, c[1] + 210, 'Mültezem · ≈ 2 m', a, size=36, sub='«sıkıca sarılınan yer»')
        line(L, [(c[0] - 160, c[1] + 150), c], a, INK, 2.5)
    tag(L, W * 0.5, H * 0.1, 'Peygamberimizin, sahabenin ve tâbiînin dua ettiği yer', fade(t, cue('multazam', 'dua'), 0.5), size=28)
    source(L, 'Ebû Dâvûd, Menâsik, 54 (TDV, «Mültezem»)', fade(t, cue('multazam', 'dua'), 0.5))
    return L.over(f)


def scene_hijr(t, dur):
    p = ease(t / dur)
    key = 'hijr_c'
    f, xf = kb(still(key), p, 1.0, 1.12, (0.5, 0.55), (0.5, 0.6))
    L = Lay()
    q = lambda P: xf(sproj(key, [P])[0])
    mid = np.r_[(M.C['iraqi'] + M.C['shami']) / 2 + M.wall_normal(1)[:2] * 4.5, 0.2]
    P = q(mid)
    tag(L, P[0] - 60, P[1] - 170, 'Hicr', fade(t, cue('hijr', 'hicr') - 0.2, 0.4), size=40, sub='Hicr-i İsmâil', anchor='b')
    line(L, [(P[0] - 60, P[1] - 170), P], fade(t, cue('hijr', 'hicr') - 0.2, 0.4) * 0.9, INK, 2.5)
    o, _ = M.hijr_ring()
    hp = q(np.r_[o[len(o) // 3], 1.3])
    callout(L, hp, (hp[0] + 330, hp[1] + 90), 'Hatîm · 1,31 m', fade(t, cue('hijr', 'hatim'), 0.4), t, sub='yarım daire duvar', size=32, anchor='l')
    A = L.over(f)
    ti = cue('hijr', 'ic')
    k = ease((t - ti + 0.3) / 0.9)
    if k <= 0:
        return A
    X = PX(23.0, (-2.6, 3.4))
    g = plan_frame()
    L2 = Lay()
    plan_kaaba(L2, X)
    compass(L2, 1.0)
    ibrahim_line(L2, X, 1.0, ease((t - ti) / 1.4))
    poly = [M.C['iraqi'], S1.IBRAHIM[1], S1.IBRAHIM[2], M.C['shami']]
    b = fade(t, ti + 0.8, 0.5)
    blendpoly(L2, _pp(X, poly), (150, 46, 32, int(70 * b)))
    c = X(sum(poly) / 4)
    tag(L2, c[0] + 230, c[1] - 140, "Hz. İbrâhim'in Kâbe'sinin içi", b, size=28, col=RED)
    tag(L2, W * 0.2, H * 0.88, "Kureyş'in dışarıda bıraktığı kısım", fade(t, cue('hijr', 'kureys'), 0.5), size=28)
    B = L2.over(g)
    return A * (1 - k) + B * k


def tawaf_ring_plan(L, X, a, t, r_out=16.0, frac=1.0):
    pts = []
    for k in range(121):
        th = math.radians(200 + 300 * k / 120 * frac)
        pts.append(X((r_out * math.cos(th) * 1.0, r_out * math.sin(th))))
    line(L, pts, a, GREEN, 6, head=True)


def scene_hijr_tawaf(t, dur):
    X = PX(20.0, (-1.5, 2.5))
    f = plan_frame()
    L = Lay()
    a_in = 1 - fade(t, cue('hijr_tawaf', 'disi') - 0.5, 0.5)
    o, i = M.hijr_ring()
    poly = _pp(X, o) + _pp(X, [M.C['shami'], M.C['iraqi']])
    plan_kaaba(L, X)
    b = fade(t, 0.5, 0.5) * a_in
    blendpoly(L, poly, (232, 190, 90, int(90 * b)))
    c = X(o[len(o) // 2])
    tag(L, c[0] - 40, c[1] - 70, "Hicr'de namaz: Kâbe'de namaz gibi", b, size=28, sub='burası Kâbe’dendir', anchor='b')
    compass(L, 1.0)
    td = cue('hijr_tawaf', 'disi')
    a = fade(t, td, 0.5)
    if a > 0:
        tawaf_ring_plan(L, X, a, t, 18.5, ease((t - td) / 1.6))
        tag(L, W * 0.5, H * 0.1, "Tavaf Hicr'in dışından yapılır", a, size=34, fill=(225, 240, 228), col=(30, 80, 56))
    source(L, 'Tirmizî, Hac, 48; Nesâî, Hac, 128 (TDV, «Hicr»)', fade(t, 0.8, 0.6))
    return L.over(f)


def scene_mizab(t, dur):
    p = ease(t / dur)
    key = 'mizab_c'
    f, xf = kb(still(key), p, 1.0, 1.15, (0.5, 0.45), (0.5, 0.42))
    rl = PT.rain_streaks(W, H, t, 30, strength=0.55)[..., None]
    f = f * (1 - rl * 0.3) + rl * 0.3 * np.array([0.80, 0.85, 0.92])
    L = Lay()
    q = lambda P: xf(sproj(key, [P])[0])
    i = 1
    Lw = M.wall_len(i)
    nn = M.wall_normal(i)
    tip = M.at_wall(i, Lw / 2, 12.3) + nn * 2.0 + np.array([0, 0, -0.05])
    pts = []
    for k in range(18):
        s = k / 17
        P = tip + nn * (0.9 * s) + np.array([0, 0, -12.2 * s * s])
        pts.append(q(P))
    for k in range(3):
        line(L, pts, 0.55, (170, 205, 230), 7 - k * 2, dash=5 + k, phase=-t * (160 + 40 * k))
    land = pts[-1]
    for k in range(5):
        ph = (t * 1.7 + k / 5) % 1.0
        r = 10 + ph * 60
        L.d.ellipse([(land[0] - r) * 2, (land[1] - r * 0.3) * 2, (land[0] + r) * 2, (land[1] + r * 0.3) * 2], outline=(190, 220, 240, int(160 * (1 - ph))), width=4)
    P = q(M.at_wall(i, Lw / 2, 12.5) + nn * 1.4)
    callout(L, P, (P[0] - 300, P[1] - 130), 'Mîzâb · oluk', fade(t, cue('mizab', 'mizab') - 0.3, 0.4), t, size=34)
    tag(L, W * 0.18, H * 0.4, 'ilk oluk: Kureyş', fade(t, cue('mizab', 'kureys'), 0.4), size=28)
    tag(L, W * 0.18, H * 0.53, '1612 · Sultan I. Ahmed', fade(t, cue('mizab', 'ahmed'), 0.4), size=30, sub='gümüş üzerine altın süs')
    tag(L, W * 0.18, H * 0.68, '«Altın Oluk»', fade(t, cue('mizab', 'ad'), 0.4), size=36)
    tag(L, W * 0.5, H * 0.9, 'altında dua edilen yerlerden', fade(t, cue('mizab', 'dua'), 0.5), size=28)
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe», «Mültezem»', fade(t, 1.0, 0.6), y=70)
    return L.over(f)


def maqam_diagram(L, cx, cy, a, iz=0.0):
    if a <= 0.01:
        return
    d = L.d
    s = 9.0
    w_, h_ = 38 * s, 36 * s
    x0, y0 = cx - w_ / 2, cy - h_ / 2
    d.rounded_rectangle([(x0 - 30) * 2, (y0 - 70) * 2, (x0 + w_ + 30) * 2, (y0 + h_ + 90) * 2], radius=40, fill=_a((248, 240, 222), 0.97 * a), outline=_a(BROWN, a), width=5)
    d.rounded_rectangle([x0 * 2, y0 * 2, (x0 + w_) * 2, (y0 + h_) * 2], radius=40, fill=_a((232, 222, 200), a), outline=_a(INK, a), width=5)
    for k, ox in enumerate((-0.23, 0.23)):
        fx, fy = cx + ox * w_, cy
        fw, fh = 14 * s / 2, 27 * s / 2
        col = (150, 120, 80) if iz <= 0 else (196, 150, 70)
        d.ellipse([(fx - fw) * 2, (fy - fh) * 2, (fx + fw) * 2, (fy + fh) * 2], fill=_a(col, a), outline=_a(INK, a), width=4)
        d.ellipse([(fx - fw * 0.7) * 2, (fy - fh * 0.75) * 2, (fx + fw * 0.7) * 2, (fy + fh * 0.75) * 2], fill=_a((120, 92, 60), a))
    f = ft('nunito_b', 24 * 2)
    for txt, (x, y) in (('≈ 36–38 cm', (cx, y0 + h_ + 20)),):
        tw = f.getlength(txt)
        d.text((x * 2 - tw / 2, y * 2), txt, font=f, fill=_a(INK, a))
    f2 = ft('lora_i', 22 * 2)
    txt = 'yukarıdan (ölçüler TDV)'
    d.text((cx * 2 - f2.getlength(txt) / 2, (y0 - 52) * 2), txt, font=f2, fill=_a(BROWN, a))
    if iz > 0:
        tag(L, cx, y0 + h_ + 70, 'ayak izi kabul edilen iki çukur', iz, size=24)


def scene_maqam(t, dur):
    p = ease(t / dur)
    key = 'maqam_c'
    f, xf = kb(still(key), p, 1.0, 1.12, (0.45, 0.55), (0.4, 0.56))
    L = Lay()
    q = lambda P: xf(sproj(key, [P])[0])
    P = q(np.r_[MAQAM, 2.6])
    callout(L, P, (P[0] - 120, P[1] - 210), 'Makam-ı İbrâhim', fade(t, 0.4, 0.5), t, sub='camlı mahfaza', size=36)
    maqam_diagram(L, W * 0.79, H * 0.5, fade(t, cue('maqam', 'tas'), 0.5), iz=fade(t, cue('maqam', 'iz'), 0.4))
    tag(L, W * 0.4, H * 0.9, "genel kabul: Kâbe'yi yaparken üzerine çıktığı taş", fade(t, cue('maqam', 'genel'), 0.5), size=28)
    source(L, 'TDV İslâm Ansiklopedisi, «Makām-ı İbrâhim»', fade(t, 1.0, 0.6), y=70)
    return L.over(f)


def scene_zamzam_loc(t, dur):
    s = lerp(19.0, 15.0, ease(t / 1.8))
    X = PX(s, (lerp(0.0, 6.0, ease(t / 1.8)), 0.0))
    f = plan_frame()
    L = Lay()
    plan_kaaba(L, X)
    compass(L, 1.0)
    mq = X(MAQAM)
    L.d.ellipse([(mq[0] - 12) * 2, (mq[1] - 12) * 2, (mq[0] + 12) * 2, (mq[1] + 12) * 2], fill=_a(GOLDC, 1), outline=_a(INK, 1), width=4)
    tag(L, mq[0], mq[1] - 30, 'Makam', 0.8, size=24, anchor='b')
    a = fade(t, 0.6, 0.5)
    zc = X(ZAMZAM)
    line(L, [X(M.C['aswad']), zc], a, BLUEC, 4, dash=6, frac=ease((t - 0.6) / 1.2))
    b = fade(t, 1.6, 0.4)
    L.d.ellipse([(zc[0] - 22) * 2, (zc[1] - 22) * 2, (zc[0] + 22) * 2, (zc[1] + 22) * 2], fill=_a((120, 170, 200), b), outline=_a(BLUEC, b), width=6)
    dot(L, zc[0], zc[1], b, t, BLUEC, r=6)
    tag(L, zc[0], zc[1] + 40, 'Zemzem kuyusu', b, size=32, sub="Hacerülesved'in karşısında, Kâbe'ye 19 m", anchor='t')
    source(L, 'TDV İslâm Ansiklopedisi, «Zemzem»', fade(t, 0.8, 0.6))
    return L.over(f)


def scene_valley(t, dur):
    f, _ = kb(ai_img('valley_b'), ease(t / dur), 1.0, 1.16, (0.5, 0.55), (0.52, 0.6))
    L = Lay()
    tag(L, W * 0.16, H * 0.12, 'Mekke vadisi', fade(t, 0.5, 0.6), size=34, sub='çok eski zaman')
    note(L, 'Temsilî görsel', fade(t, 0.5, 0.6))
    return L.over(f)


def scene_safa(t, dur):
    p = ease(t / dur)
    f, xf = kb(ai_img('safa_b'), p, 1.08, 1.0, (0.5, 0.6), (0.5, 0.58))
    L = Lay()
    iw, ih = ai_img('safa_b').size
    sa, me = xf((0.2 * iw, 0.58 * ih)), xf((0.8 * iw, 0.6 * ih))
    a = fade(t, 0.3, 0.5)
    tag(L, sa[0], sa[1] - 40, 'Safâ', a, size=40, anchor='b')
    tag(L, me[0], me[1] - 40, 'Merve', a, size=40, anchor='b')
    ty = cue('safa', 'yedi')
    legs = min(7.0, max(0.0, (t - ty) / 0.62))
    if legs > 0:
        y0 = H * 0.8
        x0, x1 = sa[0] + 110, me[0] - 110
        line(L, [(x0, y0), (x1, y0)], 0.75, RED, 3, dash=6)
        k = min(6, int(legs))
        u = ease(legs - k) if legs < 7 else 1.0
        xa, xb = (x0, x1) if k % 2 == 0 else (x1, x0)
        xd = lerp(xa, xb, u)
        line(L, [(xa, y0), (xd, y0)], 1.0, RED, 7, head=u > 0.15)
        dot(L, xd, y0, 1.0, t, RED, r=10, ring=False)
        tag(L, W * 0.5, H * 0.9, f'{min(7, k + 1)} / 7', 1.0, size=32)
    tag(L, W * 0.5, H * 0.12, "Sa'y: Safâ ile Merve arasında yedi kez", fade(t, cue('safa', 'say'), 0.5), size=32)
    note(L, 'Temsilî görsel', fade(t, 0.3, 0.5))
    return L.over(f)


def scene_well(t, dur):
    p = ease(t / dur)
    f, _ = kb(ai_img('well_a'), p, 1.0, 1.14, (0.45, 0.6), (0.4, 0.62))
    sand = np.zeros((H, W), np.float32)
    rng = np.random.default_rng(9)
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for k in range(260):
        x0, y0, sp = rng.random() * W, H * (0.55 + 0.45 * rng.random()), 60 + 120 * rng.random()
        x = (x0 + sp * t) % W
        d.ellipse([x - 2, y0 - 1, x + 2, y0 + 1], fill=int(120 + 100 * rng.random()))
    sand = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255.0
    f = f * (1 - sand * 0.5) + sand * 0.5 * np.array([0.95, 0.85, 0.7])
    L = Lay()
    tag(L, W * 0.72, H * 0.16, 'Cürhümlüler kuyuyu kapattı', fade(t, cue('well', 'kapat'), 0.5), size=32, sub='yeri unutuldu')
    tag(L, W * 0.72, H * 0.33, 'Abdülmuttalib yeniden buldu ve kazdı', fade(t, cue('well', 'abdul'), 0.5), size=30,
        sub='Peygamberimizin dedesi', fill=(225, 240, 228), col=(30, 80, 56))
    note(L, 'Temsilî görsel', fade(t, 0.4, 0.5))
    source(L, 'TDV İslâm Ansiklopedisi, «Zemzem»', fade(t, cue('well', 'kapat'), 0.5))
    return L.over(f)


def scene_sebil(t, dur):
    f = parchment() * np.array([0.92, 0.96, 1.0], np.float32)
    L = Lay()
    d = L.d
    a = fade(t, 0.1, 0.4)
    for j, cx in enumerate((W * 0.38, W * 0.62)):
        cy = H * 0.56
        w_, h_ = 150, 300
        d.rounded_rectangle([(cx - w_ / 2) * 2, (cy - h_ / 2) * 2, (cx + w_ / 2) * 2, (cy + h_ / 2) * 2], radius=60, fill=_a((232, 236, 238), a), outline=_a(INK, a), width=5)
        d.rounded_rectangle([(cx - w_ / 2 - 10) * 2, (cy - h_ / 2 - 30) * 2, (cx + w_ / 2 + 10) * 2, (cy - h_ / 2 + 10) * 2], radius=30, fill=_a((70, 110, 130), a), outline=_a(INK, a), width=5)
        d.rectangle([(cx - 12) * 2, (cy + 40) * 2, (cx + 12) * 2, (cy + 70) * 2], fill=_a((150, 150, 156), a), outline=_a(INK, a), width=4)
        ph = (t * 1.3 + j * 0.5) % 1.0
        yy = cy + 75 + ph * 50
        d.ellipse([(cx - 7) * 2, (yy - 10) * 2, (cx + 7) * 2, (yy + 10) * 2], fill=(110, 170, 210, int(220 * a * (1 - ph))))
        d.rectangle([(cx - 40) * 2, (cy + h_ / 2 - 10) * 2, (cx + 40) * 2, (cy + h_ / 2) * 2], fill=_a((120, 110, 100), a))
        for c_ in range(4):
            bx = cx - 42 + c_ * 28
            by = cy + h_ / 2 + 58
            d.polygon([((bx - 9) * 2, (by - 22) * 2), ((bx + 9) * 2, (by - 22) * 2), ((bx + 7) * 2, by * 2), ((bx - 7) * 2, by * 2)],
                      fill=_a((250, 250, 248), a), outline=_a(INK, a))
    tag(L, W * 0.5, H * 0.14, 'Zemzem sebilleri', a, size=40, sub='Mescid-i Harâm’ın her yerinde')
    tag(L, W * 0.5, H * 0.9, 'kuyunun girişi bugün kapalı', fade(t, 0.8, 0.4), size=30)
    return L.over(f)


def scene_kiswa(t, dur):
    p = ease(t / dur)
    seq = [('kis_black', 0.0), ('kis_white', cue('kiswa', 'beyaz')), ('kis_red', cue('kiswa', 'kirmizi')),
           ('kis_green', cue('kiswa', 'yesil')), ('kis_black', cue('kiswa', 'siyah'))]
    f = None
    for key, ta in seq:
        k = ease((t - ta) / 0.5) if ta > 0 else 1.0
        if k <= 0:
            continue
        g, xf = kb(still(key), p, 1.0, 1.08, (0.5, 0.55), (0.5, 0.52))
        f = g if f is None else f * (1 - k) + g * k
    L = Lay()
    tag(L, W * 0.5, H * 0.1, 'Kisve · dış örtü', fade(t, cue('kiswa', 'kisve') - 0.3, 0.4), size=40)
    tag(L, W * 0.5, H * 0.24, 'İslâm döneminde ilk örtü: Hz. Peygamber', win(t, cue('kiswa', 'ilk'), cue('kiswa', 'renk') + 1.5, 0.4, 0.4), size=30,
        sub='sonra Hz. Ebû Bekir, Ömer ve Osman')
    sw = [('beyaz keten', (236, 232, 220), 'beyaz'), ('kırmızı ipek', (150, 34, 28), 'kirmizi'), ('yeşil · 1183-84', (44, 98, 62), 'yesil'),
          ('siyah · Halife Nâsır’dan beri', (24, 22, 24), 'siyah')]
    for j, (txt, col, cn) in enumerate(sw):
        a = fade(t, cue('kiswa', cn) - 0.1, 0.35)
        if a <= 0:
            continue
        x = W * (0.17 + j * 0.22)
        y = H * 0.86
        L.d.rounded_rectangle([(x - 90) * 2, (y - 70) * 2, (x + 90) * 2, (y - 10) * 2], radius=14, fill=_a(col, a), outline=_a(INK, a), width=4)
        tag(L, x, y + 26, txt, a, size=24)
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe»', fade(t, 1.0, 0.6), y=60)
    return L.over(f)


def scene_kiswa_hist(t, dur):
    tf = cue('kiswa_hist', 'fabrika') - 0.4
    out = None
    if t < tf + 0.6:
        cv = S1.map_canvas()
        mk, kh = S1.mxy(*S1.CITY['mekke']), S1.mxy(*S1.CITY['kahire'])
        center = ((mk[0] + kh[0]) / 2 - 52, (mk[1] + kh[1]) / 2)
        A, xf = map_view(cv, center, lerp(0.84, 0.8, ease(t / 4)))
        L = Lay()
        Mk, Kh = xf(mk), xf(kh)
        city(L, Mk, 'Mekke', 1.0, 'kaaba', dy=46)
        city(L, Kh, 'Kahire', 1.0, dy=30)
        line(L, S1.arc_pts(Kh, Mk, 0.12), 1.0, RED, 5, dash=9, head=t > 2.0, frac=ease((t - 0.3) / 1.8))
        tag(L, W * 0.5, H * 0.1, "Osmanlılar zamanında örtü Mısır'da hazırlanırdı", fade(t, 0.2, 0.4), size=32)
        out = L.over(A)
        if t < tf:
            return out
    g, _ = kb(ai_img('thread_a'), ease((t - tf) / (dur - tf)), 1.0, 1.14, (0.5, 0.55), (0.45, 0.6))
    L = Lay()
    tag(L, W * 0.74, H * 0.14, "1962'den beri Mekke'deki fabrikada", fade(t, tf + 0.4, 0.4), size=30)
    tag(L, W * 0.74, H * 0.29, '48 parça', fade(t, cue('kiswa_hist', 'parca'), 0.4), size=34, sub='her biri 14 m × 0,95 m')
    tag(L, W * 0.74, H * 0.46, 'yazılarda altın ve gümüş tel', fade(t, cue('kiswa_hist', 'tel'), 0.4), size=30)
    note(L, 'Temsilî görsel', fade(t, tf + 0.4, 0.4))
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe»', fade(t, tf + 0.4, 0.4))
    B = L.over(g)
    if out is not None and t < tf + 0.6:
        k = ease((t - tf) / 0.6)
        return out * (1 - k) + B * k
    return B


# Kâbe'nin içi: yalnız kaynaklara göre plan (kapı duvarı altta)
def scene_interior(t, dur):
    f = parchment().copy()
    L = Lay()
    d = L.d
    s = 52.0
    Lu, Lv = M.LONG, M.SHORT
    ox, oy = W * 0.36 - Lu * s / 2, H * 0.55 + Lv * s / 2
    U = lambda u, v: (ox + u * s, oy - v * s)
    draw = ease((t - 0.2) / 2.2)
    wallc = (60, 44, 30)
    rect = [U(0, 0), U(Lu, 0), U(Lu, Lv), U(0, Lv), U(0, 0)]
    a_floor = fade(t, cue('interior', 'mermer'), 0.6)
    if a_floor > 0:
        d.polygon([(x * 2, y * 2) for x, y in rect[:4]], fill=_a((226, 224, 218), a_floor))
        for k in range(1, 12):
            x, _ = U(k * Lu / 12, 0)
            d.line([(x * 2, U(0, 0)[1] * 2), (x * 2, U(0, Lv)[1] * 2)], fill=(200, 196, 188, int(150 * a_floor)), width=2)
        for k in range(1, 10):
            _, y = U(0, k * Lv / 10)
            d.line([(U(0, 0)[0] * 2, y * 2), (U(Lu, 0)[0] * 2, y * 2)], fill=(200, 196, 188, int(150 * a_floor)), width=2)
    line(L, rect, 1.0, wallc, 14, frac=draw)
    if draw > 0.9:
        dx0, dx1 = U(M.DOOR_U[0], 0), U(M.DOOR_U[1], 0)
        d.line([(dx0[0] * 2, dx0[1] * 2), (dx1[0] * 2, dx1[1] * 2)], fill=_a(GOLDC, 1), width=30)
        tag(L, (dx0[0] + dx1[0]) / 2, dx0[1] + 34, 'Kapı', 1.0, size=26, anchor='t')
        for k, (u, v) in (('aswad', (0, 0)), ('iraqi', (Lu, 0)), ('shami', (Lu, Lv)), ('yamani', (0, Lv))):
            x, y = U(u, v)
            nm = {'aswad': 'Hacerülesved', 'iraqi': 'Irâkî (kuzey)', 'shami': 'Şâmî', 'yamani': 'Yemânî'}[k]
            ax = -1 if u == 0 else 1
            ay = 1 if v == 0 else -1
            ff = ft('lora_i', 22 * 2)
            tw = ff.getlength(nm)
            d.text(((x + ax * 18) * 2 - (tw if ax < 0 else 0), (y + ay * 18) * 2 - (0 if ay > 0 else 44)), nm, font=ff, fill=_a(BROWN, 1))
    tag(L, W * 0.36, H * 0.08, 'Kaynaklara göre plan', fade(t, 0.3, 0.5), size=32, sub='içi resmedilmedi; yalnız plan')
    a = fade(t, cue('interior', 'oda'), 0.5)
    tag(L, U(Lu / 2, Lv / 2)[0], U(Lu / 2, Lv / 2)[1] - 120, 'tek oda', a * (1 - fade(t, cue('interior', 'direk'), 0.4)), size=30)
    ad = fade(t, cue('interior', 'direk'), 0.5)
    for j, u in enumerate((3.4, 6.43, 9.46)):
        x, y = U(u, Lv / 2)
        b = ease((t - cue('interior', 'direk') - j * 0.35) / 0.4)
        if b > 0.01:
            blend_draw(L, ((x - 20) * 2, (y - 20) * 2, (x + 20) * 2, (y + 20) * 2),
                       lambda dd, ox, oy, x=x, y=y, b=b: dd.ellipse([(x - 16) * 2 - ox, (y - 16) * 2 - oy, (x + 16) * 2 - ox, (y + 16) * 2 - oy],
                                                                   fill=_a((128, 84, 46), b), outline=_a(INK, b), width=5))
    tag(L, U(Lu / 2, Lv / 2)[0], U(Lu / 2, Lv / 2)[1] + 70, 'üç ağaç direk · İbn Zübeyr dönemi', ad, size=26, anchor='t')
    am = fade(t, cue('interior', 'merdiven'), 0.5)
    if am > 0:
        x0, y0 = U(Lu - 1.7, 1.7)
        x1, y1 = U(Lu, 0)
        d.rectangle([x0 * 2, y0 * 2, x1 * 2, y1 * 2], fill=_a((196, 170, 130), am), outline=_a(INK, am), width=5)
        for k in range(1, 6):
            xx = x0 + (x1 - x0) * k / 6
            d.line([(xx * 2, y0 * 2), (xx * 2, y1 * 2)], fill=_a(INK, am * 0.6), width=3)
        dd0, dd1 = U(Lu - 1.7, 0.5), U(Lu - 1.7, 1.3)
        d.line([(dd0[0] * 2, dd0[1] * 2), (dd1[0] * 2, dd1[1] * 2)], fill=_a(GOLDC, am), width=14)
        callout(L, ((x0 + x1) / 2, (y0 + y1) / 2), (x1 + 200, y0 - 90), 'dama çıkan merdiven', am, t, sub='önünde Tövbe Kapısı', size=26)
    an = fade(t, cue('interior', 'namaz'), 0.5)
    if an > 0:
        cx, cy = U(3.4, Lv - 1.6)
        d.rounded_rectangle([(cx - 26) * 2, (cy - 44) * 2, (cx + 26) * 2, (cy + 44) * 2], radius=26, fill=_a((246, 244, 238), an), outline=_a(GREEN, an), width=6)
        callout(L, (cx, cy), (cx - 40, cy - 150), 'Peygamberimizin namaz kıldığı yer', an, t, sub='seccade biçiminde mermerle işaretli', size=26, col=GREEN)
    ap = fade(t, cue('interior', 'perde'), 0.5)
    ex, ey = W * 0.82, H * 0.62
    if a_floor > 0:
        b = a_floor
        d.rounded_rectangle([(ex - 150) * 2, (ey - 330) * 2, (ex + 150) * 2, (ey + 120) * 2], radius=30, fill=_a((248, 240, 222), 0.96 * b), outline=_a(BROWN, b), width=5)
        sc_ = 24.0
        wx0, wx1 = ex - 60, ex + 60
        gy_ = ey + 60
        d.rectangle([wx0 * 2, (gy_ - 2 * sc_) * 2, wx1 * 2, gy_ * 2], fill=_a((226, 224, 218), b), outline=_a(INK, b), width=4)
        tag(L, ex, gy_ + 36, "mermer: 2 m'ye kadar", b, size=20, anchor='t')
        ff = ft('lora_i', 20 * 2)
        txt = 'duvar kesiti'
        d.text((ex * 2 - ff.getlength(txt) / 2, (ey - 310) * 2), txt, font=ff, fill=_a(BROWN, b))
        if ap > 0:
            top = gy_ - 11.5 * sc_ / 1.6
            d.rectangle([wx0 * 2, top * 2, wx1 * 2, (gy_ - 2 * sc_) * 2], fill=_a((214, 206, 192), ap), outline=_a(INK, ap), width=4)
            for k in range(14):
                xx = wx0 + 8 + k * 8.5
                d.line([(xx * 2, top * 2), (xx * 2, (gy_ - 2 * sc_) * 2)], fill=_a(INK, ap * 0.45), width=3)
            tag(L, ex, top - 14, 'perde', ap, size=22, anchor='b')
    source(L, 'TDV İslâm Ansiklopedisi, «Kâbe»', fade(t, 1.0, 0.6))
    return L.over(f)


def scene_tawaf(t, dur):
    p = ease(t / dur)
    cam = Cam(np.r_[bearing_dir(lerp(24, 30, p)) * 44, lerp(46, 44, p)], (0, 0, 0), 46, W, H)
    f = render3d(cam, bd='modern', pilgrims=1100, t=t + 20)
    L = Lay()
    q = lambda P: tuple(cam.proj(np.array([P]))[0][0])
    hull = S1.kaaba_hull(cam)
    dk = cam.depth(np.array([0.0, 0.0, 6.0]))
    runs, cur = [], []
    n = 91
    for k in range(n):
        th = math.radians(-60 + 300 * k / (n - 1) * ease(t / 1.6))
        P = (17.5 * math.cos(th) * 1.08, 17.5 * math.sin(th), 0.3)
        xy = q(P)
        hidden = cam.depth(np.array(P)) > dk and S1.inside(hull, xy)
        if hidden:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
        else:
            cur.append(xy)
    if len(cur) > 1:
        runs.append(cur)
    for j, r in enumerate(runs):
        line(L, r, 0.95, GREEN, 7, head=(j == len(runs) - 1))
    a = fade(t, 0.4, 0.5)
    g0, g1 = q(np.r_[M.C['aswad'], 0.05]), q(np.r_[M.C['aswad'] + ASWAD_DIR[:2] * 20, 0.05])
    line(L, [g0, g1], a, (40, 140, 90), 6)
    tag(L, g1[0], g1[1] + 20, 'başlangıç: Hacerülesved hizası', a, size=28, anchor='t', fill=(225, 240, 228), col=(30, 80, 56))
    tag(L, W * 0.5, H * 0.1, '7 şavt', fade(t, cue('tawaf', 'yedi'), 0.4), size=40)
    tag(L, W * 0.5, H * 0.2, 'Kâbe sola alınır · saat yönünün tersine', fade(t, cue('tawaf', 'yon'), 0.4), size=30)
    return L.over(f)


def scene_closing(t, dur):
    p = ease(t / dur)
    f, _ = kb(still('wide_gold'), p, 1.16, 1.0, (0.5, 0.5), (0.5, 0.5))
    L = Lay()
    a = win(t, cue('closing', 'sonraki'), cue('closing', 'soru') - 0.3, 0.6, 0.5)
    ribbon(L, "Sonraki bölüm: Kâbe'yi ilk kim yaptı?", 'Hz. Âdem rivayetleri · Hz. İbrâhim ile Hz. İsmâil', a, cy=H * 0.2, size=62)
    b = fade(t, cue('closing', 'soru'), 0.6)
    ribbon(L, "Siz Kâbe'nin hangi köşesinde dua ettiniz?", 'Yorumlara yazın', b, cy=H * 0.78, size=56)
    return L.over(f)


def scene_outro(t, dur):
    f = parchment().copy()
    L = Lay()
    a = fade(t, 0.2, 0.6)
    d = L.d
    fT = ft('lora_b', 56 * 2)
    d.text((W * 0.12 * 2, H * 0.12 * 2), 'Kaynaklar', font=fT, fill=_a(INK, a))
    rows = ["Kur'an-ı Kerim, Diyanet İşleri meali: Âl-i İmrân 3/96; Bakara 2/125",
            'TDV İslâm Ansiklopedisi: «Kâbe», «Hacerülesved», «Hicr», «Makām-ı İbrâhim», «Mültezem», «Zemzem»',
            'Hadisler: Buhârî, Müslim, Tirmizî, Nesâî, Ebû Dâvûd (yerleri ekranda)',
            'Seslendirme: ElevenLabs · Çizimler: MATAF çizim motoru · Manzara görselleri: ElevenLabs (temsilî)']
    fR = ft('nunito_b', 28 * 2)
    y = H * 0.27 * 2
    for j, r in enumerate(rows):
        b = fade(t, 0.5 + j * 0.35, 0.5)
        for ln in wrap_lines(r, fR, W * 0.76 * 2):
            d.text((W * 0.12 * 2, y), ln, font=fR, fill=_a(INK, b))
            y += 80
        y += 40
    c = fade(t, 2.2, 0.6)
    fI = ft('lora_i', 30 * 2)
    txt = 'Bu video henüz bir ilahiyatçı kontrolünden geçmedi.'
    d.text((W * 0.12 * 2, H * 0.84 * 2), txt, font=fI, fill=_a(RED, c))
    return L.over(f)


SCENES.update({'hook': scene_hook, 'cube': scene_cube, 'ayah396': scene_ayah396, 'dims': scene_dims, 'shadirvan': scene_shadirvan,
               'corners': scene_corners, 'istilam': scene_istilam, 'foundation': scene_foundation, 'aisha': scene_aisha,
               'aswad': scene_aswad, 'cloth': scene_cloth, 'karmati': scene_karmati, 'omar': scene_omar, 'crowd_tip': scene_crowd_tip,
               'door': scene_door, 'door_hist': scene_door_hist, 'multazam': scene_multazam, 'hijr': scene_hijr,
               'hijr_tawaf': scene_hijr_tawaf, 'mizab': scene_mizab, 'maqam': scene_maqam, 'ayah2125': scene_ayah2125,
               'zamzam_loc': scene_zamzam_loc, 'valley': scene_valley, 'safa': scene_safa, 'zamzam_hadith': scene_zamzam_hadith,
               'well': scene_well, 'sebil': scene_sebil, 'kiswa': scene_kiswa, 'kiswa_hist': scene_kiswa_hist,
               'interior': scene_interior, 'tawaf': scene_tawaf, 'closing': scene_closing, 'outro': scene_outro})


if __name__ == '__main__':
    # saklanacak kareleri ve tuvalleri önceden hazırla: python3 scenes_k1.py prep
    if len(sys.argv) > 1 and sys.argv[1] == 'prep':
        import time
        for k in STILL_SPECS:
            t0 = time.time()
            still(k)
            print('kare', k, round(time.time() - t0, 1), 'sn', flush=True)
        parchment()
        arabia_canvas()
        S1.map_canvas()
        print('hazır')
