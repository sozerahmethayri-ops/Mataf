// Küçük çubuk grafik (son günler): tek renk, değer çubuğun üstünde, gün adı altta. Bugün koyu, diğerleri açık.
// Arapçada günler sağdan sola dizilir.
import { Platform } from 'react-native';
import Svg, { G, Line, Rect, Text as SvgText } from 'react-native-svg';

import { C, fs } from '@/constants/theme';
import { useI18n } from '@/i18n';
import { num } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';

const FONT = Platform.OS === 'web' ? 'system-ui, -apple-system, Segoe UI, Roboto, sans-serif' : undefined;
/** Dar çubukların üstüne sığsın diye büyük sayı kısalır: 12.400 → "12 bin" */
const short = (n: number, lang: Lang) => (n < 10000 ? num(n, lang) : `${num(Math.round(n / 1000), lang)}${{ tr: ' bin', en: 'k', ar: ' ألف' }[lang]}`);

export function BarChart({ data, width, height = 150, color = C.accent, label }: { data: { label: string; value: number }[]; width: number; height?: number; color?: string; label: string }) {
  const { lang, rtl } = useI18n();
  const size = Math.min(fs(11.5), 14);
  const top = size + 8;
  const bottom = size + 11;
  const h = height - top - bottom;
  const max = Math.max(1, ...data.map((d) => d.value));
  const slot = width / Math.max(1, data.length);
  const bw = Math.min(34, slot * 0.62);
  return (
    <Svg width={width} height={height} accessibilityRole="image" accessibilityLabel={`${label}: ${data.map((d) => `${d.label} ${d.value}`).join(', ')}`}>
      <Line x1={0} y1={top + h} x2={width} y2={top + h} stroke={C.border} strokeWidth={1} />
      {data.map((d, i) => {
        const bh = d.value ? Math.max(3, (h * d.value) / max) : 0;
        const x = (rtl ? data.length - 1 - i : i) * slot + (slot - bw) / 2;
        const last = i === data.length - 1;
        return (
          <G key={i}>
            {bh > 0 && <Rect x={x} y={top + h - bh} width={bw} height={bh} rx={4} fill={color} opacity={last ? 1 : 0.45} />}
            {d.value > 0 && (
              <SvgText x={x + bw / 2} y={top + h - bh - 5} fontSize={size} fontWeight="700" fill={C.ink} textAnchor="middle" fontFamily={FONT}>{short(d.value, lang)}</SvgText>
            )}
            <SvgText x={x + bw / 2} y={height - 6} fontSize={size} fill={last ? C.ink : C.muted} fontWeight={last ? '700' : '400'} textAnchor="middle" fontFamily={FONT}>{d.label}</SvgText>
          </G>
        );
      })}
    </Svg>
  );
}
