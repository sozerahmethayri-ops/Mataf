// Tema: açık / koyu / sistem ve renk paleti; yazı ölçeği. Seçim cihazda saklanır.
// Değişince C (renkler) ve yazı ölçeği güncellenir; gezinme ağacı (yığın) yerinde kalır, yalnız ekranların
// içeriği yeniden kurulur (ScreenRemount) — kullanıcı bulunduğu ekranda kalır, uygulama yeniden başlamaz.
import { DarkTheme, DefaultTheme, ThemeProvider as NavThemeProvider } from 'expo-router';
import * as SystemUI from 'expo-system-ui';
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { AccessibilityInfo, Appearance, Platform, useColorScheme, useWindowDimensions, View } from 'react-native';

import { PaperView } from '@/components/ink';
import { C, applyHeadFont, applyMotion, applyTextScale, applyTheme, colorsFor, type PaletteId, type ThemeMode } from '@/constants/theme';
import { useI18n } from '@/i18n';
import { useHeadFont } from './headFont';
import { usePersisted } from './usePersisted';
import type { TabId } from './tabs';
import type { WidgetStyle } from './widgetProps';
import MatafSplash from '../../modules/mataf-splash';

export type HomeId = 'vakit' | 'vakitler' | 'kuran' | 'harita' | 'tavaf' | 'zikir' | 'hadis';
export type ThemePrefs = {
  mode: ThemeMode;
  palette: PaletteId;
  /** Yazı boyutu çarpanı (0,9–1,4) */
  text: number;
  /** Arapça yazı çarpanı (0,85–1,6) */
  arabic: number;
  /** Ortadaki Ana sayfa sekmesinde ne gösterilsin */
  home: HomeId;
  /** Haram/Nebevî haritası: true = 3D, false = 2D plan */
  map3d: boolean;
  /** Hareketleri azalt (animasyonsuz geçişler) */
  reduceMotion: boolean;
  /** Dokunmada titreşim */
  haptics: boolean;
  /** Sekmeler arasında kaydırarak geçiş */
  swipeTabs: boolean;
  /** Ana ekran kutularının rengi: paletin koyu ya da açık tonu ya da uygulamanın teması (0.22.0) */
  widget: WidgetStyle;
  /** Kutu zemininin şeffaflığı, % (0–80) */
  widgetClear: number;
  /** Alt çubuğun 1., 2. ve 4. sekmesindeki bölümler (0.25.0; yoksa Harita, Kur'an, Ulaşım): services/tabs.ts */
  tabs?: TabId[];
  /** Ana sayfanın üstü: yakındaki İslam eserinin kalem çizimi (varsayılan, 0.29.0), fotoğrafı ya da gökyüzü çizimi */
  hero?: 'pen' | 'photo' | 'art';
  /** Başlıklar kalem yazısı yerine düz yazıyla (0.29.0; süslü yazıyı okumakta zorlananlar için) */
  plainHead?: boolean;
};
const DEFAULTS: ThemePrefs = { mode: 'system', palette: 'kabe', text: 1, arabic: 1, home: 'vakit', map3d: true, reduceMotion: false, haptics: true, swipeTabs: true, widget: 'dark', widgetClear: 40 };
type Ctx = {
  prefs: ThemePrefs;
  dark: boolean;
  /** Hareketler oynamaz: kullanıcı burada (`reduceMotion`) ya da telefonunun ayarında kapatmış */
  still: boolean;
  key: string;
  setTheme: (p: Partial<ThemePrefs>) => void;
};
const ThemeCtx = createContext<Ctx | null>(null);

/** Telefonun kendi ayarı: Android'de "Animasyonları kaldır", iPhone'da "Hareketi Azalt" */
function useSystemStill() {
  const [on, setOn] = useState(false);
  useEffect(() => {
    let alive = true;
    AccessibilityInfo.isReduceMotionEnabled().then((v) => { if (alive) setOn(v); }, () => undefined);
    const sub = AccessibilityInfo.addEventListener('reduceMotionChanged', setOn);
    return () => { alive = false; sub?.remove(); };
  }, []);
  return on;
}

/** iPhone'da durum ve adres çubuğunun rengi. Verilmezse her palette ve koyu temada manifest'teki Kiremit kâğıdında kalır */
function tintBrowserBar(color: string) {
  if (Platform.OS !== 'web' || typeof document === 'undefined') return;
  let meta = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]');
  if (!meta) {
    meta = document.createElement('meta');
    meta.name = 'theme-color';
    document.head.appendChild(meta);
  }
  meta.content = color;
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const system = useColorScheme();
  const [prefs, setPrefs, ready] = usePersisted<ThemePrefs>('theme:prefs', DEFAULTS);
  const dark = prefs.mode === 'dark' || (prefs.mode === 'system' && system === 'dark');
  const still = useSystemStill() || prefs.reduceMotion;
  const { font: pen, done } = useHeadFont(useI18n().lang);
  const font = prefs.plainHead ? null : pen;
  // Telefonun kendi yazı ayarı: uygulama açıkken değişirse yeni değer ekran kurulduktan sonra gelir, ekranlar yeniden kurulur
  const { fontScale: phone } = useWindowDimensions();
  // Renkleri ve yazı ölçeğini çizimden önce uygula; anahtar değişince ekranlar yeniden kurulur.
  const key = useMemo(() => {
    applyTheme(dark, prefs.palette);
    applyTextScale(prefs.text, prefs.arabic, phone);
    applyHeadFont(font);
    return `${dark ? 'dark' : 'light'}-${prefs.palette}-${prefs.text}-${prefs.arabic}-${phone}-${font?.family ?? 'sistem'}`;
  }, [dark, prefs.palette, prefs.text, prefs.arabic, phone, font]);
  applyMotion(still);
  useEffect(() => { SystemUI.setBackgroundColorAsync(C.bg).catch(() => undefined); tintBrowserBar(C.bg); }, [key]);
  // Telefonun kendi parçaları (uyarı penceresi, klavye, sistem düğmeleri) da uygulamada seçilen temada görünür
  useEffect(() => { if (ready && Platform.OS !== 'web') Appearance.setColorScheme(prefs.mode === 'system' ? 'unspecified' : prefs.mode); }, [ready, prefs.mode]);
  // Android'in açılış ekranı bir sonraki sefere bu paletle ve kiple açılır (modules/mataf-splash)
  useEffect(() => { if (ready) MatafSplash?.setSplash(prefs.palette, prefs.mode).catch(() => undefined); }, [ready, prefs.palette, prefs.mode]);

  // `C`'den değil `colorsFor`'dan: derleyici `C.x`'i sabit saydığı için palet değişince kökün zemini Kiremit'te kalıyordu
  const nav = useMemo(() => {
    const base = dark ? DarkTheme : DefaultTheme, c = colorsFor(dark, prefs.palette);
    return { ...base, dark, colors: { ...base.colors, primary: c.accent, background: c.bg, card: c.bg, text: c.ink, border: c.border, notification: c.closed } };
  }, [dark, prefs.palette]);

  const value = useMemo<Ctx>(() => ({ prefs, dark, still, key, setTheme: setPrefs }), [prefs, dark, still, key, setPrefs]);

  // Kayıtlı tema okunana ve (telefonda) başlık hattı yüklenene kadar, birkaç ms, açılış ekranı kalır
  if (!ready || (!done && Platform.OS !== 'web')) return null;
  return (
    <ThemeCtx.Provider value={value}>
      <NavThemeProvider value={nav}>
        <View style={{ flex: 1, backgroundColor: nav.colors.background }}>{children}</View>
      </NavThemeProvider>
    </ThemeCtx.Provider>
  );
}

/**
 * Ekran içeriğini tema/yazı ölçeği değişince yeniden kurar (yığın ve geçmiş korunur). Kâğıt ve cetvel burada, içeriğin
 * altında durur: ekranın kök kabına `backgroundColor` verme, kâğıdı örter.
 * Anahtar bir bileşene verilir, `C`'yi burada okuyan bir `View`'a değil: React Compiler `C.x`'i sabit sayıp saklar, renk
 * ancak yeni kurulan bileşende yeniden okunur (koyu temaya geçince zemin açık kalıyordu).
 */
export function ScreenRemount({ children }: { children: ReactNode }) {
  const { key } = useTheme();
  return <PaperView key={key}>{children}</PaperView>;
}

export function useTheme() {
  const c = useContext(ThemeCtx);
  if (!c) throw new Error('ThemeProvider eksik');
  return c;
}
