# 10 Süleymaniye Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v10/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v10/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v10/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v10'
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


i_50 = wi("Süleymaniye'nin"); i_57 = wi('Yedi'); i_key = wi('Sinan'); i_dm = wi('Ana'); i_mn = wi('Dört'); i_is = wi('Yüzlerce')
i_kl = wi('Külliyede'); i_sn = wi('Mimar', i_kl); i_kf = wi('Sinan', i_sn + 2); i_q = wi("Süleymaniye'de")
plan = [(0, 's_hook'), (i_50, 's_1550'), (i_57, 's_1557'), (i_key, 's_key'), (i_dm, 's_dome'), (i_mn, 's_minarets'), (i_is, 's_is'),
        (i_kl, 's_kulliye'), (i_sn, 's_sinan'), (i_kf, 's_kalfa'), (i_q, 's_question')]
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


cues = {'s_1550': {'ilk': rel('s_1550', 'İlk', i_50), 'mihrap': rel('s_1550', 'mihrap', i_50)},
        's_1557': {'cuma': rel('s_1557', 'cuma', i_57)},
        's_key': {'kanuni': rel('s_key', 'Kanûnî', i_key), 'fettah': rel('s_key', 'Yâ', i_key)},
        's_dome': {'yuk': rel('s_dome', 'yerden', i_dm)},
        's_minarets': {'halk': rel('s_minarets', 'Halk', i_mn)},
        's_is': {'oda': rel('s_is', 'odasında', i_is)},
        's_kulliye': {'evliya': rel('s_kulliye', 'Evliya', i_kl), 'medrese': rel('s_kulliye', 'medreseler', i_kl), 'sifa': rel('s_kulliye', 'şifâhane', i_kl),
                      'imaret': rel('s_kulliye', 'imaret', i_kl), 'hamam': rel('s_kulliye', 'hamam', i_kl), 'dukkan': rel('s_kulliye', 'dükkânlar', i_kl)},
        's_sinan': {'sebil': rel('s_sinan', 'sebilin', i_sn)}}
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
    {'top': '1550', 'bottom': 'temel atıldı', 'start': ws(i_50) + 0.1, 'end': sh_end('s_1550') - 0.05},
    {'top': '1557', 'bottom': 'cuma günü açıldı', 'start': ws(i_57) + 0.2, 'end': sh_end('s_1557') - 0.05},
    {'top': 'Yâ Fettâh', 'bottom': 'Sinan kapıyı açtı', 'start': ws(wi('Yâ', i_key)), 'end': sh_end('s_key') - 0.05},
    {'top': '27,40 m', 'bottom': 'ana kubbenin çapı', 'start': ws(i_dm) + 0.2, 'end': sh_end('s_dome') - 0.05},
    {'top': '10 şerefe', 'bottom': 'dört minarede', 'start': ws(i_mn) + 0.2, 'end': sh_end('s_minarets') - 0.05},
    {'top': 'İs odası', 'bottom': 'girişin üstünde', 'start': ws(wi('odasında', i_is)) - 0.3, 'end': sh_end('s_is') - 0.05},
    {'top': '3.000 kişi', 'bottom': 'Evliya Çelebi', 'start': ws(wi('Evliya', i_kl)), 'end': sh_end('s_kulliye') - 0.05},
    {'top': 'Mimar Sinan', 'bottom': 'türbesi ve sebili', 'start': ws(i_sn) + 0.1, 'end': sh_end('s_sinan') - 0.05},
    {'top': '“kalfalık eserim”', 'bottom': 'Mimar Sinan', 'start': ws(i_kf) + 0.2, 'end': sh_end('s_kalfa') - 0.05},
]
texts = [
    {'text': 'Süleymaniye', 'font': 'title', 'size': 116, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_50) - 0.1, 'fin': 0.15},
    {'text': 'kapıyı mimarı açtı', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_50) - 0.1},
    {'text': "Süleymaniye'de en çok hangi yapıyı merak ediyorsunuz?", 'font': 'title', 'size': 70,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Süleymaniye Camii ve Külliyesi” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v10.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('birds_dawn', 0.0, st['s_1550'] + 0.3, -24, fin=0.3), one('knocks', 1.0, -22), amb('room', 1.2, st['s_1550'] + 0.3, -26),
    amb('wind_soft', st['s_1550'] - 0.2, st['s_1557'] + 0.3, -24), one('thud', st['s_1550'] + cues['s_1550']['mihrap'] + 0.4, -15),
    amb('chisel', st['s_1557'] - 0.1, st['s_key'] + 0.2, -24), amb('murmur', st['s_1557'] + cues['s_1557']['cuma'], st['s_key'] + 0.3, -27),
    amb('room', st['s_key'] - 0.2, st['s_dome'] + 0.3, -25), one('knocks', st['s_key'] + cues['s_key']['fettah'] + 0.3, -21),
    amb('birds', st['s_dome'] - 0.2, st['s_is'] + 0.3, -25), amb('wind_soft', st['s_dome'] - 0.2, st['s_is'] + 0.3, -26),
    amb('room', st['s_is'] - 0.2, st['s_kulliye'] + 0.3, -23), amb('fire', st['s_is'], st['s_kulliye'] + 0.2, -31),
    amb('murmur', st['s_kulliye'] - 0.2, st['s_sinan'] + 0.3, -25), amb('birds', st['s_kulliye'] - 0.2, st['s_sinan'] + 0.3, -26),
    amb('water', st['s_sinan'] - 0.2, st['s_kalfa'] + 0.3, -26), amb('wind_soft', st['s_sinan'] - 0.2, st['s_kalfa'] + 0.3, -27),
    amb('harbor', st['s_kalfa'] - 0.2, END, -25, fout=1.5), amb('birds', st['s_question'] - 0.2, END, -27, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
