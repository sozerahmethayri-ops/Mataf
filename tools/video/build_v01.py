# 01 Kâbe Short (1630 seli): kelime zamanlarından kurgu planı (EDL) ve ses karışımı.
# Görüntü: scenes_v01.py (kendi motorumuz). Ses: ElevenLabs seslendirmesi + sfx.py efektleri.
import json
import os

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v01'
TEMPO = 1.07
FONT = f'{S}/fonts/package'
W, H = 1080, 1920

raw = json.load(open(f'{V}/audio/words_take1.json'))['words']
words = [w for w in raw if not w['text'].startswith('[')]
for w in words:
    w['s'] = w['start'] / TEMPO
    w['e'] = w['end'] / TEMPO
assert len(words) == 125, len(words)
END = words[-1]['e'] + 1.6


def ws(i):
    return words[i]['s']


# sahneler: (ilk kelime, sahne adı)
plan = [(0, 'flood'), (9, 'collapse'), (18, 'fetva'), (25, 'boards'), (34, 'map'), (45, 'rebuild'),
        (67, 'foundation'), (83, 'quraysh'), (91, 'zubayr'), (103, 'stones'), (117, 'today')]
XF = 0.35
shots = []
for k, (wi, name) in enumerate(plan):
    start = 0.0 if k == 0 else max(0.0, ws(wi) - 0.22)
    nxt = END if k == len(plan) - 1 else max(0.0, ws(plan[k + 1][0]) - 0.22)
    xf = 0.0 if k == 0 else (0.6 if wi == 67 else XF)
    shots.append({'scene': name, 'start': round(start, 3), 'dur': round(nxt - start + (XF if k < len(plan) - 1 else 0), 3), 'xfade': xf})


def disp(t):
    return t.replace('Hazreti', 'Hz.')


caps, cur = [], []
for i, w in enumerate(words[:117]):
    if i == 0:
        continue  # 1630 büyük başlıkta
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
    captions.append({'start': round(st, 3), 'end': round(en, 3), 'words': [disp(words[j]['text']) for j in g],
                     'times': [[round(words[j]['s'], 3), round(words[j]['e'], 3)] for j in g]})


def sh_end(k):
    return shots[k]['start'] + shots[k]['dur'] - XF


cards = [
    {'top': 'İstanbul', 'bottom': 'Sultan IV. Murad dönemi', 'start': ws(34), 'end': ws(40) - 0.3},
    {'top': 'Mimar Rıdvan Ağa', 'bottom': "Mısır'dan görevlendirildi", 'start': ws(40), 'end': sh_end(4) - 0.05},
    {'top': '6,5 ay', 'bottom': "Temmuz 1631'de bitti", 'start': ws(45) + 0.3, 'end': ws(45) + 4.2},
    {'top': 'Bakara 2:127', 'bottom': 'Diyanet meali', 'start': ws(73), 'end': sh_end(6) - 0.05},
    {'top': '605', 'bottom': 'Kureyş', 'start': ws(83), 'end': sh_end(7) - 0.05},
    {'top': '684', 'bottom': 'Abdullah bin Zübeyr', 'start': ws(91), 'end': sh_end(8) - 0.05},
    {'top': '1614 taş', 'bottom': "Kâbe'nin dış yüzünde", 'start': ws(103), 'end': ws(109) - 0.1},
    {'top': '1996', 'bottom': 'Taşlar numaralanıp onarıldı', 'start': ws(109), 'end': words[116]['e'] + 0.2},
]
texts = [
    {'text': '1630', 'font': 'title', 'size': 150, 'cy': int(H * 0.13), 'start': 0.05, 'end': ws(9) - 0.1, 'fin': 0.15},
    {'text': "Kâbe'yi sel bastı", 'font': 'title', 'size': 80, 'cy': int(H * 0.215), 'start': 0.25, 'end': ws(9) - 0.1},
    {'text': "Kâbe'yi ilk gördüğünüz anı hatırlıyor musunuz?", 'font': 'title', 'size': 80, 'cy': int(H * 0.235),
     'start': ws(117) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.8), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.355), 'fill': [255, 210, 122],
     'stroke': 5, 'start': ws(123) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Kâbe” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(117), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v01.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
    'fonts': {'title': f'{FONT}/700Bold/Lora_700Bold.ttf', 'title_semibold': f'{FONT}/600SemiBold/Lora_600SemiBold.ttf',
              'caption': f'{FONT}/800ExtraBold/Nunito_800ExtraBold.ttf', 'caption_reg': f'{FONT}/700Bold/Nunito_700Bold.ttf'},
    'shots': shots, 'captions': captions, 'cards': cards, 'texts': texts,
    'flashes': [[ws(67) - 0.3, ws(67) + 0.25]],
    'caption_size': 70, 'caption_cy': int(H * 0.655),
    'output_video': f'{V}/out/video_noaudio.mp4',
}
os.makedirs(f'{V}/out', exist_ok=True)
json.dump(edl, open(f'{V}/edl.json', 'w'), ensure_ascii=False, indent=1)

# ---------- ses: seslendirme + kendi efektlerimiz (sfx.py) ----------
A = f'{V}/sfx'
st = {s['scene']: s['start'] for s in shots}


def amb(name, t0, t1, db, fin=0.8, fout=1.0):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 't1': t1, 'db': db, 'fin': fin, 'fout': fout, 'loop': True}


def one(name, t0, db):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 'db': db, 'loop': False}


layers = [
    amb('rain', 0.0, st['collapse'] + 1.6, -15, fin=0.05, fout=1.4),
    amb('flood', 0.0, st['collapse'] + 0.3, -17, fin=0.4, fout=0.6),
    one('thunder', 0.9, -5), one('thunder', 2.75, -16), one('thunder', 4.55, -6),
    amb('wind_soft', st['collapse'] - 0.2, st['fetva'] + 0.3, -21),
    one('collapse', st['collapse'] + 0.95, -4),
    amb('room', st['fetva'] - 0.2, st['boards'] + 0.3, -15, fin=0.4),
    one('stamp', st['fetva'] + 2.5, -6),
    amb('birds', st['boards'] - 0.2, st['map'] + 0.4, -22),
    amb('wind_soft', st['boards'] - 0.2, st['map'] + 0.4, -25),
    {'file': f'{A}/knocks.wav', 't0': st['boards'] + 0.35, 'db': -13, 'loop': False},
    one('cloth', st['boards'] + 2.85, -12),
    one('scratch', st['map'] + 0.25, -18), one('scratch', st['map'] + 3.65, -18),
    amb('wind_soft', st['map'] - 0.2, st['rebuild'] + 0.3, -27),
    amb('chisel', st['rebuild'] - 0.1, st['foundation'] + 0.2, -17),
    amb('wind', st['rebuild'] - 0.1, st['foundation'] + 0.2, -27),
    one('page', ws(67) - 0.45, -8),
    amb('birds_dawn', st['foundation'], st['quraysh'] + 0.3, -20),
    amb('wind_soft', st['foundation'], st['zubayr'] + 0.3, -24),
    amb('fire', st['zubayr'] - 0.1, st['zubayr'] + 4.0, -14, fin=0.3, fout=0.9),
    amb('wind', st['zubayr'], st['stones'] + 0.3, -25),
    amb('murmur', st['stones'] - 0.1, st['today'] + 0.2, -25),
    amb('chisel', st['stones'] + 5.2, st['stones'] + 7.3, -24, fin=0.3, fout=0.5),
    amb('murmur', st['today'] - 0.2, END, -19, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -18))
inputs = ['-i', f'{V}/audio/take1.mp3']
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
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2))
