// En yakın cami: konuma göre liste, yön oku ve uygulama içi yol tarifi (arama: services/mosques).
import * as Location from 'expo-location';
import { router } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, AppState, Linking, Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Svg, { Path } from 'react-native-svg';

import { Icon } from '@/components/Icon';
import { MosqueMap } from '@/components/MosqueMap';
import { GoldEdges, InkPressable, InkView } from '@/components/ink';
import { Btn, Card, Header, T, ago } from '@/components/ui';
import { C, fs, hs, shadow } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance, duration } from '@/i18n/format';
import { askLocation } from '@/services/askLocation';
import { useHeading, within } from '@/services/location';
import { useMethod } from '@/services/method';
import { searchMosques } from '@/services/mosqueStore';
import { distanceM, relocate, walkMinutes, type LatLng, type Mosque, type SearchResult } from '@/services/mosques';
import { walkRoute } from '@/services/osm';
import { fmtTime, methodAt, nextPrayer } from '@/services/prayer';
import { useNow } from '@/services/useNow';

const L = {
  title: { tr: 'En yakın cami', en: 'Nearest mosque', ar: 'أقرب مسجد' },
  locating: { tr: 'Konumunuz alınıyor…', en: 'Getting your location…', ar: 'جارٍ تحديد موقعك…' },
  searching: { tr: 'Çevrenizdeki camiler aranıyor…', en: 'Searching for mosques around you…', ar: 'جارٍ البحث عن المساجد القريبة…' },
  denied: { tr: 'En yakın camiyi bulmak için konum izni gerekiyor.', en: 'Location permission is needed to find the nearest mosque.', ar: 'يلزم إذن الموقع للعثور على أقرب مسجد.' },
  allow: { tr: 'Konuma izin ver', en: 'Allow location', ar: 'اسمح بالموقع' },
  nopos: { tr: 'Konumunuz alınamadı. Telefonun konumunu açın ya da açık alanda tekrar deneyin.', en: 'Could not get your location. Turn on location or try again outdoors.', ar: 'تعذّر تحديد موقعك. شغّل خدمة الموقع أو حاول في مكان مفتوح.' },
  error: { tr: 'Camiler yüklenemedi. İnternet bağlantınızı kontrol edip tekrar deneyin.', en: 'Could not load mosques. Check your connection and try again.', ar: 'تعذّر تحميل المساجد. تحقق من الاتصال وحاول مرة أخرى.' },
  empty: { tr: '60 km içinde kayıtlı cami bulunamadı. Kıble yönüne dönerek namazınızı kılabilirsiniz.', en: 'No mosque is recorded within 60 km. You can pray facing the Qibla.', ar: 'لا يوجد مسجد مسجّل ضمن 60 كم. يمكنك الصلاة باتجاه القبلة.' },
  offline: { tr: 'İnternet yok: son aramadaki camiler gösteriliyor', en: 'Offline: showing mosques from your last search', ar: 'لا يوجد اتصال: تُعرض مساجد آخر بحث' },
  directions: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  route: { tr: 'Rotayı haritada göster', en: 'Show the route on the map', ar: 'اعرض المسار على الخريطة' },
  walk: { tr: '≈\u00a0{d} yürüme', en: '≈\u00a0{d} walk', ar: '≈\u00a0{d} سيرًا' },
  others: { tr: 'Diğer yakın camiler', en: 'Other mosques nearby', ar: 'مساجد قريبة أخرى' },
  unnamed: { tr: 'İsimsiz cami', en: 'Unnamed mosque', ar: 'مسجد بلا اسم' },
  mosque: { tr: 'Cami', en: 'Mosque', ar: 'مسجد' },
  musalla: { tr: 'Mescit / namazgâh', en: 'Prayer place (musalla)', ar: 'مصلى' },
  multifaith: { tr: 'İbadet odası (çok inançlı)', en: 'Multi-faith prayer room', ar: 'غرفة صلاة متعددة الأديان' },
  wheelchair: { tr: 'Tekerlekli sandalyeye uygun', en: 'Wheelchair accessible', ar: 'مهيأ للكراسي المتحركة' },
  hours: { tr: 'Saatler', en: 'Hours', ar: 'الأوقات' },
  missing: { tr: 'Bildiğiniz bir cami listede yok mu? Haritaya not bırakın', en: 'Know a mosque that is missing? Leave a note on the map', ar: 'هل تعرف مسجدًا غير موجود؟ اترك ملاحظة على الخريطة' },
  next: { tr: 'Sıradaki vakit', en: 'Next prayer', ar: 'الصلاة القادمة' },
  qibla: { tr: 'Kıble pusulası', en: 'Qibla compass', ar: 'بوصلة القبلة' },
  noHeading: { tr: 'Ok kuzeye göre; telefonu düz tutunca yönünüze döner', en: 'Arrow relative to north; hold the phone flat to follow your heading', ar: 'السهم بالنسبة للشمال؛ أمسك الهاتف مستويًا ليتبع اتجاهك' },
  accuracy: { tr: 'Konum ±{d}', en: 'Location ±{d}', ar: 'الدقة ±{d}' },
  osm: { tr: '© OpenStreetMap katkıcıları · Veriyi gönüllüler girer; bazı camiler eksik olabilir.', en: '© OpenStreetMap contributors · Volunteer data; some mosques may be missing.', ar: '© مساهمو OpenStreetMap · بيانات تطوعية وقد تنقص بعض المساجد.' },
} satisfies Record<string, ML>;
const PRAYER_NAMES: Record<string, ML> = {
  fajr: { tr: 'Sabah', en: 'Fajr', ar: 'الفجر' }, sunrise: { tr: 'Güneş', en: 'Sunrise', ar: 'الشروق' }, dhuhr: { tr: 'Öğle', en: 'Dhuhr', ar: 'الظهر' },
  asr: { tr: 'İkindi', en: 'Asr', ar: 'العصر' }, maghrib: { tr: 'Akşam', en: 'Maghrib', ar: 'المغرب' }, isha: { tr: 'Yatsı', en: 'Isha', ar: 'العشاء' },
};

type State = 'locating' | 'searching' | 'ready' | 'denied' | 'nopos' | 'error';

export default function NearestMosque() {
  const { t, lang } = useI18n();
  const insets = useSafeAreaInsets();
  const heading = useHeading(true);
  const [state, setState] = useState<State>('locating');
  const [pos, setPos] = useState<(LatLng & { acc?: number }) | null>(null);
  const [result, setResult] = useState<SearchResult | null>(null);
  const [selId, setSelId] = useState<string | undefined>(undefined);
  const [route, setRoute] = useState<{ latitude: number; longitude: number }[] | undefined>(undefined);
  const [attempt, setAttempt] = useState(0);
  const chosen = useMethod();
  const [now] = useNow();
  const searchedAt = useRef<LatLng | null>(null);

  // Konum: önce son bilinen (anında), sonra güncel; yürürken izlenir. 1 km'den fazla uzaklaşınca yeniden aranır.
  useEffect(() => {
    let alive = true;
    let busy = false;
    let sub: Location.LocationSubscription | undefined;
    searchedAt.current = null;
    const search = (o: LatLng) => {
      if (busy) return;
      busy = true;
      searchedAt.current = o;
      setState((s) => (s === 'ready' ? s : 'searching'));
      searchMosques(o, lang)
        .then((r) => { if (alive) { setResult(r); setState('ready'); } })
        .catch(() => { if (alive) setState('error'); })
        .finally(() => { busy = false; });
    };
    const onPos = (l: Location.LocationObject) => {
      if (!alive) return;
      const o = { lat: l.coords.latitude, lng: l.coords.longitude, acc: l.coords.accuracy ?? undefined };
      setPos(o);
      if (!searchedAt.current || distanceM(searchedAt.current, o) > 1000) search(o);
    };
    (async () => {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (!alive) return;
      if (status !== 'granted') { setState('denied'); return; }
      const last = await Location.getLastKnownPositionAsync({ maxAge: 10 * 60e3 }).catch(() => null);
      if (last) onPos(last);
      const cur = await within(Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced }), 20000).catch(() => null)
        ?? (last ? null : await Location.getLastKnownPositionAsync().catch(() => null));
      if (cur) onPos(cur);
      else if (!last && alive) { setState('nopos'); return; }
      const s = await Location.watchPositionAsync({ accuracy: Location.Accuracy.High, distanceInterval: 5 }, onPos);
      if (alive) sub = s; else s.remove();
    })().catch(() => { if (alive) setState('nopos'); });
    return () => { alive = false; sub?.remove(); };
  }, [attempt, lang]);

  const list: Mosque[] = result && pos ? relocate(result.mosques, pos) : result?.mosques ?? [];
  const sel = list.find((m) => m.id === selId) ?? list[0];
  const np = pos ? nextPrayer(pos.lat, pos.lng, methodAt(pos.lat, pos.lng, chosen), now) : null;
  const walk = (m: Mosque) => pick(L.walk, lang).replace('{d}', duration(walkMinutes(m.dist), lang));
  const kindLabel = (m: Mosque) => pick(m.kind === 'musalla' ? L.musalla : m.kind === 'multifaith' ? L.multifaith : L.mosque, lang);
  const nameOf = (m: Mosque) => m.name || pick(L.unnamed, lang);
  const rel = (m: Mosque) => (heading != null ? m.bearing - heading : m.bearing);

  const [routing, setRouting] = useState(false);
  const showRoute = async () => {
    if (!pos || !sel) return;
    setRouting(true);
    try {
      const r = await walkRoute(pos, sel);
      setRoute(r.coords);
    } catch {
      // Yürüyüş rotası alınamazsa düz çizgi: yön ve uzaklık yine görünsün
      setRoute([{ latitude: pos.lat, longitude: pos.lng }, { latitude: sel.lat, longitude: sel.lng }]);
    } finally {
      setRouting(false);
    }
  };
  const retry = () => { setResult(null); setRoute(undefined); setState('locating'); setAttempt((a) => a + 1); };
  // Kullanıcı izni telefonun ayarlarından açıp döndüyse arama kendiliğinden başlar
  useEffect(() => {
    if (state !== 'denied') return;
    const app = AppState.addEventListener('change', (st) => {
      if (st === 'active') Location.getForegroundPermissionsAsync().then((p) => { if (p.granted) retry(); }).catch(() => undefined);
    });
    return () => app.remove();
  }, [state]);
  const allow = () => { askLocation(t, lang).then((ok) => { if (ok) retry(); }).catch(() => undefined); };
  const go = () => { if (sel) router.push({ pathname: '/rota', params: { to: `${sel.lat.toFixed(6)},${sel.lng.toFixed(6)}`, name: nameOf(sel), mode: 'walk' } }); };

  return (
    <View style={{ flex: 1 }}>
      <View style={{ paddingTop: insets.top, paddingHorizontal: 16, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lang)} subtitle={pos?.acc ? pick(L.accuracy, lang).replace('{d}', distance(pos.acc, lang)) : undefined} />
      </View>

      {(state === 'locating' || state === 'searching') && !result ? (
        <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', gap: 14, padding: 24 }}>
          <ActivityIndicator size="large" color={C.greenText} />
          <Text style={T.body}>{pick(state === 'locating' ? L.locating : L.searching, lang)}</Text>
        </View>
      ) : state === 'denied' ? (
        <View style={{ padding: 16, gap: 12 }}>
          <Text style={T.body}>{pick(L.denied, lang)}</Text>
          <Btn title={pick(L.allow, lang)} icon="locate" onPress={allow} />
          <Btn title={pick(L.qibla, lang)} kind="secondary" icon="compass" onPress={() => router.push('/kible')} />
        </View>
      ) : (state === 'error' || state === 'nopos') && !result ? (
        <View style={{ padding: 16, gap: 12 }}>
          <Text style={T.body}>{pick(state === 'nopos' ? L.nopos : L.error, lang)}</Text>
          <Btn title={t('common.retry')} onPress={retry} />
          <Btn title={pick(L.qibla, lang)} kind="secondary" icon="compass" onPress={() => router.push('/kible')} />
        </View>
      ) : (
        <ScrollView contentContainerStyle={{ paddingBottom: insets.bottom + 24 }}>
          {pos && list.length > 0 && (
            <View style={{ height: 300 }}>
              <MosqueMap user={pos} mosques={list} selectedId={sel?.id} route={route} onSelect={(id) => { setSelId(id); setRoute(undefined); }} />
              <GoldEdges />
            </View>
          )}
          <View style={{ padding: 16, gap: 12 }}>
            {result?.offline && (
              <InkView style={{ padding: 10, borderRadius: 12, backgroundColor: C.limitedTint }}>
                <Text style={{ fontSize: fs(13), fontWeight: '600', color: C.limited }}>{pick(L.offline, lang)} ({ago(result.at, t, lang)})</Text>
              </InkView>
            )}
            {np && (
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <Icon name="clock" size={16} color={C.muted} />
                <Text style={T.muted}>{pick(L.next, lang)}: <Text style={{ color: C.ink, fontWeight: '700' }}>{pick(PRAYER_NAMES[np.key], lang)} {fmtTime(np.at)}</Text> · {duration((np.at.getTime() - now.getTime()) / 60000, lang)}</Text>
              </View>
            )}

            {sel ? (
              <InkView style={[{ borderRadius: 22, backgroundColor: C.green, padding: 16, gap: 14 }, shadow]}>
                <View style={{ flexDirection: 'row', alignItems: 'center', gap: 14 }}>
                  <Arrow deg={rel(sel)} size={68} color="#FFFFFF" bg="rgba(255,255,255,0.16)" />
                  <View style={{ flex: 1, gap: 2 }}>
                    <Text style={{ ...hs(19), color: '#FFFFFF' }}>{nameOf(sel)}</Text>
                    <Text style={{ color: '#D8F0E0', fontSize: fs(13) }}>{kindLabel(sel)}</Text>
                    <Text style={{ color: '#FFFFFF', fontSize: fs(28), fontWeight: '800', marginTop: 4 }}>{distance(sel.dist, lang)}</Text>
                    <Text style={{ color: '#D8F0E0', fontSize: fs(13) }}>{walk(sel)}</Text>
                  </View>
                </View>
                {heading == null && <Text style={{ color: '#D8F0E0', fontSize: fs(11.5) }}>{pick(L.noHeading, lang)}</Text>}
                {(sel.wheelchair || sel.hours) && (
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
                    {sel.wheelchair ? <Pill text={pick(L.wheelchair, lang)} /> : null}
                    {sel.hours ? <Pill text={`${pick(L.hours, lang)}: ${sel.hours}`} /> : null}
                  </View>
                )}
                <View style={{ flexDirection: 'row', gap: 10 }}>
                  <InkPressable onPress={go} accessibilityRole="button"
                    style={{ flex: 1, minHeight: 48, borderRadius: 24, backgroundColor: '#FFFFFF', flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8 }}>
                    <Icon name="nav" size={18} color={C.green} />
                    <Text style={{ ...hs(15), color: C.green }}>{pick(L.directions, lang)}</Text>
                  </InkPressable>
                  <InkPressable onPress={showRoute} accessibilityRole="button" accessibilityLabel={pick(L.route, lang)} disabled={routing}
                    style={{ width: 48, height: 48, borderRadius: 24, backgroundColor: 'rgba(255,255,255,0.16)', borderWidth: 1.5, borderColor: '#FFFFFF', alignItems: 'center', justifyContent: 'center' }}>
                    {routing ? <ActivityIndicator color="#FFFFFF" /> : <Icon name="map" size={20} color="#FFFFFF" />}
                  </InkPressable>
                </View>
              </InkView>
            ) : (
              <Card style={{ gap: 12 }}>
                <Text style={T.body}>{pick(L.empty, lang)}</Text>
                <Btn title={pick(L.qibla, lang)} icon="compass" onPress={() => router.push('/kible')} />
              </Card>
            )}

            {list.length > 1 && (
              <>
                <Text style={[T.section, { marginTop: 4 }]}>{pick(L.others, lang)}</Text>
                {list.slice(0, 15).filter((m) => m.id !== sel?.id).map((m) => (
                  <InkPressable key={m.id} onPress={() => { setSelId(m.id); setRoute(undefined); }} accessibilityRole="button"
                    style={{ flexDirection: 'row', alignItems: 'center', gap: 12, padding: 12, borderRadius: 16, backgroundColor: C.surface }}>
                    <Arrow deg={rel(m)} size={36} color={C.greenText} bg={C.greenTint} />
                    <View style={{ flex: 1 }}>
                      <Text style={{ ...hs(15), color: C.ink }}>{nameOf(m)}</Text>
                      <Text style={T.small}>{kindLabel(m)} · {walk(m)}</Text>
                    </View>
                    <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.ink }}>{distance(m.dist, lang)}</Text>
                  </InkPressable>
                ))}
              </>
            )}

            <Pressable onPress={() => router.push('/kible')} accessibilityRole="link" style={{ minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Icon name="compass" size={18} color={C.accent} />
              <Text style={{ color: C.accent, fontWeight: '700' }}>{pick(L.qibla, lang)}</Text>
            </Pressable>
            {pos && (
              <Pressable onPress={() => Linking.openURL(osmNoteUrl(pos.lat, pos.lng))} accessibilityRole="link"
                style={{ minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <Icon name="pin" size={18} color={C.accent} />
                <Text style={{ flex: 1, color: C.accent, fontWeight: '700' }}>{pick(L.missing, lang)}</Text>
              </Pressable>
            )}
            <Text style={T.small}>{pick(L.osm, lang)}</Text>
          </View>
        </ScrollView>
      )}
    </View>
  );
}

function Arrow({ deg, size, color, bg }: { deg: number; size: number; color: string; bg: string }) {
  return (
    <InkView style={{ width: size, height: size, borderRadius: size / 2, backgroundColor: bg, alignItems: 'center', justifyContent: 'center' }}>
      <View style={{ transform: [{ rotate: `${Math.round(deg)}deg` }] }}>
        <Svg width={size * 0.56} height={size * 0.56} viewBox="0 0 24 24">
          <Path d="M12 2 L20 11 H14.6 V22 H9.4 V11 H4 Z" fill={color} />
        </Svg>
      </View>
    </InkView>
  );
}

function Pill({ text }: { text: string }) {
  return (
    <InkView style={{ paddingHorizontal: 10, paddingVertical: 4, borderRadius: 10, backgroundColor: 'rgba(255,255,255,0.18)' }}>
      <Text style={{ color: '#FFFFFF', fontSize: fs(12), fontWeight: '600' }}>{text}</Text>
    </InkView>
  );
}

/** OpenStreetMap'te bulunduğunuz yere "eksik cami" notu bırakma sayfası (hesap gerekmez). */
function osmNoteUrl(lat: number, lng: number) {
  return `https://www.openstreetmap.org/note/new#map=19/${lat.toFixed(5)}/${lng.toFixed(5)}`;
}
