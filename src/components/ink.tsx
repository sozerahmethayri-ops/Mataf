// Kalem çizimi parçaları (0.29.0, proje sahibinin isteği): kâğıt dokusu, altın cetvel, elle çizilmiş kutu ve düğme, seçili
// öğenin fosforlu lekesi ve yeşil halkası, tezhip rozeti, tik, ayırıcı çizgi. Çizgiler services/ink.ts'te üretilir.
// Kutu ve düğme: `View` ve `Pressable` yerine `InkView` ve `InkPressable`. Aynı stil verilir; zemin, kenar ve köşe
// (backgroundColor, borderWidth, borderColor, borderRadius) düz çizilmez, mürekkeple boyanır. Gölge yerine kâğıdın altına
// düşen ince bir leke gelir. Uzun listede satır başına bir kutu çizme; satır ayırıcısı `InkLine`.
import { memo, useEffect, useId, useState, type ReactNode } from 'react';
import { Animated, Easing, Image, Platform, Pressable, StyleSheet, Text, View, type LayoutChangeEvent, type PressableProps, type StyleProp, type ViewProps, type ViewStyle } from 'react-native';
import Svg, { Circle, G, Path } from 'react-native-svg';

import { C, hs, isDark, isStill, mix } from '@/constants/theme';
import { useLayoutRtl } from '@/i18n';
import { CROSS, LINES, TICK, framePath, hash, markPath, rectPoints, ringPath, rng, roughPath, smooth, washPath } from '@/services/ink';

const fill = StyleSheet.absoluteFill;
/** Süs çizimi: dokunuşu geçirir, ekran okuyucuya görünmez */
const decor = { pointerEvents: 'none', 'aria-hidden': true, accessible: false, importantForAccessibility: 'no-hide-descendants' } as const;
/** Web'de konumlu öğe, konumsuz kardeşinin (ör. simgenin <svg>'si) üstüne çizilir: zemin çizimleri alta alınır */
const under: ViewStyle | null = Platform.OS === 'web' ? { zIndex: -1 } : null;

const PAPER = { light: require('../../assets/ink/paper-light.webp'), dark: require('../../assets/ink/paper-dark.webp') };
const GOLD = require('../../assets/ink/altin.webp');

/** Ekranın kâğıdı: `C.bg` üstüne yarı saydam leke ve kenar koyulaşması; doku siyah ve beyazdır, paletin tonunu değiştirmez */
export function Paper() {
  return <Image source={isDark() ? PAPER.dark : PAPER.light} style={[fill, { width: '100%', height: '100%' }]} resizeMode="stretch" fadeDuration={0} {...decor} />;
}

/** Yazma eserlerdeki cetvel: sayfanın iki yanında ince koyu tel, varak parıltılı altın şerit, ince renkli tel. İçerik üstünden geçer. */
export function EdgeRules() {
  const dark = isDark();
  const rim = mix(C.rule, '#3A2608', dark ? 0.7 : 0.5);
  const band = (side: 'start' | 'end') => (
    <View key={side} style={{ position: 'absolute', top: 0, bottom: 0, [side]: 3, width: 8, flexDirection: side === 'start' ? 'row' : 'row-reverse', opacity: dark ? 0.8 : 1 }}>
      <View style={{ width: 0.75, backgroundColor: C.navy }} />
      <View style={{ width: 1.5 }} />
      <View style={{ width: 3.25, overflow: 'hidden', backgroundColor: C.rule, borderStartWidth: StyleSheet.hairlineWidth, borderEndWidth: StyleSheet.hairlineWidth, borderColor: rim }}>
        <Image source={GOLD} style={{ width: '100%', height: '100%' }} resizeMode="stretch" fadeDuration={0} />
      </View>
      <View style={{ width: 1.5 }} />
      <View style={{ width: 0.75, backgroundColor: C.rubric }} />
    </View>
  );
  return <View style={fill} {...decor}>{band('start')}{band('end')}</View>;
}

/** Kendi başına açılan tam ekran pencere için kâğıt zemin (ekranların kâğıdı ScreenRemount'tadır) */
export function PaperView({ children, style, ...rest }: ViewProps) {
  return (
    <View {...rest} style={[{ flex: 1, backgroundColor: C.bg }, style]}>
      <Paper />
      <EdgeRules />
      {children}
    </View>
  );
}

// ── Kutu ──

type Paint = {
  /** Köşe yarıçapı */
  r: number;
  fill?: string;
  line?: string;
  /** Çizgi kalınlığı */
  lw: number;
  /** Haritanın üstünde duran öğe: altına kâğıt gölgesi düşer */
  lift?: boolean;
  /** Alttan çıkan pencere: yalnız üst kenarı çizilir */
  panel?: boolean;
};
type Box = { w: number; h: number };
type InkProps = {
  /** Çizgi rengi; `false` çizgisiz. Verilmezse stildeki kenar rengi, o da yoksa dolgunun kenarda biriken koyu tonu */
  line?: string | false;
};

const PAINT_KEYS = ['backgroundColor', 'borderColor', 'borderWidth', 'borderRadius', 'borderTopLeftRadius', 'borderTopRightRadius', 'borderTopStartRadius', 'borderTopEndRadius',
  'shadowColor', 'shadowOpacity', 'shadowRadius', 'shadowOffset', 'elevation'] as const;

/** Stili yerleşim ve boya diye ayırır */
function split(style: StyleProp<ViewStyle>, own?: string | false): { layout: ViewStyle; paint: Paint; plain: ViewStyle } {
  const s = { ...StyleSheet.flatten(style) } as ViewStyle;
  const bg = typeof s.backgroundColor === 'string' && s.backgroundColor !== 'transparent' ? s.backgroundColor : undefined;
  const bw = typeof s.borderWidth === 'number' ? s.borderWidth : 0;
  const edge = bw > 0 && typeof s.borderColor === 'string' ? s.borderColor : undefined;
  const top = s.borderTopLeftRadius ?? s.borderTopStartRadius;
  const r = typeof s.borderRadius === 'number' ? s.borderRadius : typeof top === 'number' ? top : 0;
  const calm = bg === C.bg || bg === C.card || bg === C.surface;
  const line = own === false ? undefined
    : own ?? (edge === C.border || edge === C.borderStrong ? C.lineSoft : edge ?? (!bg ? undefined : calm ? C.lineSoft : /^#[0-9a-f]{6}$/i.test(bg) ? mix(bg, C.line, 0.42) : undefined));
  const paint: Paint = {
    r,
    // Zeminle aynı ya da kum renkli kutular kart kâğıdına döner; yalnız kenarı verilen kutu da kâğıtla dolar
    fill: calm || (!bg && edge) ? C.card : bg,
    line,
    lw: bw >= 1.5 ? 1.9 : 1.25,
    lift: typeof s.elevation === 'number' && s.elevation > 1,
    panel: typeof top === 'number',
  };
  const plain: ViewStyle = { backgroundColor: paint.fill, borderRadius: s.borderRadius, borderTopStartRadius: top, borderTopEndRadius: top };
  const layout = { ...s };
  for (const k of PAINT_KEYS) delete layout[k];
  // İçeriği köşede kesen kutu (fotoğraf, harita) köşesini korur
  if (s.overflow === 'hidden') layout.borderRadius = s.borderRadius;
  return { layout, paint, plain };
}

/** Web'de ölçü yalnız kutunun iç genişliği değişince yenilenir: seçilen öğede dolgu ile eksi kenar boşluğunu birlikte değiştirme, çerçeve eski boyda kalır */
function useBox(onLayout?: ((e: LayoutChangeEvent) => void) | null) {
  const [box, setBox] = useState<Box | null>(null);
  const measure = (e: LayoutChangeEvent) => {
    const { width: w, height: h } = e.nativeEvent.layout;
    setBox((b) => (b && Math.abs(b.w - w) < 0.6 && Math.abs(b.h - h) < 0.6 ? b : { w, h }));
    onLayout?.(e);
  };
  return [box, measure] as const;
}
const useSeed = () => hash(useId()) % 9973;

/** Yüksek kutuda çizgi dört dar şerit hâlinde çizilir: tek parça olsa Android bütün kutu boyunda bir resim ayırır */
const TALL = 110;
/** Kutunun boyası (altta): gölge ve dolgu. `frame`: alçak kutuda mürekkep çizgisi de aynı resimde (düğme başına tek <Svg>) */
const InkFill = memo(function InkFill({ w, h, seed, r, fill: bg, line, lw, lift, panel, frame }: Box & Paint & { seed: number; frame?: boolean }) {
  if (w < 4 || h < 4) return null;
  if (panel) return bg ? <PanelTop w={w} h={h} r={r} seed={seed} color={bg} line={line ?? C.line} /> : null;
  if (h > TALL) {
    return bg ? (
      <View style={[fill, under]} {...decor}>
        {lift && <View style={{ position: 'absolute', top: 5, bottom: -2, start: 3.5, end: 0.5, borderRadius: r, backgroundColor: '#2A1A08', opacity: isDark() ? 0.5 : 0.16 }} />}
        <View style={{ position: 'absolute', top: 2, bottom: 2, start: 2, end: 2, borderRadius: r, backgroundColor: bg }} />
      </View>
    ) : null;
  }
  const edge = frame ? line : undefined;
  if (!bg && !edge) return null;
  const wash = bg ? washPath(w, h, r, seed, line ? 2 : 1) : '';
  return (
    <View style={[fill, under]} {...decor}>
      <Svg width={w} height={h} style={{ overflow: 'visible' }}>
        {lift && !!bg && <Path d={wash} fill="#2A1A08" opacity={isDark() ? 0.5 : 0.16} transform="translate(1.5 3)" />}
        {!!bg && <Path d={wash} fill={bg} />}
        {!!edge && <Path d={framePath(w, h, r, seed, lw)} fill={edge} />}
      </Svg>
    </View>
  );
});
/** Kutunun mürekkep çizgisi: yüksek kutuda ve içeriği köşede kesen kutuda (`over`: çizgi içeriğin üstünde) */
const InkFrame = memo(function InkFrame({ w, h, seed, r, line, lw, over }: Box & Paint & { seed: number; over?: boolean }) {
  if (!line || w < 4 || h < 4) return null;
  const d = framePath(w, h, r, seed, lw);
  const z = over ? null : under;
  if (h <= TALL) return <View style={[fill, z]} {...decor}><Svg width={w} height={h}><Path d={d} fill={line} /></Svg></View>;
  const t = Math.min(Math.ceil(r) + 8, Math.floor(h / 2)), m = 8;
  const part = (x: number, y: number, pw: number, ph: number) => (
    <Svg key={`${x}-${y}`} width={pw} height={ph} viewBox={`${x} ${y} ${pw} ${ph}`} style={{ position: 'absolute', left: x, top: y, overflow: 'hidden' }}><Path d={d} fill={line} /></Svg>
  );
  // `left` sağdan sola düzende yer değiştirmesin
  return <View style={[fill, { direction: 'ltr' }, z]} {...decor}>{part(0, 0, w, t)}{part(0, h - t, w, t)}{part(0, t, m, h - 2 * t)}{part(w - m, t, m, h - 2 * t)}</View>;
});
/** Alttan çıkan pencerenin zemini: üst kenarı kalemle çizilmiş kâğıt */
function PanelTop({ w, h, r, seed, color, line }: Box & { r: number; seed: number; color: string; line: string }) {
  const t = Math.ceil(r) + 10;
  const top = smooth(rectPoints(w + 8, h + 60, r, seed, { amp: 0.9, inset: 3 }), true);
  return (
    <View style={[fill, under]} {...decor}>
      <View style={{ position: 'absolute', top: t - 1, bottom: 0, start: 0, end: 0, backgroundColor: color }} />
      <Svg width={w} height={t} viewBox={`4 0 ${w} ${t}`} style={{ position: 'absolute', top: 0, start: 0, overflow: 'hidden' }}>
        <Path d={top} fill={color} />
        <Path d={framePath(w + 8, h + 60, r, seed, 1.6)} fill={line} />
      </Svg>
    </View>
  );
}

/** Mürekkeple çizilmiş kutu (`View` yerine): zemin, kenar ve köşe stilden okunur */
export function InkView({ style, children, onLayout, line, ...rest }: ViewProps & InkProps) {
  const [box, measure] = useBox(onLayout);
  const seed = useSeed();
  const { layout, paint, plain } = split(style, line);
  const over = layout.overflow === 'hidden';
  return (
    <View {...rest} style={box ? layout : [layout, plain]} onLayout={measure}>
      {box && <InkFill {...box} {...paint} seed={seed} frame={!over} />}
      {box && !over && !paint.panel && box.h > TALL && <InkFrame {...box} {...paint} seed={seed} />}
      {children}
      {box && over && !paint.panel && <InkFrame {...box} {...paint} seed={seed} over />}
    </View>
  );
}

/** Mürekkeple çizilmiş düğme (`Pressable` yerine) */
export function InkPressable({ style, children, onLayout, line, ...rest }: Omit<PressableProps, 'children'> & InkProps & { children?: ReactNode }) {
  const [box, measure] = useBox(onLayout);
  const seed = useSeed();
  const at = (pressed: boolean) => split(typeof style === 'function' ? style({ pressed }) : style, line);
  const { paint, plain, layout } = at(false);
  const over = layout.overflow === 'hidden';
  return (
    <Pressable {...rest} onLayout={measure} style={({ pressed }) => (box ? at(pressed).layout : [at(pressed).layout, plain])}>
      {box && <InkFill {...box} {...paint} seed={seed} frame={!over} />}
      {box && !over && box.h > TALL && <InkFrame {...box} {...paint} seed={seed} />}
      {children}
      {box && over && <InkFrame {...box} {...paint} seed={seed} over />}
    </Pressable>
  );
}

/** Leke ve halka öğenin kutusundan bu kadar taşabilir (px) */
const SPILL = 6;
/**
 * Seçili öğe: fosforlu leke ve çevresinde kalemle çizilmiş halka. Öğenin ilk çocuğu olarak konur, öğeyi doldurur;
 * üstündeki yazı `C.ink`. Belirirken kalem geçiyormuş gibi okuma yönünde açılır (yerel sürücü: şerit bir yana, içi öteki yana).
 */
export function InkMark({ ring = true, color = C.mark, out = 0 }: { ring?: boolean; color?: string; /** Öğenin iki yanından taşma (px): dar hücrede halka yazıya değmesin */ out?: number }) {
  const [box, measure] = useBox();
  const seed = useSeed();
  const rtl = useLayoutRtl();
  const [t] = useState(() => new Animated.Value(isStill() ? 1 : 0));
  const ready = !!box;
  useEffect(() => {
    if (!ready || isStill()) return;
    const a = Animated.timing(t, { toValue: 1, duration: 260, easing: Easing.out(Easing.quad), useNativeDriver: true });
    a.start();
    return () => a.stop();
  }, [ready, t]);
  const w = (box?.w ?? 0) + 2 * SPILL, h = (box?.h ?? 0) + 2 * SPILL;
  const slide = (from: number) => ({ transform: [{ translateX: t.interpolate({ inputRange: [0, 1], outputRange: [from, 0] }) }] });
  return (
    <View style={[fill, under, out ? { left: -out, right: -out } : null]} onLayout={measure} {...decor}>
      {box && box.w > 6 && (
        <Animated.View style={[{ position: 'absolute', left: -SPILL, top: -SPILL, width: w, height: h, overflow: 'hidden' }, slide(rtl ? w : -w)]}>
          <Animated.View style={slide(rtl ? -w : w)}>
            <Svg width={w} height={h} viewBox={`${-SPILL} ${-SPILL} ${w} ${h}`}>
              <Path d={markPath(box.w, box.h, seed)} fill={color} />
              {ring && <Path d={ringPath(box.w, box.h, seed)} fill={C.ring} />}
            </Svg>
          </Animated.View>
        </Animated.View>
      )}
    </View>
  );
}

// ── Süsler ──

/** Liste satırları arasındaki ince kalem çizgisi (yalnız yana esner, ölçü istemez) */
export const InkLine = memo(function InkLine({ color, style, at }: { color?: string; style?: StyleProp<ViewStyle>; /** Satırın alt ya da üst kenarına yapışır (yer kaplamaz) */ at?: 'top' | 'bottom' }) {
  const i = useSeed() % LINES.length;
  return (
    <View style={[{ height: 4 }, at && { position: 'absolute', start: 0, end: 0, [at]: -2 }, style]} {...decor}>
      <Svg width="100%" height="4" viewBox="0 0 300 4" preserveAspectRatio="none"><Path d={LINES[i]} fill={color ?? C.lineSoft} /></Svg>
    </View>
  );
});

const DIAMOND = roughPath('M6 1 11 6 6 11 1 6Z', 0.35, 3);
function Diamond({ size = 9, color = C.rule }: { size?: number; color?: string }) {
  return <Svg width={size} height={size} viewBox="0 0 12 12"><Path d={DIAMOND} fill={color} stroke={C.line} strokeWidth={0.9} strokeLinejoin="round" /></Svg>;
}
/** Altın çizgi ve altında ince mürekkep teli; ikisi de cetvelle çekilmiş gibi düz */
const GoldLine = () => (
  <View style={{ flex: 1, gap: 1.5 }}>
    <View style={{ height: 1.6, backgroundColor: C.rule }} />
    <View style={{ height: 0.8, backgroundColor: C.line, opacity: 0.75 }} />
  </View>
);
/** Bölüm ayırıcısı: uçları baklavalı altın cetvel; `children` ortadaki rozet */
export function InkRule({ children, style }: { children?: ReactNode; style?: StyleProp<ViewStyle> }) {
  return (
    <View style={[{ flexDirection: 'row', alignItems: 'center', gap: 3 }, style]} {...(children ? null : decor)}>
      <Diamond /><GoldLine /><Diamond />
      {children ? <>{children}<Diamond /><GoldLine /><Diamond /></> : null}
    </View>
  );
}

/** Ekranı boydan boya kaplayan haritanın ve sahnenin üst ve alt kenarı: sayfanın yanlarındaki cetvelin yatayı. Son çocuk olarak konur. */
export function GoldEdges() {
  return (
    <View style={fill} {...decor}>
      {(['top', 'bottom'] as const).map((at) => (
        <View key={at} style={{ position: 'absolute', start: 0, end: 0, [at]: 0, flexDirection: at === 'top' ? 'column' : 'column-reverse', backgroundColor: C.bg }}>
          <View style={{ height: 1, backgroundColor: C.navy }} />
          <View style={{ height: 1 }} />
          <View style={{ height: 2.5, backgroundColor: C.rule }} />
          <View style={{ height: 1, backgroundColor: C.rubric }} />
        </View>
      ))}
    </View>
  );
}

const PETALS = (() => {
  let d = '';
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2, b = ((i + 1) / 12) * Math.PI * 2;
    if (!i) d = `M${28 + 18.4 * Math.cos(a)} ${28 + 18.4 * Math.sin(a)}`;
    d += `A5.4 5.4 0 0 1 ${28 + 18.4 * Math.cos(b)} ${28 + 18.4 * Math.sin(b)}`;
  }
  return roughPath(`${d}Z`, 0.35, 7);
})();
const RAYS = (() => {
  let d = '';
  for (let i = 0; i < 12; i++) {
    const a = ((i + 0.5) / 12) * Math.PI * 2;
    d += `M${28 + 24.4 * Math.cos(a)} ${28 + 24.4 * Math.sin(a)}L${28 + 27.4 * Math.cos(a)} ${28 + 27.4 * Math.sin(a)}`;
  }
  return roughPath(d, 0.3, 4);
})();
/** Tezhip rozeti: altın gül, lacivert halka, içinde kırmızı mürekkeple sayı (adım, sûre, şavt) ya da işaret */
export const Medal = memo(function Medal({ label, size = 40, children, color }: { label?: string; size?: number; children?: ReactNode; color?: string }) {
  const n = label?.length ?? 1;
  return (
    <View style={{ width: size, height: size, alignItems: 'center', justifyContent: 'center' }}>
      <View style={[fill, under]} {...decor}><Svg width={size} height={size} viewBox="0 0 56 56">
        <Path d={RAYS} stroke={C.line} strokeWidth={0.8} strokeLinecap="round" />
        <Path d={PETALS} fill={C.rule} stroke={C.line} strokeWidth={1.1} strokeLinejoin="round" />
        <Circle cx={28} cy={28} r={16.4} fill={C.card} stroke={C.navy} strokeWidth={2.6} />
      </Svg></View>
      {label !== undefined && <Text allowFontScaling={false} style={[hs(1), { fontSize: size * (n > 2 ? 0.27 : n > 1 ? 0.36 : 0.42), lineHeight: size * 0.62, color: color ?? C.accent, textAlign: 'center' }]}>{label}</Text>}
      {children}
    </View>
  );
});

const LOBES = (() => {
  const n = 36, R = 138, k = (Math.PI * 2) / n, r = 2 * R * Math.sin(k / 2) * 0.62;
  let d = `M${150 + R} 150`;
  for (let i = 1; i <= n; i++) d += `A${r} ${r} 0 0 1 ${150 + R * Math.cos(i * k)} ${150 + R * Math.sin(i * k)}`;
  return { petals: roughPath(`${d}Z`, 0.5, 5), wire: roughPath(ellipse(131), 0.6, 9), thread: roughPath(ellipse(126), 0.5, 4) };
})();
function ellipse(r: number) { return `M${150 - r} 150A${r} ${r} 0 1 1 ${150 + r} 150A${r} ${r} 0 1 1 ${150 - r} 150Z`; }
/** Büyük tezhip halkası (300 birim): dilimli altın kenar, lacivert ve kırmızı tel, içi kâğıt. Kıble pusulası ve zikirmatik */
export const Rosette = memo(function Rosette() {
  return (
    <G>
      <Path d={LOBES.petals} fill={C.rule} stroke={C.line} strokeWidth={1.3} strokeLinejoin="round" />
      <Path d={LOBES.wire} fill={C.card} stroke={C.navy} strokeWidth={3} />
      <Path d={LOBES.thread} fill="none" stroke={C.rubric} strokeWidth={0.9} />
    </G>
  );
});

/** Yeşil kalem tiki */
export const Tick = memo(function Tick({ size = 20, color }: { size?: number; color?: string }) {
  return <Svg width={size} height={size} viewBox="0 0 24 24" {...decor}><Path d={TICK} fill={color ?? C.ring} /></Svg>;
});
/** Kalemle atılmış çarpı */
export const Cross = memo(function Cross({ size = 20, color }: { size?: number; color?: string }) {
  return <Svg width={size} height={size} viewBox="0 0 24 24" {...decor}><Path d={CROSS} fill={color ?? C.closed} /></Svg>;
});

/** İlerleme çubuğu: kalemle çizilmiş oluk, içinde fosforlu ya da boyalı dolgu */
export function InkBar({ value, height = 12, color, label, style }: { /** 0–1 */ value: number; height?: number; color?: string; /** Ekran okuyucu için */ label?: string; style?: StyleProp<ViewStyle> }) {
  const [box, measure] = useBox();
  const seed = useSeed();
  const rtl = useLayoutRtl();
  const v = Math.max(0, Math.min(1, value));
  const fw = box ? Math.max(height, (box.w - 4) * v) : 0;
  return (
    <View style={[{ height, transform: rtl ? [{ scaleX: -1 }] : undefined }, style]} onLayout={measure} {...(label ? { accessible: true, accessibilityLabel: label } : decor)}>
      {box && box.w > 8 && (
        <Svg width={box.w} height={height}>
          <Path d={washPath(box.w, height, height / 2, seed)} fill={C.card} />
          {v > 0 && <G transform="translate(2 1.5)"><Path d={markPath(fw, height - 3, seed, height / 2)} fill={color ?? C.fill} /></G>}
          <Path d={framePath(box.w, height, height / 2, seed, 1.1)} fill={C.line} />
        </Svg>
      )}
    </View>
  );
}

const SW = { w: 54, h: 32 };
const KNOB = (on: boolean) => smooth(rectPoints(22, 22, 11, on ? 5 : 8, { amp: 0.7, inset: 0.8 }), true);
/** Aç/kapat anahtarı: açıkken yeşil boya ve tik. Yalnız görüntü; dokunuşu satır karşılar */
export function InkSwitch({ on }: { on: boolean }) {
  const rtl = useLayoutRtl();
  const x = on ? SW.w - 27 : 5;
  return (
    <Svg width={SW.w} height={SW.h} style={rtl ? { transform: [{ scaleX: -1 }] } : undefined} {...decor}>
      <Path d={washPath(SW.w, SW.h, 16, 11)} fill={on ? C.ring : C.surface} />
      <Path d={framePath(SW.w, SW.h, 16, 11, 1.4)} fill={on ? mix(C.ring, isDark() ? '#FFFFFF' : '#000000', 0.25) : C.line} opacity={on ? 1 : 0.75} />
      <G transform={`translate(${x} 5)`}>
        <Path d={KNOB(on)} fill={C.card} stroke={C.line} strokeWidth={1.1} />
        {on && <G transform={rtl ? 'translate(18.5 4) scale(-0.6 0.6)' : 'translate(4 4) scale(0.6)'}><Path d={TICK} fill={C.ring} /></G>}
      </G>
    </Svg>
  );
}

const ROUND = [3, 8, 14, 21].map((s) => ({ ring: framePath(40, 40, 20, s, 1.9), wash: markPath(33, 33, s, 16) }));
/** İşaret kutusu: kalemle çizilmiş halka; işaretlenince fosforlu leke ve taşan yeşil tik */
export const InkCheck = memo(function InkCheck({ on, size = 26 }: { on: boolean; size?: number }) {
  const v = ROUND[useSeed() % ROUND.length];
  return (
    <Svg width={size} height={size} viewBox="0 0 40 40" {...decor}>
      {on && <G transform="translate(3.5 3.5)"><Path d={v.wash} fill={C.mark} /></G>}
      <Path d={v.ring} fill={on ? C.ring : C.line} opacity={on ? 1 : 0.7} />
      {on && <G transform="translate(7.5 4.5) scale(1.2)"><Path d={TICK} fill={C.ring} /></G>}
    </Svg>
  );
});

/** Suluboya lekesi: resmin ya da simgenin altındaki düzensiz boya */
export const blot = (w: number, h: number, seed: number) => {
  const rnd = rng(seed);
  const k = 14;
  return smooth(Array.from({ length: k }, (_, i) => {
    const a = (i / k) * Math.PI * 2;
    const q = 0.8 + rnd() * 0.2;
    return [w / 2 + (w / 2) * q * Math.cos(a), h / 2 + (h / 2) * q * Math.sin(a)] as const;
  }), true);
};

