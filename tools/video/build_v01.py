# 01 Kabe Short: kelime zamanlarindan kurgu plani (EDL) ve ses karisimi uretir.
# Calisma klasoru VIDEO_WORK ortam degiskeninden okunur (fonts/, v01/img, v01/audio).
import json, os, subprocess, sys

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
V = f'{S}/v01'
TEMPO = 1.07
FONT = f'{S}/fonts/package'
W, H = 1080, 1920

raw = json.load(open(f'{V}/audio/words_take1.json'))['words']
words = [w for w in raw if not w['text'].startswith('[')]
for w in words:
    w['s'] = w['start'] / TEMPO
    w['e'] = w['end'] / TEMPO
NW = len(words)
assert NW == 125, NW
END = words[-1]['e'] + 1.6

def ws(i):
    return words[i]['s']

# sahneler: (ilk kelime, gorsel, hareket, efekt)
plan = [
    (0, 's01_4.png', {'scale': [1.0, 1.08], 'center': [[0.5, 0.56], [0.5, 0.5]]}, {'rain': 0.6, 'lightning': [0.9, 3.6]}),
    (9, 'S02_2.png', {'scale': [1.14, 1.05], 'center': [[0.5, 0.72], [0.5, 0.64]]}, {'mist': 0.32, 'mist_speed': 18}),
    (18, 'S03_2.png', {'scale': [1.0, 1.1], 'center': [[0.5, 0.52], [0.5, 0.47]]}, {}),
    (34, 'S04_2.png', {'scale': [1.08, 1.02], 'center': [[0.44, 0.55], [0.56, 0.55]]}, {}),
    (40, 'S05_2.png', {'scale': [1.0, 1.08], 'center': [[0.5, 0.6], [0.5, 0.66]]}, {'dust': 0.9}),
    (45, 'S06_3.png', {'scale': [1.02, 1.12], 'center': [[0.5, 0.64], [0.5, 0.5]]}, {}),
    (59, 'S07_3.png', {'scale': [1.08, 1.0], 'center': [[0.5, 0.44], [0.5, 0.5]]}, {'dust': 0.35}),
    (67, 'S08_3.png', {'scale': [1.0, 1.09], 'center': [[0.5, 0.66], [0.5, 0.56]]}, {'mist': 0.22, 'mist_speed': 10}),
    (83, 'S09_1.png', {'scale': [1.0, 1.08], 'center': [[0.5, 0.56], [0.5, 0.5]]}, {}),
    (91, 'S10_1.png', {'scale': [1.16, 1.24], 'center': [[0.4, 0.56], [0.38, 0.52]]}, {'mist': 0.12, 'mist_speed': 8}),
    (103, 'S12_2.png', {'scale': [1.0, 1.08], 'center': [[0.5, 0.55], [0.5, 0.6]]}, {}),
    (109, 'S11_1.png', {'scale': [1.0, 1.12], 'center': [[0.5, 0.52], [0.5, 0.48]]}, {}),
]
XF = 0.35
shots = []
for k, (wi, img, mot, fx) in enumerate(plan):
    start = 0.0 if k == 0 else max(0.0, ws(wi) - 0.22)
    nxt = END if k == len(plan) - 1 else max(0.0, ws(plan[k + 1][0]) - 0.22)
    xf = 0.0 if k == 0 else (0.6 if wi == 67 else XF)
    shots.append({'image': f'{V}/img/{img}', 'start': round(start, 3), 'dur': round(nxt - start + XF, 3),
                  'motion': mot, 'fx': fx, 'xfade': xf})
# Kling klibi varsa sel sahnesinde kullan
kl = f'{V}/kling_s01'
if os.path.isdir(kl) and len(os.listdir(kl)) > 100:
    shots[0].pop('image'); shots[0]['frames'] = kl; shots[0]['nframes'] = len(os.listdir(kl))

def disp(t):
    return t.replace('Hazreti', 'Hz.')

# altyazi: en cok 3 kelime / 20 harf, noktalamada boler; soru bolumunde altyazi yok
caps, cur = [], []
for i, w in enumerate(words[:117]):
    if i == 0:
        continue  # 1630 buyuk baslikta
    cur.append(i)
    text = ' '.join(disp(words[j]['text']) for j in cur)
    end_p = w['text'][-1] in '.,;?!'
    nxt_len = len(text) + (len(words[i + 1]['text']) + 1 if i + 1 < 117 else 99)
    if end_p or len(cur) >= 3 or nxt_len > 20:
        caps.append(cur); cur = []
if cur:
    caps.append(cur)
captions = []
for gi, g in enumerate(caps):
    st = words[g[0]]['s'] - 0.05
    en = words[g[-1]]['e'] + 0.12
    if gi + 1 < len(caps):
        en = min(max(en, words[g[-1]]['e']), words[caps[gi + 1][0]]['s'] - 0.05)
    captions.append({'start': round(st, 3), 'end': round(en, 3),
                     'words': [disp(words[j]['text']) for j in g],
                     'times': [[round(words[j]['s'], 3), round(words[j]['e'], 3)] for j in g]})

def sh_end(k):
    return shots[k]['start'] + shots[k]['dur'] - XF

cards = [
    {'top': 'İstanbul', 'bottom': 'Sultan IV. Murad dönemi', 'start': ws(34), 'end': sh_end(3) - 0.05},
    {'top': 'Mimar Rıdvan Ağa', 'bottom': "Mısır'dan görevlendirildi", 'start': ws(40), 'end': sh_end(4) - 0.05},
    {'top': '6,5 ay', 'bottom': "Temmuz 1631'de bitti", 'start': ws(45) + 0.3, 'end': ws(45) + 4.2},
    {'top': 'Bakara 2:127', 'bottom': 'Diyanet meali', 'start': ws(73), 'end': sh_end(7) - 0.05},
    {'top': '605', 'bottom': 'Kureyş', 'start': ws(83), 'end': sh_end(8) - 0.05},
    {'top': '684', 'bottom': 'Abdullah bin Zübeyr', 'start': ws(91), 'end': sh_end(9) - 0.05},
    {'top': '1614 taş', 'bottom': "Kâbe'nin dış yüzünde", 'start': ws(103), 'end': sh_end(10) - 0.05},
    {'top': '1996', 'bottom': 'Taşlar numaralanıp onarıldı', 'start': ws(109), 'end': words[116]['e'] + 0.2},
]
texts = [
    {'text': '1630', 'font': 'title', 'size': 150, 'cy': int(H * 0.13), 'start': 0.05, 'end': ws(9) - 0.1, 'fin': 0.15},
    {'text': "Kâbe'yi sel bastı", 'font': 'title', 'size': 80, 'cy': int(H * 0.215), 'start': 0.25, 'end': ws(9) - 0.1},
    {'text': "Kâbe'yi ilk gördüğünüz anı hatırlıyor musunuz?", 'font': 'title', 'size': 80, 'cy': int(H * 0.235),
     'start': ws(117) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.8), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.355), 'fill': [255, 210, 122],
     'stroke': 5, 'start': ws(123) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Kâbe” · Görseller temsilî çizimdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(117), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'fonts': {'title': f'{FONT}/700Bold/Lora_700Bold.ttf', 'title_semibold': f'{FONT}/600SemiBold/Lora_600SemiBold.ttf',
              'caption': f'{FONT}/800ExtraBold/Nunito_800ExtraBold.ttf', 'caption_reg': f'{FONT}/700Bold/Nunito_700Bold.ttf'},
    'shots': shots, 'captions': captions, 'cards': cards, 'texts': texts,
    'flashes': [[ws(67) - 0.3, ws(67) + 0.25]],
    'caption_size': 70, 'caption_cy': int(H * 0.655),
    'output_video': f'{V}/out/video_noaudio.mp4',
}
os.makedirs(f'{V}/out', exist_ok=True)
json.dump(edl, open(f'{V}/edl.json', 'w'), ensure_ascii=False, indent=1)

# ---------- ses ----------
A = f'{V}/audio'
def amb(name, t0, t1, db, fin=0.8, fout=1.0):
    return {'file': f'{A}/{name}.mp3', 't0': max(0.0, t0), 't1': t1, 'db': db, 'fin': fin, 'fout': fout, 'loop': True}
def one(name, t0, db):
    return {'file': f'{A}/{name}.mp3', 't0': max(0.0, t0), 'db': db, 'loop': False}
layers = [
    amb('storm', 0.0, ws(18), -15, fin=0.05, fout=2.0),
    amb('morning', ws(9) - 0.5, ws(34), -21),
    amb('harbor', ws(34) - 0.4, ws(40) + 0.3, -19),
    amb('site', ws(45) - 0.4, ws(67) - 0.2, -21),
    one('page', ws(67) - 0.45, -9),
    amb('wind', ws(67) - 0.2, ws(103), -20),
    amb('crowd', ws(103) - 0.3, END, -23, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -17))
inputs = ['-i', f'{A}/take1.mp3']
fc = [f'[0:a]atempo={TEMPO},aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9[nar]']
labels = ['[nar]']
for n, L in enumerate(layers, start=1):
    if L['loop']:
        inputs += ['-stream_loop', '-1', '-i', L['file']]
        d = L['t1'] - L['t0']
        fc.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.3f},asetpts=PTS-STARTPTS,'
                  f'afade=t=in:d={L["fin"]},afade=t=out:st={max(0, d - L["fout"]):.3f}:d={L["fout"]},'
                  f'volume={L["db"]}dB,adelay={int(L["t0"] * 1000)}|{int(L["t0"] * 1000)}[a{n}]')
    else:
        inputs += ['-i', L['file']]
        fc.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={L["db"]}dB,'
                  f'adelay={int(L["t0"] * 1000)}|{int(L["t0"] * 1000)}[a{n}]')
    labels.append(f'[a{n}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{END:.3f},'
          f'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[mix]')
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[mix]',
       '-c:a', 'pcm_s16le', f'{V}/out/mix.wav']
json.dump(cmd, open(f'{V}/audio_cmd.json', 'w'))
print('sure', round(END, 2), 'sahne', len(shots), 'altyazi', len(captions))
for k, s in enumerate(shots):
    print(k + 1, s['start'], round(s['start'] + s['dur'], 2), os.path.basename(s.get('image', s.get('frames', ''))))
