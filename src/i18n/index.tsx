// Dil: seçim cihazda saklanır, ilk açılışta telefonun dili. Arapçada düzen sağdan sola döner: telefonda I18nManager
// (yeniden başlatınca), web'de sayfanın dir özniteliği (hemen).
import AsyncStorage from '@react-native-async-storage/async-storage';
import { getLocales } from 'expo-localization';
import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { I18nManager, Platform, View } from 'react-native';

import { restartApp } from '@/services/restart';
import { saveItem } from '@/services/storage';
import { rtlText } from './format';
import { DICTS, FALLBACK, LANGS, type Key, type Lang } from './strings';

type Ctx = {
  lang: Lang;
  setLang: (l: Lang) => void;
  t: (key: Key, vars?: Record<string, string | number>) => string;
  rtl: boolean;
};

const I18nContext = createContext<Ctx | null>(null);
const STORE_KEY = 'mataf.lang';
const isLang = (v: string | null | undefined): v is Lang => LANGS.some((l) => l.code === v);
const isRtl = (l: Lang) => LANGS.find((x) => x.code === l)?.rtl ?? false;

function detect(): Lang {
  try {
    const code = getLocales()[0]?.languageCode ?? 'tr';
    return isLang(code) ? code : 'en';
  } catch {
    return 'tr';
  }
}
/** Telefonun düzen yönünü dile göre ayarlar; yeniden başlatınca geçerli olur. Yön değişecekse true. */
export function applyDirection(l: Lang) {
  const rtl = isRtl(l);
  if (Platform.OS === 'web' || rtl === I18nManager.isRTL) return false;
  I18nManager.allowRTL(rtl);
  I18nManager.forceRTL(rtl);
  return true;
}

/** Kayıt, uygulama yüklenirken okunmaya başlar; ilk çizim doğru dilde olsun (önceden telefonun dili bir an görünüyordu). */
const stored = AsyncStorage.getItem(STORE_KEY).then((v) => (isLang(v) ? v : detect()), detect);

/**
 * Web'de sağdan sola düzen. react-native-web her yazıya dir="auto" koyar: Arapça ekranda Latin harfli adlar
 * ("Bağcılar Meydan", "MATAF") satırın öbür ucuna yaslanıyordu. Yazının temel sınıfındaki hizalama sağa çevrilir;
 * ortalanmış ve elle hizalanmış yazılar kendi sınıflarıyla olduğu gibi kalır. Yazı kutusu boşken de dir="auto" soldan
 * sağa sayılır: ipucu yazısının üç noktası ters uca düşüyordu, boş kutunun yönü ayrıca verilir (0.28.0).
 */
const INPUT_CSS = 'html[dir=rtl] input:placeholder-shown,html[dir=rtl] textarea:placeholder-shown{direction:rtl;text-align:right}';
/**
 * iPhone'da düğmeye uzun basınca Safari üstündeki yazıyı seçmeye başlıyor ve basış yarım kalıyor: tavaf ve sa'y kilidi
 * (basılı tutunca açılır) açılmıyordu. Düğmelerdeki yazı seçilmez (0.28.0).
 */
const PRESS_CSS = '[role=button],[role=tab],[role=switch],[role=radio],[role=checkbox],[role=link],[role=search]{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}';
function setPageDirection(lang: Lang) {
  const rtl = isRtl(lang);
  document.documentElement.dir = rtl ? 'rtl' : 'ltr';
  document.documentElement.lang = lang;
  if (!document.getElementById('mataf-css')) {
    const el = document.createElement('style');
    el.id = 'mataf-css';
    el.textContent = INPUT_CSS + PRESS_CSS;
    document.head.appendChild(el);
  }
  const sheet = (document.getElementById('react-native-stylesheet') as HTMLStyleElement | null)?.sheet;
  for (const r of Array.from(sheet?.cssRules ?? [])) {
    if (!(r instanceof CSSStyleRule) || !r.selectorText.startsWith('.css-')) continue;
    if (r.style.textAlign === 'start' || r.style.textAlign === 'right') r.style.textAlign = rtl ? 'right' : 'start';
  }
}

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<Lang | null>(null);

  useEffect(() => {
    let alive = true;
    stored.then((l) => {
      if (!alive) return;
      applyDirection(l);
      setLangState((cur) => cur ?? l);
    });
    return () => { alive = false; };
  }, []);

  const setLang = useCallback((l: Lang) => {
    setLangState(l);
    const saved = saveItem(STORE_KEY, l);
    // Telefonda düzen ancak yeniden başlatınca döner: seçim yazılınca uygulama kendini yeniden açar
    if (applyDirection(l)) saved.then(() => setTimeout(restartApp, 350));
  }, []);

  useEffect(() => {
    if (lang && Platform.OS === 'web' && typeof document !== 'undefined') setPageDirection(lang);
  }, [lang]);

  const t = useCallback(
    (key: Key, vars?: Record<string, string | number>) => {
      let s = DICTS[lang ?? 'tr'][key] ?? DICTS.en[key] ?? FALLBACK[key] ?? key;
      if (vars) for (const [k, v] of Object.entries(vars)) s = s.split(`{${k}}`).join(String(v));
      return lang === 'ar' ? rtlText(s) : s;
    },
    [lang],
  );

  const value = useMemo(() => (lang ? { lang, setLang, t, rtl: isRtl(lang) } : null), [lang, setLang, t]);
  if (!value) return null; // kayıtlı dil okunana kadar (birkaç ms) açılış ekranı kalır
  return <I18nContext.Provider value={value}>{Platform.OS === 'web' ? <WebDirection lang={value.lang}>{children}</WebDirection> : children}</I18nContext.Provider>;
}

/**
 * react-native-web `start`/`end` ile yazılan kenarları (ve açma düğmesinin topuzunu) yalnız bir üst görünümün `dir`
 * değerine bakarak çevirir; verilmeyince Arapçada boşluklar ve düğmeler sol kenara göre kalıyordu (0.28.0).
 */
function WebDirection({ lang, children }: { lang: Lang; children: React.ReactNode }) {
  const dir = { dir: isRtl(lang) ? 'rtl' : 'ltr', lang } as object;
  return <View {...dir} style={{ flex: 1 }}>{children}</View>;
}

export function useI18n() {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error('useI18n must be used inside I18nProvider');
  return ctx;
}

/**
 * Düzen sağdan sola mı? Telefonda I18nManager (dil değişince yeniden başlatmadan sonra döner), web'de seçili dil
 * (sayfa yönü hemen döner). Sağlayıcı dışında da çalışır (soldan sağa sayar).
 */
export function useLayoutRtl() {
  const ctx = useContext(I18nContext);
  return Platform.OS === 'web' ? !!ctx?.rtl : I18nManager.isRTL;
}

/** Çok dilli içerik alanından (ör. kapı adı) uygun dili seçer. */
export function pick(text: { tr: string; en?: string; ar?: string }, lang: Lang) {
  const s = text[lang] ?? text.en ?? text.tr;
  return lang === 'ar' ? rtlText(s) : s;
}
