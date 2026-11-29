# Ses efektleri: tamamen kodla (gürültü, filtre, zarf) üretilir; yapay zekâ ve çalgı yok.
# Kullanım: python3 -I sfx.py cikti_klasoru [ad ...]
import math
import os
import sys
import wave

import numpy as np

SR = 48000
R = np.random.default_rng(2026)


def save(path, x):
    x = np.asarray(x, np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    peak = np.max(np.abs(x)) + 1e-9
    x = x / peak * 0.89
    y = (x * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(y.tobytes())


def shaped(dur, resp, block=4096, seed=None):
    """Zamanla değişen süzgeçli gürültü: resp(f_dizisi, t_saniye) -> genlik."""
    r = R if seed is None else np.random.default_rng(seed)
    n = int(dur * SR)
    hop = block // 2
    win = np.hanning(block)
    out = np.zeros(n + block)
    f = np.fft.rfftfreq(block, 1 / SR)
    for s in range(0, n, hop):
        x = r.normal(0, 1, block) * win
        X = np.fft.rfft(x) * resp(f, s / SR)
        out[s:s + block] += np.fft.irfft(X, block) * win
    return out[:n]


def band(f, lo, hi, slope=2.0):
    a = 1 / (1 + (lo / np.maximum(f, 1)) ** (2 * slope))
    b = 1 / (1 + (np.maximum(f, 1) / hi) ** (2 * slope))
    return a * b


def env(n, a, d, sustain=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (sustain + (1 - sustain) * np.exp(-np.maximum(0, t - a) / d))
    return e


def stereo(x, width=0.3, seed=0):
    r = np.random.default_rng(seed)
    d = int(SR * 0.012)
    l = x
    rr = np.concatenate([np.zeros(d), x[:-d]]) * (1 - width) + x * width
    return np.stack([l, rr], 1)


def rain(dur=12.0):
    x = shaped(dur, lambda f, t: band(f, 400, 9000, 1.2) * (f / 3000 + 0.3) ** 0.3)
    # damla tıkırtıları
    n = len(x)
    for _ in range(int(dur * 260)):
        p = int(R.uniform(0, n - 600))
        L = int(R.uniform(60, 400))
        click = R.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 5)) * R.uniform(0.3, 1.4)
        x[p:p + L] += click * 0.6
    lfo = 1 + 0.12 * np.sin(np.arange(n) / SR * 2 * math.pi * 0.13)
    return stereo(x * lfo, 0.2, 1)


def thunder(dur=5.0):
    n = int(dur * SR)
    crack = shaped(dur, lambda f, t: band(f, 60, 6000, 1.0) * math.exp(-t / 0.25), seed=3)
    rum = shaped(dur, lambda f, t: band(f, 25, 260, 1.5) * (0.6 + 0.4 * math.sin(t * 5.1) ** 2) * math.exp(-t / 1.6), seed=4)
    x = crack * 0.6 + rum * 2.2
    x *= env(n, 0.01, 1.8, 0.0) * 0.7 + 0.3 * env(n, 0.05, 3.0)
    return stereo(x, 0.4, 2)


def flood(dur=12.0):
    x = shaped(dur, lambda f, t: band(f, 60, 1800, 1.2) * (1 + 0.5 * math.sin(t * 1.7) * math.sin(t * 0.6)), seed=5)
    g = shaped(dur, lambda f, t: band(f, 200 + 150 * math.sin(t * 2.3) ** 2, 900, 3) * (0.5 + 0.5 * math.sin(t * 3.7) ** 4), seed=6)
    return stereo(x + g * 0.8, 0.5, 3)


def collapse(dur=4.0):
    n = int(dur * SR)
    thump = shaped(dur, lambda f, t: band(f, 20, 160, 2) * math.exp(-t / 0.5), seed=7)
    x = thump * 3.0
    for _ in range(170):
        p = int(abs(R.normal(0.35, 0.45)) * SR)
        if p >= n - 4000:
            continue
        L = int(R.uniform(300, 2400))
        hit = R.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 6))
        # taş çarpması: kısa, alçak geçirgen
        hit = np.convolve(hit, np.ones(6) / 6, 'same') * R.uniform(0.2, 1.0)
        x[p:p + L] += hit
    hiss = shaped(dur, lambda f, t: band(f, 800, 6000, 1) * math.exp(-t / 1.6) * min(1, t / 0.2), seed=8)
    return stereo(x + hiss * 0.25, 0.4, 4)


def wind(dur=14.0, lo=250, hi=900, seed=9):
    x = shaped(dur, lambda f, t: band(f, lo * (1 + 0.3 * math.sin(t * 0.37)), hi * (1 + 0.4 * math.sin(t * 0.23 + 1)), 2) *
               (0.55 + 0.45 * math.sin(t * 0.5) ** 2), seed=seed)
    return stereo(x, 0.6, 5)


def birds(dur=12.0, count=14, seed=10):
    n = int(dur * SR)
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for _ in range(count):
        p = int(r.uniform(0.2, dur - 1.0) * SR)
        for k in range(int(r.integers(2, 5))):
            L = int(r.uniform(0.05, 0.12) * SR)
            t = np.arange(L) / SR
            f0 = r.uniform(2800, 4200); f1 = f0 + r.uniform(-1200, 1500)
            ph = 2 * math.pi * (f0 * t + (f1 - f0) * t * t / (2 * t[-1]))
            chirp = np.sin(ph + 0.8 * np.sin(2 * math.pi * 40 * t)) * np.sin(np.pi * t / t[-1]) ** 2
            q = p + int(k * r.uniform(0.09, 0.16) * SR)
            if q + L < n:
                x[q:q + L] += chirp * r.uniform(0.3, 0.8)
    return stereo(x, 0.7, 6)


def knocks(dur=4.0, times=None, seed=11):
    n = int(dur * SR)
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    times = times if times is not None else np.cumsum(r.uniform(0.12, 0.3, 30))
    for tt in times:
        p = int(tt * SR)
        L = int(0.25 * SR)
        if p + L >= n:
            break
        t = np.arange(L) / SR
        f = r.uniform(180, 420)
        k = (np.sin(2 * math.pi * f * t) + 0.5 * np.sin(2 * math.pi * f * 2.7 * t)) * np.exp(-t / 0.045)
        k += r.normal(0, 1, L) * np.exp(-t / 0.006) * 0.6
        x[p:p + L] += k * r.uniform(0.5, 1.0)
    return stereo(x, 0.3, 7)


def cloth(dur=2.5, seed=12):
    x = shaped(dur, lambda f, t: band(f, 150, 2500, 1.5) * (0.3 + 0.7 * abs(math.sin(t * 9.0))) * math.sin(math.pi * min(1, t / dur)), seed=seed)
    return stereo(x, 0.5, 8)


def chisel(dur=12.0, rate=3.2, seed=13):
    n = int(dur * SR)
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    t0 = 0.0
    while True:
        t0 += r.exponential(1 / rate)
        p = int(t0 * SR)
        L = int(0.12 * SR)
        if p + L >= n:
            break
        t = np.arange(L) / SR
        f = r.uniform(2200, 3800)
        k = np.sin(2 * math.pi * f * t) * np.exp(-t / 0.018) + r.normal(0, 1, L) * np.exp(-t / 0.004)
        x[p:p + L] += k * r.uniform(0.25, 0.9)
    bed = shaped(dur, lambda f, t: band(f, 80, 700, 1.5), seed=seed + 1) * 0.15
    return stereo(x + bed, 0.4, 9)


def page(dur=1.0, seed=14):
    x = shaped(dur, lambda f, t: band(f, 900 + 3000 * t, 7000, 1.2) * math.sin(math.pi * min(1, t / 0.7)) ** 2, seed=seed)
    n = len(x)
    for _ in range(25):
        p = int(R.uniform(0.05, 0.6) * SR)
        L = int(R.uniform(80, 300))
        if p + L < n:
            x[p:p + L] += R.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * 0.8
    return stereo(x, 0.3, 10)


def whoosh(dur=0.9, seed=15):
    x = shaped(dur, lambda f, t: band(f, 300 + 2400 * math.sin(math.pi * t / dur), 1200 + 4000 * math.sin(math.pi * t / dur), 2) *
               math.sin(math.pi * min(1, t / dur)) ** 2, seed=seed)
    return stereo(x, 0.6, 11)


def scratch(dur=2.6, seed=16):
    x = shaped(dur, lambda f, t: band(f, 1500, 8000, 1.5) * (0.4 + 0.6 * abs(math.sin(t * 13))), seed=seed)
    return stereo(x, 0.2, 12)


def room(dur=5.0, seed=17):
    """Kandil ışığında oda: alçak oda sesi + seyrek çıtırtı."""
    x = shaped(dur, lambda f, t: band(f, 40, 400, 1.2), seed=seed) * 0.5
    n = len(x)
    r = np.random.default_rng(seed)
    for _ in range(int(dur * 7)):
        p = int(r.uniform(0, n - 400))
        L = int(r.uniform(40, 220))
        x[p:p + L] += r.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * r.uniform(0.2, 0.7)
    return stereo(x, 0.3, 13)


def stamp(dur=0.8, seed=18):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * math.pi * 95 * t) * np.exp(-t / 0.05) * 1.2 + np.random.default_rng(seed).normal(0, 1, n) * np.exp(-t / 0.01) * 0.5
    return stereo(x, 0.1, 14)


def fire(dur=8.0, seed=19):
    roar = shaped(dur, lambda f, t: band(f, 40, 500, 1.3) * (0.7 + 0.3 * math.sin(t * 1.3)), seed=seed)
    n = len(roar)
    r = np.random.default_rng(seed)
    x = roar * 0.7
    for _ in range(int(dur * 30)):
        p = int(r.uniform(0, n - 600))
        L = int(r.uniform(60, 500))
        x[p:p + L] += r.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 5)) * r.uniform(0.2, 1.0)
    return stereo(x, 0.5, 15)


def murmur(dur=8.0, seed=20):
    """Kalabalık uğultusu: hece hızında genlik oynamalı, konuşma bandında katmanlı gürültü (sözcük yok)."""
    n = int(dur * SR)
    acc = np.zeros(n)
    r = np.random.default_rng(seed)
    t = np.arange(n) / SR
    for k in range(10):
        lo = r.uniform(180, 380); hi = r.uniform(900, 1700)
        x = shaped(dur, lambda f, tt, lo=lo, hi=hi: band(f, lo, hi, 1.8), seed=seed + k + 1)
        mod = 0.45 + 0.55 * np.abs(np.sin(2 * math.pi * r.uniform(2.5, 5.0) * t + r.uniform(0, 6))) ** 2
        mod *= 0.6 + 0.4 * np.sin(2 * math.pi * r.uniform(0.1, 0.3) * t + r.uniform(0, 6))
        acc += x * mod
    bed = shaped(dur, lambda f, tt: band(f, 60, 600, 1.2), seed=seed + 50) * 0.6
    return stereo(acc + bed, 0.7, 16)


def coins(dur=4.0, n=70, seed=23):
    """Sikke şıngırtısı: kısa, sönümlü madenî tınılar (çalgı değil)."""
    m = int(dur * SR)
    r = np.random.default_rng(seed)
    x = np.zeros(m)
    for _ in range(n):
        p = int(r.uniform(0.0, dur - 0.3) * SR)
        L = int(0.25 * SR)
        t = np.arange(L) / SR
        f = r.uniform(2600, 5200)
        k = (np.sin(2 * math.pi * f * t) + 0.6 * np.sin(2 * math.pi * f * 1.48 * t) + 0.3 * np.sin(2 * math.pi * f * 2.3 * t)) * np.exp(-t / 0.05)
        k += r.normal(0, 1, L) * np.exp(-t / 0.003) * 0.5
        x[p:p + L] += k * r.uniform(0.2, 0.8)
    return stereo(x, 0.5, 18)


def market(dur=6.0):
    """Liman/şehir: uzak rüzgâr + martı benzeri kuş çığlıkları (çalgı yok)."""
    w = wind(dur, 200, 700, seed=31)[:, 0]
    n = len(w)
    x = w * 0.6
    r = np.random.default_rng(32)
    for _ in range(5):
        p = int(r.uniform(0.3, dur - 1.0) * SR)
        L = int(0.45 * SR)
        t = np.arange(L) / SR
        f = 1500 + 900 * np.sin(np.pi * t / t[-1]) - 600 * t
        ph = 2 * math.pi * np.cumsum(f) / SR
        cry = np.sin(ph) * np.sin(np.pi * t / t[-1]) ** 1.5 * (0.6 + 0.4 * np.sin(2 * math.pi * 23 * t))
        x[p:p + L] += cry * 0.25
    return stereo(x, 0.6, 17)


def thud(dur=0.9, seed=24):
    """Taşın yere konması: alçak gümbürtü + kum ve çakıl hışırtısı."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    body = np.sin(2 * math.pi * (70 + 25 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.08) * 1.3
    crunch = shaped(dur, lambda f, tt: band(f, 600, 5000, 1.4) * math.exp(-tt / 0.09), seed=seed) * 0.5
    x = body + crunch
    for _ in range(14):
        p = int(r.uniform(0.02, 0.35) * SR)
        L = int(r.uniform(60, 260))
        if p + L < n:
            x[p:p + L] += r.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 5)) * r.uniform(0.1, 0.35)
    return stereo(x, 0.2, 19)


def water(dur=10.0, seed=25):
    """Kuyu: derinden gelen su şırıltısı ve seyrek damla (döngüye uygun)."""
    lap = shaped(dur, lambda f, t: band(f, 200, 1800, 1.5) * (0.55 + 0.45 * math.sin(t * 2.3) ** 2), seed=seed) * 0.5
    n = len(lap)
    r = np.random.default_rng(seed)
    x = lap
    for _ in range(int(dur * 2.2)):
        p = int(r.uniform(0, dur - 0.2) * SR)
        L = int(0.12 * SR)
        t = np.arange(L) / SR
        f0 = r.uniform(900, 1700)
        drop = np.sin(2 * math.pi * (f0 + 2200 * t) * t) * np.exp(-t / 0.025)
        x[p:p + L] += drop * r.uniform(0.15, 0.45)
    return stereo(x, 0.5, 20)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    items = {'rain': rain(), 'thunder': thunder(), 'flood': flood(), 'collapse': collapse(), 'wind': wind(),
             'wind_soft': wind(14, 300, 700, seed=21), 'birds': birds(), 'birds_dawn': birds(10, 22, seed=40),
             'knocks': knocks(), 'cloth': cloth(), 'chisel': chisel(), 'page': page(), 'whoosh': whoosh(),
             'scratch': scratch(), 'room': room(), 'stamp': stamp(), 'fire': fire(), 'murmur': murmur(), 'harbor': market(),
             'coins': coins(), 'thud': thud(), 'water': water()}
    only = set(sys.argv[2:])   # ad verilirse yalnız onlar yazılır
    for k, v in items.items():
        if only and k not in only:
            continue
        save(os.path.join(out, k + '.wav'), v)
        print(k, round(len(v) / SR, 2))
