// Haritaların boyası: çevrimiçi haritanın karoları (onlineMapHtml) ve 3B Harem sahnesinin çevresi (scene/context) aynı
// tonlarla, seçilen paletten boyanır. Renk yalnız anlam taşıyınca ayrılır: yeşil alan, su, ana yol. Turuncu rota, mavi
// "siz" olduğu için ana yol turuncu, su parlak mavi değildir (0.30.0).
import { mix, type Colors } from '@/constants/theme';

export type MapPaint = {
  ground: string; area: string; green: string; water: string;
  building: string; buildingLine: string;
  /** 3B binaları aydınlatan ışık: gölgeli yüz griye değil paletin tonuna döner */
  light: string;
  road: string; roadLine: string; major: string; majorLine: string; tunnel: string; rail: string; border: string;
  /** Semt ve şehir adı / sokak ve yer adı / su adı; hepsi zemin renginde kenarlıkla yazılır */
  text: string; text2: string; waterText: string;
  /** Haritanın köşesindeki kaynak yazısının kutusu */
  card: string;
};

export function mapPaint(c: Colors, dark: boolean): MapPaint {
  const to = (t: number) => mix(c.mapGround, c.lineSoft, t);
  const major = dark ? mix(to(0.42), c.mark, 0.45) : mix(c.card, c.mark, 0.5);
  const water = dark ? mix(c.mapGround, '#3E74B8', 0.42) : mix(c.mapGround, '#86BDE6', 0.62);
  return {
    ground: c.mapGround,
    area: to(dark ? 0.08 : 0.1),
    green: dark ? mix(c.mapGround, '#3F9A5B', 0.26) : mix(c.mapGround, '#86C67C', 0.42),
    water,
    building: to(dark ? 0.4 : 0.27),
    light: mix('#FFFFFF', c.lineSoft, dark ? 0 : 0.28),
    buildingLine: dark ? to(0.7) : mix(c.lineSoft, c.line, 0.18),
    // Yol yaprak beyazı (koyuda çizgi rengine çalar)
    road: dark ? to(0.42) : c.card,
    roadLine: dark ? mix(c.mapGround, '#000000', 0.3) : to(0.42),
    major,
    majorLine: dark ? mix(c.mapGround, '#000000', 0.3) : to(0.8),
    tunnel: mix(c.mapGround, major, 0.45),
    rail: to(dark ? 0.75 : 0.85),
    border: to(dark ? 1 : 0.95),
    text: c.ink,
    text2: c.muted,
    waterText: dark ? mix(water, '#DCEBFF', 0.72) : mix(water, '#12325C', 0.78),
    card: c.card,
  };
}
