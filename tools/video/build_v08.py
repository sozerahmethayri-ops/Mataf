# 08 Eyüp Sultan Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v08/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v08/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v08/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v08'
TEMPO = 1.07
FONT = f'{S}/fonts/package'
W, H = 1080, 1920

units = []   # (gösterilen, okunan kelime sayısı)
for m in re.finditer(r'\{([^|}]*)\|([^}]*)\}(\S*)|(\S+)', open(f'{V}/script.txt', encoding='utf-8').read()):
    if m.group(4) is not None:
        if not m.group(4).startswith('['):
            units.append((m.group(4), 1))
    else:
        units.append((m.group(1) + m.group(3), len(m.group(2).split())))
raw = json.load(open(f'{V}/audio/words_tight.json'))['words']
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


i_nam = wi('Adı'); i_hse = wi('Hicrette'); i_gz = wi('Bedir,'); i_yr = wi('Yaşlılığında'); i_sg = wi('Son')
i_gr = wi('Vasiyeti'); i_cn = wi('Rivayete'); i_53 = wi("1453'teki"); i_58 = wi('Oraya'); i_sw = wi('Osmanlı', i_58)
i_rb = wi('1766'); i_q = wi('Eyüp', i_rb)
plan = [(0, 'e_hook'), (i_nam, 'e_name'), (i_hse, 'e_house'), (i_gz, 'e_gazve'), (i_yr, 'e_years'), (i_sg, 'e_siege'),
        (i_gr, 'e_grave'), (i_cn, 'e_canopy'), (i_53, 'e_1453'), (i_58, 'e_1458'), (i_sw, 'e_sword'), (i_rb, 'e_rebuild'),
        (i_q, 'e_question')]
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


cues = {'e_house': {'mihman': rel('e_house', 'Mihmandâr', i_hse)},
        'e_gazve': {'uhud': rel('e_gazve', 'Uhud', i_gz), 'hendek': rel('e_gazve', 'Hendek', i_gz), 'butun': rel('e_gazve', 'bütün', i_gz),
                    'vahiy': rel('e_gazve', 'vahiy', i_gz)},
        'e_siege': {'kusatma': rel('e_siege', 'Kuşatma', i_sg + 2), 'vefat': rel('e_siege', "669'da", i_sg)},
        'e_canopy': {'kubbe': rel('e_canopy', 'dört', i_cn), 'kandil': rel('e_canopy', 'kandil', i_cn)},
        'e_1453': {'aksem': rel('e_1453', 'Akşemseddin', i_53), 'ilan': rel('e_1453', 'ilan', i_53)},
        'e_1458': {'cami': rel('e_1458', "1458'de", i_58)},
        'e_rebuild': {'y1798': rel('e_rebuild', "1798'de", i_rb), 'selim': rel('e_rebuild', 'Sultan', i_rb),
                      'y1800': rel('e_rebuild', "1800'de", i_rb), 'eski': rel('e_rebuild', 'Eski', i_rb)}}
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
    {'top': 'Ebû Eyyûb el-Ensârî', 'bottom': 'Medineli sahâbî', 'start': ws(i_nam) + 0.1, 'end': sh_end('e_name') - 0.05},
    {'top': 'Mihmandâr-ı Nebî', 'bottom': 'Peygamber’in ev sahibi', 'start': ws(wi('Mihmandâr', i_hse)), 'end': sh_end('e_house') - 0.05},
    {'top': '669', 'bottom': 'İlk İstanbul kuşatması', 'start': ws(i_sg) + 0.1, 'end': sh_end('e_siege') - 0.05},
    {'top': '1453', 'bottom': 'Fâtih’in hocası Akşemseddin', 'start': ws(i_53), 'end': sh_end('e_1453') - 0.05},
    {'top': '1458', 'bottom': 'Fâtih Sultan Mehmed', 'start': ws(wi("1458'de", i_58)), 'end': sh_end('e_1458') - 0.05},
    {'top': 'Kılıç kuşanma', 'bottom': 'tahta çıkan padişahlar', 'start': ws(wi('kılıç', i_sw)), 'end': sh_end('e_sword') - 0.05},
    {'top': '1766', 'bottom': 'Deprem', 'start': ws(i_rb), 'end': ws(wi('Sultan', i_rb)) - 0.1},
    {'top': '1800', 'bottom': 'Sultan III. Selim', 'start': ws(wi('Sultan', i_rb)), 'end': sh_end('e_rebuild') - 0.05},
]
texts = [
    {'text': 'Eyüp Sultan', 'font': 'title', 'size': 116, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_nam) - 0.1, 'fin': 0.15},
    {'text': 'Peygamber’in ev sahibi', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_nam) - 0.1},
    {'text': "Eyüp Sultan'ı en son ne zaman ziyaret ettiniz?", 'font': 'title', 'size': 72,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Ebû Eyyûb el-Ensârî”, “Eyüp Sultan Külliyesi” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v08.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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


rb = cues['e_rebuild']
layers = [
    amb('harbor', 0.0, st['e_name'] + 0.3, -23, fin=0.3), amb('wind_soft', 0.0, st['e_name'] + 0.3, -26, fin=0.3),
    amb('birds', st['e_name'] - 0.2, st['e_gazve'] + 0.3, -23), amb('wind_soft', st['e_name'] - 0.2, st['e_gazve'] + 0.3, -26),
    one('page', st['e_gazve'] - 0.1, -18), one('page', st['e_years'] - 0.1, -19),
    amb('harbor', st['e_siege'] - 0.2, st['e_grave'] + 0.3, -24), amb('wind', st['e_siege'] - 0.2, st['e_grave'] + 0.3, -26),
    amb('wind_soft', st['e_grave'] - 0.2, st['e_1453'] + 0.3, -24), amb('room', st['e_canopy'] - 0.2, st['e_1453'] + 0.3, -27),
    amb('wind', st['e_1453'] - 0.2, st['e_1458'] + 0.3, -26), one('cloth', st['e_1453'] + 0.3, -22), amb('murmur', st['e_1453'], st['e_1458'] + 0.3, -29),
    amb('chisel', st['e_1458'], st['e_sword'] + 0.2, -25), amb('birds', st['e_1458'] - 0.2, st['e_sword'] + 0.3, -26),
    one('cloth', st['e_sword'] + 0.2, -20), amb('room', st['e_sword'] - 0.1, st['e_rebuild'] + 0.3, -26),
    one('collapse', st['e_rebuild'] + 0.3, -22), amb('chisel', st['e_rebuild'] + rb['selim'], st['e_question'] + 0.2, -25),
    amb('harbor', st['e_question'] - 0.2, END, -24, fout=1.5), amb('birds', st['e_question'] - 0.2, END, -26, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
