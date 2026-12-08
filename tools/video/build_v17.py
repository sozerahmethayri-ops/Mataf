# 17 Kayrevan Ulu Camii (Sîdî Ukbe Camii) Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v17/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v17/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v17/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v17'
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


i_tu = wi("Tunus'un"); i_bu = wi('Burası'); i_ka = wi('Kayrevan', wi('anılır')); i_se = wi('Şehri'); i_cm = wx('Cami')
i_uk = wi("Ukbe'nin"); i_83 = wi('836'); i_pa = wi('Payandalı'); i_mi = wi('Minarenin'); i_uc = wx('Üç'); i_ku = wi('Kuzey')
i_ha = wi('Harimde'); i_mh = wi('Mihrabın'); i_av = wi('Avluda'); i_kl = wi('Kayrevan', i_av); i_q = wi("Kayrevan'ı")
plan = [(0, 's_hook'), (i_tu, 's_map'), (i_bu, 's_name'), (i_ka, 's_camp'), (i_se, 's_found'), (i_cm, 's_rebuild'), (i_uk, 's_mihrab0'),
        (i_83, 's_836'), (i_pa, 's_fortress'), (i_mi, 's_minaret'), (i_uc, 's_tiers'), (i_ku, 's_influence'), (i_ha, 's_hall'),
        (i_mh, 's_mihrab'), (i_av, 's_court'), (i_kl, 's_learning'), (i_q, 's_question')]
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


i_ise = wi('işe'); i_bg = wi('bugünkü'); i_724 = wi('724'); i_or = wi('örnek'); i_17 = wx('on', i_ha); i_gs = wi('güneş', i_av)
cues = {'s_hook': {'eski': rel('s_hook', wi('eski'))},
        's_map': {'kayrevan': rel('s_map', wi('Kayrevan', i_tu))},
        's_name': {'sidi': rel('s_name', wi('Sîdî'))},
        's_found': {'kurdu': rel('s_found', wi('Ukbe', i_se)), 'ise': rel('s_found', i_ise)},
        's_mihrab0': {'yikilmadi': rel('s_mihrab0', wi('yıkılmadı')), 'duvarla': rel('s_mihrab0', wi('duvarla'))},
        's_836': {'camiyi': rel('s_836', wi('camiyi')), 'yeniden': rel('s_836', wi('yeniden', i_83)), 'bugunku': rel('s_836', i_bg)},
        's_minaret': {'ondokuz': rel('s_minaret', wx('on', i_mi))},
        's_tiers': {'otuz': rel('s_tiers', wi('otuz', i_uc))},
        's_influence': {'kuzey': rel('s_influence', i_ku), 'endulus': rel('s_influence', wi('Endülüs', i_ku))},
        's_hall': {'onyedi': rel('s_hall', i_17)},
        's_court': {'kuyu': rel('s_court', wi('kuyuları')), 'gunes': rel('s_court', i_gs)},
        's_learning': {'endulus': rel('s_learning', wi("Endülüs'ten")), 'sicilya': rel('s_learning', wi("Sicilya'dan"))}}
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
    {'top': 'dünyanın en eski minaresi', 'bottom': 'kabul edilir', 'start': ws(wx('en')), 'end': sh_end('s_hook') - 0.05, 'cy': int(H * 0.80)},
    {'top': 'Sîdî Ukbe Camii', 'bottom': 'diye de anılır', 'start': ws(wi('Sîdî')), 'end': sh_end('s_name') - 0.05},
    {'top': 'kervan', 'bottom': 'ordugâh demek', 'start': ws(wi('kervan')), 'end': sh_end('s_camp') - 0.05},
    {'top': '670', 'bottom': 'Ukbe bin Nâfi kurdu', 'start': ws(i_se), 'end': ws(i_ise) - 0.2},
    {'top': 'ilk iş', 'bottom': 'cami ve hükümet konağı', 'start': ws(i_ise), 'end': sh_end('s_found') - 0.05},
    {'top': 'birkaç kez', 'bottom': 'yıkılıp yeniden yapıldı', 'start': ws(wi('birkaç')), 'end': sh_end('s_rebuild') - 0.05},
    {'top': 'Ukbe’nin mihrabı', 'bottom': 'iki yeniden yapımda korundu', 'start': ws(i_uk), 'end': sh_end('s_mihrab0') - 0.05},
    {'top': '836', 'bottom': 'Ağlebî emîri Ziyâdetullah', 'start': ws(i_83), 'end': ws(i_bg) - 0.2},
    {'top': 'bugünkü yapı', 'bottom': 'büyük ölçüde onun eseri', 'start': ws(i_bg), 'end': sh_end('s_836') - 0.05},
    {'top': 'dıştan kale gibi', 'bottom': 'payandalı yüksek duvarlar', 'start': ws(i_pa), 'end': sh_end('s_fortress') - 0.05},
    {'top': '724', 'bottom': 'genişletmesinden kalma', 'start': ws(i_724), 'end': sh_end('s_minaret') - 0.05},
    {'top': 'üç kat · 31,5 m', 'bottom': 'kare gövde', 'start': ws(i_uc), 'end': sh_end('s_tiers') - 0.05},
    {'top': 'örnek oldu', 'bottom': 'Kuzey Afrika ve Endülüs minarelerine', 'start': ws(i_or), 'end': sh_end('s_influence') - 0.05},
    {'top': '17 nef', 'bottom': 'mihraba dik uzanır', 'start': ws(i_17), 'end': sh_end('s_hall') - 0.05},
    {'top': 'lüster çiniler', 'bottom': 'sarı tonlu, parıltılı', 'start': ws(wi('sarı')), 'end': sh_end('s_mihrab') - 0.05},
    {'top': 'güneş saati', 'bottom': '1842’de eklendi', 'start': ws(i_gs), 'end': sh_end('s_court') - 0.05},
    {'top': 'ilim şehri', 'bottom': 'Endülüs ve Sicilya’dan öğrenciler', 'start': ws(wi('ilim')) - 0.6, 'end': sh_end('s_learning') - 0.05},
]
texts = [
    {'text': 'Kayrevan Ulu Camii', 'font': 'title', 'size': 92, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_bu) - 0.1, 'fin': 0.15},
    {'text': 'Tunus · Kayrevan', 'font': 'title', 'size': 58, 'cy': int(H * 0.18), 'start': 0.3, 'end': ws(i_bu) - 0.1},
    {'text': "Kayrevan'ı daha önce duymuş muydunuz?", 'font': 'title', 'size': 64,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Sîdî Ukbe Camii”, “Kayrevan”, “Ukbe b. Nâfi‘” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v17.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('wind_soft', 0.0, st['s_camp'] + 0.3, -26, fin=0.3), amb('birds', 0.0, st['s_map'] + 0.3, -29, fin=0.3),
    one('page', st['s_map'] + 0.05, -27),
    amb('birds', st['s_name'] - 0.2, st['s_camp'] + 0.3, -29),
    amb('wind', st['s_camp'] - 0.2, st['s_rebuild'] + 0.3, -31), amb('cloth', st['s_camp'] - 0.2, st['s_found'] + 0.5, -31),
    amb('fire', st['s_camp'] + 0.2, st['s_found'] + 0.5, -34),
    amb('chisel', st['s_found'] + cues['s_found']['kurdu'] - 0.2, st['s_rebuild'] + 0.2, -31, fin=0.3, fout=0.5),
    one('collapse', st['s_rebuild'] + 0.1, -23), one('collapse', st['s_rebuild'] + 1.4, -25),
    amb('wind_soft', st['s_rebuild'] - 0.2, st['s_fortress'] + 0.3, -27),
    one('thud', st['s_mihrab0'] + cues['s_mihrab0']['yikilmadi'] - 0.1, -24),
    amb('chisel', st['s_mihrab0'] + cues['s_mihrab0']['duvarla'] - 0.1, st['s_mihrab0'] + cues['s_mihrab0']['duvarla'] + 1.3, -29, fin=0.2, fout=0.5),
    one('collapse', st['s_836'] + 0.2, -24),
    amb('chisel', st['s_836'] + cues['s_836']['yeniden'], st['s_836'] + cues['s_836']['bugunku'], -30, fin=0.4, fout=0.6),
    amb('wind', st['s_fortress'] - 0.2, st['s_tiers'] + 0.3, -30), amb('birds', st['s_fortress'] - 0.2, st['s_influence'] + 0.3, -29),
    one('page', st['s_influence'] + 0.05, -27),
    amb('room', st['s_hall'] - 0.2, st['s_court'] + 0.3, -27),
    amb('water', st['s_court'] - 0.2, st['s_learning'] + 0.3, -30, fin=0.4),
    amb('birds', st['s_court'] - 0.2, st['s_learning'] + 0.3, -29),
    one('page', st['s_learning'] + 0.05, -27), amb('harbor', st['s_learning'] + cues['s_learning']['sicilya'] - 0.3, st['s_question'] + 0.2, -34),
    amb('wind_soft', st['s_question'] - 0.2, END, -28), amb('birds_dawn', st['s_question'] - 0.2, END, -33, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
