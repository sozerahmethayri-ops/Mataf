// Online haritanın üstündeki ortak parçalar (telefon ve web aynı kodu kullanır): 2D/3D, konum ve yakınlaştırma
// düğmeleri; "harita yüklenemedi" ve "yükleniyor" şeritleri. Düğmeler yazının bittiği kenarda durur (Arapçada solda).
import { ActivityIndicator, Pressable, Text, View, type ViewStyle } from 'react-native';

import { C, fs, shadow } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { Icon } from './Icon';

const L = {
  failed: { tr: 'Harita açılamadı · tekrar dene', en: 'Map did not load · try again', ar: 'لم تُحمَّل الخريطة · أعد المحاولة' },
  loading: { tr: 'Harita yükleniyor…', en: 'Loading map…', ar: 'جارٍ تحميل الخريطة…' },
  to2d: { tr: '2D görünüm', en: '2D view', ar: 'عرض ثنائي الأبعاد 2D' },
  to3d: { tr: '3D görünüm', en: '3D view', ar: 'عرض ثلاثي الأبعاد 3D' },
  me: { tr: 'Konumuma git', en: 'Go to my location', ar: 'اذهب إلى موقعي' },
  zin: { tr: 'Yakınlaştır', en: 'Zoom in', ar: 'تكبير' },
  zout: { tr: 'Uzaklaştır', en: 'Zoom out', ar: 'تصغير' },
};
const round = (): ViewStyle => ({ width: 44, height: 44, borderRadius: 22, backgroundColor: C.bg, alignItems: 'center', justifyContent: 'center' });

export function MapControls({ threeD, on3d, onMe, onZoom, top, end }: {
  threeD: boolean; on3d: () => void; onMe?: () => void; onZoom: (step: 1 | -1) => void; top: number; end: number;
}) {
  const { lang } = useI18n();
  return (
    <View style={{ position: 'absolute', end, top, gap: 8 }}>
      <Pressable onPress={on3d} accessibilityRole="button" accessibilityLabel={pick(threeD ? L.to2d : L.to3d, lang)} style={[round(), shadow]}>
        <Text allowFontScaling={false} style={{ fontSize: fs(13), fontWeight: '800', color: C.ink }}>{threeD ? '2D' : '3D'}</Text>
      </Pressable>
      {onMe && (
        <Pressable onPress={onMe} accessibilityRole="button" accessibilityLabel={pick(L.me, lang)} style={[round(), shadow]}>
          <Icon name="locate" size={20} color={C.user} />
        </Pressable>
      )}
      {/* İki parmakla yakınlaştıramayanlar için +/− */}
      <View style={[{ width: 44, borderRadius: 22, backgroundColor: C.bg, overflow: 'hidden' }, shadow]}>
        <Pressable onPress={() => onZoom(1)} accessibilityRole="button" accessibilityLabel={pick(L.zin, lang)} style={{ height: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Icon name="plus" size={20} color={C.ink} />
        </Pressable>
        <View style={{ height: 1, marginHorizontal: 9, backgroundColor: C.border }} />
        <Pressable onPress={() => onZoom(-1)} accessibilityRole="button" accessibilityLabel={pick(L.zout, lang)} style={{ height: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Icon name="minus" size={20} color={C.ink} />
        </Pressable>
      </View>
    </View>
  );
}

/** Sade harita gösterilirken üstteki şerit: harita açılamadıysa dokununca yeniden dener (`onRetry`), yoksa yükleniyordur. */
export function MapNotice({ top, onRetry }: { top: number; onRetry?: () => void }) {
  const { lang } = useI18n();
  const box: ViewStyle = { position: 'absolute', top, alignSelf: 'center', maxWidth: '80%', flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 14, minHeight: 44, borderRadius: 22, backgroundColor: C.bg };
  const text = <Text style={{ flexShrink: 1, fontSize: fs(13), fontWeight: '700', color: C.ink }}>{pick(onRetry ? L.failed : L.loading, lang)}</Text>;
  if (!onRetry) return <View pointerEvents="none" style={[box, shadow]}><ActivityIndicator size="small" color={C.accent} />{text}</View>;
  return <Pressable onPress={onRetry} accessibilityRole="button" style={[box, shadow]}><Icon name="refresh" size={16} color={C.accent} />{text}</Pressable>;
}
