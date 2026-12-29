"""Başlık hatları (0.29.0): Charm Bold (Türkçe, İngilizce) ve Aref Ruqaa Bold (Arapça) yalnız gereken harflerle küçültülür
ve adları değiştirilir. İkisi de SIL OFL 1.1 (lisans metinleri assets/fonts/Mataf*-OFL.txt).
Aref Ruqaa'dan Latin harfleri çıkarılır: ğ, İ, ş'si yok, Arapça ekranda Türkçe adlar iki ayrı yazıyla karışıyordu.
Kullanım (kaynak dosyalar uygulamaya girmez, yalnız bu betik için indirilir):
  npm i --no-save @expo-google-fonts/charm @expo-google-fonts/aref-ruqaa
  python3 -I tools/pen/fonts.py [kaynak klasörü]   # fonttools gerekir → assets/fonts/MatafKalem.ttf, MatafRika.ttf
Kaynak klasörü verilmezse node_modules/@expo-google-fonts. Ardından web kopyaları: tools/fonts/web.py."""
import pathlib
import sys
from fontTools import subset
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'node_modules' / '@expo-google-fonts'
LATIN = [*range(0x20, 0x7F), *range(0xA0, 0x180), 0x1E24, 0x1E25, 0x1E62, 0x1E63, 0x1E6C, 0x1E6D, 0x1E0C, 0x1E0D, 0x1E92, 0x1E93, 0x2BE, 0x2BF,
         *range(0x2010, 0x2027), 0x202F, 0x2032, 0x2033, 0x2039, 0x203A, 0x2190, 0x2191, 0x2192, 0x2193, 0x2194, 0x2212, 0x2248]
ARABIC = [0x20, *range(0x21, 0x41), *range(0x5B, 0x61), 0x7B, 0x7D, 0xA0, 0xAB, 0xBB, 0xB7, *range(0x600, 0x700), *range(0x750, 0x780), *range(0x2010, 0x2027), 0x2039, 0x203A,
          *range(0xFB50, 0xFE00), *range(0xFE70, 0xFF00)]


def narrow(font, code, k):
    """Harfi yatayda daraltır: Charm'ın kısa çizgisi (–) uzun çizgi kadar genişti, “610–615” kopuk duruyordu"""
    g = font.getBestCmap()[code]
    pen = TTGlyphPen(None)
    font.getGlyphSet()[g].draw(TransformPen(pen, (k, 0, 0, 1, 0, 0)))
    font['glyf'][g] = pen.glyph()
    w, lsb = font['hmtx'][g]
    font['hmtx'][g] = (round(w * k), round(lsb * k))


def build(src, out, name, codes, fix=None):
    opt = subset.Options()
    opt.layout_features = ['*']
    opt.name_IDs = ['*']
    opt.hinting = False
    opt.notdef_outline = True
    font = TTFont(SRC / src)
    s = subset.Subsetter(opt)
    s.populate(unicodes=codes)
    s.subset(font)
    if fix:
        fix(font)
    for rec in font['name'].names:
        if rec.nameID in (1, 4, 6, 16):
            rec.string = name
    dst = ROOT / 'assets' / 'fonts' / out
    font.save(dst)
    print(out, (SRC / src).stat().st_size // 1024, '→', dst.stat().st_size // 1024, 'KB')


build('charm/700Bold/Charm_700Bold.ttf', 'MatafKalem.ttf', 'MatafKalem', LATIN, lambda f: narrow(f, 0x2013, 0.58))
build('aref-ruqaa/700Bold/ArefRuqaa_700Bold.ttf', 'MatafRika.ttf', 'MatafRika', ARABIC)
