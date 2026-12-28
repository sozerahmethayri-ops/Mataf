// Ana sayfa, yalnız cuma: hayırlı cumalar, öğle (cuma) vakti ve Kehf sûresine kısayol.
import { router } from 'expo-router';
import { Pressable, Text, View } from 'react-native';

import { C, fs } from '@/constants/theme';
import { pick } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { civilDay, fmtTime } from '@/services/prayer';
import { Icon } from './Icon';

const L = {
  title: { tr: 'Hayırlı cumalar', en: 'Blessed Friday', ar: 'جمعة مباركة' },
  time: { tr: 'Öğle (cuma) vakti: {t}', en: 'Dhuhr (Jumu‘ah) time: {t}', ar: 'وقت الظهر (الجمعة): {t}' },
  kahf: { tr: 'Kehf sûresini aç', en: 'Open Surah al-Kahf', ar: 'افتح سورة الكهف' },
};

const HOUR = 3600e3;

/** Cuma günü akşama kadar; cuma vakti yalnız namaz geçene kadar yazar (öğleden bir saat sonrasına dek) */
export function FridayCard({ now, dhuhr, maghrib, tz, lg }: { now: Date; dhuhr: Date; maghrib: Date; tz?: string; lg: Lang }) {
  const [y, m, d] = civilDay(now, tz).split('-').map(Number);
  if (new Date(y, m - 1, d, 12).getDay() !== 5 || now >= maghrib) return null;
  return (
    <View style={{ borderRadius: 18, padding: 14, gap: 8, backgroundColor: C.accentSoft, borderWidth: 1, borderColor: C.accentTint }}>
      <Text style={{ fontSize: fs(16), fontWeight: '700', color: C.accent }}>{pick(L.title, lg)}</Text>
      {now.getTime() < dhuhr.getTime() + HOUR && <Text style={{ fontSize: fs(15), color: C.ink2 }}>{pick(L.time, lg).replace('{t}', fmtTime(dhuhr, tz))}</Text>}
      <Pressable onPress={() => router.push({ pathname: '/kuran/[sure]', params: { sure: '18' } })} accessibilityRole="button"
        style={({ pressed }) => ({ alignSelf: 'flex-start', minHeight: 44, paddingHorizontal: 16, borderRadius: 22, backgroundColor: C.accent, flexDirection: 'row', alignItems: 'center', gap: 8, opacity: pressed ? 0.85 : 1 })}>
        <Icon name="book" size={16} color={C.onAccent} />
        <Text style={{ fontSize: fs(14.5), fontWeight: '700', color: C.onAccent }}>{pick(L.kahf, lg)}</Text>
      </Pressable>
    </View>
  );
}
