// Kıble pusulası: kadran yalnız döner (yerel animasyon sürücüsü, 60 fps); yön yumuşatılmış sensörden gelir.
import * as Haptics from 'expo-haptics';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Animated, Easing, Text, View, useWindowDimensions } from 'react-native';
import Svg, { Circle, G, Path, Text as SvgText } from 'react-native-svg';

import { SVG_FONT } from '@/components/SvgPrims';
import { Btn, Header, Screen, T } from '@/components/ui';
import { C } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { askLocation } from '@/services/askLocation';
import { inform } from '@/services/dialog';
import { askCompass, compassNeedsTap, kmTo, useCoarseLocation, useHeading } from '@/services/location';
import { qiblaDeg } from '@/services/prayer';
import { useTheme } from '@/services/ThemeContext';

const L = {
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
export default function Qibla({ back = true }: { back?: boolean } = {}) {
  const { t, lang } = useI18n();
  const { prefs } = useTheme();
  const { width } = useWindowDimensions();
  const size = Math.min(320, width - 48);
  const { fix, denied } = useCoarseLocation();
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
    Animated.timing(rot, { toValue: next, duration: prefs.reduceMotion ? 0 : 140, easing: Easing.out(Easing.quad), useNativeDriver: true }).start();
  }, [heading, rot, prefs.reduceMotion]);
  const spin = rot.interpolate({ inputRange: [-36000, 36000], outputRange: ['-36000deg', '36000deg'] });

  const wasAligned = useRef(false);
  useEffect(() => {
    if (aligned && !wasAligned.current && prefs.haptics) Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => undefined);
    wasAligned.current = aligned;
  }, [aligned, prefs.haptics]);

  const dial = useMemo(() => (
    <Svg width={size} height={size} viewBox="0 0 300 300">
      <Circle cx={150} cy={150} r={140} fill={C.bg} stroke={C.borderStrong} strokeWidth={2} />
      {Array.from({ length: 72 }, (_, i) => {
        const a = (i * 5 * Math.PI) / 180;
        const r0 = i % 6 === 0 ? 124 : 130;
        return <Path key={i} d={`M${150 + r0 * Math.sin(a)} ${150 - r0 * Math.cos(a)} L${150 + 138 * Math.sin(a)} ${150 - 138 * Math.cos(a)}`} stroke={C.border} strokeWidth={i % 6 === 0 ? 2 : 1} />;
      })}
      {(lang === 'en' ? ['N', 'E', 'S', 'W'] : lang === 'ar' ? ['ش', 'ق', 'ج', 'غ'] : ['K', 'D', 'G', 'B']).map((l, i) => (
        <SvgText key={i} x={150 + 106 * Math.sin((i * Math.PI) / 2)} y={156 - 106 * Math.cos((i * Math.PI) / 2)} fontSize={16} fontWeight="700" fill={i === 0 ? C.accent : C.muted} textAnchor="middle" fontFamily={SVG_FONT}>{l}</SvgText>
      ))}
      {q != null && (
        <G rotation={q} origin="150, 150">
          <Path d="M150 34 L163 150 L137 150 Z" fill={C.accent} />
          <Path d="M150 266 L137 150 L163 150 Z" fill={C.borderStrong} />
          {/* Açık çizgi: koyu temada siyah küp zeminde kayboluyordu */}
          <Path d="M142 18 h16 v14 h-16 z" fill="#1A1A1A" stroke={C.ink} strokeWidth={1.5} />
          <Path d="M142 22 h16" stroke="#C9A227" strokeWidth={2} />
        </G>
      )}
    </Svg>
  ), [q, lang, size]);

  return (
    <Screen>
      <Header back={back} title={t('qibla.title')} subtitle={q != null ? t('qibla.dir', { d: Math.round(q) }) : pick(denied ? L.perm : L.locating, lang)} />
      {denied && !fix && <Btn title={pick(L.allow, lang)} icon="locate" onPress={() => { askLocation(t, lang).catch(() => undefined); }} />}
      <View style={{ alignItems: 'center', marginTop: 24 }}>
        <View style={{ width: size, height: size }}>
          <Animated.View style={{ width: size, height: size, transform: [{ rotate: spin }] }}>{dial}</Animated.View>
          <Svg width={size} height={size} viewBox="0 0 300 300" style={{ position: 'absolute' }} pointerEvents="none">
            <Path d="M150 2 L159 20 L141 20 Z" fill={aligned ? C.open : C.ink} />
            <Circle cx={150} cy={150} r={10} fill={aligned ? C.open : C.ink} />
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
