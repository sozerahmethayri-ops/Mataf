// Ana sayfa: bugünkü zikir ve günlük hedef. Hedef Zikirmatik'ten seçilir (0 = kapalı); hiç zikir yapılmadıysa çizilmez.
import { router } from 'expo-router';
import { Pressable, Text, View } from 'react-native';

import { C, fs } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick } from '@/i18n';
import { num } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { sharedPersisted } from '@/services/sharedPersisted';
import { useNow } from '@/services/useNow';
import { usePersisted } from '@/services/usePersisted';
import { zikirToday, type ZikirCounter, type ZikirLogItem } from '@/services/zikirStats';
import { Icon } from './Icon';

/** Günlük zikir hedefi (0 = kapalı) */
export const ZIKIR_GOALS = [0, 100, 300, 1000] as const;
export const useZikirGoal = sharedPersisted<number>('zikir:goal', 100, (raw) => (typeof raw === 'number' && raw >= 0 && raw <= 100000 ? Math.round(raw) : 100));

const L = {
  title: { tr: 'Bugünkü zikir', en: 'Today’s dhikr', ar: 'ذكر اليوم' },
  done: { tr: 'Günlük hedef tamam', en: 'Daily goal reached', ar: 'بلغت هدف اليوم' },
  go: { tr: 'Zikre devam et', en: 'Continue dhikr', ar: 'متابعة الذكر' },
} satisfies Record<string, ML>;

export function ZikirCard({ lg }: { lg: Lang }) {
  const [goal] = useZikirGoal();
  const [now] = useNow(60_000);
  // Kayıt Zikirmatik ile ortaktır: orada sayılan burada hemen görünür
  const [st, , r1] = usePersisted<ZikirCounter>('zikir:state', { counts: {} });
  const [log, , r2] = usePersisted<{ items: ZikirLogItem[] }>('zikir:log', { items: [] });
  const today = zikirToday(log.items, st, now);
  if (!goal || !r1 || !r2 || (!today && !log.items.length)) return null;
  const pct = Math.min(100, Math.round((today / goal) * 100));
  const reached = today >= goal;
  return (
    <Pressable onPress={() => router.push('/zikir')} accessibilityRole="button"
      style={({ pressed }) => ({ borderWidth: 1, borderColor: C.border, borderRadius: 18, padding: 14, gap: 8, opacity: pressed ? 0.8 : 1 })}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <Icon name="beads" size={18} color={C.accent} />
        <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '700', color: C.ink }}>{pick(L.title, lg)}</Text>
        <Text style={{ fontSize: fs(14), fontWeight: '700', color: reached ? C.accent : C.muted, fontVariant: ['tabular-nums'] }}>{num(today, lg)} / {num(goal, lg)}</Text>
      </View>
      <View style={{ height: 6, borderRadius: 3, backgroundColor: C.surface, overflow: 'hidden' }}>
        <View style={{ width: `${Math.max(1, pct)}%`, height: 6, backgroundColor: C.accent }} />
      </View>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
        <Text style={{ fontSize: fs(13.5), fontWeight: '700', color: C.accent }}>{pick(reached ? L.done : L.go, lg)}</Text>
        {!reached && <Icon name="chevron" size={14} color={C.accent} />}
      </View>
    </Pressable>
  );
}
