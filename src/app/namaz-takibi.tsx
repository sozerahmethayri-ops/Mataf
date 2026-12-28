// Namaz takibi: bugünün beş vakti, son 7 gün, seri. Kayıt yalnız bu telefonda (prayer:log); kaza takibine bağlantı.
// Dil sade ve suçlamasız: kaçan vakit "kayıp" diye gösterilmez, yalnız kılınan işaretlenir.
import { router } from 'expo-router';
import { useMemo } from 'react';
import { Pressable, Text, View, useWindowDimensions } from 'react-native';

import { Icon, type IconName } from '@/components/Icon';
import { CheckDot, LOG_NAMES } from '@/components/PrayerLogCard';
import { Header, ListRow, Screen, SectionTitle, T, Toggle } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { count, dateText, num, percent } from '@/i18n/format';
import { fmtTime, times } from '@/services/prayer';
import { usePrayerPlace } from '@/services/prayerPlace';
import { readFromMark, readShare } from '@/services/hatim';
import { LOG_PRAYERS, countDays, dayKey, isDone, lastDays, streak } from '@/services/prayerLog';
import { useQuranPrefs } from '@/services/QuranPrefs';
import { useNow } from '@/services/useNow';
import { usePersisted } from '@/services/usePersisted';
import { usePrayerLog } from '@/services/usePrayerLog';
import { pinPrayerWidget, widgetPinSupported } from '@/services/widgetSync';
import { withPending, zikirStats, type ZikirCounter, type ZikirLogItem } from '@/services/zikirStats';

const L = {
  title: { tr: 'Namaz takibi', en: 'Prayer tracker', ar: 'متابعة الصلاة' },
  sub: { tr: 'Yalnız bu telefonda saklanır', en: 'Stored only on this phone', ar: 'تُحفظ على هذا الهاتف فقط' },
  today: { tr: 'Bugün', en: 'Today', ar: 'اليوم' },
  week: { tr: 'Son 7 gün', en: 'Last 7 days', ar: 'آخر 7 أيام' },
  thisWeek: { tr: 'Son 7 günün özeti', en: 'Last 7 days at a glance', ar: 'ملخص آخر 7 أيام' },
  sPrayer: { tr: 'Namaz', en: 'Prayers', ar: 'الصلاة' },
  sZikir: { tr: 'Zikir', en: 'Dhikr', ar: 'الذكر' },
  sQuran: { tr: 'Hatim', en: 'Khatm', ar: 'الختمة' },
  streak: { tr: '{n} gündür beş vakit tamam', en: 'All five prayers, {n} days in a row', ar: 'الصلوات الخمس كاملة على التوالي: {n}' },
  notYet: { tr: 'Vakti girmedi', en: 'Not yet time', ar: 'لم يدخل وقتها' },
  hint: {
    tr: 'Kıldığınız namaza dokunun; yanlışlıkla işaretlediyseniz yeniden dokunun. Geçmiş günleri tablodan düzeltebilirsiniz.',
    en: 'Tap a prayer once you have prayed it; tap again to undo. You can correct past days in the table.',
    ar: 'اضغط على الصلاة بعد أدائها، واضغط مرة أخرى للتراجع. يمكنك تصحيح الأيام السابقة من الجدول.',
  },
  kaza: { tr: 'Kaza namazı takibi', en: 'Missed prayers (qada)', ar: 'قضاء الصلوات' },
  kazaSub: { tr: 'Kılamadığınız namazları kaza edin ve sayın', en: 'Make up the prayers you missed and keep count', ar: 'اقضِ ما فاتك من الصلوات وعُدَّه' },
  showHome: { tr: 'Ana sayfada göster', en: 'Show on the home screen', ar: 'إظهار في الصفحة الرئيسية' },
  pin: { tr: 'Telefonun ana ekranına ekle', en: 'Add to your phone’s home screen', ar: 'أضف إلى الشاشة الرئيسية للهاتف' },
  pinSub: { tr: 'Bugünkü vakitler kutuda görünür; dokununca uygulama açılır.', en: 'Today’s prayers appear in a widget; tap it to open the app.', ar: 'تظهر صلوات اليوم في أداة؛ اضغط لفتح التطبيق.' },
} satisfies Record<string, ML>;

/** 'YYYY-MM-DD' → yerel öğle (ayrıştırma motorundan bağımsız) */
const fromKey = (k: string) => {
  const [y, m, d] = k.split('-').map(Number);
  return new Date(y, m - 1, d, 12);
};

export default function PrayerLogScreen() {
  const { lang: lg } = useI18n();
  const { loc, method } = usePrayerPlace(lg);
  const { log, hidden, flip, setHidden } = usePrayerLog();
  const { bookmarks } = useQuranPrefs();
  const [now] = useNow(60_000);
  const hb = bookmarks.find((b) => b.hatim);
  const qPct = hb ? readShare(readFromMark(hb.surah, hb.ayah)) * 100 : 0;
  // Son 7 günün zikri: deftere yazılanlar ve sayaçta bekleyenler
  const [zst] = usePersisted<ZikirCounter>('zikir:state', { counts: {} });
  const [zlog] = usePersisted<{ items: ZikirLogItem[] }>('zikir:log', { items: [] });
  const zw = useMemo(() => zikirStats(withPending(zlog.items, zst, now, () => ''), now).weekTotal, [zlog.items, zst, now]);
  const tt = useMemo(() => times(loc.lat, loc.lng, method, now), [loc.lat, loc.lng, method, now]);
  const today = dayKey(now);
  const days = lastDays(now, 7);
  const st = streak(log, now);
  const sum = countDays(log, days);
  // Sütun başlıkları beş kutuya sığsın: en büyük yazıda ve dar ekranda da kesilmez ("Akş…" oluyordu)
  const { width } = useWindowDimensions();
  const labelW = Math.round(fs(lg === 'ar' ? 72 : 56));
  const longest = Math.max(...LOG_PRAYERS.map((p) => pick(LOG_NAMES[p], lg).length));
  const headSize = Math.min(fs(11.5), 13, (width - 54 - labelW) / LOG_PRAYERS.length / (longest * 0.62));

  return (
    <Screen>
      <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)} />

      <SectionTitle>{pick(L.today, lg)}</SectionTitle>
      <View style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, paddingHorizontal: 14 }}>
        {LOG_PRAYERS.map((p, i) => {
          const due = tt[p] <= now;
          const on = isDone(log, today, p);
          return (
            <Pressable key={p} disabled={!due} onPress={() => flip(today, p)} accessibilityRole="checkbox" accessibilityState={{ checked: on, disabled: !due }}
              accessibilityLabel={`${pick(LOG_NAMES[p], lg)}, ${fmtTime(tt[p], loc.tz)}${due ? '' : `, ${pick(L.notYet, lg)}`}`}
              style={({ pressed }) => ({ minHeight: 56, flexDirection: 'row', alignItems: 'center', gap: 12, borderTopWidth: i ? 1 : 0, borderTopColor: C.border, opacity: !due ? 0.55 : pressed ? 0.7 : 1 })}>
              <CheckDot on={on} size={30} />
              <Text style={{ flex: 1, fontSize: fs(16), fontWeight: '600', color: C.ink }}>{pick(LOG_NAMES[p], lg)}</Text>
              <View style={{ alignItems: 'flex-end' }}>
                <Text style={{ fontSize: fs(16), color: C.ink2, fontVariant: ['tabular-nums'] }}>{fmtTime(tt[p], loc.tz)}</Text>
                {!due && <Text style={T.small}>{pick(L.notYet, lg)}</Text>}
              </View>
            </Pressable>
          );
        })}
      </View>
      {st >= 2 && <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.accent }}>{pick(L.streak, lg).replace('{n}', lg === 'ar' ? count(st, 'day', lg) : num(st, lg))}</Text>}

      <SectionTitle>{pick(L.week, lg)}</SectionTitle>
      <View style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, paddingHorizontal: 10, paddingVertical: 4 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', minHeight: 34 }}>
          <View style={{ width: labelW }} />
          {LOG_PRAYERS.map((p) => (
            <Text key={p} style={{ flex: 1, textAlign: 'center', fontSize: headSize, fontWeight: '700', color: C.muted }} numberOfLines={1} maxFontSizeMultiplier={1}>{pick(LOG_NAMES[p], lg)}</Text>
          ))}
        </View>
        {days.slice().reverse().map((d) => {
          const isToday = d === today;
          const label = isToday ? pick(L.today, lg) : dateText(fromKey(d), lg, { weekday: 'short', day: 'numeric' });
          return (
            <View key={d} style={{ flexDirection: 'row', alignItems: 'center', minHeight: 48, borderTopWidth: 1, borderTopColor: C.border }}>
              <Text style={{ width: labelW, fontSize: fs(13), fontWeight: isToday ? '700' : '500', color: isToday ? C.ink : C.ink2 }} numberOfLines={1}>{label}</Text>
              {LOG_PRAYERS.map((p) => {
                const due = !isToday || tt[p] <= now;
                const on = isDone(log, d, p);
                return (
                  <Pressable key={p} disabled={!due} onPress={() => flip(d, p)} accessibilityRole="checkbox" accessibilityState={{ checked: on, disabled: !due }}
                    accessibilityLabel={`${label}, ${pick(LOG_NAMES[p], lg)}`}
                    style={({ pressed }) => ({ flex: 1, minHeight: 44, alignItems: 'center', justifyContent: 'center', opacity: !due ? 0.35 : pressed ? 0.7 : 1 })}>
                    <CheckDot on={on} size={24} />
                  </Pressable>
                );
              })}
            </View>
          );
        })}
      </View>
      <SectionTitle>{pick(L.thisWeek, lg)}</SectionTitle>
      <View style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, paddingHorizontal: 14 }}>
        <SumRow icon="check" label={pick(L.sPrayer, lg)} value={sum ? count(sum, 'prayer', lg) : num(0, lg)} first />
        <SumRow icon="beads" label={pick(L.sZikir, lg)} value={num(zw, lg)} onPress={() => router.push('/zikir')} />
        <SumRow icon="book" label={pick(L.sQuran, lg)} value={percent(qPct, lg)} onPress={() => router.push('/hatim')} />
      </View>
      <Text style={T.muted}>{pick(L.hint, lg)}</Text>

      <ListRow title={pick(L.kaza, lg)} subtitle={pick(L.kazaSub, lg)} onPress={() => router.push('/kaza')} left={<Icon name="counter" size={20} color={C.ink2} />} />
      <View style={{ flexDirection: 'row', alignItems: 'center', minHeight: 52, gap: 12 }}>
        <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '600', color: C.ink }}>{pick(L.showHome, lg)}</Text>
        <Toggle value={!hidden} onChange={(v) => setHidden(!v)} label={pick(L.showHome, lg)} />
      </View>
      {widgetPinSupported() && (
        <ListRow title={pick(L.pin, lg)} subtitle={pick(L.pinSub, lg)} onPress={() => pinPrayerWidget('PrayerLogWidget')} left={<Icon name="plus" size={20} color={C.accent} />} />
      )}
    </Screen>
  );
}

function SumRow({ icon, label, value, first, onPress }: { icon: IconName; label: string; value: string; first?: boolean; onPress?: () => void }) {
  return (
    <Pressable onPress={onPress} disabled={!onPress} accessibilityRole={onPress ? 'button' : undefined}
      style={({ pressed }) => ({ minHeight: 52, flexDirection: 'row', alignItems: 'center', gap: 12, borderTopWidth: first ? 0 : 1, borderTopColor: C.border, opacity: pressed ? 0.7 : 1 })}>
      <Icon name={icon} size={20} color={C.accent} />
      <Text style={{ flex: 1, fontSize: fs(15), color: C.ink }}>{label}</Text>
      <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.ink, fontVariant: ['tabular-nums'] }}>{value}</Text>
    </Pressable>
  );
}
