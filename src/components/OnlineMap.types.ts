import type { PlainArea, PlainLine, PlainLL, PlainPin } from './PlainMap';

export type OnlineMapProps = {
  pins: PlainPin[];
  lines?: PlainLine[];
  /** Dolgulu alanlar (çerçevelemeye katılmaz). */
  areas?: PlainArea[];
  user?: PlainLL | null;
  selectedId?: string;
  onPin?: (id: string) => void;
  onLongPress?: (p: PlainLL) => void;
  /** Hiç nokta yokken gösterilecek merkez. */
  center?: PlainLL;
  /** Çerçeveleme payı (px); `left` yazının başladığı, `right` bittiği kenar. Düğmelere yer kendiliğinden ayrılır. */
  padding?: { top: number; bottom: number; left: number; right: number };
  /** Haritanın üstünü örten çubuğun alt kenarı (px): düğmeler ve "yükleniyor" şeridi onun altında durur. */
  barTop?: number;
  /** Değişince harita noktaları + çizgileri kapsayacak şekilde yeniden çerçevelenir. */
  fitKey?: string;
  /** Verilirse çerçeveleme noktalar yerine bunlara göre yapılır. */
  fitTo?: PlainLL[];
  /** Çerçevelemeye kullanıcının konumunu da kat. */
  fitUser?: boolean;
  /** Verilirse 2D/3D dışarıdan yönetilir ve düğmesi çizilmez; yoksa haritanın kendi düğmesi kullanılır. */
  threeD?: boolean;
  /** Değişince haritayı konuma götür. */
  recenterKey?: number;
  /** Sağ üstteki 2D/3D ve konum düğmeleri (varsayılan: açık). */
  controls?: boolean;
  /** Dışarıdaki +/− düğmelerinin toplam adımı (+1 yaklaş, −1 uzaklaş; harita farkı uygular). */
  zoomLevel?: number;
};
