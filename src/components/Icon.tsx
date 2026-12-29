import Svg, { Circle, Path } from 'react-native-svg';

import { useLayoutRtl } from '@/i18n';
import { hash, roughPath } from '@/services/ink';

const P = {
  map: 'M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2zM9 4v14M15 6v14',
  gate: 'M6 21V9a6 6 0 0 1 12 0v12M3 21h18M14 14h.01',
  book: 'M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5v14zM6.5 17A2.5 2.5 0 0 0 4 19.5 2.5 2.5 0 0 0 6.5 22H20v-5',
  clock: 'M12 7v5l3 2',
  moon: 'M20 12.8A8 8 0 1 1 11.2 4a6.2 6.2 0 0 0 8.8 8.8z',
  search: 'm20 20-3.5-3.5',
  back: 'M19 12H5M12 19l-7-7 7-7',
  close: 'M18 6 6 18M6 6l12 12',
  refresh: 'M21 12a9 9 0 1 1-2.64-6.36L21 8M21 3v5h-5',
  rotl: 'M1 4v6h6M3.51 15a9 9 0 1 0 2.13-9.36L1 10',
  rotr: 'M23 4v6h-6M20.49 15a9 9 0 1 1-2.12-9.36L23 10',
  users: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75',
  shield: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z',
  check: 'm5 12 5 5L20 7',
  alert: 'M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0zM12 9v4M12 17h.01',
  chevron: 'm9 6 6 6-6 6',
  chevDown: 'm6 9 6 6 6-6',
  chevUp: 'm6 15 6-6 6 6',
  nav: 'M3 11 22 2l-9 19-2-8-8-2z',
  locate: 'M12 2v3M12 19v3M2 12h3M19 12h3',
  layers: 'm12 3 9 5-9 5-9-5 9-5zM3 13l9 5 9-5',
  plus: 'M12 5v14M5 12h14',
  minus: 'M5 12h14',
  bell: 'M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9M13.7 21a2 2 0 0 1-3.4 0',
  camera: 'M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z',
  send: 'M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z',
  share: 'M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8M16 6l-4-4-4 4M12 2v13',
  bookmark: 'M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z',
  up: 'M12 19V5M5 12l7-7 7 7',
  left: 'M17 20v-7a4 4 0 0 0-4-4H5M9 13 5 9l4-4',
  right: 'M7 20v-7a4 4 0 0 1 4-4h8M15 13l4-4-4-4',
  flag: 'M4 22V4M4 4h13l-2 4 2 4H4',
  globe: 'M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18',
  settings: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1A1.7 1.7 0 0 0 4.6 9a1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z',
  data: 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6',
  pin: 'M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z',
  external: 'M7 17 17 7M8 7h9v9',
  mic: 'M12 2a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3zM19 10v1a7 7 0 0 1-14 0v-1M12 18v4',
  speaker: 'M11 5 6 9H2v6h4l5 4V5zM15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14',
  water: 'M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z',
  wc: 'M5 21v-7H4l1.5-6h3L10 14H9v7M15 8h4v6h-1v7h-2v-7h-1z',
  lift: 'M5 3h14v18H5zM9 9l3-3 3 3M9 15l3 3 3-3',
  wheel: 'M10 8v6h6l2 5M10 11h5M8.5 10.5a6 6 0 1 0 8 8',
  aid: 'M12 5v14M5 12h14',
  lost: 'M4 7h16v13H4zM9 7V5h6v2M12 11v4M12 17h.01',
  hotel: 'M3 18v-6h18v6M3 12V7M21 18v2M3 18v2M11 12h8a2 2 0 0 0-2-2h-6z',
  food: 'M7 3v8M5 3v4a2 2 0 0 0 4 0V3M7 11v10M16 3c-2 1-3 3-3 6v3h3v9',
  pharmacy: 'M10 4h4v6h6v4h-6v6h-4v-6H4v-4h6z',
  bus: 'M5 4h14v12H5zM5 11h14M7 16v3M17 16v3',
  taxi: 'M5 13l2-5h10l2 5v5H5zM7 18v2M17 18v2M8 13h8',
  ferry: 'M2.5 13.5h19l-3 6H5.5zM6.5 13.5V8.5h8l3.5 5M10.5 8.5V4.5M3 22.5h18',
  hospital: 'M4 4h16v16H4zM12 8v8M8 12h8',
  walk: 'M13 7l-3 4 3 3v6M10 11l-3 2M13 14l-3 6M13 9l3 3h3',
  train: 'M6 3h12a2 2 0 0 1 2 2v10a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V5a2 2 0 0 1 2-2zM4 11h16M8 18l-2 3M16 18l2 3M12 3v8',
  car: 'M4 16v-4l2-5h12l2 5v4zM4 16v3M20 16v3M4 12h16',
  swap: 'M7 4v16M7 4 3 8M7 4l4 4M17 20V4M17 20l-4-4M17 20l4-4',
  sun: 'M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4',
  palette: 'M12 3a9 9 0 0 0 0 18c1.1 0 1.6-.9 1.2-1.8-.5-1.1.3-2.2 1.5-2.2H17a4 4 0 0 0 4-4c0-5.5-4-10-9-10z',
  tour: 'M12 2v3M12 19v3M8 12h8m1-3 3 3-3 3',
  play: 'M7 4.5v15l12-7.5z',
  pause: 'M7 4h3.5v16H7zM13.5 4H17v16h-3.5z',
  stop: 'M6 6h12v12H6z',
  next: 'M5 5l10 7-10 7zM19 5v14',
  prev: 'M19 19 9 12l10-7zM5 19V5',
  mute: 'M11 5 6 9H2v6h4l5 4V5zM22 9l-6 6M16 9l6 6',
  lock: 'M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4',
  star: 'm12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17.3 6.4 20.2l1.1-6.2L3 9.6l6.2-.9z',
  kaaba: 'M4 8.5 12 5l8 3.5v9L12 21l-8-3.5zM4 8.5 12 12l8-3.5M12 12v9M4 12.2l8 3.5 8-3.5',
  compass: 'm15.5 8.5-2.2 4.8-4.8 2.2 2.2-4.8z',
  list: 'M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01',
  tafsir: 'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5M8 8h8M8 12h6',
  counter: 'M12 8v4l2.5 1.5M5 3 2 6M19 3l3 3',
  sujud: 'M2 20.5h20M7.5 15.2c1.8-3.6 4.4-5.8 7.2-5.8 2.6 0 4.1 1.9 3.8 4.3l-.5 3.6h3.3M9.8 12.6l-.6 7.6',
  home: 'M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z',
  grid: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  beads: 'M12 3v2M12 19v2',
  text: 'M4 7V5h16v2M9 19h6M12 5v14',
  trash: 'M3 6h18M8 6V4h8v2M6 6l1 15h10l1-15',
  edit: 'M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z',
  phone: 'M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z',
  sos: 'M12 3 2 20h20L12 3zM12 10v4M12 17h.01',
  cube: 'M12 2 3 7v10l9 5 9-5V7l-9-5zM3 7l9 5 9-5M12 12v10',
} satisfies Record<string, string>;

const CIRCLES: Record<string, [number, number, number][]> = {
  clock: [[12, 12, 9]],
  search: [[11, 11, 7]],
  locate: [[12, 12, 3], [12, 12, 7]],
  camera: [[12, 13, 4]],
  globe: [[12, 12, 9]],
  pin: [[12, 10, 2.5]],
  walk: [[13, 4, 1.6]],
  train: [[8.5, 14.5, 1], [15.5, 14.5, 1]],
  car: [[7.5, 14, 0.8], [16.5, 14, 0.8]],
  sun: [[12, 12, 4]],
  palette: [[7.5, 11, 1], [10, 7, 1], [14.5, 7, 1]],
  tour: [[12, 12, 10]],
  wheel: [[12, 4, 1.5]],
  compass: [[12, 12, 9]],
  counter: [[12, 13, 8]],
  sujud: [[5, 17.2, 2.1]],
  beads: [[12, 8, 2], [12, 12, 2], [12, 16, 2], [7.5, 10, 1.6], [16.5, 10, 1.6], [7.5, 14, 1.6], [16.5, 14, 1.6]],
};

export type IconName = keyof typeof P;

/** Sağdan sola düzende aynalanan yön simgeleri (liste oku, geri). Dönüş okları (left, right) aynalanmaz: sol hep soldur. */
const MIRROR = new Set<string>(['chevron', 'back']);

/** Simgelerin kalemle çizilmiş hâli (0.29.0): yol bir kez titretilir, sonra saklanır */
const drawn = new Map<string, string>();
const penPath = (name: IconName) => {
  let d = drawn.get(name);
  if (d === undefined) drawn.set(name, (d = roughPath(P[name], 0.34, hash(name))));
  return d;
};
const penCircle = (name: string, [cx, cy, r]: [number, number, number]) => {
  const key = `${name}:${cx},${cy},${r}`;
  let d = drawn.get(key);
  // Halka başladığı yere tam oturmaz, ucu biraz geçer
  if (d === undefined) drawn.set(key, (d = roughPath(`M${cx - r * 0.7} ${cy - r * 0.714}A${r} ${r} 0 1 1 ${cx - r} ${cy}A${r} ${r} 0 0 1 ${cx - r * 0.5} ${cy - r * 0.92}`, 0.3, hash(key))));
  return d;
};

export function Icon({ name, size = 20, color = '#17181C', width = 2, fill = 'none' }: { name: IconName; size?: number; color?: string; width?: number; fill?: string }) {
  const flip = useLayoutRtl() && MIRROR.has(name);
  return (
    <Svg width={size} height={size} viewBox="0 0 24 24" fill={fill} stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"
      style={flip ? { transform: [{ scaleX: -1 }] } : undefined}>
      {(CIRCLES[name] ?? []).map((c, i) => (c[2] < 2.2 ? <Circle key={i} cx={c[0]} cy={c[1]} r={c[2]} /> : <Path key={i} d={penCircle(name, c)} />))}
      <Path d={penPath(name)} />
    </Svg>
  );
}
