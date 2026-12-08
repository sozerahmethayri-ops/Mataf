# 19 Registan (Semerkant) Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v19/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v19/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v19/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v19'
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


i_bu = wi('Burası'); i_rg = wi('registan'); i_ul1 = wi('Uluğ', i_rg); i_ti = wi("Timur'un"); i_17 = wi('1417')
i_ya = wi('yaptırdı', i_17); i_ul2 = wi('Uluğ', i_ya); i_se = wi('Şehrin'); i_en = wx('en', i_se); i_iki = wi('İki')
i_ad = wi('Adını'); i_uc3 = wi('Üçüncüsü'); i_ucu = wx('Üçü'); i_ci = wi('çinilerinde'); i_ul3 = wi('Uluğ', i_ci)
i_30 = wi('1930'); i_q = wx("Semerkant'ı")
plan = [(0, 's_hook'), (i_bu, 's_map'), (i_rg, 's_name'), (i_ul1, 's_market'), (i_ti, 's_build'), (i_ul2, 's_science'),
        (i_se, 's_hill'), (i_en, 's_arc'), (i_iki, 's_sirdar'), (i_ad, 's_tiger'), (i_uc3, 's_tilla'), (i_ucu, 's_plan'),
        (i_ci, 's_tiles'), (i_ul3, 's_ruin'), (i_30, 's_restore'), (i_q, 's_question')]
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


i_mat = wi('matematikçi'); i_med = wi('medresesinde'); i_ras = wi('rasathâne'); i_mer = wi('meridyen')
i_sd1 = wi('Şîrdâr', i_iki); i_or = wi('örnek', i_iki); i_kap = wi('kaplan', i_ad); i_gu = wi('güneş', i_ad)
i_sd2 = wi('Şîrdâr', i_ad); i_yer = wi('yerine', i_ad); i_dep = wi('depo'); i_har = wi('harap'); i_yir = wi('yirminci')
cues = {'s_hook': {'ders': rel('s_hook', wi('derslere')), 'soru': rel('s_hook', wx('soru'))},
        's_map': {'semerkant': rel('s_map', wi("Semerkant'ın"))},
        's_name': {'meydan': rel('s_name', wi('meydan', i_rg))},
        's_market': {'pazar': rel('s_market', wi('pazar'))},
        's_build': {'torunu': rel('s_build', wi('torunu')), 'uc': rel('s_build', wx('üç')), 'ilkini': rel('s_build', wi('ilkini')),
                    'y1417': rel('s_build', i_17), 'yaptirdi': rel('s_build', i_ya)},
        's_science': {'matematikci': rel('s_science', i_mat), 'astronom': rel('s_science', wi('astronomdu')),
                      'medresesinde': rel('s_science', i_med)},
        's_hill': {'tepeye': rel('s_hill', wi('tepeye')), 'rasathane': rel('s_hill', i_ras)},
        's_arc': {'yaricap': rel('s_arc', wi('yarıçapı')), 'meridyen': rel('s_arc', i_mer)},
        's_sirdar': {'sirdar': rel('s_sirdar', i_sd1), 'ornek': rel('s_sirdar', i_or)},
        's_tiger': {'kaplan': rel('s_tiger', i_kap), 'gunes': rel('s_tiger', i_gu), 'sirdar': rel('s_tiger', i_sd2),
                    'yerine': rel('s_tiger', i_yer)},
        's_tilla': {'tillakari': rel('s_tilla', wi('Tillâkârî')), 'kapatti': rel('s_tilla', wi('kapattı'))},
        's_plan': {'dort': rel('s_plan', wx('dört', i_ucu)), 'avlulu': rel('s_plan', wi('avlulu'))},
        's_tiles': {'firuze': rel('s_tiles', wi('fîrûze')), 'lacivert': rel('s_tiles', wi('lâcivert'))},
        's_ruin': {'depo': rel('s_ruin', i_dep), 'harap': rel('s_ruin', i_har)},
        's_restore': {'onarildi': rel('s_restore', wi('onarıldı'))}}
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
    {'top': 'registan', 'bottom': '“meydan” demek', 'start': ws(wi('meydan', i_rg)) - 0.3, 'end': sh_end('s_name') - 0.05},
    {'top': 'Uluğ Bey zamanında', 'bottom': 'pazar yeri', 'start': ws(wi('pazar')) - 0.3, 'end': sh_end('s_market') - 0.05},
    {'top': 'Uluğ Bey Medresesi', 'bottom': '1417–1420 · meydanın ilk medresesi', 'start': ws(i_17), 'end': sh_end('s_build') - 0.05},
    {'top': 'Uluğ Bey', 'bottom': 'matematikçi ve astronom', 'start': ws(i_mat), 'end': ws(i_med) - 0.2},
    {'top': 'medresesinde', 'bottom': 'matematik ilimlerine ayrı değer', 'start': ws(i_med), 'end': sh_end('s_science') - 0.05},
    {'top': 'rasathâne', 'bottom': 'şehrin yakınındaki tepede', 'start': ws(i_ras), 'end': sh_end('s_hill') - 0.05},
    {'top': 'meridyen yayı', 'bottom': 'yarıçapı ≈ 40 m', 'start': ws(i_mer) - 0.2, 'end': sh_end('s_arc') - 0.05},
    {'top': 'Şîrdâr Medresesi', 'bottom': '1619–1636 · örneği Uluğ Bey Medresesi', 'start': ws(i_sd1), 'end': sh_end('s_sirdar') - 0.05},
    {'top': 'Şîrdâr', 'bottom': '“aslanlı kapısı olan”', 'start': ws(i_sd2), 'end': sh_end('s_tiger') - 0.05},
    {'top': 'Tillâkârî Medresesi', 'bottom': '1646–1660 · meydanın kuzeyini kapattı', 'start': ws(wi('Tillâkârî')), 'end': sh_end('s_tilla') - 0.05},
    {'top': 'dört eyvan, avlu', 'bottom': 'üç medresede de', 'start': ws(wx('dört', i_ucu)), 'end': sh_end('s_plan') - 0.05},
    {'top': 'fîrûze ve lâcivert', 'bottom': 'çinilerin öne çıkan renkleri', 'start': ws(wi('fîrûze')), 'end': sh_end('s_tiles') - 0.05},
    {'top': 'depo', 'bottom': '18. yüzyılda', 'start': ws(i_dep), 'end': ws(i_yir) - 0.2},
    {'top': '20. yüzyıl başı', 'bottom': 'harap', 'start': ws(i_yir), 'end': sh_end('s_ruin') - 0.05},
    {'top': '1930’dan itibaren', 'bottom': 'onarım', 'start': ws(i_30), 'end': sh_end('s_restore') - 0.05},
]
texts = [
    {'text': 'Registan', 'font': 'title', 'size': 92, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_bu) - 0.1, 'fin': 0.15,
     'maxw': int(W * 0.9)},
    {'text': 'Semerkant', 'font': 'title', 'size': 58, 'cy': int(H * 0.18), 'start': 0.3, 'end': ws(i_bu) - 0.1},
    {'text': "Semerkant'ı görmek ister miydiniz?", 'font': 'title', 'size': 64,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Uluğ Bey Medresesi”, “Şîrdâr Medresesi”, “Uluğ Bey”, “Semerkant Rasathânesi”, '
             '“Semerkant” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v19.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('room', 0.0, st['s_map'] + 0.3, -27, fin=0.3), amb('birds', 0.0, st['s_map'] + 0.3, -31, fin=0.3),
    one('page', st['s_map'] + 0.05, -27),
    amb('wind_soft', st['s_name'] - 0.2, st['s_science'] + 0.3, -27), amb('birds', st['s_name'] - 0.2, st['s_build'] + 0.3, -30),
    one('cloth', st['s_market'] + 0.3, -28), one('coins', st['s_market'] + cues['s_market']['pazar'] + 0.2, -30),
    amb('chisel', st['s_build'] + 0.3, st['s_build'] + cues['s_build']['yaptirdi'] + 0.3, -30, fin=0.3, fout=0.5),
    one('thud', st['s_build'] + cues['s_build']['yaptirdi'] - 0.1, -25),
    one('page', st['s_science'] + 0.05, -27), amb('scratch', st['s_science'] + 0.3, st['s_hill'], -33, fin=0.3, fout=0.5),
    amb('wind', st['s_hill'] - 0.2, st['s_sirdar'] + 0.3, -29), amb('birds', st['s_hill'] - 0.2, st['s_arc'] + 0.3, -32),
    amb('wind_soft', st['s_sirdar'] - 0.2, st['s_ruin'] + 0.3, -27), amb('birds', st['s_sirdar'] - 0.2, st['s_ruin'] + 0.3, -31),
    amb('wind', st['s_ruin'] - 0.2, st['s_restore'] + 0.3, -29),
    amb('chisel', st['s_restore'] + 0.4, st['s_question'] - 0.2, -32, fin=0.4, fout=0.6),
    amb('wind_soft', st['s_question'] - 0.2, END, -28), amb('birds_dawn', st['s_question'] - 0.2, END, -33, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
