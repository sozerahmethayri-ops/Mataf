# 16 Bursa Ulu Camii Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v16/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v16/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v16/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v16'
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


i_bu = wi('Bursa'); i_mn = wi('Minberindeki'); i_mi = wi('Mimarı'); i_cm = wx('Cami'); i_ib = wi('İbadet'); i_on = wx('On')
i_or = wi('Ortadaki'); i_ay = wi('Ayakların'); i_ce = wi('Ceviz'); i_ta = wi('Tahmine'); i_18 = wi('1855'); i_q = wi('Bursa', i_18)
plan = [(0, 's_hook'), (i_bu, 's_build'), (i_mn, 's_date'), (i_mi, 's_mimar'), (i_cm, 's_kulliye'), (i_ib, 's_size'), (i_on, 's_piers'),
        (i_or, 's_pool'), (i_ay, 's_hat'), (i_ce, 's_minber'), (i_ta, 's_minare'), (i_18, 's_quake'), (i_q, 's_question')]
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


i_ac = wx('açık'); i_ali = wx('Ali'); i_bd2 = wx('Bedesten'); i_oi = wx('on', i_on); i_ca = wx('cami', i_or); i_ic = wi('içerisi')
i_pa = wi('parçalar'); i_so = wx('sonra', i_ta); i_62 = wi('1862'); i_en = wx('en', i_18)
cues = {'s_hook': {'kubbe': rel('s_hook', wi('kubbenin')), 'acik': rel('s_hook', i_ac)},
        's_build': {'yildirim': rel('s_build', wi('Yıldırım'))},
        's_date': {'bitti': rel('s_date', wi('bitti'))},
        's_mimar': {'bilinmiyor': rel('s_mimar', wi('bilinmiyor')), 'ali': rel('s_mimar', i_ali)},
        's_kulliye': {'medrese': rel('s_kulliye', wi('medrese')), 'hamam': rel('s_kulliye', wi('hamam')),
                      'bedesten': rel('s_kulliye', wi('bedestenle')), 'bedesten2': rel('s_kulliye', i_bd2)},
        's_size': {'metre': rel('s_size', wx('metre')), 'yirmi': rel('s_size', wx('yirmi'))},
        's_piers': {'onbir': rel('s_piers', i_on), 'oniki': rel('s_piers', i_oi)},
        's_pool': {'hava': rel('s_pool', wx('hava'))},
        's_hat': {'yuzune': rel('s_hat', wi('yüzüne')), 'muze': rel('s_hat', wi('müzesi'))},
        's_minber': {'parcalar': rel('s_minber', i_pa), 'gecer': rel('s_minber', wi('geçer'))},
        's_minare': {'guduk': rel('s_minare', wi('güdük')), 'sonra': rel('s_minare', i_so)},
        's_quake': {'deprem': rel('s_quake', wi('depreminden')), 'y1862': rel('s_quake', i_62)}}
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




def sh_end(name):
    s = next(x for x in shots if x['scene'] == name)
    return s['start'] + s['dur'] - XF


cards = [
    {'top': 'tepesi açık kubbe', 'bottom': 'altında mermer havuz', 'start': ws(i_ac), 'end': sh_end('s_hook') - 0.05, 'cy': int(H * 0.80)},
    {'top': 'Yıldırım Bayezid', 'bottom': 'yaptırdı', 'start': ws(wi('Yıldırım')), 'end': sh_end('s_build') - 0.05},
    {'top': '802 · 1399–1400', 'bottom': 'minberindeki tarihe göre', 'start': ws(i_mn), 'end': sh_end('s_date') - 0.05},
    {'top': 'mimarı', 'bottom': 'kesin bilinmiyor', 'start': ws(i_mi), 'end': ws(i_ali) - 0.2},
    {'top': 'Ali Neccâr', 'bottom': 'ya da Hacı İvaz Paşa', 'start': ws(i_ali), 'end': sh_end('s_mimar') - 0.05},
    {'top': 'külliye', 'bottom': 'medrese, hamam, bedesten', 'start': ws(i_cm), 'end': ws(i_bd2) - 0.2},
    {'top': 'bedesten', 'bottom': 'bugün de çalışıyor', 'start': ws(i_bd2), 'end': sh_end('s_kulliye') - 0.05},
    {'top': '55 × 69 m', 'bottom': 'yirmi kubbe', 'start': ws(i_ib), 'end': sh_end('s_size') - 0.05},
    {'top': '11 m', 'bottom': 'kubbe çapı', 'start': ws(i_on), 'end': ws(i_oi) - 0.2},
    {'top': '12 kare ayak', 'bottom': 'yirmi kubbeyi taşır', 'start': ws(i_oi), 'end': sh_end('s_piers') - 0.05},
    {'top': 'onikigen havuz', 'bottom': 'mermerden', 'start': ws(i_or), 'end': ws(i_ca) - 0.2},
    {'top': 'tepesi açık', 'bottom': 'hava ve ışık için', 'start': ws(i_ca), 'end': sh_end('s_pool') - 0.05},
    {'top': 'esmâ-i hüsnâ', 'bottom': 'Allah’ın güzel isimleri', 'start': ws(i_ay), 'end': ws(i_ic) - 0.2},
    {'top': 'âdeta hat müzesi', 'bottom': 'çizimdeki levhalar temsilî', 'start': ws(i_ic), 'end': sh_end('s_hat') - 0.05},
    {'top': 'kündekârî', 'bottom': 'ceviz minber', 'start': ws(i_ce), 'end': ws(i_pa) - 0.2},
    {'top': 'çivisiz, tutkalsız', 'bottom': 'parçalar birbirine geçer', 'start': ws(i_pa), 'end': sh_end('s_minber') - 0.05},
    {'top': 'tahmine göre', 'bottom': 'doğu minaresi bir süre yarım', 'start': ws(i_ta), 'end': ws(i_so) - 0.2},
    {'top': 'sonra tamamlandı', 'bottom': 'Çelebi Mehmed ya da Yavuz devri', 'start': ws(i_so), 'end': sh_end('s_minare') - 0.05},
    {'top': '1855', 'bottom': 'deprem', 'start': ws(i_18), 'end': ws(i_en) - 0.2},
    {'top': 'en kapsamlı onarım', 'bottom': '907.500 kuruş harcandı', 'start': ws(i_en), 'end': ws(i_62) - 0.2},
    {'top': '1862', 'bottom': 'yeniden ibadete açıldı', 'start': ws(i_62), 'end': sh_end('s_quake') - 0.05},
]
texts = [
    {'text': 'Bursa Ulu Camii', 'font': 'title', 'size': 92, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(wi('Yıldırım')) - 0.1, 'fin': 0.15},
    {'text': 'Bursa · 1399–1400', 'font': 'title', 'size': 58, 'cy': int(H * 0.18), 'start': 0.3, 'end': ws(wi('Yıldırım')) - 0.1},
    {'text': "Bursa Ulu Camii'nde hiç namaz kıldınız mı?", 'font': 'title', 'size': 64,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Ulucami” (Bursa Ulucamii), “Bayezid I”, “Kündekârî” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v16.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('room', 0.0, st['s_build'] + 0.3, -27, fin=0.3), amb('water', 0.0, st['s_build'] + 0.3, -26, fin=0.4),
    amb('wind_soft', st['s_build'] - 0.2, st['s_mimar'] + 0.3, -26), amb('birds', st['s_build'] - 0.2, st['s_mimar'] + 0.3, -29),
    amb('chisel', st['s_date'] + 0.3, st['s_date'] + cues['s_date']['bitti'] + 0.3, -30, fin=0.3, fout=0.6),
    one('scratch', st['s_mimar'] + 0.1, -26), one('scratch', st['s_mimar'] + 1.9, -29),
    amb('wind_soft', st['s_kulliye'] - 0.2, st['s_piers'] + 0.3, -26), amb('birds', st['s_kulliye'] - 0.2, st['s_size'] + 0.3, -29),
    amb('coins', st['s_kulliye'] + cues['s_kulliye']['bedesten2'] - 0.2, st['s_size'] + 0.2, -33, fin=0.3, fout=0.5),
    amb('room', st['s_piers'] - 0.2, st['s_minber'] + 0.3, -27),
    amb('water', st['s_pool'] - 0.2, st['s_hat'] + 0.4, -25, fin=0.4, fout=0.8),
    one('page', st['s_hat'] + cues['s_hat']['muze'] - 0.3, -25),
    amb('room', st['s_minber'] - 0.2, st['s_minare'] + 0.3, -29),
    one('knocks', st['s_minber'] + cues['s_minber']['gecer'] - 0.25, -24),
    amb('wind_soft', st['s_minare'] - 0.2, END, -27), amb('birds', st['s_minare'] - 0.2, st['s_quake'] + 0.3, -29),
    amb('chisel', st['s_minare'] + cues['s_minare']['sonra'], st['s_minare'] + cues['s_minare']['sonra'] + 1.6, -28, fin=0.2, fout=0.5),
    one('collapse', st['s_quake'] + cues['s_quake']['deprem'] - 0.15, -21),
    amb('wind', st['s_quake'] - 0.2, st['s_question'] + 0.3, -32),
    amb('birds_dawn', st['s_question'] - 0.2, END, -33, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
