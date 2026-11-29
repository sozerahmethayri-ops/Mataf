# 3B izdüşüm ve ressam sıralamasıyla çizim: kamera, yüzler, ışık, kesme düzlemi, ayna (su yansıması).
# Dünya: x doğu, y kuzey, z yukarı (metre); başlangıç Kâbe'nin merkezi.
import math
import numpy as np
from PIL import Image, ImageDraw


def nrm(v):
    v = np.asarray(v, np.float64)
    return v / (np.linalg.norm(v) + 1e-12)


def bearing_dir(b):
    """Pusula açısı → (doğu, kuzey) birim vektör."""
    r = math.radians(b)
    return np.array([math.sin(r), math.cos(r)])


class Cam:
    def __init__(self, pos, target, fov, W, H, roll=0.0):
        self.pos = np.asarray(pos, np.float64)
        f = nrm(np.asarray(target, np.float64) - self.pos)
        r = nrm(np.cross(f, [0, 0, 1]))
        u = np.cross(r, f)
        if roll:
            c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
            r, u = r * c + u * s, -r * s + u * c
        self.r, self.u, self.f = r, u, f
        self.W, self.H = W, H
        self.foc = (H / 2) / math.tan(math.radians(fov) / 2)

    def to_cam(self, P):
        d = np.asarray(P, np.float64) - self.pos
        return np.stack([d @ self.r, d @ self.u, d @ self.f], -1)

    def proj(self, P):
        c = self.to_cam(P)
        z = np.maximum(c[..., 2], 1e-6)
        return np.stack([self.W / 2 + self.foc * c[..., 0] / z, self.H / 2 - self.foc * c[..., 1] / z], -1), c[..., 2]

    def depth(self, P):
        return (np.asarray(P, np.float64) - self.pos) @ self.f

    def rays(self, x, y):
        dx = (x - self.W / 2) / self.foc
        dy = -(y - self.H / 2) / self.foc
        d = self.f[None, :] + dx[:, None] * self.r[None, :] + dy[:, None] * self.u[None, :]
        return d / np.linalg.norm(d, axis=1, keepdims=True)


def clip_poly(P, n, d):
    """P·n >= d tarafını tut (Sutherland–Hodgman)."""
    out = []
    k = len(P)
    s = P @ n - d
    for i in range(k):
        j = (i + 1) % k
        if s[i] >= 0:
            out.append(P[i])
        if (s[i] >= 0) != (s[j] >= 0):
            t = s[i] / (s[i] - s[j])
            out.append(P[i] + (P[j] - P[i]) * t)
    if len(out) < 3:
        return None
    return np.array(out)


def newell(P):
    n = np.zeros(3)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return nrm(n)


class Face:
    __slots__ = ('p', 'col', 'n', 'c', 'ink', 'mat', 'alpha', 'emit', 'two', 'tag', 'inkw', 'kind', 'kp', 'q')

    def __init__(self, pts, col, ink=True, mat=None, alpha=1.0, emit=0.0, two=False, tag=None, inkw=1.0,
                 kind=None, kp=None, q=2):
        self.p = np.asarray(pts, np.float64)
        self.col = np.asarray(col, np.float64)
        self.n = newell(self.p)
        self.c = self.p.mean(0)
        self.ink = ink          # True/False ya da kenar listesi (çizilecek kenar indisleri)
        self.mat = mat          # None ya da (fn, o, u, v): yüzey dokusu, piksel başına
        self.alpha = alpha
        self.emit = emit        # 0..1: kendi ışığı (ışıktan bağımsız)
        self.two = two          # iki yüzlü (arka yüz ayıklanmaz)
        self.tag = tag
        self.inkw = inkw
        self.kind = kind        # 'dome' | 'cyl' | 'cone': ekranda hızlı küresel/silindirik gölgeleme
        self.kp = kp            # (merkez, sağ, yukarı, kameraya, R, h)
        self.q = q              # doku hesap seyrekliği (2: yarım çözünürlük)


class Obj:
    def __init__(self, faces, closed=True, anchor=None, layer=1, name='', sort=True):
        self.faces = faces
        self.sort = sort
        self.closed = closed
        self.anchor = np.asarray(anchor if anchor is not None else np.mean([f.c for f in faces], 0), np.float64)
        self.layer = layer
        self.name = name


class Light:
    def __init__(self, sun=(0.5, 0.6, 0.6), sun_col=(1.0, 0.92, 0.8), sky=(0.45, 0.5, 0.6), gnd=(0.35, 0.3, 0.26),
                 points=()):
        self.sun = nrm(sun)
        self.sun_col = np.asarray(sun_col, np.float64)
        self.sky = np.asarray(sky, np.float64)
        self.gnd = np.asarray(gnd, np.float64)
        self.points = list(points)  # (konum, renk, yarıçap)

    def at(self, n, P):
        """n: (N,3), P: (N,3) → ışık (N,3)."""
        lam = np.clip(n @ self.sun, 0, 1)[:, None]
        hemi = (0.5 + 0.5 * n[:, 2])[:, None]
        L = self.gnd[None] * (1 - hemi) + self.sky[None] * hemi + self.sun_col[None] * lam
        for pp, pc, pr in self.points:
            v = np.asarray(pp)[None] - P
            dist = np.linalg.norm(v, axis=1, keepdims=True) + 1e-6
            la = np.clip((n * v).sum(1, keepdims=True) / dist, 0, 1) * 0.8 + 0.2
            L = L + np.asarray(pc)[None] * la / (1 + (dist / pr) ** 2)
        return L


INK = (0.2, 0.13, 0.09)


class Painter:
    """Bir karenin çizimi: ss kat örneklemeli PIL tuvali, ressam sıralaması, mürekkep."""

    def __init__(self, cam, ss=2, bg=(0.9, 0.86, 0.78), ink_col=INK, ink_w=1.15, ink_a=0.78):
        self.cam = cam
        self.ss = ss
        self.W2, self.H2 = cam.W * ss, cam.H * ss
        if isinstance(bg, Image.Image):
            self.img = bg.convert('RGB').resize((self.W2, self.H2), Image.BICUBIC) if bg.size != (self.W2, self.H2) else bg.convert('RGB').copy()
        else:
            self.img = Image.new('RGB', (self.W2, self.H2), tuple(int(c * 255) for c in bg))
        self.d = ImageDraw.Draw(self.img, 'RGBA')
        self.ink_col = ink_col
        self.ink_w = ink_w
        self.ink_a = ink_a
        self.near = 0.25
        self.fog = None   # (renk, mesafe): uzaktaki yüzler bu renge karışır

    # yüz listesini sırala: katman, nesne derinliği, yüz derinliği (uzaktan yakına)
    def order(self, objs):
        cam = self.cam
        out = []
        for ob in sorted(objs, key=lambda o: (o.layer, -cam.depth(o.anchor))):
            fs = []
            for fc in ob.faces:
                if ob.closed and not fc.two:
                    if np.dot(fc.n, fc.c - cam.pos) > 0:
                        continue
                fs.append(fc)
            if ob.sort:
                fs.sort(key=lambda f: -cam.depth(f.c))
            out.extend(fs)
        return out

    def order_mirror(self, objs, h):
        cam = self.cam
        out = []
        mz = np.array([1, 1, -1.0])
        def mc(p):
            q = np.array(p, np.float64); q[..., 2] = 2 * h - q[..., 2]; return q
        for ob in sorted(objs, key=lambda o: (o.layer, -cam.depth(mc(o.anchor)))):
            fs = []
            for fc in ob.faces:
                c = mc(fc.c)
                if ob.closed and not fc.two and np.dot(fc.n * mz, c - cam.pos) > 0:
                    continue
                fs.append(fc)
            if ob.sort:
                fs.sort(key=lambda f: -cam.depth(mc(f.c)))
            out.extend(fs)
        return out

    def _fog(self, col, P):
        if self.fog is None:
            return col
        fc, fd = self.fog
        dist = np.linalg.norm(np.atleast_2d(P) - self.cam.pos, axis=-1)
        f = 1 - np.exp(-np.maximum(0, dist - fd[0]) / fd[1])
        f = f[:, None] if np.ndim(col) == 2 else float(f[0])
        return col * (1 - f) + np.asarray(fc) * f

    def draw(self, faces, light, clip=None, mirror=None, tint=None, ink=True, alpha_mul=1.0, flat=False):
        cam = self.cam
        ss = self.ss
        nf, nd = cam.f, float(cam.f @ cam.pos) + self.near
        for fc in faces:
            P = fc.p
            n = fc.n
            if mirror is not None:
                P = P.copy(); P[:, 2] = 2 * mirror - P[:, 2]
                n = n * np.array([1, 1, -1])
            if clip is not None:
                P = clip_poly(P, clip[0], clip[1])
                if P is None:
                    continue
            P = clip_poly(P, nf, nd)
            if P is None:
                continue
            xy, _ = cam.proj(P)
            xy = xy * ss
            if fc.kind is not None and not flat and mirror is None:
                self._fast(fc, xy, light, tint, alpha_mul)
            elif fc.mat is not None and not flat and mirror is None:
                self._pp(fc, P, xy, n, light, tint, alpha_mul)
            else:
                L = light.at(n[None], P.mean(0)[None])[0]
                col = fc.col * (L * (1 - fc.emit) + fc.emit)
                col = self._fog(col, P.mean(0))
                if tint is not None:
                    col = col * tint[0] + np.asarray(tint[1]) * (1 - tint[0])
                a = fc.alpha * alpha_mul
                rgba = tuple(int(max(0, min(1, c)) * 255) for c in col) + (int(255 * a),)
                self.d.polygon([tuple(p) for p in xy], fill=rgba)
            if ink and fc.ink is not False and mirror is None:
                self._ink(fc, P, xy)

    def _ink(self, fc, P, xy):
        w = max(1, int(round(self.ink_w * fc.inkw * self.ss)))
        a = self.ink_a * min(1.0, fc.alpha)
        if self.fog is not None:
            dist = float(np.linalg.norm(P.mean(0) - self.cam.pos))
            a *= float(np.exp(-max(0.0, dist - self.fog[1][0]) / (self.fog[1][1] * 0.8)))
        if a < 0.03:
            return
        col = tuple(int(c * 255) for c in self.ink_col) + (int(255 * a),)
        k = len(xy)
        edges = range(k) if fc.ink is True else fc.ink
        for i in edges:
            if i >= k:
                continue
            a, b = xy[i], xy[(i + 1) % k]
            # köşeden hafif taşan, elle çizilmiş çizgi
            dv = b - a
            L = np.hypot(*dv)
            if L < 1:
                continue
            e = dv / L * min(2.5 * self.ss, L * 0.04)
            self.d.line([tuple(a - e), tuple(b + e)], fill=col, width=w)

    def _pp(self, fc, P, xy, n, light, tint, alpha_mul):
        """Piksel başına doku: yüz düzlemiyle ışın kesişimi, malzeme işlevi, ışık."""
        cam = self.cam
        ss = self.ss
        fn, o, u, v = fc.mat
        x0 = int(max(0, math.floor(xy[:, 0].min()))); x1 = int(min(self.W2, math.ceil(xy[:, 0].max()) + 1))
        y0 = int(max(0, math.floor(xy[:, 1].min()))); y1 = int(min(self.H2, math.ceil(xy[:, 1].max()) + 1))
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        bw, bh = x1 - x0, y1 - y0
        m = Image.new('L', (bw, bh), 0)
        ImageDraw.Draw(m).polygon([(p[0] - x0, p[1] - y0) for p in xy], fill=int(255 * fc.alpha * alpha_mul))
        # dokuyu seyrek hesapla, büyüt
        q = fc.q if ss >= 2 else max(1, fc.q // 2)
        cw, ch = max(1, bw // q), max(1, bh // q)
        gx = (x0 + (np.arange(cw) + 0.5) * bw / cw) / ss
        gy = (y0 + (np.arange(ch) + 0.5) * bh / ch) / ss
        X, Y = np.meshgrid(gx, gy)
        R = cam.rays(X.ravel(), Y.ravel())
        nn = fc.n if n is fc.n else n
        p0 = P[0]
        den = R @ nn
        den = np.where(np.abs(den) < 1e-6, 1e-6, den)
        tt = ((p0 - cam.pos) @ nn) / den
        W3 = cam.pos[None] + R * tt[:, None]
        uu = (W3 - o) @ u
        vv = (W3 - o) @ v
        res = fn(uu, vv, W3)
        emit = None
        nrmv = None
        if isinstance(res, tuple):
            alb, emit = res[0], res[1]
            if len(res) > 2:
                nrmv = res[2]
        else:
            alb = res
        L = light.at(nrmv if nrmv is not None else np.repeat(nn[None], len(W3), 0), W3)
        col = alb * L
        if emit is not None:
            col = col * (1 - emit[:, None]) + alb * emit[:, None]
        if fc.emit:
            col = col * (1 - fc.emit) + alb * fc.emit
        if self.fog is not None:
            col = self._fog(col, W3)
        if tint is not None:
            col = col * tint[0] + np.asarray(tint[1]) * (1 - tint[0])
        col = np.clip(col, 0, 1).reshape(ch, cw, 3)
        patch = Image.fromarray((col * 255).astype(np.uint8))
        if (cw, ch) != (bw, bh):
            patch = patch.resize((bw, bh), Image.BILINEAR)
        self.img.paste(patch, (x0, y0), m)
        self.d = ImageDraw.Draw(self.img, 'RGBA')


def _fast_light(light):
    if not light.points:
        return light
    return Light(light.sun, light.sun_col, light.sky, light.gnd, ())


def _fast_impl(self, fc, xy, light, tint, alpha_mul):
    """Kubbe, silindir ve koni: ekran uzayında çözümsel normal, tek renk; ışın izleme yok."""
    cam = self.cam
    ss = self.ss
    c, right, up, tow, R, hh = fc.kp
    x0 = int(max(0, math.floor(xy[:, 0].min()))); x1 = int(min(self.W2, math.ceil(xy[:, 0].max()) + 1))
    y0 = int(max(0, math.floor(xy[:, 1].min()))); y1 = int(min(self.H2, math.ceil(xy[:, 1].max()) + 1))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    bw, bh = x1 - x0, y1 - y0
    m = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(m).polygon([(p[0] - x0, p[1] - y0) for p in xy], fill=int(255 * fc.alpha * alpha_mul))
    pc, _ = cam.proj(np.array([c, c + right * R, c + up * max(hh, 1e-3)]))
    pc = pc * ss
    cx, cy = pc[0]
    rx = max(1.0, abs(pc[1][0] - cx))
    ry = max(1.0, abs(pc[2][1] - cy))
    xs = (np.arange(x0, x1) + 0.5 - cx) / rx
    ys = (cy - (np.arange(y0, y1) + 0.5)) / ry
    X, Y = np.meshgrid(xs, ys)
    X = np.clip(X, -1, 1)
    if fc.kind == 'dome':
        Yc = np.clip(Y, 0, 1)
        Z = np.sqrt(np.clip(1 - X * X - Yc * Yc, 0, 1))
        N = X[..., None] * right + Yc[..., None] * up + Z[..., None] * tow
    elif fc.kind == 'cyl':
        Z = np.sqrt(np.clip(1 - X * X, 0, 1))
        N = X[..., None] * right + Z[..., None] * tow
    else:
        sl = math.atan2(R, hh)
        Z = np.sqrt(np.clip(1 - X * X, 0, 1))
        N = (X[..., None] * right + Z[..., None] * tow) * math.cos(sl) + up * math.sin(sl)
    N = N.reshape(-1, 3)
    N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
    L = _fast_light(light).at(N, np.repeat(c[None], len(N), 0))
    col = fc.col[None] * (L * (1 - fc.emit) + fc.emit)
    col = self._fog(col, np.repeat(c[None], len(N), 0)) if self.fog is not None else col
    if tint is not None:
        col = col * tint[0] + np.asarray(tint[1]) * (1 - tint[0])
    col = np.clip(col, 0, 1).reshape(bh, bw, 3)
    self.img.paste(Image.fromarray((col * 255).astype(np.uint8)), (x0, y0), m)
    self.d = ImageDraw.Draw(self.img, 'RGBA')


Painter._fast = _fast_impl


# ---------- yapı taşları ----------
def box(x0, y0, z0, x1, y1, z1, col, **kw):
    """Eksene hizalı kutu (6 yüz, dışa bakan)."""
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    p = np.array(p, np.float64)
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return [Face(p[list(q)], col, **kw) for q in quads]


def prism(base, z0, z1, col, top=True, bottom=False, **kw):
    """Taban çokgeninden (saat yönünün tersi, yukarıdan) dik prizma."""
    base = np.asarray(base, np.float64)
    n = len(base)
    fs = []
    for i in range(n):
        a, b = base[i], base[(i + 1) % n]
        fs.append(Face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col, **kw))
    if top:
        fs.append(Face([(p[0], p[1], z1) for p in base], col, **kw))
    if bottom:
        fs.append(Face([(p[0], p[1], z0) for p in base[::-1]], col, **kw))
    return fs


def frame_uv(a, b):
    """İki taban noktasından duvar düzlemi: o=a, u yatay (a→b), v yukarı."""
    a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
    o = np.array([a[0], a[1], 0.0])
    u = nrm([b[0] - a[0], b[1] - a[1], 0.0])
    return o, u, np.array([0, 0, 1.0])
