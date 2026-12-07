# 13 Mescid-i Kıbleteyn Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v13/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v13/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v13/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v13'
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


i_md = wi("Medine'deki"); i_ms = wi('Mescid-i'); i_hc = wi('Hicretten'); i_rv = wi('Rivayete'); i_bk = wi('Bakara')
i_nm = wi('Namazın'); i_pg = wi('Peygamberimize'); i_om = wi('Mescidi'); i_kn = wi('Kanûnî'); i_87 = wi("1987'de")
i_q = wi('Kıblenin')
plan = [(0, 's_hook'), (i_md, 's_name'), (i_ms, 's_map'), (i_hc, 's_region'), (i_rv, 's_noon'), (i_bk, 's_ayah'), (i_nm, 's_turn'),
        (i_pg, 's_imam'), (i_om, 's_omer'), (i_kn, 's_kanuni'), (i_87, 's_today'), (i_q, 's_question')]
XF = 0.35
shots = []
for k, (w0, name) in enumerate(plan):
    start = 0.0 if k == 0 else max(0.0, ws(w0) - 0.22)
    nxt = END if k == len(plan) - 1 else max(0.0, ws(plan[k + 1][0]) - 0.22)
    shots.append({'scene': name, 'start': round(start, 3), 'dur': round(nxt - start + (XF if k < len(plan) - 1 else 0), 3),
                  'xfade': 0.0 if k == 0 else XF})
st = {s['scene']: s['start'] for s in shots}


def rel(shot, i):
    return round(ws(i) - st[shot], 3)


i_kd2 = wx('Kudüs', i_hc)
cues = {'s_hook': {'turn': rel('s_hook', wi('değiştirdi'))},
        's_name': {'kib': rel('s_name', wi('Kıbleteyn')), 'iki': rel('s_name', wx('iki', i_md))},
        's_map': {'bes': rel('s_map', wi('beş')), 'kb': rel('s_map', wi('kuzeybatısında')), 'kara': rel('s_map', wi('kara')),
                  'veb': rel('s_map', wi('Vebere'))},
        's_region': {'onalti': rel('s_region', wx('on', i_hc)), 'kudus': rel('s_region', wi("Kudüs'e", i_hc)), 'aksa': rel('s_region', wi("Aksâ'ya")),
                     'kudus2': rel('s_region', i_kd2), 'kabe': rel('s_region', wx('Kâbe', i_kd2)), 'guney': rel('s_region', wi('güneyinde'))},
        's_noon': {'beni': rel('s_noon', wi('Benî')), 'ogle': rel('s_noon', wi('öğle'))},
        's_ayah': {'indi': rel('s_ayah', wi('indi')), 'artik': rel('s_ayah', wi('“Artık')), 'cevir': rel('s_ayah', wi('çevir'))},
        's_turn': {'ilk': rel('s_turn', wx('ilk', i_nm)), 'son': rel('s_turn', wx('son', i_nm)), 'kabe': rel('s_turn', wi("Kâbe'ye", i_nm))},
        's_imam': {'iki': rel('s_imam', wi('“iki', i_pg))},
        's_omer': {'yeniledi': rel('s_omer', wi('yeniledi'))},
        's_kanuni': {'iki': rel('s_kanuni', wx('iki', i_kn)), 'revak': rel('s_kanuni', wi('revakları'))},
        's_today': {'kubbe': rel('s_today', wx('kubbe', i_87)), 'minare': rel('s_today', wx('minare', i_87))}}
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
    {'top': 'Kıbleteyn', 'bottom': 'iki kıbleli', 'start': ws(wi('Kıbleteyn')), 'end': sh_end('s_name') - 0.05},
    {'top': '16–17 ay', 'bottom': "Kudüs'e yönelerek", 'start': ws(wx('on', i_hc)), 'end': ws(i_kd2) - 0.3, 'cy': int(H * 0.80)},
    {'top': 'Bakara 2/144', 'bottom': 'Kâbe kıble oldu', 'start': ws(i_bk) + 0.05, 'end': sh_end('s_ayah') - 0.05},
    {'top': '2 + 2 rekât', 'bottom': "önce Kudüs'e, sonra Kâbe'ye", 'start': ws(wx('ilk', i_nm)), 'end': sh_end('s_turn') - 0.05},
    {'top': 'imâmü’l-kıbleteyn', 'bottom': 'iki kıblenin imamı', 'start': ws(wi('“iki', i_pg)) - 0.1, 'end': sh_end('s_imam') - 0.05},
    {'top': 'Ömer b. Abdülazîz', 'bottom': 'Medine valisiyken yeniledi', 'start': ws(i_om) + 0.1, 'end': sh_end('s_omer') - 0.05},
    {'top': '1543-44', 'bottom': 'Kanûnî dönemi · 425 m²', 'start': ws(i_kn) + 0.05, 'end': sh_end('s_kanuni') - 0.05},
    {'top': '1987', 'bottom': 'bugünkü yapı · 3920 m²', 'start': ws(i_87), 'end': ws(wx('iki', i_87)) - 0.25},
    {'top': '2 kubbe · 2 minare', 'bottom': 'minareler kıble köşelerinde', 'start': ws(wx('iki', i_87)), 'end': sh_end('s_today') - 0.05},
]
texts = [
    {'text': 'Mescid-i Kıbleteyn', 'font': 'title', 'size': 92, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_md) - 0.1, 'fin': 0.15},
    {'text': 'namazın ortasında dönen kıble', 'font': 'title', 'size': 58, 'cy': int(H * 0.18), 'start': 0.3, 'end': ws(i_md) - 0.1},
    {'text': 'Kıblenin değiştiği mescidi daha önce biliyor muydunuz?', 'font': 'title', 'size': 66,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Mescid-i Kıbleteyn”, “Kıble” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v13.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('wind_soft', 0.0, st['s_map'] + 0.3, -26, fin=0.3), amb('birds', 0.0, st['s_map'] + 0.3, -29, fin=0.3),
    one('whoosh', st['s_hook'] + cues['s_hook']['turn'] - 0.1, -17),
    one('page', st['s_map'] + 0.05, -21), amb('room', st['s_map'] - 0.2, st['s_noon'] + 0.3, -27),
    one('scratch', st['s_map'] + cues['s_map']['bes'], -25), one('page', st['s_region'] + 0.05, -21),
    one('scratch', st['s_region'] + cues['s_region']['kudus'], -25), one('scratch', st['s_region'] + cues['s_region']['kabe'], -25),
    amb('wind_soft', st['s_noon'] - 0.2, st['s_imam'] + 0.3, -26), amb('birds', st['s_noon'] - 0.2, st['s_imam'] + 0.3, -28),
    one('whoosh', st['s_turn'] + cues['s_turn']['son'] - 0.1, -18),
    amb('birds_dawn', st['s_imam'] - 0.2, st['s_kanuni'] + 0.3, -27), amb('wind_soft', st['s_imam'] - 0.2, st['s_today'] + 0.3, -27),
    amb('chisel', st['s_omer'] + 0.3, st['s_omer'] + 2.2, -26, fin=0.3, fout=0.5),
    amb('birds', st['s_kanuni'] - 0.2, st['s_today'] + 0.3, -28),
    amb('wind_soft', st['s_today'] - 0.2, END, -27), amb('birds_dawn', st['s_today'] - 0.2, st['s_question'] + 0.3, -29),
    amb('wind', st['s_question'] - 0.2, END, -31, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
