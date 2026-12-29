#!/usr/bin/env python3
"""MATAF duman testi: başlat, bitmesini bekle, smoke-latest sonuçlarını indir, ölçütleri denetle,
kutu, Kur'an ve Kıldım görüntülerini birleştir.

Kullanım (depo kökünden; uzun sürer, arka planda çalıştır):
  python3 -I .claude/skills/duman-testi/scripts/smoke_check.py --start main       # başlat + bekle + denetle
  python3 -I .claude/skills/duman-testi/scripts/smoke_check.py --run 46070162034  # bekle + denetle
  python3 -I .claude/skills/duman-testi/scripts/smoke_check.py                    # yalnız son sonuçları denetle
Seçenek: --out KLASÖR (varsayılan $TMPDIR/duman-testi)

Çıkış kodu: 0 temiz, 1 ölçüt tutmadı, 2 iş akışı başarısız ya da sonuç bulunamadı.
Gerekenler: gh (oturum açık), curl; birleşik resim için Pillow (yoksa atlanır).
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile

REPO = 'sozerahmethayri-ops/Mataf'
WORKFLOW = 'android-smoke.yml'
BASE = 'https://github.com/' + REPO + '/releases/download/smoke-latest/'
WIDGETS = ['widget', 'NextPrayerWidget', 'PrayerListWidget', 'PrayerStripWidget', 'PrayerLogWidget']
ALARM = 'vakit alarmı: 24 (farklı an: 24)'
EXACT = 'tam zamanlı alarm: 24'
KILDIM = 'kıldım: süreç kapatıldı evet, bildirim önce 1, düğme 1, sonra 0, görev 1'
ARAPCA = 'arapça: uygulama açık evet, düzen sağdan-sola'
SATIR = 'aç/kapat satırı: önce true, dokununca false, yeniden true'
PENCERE = 'onay penceresi: açıldı evet, vazgeçince duruyor evet, onaylayınca işledi evet'
MUSHAF = ['mushaf: 2 3 4 3', 'mushaf (Arapça): 2 3 4 3']
EZAN = r'^ezan kaydı: plan (\d+), seçildi evet, arka planda (\d+) sn, panel açılınca sustu evet$'
SAYAC = r'^sayaç: hizmet 1, ekran kapalı evet, yazı .*(tamamlandı|is complete|تمّ طوافك), dönünce hizmet 0$'
DINLEME = 'dinleme: PLAYING, ekran kapalı evet, PLAYING, sıradaki âyete geçti evet, hizmet 1, duraklat PAUSED, sürdür PLAYING, durunca hizmet 0'
BOOT = 'yeniden başlatma: açıldı evet, kalıcı bildirim 1, vakit alarmı 24'
IZIN = r'açıkken (\d+) ezan; kapatılınca 0 ezan, uyarı var, kutu 0; izin verince (\d+) ezan, uyarı yok, kutu 1$'
SEHIR = r'^şehir: seçildi evet \((\d+) sn\), ezan (\d+), şehre göre (\d+) \(aynı anda (\d+)\), saat dilimi Asia/Riyadh olunca soru var, konuma dönünce (\d+) \(aynı anda (\d+)\)$'
DILIM = 'saat dilimi: açık uygulama 1 kez yeniden açıldı'
RAMAZAN = r'^ramazan: telefonun günü 2027-02-10, sahur açılmadan (\d+) alarm, açılınca (\d+)$'
YEDEK = 'telefonun yedeği: alındı evet, silip kurunca kayıtlar geldi evet, internetsiz paket yedekte hayır'
ZORLA = 'zorla durdurulup açılınca vakit alarmı: 24'
SHEETS = {
    'gorunum.png': ['screen-69-acilis-koyu', 'screen-01b-ana-kalem', 'screen-01c-ana', 'screen-67-ana-koyu', 'screen-66-tavaf-koyu', 'screen-31-palet-zumrut', 'screen-65-arapca-ana'],
    'ilk.png': ['screen-01-acilis', 'screen-13-vakitler', 'screen-77-uygulamalar'],
    'kalem.png': ['screen-76-kalem-%02d' % i for i in range(1, 17)],
    'kutular.png': ['screen-41-widget-ana-ekran'] + ['screen-48-ana-ekran-%d' % i for i in range(5)],
    'kuran.png': ['screen-11-kuran-18', 'screen-52-kuran-gorunum', 'screen-38-mushaf-2', 'screen-39-mushaf-cevir'],
    'dinle.png': ['screen-58-kuran-dinle', 'screen-59-kuran-bildirim', 'screen-49-arapca-dinlet'],
    'arapca.png': ['screen-53-arapca-ayarlar', 'screen-54-arapca-vakitler', 'screen-55-arapca-harita', 'screen-56-arapca-kuran', 'screen-64-arapca-mushaf', 'screen-57-turkceye-donus'],
    'kildim.png': ['screen-60-kildim-bildirim', 'screen-61-kildim-sonra', 'screen-62-yeniden-baslatma'],
    'buyuk-yazi.png': ['screen-70-buyuk-yazi-ana', 'screen-71-buyuk-yazi-vakitler', 'screen-72-buyuk-yazi-takip', 'screen-73-buyuk-yazi-kuran', 'screen-74-buyuk-yazi-ayarlar', 'screen-75-buyuk-yazi-harita'],
    'bildirim.png': ['screen-63-bildirim-360', 'screen-63-bildirim-411'],
    'sayac.png': ['screen-78a-sayac-basladi', 'screen-78-sayac-alti', 'screen-79-sayac-bitti'],
    'sokak.png': ['screen-15-cami-2', 'screen-16-sehir-2', 'screen-25-otel', 'screen-85-cami-koyu', 'screen-86-sehir-arapca', 'screen-87-sehir-turkce'],
    'pencere.png': ['screen-83-onay-penceresi', 'screen-84-arama'],
    'sehir.png': ['screen-90a-sehir-ara', 'screen-90b-sehir-bildirim', 'screen-90c-sehir-ana', 'screen-90d-sehir-kutu', 'screen-90e-saat-dilimi', 'screen-90f-konumuma-gec'],
    'ramazan.png': ['screen-91a-ramazan-ana', 'screen-91b-imsakiye', 'screen-91c-sahur'],
    'ezan.png': ['screen-80-ezan-acik', 'screen-81-ezan-kaydi', 'screen-82-ezan-bildirimi', 'screen-89a-izin-uyarisi', 'screen-89b-izin-sorusu', 'screen-89c-izin-verildi'],
}
WAIT_LIMIT_S = 75 * 60


def gh(*args):
    r = subprocess.run(['gh'] + list(args), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('gh %s: %s' % (' '.join(args[:3]), (r.stderr or r.stdout).strip()[:300]))
    return r.stdout


def when(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))


def start(ref, script='smoke.sh'):
    t0 = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=10)
    # Yalnız REST (gh api): bulut oturumunda gh'nin GraphQL kullanan komutları reddedilir
    gh('api', '-X', 'POST', 'repos/%s/actions/workflows/%s/dispatches' % (REPO, WORKFLOW), '-f', 'ref=' + ref,
       '-f', 'inputs[betik]=' + script, '-f', 'inputs[derle]=' + ('hayir' if script == 'yayindaki.sh' else 'evet'))
    for _ in range(36):
        time.sleep(5)
        runs = json.loads(gh('api', 'repos/%s/actions/workflows/%s/runs?per_page=5&event=workflow_dispatch' % (REPO, WORKFLOW)))
        for r in runs['workflow_runs']:
            if r['head_branch'] == ref and when(r['created_at']) >= t0:
                return r['id']
    raise RuntimeError('başlatılan tur bulunamadı (ref %s)' % ref)


def wait(run_id):
    t0 = time.time()
    while True:
        try:
            d = json.loads(gh('api', 'repos/%s/actions/runs/%s' % (REPO, run_id)))
        except RuntimeError as e:
            # Uzun beklemede tek bir ağ hatası turu düşürmesin
            if time.time() - t0 > WAIT_LIMIT_S:
                raise
            print('uyarı: %s' % e, flush=True)
            time.sleep(60)
            continue
        if d['status'] == 'completed':
            return d
        if time.time() - t0 > WAIT_LIMIT_S:
            raise RuntimeError('tur %d dakikada bitmedi: %s' % (WAIT_LIMIT_S // 60, d['html_url']))
        time.sleep(60)


def assets():
    out = gh('api', 'repos/%s/releases/tags/smoke-latest' % REPO, '--jq', '.assets[] | [.name, .updated_at] | @tsv')
    res = {}
    for line in out.splitlines():
        parts = line.split('\t')
        if len(parts) == 2:
            res[parts[0]] = when(parts[1])
    return res


def fetch(name, out):
    path = os.path.join(out, name)
    r = subprocess.run(['curl', '-sSLf', '-m', '120', '-o', path, BASE + name], capture_output=True, text=True)
    return path if r.returncode == 0 and os.path.exists(path) else None


def unpack(out, name='smoke.zip'):
    """Arşivi `out` klasörüne açar; yalnız düz dosya adları (arşivdeki yol dışarı çıkamasın)"""
    path = fetch(name, out)
    if not path:
        return []
    names = []
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if re.fullmatch(r'[\w.-]+\.(png|txt|xml)', n):
                with open(os.path.join(out, n), 'wb') as f:
                    f.write(z.read(n))
                names.append(n)
    return names


def read(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        return f.read()


def sheet(out, name, files):
    try:
        from PIL import Image
    except ImportError:
        return None
    ims = [Image.open(f).convert('RGB') for f in files if f]
    if not ims:
        return None
    w = 320 if len(ims) < 13 else 150
    ims = [im.resize((w, int(im.height * w / im.width))) for im in ims]
    h = max(im.height for im in ims)
    s = Image.new('RGB', (w * len(ims) + 8 * (len(ims) - 1), h), (255, 255, 255))
    for i, im in enumerate(ims):
        s.paste(im, (i * (w + 8), 0))
    path = os.path.join(out, name)
    s.save(path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', metavar='REF')
    ap.add_argument('--run', type=int)
    ap.add_argument('--betik', default='smoke.sh', help='scripts/ altındaki betik: guncelleme.sh (yayındaki sürümün üstüne kurma), yayindaki.sh (indirilen APK açılıyor mu), internetsiz.sh (uçak kipi ve yavaş ağ)')
    ap.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'duman-testi'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    run_id, since = a.run, None
    if a.start:
        run_id = start(a.start, a.betik)
        print('başlatıldı: https://github.com/%s/actions/runs/%d' % (REPO, run_id), flush=True)
    if run_id:
        d = wait(run_id)
        since = when(d['created_at'])
        print('tur %d: %s (%s, commit %s)' % (run_id, d['conclusion'], d['html_url'], d['head_sha'][:7]))
        if d['conclusion'] != 'success':
            print('SONUÇ: İŞ AKIŞI BAŞARISIZ. İşler: gh api repos/%s/actions/runs/%d/jobs; günlük: gh api repos/%s/actions/jobs/<iş>/logs' % (REPO, run_id, REPO))
            return 2

    archive = re.sub(r'\.sh$', '', a.betik) + '.zip'
    stamp = assets().get(archive)
    if not stamp:
        print('SONUÇ: smoke-latest sayfasında %s yok' % archive)
        return 2
    if since and stamp < since:
        print('SONUÇ: %s bu turdan eski (%s < %s); yükleme adımı başarısız olmuş olabilir'
              % (archive, stamp.isoformat(), since.isoformat()))
        return 2
    print('sonuç dosyaları: %s (%s yüklenme anı)' % (stamp.isoformat(), archive))

    names = unpack(a.out, archive)
    if a.betik != 'smoke.sh':
        # Kısa betiklerin ölçütü yok: yazdıkları özet ve görüntüler gözle değerlendirilir
        print(read(os.path.join(a.out, 'status.txt')) if 'status.txt' in names else 'özet yok')
        print('görüntüler: %s' % sheet(a.out, 'hepsi.png', [os.path.join(a.out, n) for n in sorted(names) if n.endswith('.png')]))
        return 0
    if 'crash.txt' not in names or 'status.txt' not in names:
        print('SONUÇ: smoke.zip indirilemedi ya da içinde crash.txt ve status.txt yok')
        return 2
    crash, status = read(os.path.join(a.out, 'crash.txt')), read(os.path.join(a.out, 'status.txt'))
    lines = [x.strip() for x in status.splitlines()]

    results = []

    def ok(cond, label, detail=''):
        results.append(cond)
        print(('OK    ' if cond else 'HATA  ') + label + (('  [' + detail + ']') if detail else ''))

    first = crash.strip().splitlines()[0] if crash.strip() else ''
    ok(first.startswith('çökme kaydı yok'), 'çökme yok', first[:120])
    for w in WIDGETS:
        line = next((x for x in lines if x.startswith(w + ' eklendi: ')), '')
        val = line.split(': ', 1)[1] if line else ''
        ok(val not in ('', '0'), (w + ' eklendi'), val or 'satır yok')
        if val == '0':
            print('      bilinen aksaklık olabilir: başlatıcı penceresi arkada kaldı; testi yeniden çalıştır')
    alarm = next((x for x in lines if x.startswith('vakit alarmı')), 'satır yok')
    ok(ALARM in lines, 'vakit alarmı 24 (farklı an 24)', alarm)
    exact = next((x for x in lines if x.startswith('tam zamanlı alarm')), 'satır yok')
    ok(EXACT in lines, 'alarmlar tam zamanlı (izin kendiliğinden açık)', exact)
    zorla = next((x for x in lines if x.startswith('zorla durdurulup')), 'satır yok')
    ok(ZORLA in lines, 'zorla durdurulan uygulama açılınca alarmlar yeniden kuruluyor', zorla)
    kildim = next((x for x in lines if x.startswith('kıldım')), 'satır yok')
    ok(KILDIM in lines, 'Kıldım arka planda işliyor', kildim)
    tap = next((x for x in lines if x.startswith('dokununca öndeki')), '')
    ok('app.mataf.navigator' in tap, 'kutuya dokununca uygulama açılıyor', ' '.join(tap.split()[-3:]) or 'satır yok')
    og = next((x for x in lines if x.startswith('kalıcı bildirim')), 'satır yok')
    ok(og == 'kalıcı bildirim: 1', 'kalıcı vakit bildirimi panelde', og)
    arab = next((x for x in lines if x.startswith('arapça')), 'satır yok')
    ok(ARAPCA in lines, 'Arapçaya geçince uygulama kendini yeniden başlatıyor, düzen sağdan sola', arab)
    sistem = next((x for x in lines if x.startswith('sistem teması')), 'satır yok')
    n = [int(x) for x in re.findall(r'\d+', sistem)]
    # Üçüncü sayı birinciye yakın olmalı: kâğıt eski temada kalınca 109'da kalıyordu (218, 39, 109)
    ok(len(n) == 3 and n[0] - n[1] > 60 and n[2] > n[0] * 0.75, 'telefon koyu temaya geçince uygulama da geçiyor', sistem)
    ayar = next((x for x in lines if x.startswith('ayarlar teması')), 'satır yok')
    n = [int(x) for x in re.findall(r'\d+', ayar)]
    ok(len(n) == 3 and n[1] < n[0] * 0.4 and n[2] > n[0] * 0.85, "Ayarlar'dan koyu ve açık seçilince zemin de değişiyor", ayar)
    satir = next((x for x in lines if x.startswith('aç/kapat satırı')), 'satır yok')
    ok(SATIR in lines, 'aç/kapat satırı yazıya dokununca değişiyor', satir)
    pencere = next((x for x in lines if x.startswith('onay penceresi')), 'satır yok')
    ok(PENCERE in lines, 'onay penceresi açılıyor, Vazgeç ve onay doğru işliyor', pencere)
    for m in MUSHAF:
        name = m.split(':')[0]
        ok(m in lines, name + ': sayfa çevirme (iki ileri, bir geri)', next((x for x in lines if x.startswith(name + ':')), 'satır yok'))
    dinle = next((x for x in lines if x.startswith('dinleme')), 'satır yok')
    ok(dinle.startswith(DINLEME), "Kur'an ekran kapalıyken okunmaya devam ediyor", dinle)
    sayac = next((x for x in lines if x.startswith('sayaç')), 'satır yok')
    ok(re.search(SAYAC, sayac), 'tavaf sayacı ekran kapalıyken sayıyor, bitince hizmeti kapanıyor', sayac)
    ezan = next((x for x in lines if x.startswith('ezan kaydı')), 'satır yok')
    m = re.search(EZAN, ezan)
    ok(m and int(m.group(1)) >= 70 and int(m.group(2)) >= 35, 'ezan planı telefonda, kendi ezan kaydı uygulama arkadayken sonuna dek okunuyor', ezan)
    izin = next((x for x in lines if x.startswith('bildirim izni')), 'satır yok')
    v = re.search(IZIN, izin)
    ok(v and int(v.group(1)) >= 70 and int(v.group(2)) >= 70, 'bildirim izni kapanınca ana sayfa uyarıyor, izin gelince ezanlar ve vakit kutusu dönüyor', izin)
    ses = next((x for x in lines if x.startswith('arapça ses')), 'satır yok')
    ok(ses.endswith('başka dilde 0'), 'Arapça metin başka dilin sesiyle okunmuyor', ses)
    boot = next((x for x in lines if x.startswith('yeniden başlatma')), 'satır yok')
    ok(BOOT in lines, 'telefon yeniden başlayınca bildirim ve alarmlar geri geliyor', boot)
    if 'açıldı hayır' in boot:
        print('      emülatör yeniden başlatmadan dönmedi (ortam aksaklığı olabilir); testi yeniden çalıştır')
    donus = next((x for x in lines if x.startswith('yeniden başlatınca ezan')), 'satır yok')
    n = re.search(r': (\d+)$', donus)
    plan = re.search(r'plan (\d+)', ezan)
    ok(plan and n and int(n.group(1)) >= max(70, int(plan.group(1)) - 3), 'telefon yeniden başlayınca ezan alarmları da geri geliyor', donus)
    renk = next((x for x in lines if x.startswith('yeniden başlatınca bildirim rengi')), 'satır yok')
    ok(re.search(r'önce (color=0x[0-9a-f]+), sonra \1$', renk), 'yeniden başlayınca vakit kutusunun simgesi seçilen renkte kalıyor', renk)
    yedek = next((x for x in lines if x.startswith('telefonun yedeği')), 'satır yok')
    ok(YEDEK in lines, 'telefonun kendi yedeği kayıtları taşıyor, internetsiz paketi almıyor', yedek)
    sehir = next((x for x in lines if x.startswith('şehir:')), 'satır yok')
    v = re.search(SEHIR, sehir)
    n = [int(x) for x in v.groups()] if v else []
    # Mübarek gün gibi birkaç hatırlatma yere bağlı değildir; tur sürerken bir iki vakit de geçebilir
    ok(n and n[2] >= 70 and n[3] < n[2] * 0.2 and n[5] >= n[1] - 5, 'seçilen şehir ezanları değiştiriyor; saat dilimi değişince ana sayfa soruyor, konuma dönünce eski plan geliyor', sehir)
    ok(n and n[0] <= 8, 'şehir araması ilk harfte takılmıyor', sehir)
    dilim = next((x for x in lines if x.startswith('saat dilimi:')), 'satır yok')
    ok(DILIM in lines, 'saat dilimi değişince açık uygulama kendini bir kez yeniden açıyor', dilim)
    ramazan = next((x for x in lines if x.startswith('ramazan:')), 'satır yok')
    v = re.search(RAMAZAN, ramazan)
    ok(v and int(v.group(2)) - int(v.group(1)) >= 20, 'sahur bildirimi Ramazan\'ın kalan her günü için kuruluyor', ramazan)
    dead = [x for x in lines if x.startswith('NOT RUNNING')]
    ok(not dead, 'uygulama tur boyunca açık', '; '.join(dead))

    print('görüntüler (%s):' % a.out)
    for name, shots in SHEETS.items():
        files = [os.path.join(a.out, s + '.png') for s in shots if (s + '.png') in names]
        p = sheet(a.out, name, files)
        print('  ' + (p or name + ': birleştirilemedi (Pillow yok ya da görüntü yok)'))
    print('Görüntülere bak: ölçütler geçse de kesilen yazı ve boş çizim yalnız görüntüde görünür.')
    clean = all(results)
    print('SONUÇ: ' + ('TEMİZ' if clean else 'SORUNLU'))
    return 0 if clean else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except RuntimeError as e:
        print('SONUÇ: HATA: %s' % e)
        sys.exit(2)
