// Günün üç kerahat vakti (0.30.0): Vakitler'de ve "Yolculukta namaz" ekranında. İçinde bulunulan vakit amber (kısıtlı).
import { Text, View } from 'react-native';

import { C, fs, hs } from '@/constants/theme';
import { KERAHAT_NAMES } from '@/data/travelPrayer';
import { pick, useI18n } from '@/i18n';
import { fromTo } from '@/i18n/format';
import { kerahatTimes } from '@/services/kerahat';
import { fmtTime, type DayTimes } from '@/services/prayer';
import { Icon } from './Icon';
import { InkLine, InkView } from './ink';

const L = { now: { tr: 'şu an', en: 'now', ar: 'الآن' } };

export function KerahatTimes({ t, tz, now }: { t: DayTimes; tz?: string; now: Date }) {
  const { lang } = useI18n();
  return (
    <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 20, paddingHorizontal: 16 }}>
      {kerahatTimes(t).map((k, i, all) => {
        const on = now >= k.from && now < k.to;
        return (
          <View key={k.id} accessible style={{ minHeight: 46, paddingVertical: 8, flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', columnGap: 10 }}>
            {on && <Icon name="alert" size={18} color={C.limited} />}
            <Text style={{ ...hs(15), flexGrow: 1, flexShrink: 1, color: on ? C.limited : C.ink }}>
              {pick(KERAHAT_NAMES[k.id], lang)}{on ? ` (${pick(L.now, lang)})` : ''}
            </Text>
            <Text style={{ fontSize: fs(15), fontWeight: on ? '700' : '600', color: on ? C.limited : C.ink, fontVariant: ['tabular-nums'] }}>
              {fromTo(fmtTime(k.from, tz), fmtTime(k.to, tz), lang)}
            </Text>
            {i < all.length - 1 && <InkLine at="bottom" />}
          </View>
        );
      })}
    </InkView>
  );
}
