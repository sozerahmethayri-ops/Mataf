// Çevredeki yerler haritası: uygulama içi online harita (Android ve web; internet yoksa sade harita).
import { POI_COLORS, type CityMapProps } from './CityMap.types';
import { OnlineMap } from './OnlineMap';
import { STATUS_TONE } from './ui';

export function CityMapPlain({ center, pois, hotel, gates, user, selectedId, fitKey, onLongPress, onPoiPress, onGatePress, padding }: CityMapProps) {
  const pins = [
    ...pois.map((p) => ({ id: `p:${p.id}`, lat: p.lat, lng: p.lng, color: POI_COLORS[p.cat], label: p.name || undefined })),
    ...gates.map((g) => ({ id: `g:${g.id}`, lat: g.lat, lng: g.lng, color: STATUS_TONE[g.status].fg, label: g.label })),
    ...(hotel ? [{ id: 'hotel', lat: hotel.lat, lng: hotel.lng, color: '#C2410C', label: hotel.label, big: true }] : []),
  ];
  return (
    <OnlineMap
      padding={padding}
      barTop={padding?.top}
      fitKey={fitKey}
      pins={pins}
      user={user}
      center={center}
      selectedId={selectedId ? `p:${selectedId}` : undefined}
      onLongPress={onLongPress}
      onPin={(id) => {
        if (id.startsWith('p:')) { const p = pois.find((q) => `p:${q.id}` === id); if (p) onPoiPress?.(p); }
        else if (id.startsWith('g:')) onGatePress?.(id.slice(2));
      }}
    />
  );
}
