// Kutuların ve kalıcı vakit bildiriminin eşitlenmesi kökte (0.25.1): uygulama hangi ekrandan açılırsa açılsın
// (bildirim, derin bağlantı, /harita, /ulasim yığın ekranları) vakit verisi kutulara ve bildirim paneline yazılır.
// Önceden yalnız Ana sayfa ve Vakitler ekranı çizilince oluyordu; uygulama kapatılıp bir yığın ekranıyla açılınca
// kalıcı bildirim geri gelmiyordu (0.25.0 duman testi). Aynı imza bir kez işlenir (widgetSync'teki lastSig).
import { useI18n } from '@/i18n';
import { usePrayerPlace } from '@/services/prayerPlace';
import { useLogWidgetSync } from '@/services/useLogWidgetSync';
import { usePrayerWidgetSync } from '@/services/widgetSync';

export function WidgetSyncHost() {
  const { lang } = useI18n();
  // İzni burada sorma: karşılama ekranından önce sistemin izin penceresi çıkmasın
  const { loc, method, label, waiting } = usePrayerPlace(lang, false);
  usePrayerWidgetSync({ loc, method, label, waiting });
  useLogWidgetSync(lang);
  return null;
}
