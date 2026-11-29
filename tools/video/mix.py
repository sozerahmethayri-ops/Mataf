# Ses karışımı: seslendirme + efekt katmanları numpy ile toplanır, sonra ffmpeg loudnorm (−14 LUFS).
# ffmpeg amix çok girişte anlatımı erken kesebiliyordu; burada her örnek elle yerleştirilir.
# Kullanım: python3 -I mix.py audio_layers.json cikti.wav
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

SR = 48000


def read_wav(p):
    with wave.open(p) as w:
        assert w.getframerate() == SR and w.getsampwidth() == 2, p
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
        x = x.reshape(-1, w.getnchannels())
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    return x


def write_wav(p, x):
    y = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(y.tobytes())


def main():
    cfg = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    END = cfg['duration']
    n = int(round(END * SR))
    mix = np.zeros((n, 2), np.float32)
    tmp = tempfile.mkdtemp()
    x = np.zeros((0, 2), np.float32)
    if cfg.get('narration'):
        # seslendirme: hız ve ses düzeyi ffmpeg ile, tek giriş
        nar = os.path.join(tmp, 'nar.wav')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', cfg['narration'], '-af',
                        f"atempo={cfg['tempo']},aresample={SR},aformat=sample_fmts=s16:channel_layouts=stereo,"
                        f"loudnorm=I=-16:TP=-2:LRA=9,aresample={SR}", '-ar', str(SR), '-ac', '2', '-sample_fmt', 's16', nar], check=True)
        x = read_wav(nar)
        m = min(len(x), n)
        mix[:m] += x[:m]
    for L in cfg['layers']:
        src = read_wav(L['file'])
        g = 10 ** (L['db'] / 20)
        i0 = int(L['t0'] * SR)
        if i0 >= n:
            continue
        if L.get('loop'):
            ln = int((L['t1'] - L['t0']) * SR)
            reps = ln // len(src) + 1
            s = np.tile(src, (reps, 1))[:ln].copy()
            fi = int(L.get('fin', 0.8) * SR); fo = int(L.get('fout', 1.0) * SR)
            if fi > 0:
                s[:fi] *= np.linspace(0, 1, fi)[:, None]
            if fo > 0:
                s[-fo:] *= np.linspace(1, 0, fo)[:, None]
        else:
            s = src.copy()
        s = s[:n - i0] * g
        mix[i0:i0 + len(s)] += s
    peak = np.abs(mix).max()
    raw = os.path.join(tmp, 'raw.wav')
    write_wav(raw, mix / max(1.0, peak / 0.9))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR}',
                    '-ar', str(SR), '-c:a', 'pcm_s16le', out], check=True)
    print('karışım', out, round(n / SR, 2), 'sn; anlatım', round(len(x) / SR, 2), 'sn')


if __name__ == '__main__':
    main()
