// Otel kaydı (şehir başına bir tane): konum + ad, adres, oda, telefon, Arapça ad.
// Eski sürümlerin okuduğu anahtar (`mataf.hotel.<şehir>`, {lat,lng}) korunur; ek alanlar aynı nesnede durur.
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useFocusEffect } from 'expo-router';
import { useCallback, useRef, useState } from 'react';

import type { City } from '@/data/sites';
import { saveItem } from './storage';

export type Hotel = { lat: number; lng: number; name?: string; nameAr?: string; address?: string; room?: string; phone?: string };
export const hotelKey = (c: City) => `mataf.hotel.${c}`;

export async function readHotel(c: City): Promise<Hotel | null> {
  try {
    const raw = await AsyncStorage.getItem(hotelKey(c));
    if (!raw) return null;
    const h = JSON.parse(raw) as Hotel;
    return typeof h.lat === 'number' && typeof h.lng === 'number' ? h : null;
  } catch {
    return null;
  }
}

type Next = Hotel | null | ((cur: Hotel | null) => Hotel | null);
/**
 * Şehrin oteli; ekran her öne geldiğinde yeniden okunur (başka ekran değiştirmiş olabilir). `save` işlev de alır:
 * sonradan gelen adres, o arada yazılan oda ve telefonu ezmesin.
 */
export function useHotel(city: City) {
  const [st, setSt] = useState<{ city: City; hotel: Hotel | null } | null>(null);
  const cur = useRef<Hotel | null>(null);
  useFocusEffect(useCallback(() => {
    let alive = true;
    readHotel(city).then((h) => { if (alive) { cur.current = h; setSt({ city, hotel: h }); } });
    return () => { alive = false; };
  }, [city]));
  const save = useCallback((next: Next) => {
    const h = typeof next === 'function' ? next(cur.current) : next;
    cur.current = h;
    setSt({ city, hotel: h });
    if (h) saveItem(hotelKey(city), JSON.stringify(h));
    else AsyncStorage.removeItem(hotelKey(city)).catch(() => undefined);
  }, [city]);
  // Şehir değişirken öbür şehrin oteli bir an görünmesin
  const mine = st?.city === city ? st : null;
  return { hotel: mine?.hotel ?? null, loaded: !!mine, save };
}
