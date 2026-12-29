// Resmi kalemle çizilir gibi açar (0.29.0, proje sahibinin verdiği videodaki sırayla): altın uçlu yeşil kalem gidip gelerek
// mürekkep çizgilerini çeker, çekilir, ardından suluboya kâğıda yayılır. Yalnız yerel sürücüyle taşınan katmanlar oynar:
// her şerit, kendisi bir yana, içindeki resim öteki yana kayan bir penceredir. "Hareketleri azalt" açıksa çağıran taraf
// doğrudan `PenArt` çizer.
import { Image } from 'expo-image';
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Animated, Easing, Platform, StyleSheet, View } from 'react-native';
import Svg, { Circle, Defs, G, LinearGradient, Path, Stop } from 'react-native-svg';

import { C } from '@/constants/theme';

type Size = { w: number; h: number };
const fill = StyleSheet.absoluteFill;

/** Üst üste konan saydam resimler (zemin lekesi, çizim, gece boyası); `onLoad` hepsi gelince çağrılır */
export function PenArt({ w, h, layers, onLoad, onError }: Size & { layers: number[]; onLoad?: () => void; onError?: () => void }) {
  const came = useRef(0);
  const one = () => { came.current += 1; if (came.current === layers.length) onLoad?.(); };
  return (
    <View style={{ width: w, height: h }}>
      {layers.map((src, i) => <Image key={i} source={src} style={fill} contentFit="fill" accessible={false} onLoad={one} onError={onError} />)}
    </View>
  );
}

/** Kalemin çizim alanı: ucu (0, 0), gövdesi sağ üste uzanır, gölgesi sağa düşer */
const PEN = { x: -8, y: -132, w: 172, h: 142 };
/** Videodaki kalem: ince uzun, koyu yeşil, altın damarlı ve altın uçlu */
function Pen() {
  return (
    <Svg width={PEN.w} height={PEN.h} viewBox={`${PEN.x} ${PEN.y} ${PEN.w} ${PEN.h}`}>
      <Defs>
        <LinearGradient id="kalemGolge" gradientUnits="userSpaceOnUse" x1={0} y1={0} x2={158} y2={-24}>
          <Stop offset={0} stopColor="#2A2014" stopOpacity={0.2} /><Stop offset={0.45} stopColor="#2A2014" stopOpacity={0.085} /><Stop offset={1} stopColor="#2A2014" stopOpacity={0} />
        </LinearGradient>
        <LinearGradient id="kalemGovde" gradientUnits="userSpaceOnUse" x1={-6} y1={0} x2={6} y2={0}>
          <Stop offset={0} stopColor="#0E2C21" /><Stop offset={0.32} stopColor="#3D7F62" /><Stop offset={0.6} stopColor="#1C5540" /><Stop offset={1} stopColor="#0B231A" />
        </LinearGradient>
        <LinearGradient id="kalemAltin" gradientUnits="userSpaceOnUse" x1={-5} y1={0} x2={5} y2={0}>
          <Stop offset={0} stopColor="#8A5E17" /><Stop offset={0.35} stopColor="#F6DD94" /><Stop offset={0.7} stopColor="#CB9430" /><Stop offset={1} stopColor="#7C5212" />
        </LinearGradient>
      </Defs>
      {/* Yumuşak gölge: iç içe altı saydam leke */}
      <G fill="url(#kalemGolge)">
        {[0, 3.5, 7, 10.5, 14, 17.5].map((k) => <Path key={k} d={`M0 0C42 ${-11 + k * 0.18} 100 ${-28 + k * 0.6} 160 ${-46 + k}L160 ${-2 - k}C105 ${-4 - k * 0.55} 45 ${-1 - k * 0.18} 0 0Z`} />)}
      </G>
      <G transform="rotate(35)" stroke="#15120A" strokeWidth={0.5} strokeLinejoin="round">
        <Path d="M0 0C0.9 -5 3 -10 3.5 -15 3.8 -18 3.6 -20 3.3 -22H-3.3C-3.6 -20 -3.8 -18 -3.5 -15 -3 -10 -0.9 -5 0 0Z" fill="url(#kalemAltin)" />
        <Path d="M0 -2V-13" fill="none" /><Circle cx={0} cy={-14} r={0.9} fill="#15120A" />
        <Path d="M-3.3 -22H3.3L4.7 -37H-4.7Z" fill="#10271D" />
        <Path d="M-4.9 -37H4.9L5.1 -40.5H-5.1Z" fill="url(#kalemAltin)" />
        <Path d="M-5.1 -40.5H5.1C6.3 -66 6.2 -92 5.2 -117H-5.2C-6.2 -92 -6.3 -66 -5.1 -40.5Z" fill="url(#kalemGovde)" />
        <Path d="M-3.6 -47C-1 -52 2.6 -51 3.4 -58M-4.6 -63C-2 -60 0 -68 3.8 -66M-1 -72C1.4 -76 -3.6 -80 -0.4 -86M-4.8 -84C-3 -88 -4 -91 -2 -95M1.4 -90C4.4 -93 2 -99 4.4 -103M-4 -103C-1.6 -105 -1 -110 1.6 -113"
          fill="none" stroke="#E2BE66" strokeWidth={0.9} strokeLinecap="round" opacity={0.75} />
        <Path d="M-5.2 -117H5.2L5.1 -120H-5.1Z" fill="url(#kalemAltin)" />
        <Path d="M-5.1 -120H5.1C4.9 -130 4 -139 2.4 -144H-2.4C-4 -139 -4.9 -130 -5.1 -120Z" fill="url(#kalemGovde)" />
        <Path d="M-2.4 -144H2.4C2 -147 1 -148.5 0 -149 -1 -148.5 -2 -147 -2.4 -144Z" fill="url(#kalemAltin)" />
      </G>
    </Svg>
  );
}

// Resim telefonda uygulamanın içinde: yükleme bildirimi gelmezse beklenmez. Web'de ağdan iner: kalem boş kâğıda çizmesin,
// boya inmeden çizgiler silinmesin
const WEB = Platform.OS === 'web';
const GIVE_UP_MS = WEB ? 12000 : 700;
const INK_MS = 1600;
const PAINT_MS = 950;
const EXIT_MS = 420;
/** Kalemin gidiş gelişi (tek sayı: sağda biter); her geçiş ince şeritlere bölünür, şeritler kalemi farklı uzaklıktan izler, açılan kenar düz kesik durmaz */
const PASSES = 3;
const LAGS = [0.02, 0.1, 0.05, 0.12, 0, 0.08, 0.04, 0.11, 0.01, 0.07, 0.12, 0.03];
const STRIPS = LAGS.length;
const LEN = PASSES + 0.12;
const PER = STRIPS / PASSES;

/**
 * `sketch` resmin yalnız mürekkep çizgileri, `ground` koyu temadaki kâğıt lekesi, `layers` boyalı resim. Boya geç inerse
 * (zayıf ağ) çizgiler ekranda bekler. Bitince resim yerinde kalır, yeniden yüklenmez.
 */
export function PenDraw({ w, h, sketch, ground, layers, onDone, onError }: Size & { sketch: number; ground?: number; layers: number[]; onDone: () => void; onError?: () => void }) {
  const [t] = useState(() => new Animated.Value(0));
  const [away] = useState(() => new Animated.Value(0));
  const [paint] = useState(() => new Animated.Value(0));
  const [inkIn, setInkIn] = useState(false);
  const [paintIn, setPaintIn] = useState(false);
  const [lined, setLined] = useState(false);
  const [over, setOver] = useState(false);
  // Çizilirken konum gelir ya da saat ilerlerse üst bileşen yeni `onDone` verir: kalem baştan başlamasın
  const done = useRef(onDone);
  useEffect(() => { done.current = onDone; }, [onDone]);
  useEffect(() => { const id = setTimeout(() => { setInkIn(true); if (!WEB) setPaintIn(true); }, GIVE_UP_MS); return () => clearTimeout(id); }, []);
  // 1. Çizgiler yüklenince kalem çizer
  useEffect(() => {
    if (!inkIn || lined) return;
    const a = Animated.timing(t, { toValue: 1, duration: INK_MS, easing: Easing.linear, useNativeDriver: true });
    a.start(({ finished }) => { if (finished) setLined(true); });
    return () => a.stop();
  }, [inkIn, lined, t]);
  // 2. Kalem çekilir
  useEffect(() => {
    if (!lined) return;
    const a = Animated.timing(away, { toValue: 1, duration: EXIT_MS, easing: Easing.in(Easing.quad), useNativeDriver: true });
    a.start();
    return () => a.stop();
  }, [lined, away]);
  // 3. Boya kâğıda yayılır
  useEffect(() => {
    if (!lined || !paintIn) return;
    const a = Animated.timing(paint, { toValue: 1, duration: PAINT_MS, easing: Easing.inOut(Easing.quad), useNativeDriver: true });
    a.start(({ finished }) => { if (finished) { setOver(true); done.current(); } });
    return () => a.stop();
  }, [lined, paintIn, paint]);

  const edge = (i: number) => Math.round((h * i) / STRIPS); // tam sayı: şeritlerin arasında ince boşluk kalmasın
  const move = (i: number, from: number) => {
    const start = Math.floor(i / PER) + LAGS[i];
    return t.interpolate({ inputRange: [start / LEN, (start + 1) / LEN], outputRange: [from, 0], extrapolate: 'clamp' });
  };
  // Kalemin ucu çizilen kenarda, karalar gibi aşağı yukarı gider
  const STEPS = 8;
  const input: number[] = [], xs: number[] = [], ys: number[] = [];
  for (let p = 0; p < PASSES; p++) for (let j = 0; j < STEPS; j++) {
    const k = j / STEPS;
    input.push((p + k) / LEN);
    xs.push(p % 2 ? w * (1 - k) : w * k);
    ys.push((h / PASSES) * (p + (j % 2 ? 0.2 : 0.82)));
  }
  input.push(PASSES / LEN, 1); xs.push(w, w); ys.push(h * 0.95, h * 0.95);
  return (
    // Çizim her dilde soldan başlar; `left` sağdan sola düzende yer değiştirmesin
    <View style={{ width: w, height: h, direction: 'ltr' }} pointerEvents="none">
      {ground !== undefined && (
        <Animated.View style={[fill, { opacity: t.interpolate({ inputRange: [0, 0.1], outputRange: [0, 1], extrapolate: 'clamp' }) }]}>
          <PenArt w={w} h={h} layers={[ground]} />
        </Animated.View>
      )}
      {!over && (
        <Animated.View style={[fill, { opacity: paint.interpolate({ inputRange: [0, 0.6, 1], outputRange: [1, 1, 0] }) }]}>
          {LAGS.map((_, i) => {
            const side = Math.floor(i / PER) % 2 ? 1 : -1;
            return (
              <Animated.View key={i} style={{ position: 'absolute', left: 0, top: edge(i), width: w, height: edge(i + 1) - edge(i), overflow: 'hidden', transform: [{ translateX: move(i, side * w) }] }}>
                <Animated.View style={{ position: 'absolute', left: 0, top: -edge(i), transform: [{ translateX: move(i, -side * w) }] }}>
                  <PenArt w={w} h={h} layers={[sketch]} onLoad={i ? undefined : () => setInkIn(true)} onError={i ? undefined : () => setLined(true)} />
                </Animated.View>
              </Animated.View>
            );
          })}
        </Animated.View>
      )}
      <Animated.View style={[fill, { opacity: paint }]}>
        <PenArt w={w} h={h} layers={layers} onLoad={() => setPaintIn(true)} onError={onError} />
      </Animated.View>
      {!over && (
        <Animated.View style={[fill, { opacity: away.interpolate({ inputRange: [0, 1], outputRange: [1, 0] }), transform: [{ translateX: away.interpolate({ inputRange: [0, 1], outputRange: [0, 60] }) }, { translateY: away.interpolate({ inputRange: [0, 1], outputRange: [0, 50] }) }] }]}>
          <Animated.View style={{ position: 'absolute', left: PEN.x, top: PEN.y,
            opacity: t.interpolate({ inputRange: [0, 0.03], outputRange: [0, 1], extrapolate: 'clamp' }),
            transform: [{ translateX: t.interpolate({ inputRange: input, outputRange: xs }) }, { translateY: t.interpolate({ inputRange: input, outputRange: ys }) }] }}>
            <Pen />
          </Animated.View>
        </Animated.View>
      )}
    </View>
  );
}

/** Minyatür çerçevesi: lacivert tel, altın cetvel, kırmızı tel. Fotoğraf ve resimli gökyüzü bunun içinde durur. */
export function GoldFrame({ w, h, ratio, children }: { /** Verilmezse kabın eni */ w?: number; h?: number; /** Boy yerine en/boy oranı */ ratio?: number; children: ReactNode }) {
  return (
    <View style={{ width: w, height: h, aspectRatio: ratio, borderWidth: 1, borderColor: C.navy, padding: 1, backgroundColor: C.card }}>
      <View style={{ flex: 1, borderWidth: 3, borderColor: C.rule }}>
        <View style={{ flex: 1, borderWidth: 1, borderColor: C.rubric, overflow: 'hidden' }}>{children}</View>
      </View>
    </View>
  );
}
