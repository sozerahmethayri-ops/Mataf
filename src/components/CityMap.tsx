// Çevredeki yerler haritası (iOS: Apple Haritalar, anahtarlı Android: Google Haritalar — react-native-maps; yoksa
// uygulama içi online harita).
import MapView, { Marker, type LongPressEvent } from 'react-native-maps';

import { NATIVE_MAPS } from '@/services/nativeMaps';
import { POI_COLORS, type CityMapProps } from './CityMap.types';
import { CityMapPlain } from './CityMapPlain';
import { STATUS_TONE } from './ui';

export { POI_COLORS };

export function CityMap(props: CityMapProps) {
  return NATIVE_MAPS ? <CityMapNative {...props} /> : <CityMapPlain {...props} />;
}

function CityMapNative({ center, pois, hotel, gates, onLongPress, onPoiPress, onGatePress }: CityMapProps) {
  return (
    <MapView
      style={{ flex: 1 }}
      initialRegion={{ latitude: center.lat, longitude: center.lng, latitudeDelta: 0.014, longitudeDelta: 0.014 }}
      showsUserLocation
      showsCompass
      zoomEnabled
      rotateEnabled
      showsBuildings
      pitchEnabled
      onLongPress={(e: LongPressEvent) => onLongPress?.({ lat: e.nativeEvent.coordinate.latitude, lng: e.nativeEvent.coordinate.longitude })}>
      {pois.map((p) => (
        <Marker key={p.id} coordinate={{ latitude: p.lat, longitude: p.lng }} pinColor={POI_COLORS[p.cat]} title={p.name || undefined} onPress={() => onPoiPress?.(p)} />
      ))}
      {gates.map((g) => (
        <Marker key={g.id} coordinate={{ latitude: g.lat, longitude: g.lng }} title={g.label} pinColor={STATUS_TONE[g.status].fg} onCalloutPress={() => onGatePress?.(g.id)} />
      ))}
      {hotel && <Marker coordinate={{ latitude: hotel.lat, longitude: hotel.lng }} title={hotel.label} pinColor="#C2410C" />}
    </MapView>
  );
}
