// Kur'an hattını yükler: dosyalar uygulamanın içinde, web'de ilk açılışta iner. Hat gelene dek Kur'an metni çizilmez
// (`ready`): cihazın yazısı bazı Kur'an işaretlerini boş kutu gösterir, hat sonradan gelince de satırlar kayar.
// Yüklenemezse ya da çok gecikirse metin cihazın yazısıyla gösterilir; geç gelen hatta o zaman geçilir.
import * as Font from 'expo-font';
import { useEffect, useSyncExternalStore } from 'react';

import { QURAN_FONTS, quranFont, type QuranFont, type QuranFontId } from '@/data/quranFonts';
import { FONT_FILES } from '@/services/fontFiles';

const FILES: Record<Exclude<QuranFontId, 'system'>, number> = {
  madina: FONT_FILES.MatafMadina,
  amiri: require('@expo-google-fonts/amiri-quran/400Regular/AmiriQuran_400Regular.ttf'),
  scheherazade: require('@expo-google-fonts/scheherazade-new/400Regular/ScheherazadeNew_400Regular.ttf'),
  naskh: require('@expo-google-fonts/noto-naskh-arabic/400Regular/NotoNaskhArabic_400Regular.ttf'),
  lateef: require('@expo-google-fonts/lateef/400Regular/Lateef_400Regular.ttf'),
};
const WAIT_MS = 8000;

/** Aile → yüklendi mi (false: olmadı ya da gecikti); henüz belli değilse yok. Web'de Font.isLoaded dosya inmeden true der */
type Fonts = Record<string, boolean>;
let fonts: Fonts = {};
const loading = new Set<string>();
const subs = new Set<() => void>();
const now = () => fonts;
const subscribe = (cb: () => void) => { subs.add(cb); return () => { subs.delete(cb); }; };
function end(family: string, ok: boolean) {
  if (fonts[family] === ok) return;
  fonts = { ...fonts, [family]: ok };
  subs.forEach((cb) => cb());
}

function load({ id, family }: QuranFont) {
  if (!family || id === 'system' || fonts[family] || loading.has(family)) return;
  loading.add(family);
  const late = setTimeout(() => end(family, false), WAIT_MS);
  Font.loadAsync({ [family]: FILES[id] }).then(() => end(family, true), () => end(family, false)).finally(() => { clearTimeout(late); loading.delete(family); });
}

/** Seçili hat; yüklenemediyse cihaz yazısı ölçüleriyle döner */
export function useQuranFont(id?: string): { f: QuranFont; fontFamily?: string; ready: boolean } {
  const f = quranFont(id);
  const all = useSyncExternalStore(subscribe, now, now);
  useEffect(() => load(f), [f]);
  const ok = f.family ? all[f.family] : false;
  return ok ? { f, fontFamily: f.family, ready: true } : { f: QURAN_FONTS[0], fontFamily: undefined, ready: ok === false };
}

/** Ayarlardaki önizleme için bütün hatları yükler */
export function useAllQuranFonts(): Fonts {
  useEffect(() => QURAN_FONTS.forEach(load), []);
  return useSyncExternalStore(subscribe, now, now);
}
