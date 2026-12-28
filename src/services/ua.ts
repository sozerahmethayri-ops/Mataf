// Uygulamayı tanıtan User-Agent: açık veri sunucuları (Photon, OSRM, Overpass, Wikimedia) bunu ister.
import { version } from '../../package.json';

export const UA = `MATAF/${version} (Android; https://github.com/sozerahmethayri-ops/Mataf)`;
/** Yalnız telefonda eklenir (tarayıcıda bu başlık CORS ön denetimine yol açar). */
export const uaHeaders = (): Record<string, string> =>
  typeof navigator !== 'undefined' && navigator.product === 'ReactNative' ? { 'User-Agent': UA } : {};
