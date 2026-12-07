# 14 Selimiye Camii Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v14/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v14/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v14/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v14'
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


i_ed = wi("Edirne'deki"); i_sn = wx('Sinan', i_ed); i_sl = wi("Süleymaniye'ye"); i_dz = wi('Düz'); i_kb = wx('Kubbe')
i_ay = wi('Ayakların'); i_dr = wi('Dört'); i_av = wi('Avluya'); i_ss = wx('Sultan', i_av); i_q = wi('Sizce')
plan = [(0, 's_hook'), (i_ed, 's_name'), (i_sn, 's_build'), (i_sl, 's_kalfa'), (i_dz, 's_plain'), (i_kb, 's_dome'), (i_ay, 's_space'),
        (i_dr, 's_minarets'), (i_av, 's_stairs'), (i_ss, 's_selim'), (i_q, 's_question')]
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


i_ks = wi('kişi')
cues = {'s_hook': {'seksen': rel('s_hook', wi('seksen'))},
        's_name': {'selim': rel('s_name', wx('Selim', i_ed))},
        's_build': {'y1568': rel('s_build', wi('1568')), 'y1574': rel('s_build', wi('1574')), 'insa': rel('s_build', wi('inşa'))},
        's_kalfa': {'kalfa': rel('s_kalfa', wi('“kalfalık')), 'en': rel('s_kalfa', wx('en', i_sl)), 'selimiye': rel('s_kalfa', wx('Selimiye', i_sl))},
        's_plain': {'on': rel('s_plain', wx('on', i_dz)), 'minare': rel('s_plain', wi('minareleriyle')), 'kubbe': rel('s_plain', wi('kubbesiyle'))},
        's_dome': {'sekiz': rel('s_dome', wx('sekiz', i_kb)), 'cap': rel('s_dome', wi('çapı')), 'yuk': rel('s_dome', wi('yüksekliği'))},
        's_space': {'alti': rel('s_space', wi('altısı')), 'tek': rel('s_space', wx('tek', i_ay))},
        's_minarets': {'ilk': rel('s_minarets', wx('ilk', i_dr)), 'kose': rel('s_minarets', wi('köşelerinden')), 'her': rel('s_minarets', wx('her', i_dr)),
                       'seref': rel('s_minarets', wi('şerefeli'))},
        's_stairs': {'uc': rel('s_stairs', wx('üç', i_av)), 'merdiven': rel('s_stairs', wi('merdiven')), 'kisi': rel('s_stairs', i_ks),
                     'cik': rel('s_stairs', wi('çıkabilir'))},
        's_selim': {'vefat': rel('s_selim', wi('vefat')), 'kulliye': rel('s_selim', wi('külliyenin')), 'davud': rel('s_selim', wi('Dâvud'))}}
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
    {'top': '83 yaşında', 'bottom': 'Mimar Sinan, cami bitince', 'start': ws(wi('seksen')), 'end': sh_end('s_hook') - 0.05, 'cy': int(H * 0.80)},
    {'top': '1568–1574', 'bottom': 'Mimar Sinan inşa etti', 'start': ws(wi('1568')), 'end': sh_end('s_build') - 0.05},
    {'top': '“kalfalık eserim”', 'bottom': 'Sinan, Süleymaniye için', 'start': ws(wi('“kalfalık')), 'end': ws(wx('en', i_sl)) - 0.2},
    {'top': 'en büyük eseri', 'bottom': 'Selimiye sayılır', 'start': ws(wx('en', i_sl)), 'end': sh_end('s_kalfa') - 0.05},
    {'top': '10–15 km', 'bottom': 'öteden görünür', 'start': ws(wx('on', i_dz)), 'end': sh_end('s_plain') - 0.05},
    {'top': '8 ayak', 'bottom': 'kubbeyi taşır', 'start': ws(wx('sekiz', i_kb)), 'end': ws(wi('çapı')) - 0.2},
    {'top': '31,30 m', 'bottom': 'kubbe çapı', 'start': ws(wi('çapı')), 'end': ws(wi('yüksekliği')) - 0.2},
    {'top': '42,25 m', 'bottom': 'kubbe yüksekliği', 'start': ws(wi('yüksekliği')), 'end': sh_end('s_dome') - 0.05},
    {'top': '6 ayak serbest', 'bottom': 'ikisi mihrap köşelerinde', 'start': ws(wi('altısı')), 'end': sh_end('s_space') - 0.05},
    {'top': 'ilk defa', 'bottom': 'kubbeli harimin köşelerinde', 'start': ws(wx('ilk', i_dr)), 'end': ws(wi('70,89')) - 0.2},
    {'top': '70,89 m', 'bottom': 'üç şerefeli minareler', 'start': ws(wi('70,89')), 'end': sh_end('s_minarets') - 0.05},
    {'top': '3 merdiven', 'bottom': 'birbirinden bağımsız', 'start': ws(wx('üç', i_av)), 'end': sh_end('s_stairs') - 0.05},
    {'top': '1574', 'bottom': 'Sultan II. Selim vefat etti', 'start': ws(wi("1574'te")), 'end': ws(wi('külliyenin')) - 0.2},
    {'top': 'Dâvud Ağa', 'bottom': 'III. Murad dönemi · arasta, mektep', 'start': ws(wi('Dâvud')) - 0.3, 'end': sh_end('s_selim') - 0.05},
]
texts = [
    {'text': 'Selimiye Camii', 'font': 'title', 'size': 92, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_sn) - 0.1, 'fin': 0.15},
    {'text': 'Edirne · Mimar Sinan', 'font': 'title', 'size': 58, 'cy': int(H * 0.18), 'start': 0.3, 'end': ws(i_sn) - 0.1},
    {'text': 'Sizce Selimiye mi, Süleymaniye mi?', 'font': 'title', 'size': 66,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Selimiye Camii ve Külliyesi”, “Sinan”, “Selim II” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v14.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('wind_soft', 0.0, st['s_kalfa'] + 0.3, -26, fin=0.3), amb('birds', 0.0, st['s_kalfa'] + 0.3, -29, fin=0.3),
    amb('chisel', st['s_build'] + 0.4, st['s_build'] + 3.6, -25, fin=0.3, fout=0.6),
    amb('wind_soft', st['s_kalfa'] - 0.2, st['s_dome'] + 0.3, -26), amb('birds', st['s_kalfa'] - 0.2, st['s_dome'] + 0.3, -29),
    one('whoosh', st['s_kalfa'] + cues['s_kalfa']['en'] - 0.4, -21),
    amb('wind', st['s_plain'] - 0.2, st['s_dome'] + 0.3, -31),
    one('page', st['s_dome'] + 0.1, -22), amb('room', st['s_dome'] - 0.2, st['s_minarets'] + 0.3, -27),
    one('scratch', st['s_dome'] + cues['s_dome']['cap'], -26), one('scratch', st['s_dome'] + cues['s_dome']['yuk'], -26),
    amb('wind_soft', st['s_minarets'] - 0.2, st['s_selim'] + 0.3, -26), amb('birds', st['s_minarets'] - 0.2, st['s_stairs'] + 0.3, -29),
    amb('knocks', st['s_stairs'] + cues['s_stairs']['kisi'], st['s_stairs'] + cues['s_stairs']['kisi'] + 2.2, -30, fin=0.3, fout=0.6),
    amb('birds_dawn', st['s_selim'] - 0.2, st['s_question'] + 0.3, -29), amb('wind_soft', st['s_selim'] - 0.2, END, -27),
    amb('wind', st['s_question'] - 0.2, END, -31, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
