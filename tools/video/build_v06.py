# 06 Kubâ Mescidi Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v06/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v06/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v06/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v06'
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


i_isl = wi("İslâm'da"); i_oas = wi('Burası'); i_bld = wi('Peygamberimiz', i_oas); i_fst = wi('İlk', i_bld)
i_aya = wi("Kur'an'da"); i_vis = wi('Peygamberimiz', i_aya); i_ott = wi('Mescit', i_vis); i_mod = wi("1985'te")
i_mar = wi('Mermerleri'); i_hat = wi('1.400'); i_q = wi("Kubâ'da", i_hat)
plan = [(0, 'q_hook'), (i_oas, 'q_oasis'), (i_bld, 'q_build'), (i_fst, 'q_first'), (i_aya, 'q_ayah'), (i_vis, 'q_visit'),
        (i_ott, 'q_ottoman'), (i_mod, 'q_modern'), (i_mar, 'q_marble'), (i_hat, 'q_hat'), (i_q, 'q_question')]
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


land = [1.3, rel('q_hook', 'Ebû', 0) + 0.35, rel('q_hook', 'Ömer', 0) + 0.35, rel('q_hook', 'Osman', 0) + 0.35]
cues = {'q_hook': {'land': land, 'gelenek': rel('q_hook', "İslâm'da", 0)},
        'q_oasis': {'hicret': rel('q_oasis', 'hicret', i_oas), 'medine': rel('q_oasis', "Medine'den", i_oas)},
        'q_build': {'agir': rel('q_build', 'ağır', i_bld), 'yardim': rel('q_build', 'Yardım', i_bld)},
        'q_first': {'sonra': rel('q_first', 'Sonra', i_fst), 'yedi': rel('q_first', 'yedi', i_fst), 'cati': rel('q_first', 'çatı', i_fst)},
        'q_ayah': {'rivayet': rel('q_ayah', 'çoğu', i_aya)},
        'q_visit': {'cumartesi': rel('q_visit', 'cumartesi', i_vis), 'yuruyerek': rel('q_visit', 'yürüyerek', i_vis),
                    'binekle': rel('q_visit', 'binekle', i_vis), 'umre': rel('q_visit', 'Evinde', i_vis)},
        'q_ottoman': {'kanuni': rel('q_ottoman', 'Kanûnî', i_ott), 'minare': rel('q_ottoman', 'minareyi', i_ott),
                      'mahmud': rel('q_ottoman', 'Sultan', i_ott), 'kubbe': rel('q_ottoman', 'kubbeler', i_ott)},
        'q_modern': {'bes': rel('q_modern', 'beş', i_mod), 'minare': rel('q_modern', 'dört', i_mod), 'mt': rel('q_modern', '47', i_mod)},
        'q_marble': {'tr': rel('q_marble', "Türkiye'den", i_mar)},
        'q_hat': {'hasan': rel('q_hat', 'Hattat', i_hat)}}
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
    {'top': 'İlk taş', 'bottom': 'İslâm’da temel atma geleneği', 'start': ws(i_isl), 'end': sh_end('q_hook') - 0.05},
    {'top': 'Kubâ · 622', 'bottom': 'Hicret yolunda son durak', 'start': ws(i_oas) + 0.2, 'end': sh_end('q_oasis') - 0.05},
    {'top': 'Tevbe sûresi, 108', 'bottom': 'temeli takvâ üzerine kurulan mescit', 'start': ws(i_aya) + 0.2, 'end': sh_end('q_ayah') - 0.05},
    {'top': 'Cumartesi', 'bottom': 'Buhârî, “Fazlü’s-salât”', 'start': ws(wi('cumartesi', i_vis)), 'end': ws(wi('Evinde', i_vis)) - 0.1},
    {'top': 'Bir umre sevabı', 'bottom': 'İbn Mâce · Tirmizî', 'start': ws(wi('Evinde', i_vis)), 'end': sh_end('q_visit') - 0.05},
    {'top': '1543', 'bottom': 'Kanûnî Sultan Süleyman', 'start': ws(wi('Kanûnî', i_ott)), 'end': ws(wi('Sultan', i_ott)) - 0.1},
    {'top': '1829', 'bottom': 'Sultan II. Mahmud', 'start': ws(wi('Sultan', i_ott)), 'end': sh_end('q_ottoman') - 0.05},
    {'top': '1985', 'bottom': 'Alanı beş kat genişledi', 'start': ws(i_mod), 'end': sh_end('q_modern') - 0.05},
    {'top': 'Hattat Hasan Çelebi', 'bottom': '≈ 1.400 m kuşak yazısı', 'start': ws(wi('Hattat', i_hat)), 'end': sh_end('q_hat') - 0.05},
]
texts = [
    {'text': 'Kubâ Mescidi', 'font': 'title', 'size': 116, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_isl) - 0.1, 'fin': 0.15},
    {'text': 'ilk taş', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_isl) - 0.1},
    {'text': "Kubâ'da iki rekât namaz kılabildiniz mi?", 'font': 'title', 'size': 76,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.36), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Mescid-i Kubâ” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v06.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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


g = st['q_hook'] + cues['q_hook']['gelenek']
layers = [
    amb('wind_soft', 0.0, st['q_build'] + 0.3, -24, fin=0.3), amb('birds_dawn', 0.0, st['q_oasis'] + 0.3, -25, fin=0.5),
    *[one('thud', st['q_hook'] + tt - 0.03, -15) for tt in land],
    amb('knocks', g + 0.3, g + 3.6, -25, fin=0.2, fout=0.6),
    amb('birds', st['q_oasis'] - 0.2, st['q_build'] + 0.3, -21), amb('water', st['q_oasis'] - 0.2, st['q_build'] + 0.3, -27),
    amb('chisel', st['q_build'], st['q_first'] + 0.3, -25), amb('knocks', st['q_build'] + 0.4, st['q_first'] + 0.2, -24),
    one('thud', st['q_build'] + cues['q_build']['agir'] + 0.2, -17), one('thud', st['q_build'] + cues['q_build']['yardim'] + 0.4, -18),
    amb('wind_soft', st['q_first'] - 0.2, st['q_visit'] + 0.3, -24), amb('birds', st['q_first'] - 0.2, st['q_ayah'] + 0.3, -25),
    one('knocks', st['q_first'] + cues['q_first']['yedi'] - 0.1, -22),
    amb('birds_dawn', st['q_ayah'] - 0.2, st['q_visit'] + 0.3, -22),
    one('page', st['q_visit'] - 0.1, -18), amb('wind_soft', st['q_visit'], st['q_ottoman'] + 0.3, -27),
    amb('birds', st['q_ottoman'] - 0.2, st['q_modern'] + 0.3, -25), amb('chisel', st['q_ottoman'] + 0.3, st['q_modern'] + 0.2, -26),
    amb('wind', st['q_modern'] - 0.2, st['q_marble'] + 0.3, -27), amb('murmur', st['q_modern'] + 1.0, st['q_marble'] + 0.3, -29),
    amb('harbor', st['q_marble'] - 0.2, st['q_hat'] + 0.3, -24), one('page', st['q_marble'] - 0.1, -19),
    amb('scratch', st['q_hat'] + 0.2, st['q_question'] + 0.2, -22, fin=0.3),
    amb('murmur', st['q_question'] - 0.2, END, -25, fout=1.5), amb('birds', st['q_question'] - 0.2, END, -27, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
