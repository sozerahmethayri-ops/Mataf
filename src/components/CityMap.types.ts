import type { Poi, PoiCat } from '@/services/osm';
import type { ShownStatus } from '@/services/reports';

export const POI_COLORS: Record<PoiCat, string> = {
  hotel: '#7C3AED', food: '#B45309', pharmacy: '#0F766E', bus: '#1D4ED8', taxi: '#A16207', hospital: '#B42318',
};

type Point = { lat: number; lng: number };
export type CityMapProps = {
  center: Point;
  pois: Poi[];
  /** Kayıtlı otel ve haritada yazan adı */
  hotel?: (Point & { label: string }) | null;
  gates: (Point & { id: string; label: string; status: ShownStatus })[];
  user?: Point | null;
  selectedId?: string;
  /** Değişince harita noktaları yeniden çerçeveler (şehir, tür) */
  fitKey?: string;
  onLongPress?: (p: Point) => void;
  onPoiPress?: (p: Poi) => void;
  onGatePress?: (id: string) => void;
  /** Haritayı örten üst/alt paneller (px). */
  padding?: { top: number; bottom: number; left: number; right: number };
};
