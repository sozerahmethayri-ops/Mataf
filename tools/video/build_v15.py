# 15 Ezher Camii Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v15/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v15/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v15/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v15'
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


i_kh = wi("Kahire'deki"); i_cm = wx('Cami'); i_uc = wi('Üç'); i_mm = wi('Memlükler'); i_ey = wi('Eyyûbîler')
i_15 = wi('1509'); i_ic = wi('İçinde'); i_17 = wi('1753'); i_yk = wx('yeni', i_17); i_og = wi('Öğrenciler'); i_ev = wi('Evliya')
i_q = wi("Ezher'de")
plan = [(0, 's_hook'), (i_kh, 's_found'), (i_cm, 's_open'), (i_uc, 's_first'), (i_mm, 's_ders'), (i_ey, 's_minber'), (i_15, 's_gavri'),
        (i_ic, 's_stairs'), (i_17, 's_kethuda'), (i_yk, 's_cols'), (i_og, 's_revak'), (i_ev, 's_kavim'), (i_q, 's_question')]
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


i_hf = wi('hafta')
cues = {'s_hook': {'bin': rel('s_hook', wx('bin')), 'okul': rel('s_hook', wi('okulu'))},
        's_found': {'ezher': rel('s_found', wi("Ezher'i")), 'sehri': rel('s_found', wi('şehri')), 'cevher': rel('s_found', wi('Cevher')),
                    'fatimi': rel('s_found', wi('Fâtımî'))},
        's_open': {'cuma': rel('s_open', wx('cuma', i_cm)), 'parlak': rel('s_open', wi('parlak'))},
        's_first': {'ders': rel('s_first', wi('dersler'))},
        's_ders': {'hoca': rel('s_ders', wi('hocası')), 'halka': rel('s_ders', wx('halka'))},
        's_minber': {'y1266': rel('s_minber', wi('1266')), 'cuma': rel('s_minber', wx('cuma', i_hf))},
        's_gavri': {'y1509': rel('s_gavri', i_15), 'seref': rel('s_gavri', wi('şerefeli')), 'kulah': rel('s_gavri', wi('külahlı')),
                    'bas': rel('s_gavri', wi('başlı'))},
        's_stairs': {'merdiven': rel('s_stairs', wi('merdiven')), 'inip': rel('s_stairs', wi('inip'))},
        's_kethuda': {'y1753': rel('s_kethuda', i_17), 'mihrab': rel('s_kethuda', wi('mihrabın')), 'cikardi': rel('s_kethuda', wi('çıkardı'))},
        's_cols': {'elli': rel('s_cols', wx('elli', i_yk))},
        's_revak': {'revak': rel('s_revak', wx('revak')), 'memleket': rel('s_revak', wi('memleketlerine')), 'turk': rel('s_revak', wi('Türklerin'))},
        's_kavim': {'elli': rel('s_kavim', wx('elli', i_ev))}}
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


i_sf = wi('şerefeli')
cards = [
    {'top': 'bin yıldır', 'bottom': 'yaşayan en eski dinî okul', 'start': ws(wx('bin')), 'end': sh_end('s_hook') - 0.05, 'cy': int(H * 0.80)},
    {'top': '970–972', 'bottom': 'Cevher es-Sıkıllî yaptırdı', 'start': ws(wi('Cevher')), 'end': sh_end('s_found') - 0.05},
    {'top': '972', 'bottom': 'ilk cuma namazıyla açıldı', 'start': ws(wi('972')), 'end': ws(wx('adı')) - 0.2},
    {'top': '“çok parlak”', 'bottom': 'Ezher adının anlamı', 'start': ws(wx('adı')), 'end': sh_end('s_open') - 0.05},
    {'top': '975', 'bottom': 'ilk dersler', 'start': ws(i_uc), 'end': sh_end('s_first') - 0.05},
    {'top': 'direğin dibinde ders', 'bottom': 'hoca kürsüde, öğrenci halkada', 'start': ws(wi('hocası')), 'end': sh_end('s_ders') - 0.05},
    {'top': 'Eyyûbîler', 'bottom': "Ezher'de cuma kılınmadı", 'start': ws(i_ey), 'end': ws(wi('1266')) - 0.2},
    {'top': '1266', 'bottom': 'yeni minber', 'start': ws(wi('1266')), 'end': ws(i_hf) - 0.4},
    {'top': 'bir hafta sonra', 'bottom': 'cuma yeniden başladı', 'start': ws(i_hf) - 0.25, 'end': sh_end('s_minber') - 0.05},
    {'top': '1509', 'bottom': 'Gavri minaresi', 'start': ws(i_15), 'end': ws(i_sf - 1) - 0.2},
    {'top': '2 şerefe · 2 külah', 'bottom': 'iki başlı minare', 'start': ws(i_sf - 1), 'end': sh_end('s_gavri') - 0.05},
    {'top': 'çifte merdiven', 'bottom': 'inip çıkanlar birbirini görmez', 'start': ws(wi('saç')), 'end': sh_end('s_stairs') - 0.05},
    {'top': '1753', 'bottom': 'Abdurrahman Kethüdâ', 'start': ws(i_17), 'end': ws(wi('neredeyse')) - 0.2},
    {'top': '≈ 2 katı', 'bottom': 'mihrabın arkasına doğru', 'start': ws(wi('neredeyse')), 'end': sh_end('s_kethuda') - 0.05},
    {'top': '50 mermer sütun', 'bottom': 'yeni kısımda', 'start': ws(wx('elli', i_yk)), 'end': sh_end('s_cols') - 0.05},
    {'top': 'revak', 'bottom': 'memlekete göre öğrenci yurdu', 'start': ws(wx('revak')), 'end': ws(wi('Türklerin')) - 0.2},
    {'top': 'Revâku’l-Etrâk', 'bottom': 'Türklerin revakı', 'start': ws(wi('Türklerin')), 'end': sh_end('s_revak') - 0.05},
    {'top': 'elli kavim', 'bottom': 'Evliya Çelebi, 1672', 'start': ws(wx('elli', i_ev)), 'end': sh_end('s_kavim') - 0.05},
]
texts = [
    {'text': 'Ezher Camii', 'font': 'title', 'size': 92, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(wi('Cevher')) - 0.1, 'fin': 0.15},
    {'text': 'Kahire · 972', 'font': 'title', 'size': 58, 'cy': int(H * 0.18), 'start': 0.3, 'end': ws(wi('Cevher')) - 0.1},
    {'text': "Ezher'de okumak ister miydiniz?", 'font': 'title', 'size': 66,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Ezher”, “Cevher es-Sıkıllî”, “Kahire” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v15.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('wind_soft', 0.0, st['s_found'] + 0.3, -26, fin=0.3), amb('birds', 0.0, st['s_found'] + 0.3, -29, fin=0.3),
    amb('wind', st['s_found'] - 0.2, st['s_open'] + 0.3, -30), one('scratch', st['s_found'] + 0.2, -27),
    amb('birds_dawn', st['s_open'] - 0.2, st['s_first'] + 0.3, -28), amb('wind_soft', st['s_open'] - 0.2, st['s_first'] + 0.3, -28),
    amb('room', st['s_first'] - 0.2, st['s_gavri'] + 0.3, -27),
    one('page', st['s_first'] + cues['s_first']['ders'] - 0.2, -24), one('page', st['s_ders'] + cues['s_ders']['halka'] - 0.3, -24),
    amb('knocks', st['s_minber'] + cues['s_minber']['y1266'], st['s_minber'] + cues['s_minber']['y1266'] + 1.8, -31, fin=0.2, fout=0.5),
    amb('wind_soft', st['s_gavri'] - 0.2, st['s_kethuda'] + 0.3, -26), amb('birds', st['s_gavri'] - 0.2, st['s_stairs'] + 0.3, -29),
    amb('chisel', st['s_gavri'] + cues['s_gavri']['y1509'], st['s_gavri'] + cues['s_gavri']['y1509'] + 1.9, -27, fin=0.2, fout=0.5),
    amb('wind', st['s_stairs'] - 0.2, st['s_kethuda'] + 0.3, -31),
    amb('wind_soft', st['s_kethuda'] - 0.2, st['s_cols'] + 0.3, -26), amb('birds', st['s_kethuda'] - 0.2, st['s_cols'] + 0.3, -30),
    amb('chisel', st['s_kethuda'] + cues['s_kethuda']['mihrab'] - 0.2, st['s_kethuda'] + cues['s_kethuda']['cikardi'] + 0.4, -28, fin=0.3, fout=0.5),
    amb('room', st['s_cols'] - 0.2, st['s_revak'] + 0.3, -27),
    amb('birds', st['s_revak'] - 0.2, st['s_kavim'] + 0.3, -29), amb('wind_soft', st['s_revak'] - 0.2, END, -27),
    amb('birds_dawn', st['s_kavim'] - 0.2, END, -31, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
