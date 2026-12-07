# 12 Kurtuba Ulu Camii Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v12/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v12/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v12/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v12'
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


i_ab = wi('Abdurrahman'); i_cm = wx('Cami'); i_st = wi('Sütunların'); i_sn = wi('Sonraki'); i_a2 = wi('II.', i_sn); i_hk = wi('II.', i_a2 + 1)
i_vz = wi('Vezir'); i_so = wi('Sonunda'); i_ca = wi("1236'da"); i_yn = wi('Yine'); i_q = wi('Kurtuba', i_yn)
plan = [(0, 's_hook'), (i_ab, 's_map'), (i_cm, 's_first'), (i_st, 's_arches'), (i_sn, 's_grow1'), (i_hk, 's_dome'), (i_vz, 's_grow2'),
        (i_so, 's_size'), (i_ca, 's_church'), (i_yn, 's_name'), (i_q, 's_question')]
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


i_kd = wi('kurdurdu')
cues = {'s_hook': {'cizdi': rel('s_hook', wi('çizdi'))},
        's_map': {'firat': rel('s_map', wi('Fırat')), 'kuzey': rel('s_map', wi('Kuzey')), 'y755': rel('s_map', wi("755'te")),
                  'endulus': rel('s_map', wi('Endülüs')), 'kurtuba': rel('s_map', wi("Kurtuba'yı"))},
        's_first': {'y786': rel('s_first', wi("786'da")), 'oglu': rel('s_first', wi('oğlu')), 'revakli': rel('s_first', wi('revaklı')),
                    'doksan': rel('s_first', wi('doksan')), 'onbir': rel('s_first', wx('on', i_cm))},
        's_arches': {'iki': rel('s_arches', wx('iki', i_st)), 'altta': rel('s_arches', wi('altta')), 'ustte': rel('s_arches', wi('üstte')),
                     'kirmizi': rel('s_arches', wi('kırmızı'))},
        's_grow1': {'durmadan': rel('s_grow1', wi('durmadan')), 'abd': rel('s_grow1', i_a2), 'yirmi': rel('s_grow1', wi('yirmi')),
                    'tasidi': rel('s_grow1', wi('taşıdı'))},
        's_dome': {'kaburga': rel('s_dome', wi('kaburgalı')), 'kubbeler': rel('s_dome', wi('kubbeler')), 'mihrap': rel('s_dome', wx('mihrap', i_kd)),
                   'mozaik': rel('s_dome', wi('mozaik'))},
        's_grow2': {'doguya': rel('s_grow2', wi('doğuya')), 'sekiz': rel('s_grow2', wx('sekiz', i_vz)), 'mihrap': rel('s_grow2', wx('mihrap', i_vz))},
        's_size': {'olcu': rel('s_size', wi("180'e")), 'kemer': rel('s_size', wx('kemerler', i_so)), 'sutun': rel('s_size', wi('860'))},
        's_church': {'kilise': rel('s_church', wi('kiliseye')), 'xvi': rel('s_church', wi('XVI.')), 'katedral': rel('s_church', wi('katedral'))},
        's_name': {'mezquita': rel('s_name', wi('Mezquita')), 'mescid': rel('s_name', wi('mescid'))}}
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
    {'top': '755', 'bottom': 'Endülüs sahiline çıktı', 'start': ws(wi("755'te")), 'end': ws(wi("Kurtuba'yı")) - 0.25},
    {'top': '786', 'bottom': 'inşaat başladı', 'start': ws(wi("786'da")), 'end': ws(wi('revaklı')) - 0.3},
    {'top': '11 nef', 'bottom': 'kıble duvarına dik', 'start': ws(wx('on', i_cm)), 'end': sh_end('s_first') - 0.05},
    {'top': '848', 'bottom': 'II. Abdurrahman', 'start': ws(i_a2), 'end': sh_end('s_grow1') - 0.05},
    {'top': '961', 'bottom': 'II. Hakem', 'start': ws(i_hk) + 0.05, 'end': sh_end('s_dome') - 0.05},
    {'top': '987', 'bottom': 'el-Mansûr', 'start': ws(i_vz) + 0.05, 'end': sh_end('s_grow2') - 0.05},
    {'top': '180 × 150 m', 'bottom': 'bütün yapı', 'start': ws(wi("180'e")), 'end': ws(wi('860')) - 0.3},
    {'top': '860 sütun', 'bottom': 'iki katlı kemerler', 'start': ws(wi('860')), 'end': sh_end('s_size') - 0.05},
    {'top': '1236', 'bottom': 'kiliseye çevrildi', 'start': ws(i_ca), 'end': ws(wi('XVI.')) - 0.3},
    {'top': 'XVI. yüzyıl', 'bottom': 'ortasına katedral', 'start': ws(wi('XVI.')), 'end': sh_end('s_church') - 0.05},
    {'top': 'Mezquita', 'bottom': '“mescid” demek', 'start': ws(wi('Mezquita')), 'end': sh_end('s_name') - 0.05},
]
texts = [
    {'text': 'Kurtuba Ulu Camii', 'font': 'title', 'size': 100, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_ab) - 0.1, 'fin': 0.15},
    {'text': 'planını bir emîr kendi çizdi', 'font': 'title', 'size': 60, 'cy': int(H * 0.18), 'start': 0.3, 'end': ws(i_ab) - 0.1},
    {'text': "Kurtuba Camii'ni görmek ister miydiniz?", 'font': 'title', 'size': 70,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Kurtuba Ulucamii”, “Kurtuba”, “Abdurrahman I” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v12.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('room', 0.0, st['s_map'] + 0.3, -25, fin=0.3), one('scratch', 0.25, -22), one('scratch', 2.6, -24),
    one('page', st['s_map'] + 0.05, -21), amb('wind_soft', st['s_map'] - 0.2, st['s_first'] + 0.3, -27),
    amb('harbor', st['s_map'] + cues['s_map']['kuzey'] - 0.3, st['s_map'] + cues['s_map']['kurtuba'], -26),
    amb('chisel', st['s_first'] - 0.1, st['s_first'] + cues['s_first']['oglu'] + 0.3, -25), amb('birds', st['s_first'] - 0.2, st['s_arches'] + 0.3, -26),
    amb('wind_soft', st['s_first'] - 0.2, st['s_arches'] + 0.3, -28),
    amb('room', st['s_arches'] - 0.2, st['s_grow1'] + 0.3, -24), amb('birds_dawn', st['s_arches'] - 0.2, st['s_grow1'] + 0.3, -33),
    one('page', st['s_grow1'] + 0.1, -20), amb('room', st['s_grow1'] - 0.2, st['s_size'] + 0.3, -27),
    one('stamp', st['s_grow1'] + cues['s_grow1']['yirmi'], -24), one('page', st['s_grow2'] + 0.1, -21),
    amb('wind_soft', st['s_size'] - 0.2, st['s_question'] + 0.3, -26), amb('birds', st['s_size'] - 0.2, st['s_church'] + 0.3, -27),
    amb('water', st['s_size'] - 0.2, st['s_church'] + 0.3, -30),
    amb('birds_dawn', st['s_name'] - 0.2, st['s_question'] + 0.3, -28), amb('water', st['s_name'] - 0.2, END, -27, fout=1.5),
    amb('wind', st['s_question'] - 0.2, END, -31, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
