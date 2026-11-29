# Kâbe uzun video, 1. bölüm (16:9): kurgu planı (EDL), sahne zamanları ve ipuçları (timing.json),
# YouTube altyazısı (SRT) ve ses katmanları. Seslendirme üç parça (k1/audio/part0..2.mp3), kelime zamanları words_0..2.json.
# Metin k1/script.txt: parçalar "===" ile ayrılır; {gösterilen|okunan} sayıları altyazıda rakamla, seslendirmede yazıyla tutar.
import json
import os
import re
import subprocess

S = os.environ.get('VIDEO_WORK', os.path.expanduser('~/video-work'))
HERE = os.path.dirname(os.path.abspath(__file__))
K = f'{S}/k1'
W, H = 1920, 1080
LEAD, GAP, OUTRO = 0.6, 1.0, 9.0
XF = 0.5   # sahneler arası geçiş


def dur_of(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True, check=True).stdout)


def norm(s):
    return re.sub(r"[^\wâîûçğıöşüÂÎÛÇĞİÖŞÜ]", '', s.lower())


# ---------- metin: gösterilen birimler ve okunan kelime sayıları ----------
parts = [p.strip() for p in open(f'{K}/script.txt', encoding='utf-8').read().split('===')]
units = []   # (gösterilen metin, okunan kelime sayısı, parça, paragraf başı mı)
for pi, p in enumerate(parts):
    for para in re.split(r'\n\s*\n', p):
        first = True
        for m in re.finditer(r'\{([^|}]*)\|([^}]*)\}(\S*)|(\S+)', para):
            if m.group(4) is not None:
                tok = m.group(4)
                if tok.startswith('['):
                    continue
                units.append([tok, 1, pi, first])
            else:
                units.append([m.group(1) + m.group(3), len(m.group(2).split()), pi, first])
            first = False

# ---------- kelime zamanları: üç parça arka arkaya ----------
words, offs, t = [], [], LEAD
narr_inputs = []
for i in range(3):
    ws = json.load(open(f'{K}/audio/words_{i}.json'))['words']
    toks = [w for w in ws if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
    d = dur_of(f'{K}/audio/part{i}.mp3')
    offs.append(t)
    for w in toks:
        words.append((w['text'], w['start'] + t, w['end'] + t))
    narr_inputs.append((f'{K}/audio/part{i}.mp3', t, d))
    t += d + GAP
NAR_END = t - GAP
END = NAR_END + OUTRO
assert sum(u[1] for u in units) == len(words), (sum(u[1] for u in units), len(words))
k = 0
disp = []   # (metin, başlangıç, bitiş, paragraf başı)
for txt, n, pi, first in units:
    grp = words[k:k + n]
    disp.append((txt, grp[0][1], grp[-1][2], first))
    k += n

NW = [norm(w[0]) for w in words]


def find(ph, after=0.0, before=1e9):
    p = [norm(x) for x in ph.split()]
    for j in range(len(NW)):
        if words[j][1] >= after - 1e-6 and words[j][1] < before and NW[j:j + len(p)] == p:
            return j
    raise SystemExit(f'ifade bulunamadı: {ph}')


# ---------- sahneler: ilk kelimesiyle başlar ----------
ANCHORS = [('hook', None), ('cube', "Kâbe kelimesi"), ('ayah396', "Âl-i İmrân sûresinde"),
           ('dims', "Kâbe, Mescid-i Harâm'ın ortasında"), ('shadirvan', "Duvarların dibini"), ('corners', "Kâbe'nin merkezinden"),
           ('istilam', "Tavafta Hacerülesved selamlanır"), ('foundation', "Abdullah bin Ömer'e"), ('aisha', "Peygamberimiz, Hazreti Âişe'ye"),
           ('aswad', "Hacerülesved, siyah taş"), ('cloth', "Altı yüz beş yılında Kâbe"), ('karmati', "Hacerülesved bir yangında"),
           ('omar', "Hazreti Ömer, taşı"), ('crowd_tip', "Kalabalıkta taşa"), ('door', "Kâbe'nin kapısı kuzeydoğu"),
           ('door_hist', "Rivayete göre Hazreti"), ('multazam', "Bugünkü kapı altın"), ('hijr', "Kuzeybatı duvarının önündeki"),
           ('hijr_tawaf', "Peygamberimiz, Kâbe'de namaz"), ('mizab', "Hicr'in üstünde, damın"), ('maqam', "Kapının karşısında, camlı"),
           ('ayah2125', "Kur'an'da şöyle buyrulur"), ('zamzam_loc', "Hacerülesved'in tam karşısında"),
           ('valley', "Hazreti İbrâhim, Hazreti Hâcer'i"), ('safa', "Hazreti Hâcer, Safâ ile"),
           ('zamzam_hadith', "Peygamberimiz şöyle buyurmuştur"), ('well', "Yüzyıllar sonra Cürhümlüler"), ('sebil', "Bugün kuyunun girişi"),
           ('kiswa', "Kâbe'nin dışını siyah"), ('kiswa_hist', "Osmanlılar zamanında"), ('interior', "Kâbe'nin içini resmetmiyoruz"),
           ('tawaf', "Tavaf, Hacerülesved hizasından"), ('closing', "Bir sonraki bölümde")]
starts, last = [], 0.0
for name, ph in ANCHORS:
    if ph is None:
        starts.append((name, 0.0))
        continue
    j = find(ph, last)
    starts.append((name, round(max(0.0, words[j][1] - 0.35), 3)))
    last = words[j][1]
starts.append(('outro', round(NAR_END + 0.4, 3)))
starts.append(('end', round(END, 3)))
SHOT_T = {n: (a, b - a) for (n, a), (_, b) in zip(starts, starts[1:])}

# ---------- sahne içi ipuçları (kelimenin sahne içindeki zamanı) ----------
CUES = {
    'hook': {'dort': "dört köşesi", 'iki': "yalnız ikisine", 'neden': "Neden", 'bolum': "Bu bölümde", 'kapi': "kapısını",
             'oluk': "altın oluğunu", 'hicr': "Hicr'ini", 'makam': "Makam-ı İbrâhim'i", 'zemzem': "Zemzem'i", 'ic': "ve içini"},
    'cube': {'kup': "küp şeklinde", 'iki': "iki kez", 'beyt': "Beyt, Beytullah", 'atik': "Beyt-i Atîk"},
    'dims': {'temel': "bir buçuk metre", 'uzun': "on iki metreye", 'kisa': "on virgül yedi", 'yuk': "yüksekliği",
             'kalin': "Duvarlar bir metre", 'bazalt': "Mekke'nin çevresindeki", 'tas': "bin altı yüz on dört"},
    'shadirvan': {'sazervan': "Şâzervân", 'halka': "Örtünün bakır"},
    'corners': {'cizgi': "çizgiler", 'aswad': "Doğudaki köşe", 'yamani': "Güneydeki", 'yemen': "Yemen'e baktığı",
                'shami': "Batıdakine", 'iraqi': "kuzeydekine"},
    'istilam': {'selam': "selamlanır", 'yemani': "Rükn-i Yemânî'ye de", 'oteki': "Öteki iki köşeye"},
    'foundation': {'temel': "Bu iki köşe", 'kureys': "Çünkü Kureyş", 'kisa': "Binayı kısa tuttu"},
    'aswad': {'yer': "yerden bir buçuk", 'cap': "Yumurta biçiminde", 'renk': "rengi siyaha", 'baslangic': "Kaynaklar"},
    'cloth': {'anlasma': "kabileler", 'hakem': "Hakem seçilen", 'kaldir': "Bütün kabile", 'yerlestir': "taşı yerine ise"},
    'karmati': {'yangin': "bir yangında", 'gumus': "gümüş bir çerçeveye", 'karmati': "Dokuz yüz otuz", 'bos': "Kâbe yirmi yılı",
                'selam': "Hacılar, taşın", 'geri': "Sonunda taş"},
    'crowd_tip': {'sunnet': "Çünkü taşa"},
    'door': {'iki': "Hacerülesved'e iki metre", 'yer': "yerden yaklaşık"},
    'door_hist': {'ibrahim': "Rivayete göre", 'kureys': "Kureyş tek kapı", 'zubeyr': "Abdullah bin Zübeyr", 'haccac': "Haccâc ise"},
    'multazam': {'altin': "Bugünkü kapı", 'multazam': "Mültezem", 'dua': "Peygamberimizin, sahabenin"},
    'hijr': {'hicr': "Hicr'dir", 'hatim': "Hatîm'dir", 'ic': "Hicr'in bir bölümü", 'kureys': "Kureyş'in dışarıda"},
    'hijr_tawaf': {'disi': "Bu yüzden tavaf"},
    'mizab': {'mizab': "Mîzâb", 'kureys': "İlk oluğu", 'ahmed': "Bin altı yüz on iki", 'ad': "Halk arasında", 'dua': "Sahabeden ve"},
    'maqam': {'tas': "Kenarları kırk", 'iz': "ayak izleri", 'genel': "Genel kabule göre"},
    'ayah2125': {'veda': "Peygamberimiz Vedâ", 'mustehap': "Tavaf namazını"},
    'valley': {'su': "Bir süre sonra"},
    'safa': {'yedi': "yedi kez", 'kaynadi': "Sonunda oğlunun", 'say': "Hacıların Safâ"},
    'well': {'kapat': "kuyuyu kapattı", 'abdul': "Peygamberimizin dedesi"},
    'kiswa': {'kisve': "Kisve", 'ilk': "İslâm döneminde", 'renk': "Örtünün rengi", 'beyaz': "beyaz keten", 'kirmizi': "kırmızı ipek",
              'yesil': "bir dönem yeşil", 'siyah': "Abbâsî Halifesi"},
    'kiswa_hist': {'fabrika': "Bin dokuz yüz altmış ikiden", 'parca': "Kırk sekiz", 'tel': "altın ve gümüş"},
    'interior': {'oda': "Kâbe'nin içi tek", 'mermer': "Zemini mermer", 'direk': "Ortada, Abdullah", 'merdiven': "Kuzey köşesinde",
                 'namaz': "Kapının karşısındaki direğin", 'perde': "Tavanı ve duvarların"},
    'tawaf': {'yedi': "yedi kez", 'yon': "Yukarıdan bakınca"},
    'closing': {'sonraki': "Bir sonraki", 'soru': "Siz Kâbe'nin"},
}
cues = {}
for shot, cs in CUES.items():
    a, dd = SHOT_T[shot]
    cues[shot] = {}
    for cn, ph in cs.items():
        j = find(ph, a, a + dd + 0.5)
        cues[shot][cn] = round(words[j][1] - a, 3)
json.dump({'shots': SHOT_T, 'cues': cues, 'end': END, 'narration_end': NAR_END}, open(f'{K}/timing.json', 'w'), ensure_ascii=False, indent=1)

# ---------- SRT altyazı (YouTube'a ayrı yüklenir; görüntüye basılmaz) ----------


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


cues_srt, cur = [], []
for i, (txt, a, b, first) in enumerate(disp):
    if cur and (first or len(' '.join(c[0] for c in cur) + ' ' + txt) > 84 or a - cur[-1][2] > 0.9):
        cues_srt.append(cur)
        cur = []
    cur.append((txt, a, b))
    if txt[-1] in '.?!' or (txt[-1] in ',;:' and len(' '.join(c[0] for c in cur)) > 48):
        cues_srt.append(cur)
        cur = []
if cur:
    cues_srt.append(cur)
with open(f'{K}/kabe_bolum1.srt', 'w', encoding='utf-8') as f:
    for n, c in enumerate(cues_srt, 1):
        text = ' '.join(x[0] for x in c)
        if len(text) > 42:   # iki satıra böl
            ws = text.split(' ')
            best = min(range(1, len(ws)), key=lambda q: abs(len(' '.join(ws[:q])) - len(text) / 2))
            text = ' '.join(ws[:best]) + '\n' + ' '.join(ws[best:])
        end = min(c[-1][2] + 0.25, cues_srt[n][0][1] - 0.02) if n < len(cues_srt) else c[-1][2] + 0.6
        f.write(f'{n}\n{ts(c[0][1])} --> {ts(end)}\n{text}\n\n')

# ---------- EDL ----------
shots = []
names = [n for n, _ in starts[:-1]]
for i, n in enumerate(names):
    a, dd = SHOT_T[n]
    s = {'scene': n, 'start': round(a, 3), 'dur': round(dd + (XF if i < len(names) - 1 else 0.0), 3)}
    if i > 0:
        s['xfade'] = XF
    shots.append(s)
edl = {'width': W, 'height': H, 'fps': 30, 'duration': round(END, 3), 'scene_module': os.path.join(HERE, 'scenes_k1.py'),
       'fonts_dir': f'{S}/fonts/package', 'cache_dir': f'{S}/sb_cache', 'shots': shots,
       'fonts': {'title': f'{S}/fonts/package/700Bold/Lora_700Bold.ttf', 'title_semibold': f'{S}/fonts/package/600SemiBold/Lora_600SemiBold.ttf',
                 'caption': f'{S}/fonts/package/800ExtraBold/Nunito_800ExtraBold.ttf', 'caption_reg': f'{S}/fonts/package/700Bold/Nunito_700Bold.ttf'}, 'captions': [], 'cards': [], 'texts': [],
       'output_video': f'{K}/out/video_noaudio.mp4', 'crf': 18, 'workers': 4}
os.makedirs(f'{K}/out', exist_ok=True)
json.dump(edl, open(f'{K}/edl.json', 'w'), ensure_ascii=False, indent=1)

# ---------- ses: üç parça tek dosyada (aralarda sessizlik), efektler ----------
nar = f'{K}/audio/narration.wav'
if not os.path.exists(nar):
    flt, ins = [], []
    for i, (p, t0, d) in enumerate(narr_inputs):
        ins += ['-i', p]
        flt.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={int(t0 * 1000)}[a{i}]')
    flt.append(''.join(f'[a{i}]' for i in range(3)) + f'amix=inputs=3:normalize=0:duration=longest,apad=whole_dur={NAR_END + 0.2}[o]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(flt), '-map', '[o]', '-ar', '48000',
                    '-ac', '1', '-c:a', 'pcm_s16le', nar], check=True)
A = f'{S}/v01/sfx'
st = {n: SHOT_T[n][0] for n in SHOT_T}


def amb(name, t0, t1, db, fin=1.0, fout=1.2):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 't1': t1, 'db': db, 'fin': fin, 'fout': fout, 'loop': True}


def one(name, t0, db):
    return {'file': f'{A}/{name}.wav', 't0': max(0.0, t0), 'db': db, 'loop': False}


layers = [
    amb('murmur', 0.0, st['cube'] + 0.6, -27, fin=0.4), amb('wind_soft', 0.0, END, -33, fin=0.6, fout=2.0),
    amb('murmur', st['dims'], st['corners'] + 0.4, -31), amb('murmur', st['aswad'], st['cloth'] + 0.4, -30),
    amb('murmur', st['crowd_tip'], st['hijr_tawaf'] + 0.4, -31), amb('rain', st['mizab'] + 0.3, st['maqam'] + 0.5, -24),
    amb('murmur', st['maqam'], st['ayah2125'] + 0.4, -31), amb('wind', st['valley'] - 0.2, st['zamzam_hadith'] + 0.4, -30),
    amb('wind', st['well'] - 0.2, st['sebil'] + 0.3, -27), amb('murmur', st['kiswa'], st['kiswa_hist'] + 0.4, -31),
    amb('murmur', st['tawaf'] - 0.2, END, -28, fout=3.0),
    one('cloth', st['cloth'] + cues['cloth']['kaldir'] - 0.2, -20),
    one('page', st['ayah396'] - 0.1, -22), one('page', st['aisha'] - 0.1, -22), one('page', st['omar'] - 0.1, -22),
    one('page', st['ayah2125'] - 0.1, -22), one('page', st['zamzam_hadith'] - 0.1, -22), one('page', st['interior'] - 0.1, -22),
    one('scratch', st['door_hist'] + 0.3, -26), one('scratch', st['corners'] + 0.3, -27), one('scratch', st['karmati'] + 6.0, -26),
    one('whoosh', st['cube'] - 0.15, -26), one('whoosh', st['valley'] - 0.15, -25), one('whoosh', st['outro'] - 0.15, -26),
    one('knocks', st['door'] + 0.6, -30),
]
json.dump({'duration': round(END, 3), 'narration': nar, 'tempo': 1.0, 'layers': layers},
          open(f'{K}/audio_layers.json', 'w'), ensure_ascii=False, indent=1)
print('süre', round(END, 2), 'anlatım sonu', round(NAR_END, 2), 'sahne', len(shots), 'altyazı', len(cues_srt))
for n in names:
    print(f'{n:14s} {SHOT_T[n][0]:7.2f} {SHOT_T[n][1]:6.2f}', cues.get(n, ''))
