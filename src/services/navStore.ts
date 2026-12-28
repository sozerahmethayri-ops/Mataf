// Navigasyon ekranına (/rota) aktarılanlar: seçilen toplu taşıma tarifi (büyük) ve kişisel hedef (otel, kayıtlı yer,
// aile üyesi). Adres satırına konmazlar; web'de sayfa yenilenince ekran hedefi yeniden seçtirir.
import type { Itinerary, LatLng } from './transport';

let active: Itinerary | null = null;
export const setNavItinerary = (it: Itinerary | null) => { active = it; };
export const getNavItinerary = () => active;

let target: (LatLng & { name: string }) | null = null;
export const setNavTarget = (p: (LatLng & { name: string }) | null) => { target = p; };
export const getNavTarget = () => target;

/** Mescit içi aramada bulunamayan yer Ulaşım'da aranır: yazılan metin oraya taşınır. */
let search = '';
export const setPendingSearch = (q: string) => { search = q; };
export const getPendingSearch = () => search;
