/* eslint-disable @typescript-eslint/no-require-imports -- expo'nun izin listesinde .woff2 yok */
/** Web'de yazı tipi ağdan iner: aynı yazıların sıkıştırılmış hâli (Kur'an hattı 1,7 MB yerine 0,2 MB; tools/fonts/web.py) */
export const FONT_FILES: Record<'MatafKalem' | 'MatafRika' | 'MatafMadina', number> = {
  MatafKalem: require('../../assets/fonts/MatafKalem.woff2'),
  MatafRika: require('../../assets/fonts/MatafRika.woff2'),
  MatafMadina: require('../../assets/fonts/MatafMadina.woff2'),
};
