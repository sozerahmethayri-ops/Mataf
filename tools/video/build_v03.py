# 03 Mescid-i Aksâ Short: kurgu planı (EDL) ve ses katmanları.
# Seslendirme varsa (v02/audio/words.json) gerçek kelime zamanları; yoksa hece sayısından tahmini zamanlarla önizleme.
import json
import os
import re

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
V = f'{S}/v03'
TEMPO = 1.07
FONT = f'{S}/fonts/package'
W, H = 1080, 1920

# ekranda görünen metin (altyazı); seslendirme metni aynı kelime sırasıyla
SCRIPT = ("Bu mescidin kapılarındaki altın ve gümüş, onu onarmak için paraya çevrildi. Kur'an'da adı geçen Mescid-i Aksâ "
          "Kudüs'tedir; Müslümanların ilk kıblesi. Hz. Ömer Kudüs'e geldiğinde molozla örtülü alanı temizletti ve burada namaz "
          "kıldırdı. Emevî Halifesi Velîd mescidi yeniden inşa ettirdi. 747'deki depremde mescit ağır hasar gördü. Abbâsî Halifesi "
          "Mansûr, kapılarının altın ve gümüş kaplamalarından para bastırıp mescidi onardı. 1034'teki depremden sonra Fâtımî "
          "Halifesi Zâhir yeniden yaptırdı; bugünkü binanın büyük bölümü o dönemden. Haçlılar burayı saray ve depo olarak "
          "kullandı; 1187'de Selâhaddîn-i Eyyûbî onu yeniden mescide çevirdi. 1922'de onarımı bir Türk mimar yönetti: Mimar "
          "Kemâleddin Bey. Peygamberimiz, ziyaret için yola çıkılacak üç mescitten birinin burası olduğunu söyledi. Mescid-i "
          "Aksâ ile Kubbetü's-Sahre'nin farklı yapılar olduğunu biliyor muydunuz? Yorumlara yazın.")
DISP = SCRIPT.split(' ')
SPOKEN_SYL = {"747'deki": 'yedi yüz kırk yedideki', "1034'teki": 'bin otuz dörtteki', "1187'de": 'bin yüz seksen yedide',
              "1922'de": 'bin dokuz yüz yirmi ikide', 'Hz.': 'hazreti'}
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
        if d == 'çevrildi.' and words and len(words) < 14:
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


i_ov = wi("Kur'an'da"); i_omer = wi('Hz.'); i_vel = wi('Emevî'); i_q7 = wi("747"); i_man = wi('Abbâsî', i_q7)
i_zah = wi("1034"); i_sal = wi('Haçlılar'); i_kem = wi("1922"); i_three = wi('Peygamberimiz'); i_q = wi('Mescid-i', i_three)
plan = [(0, 'a_hook'), (i_ov, 'a_overview'), (i_omer, 'a_omer'), (i_vel, 'a_velid'), (i_q7, 'a_quake'), (i_man, 'a_mansur'),
        (i_zah, 'a_zahir'), (i_sal, 'a_saladin'), (i_kem, 'a_kemal'), (i_three, 'a_three'), (i_q, 'a_question')]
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
    {'top': 'İsrâ 17:1', 'bottom': 'Diyanet meali', 'start': ws(i_ov), 'end': sh_end(1) - 0.05},
    {'top': 'Hz. Ömer dönemi', 'bottom': 'Kudüs', 'start': ws(i_omer), 'end': sh_end(2) - 0.05},
    {'top': '709–714', 'bottom': 'Emevî Halifesi I. Velîd', 'start': ws(i_vel), 'end': sh_end(3) - 0.05},
    {'top': '747', 'bottom': 'Deprem', 'start': ws(i_q7), 'end': sh_end(4) - 0.05},
    {'top': 'Halife Mansûr', 'bottom': 'Abbâsî, 754–775', 'start': ws(i_man), 'end': sh_end(5) - 0.05},
    {'top': '1034', 'bottom': 'Fâtımî Halifesi Zâhir', 'start': ws(i_zah), 'end': sh_end(6) - 0.05},
    {'top': '1187', 'bottom': 'Selâhaddîn-i Eyyûbî', 'start': ws(i_sal) + 1.2, 'end': sh_end(7) - 0.05},
    {'top': '1922', 'bottom': 'Mimar Kemâleddin Bey', 'start': ws(i_kem), 'end': sh_end(8) - 0.05},
    {'top': 'Üç mescit', 'bottom': 'Buhârî, Fazlü’s-salât 1 · Müslim, Hac 511', 'start': ws(i_three), 'end': sh_end(9) - 0.05},
]
texts = [
    {'text': 'Mescid-i Aksâ', 'font': 'title', 'size': 120, 'cy': int(H * 0.11), 'start': 0.05, 'end': ws(i_ov) - 0.1, 'fin': 0.15},
    {'text': 'kapılarının altını paraya çevrildi', 'font': 'title', 'size': 62, 'cy': int(H * 0.185), 'start': 0.3, 'end': ws(i_ov) - 0.1},
    {'text': "Mescid-i Aksâ ile Kubbetü's-Sahre'nin farklı yapılar olduğunu biliyor muydunuz?", 'font': 'title', 'size': 72,
     'cy': int(H * 0.25), 'start': ws(i_q) - 0.1, 'end': END, 'fout': 0.0, 'maxw': int(W * 0.84), 'band': True},
    {'text': 'Yorumlara yazın', 'font': 'caption', 'size': 64, 'cy': int(H * 0.39), 'fill': [255, 210, 122], 'stroke': 5,
     'start': ws(N - 2) - 0.1, 'end': END, 'fout': 0.0},
    {'text': 'Kaynak: TDV İslâm Ansiklopedisi, “Mescid-i Aksâ” · Çizimler temsilîdir', 'font': 'caption_reg',
     'size': 30, 'cy': int(H * 0.06), 'start': ws(i_q), 'end': END, 'fout': 0.0, 'maxw': int(W * 0.9), 'band': True},
]
if PREVIEW:
    texts.append({'text': 'ÖNİZLEME · seslendirme bekleniyor', 'font': 'caption_reg', 'size': 30, 'cy': int(H * 0.965),
                  'start': 0.0, 'end': END, 'fin': 0.0, 'fout': 0.0, 'band': True})
for c in cards:
    c['start'] = round(c['start'], 3); c['end'] = round(c['end'], 3)

edl = {
    'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'crf': 18, 'workers': 4,
    'scene_module': os.path.join(HERE, 'scenes_v03.py'), 'fonts_dir': FONT, 'cache_dir': f'{S}/sb_cache',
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
    amb('room', 0.0, st['a_overview'] + 0.3, -18, fin=0.2), {'file': f'{A}/coins.wav', 't0': 1.0, 'db': -12, 'loop': False},
    amb('wind_soft', st['a_overview'] - 0.2, st['a_omer'] + 0.3, -22), amb('birds', st['a_overview'] - 0.2, st['a_omer'] + 0.3, -24),
    amb('birds_dawn', st['a_omer'] - 0.2, st['a_velid'] + 0.3, -21), {'file': f'{A}/knocks.wav', 't0': st['a_omer'] + 0.6, 'db': -17, 'loop': False},
    amb('chisel', st['a_velid'], st['a_quake'] + 0.2, -20),
    one('collapse', st['a_quake'] + 0.2 * (st['a_mansur'] - st['a_quake'] + XF), -4),
    one('thunder', st['a_quake'] + 0.2 * (st['a_mansur'] - st['a_quake'] + XF), -12),
    amb('room', st['a_mansur'] - 0.2, st['a_zahir'] + 0.3, -18), {'file': f'{A}/coins.wav', 't0': st['a_mansur'] + 0.2, 'db': -12, 'loop': False},
    amb('chisel', st['a_zahir'], st['a_saladin'] + 0.2, -21), amb('wind', st['a_saladin'] - 0.2, st['a_kemal'] + 0.3, -24),
    amb('birds_dawn', st['a_saladin'] + 0.45 * (st['a_kemal'] - st['a_saladin']), st['a_kemal'] + 0.3, -21),
    {'file': f'{A}/knocks.wav', 't0': st['a_kemal'] + 0.3, 'db': -18, 'loop': False},
    one('scratch', st['a_three'] + 0.6, -19), amb('wind_soft', st['a_three'] - 0.2, st['a_question'] + 0.3, -26),
    amb('murmur', st['a_question'] - 0.2, END, -24, fout=1.5), amb('birds', st['a_question'] - 0.2, END, -26, fout=1.5),
]
for c in cards:
    layers.append(one('whoosh', c['start'] - 0.15, -18))
json.dump({'duration': round(END, 3), 'narration': f'{V}/audio/take1.mp3' if not PREVIEW else None, 'tempo': TEMPO,
           'layers': layers}, open(f'{V}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('önizleme' if PREVIEW else 'seslendirmeli', 'süre', round(END, 2), 'sahne', len(shots), 'altyazı', len(captions))
for s in shots:
    print(s['scene'], s['start'], round(s['start'] + s['dur'], 2))
