# 07 Nur Dağı ve Hira Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v07/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v07/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v07/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v07'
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


i_nam = wi('Burası'); i_map = wi("Kâbe'nin"); i_pk = wi('Çevresindeki'); i_cav = wi('Mağara,'); i_rck = wi('Aslında')
i_ret = wi('Peygamberimizin'); i_fd = wi('Azık'); i_tw = wi('Dağdan'); i_ngt = wi('40'); i_oku = wi('İlk', i_ngt)
i_23 = wi('Böylece'); i_cis = wi('Mağaranın'); i_q = wi("Hira'ya")
plan = [(0, 'h_hook'), (i_nam, 'h_name'), (i_map, 'h_map'), (i_pk, 'h_peak'), (i_cav, 'h_cave'), (i_rck, 'h_rocks'),
        (i_ret, 'h_retreat'), (i_fd, 'h_food'), (i_tw, 'h_tawaf'), (i_ngt, 'h_night'), (i_oku, 'h_oku'), (i_23, 'h_23'),
        (i_cis, 'h_cistern'), (i_q, 'h_question')]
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


i_pd = wi('Peygamberimiz', i_ret + 1)
cues = {'h_retreat': {'peygamber': rel('h_retreat', 'Peygamberimiz', i_ret + 1), 'ramazan': rel('h_retreat', 'ramazan', i_ret)},
        'h_food': {'sut': rel('h_food', 'süt', i_fd), 'et': rel('h_food', 'et', i_fd), 'yag': rel('h_food', 'zeytinyağıyla', i_fd),
                   'ekmek': rel('h_food', 'ekmek', i_fd)},
        'h_tawaf': {'kabe': rel('h_tawaf', "Kâbe'yi", i_tw), 'tavaf': rel('h_tawaf', 'tavaf', i_tw), 'ev': rel('h_tawaf', 'evine', i_tw)},
        'h_night': {'kadir': rel('h_night', 'Kadir', i_ngt), 'sabah': rel('h_night', 'sabaha', i_ngt), 'alak': rel('h_night', 'Alak', i_ngt)},
        'h_oku': {'oku': rel('h_oku', '“Oku”', i_oku)},
        'h_cistern': {'osmanli': rel('h_cistern', 'Osmanlılar', i_cis)}}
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
    {'top': 'Hira', 'bottom': 'Nur Dağı olarak da bilinir', 'start': ws(i_nam) + 0.1, 'end': sh_end('h_name') - 0.05},
    {'top': 'Abdülmuttalib', 'bottom': 'Peygamberimizin dedesi', 'start': ws(wi('Abdülmuttalib', i_ret)), 'end': ws(i_pd) - 0.1},
    {'top': 'Ramazan', 'bottom': 'inziva ve tefekkür', 'start': ws(i_pd), 'end': sh_end('h_retreat') - 0.05},
    {'top': '610', 'bottom': 'Ramazan · Kadir Gecesi', 'start': ws(i_ngt), 'end': ws(wi('Alak', i_ngt)) - 0.1},
    {'top': 'Alak sûresi, 1–5', 'bottom': 'ilk beş âyet', 'start': ws(wi('Alak', i_ngt)), 'end': sh_end('h_night') - 0.05},
    {'top': 'Osmanlı dönemi', 'bottom': 'su sarnıcı kalıntısı', 'start': ws(wi('Osmanlılar', i_cis)), 'end': sh_end('h_cistern') - 0.05},
]
texts = [
    {'text': 'Nur Dağı', 'font': 'title', 'size': 116, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_nam) - 0.1, 'fin': 0.15},
    {'text': 'ilk âyetlerin indiği dağ', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_nam) - 0.1},
    {'text': "Hira'ya tırmandınız mı? Kaç dakikada çıktınız?", 'font': 'title', 'size': 72,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Hira” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v07.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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


fd = cues['h_food']
layers = [
    amb('wind_soft', 0.0, st['h_peak'] + 0.3, -22, fin=0.3), amb('birds_dawn', st['h_name'] - 0.2, st['h_map'] + 0.3, -24),
    one('page', st['h_map'] - 0.1, -18),
    amb('wind', st['h_peak'] - 0.2, st['h_retreat'] + 0.3, -24), amb('wind_soft', st['h_retreat'] - 0.2, st['h_food'] + 0.3, -24),
    one('cloth', st['h_food'], -21), *[one('thud', st['h_food'] + fd[k] + 0.05, -25) for k in ('sut', 'et', 'yag', 'ekmek')],
    one('page', st['h_tawaf'] - 0.1, -19), amb('murmur', st['h_tawaf'] + cues['h_tawaf']['kabe'] - 0.3, st['h_night'] + 0.2, -27),
    amb('wind_soft', st['h_night'] - 0.2, st['h_23'] + 0.3, -24),
    amb('birds_dawn', st['h_night'] + cues['h_night']['sabah'], st['h_23'] + 0.3, -26, fin=1.5),
    one('page', st['h_23'] - 0.1, -20), amb('wind', st['h_cistern'] - 0.2, st['h_question'] + 0.3, -25),
    amb('murmur', st['h_question'] - 0.2, END, -26, fout=1.5), amb('wind_soft', st['h_question'] - 0.2, END, -27, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
