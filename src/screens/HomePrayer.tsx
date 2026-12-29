// Ana sayfa (varsayılan): üstte yer ve tarih, altında yakındaki İslam eserinin kalem çizimi (gece çizimi güneş batınca,
// dokununca hikâyesi); Ayarlar'dan gerçek fotoğrafı ya da hareketli gökyüzü çizimi seçilebilir (components/HomeHero).
// Sonra vakit kartı (sonraki vakte geri sayım ve günün altı vakti), yaklaşan mübarek gün ve kısayollar.
// Geri sayım kendi bileşeninde saniyede bir güncellenir.
import { router } from 'expo-router';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Linking, Pressable, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { DailyCard } from '@/components/DailyCard';
import { FridayCard } from '@/components/FridayCard';
import { HatimCard } from '@/components/HatimCard';
import { Icon, type IconName } from '@/components/Icon';
import { PrayerLogCard } from '@/components/PrayerLogCard';
import { HomeHero } from '@/components/HomeHero';
import { NotifBlocked } from '@/components/NotifBlocked';
import { TesrikNote, tesrikActive } from '@/components/TesrikNote';
import { InkMark, InkPressable, InkRule, InkView, Medal } from '@/components/ink';
import { PlaceChips } from '@/components/PlaceChips';
import { a11y } from '@/components/ui';
import { ZikirCard } from '@/components/ZikirCard';
import { C, fs, fsMax, fsShown, getPhoneScale, getTextScale, hs } from '@/constants/theme';
import { LANDMARK_DRAWINGS } from '@/data/landmarkAssets';
import { pick, useI18n } from '@/i18n';
import { capital, count, dateText, duration, inDays, percent } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { askLocation } from '@/services/askLocation';
import { hajjSoon, type HajjPhase } from '@/services/hac';
import { hijriText, nextSpecial, type Upcoming } from '@/services/hijri';
import { NIGHT_ALT, landmarkFor, shotFor } from '@/services/landmarks';
import { kmTo } from '@/services/location';
import { useOnboarded } from '@/services/onboarding';
import { PRAYERS, fmtTime, nextPrayer, placeDay, shownDay, times, type PrayerKey } from '@/services/prayer';
import { usePrayerPlace } from '@/services/prayerPlace';
import { fastWord, isRamadan, minutesToIftar } from '@/services/ramadan';
import { altitudeText, directionText, moonPhaseName, skyNow } from '@/services/sky';
import { sceneKind } from '@/services/skyScene';
import { routeFor } from '@/services/tabs';
import { useTheme } from '@/services/ThemeContext';
import { useUpdate } from '@/services/update';
import { useAt, useNow } from '@/services/useNow';

const L = {
  until: { tr: '{p} vaktine kalan', en: 'Until {p}', ar: 'المتبقي حتى {p}' },
  // Ramazan'da (services/ramadan)
  iftar: { tr: 'İftara kalan', en: 'Until iftar', ar: 'المتبقي على الإفطار' },
  suhoor: { tr: 'Sahurun bitmesine kalan', en: 'Until suhoor ends', ar: 'المتبقي على نهاية السحور' },
  iftarIn: { tr: 'İftara {d}', en: '{d} to iftar', ar: 'بقي {d} على الإفطار' },
  timetable: { tr: 'Ramazan imsakiyesi', en: 'Ramadan timetable', ar: 'إمساكية رمضان' },
  here: { tr: 'Konumum', en: 'My location', ar: 'موقعي' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
  waiting: { tr: 'Konum alınıyor…', en: 'Getting location…', ar: 'جارٍ تحديد الموقع…' },
  outdated: { tr: 'Saat diliminiz değişti. Vakitler hâlâ {p} için.', en: 'Your time zone has changed. Times are still for {p}.', ar: 'تغيّرت منطقتك الزمنية. المواقيت ما زالت لمدينة {p}.' },
  toHere: { tr: 'Konumuma geç', en: 'Use my location', ar: 'استخدم موقعي' },
  keep: { tr: 'Böyle kalsın', en: 'Keep as it is', ar: 'اتركها كما هي' },
  noPlace: { tr: 'Yeriniz bilinmiyor, Mekke vakitleri görünüyor.', en: 'Your place is unknown, so Makkah times are shown.', ar: 'مكانك غير معروف، لذا تظهر مواقيت مكة.' },
  noPerm: { tr: 'Konuma izin ver', en: 'Allow location', ar: 'السماح بالموقع' },
  off: { tr: 'Telefonun konumunu aç', en: 'Turn on location', ar: 'شغّل الموقع' },
  city: { tr: 'Şehir seç', en: 'Choose a city', ar: 'اختر مدينة' },
  change: { tr: 'Yeri değiştir', en: 'Change place', ar: 'تغيير المكان' },
  tomorrowTimes: { tr: 'Yarının vakitleri', en: 'Tomorrow’s times', ar: 'مواقيت الغد' },
  tonight: { tr: 'Bu gece', en: 'Tonight', ar: 'الليلة' },
  tomorrowNight: { tr: 'Yarın gece', en: 'Tomorrow night', ar: 'ليلة الغد' },
  qibla: { tr: 'Kıble', en: 'Qibla', ar: 'القبلة' },
  zikr: { tr: 'Zikir', en: 'Dhikr', ar: 'الذكر' },
  quran: { tr: 'Kur’an', en: 'Quran', ar: 'القرآن' },
  mosque: { tr: 'Cami', en: 'Mosque', ar: 'مسجد' },
  umre: { tr: 'Umre', en: 'Umrah', ar: 'العمرة' },
  tawaf: { tr: 'Tavaf', en: 'Tawaf', ar: 'الطواف' },
  hotel: { tr: 'Otelim', en: 'My hotel', ar: 'فندقي' },
  sos: { tr: 'Acil', en: 'SOS', ar: 'طوارئ' },
  rawdah: { tr: 'Ravza', en: 'Rawdah', ar: 'الروضة' },
  map: { tr: 'Harita', en: 'Map', ar: 'الخريطة' },
  all: { tr: 'Tüm vakitler', en: 'All times', ar: 'كل المواقيت' },
  sunWord: { tr: 'Güneş', en: 'Sun', ar: 'الشمس' },
  moonWord: { tr: 'Ay', en: 'Moon', ar: 'القمر' },
  lit: { tr: 'aydınlık', en: 'lit', ar: 'مضاء' },
  moonDown: { tr: 'ufkun altında', en: 'below the horizon', ar: 'تحت الأفق' },
  update: { tr: 'Yeni sürüm hazır: {v}', en: 'New version ready: {v}', ar: 'إصدار جديد جاهز: {v}' },
  download: { tr: 'İndir', en: 'Download', ar: 'تنزيل' },
  later: { tr: 'Sonra', en: 'Later', ar: 'لاحقًا' },
  hajj: { tr: 'Hac', en: 'Hajj', ar: 'الحج' },
  hajjGuide: { tr: 'Hac rehberi', en: 'Hajj guide', ar: 'دليل الحج' },
  hajjJamarat: { tr: 'Şeytan taşlama sayacı', en: 'Jamarat counter', ar: 'عداد الجمرات' },
  hajjSoon: { tr: 'Hac günleri yaklaşıyor · Arefe’ye {n}', en: 'Hajj is near · {n} to Arafah', ar: 'اقتربت أيام الحج · بقي {n} على يوم عرفة' },
  hajj8: { tr: 'Bugün Terviye: hac ihramı', en: 'Today is Tarwiyah: Hajj ihram', ar: 'اليوم يوم التروية: الإحرام بالحج' },
  hajj9: { tr: 'Bugün Arefe: Arafat vakfesi', en: 'Today is Arafah: standing at Arafat', ar: 'اليوم يوم عرفة: الوقوف بعرفة' },
  hajj10: { tr: 'Bayramın 1. günü: Akabe, kurban, tıraş', en: 'Eid day 1: al-Aqabah, sacrifice, haircut', ar: 'يوم النحر: العقبة والهدي والحلق' },
  hajj11: { tr: 'Bayramın {n}. günü: üç cemreye taş', en: 'Eid day {n}: all three Jamarat', ar: 'اليوم {n} من العيد: رمي الجمرات' },
  hajj13: { tr: 'Bayramın 4. günü: Mina’da kaldıysanız üç cemre', en: 'Eid day 4: all three Jamarat if you stayed at Mina', ar: 'رابع أيام العيد: الجمرات الثلاث لمن بقي في منى' },
};

const stripBtn = { maxWidth: '100%', minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 16, paddingVertical: 6, borderRadius: 22 } as const;
type StripAction = { label: string; onPress: () => void; icon?: IconName; disabled?: boolean };

/** Vakitlerin yeriyle ilgili soru: bir satır yazı, ana düğme ve ikinci seçenek */
function PlaceStrip({ text, main, other }: { text: string; main: StripAction; other: StripAction }) {
  return (
    <View style={{ gap: 8 }}>
      <Text style={{ fontSize: fs(13.5), fontWeight: '600', color: C.ink2 }}>{text}</Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        <InkPressable onPress={main.onPress} disabled={main.disabled} accessibilityRole="button" style={{ ...stripBtn, backgroundColor: C.fill }}>
          {main.icon && <Icon name={main.icon} size={15} color={C.onAccent} />}
          <Text style={{ ...hs(14.5), flexShrink: 1, color: C.onAccent }}>{main.label}</Text>
        </InkPressable>
        <InkPressable onPress={other.onPress} accessibilityRole="button" line={C.line} style={{ ...stripBtn, backgroundColor: C.card }}>
          {other.icon && <Icon name={other.icon} size={15} color={C.accent} />}
          <Text style={{ ...hs(14.5), flexShrink: 1, color: C.ink }}>{other.label}</Text>
        </InkPressable>
      </View>
    </View>
  );
}

/** Mübarek günün ne zaman olduğu; kandil o günün akşamı başlar ("Bu gece", "Yarın gece"). */
function specialWhen(x: Upcoming, lg: Lang) {
  if (x.s.night && x.inDays <= 1) return pick(x.inDays === 0 ? L.tonight : L.tomorrowNight, lg);
  return capital(inDays(x.inDays, lg), lg);
}

function hajjTitle(p: HajjPhase, lg: Lang) {
  if (p.kind === 'before') return pick(L.hajjSoon, lg).replace('{n}', count(p.days, 'day', lg));
  if (p.kind !== 'during') return '';
  if (p.dh === 8) return pick(L.hajj8, lg);
  if (p.dh === 9) return pick(L.hajj9, lg);
  if (p.dh === 10) return pick(L.hajj10, lg);
  if (p.dh === 13) return pick(L.hajj13, lg);
  return pick(L.hajj11, lg).replace('{n}', String(p.dh - 9));
}

export default function HomePrayer() {
  const { prefs: theme } = useTheme();
  const { t, lang: lg } = useI18n();
  const insets = useSafeAreaInsets();
  // Konum izni karşılama ekranı bitince istenir; kutuları kökteki WidgetSyncHost eşitler
  const { place, city, setPlace, keepPlace, outdated, loc, method, label, denied, off, waiting } = usePrayerPlace(lg, useOnboarded());
  const [now, tick] = useNow(20000);

  const tt = useMemo(() => times(loc.lat, loc.lng, method, now), [loc.lat, loc.lng, method, now]);
  const nx = nextPrayer(loc.lat, loc.lng, method, now);
  useAt(nx.at.getTime(), tick); // vakit girince kart sıradaki vakte hemen geçer
  const day = useMemo(() => shownDay(loc.lat, loc.lng, method, now, loc.tz), [loc.lat, loc.lng, loc.tz, method, now]);
  const fast = fastWord(nx.key, placeDay(nx.at, loc.tz));
  const toIftar = minutesToIftar(now, placeDay(now, loc.tz), tt);
  const nearMakkah = kmTo('makkah', loc) < 80;
  const pilgrim = nearMakkah || kmTo('madinah', loc) < 80;
  const dayKey = now.toDateString();
  const special = useMemo(() => nextSpecial(new Date(dayKey), 120), [dayKey]);
  const greg = dateText(now, lg, { weekday: 'long', day: 'numeric', month: 'long' });
  const hajj = useMemo(() => (nearMakkah ? hajjSoon(new Date(dayKey)) : null), [nearMakkah, dayKey]);
  const placeLabel = label === 'makkah' ? pick(L.makkah, lg) : label === 'madinah' ? pick(L.madinah, lg) : label || pick(L.here, lg);

  const names = useMemo(() => Object.fromEntries(PRAYERS.map((p) => [p, t(`pray.${p}` as const).split(' · ')[0]])) as Record<PrayerKey, string>, [t]);
  const minuteKey = Math.floor(now.getTime() / 60e3);
  const sky = useMemo(() => skyNow(new Date(minuteKey * 60e3), loc.lat, loc.lng), [minuteKey, loc.lat, loc.lng]);
  const [pickOpen, setPickOpen] = useState(false);
  const [asking, setAsking] = useState(false);
  const allow = useCallback(() => { setAsking(true); askLocation(t, lg).finally(() => setAsking(false)); }, [t, lg]);
  const [upd, later] = useUpdate();
  const { width: winW } = useWindowDimensions();
  // Büyük yazıda ve dar ekranda ("görüntü boyutu" büyütülmüş telefon ≈ 320 dp) altı vakit iki satıra (3 + 3) iner;
  // tek satırda saatler kesiliyordu ("02:…")
  const twoRows = getTextScale() > 1.1 || (winW - 62) / 6 - 4 < fsShown(15) * 2.8;
  // En uzun ad ("Maghrib") hücreye sığmazsa bütün adlar birlikte küçülür; web'de yazı kendiliğinden küçülmüyor
  const nameHead = hs(13);
  const nameW = Math.max(...PRAYERS.map((p) => names[p].length)) * nameHead.fontSize * getPhoneScale() * ('fontFamily' in nameHead ? 0.47 : 0.59);
  const nameFont = nameHead.fontSize * Math.min(1, ((winW - 62) / (twoRows ? 3 : 6) - 1) / nameW);
  // Geri sayıma kalan genişlik: ekran − kenarlar − yandaki saat (çok büyük yazıda "00:33:1 / 0" diye bölünüyordu)
  const countW = winW - 78 - fsShown(26) * 2.9;
  // Üstteki görsel: konum alınırken gösterilmez (önce Mekke, sonra asıl yer gelip görsel iki kez değişmesin)
  const hero = theme.hero ?? 'pen';
  const heroReady = hero !== 'art' && !(place === 'auto' && waiting);
  const night = sky.sun.alt < NIGHT_ALT;
  const lm = useMemo(() => (heroReady ? landmarkFor({ lat: loc.lat, lng: loc.lng }, new Date(dayKey), night, hero === 'pen' ? (id) => id in LANDMARK_DRAWINGS : undefined) : null), [heroReady, hero, loc.lat, loc.lng, dayKey, night]);
  const shot = lm ? shotFor(lm, sky.sun.alt) : null;
  const skyLabel = `${pick(L.sunWord, lg)}: ${altitudeText(sky.sun.alt, lg)}, ${directionText(sky.sun.az, lg)}. ${pick(L.moonWord, lg)}: ${moonPhaseName(sky.moon.phase, lg)}, ${percent(sky.moon.fraction * 100, lg)}${sky.moon.alt < 0 ? `, ${pick(L.moonDown, lg)}` : ''}.`;
  const hijri = hijriText(now, lg);
  const hijriDay = hijri.slice(0, hijri.indexOf(' '));
  const [area, region] = placeLabel.split(/[,،] /); // "Sultanahmet, İstanbul": tek satırda tarihi alta itiyordu
  return (
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingTop: insets.top + 8, paddingHorizontal: 16, paddingBottom: 28, gap: 14 }}>
      {/* Yer seçimi ve tarih: hicrî gün rozette; sığmazsa tarih alt satıra iner (kesilmez) */}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
        <InkPressable onPress={() => setPickOpen((v) => !v)} {...a11y('button', { expanded: pickOpen })} line={C.line}
          accessibilityLabel={`${placeLabel}. ${pick(L.change, lg)}`}
          style={{ minHeight: 44, maxWidth: '100%', paddingHorizontal: 14, paddingVertical: region ? 5 : 0, borderRadius: 22, flexDirection: 'row', alignItems: 'center', gap: region ? 8 : 6, backgroundColor: C.card }}>
          <Icon name={place === 'auto' ? 'locate' : 'pin'} size={15} color={C.accent} />
          <View style={{ flexShrink: 1 }}>
            <Text style={{ ...hs(15), color: C.ink }}>{area}</Text>
            {!!region && <Text style={{ fontSize: fs(12), fontWeight: '600', color: C.muted }}>{region}</Text>}
          </View>
          <Icon name={pickOpen ? 'chevUp' : 'chevDown'} size={14} color={C.ink} />
        </InkPressable>
        <View accessible accessibilityLabel={`${hijri}, ${greg}`} style={{ flexDirection: 'row', alignItems: 'center', gap: 6, maxWidth: '100%' }}>
          <Medal label={hijriDay} size={46} />
          <View style={{ flexShrink: 1 }}>
            <Text style={{ ...hs(14.5), color: C.ink }}>{hijri.slice(hijriDay.length + 1)}</Text>
            <Text style={{ fontSize: fs(12), fontWeight: '600', color: C.muted }}>{greg}</Text>
          </View>
        </View>
      </View>
      {pickOpen && (
        <PlaceChips value={place} city={city} onPick={(p) => { setPlace(p); setPickOpen(false); }} onOther={() => setPickOpen(false)} />
      )}
      {place === 'auto' && denied && (
        <PlaceStrip text={pick(L.noPlace, lg)} main={{ label: pick(asking ? L.waiting : off ? L.off : L.noPerm, lg), icon: 'locate', onPress: allow, disabled: asking }}
          other={{ label: pick(L.city, lg), icon: 'pin', onPress: () => router.push('/vakit-yeri') }} />
      )}
      {outdated && (
        <PlaceStrip text={pick(L.outdated, lg).replace('{p}', area)} main={{ label: pick(L.toHere, lg), icon: 'locate', onPress: () => setPlace('auto') }}
          other={{ label: pick(L.keep, lg), onPress: keepPlace }} />
      )}
      <NotifBlocked lang={lg} />

      <HomeHero key={`${hero}-${shot?.key ?? 'sky'}`} mode={hero} lm={lm} shot={shot} lang={lg} now={now} lat={loc.lat} lng={loc.lng} kind={sceneKind(loc.lat, loc.lng)} label={skyLabel} />
      <InkRule />

      {/* Vakit kartı: sonraki vakte geri sayım ve günün altı vakti */}
      <InkPressable onPress={() => router.push('/vakitler')} accessibilityRole="button" accessibilityHint={pick(L.all, lg)} line={C.line}
        style={{ borderRadius: 22, backgroundColor: C.card, paddingTop: 14, paddingBottom: 12, paddingHorizontal: 14, gap: 12 }}>
        <View style={{ flexDirection: 'row', alignItems: 'flex-end', justifyContent: 'space-between', gap: 10, paddingHorizontal: 4 }}>
          <View style={{ flexShrink: 1 }}>
            <Text style={{ ...hs(15), color: C.accent }}>{fast ? pick(L[fast], lg) : pick(L.until, lg).replace('{p}', names[nx.key])}</Text>
            <Countdown to={nx.at} size={36} maxWidth={countW} />
          </View>
          <Text style={{ fontSize: fs(26), color: C.accent, fontWeight: '800', fontVariant: ['tabular-nums'], paddingBottom: 4 }}>{fmtTime(nx.at, loc.tz)}</Text>
        </View>
        {toIftar !== null && (
          <Text style={{ fontSize: fs(13.5), fontWeight: '700', color: C.ink, paddingHorizontal: 4, marginTop: -4 }}>{pick(L.iftarIn, lg).replace('{d}', duration(toIftar, lg))}</Text>
        )}
        {day.tomorrow && (
          <Text style={{ fontSize: fs(12), fontWeight: '700', color: C.muted, paddingHorizontal: 4, marginBottom: -6 }}>{pick(L.tomorrowTimes, lg)}</Text>
        )}
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', rowGap: 6 }}>
          {PRAYERS.map((p) => {
            const on = nx.key === p;
            const past = !on && !day.tomorrow && day.t[p] < now;
            return (
              <View key={p} style={{ width: twoRows ? '33.333%' : '16.666%', paddingVertical: 8, alignItems: 'center', gap: 1 }}>
                {on && <InkMark out={twoRows ? 0 : 3} />}
                <Text style={{ ...nameHead, fontSize: nameFont, color: past ? C.muted : C.ink }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.75}>{names[p]}</Text>
                <Text style={{ fontSize: fs(15), fontWeight: '700', color: past ? C.muted : C.ink, fontVariant: ['tabular-nums'] }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.75}>{fmtTime(day.t[p], loc.tz)}</Text>
              </View>
            );
          })}
        </View>
      </InkPressable>

      {upd && (
        <InkView style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 8, paddingStart: 14, paddingEnd: 4, borderRadius: 16, backgroundColor: C.accentTint }}>
          <Icon name="refresh" size={18} color={C.accent} />
          <Text style={{ flex: 1, fontSize: fs(13.5), fontWeight: '600', color: C.ink }}>{pick(L.update, lg).replace('{v}', upd.version)}</Text>
          <InkPressable onPress={() => Linking.openURL(upd.apk)} accessibilityRole="button" style={{ minHeight: 44, paddingHorizontal: 18, borderRadius: 22, backgroundColor: C.fill, justifyContent: 'center' }}>
            <Text style={{ ...hs(14.5), color: C.onAccent }}>{pick(L.download, lg)}</Text>
          </InkPressable>
          <Pressable onPress={later} accessibilityRole="button" accessibilityLabel={pick(L.later, lg)} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="close" size={16} color={C.muted} />
          </Pressable>
        </InkView>
      )}

      {special && special.inDays <= 60 && <SpecialCard x={special} timetable={isRamadan(now) || (special.s.m === 9 && special.s.d === 1)} lg={lg} />}

      {tesrikActive(tt, now, nx) && <TesrikNote lang={lg} />}

      {hajj && (
        <InkPressable onPress={() => router.push((hajj.phase.kind === 'during' && hajj.phase.dh >= 10 ? '/cemerat' : '/hac') as never)} accessibilityRole="button"
          style={{ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 12, paddingHorizontal: 14, borderRadius: 16, backgroundColor: C.accentSoft, borderWidth: 1, borderColor: C.accent }}>
          <Icon name={hajj.phase.kind === 'during' && hajj.phase.dh >= 10 ? 'flag' : 'sun'} size={20} color={C.accent} />
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={{ ...hs(15.5), color: C.ink }}>{hajjTitle(hajj.phase, lg)}</Text>
            <Text style={{ fontSize: fs(12.5), color: C.accent, fontWeight: '700' }}>{pick(hajj.phase.kind === 'during' && hajj.phase.dh >= 10 ? L.hajjJamarat : L.hajjGuide, lg)} ›</Text>
          </View>
        </InkPressable>
      )}

      {/* Kısayollar: iki sütun, simge ve ad yan yana (sayı hep çift: 4 ya da 8) */}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
        <Shortcut icon="compass" label={pick(L.qibla, lg)} onPress={() => router.push('/kible')} />
        <Shortcut icon="beads" label={pick(L.zikr, lg)} onPress={() => router.push('/zikir')} />
        <Shortcut icon="book" label={pick(L.quran, lg)} onPress={() => router.push(routeFor('kuran', theme.tabs) as never)} />
        <Shortcut icon="pin" label={pick(L.mosque, lg)} onPress={() => router.push('/cami')} />
        {/* Mekke ya da Medine'deyken (ya da vakitler oraya göreyken) ziyaretçi kısayolları */}
        {pilgrim && nearMakkah && (hajj ? <Shortcut icon="sun" label={pick(L.hajj, lg)} onPress={() => router.push('/hac')} /> : <Shortcut icon="list" label={pick(L.umre, lg)} onPress={() => router.push('/umre')} />)}
        {pilgrim && nearMakkah && <Shortcut icon="kaaba" label={pick(L.tawaf, lg)} onPress={() => router.push('/tavaf')} />}
        {pilgrim && <Shortcut icon="hotel" label={pick(L.hotel, lg)} onPress={() => router.push('/otel')} />}
        {pilgrim && <Shortcut icon="sos" label={pick(L.sos, lg)} onPress={() => router.push('/acil')} tint={C.closed} />}
        {pilgrim && !nearMakkah && <Shortcut icon="star" label={pick(L.rawdah, lg)} onPress={() => router.push('/ravza')} />}
        {pilgrim && !nearMakkah && <Shortcut icon="map" label={pick(L.map, lg)} onPress={() => router.push(routeFor('harita', theme.tabs) as never)} />}
      </View>
      {/* Her gün dönülen yerler: cuma (yalnız cuma), bugünkü namazlar, hatim planı (varsa), zikir hedefi (zikir yapılıyorsa), günün duası ya da hadisi */}
      <FridayCard now={now} dhuhr={tt.dhuhr} maghrib={tt.maghrib} tz={loc.tz} lg={lg} />
      <PrayerLogCard times={tt} now={now} lg={lg} />
      <HatimCard now={now} lg={lg} />
      <ZikirCard lg={lg} />
      <DailyCard now={now} lg={lg} />
      <Pressable onPress={() => router.push('/vakitler')} accessibilityRole="link" style={{ alignSelf: 'center', minHeight: 44, paddingHorizontal: 16, justifyContent: 'center' }}>
        <Text style={{ ...hs(14.5), color: C.accent }}>{pick(L.all, lg)} ›</Text>
      </Pressable>
    </ScrollView>
  );
}

/** Saniyede bir güncellenen geri sayım (yalnız bu yazı yeniden çizilir). */
const nowMs = () => Date.now();
/** "ss:dd:ss" geri sayım; `maxWidth` (px) verilirse yazı o genişliğe sığacak kadar küçülür, bölünmez */
export function Countdown({ to, size = 40, maxWidth = Infinity }: { to: Date; size?: number; maxWidth?: number }) {
  const [t, setT] = useState(nowMs);
  useEffect(() => { const id = setInterval(() => setT(nowMs()), 1000); return () => clearInterval(id); }, []);
  const left = Math.max(0, to.getTime() - t);
  const h = Math.floor(left / 3600e3);
  const m = Math.floor((left % 3600e3) / 60e3);
  const s = Math.floor((left % 60e3) / 1000);
  const p = (n: number) => String(n).padStart(2, '0');
  return <Text numberOfLines={1} style={{ fontSize: fsMax(size, Math.floor(maxWidth / 4.4)), fontWeight: '700', color: C.ink, fontVariant: ['tabular-nums'], letterSpacing: -0.5 }}>{p(h)}:{p(m)}:{p(s)}</Text>;
}

/** Yaklaşan mübarek gün; Ramazan'a doğru ve Ramazan boyunca dokununca imsakiye açılır */
function SpecialCard({ x, timetable, lg }: { x: Upcoming; timetable: boolean; lg: Lang }) {
  const style = { flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 11, paddingHorizontal: 14, borderRadius: 16, backgroundColor: C.card } as const;
  const body = (
    <>
      <Icon name="moon" size={18} color={C.accent} />
      <View style={{ flex: 1, gap: 2 }}>
        <Text style={{ ...hs(15.5), color: C.ink }}>{pick(x.s.name, lg)}</Text>
        {timetable && <Text style={{ fontSize: fs(12.5), color: C.accent, fontWeight: '700' }}>{pick(L.timetable, lg)} ›</Text>}
      </View>
      <Text style={{ fontSize: fs(13), color: C.accent, fontWeight: '700' }}>{specialWhen(x, lg)}</Text>
    </>
  );
  if (!timetable) return <InkView style={style}>{body}</InkView>;
  return <InkPressable onPress={() => router.push('/imsakiye?ramazan=1')} accessibilityRole="button" style={style}>{body}</InkPressable>;
}

/** Kısayol: simge ve ad yan yana, yarım genişlik. Renkli simge zemini yok (şablon gibi duruyordu, 0.13.5); yalnız Acil kırmızı. */
function Shortcut({ icon, label, onPress, tint }: { icon: IconName; label: string; onPress: () => void; tint?: string }) {
  return (
    <InkPressable onPress={onPress} accessibilityRole="button" accessibilityLabel={label}
      style={({ pressed }) => ({ flexGrow: 1, flexBasis: '40%', minHeight: 54, flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 14, borderRadius: 14, backgroundColor: C.card, opacity: pressed ? 0.7 : 1 })}>
      <Icon name={icon} size={21} color={tint ?? C.accent} />
      <Text style={{ ...hs(16), flexShrink: 1, paddingVertical: 4, color: tint ?? C.ink }}>{label}</Text>
    </InkPressable>
  );
}
