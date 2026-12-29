// iPhone için vakit takvimi (0.30.0). Web sürümü bildirim gönderemez; Mekke ve Medine vakitleri bunun yerine abone olunan
// bir takvim (.ics) olarak yayınlanır: Takvim uygulaması her ezan vaktinde uyarır, takvimi silmek hepsini kaldırır.
// Dosyaları web sürümü yayınlanırken tools/web-offline/build.mjs üretir; uygulama yalnız adreslerini açar. Başka yerler
// için takvim yok: il merkezine göre vakit uzak ilçede birkaç dakika kayar, akşam ezanı erken bildirilirse oruç bozulur.
import { atTitle } from './adhanPlan';
import { PLACES, PRAYERS, times } from './prayer';

type Lang = 'tr' | 'en' | 'ar';
export type FeedPlace = keyof typeof PLACES;
export const FEED_PLACES: FeedPlace[] = ['makkah', 'madinah'];

const SLUG: Record<FeedPlace, string> = { makkah: 'mekke', madinah: 'medine' };
const CITY: Record<FeedPlace, Record<Lang, string>> = {
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
};
const TITLE: Record<Lang, (city: string) => string> = {
  tr: (c) => `MATAF · ${c} vakitleri`,
  en: (c) => `MATAF · ${c} prayer times`,
  ar: (c) => `MATAF · مواقيت ${c}`,
};

/** Sitedeki yeri, ör. "takvim/mekke-tr.ics" */
export const feedFile = (place: FeedPlace, lang: Lang) => `takvim/${SLUG[place]}-${lang}.ics`;

const utc = (d: Date) => `${d.toISOString().slice(0, 19).replace(/[-:]/g, '')}Z`;

/**
 * `from` gününden başlayarak `days` günün beş vakti. Kimlikler (UID) güne ve vakte bağlıdır: dosya her yayında yeniden
 * üretilince abone olan telefon aynı etkinliği günceller. Etkinlik 15 dakika sürer: başı ve sonu aynı olan etkinliği
 * iPhone açmayabiliyor. Satırlar 75 bayttan kısadır (test var), bu yüzden bölünmez.
 */
export function prayerFeed(place: FeedPlace, lang: Lang, from: Date, days: number) {
  const { lat, lng } = PLACES[place];
  const city = CITY[place][lang];
  const out = [
    'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MATAF//Vakitler//TR', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
    `X-WR-CALNAME:${TITLE[lang](city)}`, 'REFRESH-INTERVAL;VALUE=DURATION:P7D', 'X-PUBLISHED-TTL:P7D',
  ];
  for (let i = 0; i < days; i++) {
    const day = new Date(from.getFullYear(), from.getMonth(), from.getDate() + i, 12);
    const t = times(lat, lng, 'UmmAlQura', day);
    for (const k of PRAYERS) {
      if (k === 'sunrise') continue;
      const title = `${atTitle(k, day, lang)} · ${city}`;
      out.push(
        'BEGIN:VEVENT', `UID:${SLUG[place]}-${utc(t[k]).slice(0, 8)}-${k}@mataf`, `DTSTAMP:${utc(from)}`,
        `DTSTART:${utc(t[k])}`, `DTEND:${utc(new Date(t[k].getTime() + 15 * 60e3))}`, `SUMMARY:${title}`, 'TRANSP:TRANSPARENT',
        'BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${title}`, 'TRIGGER:PT0S', 'END:VALARM', 'END:VEVENT',
      );
    }
  }
  return `${[...out, 'END:VCALENDAR'].join('\r\n')}\r\n`;
}
