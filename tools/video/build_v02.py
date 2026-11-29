# 02 Mescid-i Nebevî Short: kurgu planı (EDL) ve ses katmanları.
# Seslendirme varsa (v02/audio/words.json) gerçek kelime zamanları; yoksa hece sayısından tahmini zamanlarla önizleme.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v02'
TEMPO = 1.07
FONT = f'{S}/fonts/package'
W, H = 1080, 1920

# ekranda görünen metin (altyazı); seslendirme metni aynı kelime sırasıyla
SCRIPT = ("Bu kubbe, ilk yapıldığında yeşil değildi. 622. Medine'de ilk mescit kerpiçten yükseldi. Direkleri hurma kütüğü, "
          "örtüsü hurma dalıydı; Peygamberimiz de ashabıyla birlikte çalıştı. Hz. Ömer genişletti, Hz. Osman taşla yeniden yaptı. "
          "Emevîler döneminde Hz. Âişe'nin odası mescide katıldı, ilk minareler yükseldi. 1279'da Memlük Sultanı Kalavun, "
          "Peygamberimizin kabri üstüne ilk kubbeyi yaptırdı: ahşaptan, üstü kurşun kaplı. 1481'de minareye yıldırım düştü; "
          "yangından sonra mescit yeniden yapıldı. Sultan II. Mahmud kubbeyi taştan yeniden kurdurdu ve kurşununu yeşile boyattı. "
          "O günden beri adı Yeşil Kubbe. Ravza'nın çevresindeki kubbeli bölüm ise Sultan Abdülmecid'in 1861'de bitirdiği Osmanlı yapısı. "
          "Bin metrekarelik ilk mescit, bugün avlusuyla dört yüz bin metrekare. Ravza'da namaz kılabildiniz mi? Yorumlara yazın.")
DISP = SCRIPT.split(' ')
SPOKEN_SYL = {'622.': 'altı yüz yirmi iki', "1279'da": 'bin iki yüz yetmiş dokuzda', "1481'de": 'bin dört yüz seksen birde',
              "1861'de": 'bin sekiz yüz altmış birde', 'Hz.': 'hazreti', 'II.': 'ikinci'}
VOW = set('aeıioöuüâîûAEIİOÖUÜÂÎÛ')


def syl(w):
    w = SPOKEN_SYL.get(w, w)
    return max(1, sum(1 for ch in w if ch in VOW))


wpath = f'{V}/audio/words.json'
if os.path.exists(wpath):
    raw = json.load(open(wpath))['words']
    toks = [w for w in raw if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
    # gösterilen kelimeleri seslendirmedeki kelimelere eşle: yazıyla okunan sayı birden çok kelime olabilir
    words, k = [], 0
    for d in DISP:
        n = 1
        if any(ch.isdigit() for ch in d) and k < len(toks) and not any(ch.isdigit() for ch in toks[k]['text']):
            n = len(SPOKEN_SYL.get(d, d).split())
        grp = toks[k:k + n]
        words.append({'text': d, 's': grp[0]['start'] / TEMPO, 'e': grp[-1]['end'] / TEMPO})
        k += n
    assert k == len(toks), (k, len(toks))
    PREVIEW = False
else:
    RATE = 6.6   # hece/sn (Short 01 anlatıcısının 1,07 hızdaki ölçülen hızı ≈ 6,9)
    t = 0.25
    words = []
    for d in DISP:
        dur = syl(d) / RATE
        words.append({'text': d, 's': t, 'e': t + dur})
        t += dur + 0.05
        if d.endswith(('.', '?')):
            t += 0.3
        elif d.endswith((',', ';', ':')):
            t += 0.14
        if d == 'değildi.':
            t += 0.3
    PREVIEW = True
N = len(words)
END = words[-1]['e'] + 1.6


def wi(prefix, start=0):
    for i in range(start, N):
        if words[i]['text'].startswith(prefix):
            return i
    raise KeyError(prefix)


def ws(i):
    return words[i]['s']


i_first = wi('622'); i_omer = wi('Hz.', i_first); i_emevi = wi('Emevîler'); i_kal = wi('1279'); i_fire = wi('1481')
i_mah = wi('Sultan', i_fire); i_otto = wi('Ravza'); i_today = wi('Bin'); i_q = wi('Ravza', i_today)
plan = [(0, 'n_hook'), (i_first, 'n_first'), (i_omer, 'n_expand'), (i_emevi, 'n_umayyad'), (i_kal, 'n_kalavun'),
        (i_fire, 'n_fire'), (i_mah, 'n_green'), (i_otto, 'n_ottoman'), (i_today, 'n_today'), (i_q, 'n_question')]
XF = 0.35
shots = []
for k, (w0, name) in enumerate(plan):
    start = 0.0 if k == 0 else max(0.0, ws(w0) - 0.22)
    nxt = END if k == len(plan) - 1 else max(0.0, ws(plan[k + 1][0]) - 0.22)
    shots.append({'scene': name, 'start': round(start, 3), 'dur': round(nxt - start + (XF if k < len(plan) - 1 else 0), 3),
                  'xfade': 0.0 if k == 0 else XF})

caps, cur = [], []
for i in range(i_q):
    cur.append(i)
    text = ' '.join(words[j]['text'] for j in cur)
    end_p = words[i]['text'][-1] in '.,;?!:' and words[i]['text'] not in ('Hz.', 'II.')
    nxt_len = len(text) + (len(words[i + 1]['text']) + 1 if i + 1 < i_q else 99)
    if end_p or len(cur) >= 3 or nxt_len > 20:
        caps.append(cur); cur = []
if cur:
    caps.append(cur)
captions = []
for gi, g in enumerate(caps):
    st = words[g[0]]['s'] - 0.05
    en = words[g[-1]]['e'] + 0.12
    if gi + 1 < len(caps):
        en = min(max(en, words[g[-1]]['e']), words[caps[gi + 1][0]]['s'] - 0.05)
    captions.append({'start': round(st, 3), 'end': round(en, 3), 'words': [words[j]['text'] for j in g],
                     'times': [[round(words[j]['s'], 3), round(words[j]['e'], 3)] for j in g]})


def sh_end(k):
    return shots[k]['start'] + shots[k]['dur'] - XF


cards = [
    {'top': '622', 'bottom': 'Medine · ilk mescit', 'start': ws(i_first), 'end': sh_end(1) - 0.05},
    {'top': '638 · 650', 'bottom': 'Hz. Ömer ve Hz. Osman', 'start': ws(i_omer), 'end': sh_end(2) - 0.05},
    {'top': '706–710', 'bottom': 'Emevî Halifesi Velîd', 'start': ws(i_emevi), 'end': sh_end(3) - 0.05},
    {'top': '1279', 'bottom': 'Memlük Sultanı Kalavun', 'start': ws(i_kal), 'end': sh_end(4) - 0.05},
    {'top': '1481', 'bottom': 'Yıldırım ve yangın', 'start': ws(i_fire), 'end': sh_end(5) - 0.05},
    {'top': 'Sultan II. Mahmud', 'bottom': 'Kubbetü’l-hadrâ: Yeşil Kubbe', 'start': ws(i_mah), 'end': sh_end(6) - 0.05},
    {'top': '1851–1861', 'bottom': 'Sultan Abdülmecid', 'start': ws(i_otto), 'end': sh_end(7) - 0.05},
    {'top': '400.000 m²', 'bottom': 'İlk mescit 1.022 m² · bugün avlusuyla', 'start': ws(i_today), 'end': sh_end(8) - 0.05},
]
texts = [
    {'text': 'Yeşil Kubbe', 'font': 'title', 'size': 128, 'cy': int(H * 0.12), 'start': 0.05, 'end': ws(i_first) - 0.1, 'fin': 0.15},
    {'text': 'ilk yapıldığında yeşil değildi', 'font': 'title', 'size': 66, 'cy': int(H * 0.195), 'start': 0.3, 'end': ws(i_first) - 0.1},
    {'text': "Ravza'da namaz kılabildiniz mi?", 'font': 'title', 'size': 80, 'cy': int(H * 0.235), 'start': ws(i_q) - 0.1,
     'end': END, 'fout': 0.0, 'maxw': int(W * 0.8), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.355), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Mescid-i Nebevî”, “Hücre-i Saâdet” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
if PREVIEW:
    texts.append({'text': 'ÖNİZLEME · seslendirme bekleniyor', 'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.965),
                  'start': 0.0, 'end': END, 'fin': 0.0, 'fout': 0.0, 'band': True})
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v02.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
    'fonts': {'title': f'{FONT}/700Bold/Lora_700Bold.ttf', 'title_semibold': f'{FONT}/600SemiBold/Lora_600SemiBold.ttf',
              'caption': f'{FONT}/800ExtraBold/Nunito_800ExtraBold.ttf', 'caption_reg': f'{FONT}/700Bold/Nunito_700Bold.ttf'},
    'shots': shots, 'captions': captions, 'cards': cards, 'texts': texts, 'flashes': [],
    'caption_size': 70, 'caption_cy': int(H * 0.655),
    'output_video': f'{V}/out/video_noaudio.mp4',
}
os.makedirs(f'{V}/out', exist_ok=True)
json.dump(edl, open(f'{V}/edl.json', 'w'), ensure_ascii=False, indent=1)

A = f'{S}/v01/sfx'
st = {s['scene']: s['start'] for s in shots}


def amb(name, t0, t1, db, fin=0.8, fout=1.0):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 't1': t1, 'db': db, 'fin': fin, 'fout': fout, 'loop': True}


def one(name, t0, db):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 'db': db, 'loop': False}


layers = [
    amb('wind_soft', 0.0, st['n_first'] + 0.3, -22, fin=0.3), amb('birds', 0.0, st['n_first'] + 0.3, -24, fin=0.3),
    amb('birds_dawn', st['n_first'] - 0.2, st['n_expand'] + 0.3, -21), amb('wind', st['n_first'] - 0.2, st['n_umayyad'] + 0.3, -26),
    {'file': f'{A}/knocks.wav', 't0': st['n_first'] + 1.2, 'db': -16, 'loop': False},
    amb('chisel', st['n_expand'], st['n_umayyad'] + 0.3, -21), amb('wind_soft', st['n_umayyad'], st['n_fire'] + 0.2, -24),
    {'file': f'{A}/knocks.wav', 't0': st['n_kalavun'] + 1.0, 'db': -18, 'loop': False},
    amb('rain', st['n_fire'] - 0.2, st['n_green'] + 0.4, -16, fin=0.3), amb('fire', st['n_fire'] + 1.6, st['n_green'] + 0.4, -15, fin=0.4),
    one('thunder', st['n_fire'] + 0.35 * (st['n_green'] - st['n_fire'] + XF), -5),
    amb('birds', st['n_green'], st['n_today'] + 0.3, -24), amb('wind_soft', st['n_green'], st['n_today'] + 0.3, -25),
    one('scratch', st['n_green'] + 0.45 * (st['n_ottoman'] - st['n_green']), -20),
    amb('murmur', st['n_today'] - 0.2, END, -21, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -18))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/take1.mp3' if not PREVIEW else None, 'tempo': TEMPO,
           'layers': layers}, open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('önizleme' if PREVIEW else 'seslendirmeli', 'süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2))
