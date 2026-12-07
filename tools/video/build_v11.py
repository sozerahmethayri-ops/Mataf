# 11 Sultanahmet Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v11/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v11/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v11/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v11'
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


def wx(text, start=0):
    for i in range(start, N):
        if words[i]['text'].rstrip('.,;:?!') == text:
            return i
    raise KeyError(text)


i_nm = wi('Adı'); i_sn = wi('Mimar'); i_wt = wi("Rumeli'den"); i_bd = wi('Sultan'); i_mn = wi('Altı'); i_pl = wi('22,40')
i_ti = wi('İçeride'); i_kb = wi('Onun'); i_kl = wi('Külliyede'); i_tr = wi('türbesinde'); i_q = wi("Sultanahmet'in")
plan = [(0, 's_hook'), (i_nm, 's_name'), (i_sn, 's_sinan'), (i_wt, 's_water'), (i_bd, 's_build'), (i_mn, 's_minarets'), (i_pl, 's_plan'),
        (i_ti, 's_tiles'), (i_kb, 's_kabe'), (i_kl, 's_kulliye'), (i_tr, 's_turbe'), (i_q, 's_question')]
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


cues = {'s_hook': {'sedef': rel('s_hook', 'sedef', 0), 'satip': rel('s_hook', 'satıp', 0), 'fakir': rel('s_hook', 'fakirlere', 0)},
        's_name': {'sedefkar': rel('s_name', 'Sedefkâr', i_nm)},
        's_water': {'sekiz': rel('s_water', 'sekiz', i_wt), 'y1606': rel('s_water', "1606'da", i_wt)},
        's_build': {'y1609': rel('s_build', "1609'da", i_bd), 'cami': round(ws(wx('cami', i_bd)) - st['s_build'], 3), 'y1616': rel('s_build', "1616'da", i_bd)},
        's_minarets': {'dordu': rel('s_minarets', 'dördü', i_mn), 'ikisi': rel('s_minarets', 'ikisi', i_mn), 'toplam': rel('s_minarets', 'toplam', i_mn)},
        's_plan': {'fil': rel('s_plan', 'fil', i_pl), 'yarim': rel('s_plan', 'yarım', i_pl)},
        's_tiles': {'elliden': rel('s_tiles', 'elliden', i_ti)},
        's_kabe': {'kabe': rel('s_kabe', "Kâbe'nin", i_kb)},
        's_kulliye': {'medrese': rel('s_kulliye', 'medrese', i_kl), 'hamam': rel('s_kulliye', 'hamam', i_kl), 'sifa': rel('s_kulliye', 'darüşşifa', i_kl),
                      'imaret': rel('s_kulliye', 'imaret', i_kl)},
        's_turbe': {'ahmed': rel('s_turbe', 'Ahmed', i_tr)}}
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


i_1616 = wi("1616'da", i_bd)
cards = [
    {'top': 'Sedefkâr', 'bottom': 'Mehmed Ağa', 'start': ws(wi('Mehmed', i_nm)), 'end': sh_end('s_name') - 0.05},
    {'top': 'Mimar Sinan', 'bottom': 'yetiştirdiği mimarlardan', 'start': ws(i_sn) + 0.1, 'end': sh_end('s_sinan') - 0.05},
    {'top': '1606', 'bottom': 'mimarbaşı oldu', 'start': ws(wi("1606'da", i_wt)), 'end': sh_end('s_water') - 0.05},
    {'top': '1609', 'bottom': 'inşaat başladı', 'start': ws(wi("1609'da", i_bd)), 'end': ws(i_1616) - 0.35},
    {'top': '1616', 'bottom': 'ibadete açıldı', 'start': ws(i_1616), 'end': sh_end('s_build') - 0.05},
    {'top': '6 minare', 'bottom': 'o zamana dek denenmemiş düzen', 'start': ws(i_mn) + 0.15, 'end': ws(wi('dördü', i_mn)) - 0.2},
    {'top': '22,40 m', 'bottom': 'ana kubbenin iç çapı', 'start': ws(i_pl) + 0.15, 'end': sh_end('s_plan') - 0.05},
    {'top': '21.000+', 'bottom': 'İznik ve Kütahya çinisi', 'start': ws(wi("21.000'den", i_ti)), 'end': sh_end('s_tiles') - 0.05},
    {'top': 'Kâbe’nin onarımı', 'bottom': 'mimarbaşılığı döneminde', 'start': ws(wi("Kâbe'nin", i_kb)) - 0.1, 'end': sh_end('s_kabe') - 0.05},
    {'top': 'Türbe', 'bottom': 'Sultan I. Ahmed', 'start': ws(i_tr) + 0.1, 'end': sh_end('s_turbe') - 0.05},
]
texts = [
    {'text': 'Sultanahmet', 'font': 'title', 'size': 116, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_nm) - 0.1, 'fin': 0.15},
    {'text': 'mimarı bir sedef ustasıydı', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_nm) - 0.1},
    {'text': "Sultanahmet'in içi mi, dışı mı daha etkileyici?", 'font': 'title', 'size': 70,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Sultan Ahmed Camii ve Külliyesi”, “Mehmed Ağa, Sedefkâr” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v11.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('room', 0.0, st['s_sinan'] + 0.3, -25, fin=0.3), amb('chisel', 0.2, st['s_hook'] + cues['s_hook']['satip'], -31, fin=0.4),
    one('coins', st['s_hook'] + cues['s_hook']['satip'] + 0.25, -19),
    amb('birds', st['s_sinan'] - 0.2, st['s_water'] + 0.3, -25), amb('wind_soft', st['s_sinan'] - 0.2, st['s_water'] + 0.3, -27),
    amb('water', st['s_water'] - 0.2, st['s_build'] + 0.3, -22), amb('birds_dawn', st['s_water'] - 0.2, st['s_build'] + 0.3, -28),
    amb('chisel', st['s_build'] - 0.1, st['s_build'] + cues['s_build']['cami'] + 0.4, -24), amb('wind_soft', st['s_build'] - 0.2, st['s_plan'] + 0.3, -25),
    amb('birds', st['s_build'] + cues['s_build']['cami'], st['s_plan'] + 0.3, -26),
    one('page', st['s_plan'] + 0.1, -20), amb('room', st['s_plan'] - 0.2, st['s_kabe'] + 0.3, -27),
    amb('wind_soft', st['s_kabe'] - 0.2, st['s_kulliye'] + 0.3, -24), amb('birds_dawn', st['s_kabe'] - 0.2, st['s_kulliye'] + 0.3, -29),
    amb('murmur', st['s_kulliye'] - 0.2, st['s_turbe'] + 0.3, -27), amb('birds', st['s_kulliye'] - 0.2, st['s_question'] + 0.3, -26),
    amb('wind_soft', st['s_turbe'] - 0.2, st['s_question'] + 0.3, -27),
    amb('harbor', st['s_question'] - 0.2, END, -27, fout=1.5), amb('wind_soft', st['s_question'] - 0.2, END, -28, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
