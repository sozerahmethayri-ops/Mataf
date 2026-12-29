// iPhone'da web sürümünü ana ekrana ekleme (0.30.0). Safari, kullanıldığı yedi gün boyunca girilmeyen sitenin kayıtlarını
// siler (WebKit'in izleme koruması); ana ekrana eklenen uygulamanın kaydı Safari'ninkinden ayrıdır ve bu kurala girmez.
// Paylaş düğmesinin yeri Safari'nin sürümüne göre değişir: 26'da adres çubuğunun yanındaki ••• menüsünde, 27'de çubuğun
// başındaki simgede. Sürüm tarayıcı bilgisindeki "Version/"dan okunur; oradaki iOS sürümü artık hep 18 yazıyor.

export type AddHomeWay = 'android' | 'share' | 'dots' | 'page';

/** Telefon ya da tablet tarayıcısında Paylaş'ın yolu; bilgisayarda null. iPad kendini Mac diye tanıtır, onu dokunma sayısı ayırır. */
export function addHomeWay(ua: string, touch: number): AddHomeWay | null {
  if (/Android/.test(ua)) return 'android';
  const iphone = /iPhone|iPod/.test(ua);
  if (!iphone && !/iPad/.test(ua) && !(/Macintosh/.test(ua) && touch > 1)) return null;
  const version = iphone ? Number(/Version\/(\d+)/.exec(ua)?.[1] ?? 0) : 0; // iPad'de düğme üstte, hep görünür
  return version >= 27 ? 'page' : version === 26 ? 'dots' : 'share';
}

const web = typeof document !== 'undefined'; // telefon uygulamasında yok
/** iPhone'da ana ekrandan mı açıldı? */
export const FROM_HOME = web && !!(navigator as Navigator & { standalone?: boolean }).standalone;
/** Şu an ana ekrana eklenmemiş bir telefonun tarayıcısında mıyız? Uygulamada, bilgisayarda ve ana ekrandan açılınca null. */
export const HOME_WAY: AddHomeWay | null = !web || FROM_HOME || window.matchMedia?.('(display-mode: standalone)').matches ? null
  : addHomeWay(navigator.userAgent || '', navigator.maxTouchPoints || 0);

const RECORDS = ['prayer:log', 'kaza:state', 'zikir:log', 'quran:bookmarks', 'quran:plan', 'places:v1', 'health:card', 'trip:own', 'trip:checklist', 'umre:progress', 'hac:progress'];
/** Silinirse geri gelmeyecek kişisel kayıt var mı (ayarlar sayılmaz)? */
export const hasRecords = (keys: readonly string[]) => keys.some((k) => RECORDS.includes(k) || k.startsWith('mataf.hotel.'));
