// Ana sayfa (varsayılan): üstte yakındaki İslam eserinin gerçek fotoğrafı (0.26.0; gece fotoğrafı güneş batınca,
// dokununca hikâyesi) ya da Ayarlar'dan seçilirse resimli, hareketli gökyüzü (güneş ve ay gerçek yerlerinde; Mekke'de
// Kâbe, Medine'de Yeşil Kubbe, başka yerde bir cami); fotoğraf gelene dek de gökyüzü görünür (components/HomeHero).
// Üstüne binen vakit kartı (sonraki vakte geri sayım ve günün altı vakti), yaklaşan mübarek gün ve kısayollar.
// Geri sayım kendi bileşeninde saniyede bir güncellenir.
import { router, useIsFocused } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Linking, Pressable, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { DailyDuaCard } from '@/components/DailyDuaCard';
import { FridayCard } from '@/components/FridayCard';
import { HatimCard } from '@/components/HatimCard';
import { Icon, type IconName } from '@/components/Icon';
import { PrayerLogCard } from '@/components/PrayerLogCard';
import { HomeHero } from '@/components/HomeHero';
import { TesrikNote, tesrikActive } from '@/components/TesrikNote';
import { a11y } from '@/components/ui';
import { ZikirCard } from '@/components/ZikirCard';
import { C, fs, getTextScale, isDark, shadow } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { capital, count, dateText, inDays, percent } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { askLocation } from '@/services/askLocation';
import { hajjSoon, type HajjPhase } from '@/services/hac';
import { hijriText, nextSpecial, type Upcoming } from '@/services/hijri';
import { NIGHT_ALT, landmarkFor, shotFor } from '@/services/landmarks';
import { kmTo } from '@/services/location';
import { useOnboarded } from '@/services/onboarding';
import { PRAYERS, fmtTime, nextPrayer, shownDay, times, type PrayerKey } from '@/services/prayer';
import { usePrayerPlace, type PlaceId } from '@/services/prayerPlace';
import { altitudeText, directionText, moonPhaseName, skyNow } from '@/services/sky';
import { sceneKind } from '@/services/skyScene';
import { routeFor } from '@/services/tabs';
import { useTheme } from '@/services/ThemeContext';
import { useUpdate } from '@/services/update';
import { useAt, useNow } from '@/services/useNow';

const L = {
  until: { tr: '{p} vaktine kalan', en: 'Until {p}', ar: 'المتبقي حتى {p}' },
  here: { tr: 'Konumum', en: 'My location', ar: 'موقعي' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
  waiting: { tr: 'Konum alınıyor…', en: 'Getting location…', ar: 'جارٍ تحديد الموقع…' },
  noPerm: { tr: 'Mekke vakitleri · Konuma izin ver', en: 'Makkah times · Allow location', ar: 'مواقيت مكة · اسمح بالموقع' },
  off: { tr: 'Mekke vakitleri · Telefonun konumunu aç', en: 'Makkah times · Turn on location', ar: 'مواقيت مكة · شغّل الموقع' },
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
  const { place, setPlace, loc, method, label, denied, off, waiting } = usePrayerPlace(lg, useOnboarded());
  const [now, tick] = useNow(20000);

  const tt = useMemo(() => times(loc.lat, loc.lng, method, now), [loc.lat, loc.lng, method, now]);
  const nx = nextPrayer(loc.lat, loc.lng, method, now);
  useAt(nx.at.getTime(), tick); // vakit girince kart sıradaki vakte hemen geçer
  const day = useMemo(() => shownDay(loc.lat, loc.lng, method, now, loc.tz), [loc.lat, loc.lng, loc.tz, method, now]);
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
  const focused = useIsFocused();
  const { width: winW, fontScale } = useWindowDimensions();
  // Büyük yazıda ve dar ekranda ("görüntü boyutu" büyütülmüş telefon ≈ 320 dp) altı vakit iki satıra (3 + 3) iner;
  // tek satırda saatler kesiliyordu ("02:…")
  const twoRows = getTextScale() > 1.1 || (winW - 62) / 6 - 4 < fs(15) * fontScale * 2.8;
  // Geri sayıma kalan genişlik: ekran − kenarlar − yandaki saat (çok büyük yazıda "00:33:1 / 0" diye bölünüyordu)
  const countW = winW - 78 - fs(26) * 2.9;
  // Üstteki fotoğraf: konum alınırken gösterilmez (önce Mekke, sonra asıl yer gelip fotoğraf iki kez değişmesin)
  const heroPhoto = (theme.hero ?? 'photo') === 'photo' && !(place === 'auto' && waiting);
  const night = sky.sun.alt < NIGHT_ALT;
  const lm = useMemo(() => (heroPhoto ? landmarkFor({ lat: loc.lat, lng: loc.lng }, new Date(dayKey), night) : null), [heroPhoto, loc.lat, loc.lng, dayKey, night]);
  const shot = lm ? shotFor(lm, sky.sun.alt) : null;
  const skyLabel = `${pick(L.sunWord, lg)}: ${altitudeText(sky.sun.alt, lg)}, ${directionText(sky.sun.az, lg)}. ${pick(L.moonWord, lg)}: ${moonPhaseName(sky.moon.phase, lg)}, ${percent(sky.moon.fraction * 100, lg)}${sky.moon.alt < 0 ? `, ${pick(L.moonDown, lg)}` : ''}.`;
  return (
    <ScrollView style={{ flex: 1, backgroundColor: C.bg }} contentContainerStyle={{ paddingBottom: 28 }}>
      {focused && <StatusBar style="light" />}
      {/* Fotoğraf ya da resimli gökyüzü: yer seçimi ve tarih üstünde */}
      <HomeHero key={shot?.key ?? 'sky'} lm={lm} shot={shot} lang={lg} now={now} lat={loc.lat} lng={loc.lng} kind={sceneKind(loc.lat, loc.lng)}
        height={320 + insets.top} label={skyLabel} overlap={34} style={{ borderBottomLeftRadius: 32, borderBottomRightRadius: 32 }}>
        {(sp) => (
          <View style={{ paddingTop: insets.top + 10, paddingHorizontal: 16, gap: 8 }} pointerEvents="box-none">
            {/* Yer ve tarih çipleri: sığmazsa tarih alt satıra iner (kesilmez) */}
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'flex-start', justifyContent: 'space-between', gap: 8 }} pointerEvents="box-none">
              <Pressable onPress={() => setPickOpen((v) => !v)} {...a11y('button', { expanded: pickOpen })}
                accessibilityLabel={`${placeLabel}. ${pick(L.change, lg)}`}
                style={{ minHeight: 44, maxWidth: '100%', paddingHorizontal: 14, borderRadius: 22, flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: sp.glass, borderWidth: 1, borderColor: sp.glassBorder }}>
                <Icon name={place === 'auto' ? 'locate' : 'pin'} size={14} color={sp.text} />
                <Text style={{ flexShrink: 1, fontSize: fs(14), fontWeight: '700', color: sp.text }} numberOfLines={1}>{placeLabel}</Text>
                <Icon name={pickOpen ? 'chevUp' : 'chevDown'} size={14} color={sp.text} />
              </Pressable>
              <View style={{ maxWidth: '100%', paddingVertical: 6, paddingHorizontal: 12, borderRadius: 16, backgroundColor: sp.glass, borderWidth: 1, borderColor: sp.glassBorder }}>
                <Text style={{ fontSize: fs(13.5), fontWeight: '800', color: sp.text }} numberOfLines={1}>{hijriText(now, lg)}</Text>
                <Text style={{ fontSize: fs(11.5), fontWeight: '600', color: sp.textSoft }} numberOfLines={1}>{greg}</Text>
              </View>
            </View>
            {pickOpen && (
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
                {(['auto', 'makkah', 'madinah'] as PlaceId[]).map((p) => {
                  const on = p === place;
                  return (
                    <Pressable key={p} onPress={() => { setPlace(p); setPickOpen(false); }} {...a11y('radio', { checked: on })}
                      style={{ minHeight: 44, paddingHorizontal: 16, borderRadius: 22, flexDirection: 'row', alignItems: 'center', gap: 5, backgroundColor: on ? '#FFFFFF' : sp.glass, borderWidth: 1, borderColor: on ? '#FFFFFF' : sp.glassBorder }}>
                      {p === 'auto' && <Icon name="locate" size={13} color={on ? '#1D2735' : sp.text} />}
                      <Text style={{ fontSize: fs(14), fontWeight: '700', color: on ? '#1D2735' : sp.text }} numberOfLines={1}>{pick(p === 'auto' ? L.here : L[p], lg)}</Text>
                    </Pressable>
                  );
                })}
              </View>
            )}
            {place === 'auto' && denied ? (
              <Pressable onPress={allow} disabled={asking} accessibilityRole="button"
                style={{ alignSelf: 'flex-start', minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: 14, paddingVertical: 6, borderRadius: 22, backgroundColor: '#FFFFFF' }}>
                <Icon name="locate" size={15} color="#1D2735" />
                <Text style={{ flexShrink: 1, fontSize: fs(14), fontWeight: '700', color: '#1D2735' }}>{pick(asking ? L.waiting : off ? L.off : L.noPerm, lg)}</Text>
              </Pressable>
            ) : place === 'auto' && waiting ? (
              <Text style={{ alignSelf: 'flex-start', fontSize: fs(12), fontWeight: '600', color: sp.text, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 12, backgroundColor: sp.glass, overflow: 'hidden' }} numberOfLines={2}>{pick(L.waiting, lg)}</Text>
            ) : null}
          </View>
        )}
      </HomeHero>

      <View style={{ paddingHorizontal: 16, gap: 16 }}>
        {/* Vakit kartı: sonraki vakte geri sayım ve günün altı vakti (sahnenin üstüne biner) */}
        <Pressable onPress={() => router.push('/vakitler')} accessibilityRole="button" accessibilityHint={pick(L.all, lg)}
          style={[{ marginTop: -34, borderRadius: 24, backgroundColor: isDark() ? C.surface : C.bg, borderWidth: 1, borderColor: C.border, paddingTop: 16, paddingBottom: 12, paddingHorizontal: 14, gap: 12 }, shadow]}>
          <View style={{ flexDirection: 'row', alignItems: 'flex-end', justifyContent: 'space-between', gap: 10, paddingHorizontal: 4 }}>
            <View style={{ flexShrink: 1, gap: 1 }}>
              <Text style={{ fontSize: fs(13.5), color: C.muted, fontWeight: '600' }} numberOfLines={2}>{pick(L.until, lg).replace('{p}', names[nx.key])}</Text>
              <Countdown to={nx.at} size={36} maxWidth={countW} />
            </View>
            <View style={{ alignItems: 'flex-end', paddingBottom: 4 }}>
              <Text style={{ fontSize: fs(26), color: C.accent, fontWeight: '800', fontVariant: ['tabular-nums'] }}>{fmtTime(nx.at, loc.tz)}</Text>
            </View>
          </View>
          {day.tomorrow && (
            <Text style={{ fontSize: fs(12), fontWeight: '700', color: C.muted, paddingHorizontal: 4, marginBottom: -6 }} numberOfLines={1}>{pick(L.tomorrowTimes, lg)}</Text>
          )}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', rowGap: 6 }}>
            {PRAYERS.map((p) => {
              const on = nx.key === p;
              const past = !on && !day.tomorrow && day.t[p] < now;
              return (
                <View key={p} style={{ width: twoRows ? '33.333%' : '16.666%', paddingHorizontal: 2 }}>
                  <View style={{ paddingVertical: 9, borderRadius: 16, alignItems: 'center', gap: 3, backgroundColor: on ? C.accent : 'transparent' }}>
                    <Text style={{ fontSize: fs(11.5), fontWeight: '600', color: on ? C.onAccent : past ? C.muted : C.ink2 }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.75}>{names[p]}</Text>
                    <Text style={{ fontSize: fs(15), fontWeight: '700', color: on ? C.onAccent : past ? C.muted : C.ink, fontVariant: ['tabular-nums'] }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.75}>{fmtTime(day.t[p], loc.tz)}</Text>
                  </View>
                </View>
              );
            })}
          </View>
        </Pressable>

      {upd && (
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 8, paddingStart: 14, paddingEnd: 4, borderRadius: 16, backgroundColor: C.userTint }}>
          <Icon name="refresh" size={18} color={C.user} />
          <Text style={{ flex: 1, fontSize: fs(13.5), fontWeight: '600', color: C.ink }}>{pick(L.update, lg).replace('{v}', upd.version)}</Text>
          <Pressable onPress={() => Linking.openURL(upd.apk)} accessibilityRole="button" style={{ minHeight: 44, paddingHorizontal: 18, borderRadius: 22, backgroundColor: C.user, justifyContent: 'center' }}>
            <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.onStatus }}>{pick(L.download, lg)}</Text>
          </Pressable>
          <Pressable onPress={later} accessibilityRole="button" accessibilityLabel={pick(L.later, lg)} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="close" size={16} color={C.muted} />
          </Pressable>
        </View>
      )}

      {special && special.inDays <= 60 && (
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 12, paddingHorizontal: 14, borderRadius: 16, backgroundColor: C.surface }}>
          <Icon name="moon" size={18} color={C.greenText} />
          <Text style={{ flex: 1, fontSize: fs(14), fontWeight: '700', color: C.ink }}>{pick(special.s.name, lg)}</Text>
          <Text style={{ fontSize: fs(13), color: C.greenText, fontWeight: '700' }}>{specialWhen(special, lg)}</Text>
        </View>
      )}

      {tesrikActive(tt, now, nx) && <TesrikNote lang={lg} />}

      {hajj && (
        <Pressable onPress={() => router.push((hajj.phase.kind === 'during' && hajj.phase.dh >= 10 ? '/cemerat' : '/hac') as never)} accessibilityRole="button"
          style={{ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 12, paddingHorizontal: 14, borderRadius: 16, backgroundColor: C.accentSoft, borderWidth: 1, borderColor: C.accent }}>
          <Icon name={hajj.phase.kind === 'during' && hajj.phase.dh >= 10 ? 'flag' : 'sun'} size={20} color={C.accent} />
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={{ fontSize: fs(14.5), fontWeight: '700', color: C.ink }}>{hajjTitle(hajj.phase, lg)}</Text>
            <Text style={{ fontSize: fs(12.5), color: C.accent, fontWeight: '700' }}>{pick(hajj.phase.kind === 'during' && hajj.phase.dh >= 10 ? L.hajjJamarat : L.hajjGuide, lg)} ›</Text>
          </View>
        </Pressable>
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
      {/* Her gün dönülen yerler: cuma (yalnız cuma), bugünkü namazlar, hatim planı (varsa), zikir hedefi (zikir yapılıyorsa), günün duası */}
      <FridayCard now={now} dhuhr={tt.dhuhr} maghrib={tt.maghrib} tz={loc.tz} lg={lg} />
      <PrayerLogCard times={tt} now={now} lg={lg} />
      <HatimCard now={now} lg={lg} />
      <ZikirCard lg={lg} />
      <DailyDuaCard now={now} lg={lg} />
      <Pressable onPress={() => router.push('/vakitler')} accessibilityRole="link" style={{ alignSelf: 'center', minHeight: 44, paddingHorizontal: 16, justifyContent: 'center' }}>
        <Text style={{ fontSize: fs(13), color: C.accent, fontWeight: '700' }}>{pick(L.all, lg)} ›</Text>
      </Pressable>
      </View>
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
  return <Text numberOfLines={1} style={{ fontSize: Math.min(fs(size), Math.floor(maxWidth / 4.4)), fontWeight: '700', color: C.ink, fontVariant: ['tabular-nums'], letterSpacing: -0.5 }}>{p(h)}:{p(m)}:{p(s)}</Text>;
}

/** Kısayol: simge ve ad yan yana, yarım genişlik. Renkli simge zemini yok (şablon gibi duruyordu, 0.13.5); yalnız Acil kırmızı. */
function Shortcut({ icon, label, onPress, tint }: { icon: IconName; label: string; onPress: () => void; tint?: string }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" accessibilityLabel={label}
      style={({ pressed }) => ({ flexGrow: 1, flexBasis: '40%', minHeight: 52, flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 14, borderRadius: 14, backgroundColor: C.surface, opacity: pressed ? 0.7 : 1 })}>
      <Icon name={icon} size={20} color={tint ?? C.accent} />
      <Text style={{ flexShrink: 1, paddingVertical: 6, fontSize: fs(15), color: tint ?? C.ink, fontWeight: '600' }} numberOfLines={2}>{label}</Text>
    </Pressable>
  );
}
