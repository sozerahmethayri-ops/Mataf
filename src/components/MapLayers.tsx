// Ana haritanın (2D) katmanları: otelim, camiler, tuvalet ve abdest yerleri, hastane ve eczaneler, hac yerleri (Arafat,
// Müzdelife, Mina, cemreler) ve Harem sınırı. Seçim cihazda saklanır; ağdan gelen veri ancak katman açılınca yüklenir.
import { router } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { ScrollView, Text, View } from 'react-native';

import { Icon, type IconName } from '@/components/Icon';
import type { PlainArea, PlainPin } from '@/components/PlainMap';
import { IconBtn, Toggle } from '@/components/ui';
import { C, fs, shadow } from '@/constants/theme';
import { ARAFAT_AREA, HAC_PLACES, HARAM_BOUNDARY, MINA_AREA, NAMIRA_MOSQUE, type LL2 } from '@/data/osm/hacSites';
import { SERVICES } from '@/data/services';
import { toLatLng, type City } from '@/data/sites';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { goTo } from '@/services/directions';
import { useHotel } from '@/services/hotel';
import { useMyPlaces } from '@/services/myPlaces';
import { findMosques, type Mosque } from '@/services/mosques';
import { nearbyPois, type Poi } from '@/services/osm';
import type { LatLng } from '@/services/transport';
import { usePersisted } from '@/services/usePersisted';

export type LayerId = 'hotel' | 'mosque' | 'wc' | 'health' | 'hac' | 'haram';
export type Layers = Record<LayerId, boolean>;

const LAYERS: { id: LayerId; icon: IconName; label: T3; color: string; makkahOnly?: boolean }[] = [
  { id: 'hotel', icon: 'hotel', label: { tr: 'Otelim ve yerlerim', en: 'My hotel and places', ar: 'فندقي وأماكني' }, color: '#C2410C' },
  { id: 'wc', icon: 'wc', label: { tr: 'Tuvalet ve abdest yeri', en: 'Toilets and wudu areas', ar: 'دورات المياه والوضوء' }, color: '#7A4E2D' },
  { id: 'mosque', icon: 'pin', label: { tr: 'Camiler', en: 'Mosques', ar: 'المساجد' }, color: '#277F4C' },
  { id: 'health', icon: 'aid', label: { tr: 'Hastane ve eczane', en: 'Hospitals and pharmacies', ar: 'مستشفيات وصيدليات' }, color: '#DC2626' },
  { id: 'hac', icon: 'sun', label: { tr: 'Hac yerleri', en: 'Hajj sites', ar: 'المشاعر' }, color: '#0E7490', makkahOnly: true },
  { id: 'haram', icon: 'shield', label: { tr: 'Harem sınırı', en: 'Haram boundary', ar: 'حدود الحرم' }, color: '#DC2626', makkahOnly: true },
];

const L = {
  title: { tr: 'Katmanlar', en: 'Layers', ar: 'الطبقات' },
  noHotel: { tr: 'Otel kaydı yok. Menü’den “Otelime dön”ü açıp ekleyin.', en: 'No hotel saved. Add it under Menu, Back to my hotel.', ar: 'لا فندق محفوظ. أضفه من القائمة: العودة إلى فندقي.' },
  failed: { tr: 'Yüklenemedi, internet gerekiyor', en: 'Could not load, internet needed', ar: 'تعذّر التحميل، يلزم الإنترنت' },
  myHotel: { tr: 'Otelim', en: 'My hotel', ar: 'فندقي' },
  myPlace: { tr: 'Kayıtlı yeriniz', en: 'Your saved place', ar: 'مكانك المحفوظ' },
  pharmacy: { tr: 'Eczane', en: 'Pharmacy', ar: 'صيدلية' },
  hospital: { tr: 'Hastane', en: 'Hospital', ar: 'مستشفى' },
  mosque: { tr: 'Cami', en: 'Mosque', ar: 'مسجد' },
  hac: { tr: 'Hac yeri', en: 'Hajj site', ar: 'من المشاعر' },
  route: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  toHotel: { tr: 'Otelime dön', en: 'Back to my hotel', ar: 'العودة إلى فندقي' },
  toHac: { tr: 'Hac haritasını aç', en: 'Open the Hajj map', ar: 'افتح خريطة الحج' },
} satisfies Record<string, T3>;

const ll = (p: LL2) => ({ lat: p[0], lng: p[1] });
/** Haritadaki nokta ile dokununca alttaki panelde yazanlar: türü ve düğmesi (`go`) */
type Item = PlainPin & { kind: string; action: T3; go: (from: LatLng | null) => void };
export type LayerInfo = { id: string; name: string; kind: string; lat: number; lng: number; action: string; go: (from: LatLng | null) => void };

/** Açık katmanların noktaları ve alanları; `info`: dokunulan noktanın adı, türü ve düğmesi. */
export function useMapLayers(city: City, origin: LatLng, lg: Lang) {
  const [saved, setLayers] = usePersisted<Partial<Layers>>('map:layers', {});
  const layers: Layers = { hotel: true, wc: false, mosque: false, health: false, hac: false, haram: false, ...saved };
  const { hotel } = useHotel(city);
  const { places } = useMyPlaces();
  const [mosques, setMosques] = useState<{ key: string; list: Mosque[] } | null>(null);
  const [pois, setPois] = useState<{ key: string; list: Poi[] } | null>(null);
  const [failed, setFailed] = useState<{ mosque?: string; health?: string }>({});
  // Kaynak noktası ~500 m kayınca yeniden yükle
  const key = `${city}:${origin.lat.toFixed(2)},${origin.lng.toFixed(2)}`;

  useEffect(() => {
    if (!layers.mosque || mosques?.key === key) return;
    let alive = true;
    findMosques(origin, lg)
      .then((r) => { if (alive) { setMosques({ key, list: r.mosques.slice(0, 40) }); setFailed((f) => ({ ...f, mosque: undefined })); } })
      .catch(() => { if (alive) setFailed((f) => ({ ...f, mosque: key })); });
    return () => { alive = false; };
  }, [layers.mosque, key]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!layers.health || pois?.key === key) return;
    let alive = true;
    nearbyPois(origin.lat, origin.lng, 2500, lg)
      .then((r) => { if (alive) { setPois({ key, list: r.filter((p) => p.cat === 'hospital' || p.cat === 'pharmacy') }); setFailed((f) => ({ ...f, health: undefined })); } })
      .catch(() => { if (alive) setFailed((f) => ({ ...f, health: key })); });
    return () => { alive = false; };
  }, [layers.health, key]); // eslint-disable-line react-hooks/exhaustive-deps

  const makkah = city === 'makkah';
  const { hotel: showMine, wc, mosque, health, hac, haram } = layers;
  const items = useMemo<Item[]>(() => {
    const out: Item[] = [];
    const add = (p: PlainPin, kind: T3, action: T3, go: Item['go']) => out.push({ ...p, kind: pick(kind, lg), action, go });
    const route = (p: LatLng, name: string, local?: string): Item['go'] => (from) => goTo({ lat: p.lat, lng: p.lng, name, local }, from);
    if (showMine && hotel) add({ id: 'L:hotel', lat: hotel.lat, lng: hotel.lng, color: '#C2410C', label: hotel.name || pick(L.myHotel, lg), big: true }, L.myHotel, L.toHotel, () => router.push('/otel'));
    if (showMine) for (const p of places) add({ id: `L:yer-${p.id}`, lat: p.lat, lng: p.lng, color: '#0E7490', label: p.name }, L.myPlace, L.route, () => router.push({ pathname: '/yerlerim', params: { id: p.id } }));
    if (wc) for (const s of SERVICES) {
      if (s.city !== city || (s.kind !== 'wc' && s.kind !== 'wudu')) continue;
      const q = toLatLng(city, s.pos);
      const at = { lat: q.latitude, lng: q.longitude };
      add({ id: `L:wc:${s.id}`, ...at, color: '#7A4E2D', label: pick(s.name, lg) }, s.side, L.route, route(at, pick(s.name, lg), s.name.ar));
    }
    if (mosque && mosques) for (const m of mosques.list) { const name = m.name || pick(L.mosque, lg); add({ id: `L:m:${m.id}`, lat: m.lat, lng: m.lng, color: '#277F4C', label: name }, L.mosque, L.route, route(m, name)); }
    if (health && pois) for (const p of pois.list) {
      const kind = p.cat === 'hospital' ? L.hospital : L.pharmacy;
      const name = p.name || pick(kind, lg);
      add({ id: `L:p:${p.id}`, lat: p.lat, lng: p.lng, color: p.cat === 'hospital' ? '#DC2626' : '#DB2777', label: name }, kind, L.route, route(p, name));
    }
    if (makkah && hac) for (const p of HAC_PLACES) {
      if (p.kind === 'hospital' || p.kind === 'station') continue;
      add({ id: `L:hac:${p.id}`, lat: p.lat, lng: p.lng, color: '#0E7490', label: pick(p.name, lg), big: p.kind === 'area' }, L.hac, L.toHac, () => router.push('/hac-harita'));
    }
    return out;
  }, [showMine, wc, mosque, health, hac, hotel, places, mosques, pois, city, makkah, lg]);
  const pins = useMemo<PlainPin[]>(() => items.map(({ id, lat, lng, color, label, big }) => ({ id, lat, lng, color, label, big })), [items]);

  const areas = useMemo<PlainArea[]>(() => {
    const out: PlainArea[] = [];
    if (makkah && haram) out.push({ coords: HARAM_BOUNDARY.map(ll), color: '#DC2626', opacity: 0, dashed: true });
    if (makkah && hac) {
      out.push({ coords: ARAFAT_AREA.map(ll), color: '#16A34A', opacity: 0.16 });
      out.push({ coords: MINA_AREA.map(ll), color: '#7C3AED', opacity: 0.1 }); // mavi yalnız "siz" noktasının
      out.push({ coords: NAMIRA_MOSQUE.map(ll), color: '#EA580C', opacity: 0.35 });
    }
    return out;
  }, [haram, hac, makkah]);

  const info = (id: string | undefined): LayerInfo | null => {
    const it = items.find((x) => x.id === id);
    return it ? { id: it.id, name: it.label ?? it.kind, kind: it.kind, lat: it.lat, lng: it.lng, action: pick(it.action, lg), go: it.go } : null;
  };
  const available = LAYERS.filter((x) => !x.makkahOnly || makkah);
  const notes: Partial<Record<LayerId, string>> = {
    hotel: hotel ? undefined : pick(L.noHotel, lg),
    mosque: mosque && failed.mosque === key ? pick(L.failed, lg) : undefined,
    health: health && failed.health === key ? pick(L.failed, lg) : undefined,
  };
  return { layers, setLayers, pins, areas, info, available, notes };
}

export function LayersPanel({ layers, onChange, available, notes, width, maxHeight, onClose }: {
  layers: Layers; onChange: (l: Layers) => void; available: typeof LAYERS; notes: Partial<Record<LayerId, string>>; width: number; maxHeight: number; onClose: () => void;
}) {
  const { t, lang } = useI18n();
  return (
    <View style={[{ width, maxHeight, borderRadius: 18, backgroundColor: C.bg }, shadow]}>
      <View style={{ flexDirection: 'row', alignItems: 'center', paddingStart: 14, paddingEnd: 4, paddingTop: 4 }}>
        <Text style={{ flex: 1, fontSize: fs(15), fontWeight: '800', color: C.ink }}>{pick(L.title, lang)}</Text>
        <IconBtn name="close" label={t('common.close')} tint={C.bg} color={C.muted} onPress={onClose} />
      </View>
      <ScrollView contentContainerStyle={{ paddingHorizontal: 12, paddingBottom: 12, gap: 4 }}>
        {available.map((x) => (
          <View key={x.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 48 }}>
            <View style={{ width: 30, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center', backgroundColor: `${x.color}22` }}>
              <Icon name={x.icon} size={16} color={x.color} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ fontSize: fs(14), fontWeight: '600', color: C.ink }}>{pick(x.label, lang)}</Text>
              {notes[x.id] ? <Text style={{ fontSize: fs(12), color: C.muted }}>{notes[x.id]}</Text> : null}
            </View>
            <Toggle value={layers[x.id]} onChange={(v) => onChange({ ...layers, [x.id]: v })} label={pick(x.label, lang)} />
          </View>
        ))}
      </ScrollView>
    </View>
  );
}
