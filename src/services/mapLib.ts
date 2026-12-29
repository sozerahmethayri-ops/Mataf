// Uygulamaya gömülü MapLibre GL JS (assets/maplibre, tools/maplibre/build.mjs ile üretilir): harita sayfasına satır
// içi konur, böylece kütüphane için CDN'e (unpkg, jsdelivr) gerek kalmaz; bazı ağlar bu adresleri açmıyor.
// Okunamazsa ya da çok gecikirse null döner ve sayfa kütüphaneyi eskisi gibi CDN'den yükler.
import { Asset } from 'expo-asset';
import { File } from 'expo-file-system';
import { Platform } from 'react-native';

const WEB = Platform.OS === 'web';
// Telefonda dosya uygulamanın içinde, hemen okunur. Web'de ağdan iner: erken vazgeçmek zayıf ağda aynı kütüphaneyi bir de
// CDN'den indirtir (ve o adresler her ağda açılmıyor)
const LATE_MS = WEB ? 30000 : 4000;

let file: Promise<string | null> | null = null;
let ready: string | undefined;

function readFile(): Promise<string | null> {
  if (!file) {
    file = (async () => {
      try {
        const a = Asset.fromModule(require('../../assets/maplibre/maplibre-gl-5.24.1.html'));
        let text: string;
        if (WEB) {
          const r = await fetch(a.uri);
          if (!r.ok) throw new Error(`HTTP ${r.status}`);
          text = await r.text();
        } else {
          await a.downloadAsync();
          text = await new File(a.localUri ?? a.uri).text();
        }
        return text.length > 100000 ? text : null;
      } catch (e) {
        console.warn('[harita] gömülü kütüphane okunamadı:', String(e));
        return null;
      }
    })();
    // Okunamadıysa sonraki istek yeniden dener (ağ o an kesik olabilir)
    file.then((t) => { if (t) ready = t; else file = null; }).catch(() => { file = null; });
  }
  return file;
}

/** Gömülü kütüphane; gecikirse null (harita hiçbir zaman beklemede kalmasın; dosya sonra okunursa sonraki açılışta kullanılır). */
export function loadMapLib(): Promise<string | null> {
  const late = new Promise<null>((res) => setTimeout(() => res(null), LATE_MS));
  return Promise.race([readFile(), late]);
}

/** Kütüphane okunduysa hemen verir; okunmadıysa okumayı başlatır ve undefined döner. */
export function mapLibNow(): string | undefined {
  if (ready === undefined) readFile();
  return ready;
}
