// Harem çevresindeki hizmet noktaları: tuvalet, abdest yeri, asansör, sağlık, yardım. Yerleri OpenStreetMap'ten gelir
// (osm/services.ts, 0.28.0); önceden burada elle uydurulmuş örnek noktalar vardı. React'sız; check-logic.ts dener.
import { SERVICE_ROWS, type ServiceKind } from './osm/services';
import { sideOf, type City, type ML, type Pt } from './sites';

export type { ServiceKind };
export type Service = { id: string; city: City; kind: ServiceKind; pos: Pt; name: ML; side: ML };

const NAME: Record<Exclude<ServiceKind, 'aid'>, ML> = {
  wc: { tr: 'Tuvalet', en: 'Toilets', ar: 'دورات مياه' },
  wudu: { tr: 'Abdest yeri', en: 'Wudu area', ar: 'مكان وضوء' },
  zamzam: { tr: 'Zemzem dolum yeri', en: 'Zamzam filling point', ar: 'تعبئة ماء زمزم' },
  lift: { tr: 'Asansör', en: 'Lift', ar: 'مصعد' },
  lost: { tr: 'Kaybolanlara yardım noktası', en: 'Help point for the lost', ar: 'إرشاد التائهين' },
  fatwa: { tr: 'Dinî danışma bürosu', en: 'Religious guidance office', ar: 'مكتب الإفتاء الديني' },
};
const AID: Record<string, ML> = {
  ajyad: { tr: 'Ecyad Acil Hastanesi', en: 'Ajyad Emergency Hospital', ar: 'مستشفى أجياد للطوارئ' },
  redCrescent: { tr: 'Kızılay sağlık noktası', en: 'Red Crescent post', ar: 'مركز الهلال الأحمر' },
  haram: { tr: 'Harem Acil Hastanesi', en: 'Al Haram Emergency Hospital', ar: 'مستشفى الحرم للطوارئ' },
  jibril: { tr: 'Cibrîl Kapısı Sağlık Merkezi', en: 'Bab Jibril Health Centre', ar: 'مركز صحي باب جبريل' },
  safiya: { tr: 'Sâfiye Sağlık Merkezi', en: 'Al Safiyah Health Centre', ar: 'مركز صحي الصافية' },
};
const WHO: Record<'m' | 'w', ML> = { m: { tr: 'erkek', en: 'men', ar: 'رجال' }, w: { tr: 'kadın', en: 'women', ar: 'نساء' } };
/** OSM'deki `level` değeri → kat adları (yalnız bilinen dizilim) */
const FLOORS: Record<string, ML> = { '0;1;2': { tr: 'zemin, 1. ve 2. kat', en: 'ground, 1st and 2nd floor', ar: 'الأرضي والأول والثاني' } };

const join = (a: ML, no: string, b?: ML): ML => {
  const one = (l: keyof ML) => `${a[l]}${no ? ` ${no}` : ''}${b ? ` · ${b[l]}` : ''}`;
  return { tr: one('tr'), en: one('en'), ar: one('ar') };
};

export const SERVICES: Service[] = SERVICE_ROWS.map(([c, kind, x, y, who, extra], i) => {
  const city: City = c === 'mk' ? 'makkah' : 'madinah';
  const pos: Pt = [x, y];
  const name = kind === 'aid' ? AID[extra] : join(NAME[kind], kind === 'wc' ? extra : '', who ? WHO[who] : kind === 'lift' ? FLOORS[extra] : undefined);
  return { id: `s${i}`, city, kind, pos, name, side: sideOf(city, pos) };
});
