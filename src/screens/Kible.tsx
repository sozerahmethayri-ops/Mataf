// Kıble pusulası: kadran yalnız döner (yerel animasyon sürücüsü, 60 fps); yön yumuşatılmış sensörden gelir.
import * as Haptics from 'expo-haptics';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Animated, Easing, Text, View, useWindowDimensions } from 'react-native';
import Svg, { Circle, G, Path, Text as SvgText } from 'react-native-svg';

import { Rosette } from '@/components/ink';
import { SVG_FONT } from '@/components/SvgPrims';
import { Btn, Header, Screen, T } from '@/components/ui';
import { C } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { askLocation } from '@/services/askLocation';
import { inform } from '@/services/dialog';
import { roughPath } from '@/services/ink';
import { askCompass, compassNeedsTap, kmTo, useCoarseLocation, useHeading } from '@/services/location';
import { qiblaDeg } from '@/services/prayer';
import { useSavedPlace } from '@/services/prayerPlace';
import { useTheme } from '@/services/ThemeContext';

const L = {
  byCity: { tr: '{c} için kıble yönü: {d}° (kuzeyden)', en: 'Qibla for {c}: {d}° from north', ar: 'القبلة من {c}: {d}° من الشمال' },
  perm: { tr: 'Kıble yönü için konum gerekli', en: 'Location is needed for the qibla', ar: 'يلزم الموقع لتحديد القبلة' },
  allow: { tr: 'Konuma izin ver', en: 'Allow location', ar: 'اسمح بالموقع' },
  locating: { tr: 'Konum alınıyor…', en: 'Getting location…', ar: 'جارٍ تحديد الموقع…' },
  right: { tr: 'Sağa dönün', en: 'Turn right', ar: 'استدر يمينًا' },
  left: { tr: 'Sola dönün', en: 'Turn left', ar: 'استدر يسارًا' },
  behind: { tr: 'Arkanıza dönün', en: 'Turn around', ar: 'استدر إلى الخلف' },
  flat: { tr: 'Telefonu düz tutun. Renkli ok yukarıyı gösterince kıbleye dönmüş olursunuz.', en: 'Hold the phone flat. When the coloured arrow points up, you face the Qibla.', ar: 'أمسك الهاتف مستويًا. عندما يشير السهم الملوّن إلى الأعلى تكون متجهًا إلى القبلة.' },
  open: { tr: 'Pusulayı aç', en: 'Turn on the compass', ar: 'شغّل البوصلة' },
  openSub: { tr: 'iPhone pusula için bir kez izin ister.', en: 'iPhone asks once for compass access.', ar: 'يطلب الآيفون الإذن بالبوصلة مرة واحدة.' },
  noCompass: { tr: 'Pusula izni verilmedi. Sayfayı kapatıp yeniden açın, sonra “Pusulayı aç”a dokunup izin verin.', en: 'Compass access was not allowed. Close and reopen the page, then tap “Turn on the compass” and allow it.', ar: 'لم يُسمح بالبوصلة. أغلق الصفحة وافتحها من جديد، ثم اضغط «شغّل البوصلة» واسمح بها.' },
  dist: { tr: 'Kâbe’ye uzaklık', en: 'Distance to the Kaaba', ar: 'المسافة إلى الكعبة' },
  calib: { tr: 'Pusulayı kalibre etmek için telefonu havada 8 çizerek hareket ettirin. Metal ve mıknatıslardan uzak tutun.', en: 'To calibrate, move the phone in a figure 8. Keep away from metal and magnets.', ar: 'للمعايرة حرّك الهاتف على شكل الرقم 8، وأبعده عن المعادن.' },
};

/** `back`: yığın ekranında geri düğmesi; alt sekmede (0.25.0) yok. */
/** Pusulanın kalem çizgileri: beş derecede bir kısa, otuz derecede bir uzun çentik; ibre, Kâbe ve üstteki işaret */
const tick = (deg: number, r0: number, r1: number) => {
  const a = (deg * Math.PI) / 180, s = Math.sin(a), c = Math.cos(a);
  return `M${150 + r0 * s} ${150 - r0 * c}L${150 + r1 * s} ${150 - r1 * c}`;
};
const every = (step: number, r0: number, r1: number) => roughPath(Array.from({ length: 360 / step }, (_, i) => tick(i * step, r0, r1)).join(''), 0.4, step);
const TICKS = { minor: every(5, 117, 122), major: every(30, 111, 122) };
const NEEDLE = {
  front: roughPath('M150 32L162 146 150 150 138 146Z', 0.7, 2), back: roughPath('M150 262L138 154 150 150 162 154Z', 0.7, 3),
  kaaba: roughPath('M139 7H161V29H139Z', 0.6, 4), top: roughPath('M150 -4L161 17H139Z', 0.6, 5),
};

export default function Qibla({ back = true }: { back?: boolean } = {}) {
  const { t, lang } = useI18n();
  const { prefs, still } = useTheme();
  const { width } = useWindowDimensions();
  const size = Math.min(320, width - 48);
  const { fix: here, denied } = useCoarseLocation();
  // Konum izni yoksa elle seçilen şehrin yönü: şehir içinde fark bir dereceyi bulmaz
  const { place, city } = useSavedPlace();
  const fix = here ?? (denied && place === 'city' && city ? city : null);
  // iPhone'da (web) pusula izni yalnız dokunuşla istenebilir; izin verilince yön okuması yeniden başlar
  const [tries, setTries] = useState(0);
  const [needsTap, setNeedsTap] = useState(compassNeedsTap);
  const heading = useHeading(!needsTap, tries);
  const openCompass = () => {
    askCompass().then((ok) => {
      if (ok) { setNeedsTap(false); setTries((n) => n + 1); } else inform(t, pick(L.open, lang), pick(L.noCompass, lang));
    }).catch(() => undefined);
  };
  const q = fix ? qiblaDeg(fix.lat, fix.lng) : null;
  const rel = q != null && heading != null ? (q - heading + 360) % 360 : null;
  const aligned = rel != null && (rel < 4 || rel > 356);
  const metres = fix ? kmTo('makkah', fix) * 1000 : null;

  // Kadranın dönüşü: açı sarılmadan (359° → 1° tam tur atmasın) sürekli bir değere çevrilir
  const [rot] = useState(() => new Animated.Value(0));
  const cont = useRef<number | null>(null);
  useEffect(() => {
    if (heading == null) return;
    const target = -heading;
    const prev = cont.current ?? target;
    const next = prev + ((((target - prev) % 360) + 540) % 360) - 180;
    cont.current = next;
    Animated.timing(rot, { toValue: next, duration: still ? 0 : 140, easing: Easing.out(Easing.quad), useNativeDriver: true }).start();
  }, [heading, rot, still]);
  const spin = rot.interpolate({ inputRange: [-36000, 36000], outputRange: ['-36000deg', '36000deg'] });

  const wasAligned = useRef(false);
  useEffect(() => {
    if (aligned && !wasAligned.current && prefs.haptics) Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => undefined);
    wasAligned.current = aligned;
  }, [aligned, prefs.haptics]);

  const dial = useMemo(() => (
    <Svg width={size} height={size} viewBox="0 0 300 300">
      <Rosette />
      <Path d={TICKS.minor} stroke={C.lineSoft} strokeWidth={1.1} strokeLinecap="round" />
      <Path d={TICKS.major} stroke={C.line} strokeWidth={1.9} strokeLinecap="round" />
      {(lang === 'en' ? ['N', 'E', 'S', 'W'] : lang === 'ar' ? ['ش', 'ق', 'ج', 'غ'] : ['K', 'D', 'G', 'B']).map((l, i) => (
        <SvgText key={i} x={150 + 97 * Math.sin((i * Math.PI) / 2)} y={156 - 97 * Math.cos((i * Math.PI) / 2)} fontSize={17} fontWeight="700" fill={i === 0 ? C.accent : C.muted} textAnchor="middle" fontFamily={SVG_FONT}>{l}</SvgText>
      ))}
      {q != null && (
        <G rotation={q} origin="150, 150">
          <Path d={NEEDLE.front} fill={C.accent} stroke={C.line} strokeWidth={1.3} strokeLinejoin="round" />
          <Path d={NEEDLE.back} fill={C.mark} stroke={C.line} strokeWidth={1.3} strokeLinejoin="round" />
          {/* Açık çizgi: koyu temada siyah küp zeminde kayboluyordu */}
          <Path d={NEEDLE.kaaba} fill="#1A1A1A" stroke={C.ink} strokeWidth={1.4} strokeLinejoin="round" />
          <Path d="M139.5 13.6h21" stroke="#D9B440" strokeWidth={2.6} />
        </G>
      )}
    </Svg>
  ), [q, lang, size]);

  return (
    <Screen>
      <Header back={back} title={t('qibla.title')} subtitle={q != null ? (here ? t('qibla.dir', { d: Math.round(q) }) : pick(L.byCity, lang).replace('{c}', city!.name[lang]).replace('{d}', String(Math.round(q)))) : pick(denied ? L.perm : L.locating, lang)} />
      {denied && !here && <Btn title={pick(L.allow, lang)} icon="locate" kind={fix ? 'secondary' : 'primary'} onPress={() => { askLocation(t, lang).catch(() => undefined); }} />}
      <View style={{ alignItems: 'center', marginTop: 24 }}>
        <View style={{ width: size, height: size }}>
          <Animated.View style={{ width: size, height: size, transform: [{ rotate: spin }] }}>{dial}</Animated.View>
          <Svg width={size} height={size} viewBox="0 0 300 300" style={{ position: 'absolute' }} pointerEvents="none">
            <Path d={NEEDLE.top} fill={aligned ? C.open : C.ink} stroke={C.bg} strokeWidth={1.5} strokeLinejoin="round" />
            <Circle cx={150} cy={150} r={11} fill={C.rule} stroke={aligned ? C.open : C.line} strokeWidth={aligned ? 4 : 1.6} />
          </Svg>
        </View>
      </View>
      {needsTap ? (
        <>
          <Btn title={pick(L.open, lang)} icon="compass" onPress={openCompass} />
          <Text style={[T.small, { textAlign: 'center' }]}>{pick(L.openSub, lang)}</Text>
        </>
      ) : (
        <Text accessibilityLiveRegion="polite" style={[T.h2, { textAlign: 'center', color: aligned ? C.open : C.ink }]}>
          {heading == null ? t('qibla.noSensor') : rel == null ? '' : aligned ? t('qibla.aligned') : pick(rel > 150 && rel < 210 ? L.behind : rel < 180 ? L.right : L.left, lang)}
        </Text>
      )}
      {metres != null && <Text style={[T.muted, { textAlign: 'center' }]}>{pick(L.dist, lang)}: {distance(metres, lang)}</Text>}
      {heading != null && <Text style={[T.small, { textAlign: 'center' }]}>{pick(L.flat, lang)}</Text>}
      <Text style={[T.small, { textAlign: 'center' }]}>{pick(L.calib, lang)}</Text>
    </Screen>
  );
}
