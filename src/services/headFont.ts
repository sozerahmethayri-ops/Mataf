// Başlık hattını (kalem yazısı, 0.29.0) yükler: dosyalar uygulamanın içinde, internet gerekmez. Telefonda yazı yüklenmeden
// çizilen başlık sonradan düzelmediği için uygulama birkaç ms bekler (ThemeProvider); web'de yazı gelene dek kalın sistem
// yazısı görünür. Dosya açılamazsa başlıklar sistem yazısında kalır.
import { FontDisplay, isLoaded, loadAsync } from 'expo-font';
import { useEffect, useState } from 'react';
import { Platform } from 'react-native';

import type { HeadFont } from '@/constants/theme';
import type { Lang } from '@/i18n/strings';

// Web'de verilmez: orada `numberOfLines`ın kırpmasını bozar, taşan kuyruk zaten görünür
const over = Platform.OS === 'web' ? undefined : 'visible';
const LATIN: HeadFont = { family: 'MatafKalem', k: 1.24, lh: 1.32, overflow: over };
const ARABIC: HeadFont = { family: 'MatafRika', k: 1.16, lh: 1.5, overflow: over };
export const headFor = (lang: Lang) => (lang === 'ar' ? ARABIC : LATIN);
// Web'de hatta olmayan harf (ör. Türkçe başlıkta Arapça ad) tarayıcının tırnaklı yazısına düşmesin
const WEB = Object.fromEntries([LATIN, ARABIC].map((f) => [f.family, { ...f, family: `${f.family}, system-ui, -apple-system, Segoe UI, Roboto, sans-serif` }]));

const FILES: Record<string, number> = {
  [LATIN.family]: require('../../assets/fonts/MatafKalem.ttf'),
  [ARABIC.family]: require('../../assets/fonts/MatafRika.ttf'),
};

/** Dilin başlık hattı; `done` yükleme bitti (ya da olmadı) demektir */
export function useHeadFont(lang: Lang): { font: HeadFont | null; done: boolean } {
  const f = headFor(lang);
  const [state, setState] = useState<Record<string, 'ok' | 'fail'>>(() => (isLoaded(f.family) ? { [f.family]: 'ok' } : {}));
  useEffect(() => {
    let alive = true;
    const end = (v: 'ok' | 'fail') => { if (alive) setState((s) => (s[f.family] === v ? s : { ...s, [f.family]: v })); };
    loadAsync({ [f.family]: { uri: FILES[f.family], display: FontDisplay.SWAP } }).then(() => end('ok'), () => end('fail'));
    return () => { alive = false; };
  }, [f.family]);
  // Web: yazı gelince tarayıcı kendisi değiştirir; ekranları yeniden kurmamak için aile adı baştan verilir
  if (Platform.OS === 'web') return { font: WEB[f.family], done: true };
  return { font: state[f.family] === 'ok' ? f : null, done: !!state[f.family] };
}
