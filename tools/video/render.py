# MATAF video kurgu motoru.
# Kendi çizim motorumuzun (sb/, scenes_*.py) sahnelerini kâğıt dokusu, tarih kartları ve
# kelime kelime vurgulu altyazıyla videoya çevirir.
# Kullanim: python3 -I render.py edl.json
import json, math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

EDL = json.load(open(sys.argv[1], encoding='utf-8'))
W, H, FPS = EDL['width'], EDL['height'], EDL.get('fps', 30)

# kendi çizim motorumuzla çizilen sahneler (scenes_*.py): yapay zekâ görseli yok
SCN = None
if EDL.get('scene_module'):
    import importlib.util
    os.environ.setdefault('SB_FONTS', EDL.get('fonts_dir', ''))
    os.environ.setdefault('SB_CACHE', EDL.get('cache_dir', ''))
    os.environ.setdefault('SB_SIZE', f'{W}x{H}')
    _spec = importlib.util.spec_from_file_location('scenes', EDL['scene_module'])
    SCN = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(SCN)
DUR = EDL['duration']
NF = int(round(DUR * FPS))
FONTS = EDL['fonts']

def smooth(t):
    t = min(1.0, max(0.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)

# ---------- kagit dokusu ve renk ----------
def make_paper(seed=3):
    r = np.random.default_rng(seed)
    acc = np.zeros((H, W), np.float32)
    for scale, amp in ((6, 0.45), (28, 0.3), (140, 0.25)):
        small = r.random((H // scale + 2, W // scale + 2)).astype(np.float32)
        im = Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        acc += np.asarray(im, np.float32) / 255.0 * amp
    fib = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(fib)
    for _ in range(1100):
        x, y = int(r.integers(0, W)), int(r.integers(0, H))
        L = int(r.integers(6, 34)); a = r.random() * math.pi
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=int(r.integers(40, 110)), width=1)
    fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0
    return (acc - acc.mean()) * 0.9 + fib * 0.3

PAPER = make_paper()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIGN = (1.0 - 0.22 * np.clip((rr - 0.55) / 0.85, 0, 1) ** 1.5).astype(np.float32)
del yy, xx, rr

def grade(f):
    # f: float 0..1 ; tek renk egrisi, kagit dokusu, kenar karartmasi
    f = 0.03 + f * 0.95
    f[..., 0] *= 1.025; f[..., 2] *= 0.965
    f = f * VIGN[..., None]
    f = f + PAPER[..., None] * 0.05
    return np.clip(f, 0, 1)

# ---------- hava katmanlari ----------
def rain_layer(t, strength=1.0):
    r = np.random.default_rng(int(t * FPS) % 5 + 11)
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for i in range(int(460 * strength)):
        x = int(r.integers(-200, W + 200)); y = int(r.integers(-200, H))
        L = int(r.integers(40, 120))
        d.line([(x, y), (x - L * 0.26, y + L)], fill=int(r.integers(60, 140)), width=int(r.integers(1, 3)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255.0

MIST = {}
def mist_layer(t, speed):
    if 'src' not in MIST:
        r = np.random.default_rng(5)
        acc = np.zeros((H, W * 2), np.float32)
        for scale, amp in ((200, 0.6), (70, 0.3), (26, 0.1)):
            small = r.random((H // scale + 2, (W * 2) // scale + 2)).astype(np.float32)
            im = Image.fromarray((small * 255).astype(np.uint8)).resize((W * 2, H), Image.BICUBIC)
            acc += np.asarray(im, np.float32) / 255.0 * amp
        MIST['src'] = np.clip((acc - 0.42) * 2.0, 0, 1)
    off = int(t * speed) % W
    return MIST['src'][:, off:off + W]

def dust_layer(t, seed=9, n=150):
    r = np.random.default_rng(seed)
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for i in range(n):
        x0, y0 = r.random() * W, r.random() * H
        sp = 10 + r.random() * 24; ph = r.random() * 6.28; rad = 1.6 + r.random() * 3.6
        x = (x0 + 20 * math.sin(t * 0.6 + ph)) % W
        y = (y0 - sp * t) % H
        a = int(110 + 120 * (0.5 + 0.5 * math.sin(t * 1.3 + ph)))
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=a)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.7)), np.float32) / 255.0

# ---------- kaynaklar ----------
_IMG = {}
def load(path):
    if path not in _IMG:
        _IMG[path] = Image.open(path).convert('RGB')
    return _IMG[path]

def cam_frame(shot, t):
    if 'frames' in shot:
        # onceden kareye acilmis video (1080x1920), sahne icindeki zamana gore
        k = int((t - shot['start']) * FPS)
        k = max(0, min(shot['nframes'] - 1, k))
        im = Image.open(os.path.join(shot['frames'], f'{k + 1:05d}.png')).convert('RGB')
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        return im
    im = load(shot['image'])
    iw, ih = im.size
    m = shot.get('motion', {})
    p = smooth((t - shot['start']) / max(1e-6, shot['dur']))
    s0, s1 = m.get('scale', [1.0, 1.06])
    c0, c1 = m.get('center', [[0.5, 0.5], [0.5, 0.5]])
    s = s0 + (s1 - s0) * p
    cx = c0[0] + (c1[0] - c0[0]) * p
    cy = c0[1] + (c1[1] - c0[1]) * p
    base = max(W / iw, H / ih)
    k = base * s
    vw, vh = W / k, H / k
    x0 = min(max(cx * iw - vw / 2, 0), iw - vw)
    y0 = min(max(cy * ih - vh / 2, 0), ih - vh)
    return im.transform((W, H), Image.AFFINE, (1 / k, 0, x0, 0, 1 / k, y0), resample=Image.BICUBIC)

# ---------- yazi ----------
_FC = {}
def font(name, size):
    key = (name, size)
    if key not in _FC:
        _FC[key] = ImageFont.truetype(FONTS[name], size)
    return _FC[key]

def wrap(words, f, maxw, space):
    lines, cur, cw = [], [], 0
    for w_ in words:
        ww = f.getlength(w_)
        add = ww if not cur else cw + space + ww
        if cur and add > maxw:
            lines.append(cur); cur, cw = [w_], ww
        else:
            cur.append(w_); cw = add
    if cur:
        lines.append(cur)
    return lines

def draw_words(canvas, words, active, fname, size, cy, alpha, fill, hi, stroke, maxw, band=False):
    if alpha <= 0.01 or not words:
        return
    f = font(fname, size)
    space = f.getlength(' ')
    lines = wrap(words, f, maxw, space)
    lh = int(size * 1.18)
    if band:
        bw = max(sum(f.getlength(w_) for w_ in ln) + space * (len(ln) - 1) for ln in lines) + size * 1.1
        bh = lh * len(lines) + size * 0.7
        bl = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(bl).rounded_rectangle([W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy + bh / 2], radius=int(size * 0.5), fill=(18, 11, 5, int(150 * alpha)))
        canvas.alpha_composite(bl.filter(ImageFilter.GaussianBlur(14)))
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer); ds = ImageDraw.Draw(sh)
    y = cy - lh * len(lines) / 2
    idx = 0
    for ln in lines:
        tw = sum(f.getlength(w_) for w_ in ln) + space * (len(ln) - 1)
        x = W / 2 - tw / 2
        for w_ in ln:
            col = hi if idx == active else fill
            ds.text((x + 3, y + 5), w_, font=f, fill=(15, 9, 4, int(170 * alpha)))
            d.text((x, y), w_, font=f, fill=col + (int(255 * alpha),), stroke_width=stroke,
                   stroke_fill=(28, 18, 8, int(235 * alpha)))
            x += f.getlength(w_) + space
            idx += 1
        y += lh
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    canvas.alpha_composite(layer)

def ribbon(canvas, top, bottom, cy, alpha):
    if alpha <= 0.01:
        return
    f1 = font('title', 84); f2 = font('title_semibold', 44)
    w1 = f1.getlength(top); w2 = f2.getlength(bottom) if bottom else 0
    bw = int(max(w1, w2) + 120); bh = 176 if bottom else 124
    x0 = (W - bw) // 2; y0 = int(cy - bh / 2)
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 6, y0 + 10, x0 + bw + 6, y0 + bh + 10], radius=28,
                                         fill=(20, 12, 5, int(110 * alpha)))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=28, fill=(247, 238, 217, int(232 * alpha)),
                        outline=(150, 98, 52, int(210 * alpha)), width=3)
    d.text(((W - w1) / 2, y0 + 12), top, font=f1, fill=(72, 40, 18, int(255 * alpha)))
    if bottom:
        d.text(((W - w2) / 2, y0 + 110), bottom, font=f2, fill=(128, 66, 30, int(255 * alpha)))
    canvas.alpha_composite(layer)

def fade(t, a, b, fin=0.35, fout=0.35):
    if t < a or t > b:
        return 0.0
    v = 1.0
    if fin > 0: v = min(v, (t - a) / fin)
    if fout > 0: v = min(v, (b - t) / fout)
    return max(0.0, min(1.0, v))

SHOTS = EDL['shots']; CAPS = EDL.get('captions', []); CARDS = EDL.get('cards', []); TEXTS = EDL.get('texts', [])

def render(fi):
    t = fi / FPS
    act = [s for s in SHOTS if s['start'] - 1e-6 <= t < s['start'] + s['dur'] + 1e-6] or [SHOTS[-1]]
    f = None
    for s in act:
        if 'scene' in s:
            fr = SCN.SCENES[s['scene']](t - s['start'], s['dur'])
        else:
            fr = np.asarray(cam_frame(s, t), np.float32) / 255.0
        fx = s.get('fx', {})
        if 'rain' in fx:
            rl = rain_layer(t, fx['rain'])[..., None]
            fr = fr * (1 - rl * 0.33) + rl * 0.33 * np.array([0.78, 0.84, 0.92])
        if 'lightning' in fx:
            for lt in fx['lightning']:
                tl = t - s['start']
                if lt <= tl <= lt + 0.6:
                    k = math.exp(-((tl - lt) * 8.0)) * 0.32
                    fr = fr + k * np.array([0.72, 0.8, 1.0])
        if 'mist' in fx:
            ml = (mist_layer(t, fx.get('mist_speed', 14.0)) * fx['mist'])[..., None]
            fr = fr * (1 - ml) + ml * np.array([0.87, 0.86, 0.83])
        if 'dust' in fx:
            dl = (dust_layer(t) * fx['dust'])[..., None]
            fr = fr + dl * np.array([1.0, 0.88, 0.62]) * 0.55
        a = 1.0
        x = s.get('xfade', 0.0)
        if f is not None and x > 0 and t < s['start'] + x:
            a = smooth((t - s['start']) / x)
        f = fr if f is None else f * (1 - a) + fr * a
    for fl in EDL.get('flashes', []):
        a0, a1 = fl
        if a0 <= t <= a1:
            k = math.sin(math.pi * (t - a0) / (a1 - a0)) * 0.5
            f = f * (1 - k) + k * np.array([0.97, 0.93, 0.84])
    f = grade(np.clip(f, 0, 1))
    canvas = Image.fromarray((f * 255).astype(np.uint8)).convert('RGBA')
    for c in CARDS:
        ribbon(canvas, c['top'], c.get('bottom', ''), c.get('cy', int(H * 0.14)), fade(t, c['start'], c['end']))
    for tx in TEXTS:
        a = fade(t, tx['start'], tx['end'], tx.get('fin', 0.3), tx.get('fout', 0.3))
        if a > 0:
            draw_words(canvas, tx['text'].split(' '), -1, tx.get('font', 'title'), tx.get('size', 80),
                       tx.get('cy', int(H * 0.2)), a, tuple(tx.get('fill', [255, 250, 240])), (255, 210, 122),
                       tx.get('stroke', 0), tx.get('maxw', int(W * 0.84)), tx.get('band', False))
    for cp in CAPS:
        if cp['start'] <= t < cp['end']:
            act_i = -1
            for i, (ws, we) in enumerate(cp['times']):
                if ws <= t:
                    act_i = i
            a = min(1.0, (t - cp['start']) / 0.06)
            draw_words(canvas, cp['words'], act_i, 'caption', EDL.get('caption_size', 70),
                       EDL.get('caption_cy', int(H * 0.66)), a, (255, 255, 255), (255, 210, 122), 6,
                       int(W * 0.86))
    return np.asarray(canvas.convert('RGB'), np.uint8).tobytes()

def main():
    out = EDL['output_video']
    only = EDL.get('only_frames')
    if only:
        os.makedirs(out, exist_ok=True)
        with ProcessPoolExecutor(max_workers=EDL.get('workers', 4)) as ex:
            for fi, buf in zip(only, ex.map(render, only)):
                Image.frombytes('RGB', (W, H), buf).save(os.path.join(out, f'f{fi:05d}.jpg'), quality=90)
        print('kareler', out); return
    # Parça parça kodlar (varsayılan 300 kare): süreç yarıda kesilirse biten parçalar korunur, yeniden çalıştırınca
    # kalan parçalardan sürer. Parça klasörü kurgu dosyasına ve sahne kodunun kaynağına bağlı: kod değişince eski parçalar kullanılmaz.
    import hashlib, shutil
    here = os.path.dirname(os.path.abspath(__file__))
    hs = hashlib.sha1(json.dumps(EDL, sort_keys=True).encode())
    if EDL.get('scene_module'):
        hs.update(open(EDL['scene_module'], 'rb').read())
    for name in sorted(sys.modules):
        f = getattr(sys.modules[name], '__file__', None) or ''
        if f.endswith('.py') and os.path.abspath(f).startswith(here):
            hs.update(open(f, 'rb').read())
    parts = out + '.parts_' + hs.hexdigest()[:12]
    os.makedirs(parts, exist_ok=True)
    seg = int(EDL.get('segment_frames', 300))
    nseg = (NF + seg - 1) // seg
    with ProcessPoolExecutor(max_workers=EDL.get('workers', 4)) as ex:
        # işçileri ffmpeg borusu açılmadan başlat: yoksa çatallanan işçiler borunun yazma ucunu miras alır, ffmpeg kapanmaz
        list(ex.map(abs, range(EDL.get('workers', 4) * 2)))
        for k in range(nseg):
            path = os.path.join(parts, f'seg_{k:04d}.mp4')
            if os.path.exists(path):
                print(f'parça {k + 1}/{nseg} hazır', flush=True)
                continue
            f0, f1 = k * seg, min(NF, (k + 1) * seg)
            tmp = path + '.tmp.mp4'
            cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                   '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(EDL.get('crf', 19)),
                   '-pix_fmt', 'yuv420p', tmp]
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            for i, buf in zip(range(f0, f1), ex.map(render, range(f0, f1), chunksize=6)):
                p.stdin.write(buf)
                if i % 150 == 0:
                    print(f'kare {i}/{NF}', flush=True)
            p.stdin.close()
            if p.wait() != 0:
                raise SystemExit(f'ffmpeg hata verdi: parça {k}')
            os.replace(tmp, path)
    lst = os.path.join(parts, 'list.txt')
    with open(lst, 'w') as fh:
        for k in range(nseg):
            fh.write(f"file 'seg_{k:04d}.mp4'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                    '-movflags', '+faststart', out], check=True)
    shutil.rmtree(parts, ignore_errors=True)
    print('bitti', out)

if __name__ == '__main__':
    main()
