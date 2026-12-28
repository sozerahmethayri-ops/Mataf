// Online haritanın üstündeki ortak parçalar (telefon ve web aynı kodu kullanır): 2D/3D, konum ve yakınlaştırma
// düğmeleri; "harita yüklenemedi" ve "yükleniyor" şeritleri. Düğmeler yazının bittiği kenarda, her haritada aynı
// uzaklıkta durur (Arapçada solda).
import { ActivityIndicator, Pressable, Text, View, type ViewStyle } from 'react-native';

import { C, fs, shadow } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { InkLine, InkPressable, InkView } from './ink';
import { Icon } from './Icon';
import type { OnlineMapProps } from './OnlineMap.types';

const L = {
  failed: { tr: 'Harita açılamadı · tekrar dene', en: 'Map did not load · try again', ar: 'لم تُحمَّل الخريطة · أعد المحاولة' },
  loading: { tr: 'Harita yükleniyor…', en: 'Loading map…', ar: 'جارٍ تحميل الخريطة…' },
  to2d: { tr: '2D görünüm', en: '2D view', ar: 'عرض ثنائي الأبعاد 2D' },
  to3d: { tr: '3D görünüm', en: '3D view', ar: 'عرض ثلاثي الأبعاد 3D' },
  me: { tr: 'Konumuma git', en: 'Go to my location', ar: 'اذهب إلى موقعي' },
  zin: { tr: 'Yakınlaştır', en: 'Zoom in', ar: 'تكبير' },
  zout: { tr: 'Uzaklaştır', en: 'Zoom out', ar: 'تصغير' },
};
/** Düğmelerin haritanın kenarına uzaklığı */
const EDGE = 10;
/** Tek sütun bundan alçak haritaya sığmaz (3 düğme, boşluklar ve alttaki kaynak yazısı); +/− yan sütuna geçer */
const TALL = 248;

/**
 * Çerçeveleme payı (px), sayfanın soluna ve sağına göre: iğneler düğmelerin altında kalmasın. Uygulamadaki `right`
 * yazının bittiği kenardır; Arapçada solla yer değiştirir. İğnelerin ve adlarının kapladığı yer ayrıca hesaba katılır.
 */
export function fitPadding(p: OnlineMapProps['padding'], o: { controls: boolean; height: number; rtl: boolean }) {
  const b = p ?? { top: 40, bottom: 40, left: 40, right: 40 };
  const end = o.controls ? Math.max(b.right, o.height && o.height < TALL ? 116 : 64) : b.right;
  return { top: b.top, bottom: b.bottom, left: o.rtl ? end : b.left, right: o.rtl ? b.left : end };
}

const round = (): ViewStyle => ({ width: 44, height: 44, borderRadius: 22, backgroundColor: C.bg, alignItems: 'center', justifyContent: 'center' });

export function MapControls({ threeD, on3d, onMe, onZoom, top, height }: {
  /** `on3d` yoksa 2D/3D düğmesi çizilmez */
  threeD: boolean; on3d?: () => void; onMe?: () => void; onZoom: (step: 1 | -1) => void;
  /** Haritanın üstünü örten çubuğun alt kenarı */
  top: number;
  /** Haritanın yüksekliği (ölçülmediyse 0) */
  height: number;
}) {
  const { lang } = useI18n();
  const low = height > 0 && height < TALL;
  return (
    <View style={{ position: 'absolute', end: EDGE, top: top + EDGE, gap: 8, flexDirection: low ? 'row-reverse' : 'column' }}>
      {(on3d || onMe) && (
        <View style={{ gap: 8 }}>
          {on3d && (
            <InkPressable line={C.line} onPress={on3d} accessibilityRole="button" accessibilityLabel={pick(threeD ? L.to2d : L.to3d, lang)} style={[round(), shadow]}>
              <Text allowFontScaling={false} style={{ fontSize: fs(13), fontWeight: '800', color: C.ink }}>{threeD ? '2D' : '3D'}</Text>
            </InkPressable>
          )}
          {onMe && (
            <InkPressable line={C.line} onPress={onMe} accessibilityRole="button" accessibilityLabel={pick(L.me, lang)} style={[round(), shadow]}>
              <Icon name="locate" size={20} color={C.user} />
            </InkPressable>
          )}
        </View>
      )}
      {/* İki parmakla yakınlaştıramayanlar için +/− */}
      <InkView line={C.line} style={[{ width: 44, borderRadius: 22, backgroundColor: C.card }, shadow]}>
        <Pressable onPress={() => onZoom(1)} accessibilityRole="button" accessibilityLabel={pick(L.zin, lang)} style={{ height: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Icon name="plus" size={20} color={C.ink} />
        </Pressable>
        <InkLine style={{ marginHorizontal: 8, marginVertical: -2 }} />
        <Pressable onPress={() => onZoom(-1)} accessibilityRole="button" accessibilityLabel={pick(L.zout, lang)} style={{ height: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Icon name="minus" size={20} color={C.ink} />
        </Pressable>
      </InkView>
    </View>
  );
}

/** Sade harita gösterilirken üstteki şerit: harita açılamadıysa dokununca yeniden dener (`onRetry`), yoksa yükleniyordur. */
export function MapNotice({ top, onRetry }: { top: number; onRetry?: () => void }) {
  const { lang } = useI18n();
  const box: ViewStyle = { position: 'absolute', top: top + EDGE, alignSelf: 'center', maxWidth: '80%', flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 14, minHeight: 44, borderRadius: 22, backgroundColor: C.bg };
  const text = <Text style={{ flexShrink: 1, fontSize: fs(13), fontWeight: '700', color: C.ink }}>{pick(onRetry ? L.failed : L.loading, lang)}</Text>;
  if (!onRetry) return <InkView pointerEvents="none" style={[box, shadow]}><ActivityIndicator size="small" color={C.accent} />{text}</InkView>;
  return <InkPressable onPress={onRetry} accessibilityRole="button" style={[box, shadow]}><Icon name="refresh" size={16} color={C.accent} />{text}</InkPressable>;
}
