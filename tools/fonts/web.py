# Uygulamanın yazı tiplerini web sürümü için sıkıştırır (WOFF2: aynı yazı, inecek veri ~6 kat az). Telefon uygulaması
# TTF'i kullanır; web'inkini src/services/fontFiles.web.ts seçer. Bir TTF yenilenince yeniden çalıştırılır.
# Kullanım: python3 -I tools/fonts/web.py   (fonttools ve brotli gerekir)
import os

from fontTools.ttLib import TTFont

for name in ('MatafMadina', 'MatafKalem', 'MatafRika'):
    src, out = f'assets/fonts/{name}.ttf', f'assets/fonts/{name}.woff2'
    font = TTFont(src, recalcTimestamp=False)
    font.flavor = 'woff2'
    font.save(out)
    print(f'{out}: {os.path.getsize(src) // 1024} KB → {os.path.getsize(out) // 1024} KB')
