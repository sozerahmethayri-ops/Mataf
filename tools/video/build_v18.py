# 18 Divriği Ulu Camii ve Dârüşşifâsı Short: kurgu planı (EDL), sahne içi ipuçları (timing.json) ve ses katmanları.
# Metin v18/script.txt: {gösterilen|okunan} sayılar altyazıda rakam, seslendirmede yazı.
# Ses: v18/audio/narr.wav (tighten.py ile uzun duraklamaları kısaltılmış), kelime zamanları v18/audio/words_tight.json.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v18'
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


i_bu = wi('Burası'); i_dv1 = wi('Divriği', i_bu); i_dv2 = wi('Divriği', i_dv1 + 1); i_12 = wi('1229')
i_da = wx('Dârüşşifâ', i_12); i_mi = wi('Mimar'); i_ku = wi('Külliyenin'); i_kz = wi('Kuzey'); i_ba = wi('Batıdakine')
i_dk = wx('Dârüşşifâ', i_ba); i_ic = wi('İçeride'); i_ta = wi('tavan'); i_mh = wi('Mihrap', i_ta); i_ab = wi('Abanoz')
i_ki = wi('Kitâbelere'); i_dn = wi('Dârüşşifânın'); i_q = wx('Dört', i_dn)
plan = [(0, 's_hook'), (i_bu, 's_map'), (i_dv2, 's_name'), (i_12, 's_found'), (i_da, 's_plan'), (i_mi, 's_architect'),
        (i_ku, 's_portals'), (i_kz, 's_north'), (i_ba, 's_west'), (i_dk, 's_gothic'), (i_ic, 's_naves'), (i_ta, 's_vaults'),
        (i_mh, 's_dome'), (i_ab, 's_minber'), (i_ki, 's_years'), (i_dn, 's_pool'), (i_q, 's_question')]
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


i_kb = wi('kıble', i_da); i_te = wi('tekstil'); i_yi = wi('yirmi', i_ta); i_on = wx('on', i_ki)
cues = {'s_hook': {'hastane': rel('s_hook', wi('hastane')), 'cami': rel('s_hook', wi('cami')), 'duvar': rel('s_hook', wi('duvarın'))},
        's_map': {'sivas': rel('s_map', wi("Sivas'ın")), 'divrigi': rel('s_map', i_dv1)},
        's_name': {'ulu': rel('s_name', wi('Ulu', i_dv2)), 'darussifa': rel('s_name', wi('Dârüşşifâsı'))},
        's_found': {'ahmed': rel('s_found', wi('Ahmed', i_12)), 'turan': rel('s_found', wi('Turan', i_12)),
                    'yaptirdi': rel('s_found', wi('yaptırdı', i_12))},
        's_plan': {'kible': rel('s_plan', i_kb), 'turan': rel('s_plan', wi('Turan', i_da))},
        's_architect': {'ahlatli': rel('s_architect', wi('Ahlatlı')), 'kemerde': rel('s_architect', wi('kemerde'))},
        's_portals': {'dort': rel('s_portals', wx('dört', i_ku))},
        's_north': {'kabarik': rel('s_north', wi('kabarık'))},
        's_west': {'yaninda': rel('s_west', wi('yanında', i_ba)), 'dogan': rel('s_west', wi('doğan')), 'cift': rel('s_west', wi('çift'))},
        's_gothic': {'sivri': rel('s_gothic', wi('sivri', i_dk))},
        's_naves': {'bes': rel('s_naves', wx('beş', i_ic))},
        's_vaults': {'yirmi': rel('s_vaults', i_yi), 'her': rel('s_vaults', wx('her', i_ta))},
        's_dome': {'distan': rel('s_dome', wi('dıştan')), 'kirik': rel('s_dome', wi('kırık'))},
        's_minber': {'tiflisli': rel('s_minber', wi('Tiflisli'))},
        's_years': {'kitabe': rel('s_years', i_ki), 'yapimi': rel('s_years', wi('yapımı', i_ki)),
                    'acilisi': rel('s_years', wi('açılışı', i_ki)), 'onbes': rel('s_years', i_on)},
        's_pool': {'aydinlik': rel('s_pool', wi('aydınlık', i_dn)), 'sekizgen': rel('s_pool', wi('sekizgen', i_dn))}}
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
    {'top': 'aynı duvar', 'bottom': 'bir yanda cami, bir yanda hastane', 'start': ws(wi('aynı')), 'end': sh_end('s_hook') - 0.05, 'cy': int(H * 0.80)},
    {'top': '1229 · Mengücüklüler', 'bottom': 'Ahmed Şah ve eşi Turan Melek Hatun', 'start': ws(i_12), 'end': sh_end('s_found') - 0.05},
    {'top': 'dârüşşifâ', 'bottom': 'hastane demek', 'start': ws(wi('yani', i_da)), 'end': ws(i_kb) - 0.2},
    {'top': 'kıble yönünde', 'bottom': 'camiye bitişik', 'start': ws(i_kb), 'end': sh_end('s_plan') - 0.05},
    {'top': 'mimar', 'bottom': 'Ahlatlı Hürremşah', 'start': ws(i_mi), 'end': sh_end('s_architect') - 0.05},
    {'top': '4 taçkapı', 'bottom': 'her biri ayrı işçilikte', 'start': ws(wx('dört', i_ku)), 'end': sh_end('s_portals') - 0.05},
    {'top': 'kuzey taçkapısı', 'bottom': 'barok tasarımı hatırlatır', 'start': ws(i_kz), 'end': sh_end('s_north') - 0.05},
    {'top': 'tekstil kapı', 'bottom': 'dokuma motiflerini andırır', 'start': ws(i_te), 'end': sh_end('s_west') - 0.05},
    {'top': 'dârüşşifâ kapısı', 'bottom': 'gotik çizgileri hatırlatır', 'start': ws(i_dk), 'end': sh_end('s_gothic') - 0.05},
    {'top': '5 nef', 'bottom': 'ortadaki daha geniş', 'start': ws(i_ic), 'end': sh_end('s_naves') - 0.05},
    {'top': '25 bölüm', 'bottom': 'her biri ayrı tonoz ya da kubbe', 'start': ws(i_yi), 'end': sh_end('s_vaults') - 0.05},
    {'top': '12 dilimli kubbe', 'bottom': 'dıştan kırık piramit külah', 'start': ws(i_mh), 'end': sh_end('s_dome') - 0.05},
    {'top': 'abanoz minber', 'bottom': 'on iki kollu yıldızlar', 'start': ws(i_ab), 'end': sh_end('s_minber') - 0.05},
    {'top': 'örtülü avlu', 'bottom': 'sekizgen kesitli dört sütun', 'start': ws(i_dn), 'end': sh_end('s_pool') - 0.05},
]
texts = [
    {'text': 'Divriği Ulu Camii ve Dârüşşifâsı', 'font': 'title', 'size': 80, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_bu) - 0.1,
     'fin': 0.15, 'maxw': int(W * 0.9)},
    {'text': 'Sivas · Divriği', 'font': 'title', 'size': 58, 'cy': int(H * 0.19), 'start': 0.3, 'end': ws(i_bu) - 0.1},
    {'text': 'Dört taçkapıdan hangisi sizce en güzeli?', 'font': 'title', 'size': 64,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.38), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Ulucami” (Divriği Ulucamii), “Mengücüklüler” · Çizimler temsilîdir',
     'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v18.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    one('page', st['s_map'] + 0.05, -27),
    amb('wind_soft', st['s_name'] - 0.2, st['s_architect'] + 0.3, -27), amb('birds', st['s_name'] - 0.2, st['s_found'] + 0.3, -30),
    amb('chisel', st['s_found'] + 0.2, st['s_found'] + cues['s_found']['yaptirdi'] + 0.3, -30, fin=0.3, fout=0.5),
    one('thud', st['s_found'] + cues['s_found']['yaptirdi'] - 0.1, -25),
    amb('room', st['s_architect'] - 0.2, st['s_portals'] + 0.3, -27),
    amb('wind_soft', st['s_portals'] - 0.2, st['s_naves'] + 0.3, -27), amb('birds', st['s_portals'] - 0.2, st['s_naves'] + 0.3, -30),
    amb('room', st['s_naves'] - 0.2, st['s_years'] + 0.3, -27),
    amb('wind_soft', st['s_dome'] + cues['s_dome']['distan'] - 0.4, st['s_minber'] + 0.2, -29, fin=0.4, fout=0.4),
    one('page', st['s_years'] + 0.05, -27), amb('scratch', st['s_years'] + 0.2, st['s_pool'], -34, fin=0.3, fout=0.5),
    one('stamp', st['s_years'] + cues['s_years']['onbes'] - 0.05, -27),
    amb('water', st['s_pool'] - 0.2, st['s_question'] + 0.3, -28, fin=0.4), amb('room', st['s_pool'] - 0.2, st['s_question'] + 0.3, -30),
    amb('wind_soft', st['s_question'] - 0.2, END, -28), amb('birds_dawn', st['s_question'] - 0.2, END, -33, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -19))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/narr.wav', 'tempo': TEMPO, 'layers': layers},
          open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2), cues.get(s['scene'], ''))
