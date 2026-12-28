// Ana sayfanın üstü (0.26.0, proje sahibinin isteği): yakındaki İslam eserinin gerçek fotoğrafı (güneş batınca gece
// fotoğrafı) ya da gökyüzü çizimi (Ayarlar → Ana sayfa → Üstteki görsel). Fotoğraf gelene dek, internet yoksa ya da
// açılmazsa çizim görünür; Mekke ve Medine fotoğrafları uygulamaya gömülü (data/landmarkAssets.ts), diğerleri bir kez
// indirilince cihazda saklanır. Fotoğrafa dokununca yapının hikâyesi açılır (/yapi/[id]); altta adı ve fotoğraf atfı.
// Fotoğraf değişince (gece/gündüz, başka yapı) bileşen anahtarıyla yeniden kurulur.
import { Image } from 'expo-image';
import { router } from 'expo-router';
import { useId, useState, type ReactNode } from 'react';
import { Pressable, StyleSheet, Text, View, type StyleProp, type ViewStyle } from 'react-native';
import Svg, { Defs, LinearGradient, Rect, Stop } from 'react-native-svg';

import { Icon } from '@/components/Icon';
import { SkyScene } from '@/components/SkyScene';
import { fs } from '@/constants/theme';
import { LANDMARK_ASSETS } from '@/data/landmarkAssets';
import type { Landmark } from '@/data/landmarks';
import { pick } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { uaHeaders } from '@/services/ua';
import { creditText, type Shot } from '@/services/landmarks';
import type { SceneKind, ScenePalette } from '@/services/skyScene';

/** Üstteki çiplerin renkleri (çizimde gökyüzünden, fotoğrafta sabit koyu cam) */
export type HeroInk = Pick<ScenePalette, 'text' | 'textSoft' | 'glass' | 'glassBorder'>;
const INK: HeroInk = { text: '#FFFFFF', textSoft: 'rgba(255,255,255,0.88)', glass: 'rgba(14,10,6,0.42)', glassBorder: 'rgba(255,255,255,0.30)' };
const fill = StyleSheet.absoluteFill;

const L = {
  open: { tr: 'Hikâyesini aç', en: 'Open its story', ar: 'افتح قصته' },
};

type Props = {
  lm: Landmark | null;
  shot: Shot | null;
  lang: Lang;
  now: Date;
  lat: number;
  lng: number;
  kind: SceneKind;
  height: number;
  /** Ekran okuyucu için gökyüzü çiziminin özeti */
  label?: string;
  /** Alttan üstüne binen kartın payı (px): yapının adı bunun üstünde durur */
  overlap: number;
  style?: StyleProp<ViewStyle>;
  children: (p: HeroInk) => ReactNode;
};

export function HomeHero({ lm, shot, lang, now, lat, lng, kind, height, label, overlap, style, children }: Props) {
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const [state, setState] = useState<'wait' | 'ok' | 'fail'>('wait');
  const photo = !!lm && !!shot && state !== 'fail';
  const shown = photo && state === 'ok';
  const asset = shot ? LANDMARK_ASSETS[shot.key] : undefined;
  const source = shot ? (asset ?? { uri: shot.photo.url, headers: uaHeaders() }) : null;
  const name = lm ? pick(lm.name, lang) : '';
  const credit = shot ? creditText(shot.photo, lang) : '';

  return (
    <View style={[{ height, overflow: 'hidden', backgroundColor: '#1D2735' }, style]}>
      {!shown && (
        <SkyScene now={now} lat={lat} lng={lng} kind={kind} height={height} label={label} style={fill}>
          {children}
        </SkyScene>
      )}
      {photo && source && (
        <View style={[fill, { opacity: shown ? 1 : 0 }]} pointerEvents={shown ? 'box-none' : 'none'}>
          <Image source={source} style={fill} contentFit="cover" cachePolicy="disk" transition={350}
            onLoad={() => setState('ok')} onError={() => setState('fail')} accessible={false} />
          {shot?.dim && <View style={[fill, { backgroundColor: 'rgba(6,10,26,0.45)' }]} pointerEvents="none" />}
          {/* Üstte ve altta koyulaşma: yazılar her fotoğrafta okunsun */}
          <Svg style={fill} width="100%" height="100%" pointerEvents="none">
            <Defs>
              <LinearGradient id={`top${uid}`} x1="0" y1="0" x2="0" y2="1">
                <Stop offset="0" stopColor="#000" stopOpacity={0.55} />
                <Stop offset="1" stopColor="#000" stopOpacity={0} />
              </LinearGradient>
              <LinearGradient id={`bot${uid}`} x1="0" y1="0" x2="0" y2="1">
                <Stop offset="0" stopColor="#000" stopOpacity={0} />
                <Stop offset="1" stopColor="#000" stopOpacity={0.62} />
              </LinearGradient>
            </Defs>
            <Rect x="0" y="0" width="100%" height="42%" fill={`url(#top${uid})`} />
            <Rect x="0" y="52%" width="100%" height="48%" fill={`url(#bot${uid})`} />
          </Svg>
          <Pressable style={fill} onPress={() => lm && router.push({ pathname: '/yapi/[id]', params: { id: lm.id } })}
            accessibilityRole="button" accessibilityLabel={`${name}, ${lm ? pick(lm.city, lang) : ''}. ${pick(L.open, lang)}`} />
          {shown && <View style={fill} pointerEvents="box-none">{children(INK)}</View>}
          {shown && lm && (
            <View style={{ position: 'absolute', left: 16, right: 16, bottom: overlap + 10, alignItems: 'flex-start', gap: 4 }} pointerEvents="box-none">
              <Pressable onPress={() => router.push({ pathname: '/yapi/[id]', params: { id: lm.id } })} accessibilityRole="button"
                accessibilityLabel={`${name}. ${pick(L.open, lang)}`} hitSlop={6}
                style={{ maxWidth: '100%', minHeight: 44, paddingHorizontal: 14, paddingVertical: 6, borderRadius: 22, flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: INK.glass, borderWidth: 1, borderColor: INK.glassBorder }}>
                <Text style={{ flexShrink: 1, fontSize: fs(14), fontWeight: '700', color: INK.text }} numberOfLines={2}>
                  {name}<Text style={{ fontWeight: '500', color: INK.textSoft }}>{`\u00A0· ${pick(lm.city, lang)}`}</Text>
                </Text>
                <Icon name="chevron" size={13} color={INK.text} />
              </Pressable>
              <Text style={{ fontSize: fs(10.5), color: INK.textSoft, textShadowColor: 'rgba(0,0,0,0.6)', textShadowRadius: 3 }} numberOfLines={1}>{credit}</Text>
            </View>
          )}
        </View>
      )}
    </View>
  );
}
