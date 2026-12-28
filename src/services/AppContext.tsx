import AsyncStorage from '@react-native-async-storage/async-storage';
import React, { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react';

import { DESTINATIONS, type City } from '@/data/sites';
import { cityNear, useCoarseLocation } from './location';
import { saveItem } from './storage';

type Ctx = {
  city: City;
  setCity: (c: City) => void;
  destId: string;
  setDestId: (id: string) => void;
};

const CITY_KEY = 'mataf.city';
const firstDest = (c: City) => (c === 'makkah' ? 'mataf' : 'rawdah');
const AppContext = createContext<Ctx | null>(null);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [city, setCityState] = useState<City>('makkah');
  const [destId, setDestId] = useState('mataf');
  const picked = useRef(false); // kayıt okunmadan seçim yapıldıysa kayıt onu ezmesin
  useEffect(() => {
    AsyncStorage.getItem(CITY_KEY).then((v) => {
      if (picked.current || (v !== 'makkah' && v !== 'madinah')) return;
      setCityState(v);
      setDestId(firstDest(v));
    }).catch(() => undefined);
  }, []);
  const value = useMemo<Ctx>(() => ({
    city,
    setCity: (c) => {
      picked.current = true;
      setCityState(c);
      saveItem(CITY_KEY, c);
      if (!DESTINATIONS.some((d) => d.id === destId && d.city === c)) setDestId(firstDest(c));
    },
    destId,
    setDestId,
  }), [city, destId]);

  // Seçili şehir bulunduğunuz şehri izler: Mekke'den Medine'ye geçince harita, kapılar ve arama Medine'yi açar (0.28.0).
  // Elle seçtiğiniz şehir, başka şehre geçene ya da uygulama yeniden açılana dek kalır. İzin burada sorulmaz.
  const { fix } = useCoarseLocation(true, false);
  const near = fix ? cityNear(fix) : null;
  const [seen, setSeen] = useState<City | null>(null);
  const { setCity } = value;
  useEffect(() => {
    if (!near || near === seen) return;
    const id = setTimeout(() => { setSeen(near); setCity(near); }, 0);
    return () => clearTimeout(id);
  }, [near, seen, setCity]);

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
