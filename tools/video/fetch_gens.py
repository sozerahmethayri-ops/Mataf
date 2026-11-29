# Durum dosyalarındaki tamamlanan üretimleri indirir: <oturum> -> <sahne>_<n>.png
import json, sys, os, re, subprocess
sess = json.load(open(sys.argv[1])); outdir = sys.argv[2]; files = sys.argv[3:]
inv = {s: (k, i + 1) for k, v in sess.items() for i, s in enumerate(v)}
done = 0
for f in files:
    d = json.load(open(f))
    for g in d.get('generations', []):
        url = g.get('content_url'); st = g.get('status')
        m = re.search(r'/content_generation/([^/]+)/', url or '')
        if not m or m.group(1) not in inv or st != 'completed':
            continue
        k, i = inv[m.group(1)]
        ext = os.path.splitext(url.split('?')[0])[1]
        dst = os.path.join(outdir, f'{k}_{i}{ext}')
        if not os.path.exists(dst):
            r = subprocess.run(['curl', '-s', '--max-time', '90', '-o', dst, '-w', '%{http_code}', url], capture_output=True, text=True)
            print(dst, r.stdout)
        done += 1
print('completed', done, 'all_completed', [json.load(open(f)).get('all_completed') for f in files])
