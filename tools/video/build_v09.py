# 09 Ayasofya Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v09/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v09/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v09/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v09'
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


i_537 = wi('Ayasofya'); i_ar = wi('Mimarları'); i_col = wi("Mısır'dan"); i_dm = wi('Basık'); i_558 = wi('557')
i_986 = wi("986'da"); i_53 = wi("1453'te"); i_min = wi('Dört'); i_sel = wi('Selim') - 1; i_lev = wi("Abdülmecid'in")
i_mz = wi("1934'te"); i_q = wi("Ayasofya'da")
plan = [(0, 'a_hook'), (i_537, 'a_537'), (i_ar, 'a_arch'), (i_col, 'a_columns'), (i_dm, 'a_dome'), (i_558, 'a_558'), (i_986, 'a_986'),
        (i_53, 'a_1453'), (i_min, 'a_minarets'), (i_sel, 'a_sinan'), (i_lev, 'a_levha'), (i_mz, 'a_museum'), (i_q, 'a_question')]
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


cues = {'a_hook': {'yenisi': rel('a_hook', 'yenisi', 0)},
        'a_537': {'onceki': rel('a_537', 'ondan', i_537)},
        'a_arch': {'milet': rel('a_arch', "Milet'ten", i_ar), 'isci': rel('a_arch', '10.000', i_ar)},
        'a_columns': {'efes': rel('a_columns', "Efes'ten", i_col), 'baalbek': rel('a_columns', "Baalbek'ten", i_col)},
        'a_558': {'dogu': rel('a_558', 'doğu', i_558), 'yegen': rel('a_558', "Isidoros'un", i_558)},
        'a_986': {'y1346': rel('a_986', "1346'da", i_986)},
        'a_1453': {'cuma': rel('a_1453', 'ilk', i_53)},
        'a_minarets': {'bayezid': rel('a_minarets', "Bayezid'in", i_min), 'sinan': rel('a_minarets', 'Mimar', i_min),
                       'murad': rel('a_minarets', 'ikisi', i_min)},
        'a_sinan': {'payanda': rel('a_sinan', 'payandalarla', i_sel)},
        'a_levha': {'cap': rel('a_levha', 'çapı', i_lev)},
        'a_museum': {'y2020': rel('a_museum', "2020'de", i_mz)}}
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
    {'top': '537', 'bottom': 'bugünkü yapı açıldı', 'start': ws(i_537) + 0.1, 'end': ws(wi('ondan', i_537)) - 0.1},
    {'top': '360 · 415', 'bottom': 'önceki iki kilise, yandı', 'start': ws(wi('ondan', i_537)), 'end': sh_end('a_537') - 0.05},
    {'top': 'Anthemios · Isidoros', 'bottom': 'Tralles (Aydın) · Milet', 'start': ws(i_ar) + 0.1, 'end': sh_end('a_arch') - 0.05},
    {'top': '31–33 m', 'bottom': 'basık kubbenin çapı', 'start': ws(i_dm) + 0.2, 'end': sh_end('a_dome') - 0.05},
    {'top': '557–558', 'bottom': 'deprem, doğu tarafı çöktü', 'start': ws(i_558), 'end': ws(wi("Isidoros'un", i_558)) - 0.1},
    {'top': '562', 'bottom': 'kubbe ≈ 6,25 m yükseltildi', 'start': ws(wi("Isidoros'un", i_558)), 'end': sh_end('a_558') - 0.05},
    {'top': '986 · 1346', 'bottom': 'kubbede kısmi çöküşler', 'start': ws(i_986) + 0.1, 'end': sh_end('a_986') - 0.05},
    {'top': '1453', 'bottom': 'Fâtih Sultan Mehmed', 'start': ws(i_53), 'end': sh_end('a_1453') - 0.05},
    {'top': 'II. Selim dönemi', 'bottom': 'Mimar Sinan’ın payandaları', 'start': ws(i_sel), 'end': sh_end('a_sinan') - 0.05},
    {'top': '7,5 m', 'bottom': 'Kazasker Mustafa İzzet’in levhaları', 'start': ws(i_lev) + 0.1, 'end': sh_end('a_levha') - 0.05},
    {'top': '1934', 'bottom': 'müze', 'start': ws(i_mz), 'end': ws(wi("2020'de", i_mz)) - 0.1},
    {'top': '2020', 'bottom': 'yeniden namaza açıldı', 'start': ws(wi("2020'de", i_mz)), 'end': sh_end('a_museum') - 0.05},
]
texts = [
    {'text': 'Ayasofya', 'font': 'title', 'size': 116, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_537) - 0.1, 'fin': 0.15},
    {'text': 'bir kubbenin hikâyesi', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_537) - 0.1},
    {'text': "Ayasofya'da namaz kılabildiniz mi?", 'font': 'title', 'size': 76,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.36), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Ayasofya” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v09.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('wind', 0.0, st['a_537'] + 0.3, -24, fin=0.3), one('collapse', 0.6, -19), amb('birds', st['a_hook'] + 3.0, st['a_537'] + 0.3, -26),
    amb('fire', st['a_537'] + cues['a_537']['onceki'] - 0.3, st['a_arch'] + 0.3, -21, fin=0.4),
    one('page', st['a_arch'] - 0.1, -18), amb('murmur', st['a_arch'] + cues['a_arch']['isci'] - 0.2, st['a_columns'] + 0.3, -26),
    one('page', st['a_columns'] - 0.1, -19), amb('harbor', st['a_columns'], st['a_dome'] + 0.3, -26),
    amb('wind_soft', st['a_dome'] - 0.2, st['a_558'] + 0.3, -25), one('scratch', st['a_dome'] + 0.5, -22),
    one('collapse', st['a_558'] + cues['a_558']['dogu'] - 0.2, -20), amb('chisel', st['a_558'] + cues['a_558']['yegen'], st['a_986'] + 0.3, -25),
    amb('thunder', st['a_986'] - 0.2, st['a_1453'] + 0.2, -22, fin=0.2), amb('rain', st['a_986'] - 0.2, st['a_1453'] + 0.3, -26),
    amb('birds_dawn', st['a_1453'] - 0.2, st['a_minarets'] + 0.3, -23), amb('murmur', st['a_1453'] + 1.0, st['a_minarets'] + 0.3, -27),
    amb('chisel', st['a_minarets'], st['a_levha'] + 0.2, -26), amb('birds', st['a_minarets'] - 0.2, st['a_levha'] + 0.3, -26),
    amb('room', st['a_levha'] - 0.2, st['a_museum'] + 0.3, -24),
    amb('murmur', st['a_museum'] - 0.2, END, -26, fout=1.5), amb('birds', st['a_question'] - 0.2, END, -27, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
