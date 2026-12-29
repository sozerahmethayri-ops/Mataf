// Namaz vakitleri (tam ekran): resimli gökyüzü (güneş ve ayın yeri), sonraki vakit, günün vakitleri, güneş/ay/konum
// ayrıntısı, 7 günlük çizelge, yaklaşan mübarek günler ve ilgili ayarlar.
import { router } from 'expo-router';
import { useMemo } from 'react';
import { Text, View } from 'react-native';
import { getTimes } from 'suncalc';

import { Icon, type IconName } from '@/components/Icon';
import { KerahatTimes } from '@/components/KerahatTimes';
import { GoldFrame } from '@/components/PenDraw';
import { PlaceChips } from '@/components/PlaceChips';
import { SkyScene } from '@/components/SkyScene';
import { TesrikNote, tesrikActive } from '@/components/TesrikNote';
import { WidgetPinRow } from '@/components/WidgetPinRow';
import { InkLine, InkView } from '@/components/ink';
import { Header, ListRow, Screen, SectionTitle, T } from '@/components/ui';
import { C, fs, hs } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { capital, dateText, duration, inDays, percent } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { HIJRI_MONTHS, hijriText, toHijri, upcomingSpecials } from '@/services/hijri';
import { PRAYERS, fmtTime, methodLabel, nextPrayer, shownDay, times, type PrayerKey } from '@/services/prayer';
import { usePrayerPlace } from '@/services/prayerPlace';
import { altitudeText, directionText, moonPhaseName, skyNow } from '@/services/sky';
import { sceneKind } from '@/services/skyScene';
import { useAt, useNow } from '@/services/useNow';
import { Countdown } from './HomePrayer';

const L = {
  here: { tr: 'Konumum', en: 'My location', ar: 'موقعي' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
  week: { tr: '7 günlük çizelge', en: 'Next 7 days', ar: 'الأيام السبعة القادمة' },
  month: { tr: '30 günlük çizelge', en: 'Next 30 days', ar: 'جدول 30 يومًا' },
  monthSub: { tr: 'Altı vakit bir arada; Ramazan imsakiyesi de burada', en: 'All six times together, and the Ramadan timetable', ar: 'المواقيت الستة معًا، وإمساكية رمضان أيضًا' },
  kerahat: { tr: 'Kerahat vakitleri', en: 'Disliked times', ar: 'أوقات الكراهة' },
  kerahatRow: { tr: 'Bu vakitlerde hangi namaz kılınmaz?', en: 'Which prayers are not offered then?', ar: 'أي الصلوات لا تُصلَّى فيها؟' },
  special: { tr: 'Mübarek gün ve geceler', en: 'Blessed days and nights', ar: 'الأيام والليالي المباركة' },
  night: { tr: 'akşamı', en: 'evening', ar: 'مساءً' },
  tonight: { tr: 'Bu gece', en: 'Tonight', ar: 'الليلة' },
  shift: { tr: 'Tarihler Ümmü’l-Kurâ takvimine göredir; Diyanet takviminde ya da hilal ilanıyla bir gün değişebilir.', en: 'Dates follow the Umm al-Qura calendar; your country’s calendar or a moon sighting may shift them by one day.', ar: 'التواريخ حسب تقويم أم القرى، وقد تختلف يومًا واحدًا حسب رؤية الهلال أو تقويم بلدك.' },
  waiting: { tr: 'Konum alınıyor…', en: 'Getting location…', ar: 'جارٍ تحديد الموقع…' },
  mosque: { tr: 'En yakın cami', en: 'Nearest mosque', ar: 'أقرب مسجد' },
  mosqueSub: { tr: 'Mesafe, yön ve uygulama içinde yol tarifi', en: 'Distance, direction and in-app directions', ar: 'المسافة والاتجاه والمسار' },
  notif: { tr: 'Ezan bildirimleri', en: 'Adhan notifications', ar: 'إشعارات الأذان' },
  notifSub: { tr: 'Ezandan önce hatırlatma, ses, kendi ezan kaydınız', en: 'Reminder before adhan, sound, your own adhan', ar: 'تذكير قبل الأذان، الصوت' },
  imsak: { tr: 'İmsak', en: 'Fajr', ar: 'الفجر' },
  aksam: { tr: 'Akşam', en: 'Maghrib', ar: 'المغرب' },
  skyTitle: { tr: 'Güneş, ay ve konum', en: 'Sun, moon and location', ar: 'الشمس والقمر والموقع' },
  sun: { tr: 'Güneş', en: 'Sun', ar: 'الشمس' },
  moon: { tr: 'Ay', en: 'Moon', ar: 'القمر' },
  place: { tr: 'Konum', en: 'Location', ar: 'الموقع' },
  rise: { tr: 'Doğuş', en: 'Rise', ar: 'الشروق' },
  set: { tr: 'Batış', en: 'Set', ar: 'الغروب' },
  lit: { tr: 'aydınlık', en: 'lit', ar: 'مضاء' },
  dayLen: { tr: 'gün {d}', en: 'day {d}', ar: 'النهار {d}' },
  tomorrow: { tr: 'Yarın', en: 'Tomorrow', ar: 'غدًا' },
};

/** 21,4230° K · 39,8263° D */
function coordText(lat: number, lng: number, lg: Lang) {
  const n = (v: number) => Math.abs(v).toFixed(4).replace('.', lg === 'tr' ? ',' : '.');
  const ns = lg === 'tr' ? (lat >= 0 ? 'K' : 'G') : lg === 'ar' ? (lat >= 0 ? 'ش' : 'ج') : lat >= 0 ? 'N' : 'S';
  const ew = lg === 'tr' ? (lng >= 0 ? 'D' : 'B') : lg === 'ar' ? (lng >= 0 ? 'ق' : 'غ') : lng >= 0 ? 'E' : 'W';
  return `${n(lat)}° ${ns} · ${n(lng)}° ${ew}`;
}

export default function PrayerTimes({ back = false }: { back?: boolean }) {
  const { t, lang: lg } = useI18n();
  const { place, city, setPlace, loc, method, label, waiting } = usePrayerPlace(lg);
  const [now, tick] = useNow();

  const tt = useMemo(() => times(loc.lat, loc.lng, method, now), [loc.lat, loc.lng, method, now]);
  const nx = nextPrayer(loc.lat, loc.lng, method, now);
  useAt(nx.at.getTime(), tick);
  // Yatsıdan sonra liste yarının vakitlerini gösterir (vurgulanan imsak ile üstteki saat aynı olsun)
  const day = useMemo(() => shownDay(loc.lat, loc.lng, method, now, loc.tz), [loc.lat, loc.lng, loc.tz, method, now]);
  const dayKey = now.toDateString();
  const week = useMemo(() => {
    const base = new Date(dayKey);
    return Array.from({ length: 7 }, (_, i) => {
      const d = new Date(base.getFullYear(), base.getMonth(), base.getDate() + i, 12);
      return { d, h: toHijri(d), t: times(loc.lat, loc.lng, method, d) };
    });
  }, [loc.lat, loc.lng, method, dayKey]);
  const specials = useMemo(() => upcomingSpecials(new Date(dayKey), 4), [dayKey]);
  const placeName = label === 'makkah' ? pick(L.makkah, lg) : label === 'madinah' ? pick(L.madinah, lg) : label;
  const names = useMemo(() => Object.fromEntries(PRAYERS.map((p) => [p, t(`pray.${p}` as const).split(' · ')[0]])) as Record<PrayerKey, string>, [t]);
  const minuteKey = Math.floor(now.getTime() / 60e3);
  const sky = useMemo(() => skyNow(new Date(minuteKey * 60e3), loc.lat, loc.lng), [minuteKey, loc.lat, loc.lng]);
  // Öğle saatiyle sorulur: gece yarısı verilince hesap bir önceki güne düşebiliyor
  const sunT = useMemo(() => { const d = new Date(dayKey); d.setHours(12); return getTimes(d, loc.lat, loc.lng); }, [dayKey, loc.lat, loc.lng]);
  const dayMin = sunT.sunrise && sunT.sunset ? Math.round((sunT.sunset.getTime() - sunT.sunrise.getTime()) / 60e3) : 0;
  const dayLen = dayMin > 0 ? pick(L.dayLen, lg).replace('{d}', duration(dayMin, lg)) : '';

  return (
    <Screen>
      <Header back={back} title={t('times.title')} subtitle={placeName || (waiting ? pick(L.waiting, lg) : undefined)} />
      <PlaceChips value={place} city={city} onPick={setPlace} />

      {/* Gökyüzü ve sonraki vakit */}
      <GoldFrame h={204}>
        <SkyScene now={now} lat={loc.lat} lng={loc.lng} kind={sceneKind(loc.lat, loc.lng)} height={192}
          label={`${altitudeText(sky.sun.alt, lg)}, ${directionText(sky.sun.az, lg)}. ${moonPhaseName(sky.moon.phase, lg)}`} />
      </GoldFrame>
      <InkView style={{ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 12, paddingHorizontal: 16, borderRadius: 18, backgroundColor: C.surface }}>
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={{ fontSize: fs(13), fontWeight: '600', color: C.muted }}>{t('times.next')}</Text>
          {/* Ad ve saat yan yana; sığmazsa (büyük yazı) saat alt satıra iner */}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'baseline', columnGap: 10 }}>
            <Text style={{ ...hs(22), color: C.ink }}>{names[nx.key]}</Text>
            <Text style={{ fontSize: fs(22), fontWeight: '700', color: C.accent, fontVariant: ['tabular-nums'] }}>{fmtTime(nx.at, loc.tz)}</Text>
          </View>
        </View>
        <Countdown to={nx.at} size={20} />
      </InkView>

      {tesrikActive(tt, now, nx) && <TesrikNote lang={lg} />}

      {/* Günün vakitleri */}
      <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 20, paddingHorizontal: 16 }}>
        {PRAYERS.map((p, i) => {
          const on = nx.key === p;
          return (
            <View key={p} accessible style={{ minHeight: 52, paddingVertical: 8, flexDirection: 'row', alignItems: 'center', gap: 10 }}>
              <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: on ? C.route : 'transparent' }} />
              <Text style={{ ...hs(15.5), flex: 1, color: on ? C.accent : p === 'sunrise' ? C.muted : C.ink }}>{t(`pray.${p}` as const)}</Text>
              <Text style={{ fontSize: fs(16), fontWeight: on ? '700' : '600', color: on ? C.accent : C.ink, fontVariant: ['tabular-nums'] }}>{fmtTime(day.t[p], loc.tz)}</Text>
              {i < 5 && <InkLine at="bottom" />}
            </View>
          );
        })}
      </InkView>
      <Text style={T.small}>{day.tomorrow ? `${pick(L.tomorrow, lg)} · ` : ''}{dateText(day.date, lg, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })} · {hijriText(day.date, lg)} · {t('times.method', { m: methodLabel(method, lg) })}</Text>

      {/* Kerahat vakitleri */}
      <SectionTitle>{pick(L.kerahat, lg)}</SectionTitle>
      <KerahatTimes t={day.t} tz={loc.tz} now={now} />
      <ListRow title={pick(L.kerahatRow, lg)} onPress={() => router.push('/yolda-namaz?bolum=kerahat')} left={<Icon name="sujud" color={C.accent} />} />

      {/* Güneş, ay ve konum */}
      <SectionTitle>{pick(L.skyTitle, lg)}</SectionTitle>
      <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 20, paddingHorizontal: 16 }}>
        <SkyRow icon="sun" title={`${pick(L.sun, lg)} · ${altitudeText(sky.sun.alt, lg)}, ${directionText(sky.sun.az, lg)}`}
          sub={[sunT.sunrise && `${pick(L.rise, lg)} ${fmtTime(sunT.sunrise, loc.tz)}`, sunT.sunset && `${pick(L.set, lg)} ${fmtTime(sunT.sunset, loc.tz)}`, dayLen].filter(Boolean).join(' · ')} />
        <SkyRow icon="moon" title={`${pick(L.moon, lg)} · ${moonPhaseName(sky.moon.phase, lg)}, ${percent(sky.moon.fraction * 100, lg)} ${pick(L.lit, lg)}`}
          sub={[`${altitudeText(sky.moon.alt, lg)}, ${directionText(sky.moon.az, lg)}`, sky.moonRise && `${pick(L.rise, lg)} ${fmtTime(sky.moonRise, loc.tz)}`, sky.moonSet && `${pick(L.set, lg)} ${fmtTime(sky.moonSet, loc.tz)}`].filter(Boolean).join(' · ')} />
        <SkyRow icon="pin" title={`${pick(L.place, lg)} · ${placeName || pick(L.here, lg)}`} sub={coordText(loc.lat, loc.lng, lg)} last />
      </InkView>

      {/* 7 gün */}
      <SectionTitle>{pick(L.week, lg)}</SectionTitle>
      <InkView style={{ borderRadius: 16, backgroundColor: C.surface, padding: 12, gap: 2 }}>
        <View style={{ flexDirection: 'row', paddingBottom: 6 }}>
          <Text style={[T.small, { flex: 1.6 }]} />
          <Text style={[T.small, { flex: 1, textAlign: 'end', fontWeight: '700' }]}>{pick(L.imsak, lg)}</Text>
          <Text style={[T.small, { flex: 1, textAlign: 'end', fontWeight: '700' }]}>{pick(L.aksam, lg)}</Text>
        </View>
        {week.map((w, i) => (
          <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 5 }}>
            <View style={{ flex: 1.6 }}>
              <Text style={{ fontSize: fs(13), fontWeight: i === 0 ? '700' : '500', color: C.ink }}>{dateText(w.d, lg, { weekday: 'short', day: 'numeric', month: 'short' })}</Text>
              <Text style={{ fontSize: fs(12), color: C.muted }}>{w.h.d} {HIJRI_MONTHS[lg][w.h.m - 1]}</Text>
            </View>
            <Text style={{ flex: 1, textAlign: 'end', fontSize: fs(14), color: C.ink, fontVariant: ['tabular-nums'] }}>{fmtTime(w.t.fajr, loc.tz)}</Text>
            <Text style={{ flex: 1, textAlign: 'end', fontSize: fs(14), color: C.ink, fontVariant: ['tabular-nums'] }}>{fmtTime(w.t.maghrib, loc.tz)}</Text>
          </View>
        ))}
      </InkView>

      <ListRow title={pick(L.month, lg)} subtitle={pick(L.monthSub, lg)} onPress={() => router.push('/imsakiye')} left={<Icon name="list" color={C.accent} />} />

      {/* Mübarek günler */}
      <SectionTitle>{pick(L.special, lg)}</SectionTitle>
      {specials.map((x) => (
        <View key={x.s.name.en + x.date.toDateString()} accessible style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 6 }}>
          <Icon name="moon" size={18} color={C.accent} />
          <View style={{ flex: 1 }}>
            <Text style={{ ...hs(15), color: C.ink }}>{pick(x.s.name, lg)}</Text>
            <Text style={T.small}>{dateText(x.date, lg, { day: 'numeric', month: 'long', weekday: 'long' })}{x.s.night ? ` ${pick(L.night, lg)}` : ''}</Text>
          </View>
          <Text style={{ fontSize: fs(13), fontWeight: '700', color: C.accent }}>{x.s.night && x.inDays === 0 ? pick(L.tonight, lg) : capital(inDays(x.inDays, lg), lg)}</Text>
        </View>
      ))}
      <Text style={T.small}>{pick(L.shift, lg)}</Text>

      <ListRow title={t('times.qibla')} subtitle={t('times.qiblaSub')} onPress={() => router.push('/kible')} left={<Icon name="compass" color={C.accent} />} />
      <ListRow title={pick(L.mosque, lg)} subtitle={pick(L.mosqueSub, lg)} onPress={() => router.push('/cami')} left={<Icon name="pin" color={C.accent} />} />
      <ListRow title={pick(L.notif, lg)} subtitle={pick(L.notifSub, lg)} onPress={() => router.push('/bildirimler')} left={<Icon name="bell" color={C.accent} />} />
      <WidgetPinRow />
      <ListRow title={t('settings.method')} subtitle={methodLabel(method, lg)} onPress={() => router.push('/ayarlar')} left={<Icon name="settings" color={C.muted} />} />
    </Screen>
  );
}

function SkyRow({ icon, title, sub, last }: { icon: IconName; title: string; sub: string; last?: boolean }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 12 }}>
      <Icon name={icon} size={20} color={icon === 'sun' ? C.gold : C.accent} />
      <View style={{ flex: 1, gap: 2 }}>
        <Text style={{ ...hs(15), color: C.ink }}>{title}</Text>
        {!!sub && <Text style={T.small}>{sub}</Text>}
      </View>
      {!last && <InkLine at="bottom" />}
    </View>
  );
}
