# 05 Emevî Camii Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v05/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı. Kelime zamanları v05/audio/words.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v05'
TEMPO = 1.07
FONT = f'{S}/fonts/package'
W, H = 1080, 1920


def norm(s):
    return re.sub(r"[^\wâîûçğıöşüÂÎÛÇĞİÖŞÜ]", '', s.lower())


units = []   # (gösterilen, okunan kelime sayısı)
for m in re.finditer(r'\{([^|}]*)\|([^}]*)\}(\S*)|(\S+)', open(f'{V}/script.txt', encoding='utf-8').read()):
    if m.group(4) is not None:
        if not m.group(4).startswith('['):
            units.append((m.group(4), 1))
    else:
        units.append((m.group(1) + m.group(3), len(m.group(2).split())))
raw = json.load(open(f'{V}/audio/words.json'))['words']
toks = [w for w in raw if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
assert sum(n for _, n in units) == len(toks), (sum(n for _, n in units), len(toks))
words, k = [], 0
for txt, n in units:
    grp = toks[k:k + n]
    words.append({'text': txt, 's': grp[0]['start'] / TEMPO, 'e': grp[-1]['end'] / TEMPO})
    k += n
N = len(words)
END = words[-1]['e'] + 1.6


def wi(prefix, start=0):
    for i in range(start, N):
        if words[i]['text'].startswith(prefix):
            return i
    raise KeyError(prefix)


def ws(i):
    return words[i]['s']


i_tem = wi("Şam'daki"); i_chu = wi('Sonra'); i_con = wi("635"); i_bld = wi('Emevî', i_con); i_mos = wi('Duvarlarına')
i_f1 = wi("1069"); i_f2 = wi("1894"); i_shr = wi('İçeride'); i_isa = wi('Doğudaki'); i_q = wi('Emevî', i_isa)
plan = [(0, 'e_hook'), (i_tem, 'e_temple'), (i_chu, 'e_church'), (i_con, 'e_conquest'), (i_bld, 'e_build'), (i_mos, 'e_mosaic'),
        (i_f1, 'e_fire1'), (i_f2, 'e_fire2'), (i_shr, 'e_shrine'), (i_isa, 'e_isa'), (i_q, 'e_question')]
XF = 0.35
shots = []
for k, (w0, name) in enumerate(plan):
    start = 0.0 if k == 0 else max(0.0, ws(w0) - 0.22)
    nxt = END if k == len(plan) - 1 else max(0.0, ws(plan[k + 1][0]) - 0.22)
    shots.append({'scene': name, 'start': round(start, 3), 'dur': round(nxt - start + (XF if k < len(plan) - 1 else 0), 3),
                  'xfade': 0.0 if k == 0 else XF})
st = {s['scene']: s['start'] for s in shots}


def rel(shot, prefix, after):
    return round(ws(wi(prefix, after)) - st[shot], 3)


cues = {'e_build': {'usta': rel('e_build', 'Halifenin', i_bld), 'kule': rel('e_build', 'Tapınağın', i_bld)},
        'e_fire1': {'melik': rel('e_fire1', 'Selçuklu', i_f1)},
        'e_fire2': {'hamid': rel('e_fire2', 'Sultan', i_f2)}}
json.dump({'cues': cues}, open(f'{V}/timing.json', 'w'), ensure_ascii=False, indent=1)

caps, cur = [], []
for i in range(i_q):
    cur.append(i)
    text = ' '.join(words[j]['text'] for j in cur)
    end_p = words[i]['text'][-1] in '.,;?!:'
    nxt_len = len(text) + (len(words[i + 1]['text']) + 1 if i + 1 < i_q else 99)
    if end_p or len(cur) >= 3 or nxt_len > 20:
        caps.append(cur); cur = []
if cur:
    caps.append(cur)
captions = []
for gi, g in enumerate(caps):
    s0 = words[g[0]]['s'] - 0.05
    en = words[g[-1]]['e'] + 0.12
    if gi + 1 < len(caps):
        en = min(max(en, words[g[-1]]['e']), words[caps[gi + 1][0]]['s'] - 0.05)
    captions.append({'start': round(s0, 3), 'end': round(en, 3), 'words': [words[j]['text'] for j in g],
                     'times': [[round(words[j]['s'], 3), round(words[j]['e'], 3)] for j in g]})


def sh_end(name):
    s = next(x for x in shots if x['scene'] == name)
    return s['start'] + s['dur'] - XF


cards = [
    {'top': 'MÖ I. yüzyıl', 'bottom': 'Jüpiter tapınağı', 'start': ws(i_tem), 'end': sh_end('e_temple') - 0.05},
    {'top': 'IV. yüzyıl', 'bottom': 'Aziz Yohannes Kilisesi', 'start': ws(i_chu), 'end': sh_end('e_church') - 0.05},
    {'top': '635', 'bottom': 'Ebû Ubeyde b. Cerrâh', 'start': ws(i_con), 'end': sh_end('e_conquest') - 0.05},
    {'top': '705–714', 'bottom': 'Emevî Halifesi Velîd', 'start': ws(i_bld), 'end': ws(wi('Halifenin', i_bld)) - 0.1},
    {'top': 'Bizans ustaları', 'bottom': 'İstanbul’dan', 'start': ws(wi('Halifenin', i_bld)), 'end': ws(wi('Tapınağın', i_bld)) - 0.1},
    {'top': '1069', 'bottom': 'Büyük yangın', 'start': ws(i_f1), 'end': ws(wi('Selçuklu', i_f1)) - 0.1},
    {'top': '1082–83', 'bottom': 'Selçuklu Sultanı Melikşah', 'start': ws(wi('Selçuklu', i_f1)), 'end': sh_end('e_fire1') - 0.05},
    {'top': '1894', 'bottom': 'Yangın', 'start': ws(i_f2), 'end': ws(wi('Sultan', i_f2)) - 0.1},
    {'top': '1896–1902', 'bottom': 'Sultan II. Abdülhamid', 'start': ws(wi('Sultan', i_f2)), 'end': sh_end('e_fire2') - 0.05},
]
texts = [
    {'text': 'Emevî Camii', 'font': 'title', 'size': 120, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_tem) - 0.1, 'fin': 0.15},
    {'text': 'minareler Roma kulelerinin üstünde', 'font': 'title', 'size': 58, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_tem) - 0.1},
    {'text': "Emevî Camii'nin hangi minaresinin hikâyesini merak ediyorsunuz?", 'font': 'title', 'size': 70,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.40), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Emeviyye Camii” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v05.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
    'fonts': {'title': f'{FONT}/700Bold/Lora_700Bold.ttf', 'title_semibold': f'{FONT}/600SemiBold/Lora_600SemiBold.ttf',
              'caption': f'{FONT}/800ExtraBold/Nunito_800ExtraBold.ttf', 'caption_reg': f'{FONT}/700Bold/Nunito_700Bold.ttf'},
    'shots': shots, 'captions': captions, 'cards': cards, 'texts': texts, 'flashes': [],
    'caption_size': 70, 'caption_cy': int(H * 0.655),
    'output_video': f'{V}/out/video_noaudio.mp4',
}
os.makedirs(f'{V}/out', exist_ok=True)
json.dump(edl, open(f'{V}/edl.json', 'w'), ensure_ascii=False, indent=1)

A = f'{S}/v01/sfx'


def amb(name, t0, t1, db, fin=0.8, fout=1.0):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 't1': t1, 'db': db, 'fin': fin, 'fout': fout, 'loop': True}


def one(name, t0, db):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 'db': db, 'loop': False}


layers = [
    amb('wind_soft', 0.0, st['e_temple'] + 0.3, -21, fin=0.2), amb('birds', 0.0, st['e_church'] + 0.3, -24, fin=0.2),
    amb('birds_dawn', st['e_temple'] - 0.2, st['e_church'] + 0.3, -22), amb('wind_soft', st['e_church'] - 0.2, st['e_build'] + 0.3, -23),
    amb('murmur', st['e_conquest'] - 0.2, st['e_build'] + 0.3, -25),
    amb('chisel', st['e_build'], st['e_mosaic'] + 0.2, -20), one('knocks', st['e_build'] + 0.5, -18),
    amb('room', st['e_mosaic'] - 0.2, st['e_fire1'] + 0.3, -19), one('coins', st['e_mosaic'] + 0.3, -20),
    amb('fire', st['e_fire1'] - 0.1, st['e_fire1'] + cues['e_fire1']['melik'] + 0.5, -15, fin=0.3), amb('wind', st['e_fire1'], st['e_fire2'], -24),
    amb('birds_dawn', st['e_fire1'] + cues['e_fire1']['melik'], st['e_fire2'] + 0.3, -22),
    amb('fire', st['e_fire2'] - 0.1, st['e_fire2'] + cues['e_fire2']['hamid'] + 0.5, -16, fin=0.3),
    amb('chisel', st['e_fire2'] + cues['e_fire2']['hamid'], st['e_shrine'] + 0.3, -22),
    one('scratch', st['e_shrine'] + 0.2, -20), amb('room', st['e_shrine'] - 0.2, st['e_isa'] + 0.3, -20),
    amb('wind_soft', st['e_isa'] - 0.2, END, -24), amb('birds', st['e_isa'] - 0.2, END, -25, fout=1.5),
    amb('murmur', st['e_question'] - 0.2, END, -24, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -18))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/take1.mp3', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
