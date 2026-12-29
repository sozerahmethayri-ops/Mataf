// Vakit çizelgesi: önümüzdeki 30 günün ya da (içinde bulunulan, yoksa sıradaki) Ramazan'ın altı vakti (0.30.0). Seçili
// yerin vakitleridir, internetsiz hesaplanır. Dar ekranda ve büyük yazıda sütunlar sığmaz: her gün iki satıra bölünür.
import { useLocalSearchParams } from 'expo-router';
import { useMemo, useRef, useState } from 'react';
import { ScrollView, Text, View, useWindowDimensions, type ScrollViewInstance } from 'react-native';
import { SafeAreaView, useSafeAreaInsets } from 'react-native-safe-area-context';

import { Icon } from '@/components/Icon';
import { InkMark } from '@/components/ink';
import { ReminderToggle } from '@/components/ReminderToggle';
import { Header, Segmented, T } from '@/components/ui';
import { C, fs, fsShown, getPhoneScale, hs } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { dateText } from '@/i18n/format';
import { HIJRI_MONTHS, toHijri } from '@/services/hijri';
import { PRAYERS, fmtTime, methodLabel, placeDay, times } from '@/services/prayer';
import { usePrayerPlace } from '@/services/prayerPlace';
import { isRamadan, marksOn, nextDays, ramadanDays } from '@/services/ramadan';
import { useNow } from '@/services/useNow';

const L = {
  title: { tr: 'Vakit çizelgesi', en: 'Prayer timetable', ar: 'جدول المواقيت' },
  month: { tr: '30 gün', en: '30 days', ar: '30 يومًا' },
  ramadan: { tr: 'Ramazan', en: 'Ramadan', ar: 'رمضان' },
  range: { tr: '{h}: {a} – {b}. Bayram {c}.', en: '{h}: {a} – {b}. Eid is on {c}.', ar: '{h}: {a} – {b}. العيد {c}.' },
  shift: { tr: 'Tarihler Ümmü’l-Kurâ takvimine göre; ülkenizin ilanı bir gün farklı olabilir.', en: 'Dates follow the Umm al-Qura calendar; your country may announce a different day.', ar: 'التواريخ حسب تقويم أم القرى، وقد يختلف إعلان بلدك يومًا.' },
  sahur: { tr: 'Sahura uyandır', en: 'Wake me for suhoor', ar: 'أيقظني للسحور' },
  sahurSub: { tr: 'Ramazan’da her gün imsaktan 1 saat önce bildirim, ezan bildirimi için seçtiğiniz sesle.', en: 'Every day in Ramadan, 1 hour before Fajr, with the sound you chose for adhan notifications.', ar: 'كل يوم في رمضان قبل الفجر بساعة، بالصوت الذي اخترته لإشعارات الأذان.' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
};

export default function Timetable() {
  const { t, lang } = useI18n();
  const { ramazan } = useLocalSearchParams<{ ramazan?: string }>();
  const { bottom } = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const { loc, method, label } = usePrayerPlace(lang);
  const [now] = useNow(60000);
  const todayKey = placeDay(now, loc.tz).toDateString();
  // Şaban'da ve Ramazan'da imsakiyeyle açılır
  const [ramadan, setRamadan] = useState(() => ramazan === '1' || isRamadan(now) || toHijri(now).m === 8);
  const list = useRef<ScrollViewInstance>(null);
  const shown = useRef('');

  const days = useMemo(() => {
    const today = new Date(new Date(todayKey).setHours(12));
    return ramadan ? ramadanDays(today) : nextDays(today, 30);
  }, [ramadan, todayKey]);
  const marks = useMemo(() => marksOn(days), [days]);
  const rows = useMemo(() => days.map((d) => ({ d, key: d.toDateString(), t: times(loc.lat, loc.lng, method, d) })), [days, loc.lat, loc.lng, method]);
  const names = PRAYERS.map((p) => t(`pray.${p}` as const).split(' · ')[0]);

  // Sütunlar: tarih, altı vakit. Saat ya da en uzun ad sığmıyorsa her gün iki satıra (3 + 3) iner
  const numW = ramadan ? fsShown(13) * 1.9 : 0;
  const dateW = fsShown(13) * (lang === 'ar' ? 4.6 : 3.7);
  const col = (width - 32 - numW - dateW) / 6;
  const nameW = Math.max(...names.map((n) => n.length)) * 0.58;
  const nameFont = Math.min(fsShown(12.5), (col - 3) / nameW);
  const stacked = nameFont < 10.5 || col < fsShown(14) * 2.7;

  const first = days[0], last = days[days.length - 1];
  const dm = (d: Date) => dateText(d, lang, { day: 'numeric', month: 'long' });
  const place = label === 'makkah' ? pick(L.makkah, lang) : label === 'madinah' ? pick(L.madinah, lang) : label;
  const cell = { width: col, textAlign: 'center', fontSize: fs(14), fontVariant: ['tabular-nums'] } as const;

  return (
    <SafeAreaView style={{ flex: 1 }} edges={['top', 'left', 'right']}>
      <View style={{ paddingHorizontal: 16, gap: 12, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lang)} subtitle={place || undefined} />
        <Segmented<'30' | 'ramazan'> value={ramadan ? 'ramazan' : '30'} onChange={(v) => { shown.current = ''; setRamadan(v === 'ramazan'); }}
          options={[{ value: '30', label: pick(L.month, lang) }, { value: 'ramazan', label: pick(L.ramadan, lang) }]} />
      </View>
      <ScrollView key={ramadan ? 'r' : 'm'} ref={list} stickyHeaderIndices={stacked ? undefined : [1]} contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24 + bottom }}>
        <View style={{ gap: 8, paddingBottom: 10 }}>
          {ramadan && (
            <Text style={{ fontSize: fs(15), lineHeight: fs(21), fontWeight: '600', color: C.ink }}>
              {pick(L.range, lang).replace('{h}', `${HIJRI_MONTHS[lang][8]} ${toHijri(first).y}`).replace('{a}', dm(first)).replace('{b}', dm(last))
                .replace('{c}', dateText(new Date(last.getFullYear(), last.getMonth(), last.getDate() + 1, 12), lang, { day: 'numeric', month: 'long', weekday: 'long' }))}
            </Text>
          )}
          <Text style={T.small}>{pick(L.shift, lang)}</Text>
          {ramadan && <ReminderToggle id="sahur" title={pick(L.sahur, lang)} sub={pick(L.sahurSub, lang)} />}
        </View>
        <View importantForAccessibility="no-hide-descendants" aria-hidden style={stacked ? null : { flexDirection: 'row', alignItems: 'center', paddingVertical: 8, backgroundColor: C.bg, borderBottomWidth: 1, borderColor: C.line }}>
          {!stacked && <View style={{ width: numW + dateW }} />}
          {!stacked && names.map((n) => <Text key={n} numberOfLines={1} style={{ width: col, textAlign: 'center', fontSize: nameFont / getPhoneScale(), fontWeight: '700', color: C.accent }}>{n}</Text>)}
        </View>
        {rows.map(({ d, key, t: tt }) => {
          const today = key === todayKey;
          const past = !today && d < new Date(todayKey);
          const ink = past ? C.muted : C.ink;
          // Bugünün fosforlu zemininde soluk ve vurgu rengi okunmuyor
          const soft = today ? C.ink : C.muted;
          const strong = today ? C.ink : past ? C.muted : C.accent;
          const hours = PRAYERS.map((p) => fmtTime(tt[p], loc.tz));
          const mark = marks.get(key);
          return (
            <View key={key} accessible
              accessibilityLabel={[dateText(d, lang, { weekday: 'long', day: 'numeric', month: 'long' }), ...(mark ?? []).map((m) => m[lang]), ...hours.map((h, i) => `${names[i]} ${h}`)].join(', ')}
              onLayout={today && ramadan ? (e) => {
                if (shown.current === key) return; // imsakiyede bugünün satırına gidilir (bir kez)
                shown.current = key;
                // Bugün ilk ekrana sığıyorsa üstteki sahur anahtarı görünür kalsın
                if (e.nativeEvent.layout.y + 200 > height) list.current?.scrollTo({ y: Math.max(0, e.nativeEvent.layout.y - 150), animated: false });
              } : undefined}
              style={{ paddingVertical: 9, borderBottomWidth: 1, borderColor: C.lineSoft }}>
              {today && <InkMark out={6} ring={false} />}
              {stacked ? (
                <View style={{ gap: 6 }}>
                  <Text style={{ ...hs(15), color: strong }}>{ramadan ? `${toHijri(d).d}. ` : ''}{dateText(d, lang, { weekday: 'long', day: 'numeric', month: 'long' })}</Text>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', rowGap: 6 }}>
                    {hours.map((h, i) => (
                      <View key={names[i]} style={{ width: '33.333%' }}>
                        <Text style={{ fontSize: fs(12), color: soft }}>{names[i]}</Text>
                        <Text style={{ fontSize: fs(15), fontWeight: '700', color: ink, fontVariant: ['tabular-nums'] }}>{h}</Text>
                      </View>
                    ))}
                  </View>
                </View>
              ) : (
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  {ramadan && <Text style={{ width: numW, fontSize: fs(13), fontWeight: '700', color: strong, fontVariant: ['tabular-nums'] }}>{toHijri(d).d}</Text>}
                  <View style={{ width: dateW }}>
                    <Text style={{ fontSize: fs(13), fontWeight: '600', color: ink }}>{dateText(d, lang, { day: 'numeric', month: 'short' })}</Text>
                    <Text style={{ fontSize: fs(12), color: soft }}>{dateText(d, lang, { weekday: 'short' })}</Text>
                  </View>
                  {hours.map((h, i) => (
                    // İmsakiyede oruç tutanın baktığı iki sütun (imsak ve akşam) koyu yazılır
                    <Text key={names[i]} style={{ ...cell, color: ink, fontWeight: today || (ramadan && (i === 0 || i === 4)) ? '700' : '400' }}>{h}</Text>
                  ))}
                </View>
              )}
              {mark?.map((m) => (
                <View key={m.tr} style={{ flexDirection: 'row', alignItems: 'center', gap: 6, paddingTop: 4 }}>
                  <Icon name="moon" size={14} color={C.accent} />
                  <Text style={{ ...hs(14), color: C.accent }}>{m[lang]}</Text>
                </View>
              ))}
            </View>
          );
        })}
        <Text style={[T.small, { paddingTop: 12 }]}>{t('times.method', { m: methodLabel(method, lang) })}</Text>
      </ScrollView>
    </SafeAreaView>
  );
}
