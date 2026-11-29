# 04 Kubbetü's-Sahre Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v04/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı. Kelime zamanları v04/audio/words.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v04'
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


i_ov = wi("Kudüs'teki"); i_plan = wi('Kutsal'); i_fr = wi('İçerideki'); i_cr = wi('Haçlılar'); i_fire = wi("1448")
i_til = wi('Kanûnî'); i_q = wi("Kubbetü's-Sahre'yi", i_til)
plan = [(0, 's_hook'), (i_ov, 's_overview'), (i_plan, 's_plan'), (i_fr, 's_frieze'), (i_cr, 's_crusade'), (i_fire, 's_fire'),
        (i_til, 's_tiles'), (i_q, 's_question')]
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


cues = {'s_plan': {'paye': rel('s_plan', 'dört', i_plan), 'kubbe': rel('s_plan', 'Çapı', i_plan)},
        's_frieze': {'memun': rel('s_frieze', 'Abbâsî', i_fr), 'tarih': rel('s_frieze', 'hicrî', i_fr)},
        's_crusade': {'selahaddin': rel('s_crusade', "1187", i_cr)},
        's_fire': {'kursun': rel('s_fire', 'onarımda', i_fire)},
        's_tiles': {'cini': rel('s_tiles', 'çini', i_til)}}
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
    {'top': '691', 'bottom': 'Emevî Halifesi Abdülmelik', 'start': ws(i_ov), 'end': sh_end('s_overview') - 0.05},
    {'top': 'Halife Me’mûn', 'bottom': 'Abbâsî, 813–833', 'start': ws(wi('Abbâsî', i_fr)), 'end': ws(wi('hicrî', i_fr)) - 0.1},
    {'top': 'Haçlılar', 'bottom': '1099–1187 · kiliseye çevrildi', 'start': ws(i_cr), 'end': ws(wi('1187', i_cr)) - 0.1},
    {'top': '1187', 'bottom': 'Selâhaddîn-i Eyyûbî', 'start': ws(wi('1187', i_cr)), 'end': sh_end('s_crusade') - 0.05},
    {'top': '1448', 'bottom': 'Yangın · 36 ton kurşun', 'start': ws(i_fire), 'end': sh_end('s_fire') - 0.05},
    {'top': 'Kanûnî', 'bottom': 'Dış duvarlara çini · XVI. yüzyıl', 'start': ws(i_til), 'end': sh_end('s_tiles') - 0.05},
]
texts = [
    {'text': 'Kubbetü’s-Sahre', 'font': 'title', 'size': 116, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_ov) - 0.1, 'fin': 0.15},
    {'text': 'bir halifenin adı silindi', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_ov) - 0.1},
    {'text': "Kubbetü's-Sahre'yi ilk nerede gördünüz?", 'font': 'title', 'size': 76,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.36), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Kubbetü’s-Sahre” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v04.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('room', 0.0, st['s_overview'] + 0.3, -18, fin=0.2), one('coins', 0.5, -17),
    amb('wind_soft', st['s_overview'] - 0.2, st['s_frieze'] + 0.3, -23), amb('birds', st['s_overview'] - 0.2, st['s_plan'] + 0.3, -24),
    one('scratch', st['s_plan'] + 0.2, -20), amb('room', st['s_frieze'] - 0.2, st['s_crusade'] + 0.3, -19),
    one('coins', st['s_frieze'] + cues['s_frieze']['memun'] + 0.3, -17),
    amb('wind', st['s_crusade'] - 0.2, st['s_fire'] + 0.3, -24),
    amb('birds_dawn', st['s_crusade'] + cues['s_crusade']['selahaddin'], st['s_fire'] + 0.3, -21),
    amb('fire', st['s_fire'] - 0.1, st['s_tiles'] + 0.3, -15, fin=0.3), amb('birds', st['s_fire'], st['s_fire'] + 3.0, -19, fin=0.2),
    amb('chisel', st['s_tiles'], st['s_question'] + 0.2, -22), one('knocks', st['s_tiles'] + 0.4, -19),
    amb('murmur', st['s_question'] - 0.2, END, -24, fout=1.5), amb('birds', st['s_question'] - 0.2, END, -26, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -18))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/take1.mp3', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
