import { memo, useId } from 'react';
import { Platform } from 'react-native';
import { Circle, Defs, Ellipse, LinearGradient, Path, Polygon, Rect, Stop } from 'react-native-svg';

import { isDark, mix, sceneColor } from '@/constants/theme';
import type { Prim } from '@/scene/oblique';

/** SVG yazısının yazı tipi: tarayıcı belirtilmezse tırnaklı (Times) çiziyor; telefonda sistem yazısı */
export const SVG_FONT = Platform.OS === 'web' ? 'system-ui, -apple-system, Segoe UI, Roboto, sans-serif' : undefined;

/** 3D planın mürekkebi: açık ve koyu temada */
const INK = ['#4A3420', '#0E0A06'];
/**
 * Sahne ilkel şekillerini react-native-svg ile çizer (renkler temaya uydurulur: `sceneColor`; `keep` olanlar hariç).
 * `ink`: kendi çizgisi olmayan yüzlerin kenarı ince mürekkeple çizilir (kalemle çizilmiş plan görünümü).
 */
export const Prims = memo(function Prims({ prims, ink = false }: { prims: Prim[]; ink?: boolean }) {
  // Aynı sayfadaki başka SVG'lerle çakışmasın diye geçiş kimlikleri bileşene özgü
  const uid = `g${useId().replace(/[^a-zA-Z0-9]/g, '')}`;
  const col = (p: Prim, c?: string) => (p.keep ? c : sceneColor(c));
  const dark = isDark();
  const fillOf = (p: Prim, i: number, c?: string) => (p.grad ? `url(#${uid}_${i})` : dark && p.nfill ? p.nfill : col(p, c));
  const defs = prims.flatMap((p, i) => (p.grad ? [
    <LinearGradient key={i} id={`${uid}_${i}`} x1={p.grad.x1} y1={p.grad.y1} x2={p.grad.x2} y2={p.grad.y2} gradientUnits="userSpaceOnUse">
      {p.grad.stops.map(([o, c, a], j) => <Stop key={j} offset={o} stopColor={col(p, c)} stopOpacity={a ?? 1} />)}
    </LinearGradient>,
  ] : []));
  /** Çizgi: şeklin kendi çizgisi; yoksa ya da kendi rengindeyse (dikiş kapatmak için) ve `ink` açıksa mürekkep */
  const edge = (p: Prim, fill?: string) => {
    const own = { stroke: col(p, p.stroke), strokeWidth: p.sw };
    if (!ink || p.op || !fill || fill === 'none' || (p.stroke && p.stroke !== p.fill)) return own;
    const flat = /^#[0-9a-f]{6}$/i.test(fill);
    return { stroke: flat ? mix(fill, INK[dark ? 1 : 0], 0.55) : INK[dark ? 1 : 0], strokeOpacity: flat ? 1 : 0.5, strokeWidth: 0.6 };
  };
  return (
    <>
      {defs.length ? <Defs>{defs}</Defs> : null}
      {prims.map((p, i) => {
        switch (p.t) {
          case 'poly': { const f = fillOf(p, i, p.fill); return <Polygon key={i} points={p.pts} fill={f} {...edge(p, f)} opacity={p.op} strokeLinejoin="round" />; }
          case 'path': { const f = fillOf(p, i, p.fill) ?? 'none'; return <Path key={i} d={p.d} fill={f} {...edge(p, f)} opacity={p.op} fillRule={p.rule} strokeLinecap={p.cap ?? 'round'} strokeLinejoin="round" />; }
          case 'ell': return <Ellipse key={i} cx={p.cx} cy={p.cy} rx={p.rx} ry={p.ry} fill={fillOf(p, i, p.fill)} stroke={col(p, p.stroke)} strokeWidth={p.sw} opacity={p.op} />;
          case 'circ': return <Circle key={i} cx={p.cx} cy={p.cy} r={p.r} fill={fillOf(p, i, p.fill)} stroke={col(p, p.stroke)} strokeWidth={p.sw} opacity={p.op} />;
          case 'rect': return <Rect key={i} x={p.x} y={p.y} width={p.w} height={p.h} fill={fillOf(p, i, p.fill)} stroke={col(p, p.stroke)} strokeWidth={p.sw} opacity={p.op} />;
        }
      })}
    </>
  );
});
