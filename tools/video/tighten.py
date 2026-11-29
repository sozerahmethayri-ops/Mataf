# Seslendirmedeki uzun duraklamaları kısaltır ve kelime zamanlarını yeni sese eşler.
# Kullanım: python3 -I tighten.py giris.mp3 words.json cikis.wav cikis_words.json [ust_sinir=0.42] [ilk_duraklama=0.7]
# Duraklama ffmpeg silencedetect ile bulunur (−38 dB, ≥ 0.3 sn); üst sınırdan uzun olanın ortası kesilir,
# iki yanında yarımşar sınır kadar sessizlik kalır. İlk duraklama (kancadan sonraki [pause]) daha uzun bırakılır.
import json
import re
import subprocess
import sys

src, wj, out, wout = sys.argv[1:5]
cap = float(sys.argv[5]) if len(sys.argv) > 5 else 0.42
first = float(sys.argv[6]) if len(sys.argv) > 6 else 0.7

log = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=noise=-38dB:d=0.3', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: (-?[0-9.]+)', log)]
ee = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', log)]
cuts = []
for k, (s, e) in enumerate(zip(ss, ee)):
    c = first if k == 0 else cap
    if s > 0.05 and e - s > c:
        cuts.append((s + c / 2, e - c / 2))


def remap(t):
    return t - sum(min(max(t - a, 0.0), b - a) for a, b in cuts)


expr = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in cuts) or '0'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af', f"aselect='not({expr})',asetpts=N/SR/TB",
                '-ar', '44100', '-ac', '1', out], check=True)
d = json.load(open(wj, encoding='utf-8'))
for w in d['words']:
    w['start'] = round(remap(w['start']), 3)
    w['end'] = round(remap(w['end']), 3)
json.dump(d, open(wout, 'w'), ensure_ascii=False, indent=1)
cut = sum(b - a for a, b in cuts)
print(f'{len(cuts)} duraklama kısaldı, {cut:.2f} sn kesildi; son kelime {d["words"][-1]["end"]:.2f} sn')
