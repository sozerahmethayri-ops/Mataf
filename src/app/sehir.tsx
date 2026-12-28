// Çevredeki yerler: Harem'in çevresindeki oteller, yemek yerleri, eczaneler, duraklar, taksi ve hastaneler (OSM, Photon).
// Yere dokununca uzaklığı ve "Yol tarifi" çıkar; haritaya uzun basınca otel kaydedilir.
import { router } from 'expo-router';
import { useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { CityMap, POI_COLORS } from '@/components/CityMap';
import { Icon } from '@/components/Icon';
import { Btn, Chip, IconBtn, T } from '@/components/ui';
import { C, shadow, fs } from '@/constants/theme';
import { ANCHORS, GATES, gateLabel, toLatLng } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import type { Key } from '@/i18n/strings';
import { useApp } from '@/services/AppContext';
import { confirm } from '@/services/dialog';
import { goTo } from '@/services/directions';
import { goBack } from '@/services/goBack';
import { useHotel } from '@/services/hotel';
import { cityNear, useLocation } from '@/services/location';
import { nearbyPois, type Poi, type PoiCat } from '@/services/osm';
import { shownStatus } from '@/services/reports';
import { useReports } from '@/services/ReportsContext';
import { meters } from '@/services/transport';
import { useAsync } from '@/services/useAsync';

const CATS: { id: PoiCat; key: Key }[] = [
  { id: 'hotel', key: 'city.hotel' }, { id: 'food', key: 'city.food' }, { id: 'pharmacy', key: 'city.pharmacy' },
  { id: 'bus', key: 'city.bus' }, { id: 'taxi', key: 'city.taxi' }, { id: 'hospital', key: 'city.hospital' },
];
const L = {
  hint: { tr: 'Yol tarifi için haritada bir yere dokunun ya da yukarıdan tür seçin.', en: 'Tap a place on the map for directions, or choose a type above.', ar: 'المس مكانًا على الخريطة للاتجاهات أو اختر نوعًا من الأعلى.' },
  nearest: { tr: 'Size en yakın', en: 'Nearest to you', ar: 'الأقرب إليك' },
  nearHaram: { tr: 'Harem’e en yakın', en: 'Nearest to the Haram', ar: 'الأقرب إلى الحرم' },
  fromHaram: { tr: 'Harem’e {d}', en: '{d} from the Haram', ar: '{d} عن الحرم' },
  none: { tr: 'Harem çevresinde bu türden kayıtlı yer yok.', en: 'No such place is recorded around the Haram.', ar: 'لا يوجد مكان مسجّل من هذا النوع حول الحرم.' },
  route: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  toHotel: { tr: 'Otelime dön', en: 'Back to my hotel', ar: 'العودة إلى فندقي' },
  isHotel: { tr: 'Oteliniz burası mı?', en: 'Is your hotel here?', ar: 'هل فندقك هنا؟' },
  moveHotel: { tr: 'Otelinizin yeri burası olarak değişsin mi?', en: 'Move your hotel to this place?', ar: 'هل تغيّر موقع فندقك إلى هنا؟' },
  keeps: { tr: 'Adı, oda numarası ve telefonu aynı kalır.', en: 'Its name, room number and phone stay the same.', ar: 'يبقى الاسم ورقم الغرفة والهاتف كما هي.' },
  save: { tr: 'Kaydet', en: 'Save', ar: 'حفظ' },
};

export default function CityScreen() {
  const { t, lang } = useI18n();
  const insets = useSafeAreaInsets();
  const { city, setCity } = useApp();
  const { summaries } = useReports();
  const { fix } = useLocation();
  const { hotel, loaded, save } = useHotel(city);
  const center = { lat: ANCHORS[city].lat, lng: ANCHORS[city].lng };
  const me = fix && cityNear(fix) === city ? { lat: fix.lat, lng: fix.lng } : null;
  const [cat, setCat] = useState<PoiCat | null>(null);
  const [selId, setSelId] = useState<string | null>(null);
  const [again, setAgain] = useState(0);
  const [barH, setBarH] = useState(112);
  const [sheetH, setSheetH] = useState(170);
  const { data, error, loading } = useAsync(() => nearbyPois(center.lat, center.lng, 1200, lang), [city, lang, again]);

  const pois = (data ?? []).filter((p) => !cat || p.cat === cat);
  const sel = pois.find((p) => p.id === selId) ?? null;
  const catLabel = (c: PoiCat) => t(CATS.find((x) => x.id === c)!.key);
  const nameOf = (p: Poi) => p.name || catLabel(p.cat);
  const near = cat ? [...pois].sort((a, b) => meters(me ?? center, a) - meters(me ?? center, b)).slice(0, 3) : [];
  const gates = GATES.filter((g) => g.city === city && g.main).map((g) => {
    const p = toLatLng(city, g.pos);
    return { id: g.id, label: gateLabel(g, lang), lat: p.latitude, lng: p.longitude, status: shownStatus(summaries[g.id]) };
  });
  const askHotel = (p: { lat: number; lng: number }) => confirm(t, pick(hotel ? L.moveHotel : L.isHotel, lang), {
    message: hotel ? pick(L.keeps, lang) : undefined, yes: pick(L.save, lang), onYes: () => save({ ...hotel, lat: p.lat, lng: p.lng }),
  });

  return (
    <View style={{ flex: 1, backgroundColor: C.mapGround }}>
      <CityMap padding={{ top: insets.top + 14 + barH, bottom: sheetH + 8, left: 10, right: 10 }} center={center} pois={pois} user={me} selectedId={sel?.id} fitKey={`${city}:${cat ?? ''}:${data ? 1 : 0}`}
        hotel={hotel ? { lat: hotel.lat, lng: hotel.lng, label: hotel.name || t('city.myHotel') } : null} gates={gates} onLongPress={askHotel} onPoiPress={(p) => setSelId(p.id)}
        onGatePress={(id) => router.push({ pathname: '/kapi/[id]', params: { id } })} />

      <View onLayout={(e) => setBarH(Math.round(e.nativeEvent.layout.height))} style={{ position: 'absolute', left: 12, right: 12, top: insets.top + 8, gap: 10 }}>
        <View style={[{ flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 52, borderRadius: 26, backgroundColor: C.bg, paddingStart: 4, paddingEnd: 16 }, shadow]}>
          <IconBtn name="back" label={t('common.back')} tint={C.bg} onPress={goBack} />
          <Text accessibilityRole="header" style={[T.h3, { flex: 1 }]}>{t('city.title')}</Text>
          {loading && <ActivityIndicator color={C.accent} />}
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
          <View style={[{ flexDirection: 'row', borderRadius: 22, backgroundColor: C.bg }, shadow]}>
            {(['makkah', 'madinah'] as const).map((c) => (
              <Pressable key={c} onPress={() => { setSelId(null); setCity(c); }} accessibilityRole="button" accessibilityState={{ selected: city === c }}
                style={{ minHeight: 44, paddingHorizontal: 14, borderRadius: 22, justifyContent: 'center', backgroundColor: city === c ? C.ink : 'transparent' }}>
                <Text style={{ fontSize: fs(13.5), fontWeight: city === c ? '700' : '500', color: city === c ? C.onInk : C.muted }}>{t(c === 'makkah' ? 'city.makkah' : 'city.madinah')}</Text>
              </Pressable>
            ))}
          </View>
          {CATS.map((c) => <Chip key={c.id} label={t(c.key)} dot={POI_COLORS[c.id]} active={cat === c.id} onPress={() => { setSelId(null); setCat(cat === c.id ? null : c.id); }} />)}
        </ScrollView>
      </View>

      <View onLayout={(e) => setSheetH(Math.round(e.nativeEvent.layout.height))} style={[{ position: 'absolute', left: 0, right: 0, bottom: 0, backgroundColor: C.bg, borderTopLeftRadius: 24, borderTopRightRadius: 24, padding: 16, paddingBottom: insets.bottom + 12, gap: 10 }, shadow]}>
        {sel ? (
          <>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <View style={{ flex: 1, gap: 2 }}>
                <Text style={T.h2} numberOfLines={2}>{nameOf(sel)}</Text>
                <Text style={T.muted}>{[sel.name ? catLabel(sel.cat) : '', me ? distance(meters(me, sel), lang) : pick(L.fromHaram, lang).replace('{d}', distance(meters(center, sel), lang))].filter(Boolean).join(' · ')}</Text>
              </View>
              <IconBtn name="close" label={t('common.close')} onPress={() => setSelId(null)} />
            </View>
            <Btn title={pick(L.route, lang)} icon="nav" onPress={() => goTo({ lat: sel.lat, lng: sel.lng, name: nameOf(sel) }, fix)} />
          </>
        ) : error ? (
          <>
            <Text style={T.body}>{t('city.offline')}</Text>
            <Btn title={t('common.retry')} icon="refresh" onPress={() => setAgain((n) => n + 1)} />
          </>
        ) : loading ? (
          <Text style={T.body}>{t('city.loading')}</Text>
        ) : cat ? (
          <View>
            <Text style={T.small}>{pick(!near.length ? L.none : me ? L.nearest : L.nearHaram, lang)}</Text>
            {near.map((p) => (
              <Pressable key={p.id} onPress={() => setSelId(p.id)} accessibilityRole="button" style={{ minHeight: 48, flexDirection: 'row', alignItems: 'center', gap: 10 }}>
                <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: POI_COLORS[p.cat] }} />
                <Text style={[T.body, { flex: 1, fontWeight: '600' }]} numberOfLines={1}>{nameOf(p)}</Text>
                <Text style={T.small}>{distance(meters(me ?? center, p), lang)}</Text>
                <Icon name="chevron" size={16} color={C.muted} />
              </Pressable>
            ))}
          </View>
        ) : (
          <>
            <Text style={T.body}>{pick(L.hint, lang)}</Text>
            {hotel ? <Btn title={pick(L.toHotel, lang)} icon="hotel" kind="secondary" onPress={() => router.push('/otel')} />
              : loaded ? <Text style={T.small}>{t('city.setHotel')}</Text> : null}
          </>
        )}
        <Text style={[T.small, { fontSize: fs(10.5) }]}>© OpenStreetMap</Text>
      </View>
    </View>
  );
}
