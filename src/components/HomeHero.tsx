// Ana sayfanın üstü: yakındaki İslam eserinin kalem ve suluboya çizimi (0.29.0, proje sahibinin isteği), gerçek
// fotoğrafı ya da gökyüzü çizimi (Ayarlar → Ana sayfa → Üstteki görsel). Güneş batınca gece çizimi ya da fotoğrafı;
// koyu temada hep gece çizimi (gündüz çizimi saydamdır, koyu kâğıtta görünmez).
// Çizimler ve Mekke, Medine fotoğrafları uygulamaya gömülü (data/landmarkAssets.ts); çizimi olmayan yapının fotoğrafı
// ağdan gelir ve cihazda saklanır. Görsel gelmezse (web'de çizim de ağdan iner) gökyüzü çizimi görünür. Dokununca
// yapının hikâyesi açılır (/yapi/[id]); altta adı ve atıf (lisans şartı, kaldırılmaz). Görsel değişince bileşen
// anahtarıyla yeniden kurulur.
import { Image } from 'expo-image';
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, View, useWindowDimensions } from 'react-native';

import { Icon } from '@/components/Icon';
import { GoldFrame, PenArt, PenDraw } from '@/components/PenDraw';
import { SkyScene } from '@/components/SkyScene';
import { C, fs, getTextScale, hs, isDark } from '@/constants/theme';
import { LANDMARK_ASSETS, LANDMARK_DRAWINGS } from '@/data/landmarkAssets';
import type { Landmark } from '@/data/landmarks';
import { pick } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { creditText, drawingCredit, drawingSource, type Shot } from '@/services/landmarks';
import type { SceneKind } from '@/services/skyScene';
import { useTheme } from '@/services/ThemeContext';
import { uaHeaders } from '@/services/ua';

export type HeroMode = 'pen' | 'photo' | 'art';
const fill = StyleSheet.absoluteFill;
/** Çizimlerin en/boy oranı (tools/pen/draw.py) */
const RATIO = 960 / 686;
/** Bu açılışta çizilmiş resimler: ana sayfaya her dönüşte yeniden çizilmesin */
const drawn = new Set<string>();

const L = {
  open: { tr: 'Hikâyesini aç', en: 'Open its story', ar: 'افتح قصته' },
  waiting: { tr: 'Konum alınıyor…', en: 'Getting location…', ar: 'جارٍ تحديد الموقع…' },
};

type Props = {
  mode: HeroMode;
  /** Yapı ve görseli; konum beklenirken ve gökyüzü çiziminde yok */
  lm: Landmark | null;
  shot: Shot | null;
  lang: Lang;
  now: Date;
  lat: number;
  lng: number;
  kind: SceneKind;
  /** Ekran okuyucu için gökyüzü çiziminin özeti */
  label?: string;
};

export function HomeHero({ mode, lm, shot, lang, now, lat, lng, kind, label }: Props) {
  const { width, height } = useWindowDimensions();
  const { still } = useTheme();
  // Alçak ekranda ve büyük yazıda resim küçülür: sıradaki vakit ilk bakışta görünsün
  const w = Math.round(Math.min(width - 32, (height * 0.36 * RATIO) / getTextScale()));
  const h = Math.round(w / RATIO);
  const art = mode === 'pen' && lm ? LANDMARK_DRAWINGS[lm.id] : undefined;
  const dark = isDark();
  const night = dark || !!shot?.night;
  const key = art ? `${lm?.id}-${night ? 'n' : 'd'}` : '';
  const [failed, setFailed] = useState(false);
  const [again] = useState(() => drawn.has(key));

  if (mode !== 'art' && (!lm || !shot)) {
    return (
      <View style={{ height: h, alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ ...hs(16), color: C.muted }}>{pick(L.waiting, lang)}</Text>
      </View>
    );
  }
  if (!lm || !shot || failed) {
    return (
      <View style={{ alignItems: 'center' }}>
        <GoldFrame w={w} h={h}><SkyScene now={now} lat={lat} lng={lng} kind={kind} height={h - 12} label={label} style={fill} /></GoldFrame>
      </View>
    );
  }

  const name = pick(lm.name, lang), city = pick(lm.city, lang);
  const open = () => router.push({ pathname: '/yapi/[id]', params: { id: lm.id } });
  const from = drawingSource(lm);
  const picture = art && (night ? art.night : art.day);
  return (
    <Pressable onPress={open} accessibilityRole="button" accessibilityLabel={`${name}, ${city}. ${pick(L.open, lang)}`} style={{ alignItems: 'center' }}>
      {art && picture ? (
        still || again ? <PenArt w={w} h={h} src={picture} onError={() => setFailed(true)} />
          : <PenDraw w={w} h={h} ink={art.ink} tint={dark ? C.ink : undefined} art={picture} onDone={() => { drawn.add(key); }} onError={() => setFailed(true)} />
      ) : (
        <GoldFrame w={w} h={h}>
          <Image source={LANDMARK_ASSETS[shot.key] ?? { uri: shot.photo.url, headers: uaHeaders() }} style={fill} contentFit="cover" cachePolicy="disk" transition={350}
            onError={() => setFailed(true)} accessible={false} />
          {shot.dim && <View style={[fill, { backgroundColor: 'rgba(6,10,26,0.45)' }]} />}
        </GoldFrame>
      )}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6, paddingTop: art ? 0 : 6, maxWidth: '100%' }}>
        <Text style={{ ...hs(18), flexShrink: 1, color: C.ink, textAlign: 'center' }}>{name} <Text style={{ color: C.accent }}>{`· ${city}`}</Text></Text>
        <Icon name="chevron" size={15} color={C.accent} />
      </View>
      <Text style={{ fontSize: fs(11), color: C.muted, textAlign: 'center' }}>{art && from ? drawingCredit(from, lang) : creditText(shot.photo, lang)}</Text>
    </Pressable>
  );
}
