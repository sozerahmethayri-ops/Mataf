// Resmi kalemle çizilir gibi açar (0.29.0, proje sahibinin verdiği videodaki gibi): altın uçlu yeşil kalem soldan sağa,
// sağdan sola üç geçişte resmi boyar, sonra çekilir. Yalnız yerel sürücüyle taşınan katmanlar oynar: her geçiş, kendisi
// bir yana, içindeki resim öteki yana kayan bir şerittir. "Hareketleri azalt" açıksa çağıran taraf doğrudan `PenArt` çizer.
import { Image } from 'expo-image';
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Animated, Easing, Platform, StyleSheet, View } from 'react-native';
import Svg, { Circle, G, Path } from 'react-native-svg';

import { C } from '@/constants/theme';

type Size = { w: number; h: number };
const fill = StyleSheet.absoluteFill;

/** Üst üste konan saydam resimler (zemin lekesi, çizim, gece boyası) */
export function PenArt({ w, h, layers, onLoad, onError }: Size & { layers: number[]; onLoad?: () => void; onError?: () => void }) {
  return (
    <View style={{ width: w, height: h }}>
      {layers.map((src, i) => <Image key={i} source={src} style={fill} contentFit="fill" accessible={false} onLoad={i === layers.length - 1 ? onLoad : undefined} onError={onError} />)}
    </View>
  );
}

const PEN = 116;
/** Videodaki kalem: ucu sol altta (çizimin 4, 116 noktası), gövdesi sağ üste uzanır */
function Pen() {
  return (
    <Svg width={PEN} height={PEN} viewBox="0 0 120 120">
      <G transform="translate(9 118) rotate(45)" opacity={0.16}><Path d="M-5 -20L5 -20 8 -140 -8 -140Z" fill="#2A1A08" /></G>
      <G transform="translate(4 116) rotate(45)" stroke="#16100A" strokeWidth={0.9} strokeLinejoin="round">
        <Path d="M0 0C1.6 -7 5 -13 5.8 -20 6.2 -25 5.4 -28 4.6 -31H-4.6C-5.4 -28 -6.2 -25 -5.8 -20 -5 -13 -1.6 -7 0 0Z" fill="#DDA63A" />
        <Path d="M0 -3V-18" fill="none" />
        <Circle cx={0} cy={-19.5} r={1.5} fill="#16100A" />
        <Path d="M-4.6 -31H4.6L6.2 -46H-6.2Z" fill="#14281F" />
        <Path d="M-6.6 -46H6.6V-50.5H-6.6Z" fill="#DDA63A" />
        <Path d="M-6.6 -50.5H6.6C8.4 -78 8.6 -100 7.6 -126H-7.6C-8.6 -100 -8.4 -78 -6.6 -50.5Z" fill="#17523B" />
        <Path d="M-4.4 -54C-5.8 -80 -5.8 -100 -5 -123H-2.8C-3.6 -100 -3.4 -80 -2.4 -54Z" fill="#6FA88A" stroke="none" opacity={0.65} />
        <Path d="M-7.6 -126H7.6V-130H-7.6Z" fill="#DDA63A" />
        <Path d="M-7.4 -130H7.4C7 -140 4 -145 0 -146 -4 -145 -7 -140 -7.4 -130Z" fill="#17523B" />
      </G>
    </Svg>
  );
}

// Resim telefonda uygulamanın içinde: yükleme bildirimi gelmezse beklenmez. Web'de ağdan iner: kalem boş kâğıda çizmesin
const GIVE_UP_MS = Platform.OS === 'web' ? 12000 : 700;
const PASSES = 3;
const PASS_MS = 430;
const EXIT_MS = 420;
/** Zaman çizelgesinde boyamanın bittiği an (0–1) */
const END = (PASSES * PASS_MS) / (PASSES * PASS_MS + EXIT_MS);
const at = (pass: number) => (END * pass) / PASSES;

export function PenDraw({ w, h, layers, onDone, onError }: Size & { layers: number[]; onDone: () => void; onError?: () => void }) {
  const [t] = useState(() => new Animated.Value(0));
  const [go, setGo] = useState(false);
  // Çizilirken konum gelir ya da saat ilerlerse üst bileşen yeni `onDone` verir: kalem baştan başlamasın
  const done = useRef(onDone);
  useEffect(() => { done.current = onDone; }, [onDone]);
  // Resim yüklenince başlar
  useEffect(() => { const id = setTimeout(() => setGo(true), GIVE_UP_MS); return () => clearTimeout(id); }, []);
  useEffect(() => {
    if (!go) return;
    const a = Animated.timing(t, { toValue: 1, duration: PASSES * PASS_MS + EXIT_MS, easing: Easing.linear, useNativeDriver: true });
    a.start(({ finished }) => { if (finished) done.current(); });
    return () => a.stop();
  }, [go, t]);

  const band = h / PASSES;
  const move = (pass: number, from: number) => t.interpolate({ inputRange: [at(pass), at(pass + 1)], outputRange: [from, 0], extrapolate: 'clamp' });
  // Kalemin ucu şeridin açılan kenarında, karalar gibi aşağı yukarı gider; sonunda sağ alttan çekilir
  const STEPS = 6;
  const input: number[] = [], xs: number[] = [], ys: number[] = [];
  for (let p = 0; p < PASSES; p++) for (let j = 0; j < STEPS; j++) {
    const k = j / STEPS;
    input.push(at(p) + (at(p + 1) - at(p)) * k);
    xs.push(p % 2 ? w * (1 - k) : w * k);
    ys.push(band * (p + (j % 2 ? 0.18 : 0.8)));
  }
  input.push(END, 1); xs.push(w, w + 60); ys.push(h * 0.94, h + 50);
  return (
    // Çizim her dilde soldan başlar; `left` sağdan sola düzende yer değiştirmesin
    <View style={{ width: w, height: h, direction: 'ltr' }} pointerEvents="none">
      {Array.from({ length: PASSES }, (_, i) => {
        const side = i % 2 ? 1 : -1;
        return (
          <Animated.View key={i} style={{ position: 'absolute', left: 0, top: i * band, width: w, height: band + (i < PASSES - 1 ? 0.5 : 0), overflow: 'hidden', transform: [{ translateX: move(i, side * w) }] }}>
            <Animated.View style={{ position: 'absolute', left: 0, top: -i * band, transform: [{ translateX: move(i, -side * w) }] }}>
              <PenArt w={w} h={h} layers={layers} onLoad={i ? undefined : () => setGo(true)} onError={i ? undefined : onError} />
            </Animated.View>
          </Animated.View>
        );
      })}
      <Animated.View style={{ position: 'absolute', left: (-4 / 120) * PEN, top: (-116 / 120) * PEN,
        opacity: t.interpolate({ inputRange: [0, 0.03, END, 1], outputRange: [0, 1, 1, 0] }),
        transform: [{ translateX: t.interpolate({ inputRange: input, outputRange: xs }) }, { translateY: t.interpolate({ inputRange: input, outputRange: ys }) }] }}>
        <Pen />
      </Animated.View>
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
