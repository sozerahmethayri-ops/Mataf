// Ana ekran küçük uygulamasının (Android) verisi: 30 günün vakitleri, yer adı, renkler, kısa yazılar.
// Saf işlev (React Native'e bağlı değil): vakit hesabı ve biçimlendirme dışarıdan verilir; testlerde de çalışır.
import { colorsFor, type Colors, type PaletteId, type ThemeMode } from '@/constants/theme';
import type { Lang } from '@/i18n/strings';
import type { PrayerWidgetColors, PrayerWidgetDay, PrayerWidgetMode, PrayerWidgetProps } from '@/widgets/PrayerWidget';
import type { PrayerLogWidgetProps } from '@/widgets/PrayerLogWidget';
import { dayKey, type PrayerLog } from './prayerLog';

export const WIDGET_DAYS = 30;
export const WIDGET_KEYS = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha'] as const;
export type WidgetKey = (typeof WIDGET_KEYS)[number];

const L = {
  next: { tr: 'Sıradaki:', en: 'Next:', ar: 'التالية:' },
  tomorrow: { tr: 'yarın', en: 'tomorrow', ar: 'غدًا' },
  after: { tr: 'Sonra', en: 'Then', ar: 'ثم' },
  left: { tr: '{p} vaktine kalan', en: 'Time until {p}', ar: 'المتبقي على {p}' },
  remain: { tr: 'kaldı', en: 'left', ar: 'متبقٍ' },
  stale: { tr: 'Güncellemek için MATAF’ı açın', en: 'Open MATAF to refresh', ar: 'افتح MATAF للتحديث' },
  empty: { tr: 'Vakitler için MATAF’ı bir kez açın', en: 'Open MATAF once to load prayer times', ar: 'افتح MATAF مرة لتحميل المواقيت' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
};

/** usePrayerPlace'in etiketi: 'makkah' / 'madinah' ya da çözülmüş yer adı (boş olabilir). */
export function widgetPlace(label: string, lang: Lang) {
  if (label === 'makkah') return L.makkah[lang];
  if (label === 'madinah') return L.madinah[lang];
  return label;
}

/**
 * Kutu rengi (Vakitler ve Ayarlar → kutu satırı, 0.22.0): dark ve light seçili paletin koyu ve açık tonları,
 * theme uygulamanın açık/koyu temasını izler. Varsayılan koyu, %40 şeffaf (duvar kâğıdı görünür).
 */
export type WidgetStyle = 'dark' | 'light' | 'theme';
export const WIDGET_STYLES: WidgetStyle[] = ['dark', 'light', 'theme'];
/** Şeffaflık yüzdesi (zemin); yazılar hep tam opak */
export const WIDGET_CLEAR = [0, 20, 40, 60, 80] as const;
export const DEFAULT_WIDGET_CLEAR = 40;
export const widgetMode = (style: WidgetStyle | undefined, theme: ThemeMode): PrayerWidgetMode =>
  style === 'theme' ? theme : style === 'light' ? 'light' : 'dark';

/** '#RRGGBB' + saydamlık → '#RRGGBBAA' (Expo renk çözücüsü CSS sırası: alfa sonda) */
export function withAlpha(hex: string, opacity: number) {
  const a = Math.round(Math.min(1, Math.max(0, opacity)) * 255);
  return hex.slice(0, 7) + a.toString(16).padStart(2, '0').toUpperCase();
}

const pickColors = (c: Colors, clear = DEFAULT_WIDGET_CLEAR): PrayerWidgetColors => ({
  bg: withAlpha(c.bg, 1 - clear / 100), ink: c.ink, muted: c.muted, accent: c.accent, tint: c.accentTint, fill: c.accent, onFill: c.onAccent,
});

export type WidgetPropsInput = {
  /** Bugün: yerin takvim günü (saat önemsiz) */
  start: Date;
  /** Günün başladığı an, ms (yerin saat diliminde gece yarısı; verilmezse telefonunki): "yarın" yazısı buna göre */
  dayStart?: (day: Date) => number;
  /** Verilen günün vakitleri (öğle 12:00 verilir) */
  timesFor: (day: Date) => Record<WidgetKey, Date>;
  /** "05:12" */
  fmt: (d: Date) => string;
  /** "25 Kasım Çar" */
  dayLabel: (d: Date) => string;
  /** "17 Cemâziyelâhir 1448" (verilmezse yazılmaz) */
  hijriLabel?: (d: Date) => string;
  place: string;
  /** 6 kısa vakit adı (İmsak … Yatsı) */
  names: string[];
  lang: Lang;
  palette: PaletteId;
  mode: ThemeMode;
  /** Kutu rengi (verilmezse koyu) */
  style?: WidgetStyle;
  /** Zeminin şeffaflığı, % (verilmezse 40) */
  clear?: number;
  days?: number;
};

export function buildWidgetProps(o: WidgetPropsInput): PrayerWidgetProps {
  const days: PrayerWidgetDay[] = [];
  const n = o.days ?? WIDGET_DAYS;
  for (let i = 0; i < n; i++) {
    const d0 = new Date(o.start.getFullYear(), o.start.getMonth(), o.start.getDate() + i);
    const tt = o.timesFor(new Date(d0.getFullYear(), d0.getMonth(), d0.getDate(), 12));
    days.push({
      s: String(o.dayStart ? o.dayStart(d0) : d0.getTime()),
      d: o.dayLabel(d0),
      ...(o.hijriLabel ? { h: o.hijriLabel(d0) } : null),
      t: WIDGET_KEYS.map((k) => o.fmt(tt[k])),
      a: WIDGET_KEYS.map((k) => String(tt[k].getTime())),
    });
  }
  return {
    v: 1,
    place: o.place,
    names: o.names.slice(0, 6),
    days,
    next: L.next[o.lang],
    tomorrow: L.tomorrow[o.lang],
    after: L.after[o.lang],
    left: L.left[o.lang],
    remain: L.remain[o.lang],
    stale: L.stale[o.lang],
    empty: L.empty[o.lang],
    mode: widgetMode(o.style, o.mode),
    light: pickColors(colorsFor(false, o.palette), o.clear),
    dark: pickColors(colorsFor(true, o.palette), o.clear),
  };
}

/**
 * Küçük uygulamaların yenilenmesi gereken anlar: önümüzdeki vakitler ve gün başları, verinin sonuna kadar. Yerel taraf
 * listeyi saklar, alarmı sıradaki 24'ü için kurar ve her alarmda listeden tamamlar (WidgetTicks.kt).
 */
export function widgetTicks(p: PrayerWidgetProps, now: number) {
  const out: number[] = [];
  for (const d of p.days ?? []) {
    out.push(Number(d.s));
    for (const a of d.a) out.push(Number(a));
  }
  return out.filter((t) => t > now).sort((a, b) => a - b);
}

/**
 * Kalıcı bildirimin açık görünümündeki vakit hücreleri. Yazı alanı ekrandan ~100 dp dardır; küçük ekranda ya da
 * telefonun görüntü ve yazı boyutu büyütülmüşse altı hücre sığmaz (ilk ve son vakit kesiliyordu): üçer üçer iki satır.
 */
export function noticeCells(screen: number, fontScale: number): { cols: 3 | 6; cell: number } {
  const room = screen - 100;
  const need = Math.ceil(41 * Math.max(1, fontScale));
  return room >= need * 6 ? { cols: 6, cell: need } : { cols: 3, cell: Math.min(96, Math.floor(room / 3)) };
}

/**
 * Kalıcı bildirimin üst satırı: solda "Akşam vaktine kalan" ve "Akşam 14:47", sağda sayaç. Dar ekranda ve büyük yazıda
 * yan yana sığmıyor, sayaç "1:4…" diye kesiliyordu. Sol taraf yere göre kısalır (2: "İmsak 05:21 yarın", 1: "yarın"sız,
 * 0: yalnız "İmsak" ve "05:21"), sayaç gerekirse biraz küçülür. `head`/`size` kapalı görünüm, `headOpen`/`sizeOpen` açık.
 * Yazı alanı ekrandan kapalıyken 138 (ok düğmesi), açıkken 101 dp dardır; enler 320 dp'lik emülatörde ölçüldü:
 * 12 sp kalın "Akşam vaktine kalan" 107 dp, 16 sp kalın "Akşam 14:47" 96 dp, 24 sp "1:48:09" 82 dp ("10:48:09" 96 dp).
 */
export function noticeHead(p: PrayerWidgetProps, screen: number, fontScale: number) {
  const names = p.names ?? [];
  const long = Math.max(0, ...names.map((x) => x.length));
  const label = ((p.left ?? '').length - 3 + long) * 5.8;
  const clock = (n: number) => (n * 0.6 + 2.85) * 16;
  const tail = 4 + (p.tomorrow ?? '').length * 5.8;
  const left = [Math.max(long * 7.2, 42), Math.max(label, clock(long)), Math.max(label, clock(long), clock((names[0] ?? '').length) + tail)];
  const fit = (room: number): [number, number] => {
    const ok = (side: number, size: number) => (left[side] + size * 4) * Math.max(1, fontScale) * 1.03 + 8 <= room;
    for (const side of [2, 1]) for (const size of [24, 22]) if (ok(side, size)) return [side, size];
    return [0, [24, 22, 20, 18].find((size) => ok(0, size)) ?? 16];
  };
  const [head, size] = fit(screen - 138);
  const [headOpen, sizeOpen] = fit(screen - 101);
  return { head, size, headOpen, sizeOpen };
}

/** Küçük uygulamadaki çizimin mantığı (testler için aynı kural): şimdiden sonraki ilk vakit. */
export function widgetNext(p: PrayerWidgetProps, now: number) {
  const days = p.days ?? [];
  for (let i = 0; i < days.length; i++) {
    for (let j = 0; j < days[i].a.length; j++) if (Number(days[i].a[j]) > now) return { day: i, prayer: j, tomorrow: Number(days[i].s) > now };
  }
  return null;
}

// ── Namaz takibi küçük uygulaması ──
/** Dil ve tema: ana sayfa açılınca kurulur; işaret değişince kayıtla birlikte kullanılır */
export type LogWidgetContext = {
  title: string;
  names: string[];
  allDone: string;
  empty: string;
  hatim?: string;
  palette: PaletteId;
  mode: ThemeMode;
  style?: WidgetStyle;
  clear?: number;
};

/** Son üç günün işaretleri (bugün, dün, önceki gün); küçük uygulama bugünü kendisi seçer */
export function buildLogWidgetProps(o: LogWidgetContext & { log: PrayerLog; today: Date }): PrayerLogWidgetProps {
  const days = [];
  for (let i = 0; i < 3; i++) {
    const k = dayKey(new Date(o.today.getFullYear(), o.today.getMonth(), o.today.getDate() - i, 12));
    days.push({ k, m: o.log[k] ?? 0 });
  }
  return {
    v: 1,
    title: o.title,
    names: o.names,
    days,
    allDone: o.allDone,
    hatim: o.hatim,
    empty: o.empty,
    mode: widgetMode(o.style, o.mode),
    light: pickColors(colorsFor(false, o.palette), o.clear),
    dark: pickColors(colorsFor(true, o.palette), o.clear),
  };
}
