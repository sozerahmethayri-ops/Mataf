// İslam eseri (0.26.0): altın çerçevede gerçek fotoğraf (gündüz/gece), hikâye, yapım yılı ve mimar, uzaklık, yol tarifi
// ve fotoğraf atfı (çeken, lisans, Commons sayfası). Fotoğraf inmezse (internet yok) kalem çizimi görünür. Çizim başka
// fotoğraftan yapıldıysa onun kaynağı da yazar. Ana sayfadaki çizime dokununca ya da İslam eserleri listesinden açılır.
// Dinî bilgi içerdiği için ilahiyatçı kontrolü notu durur.
import { Image } from 'expo-image';
import { router, useLocalSearchParams } from 'expo-router';
import { useMemo, useState } from 'react';
import { Linking, Pressable, Text, View } from 'react-native';

import { Icon } from '@/components/Icon';
import { GoldFrame } from '@/components/PenDraw';
import { Btn, Card, Header, ListRow, Screen, Segmented, T } from '@/components/ui';
import { C, fs, hs, isDark } from '@/constants/theme';
import { LANDMARK_ASSETS, LANDMARK_DRAWINGS } from '@/data/landmarkAssets';
import { COUNTRIES } from '@/data/landmarks';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { goTo } from '@/services/directions';
import { NIGHT_ALT, commonsPage, creditText, drawingLine, drawingSource, landmarkById, sourcePage } from '@/services/landmarks';
import { meters } from '@/services/transport';
import { usePrayerPlace } from '@/services/prayerPlace';
import { skyNow } from '@/services/sky';
import { uaHeaders } from '@/services/ua';

const L = {
  missing: { tr: 'Yapı bulunamadı', en: 'Place not found', ar: 'لم يُعثر على المكان' },
  day: { tr: 'Gündüz', en: 'Day', ar: 'نهارًا' },
  night: { tr: 'Gece', en: 'Night', ar: 'ليلًا' },
  built: { tr: 'Yapım', en: 'Built', ar: 'البناء' },
  by: { tr: 'Mimar', en: 'Architect', ar: 'المعمار' },
  away: { tr: 'Uzaklık', en: 'Distance', ar: 'المسافة' },
  route: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  photo: { tr: 'Fotoğraf', en: 'Photo', ar: 'الصورة' },
  license: { tr: 'Lisansı aç', en: 'Open licence', ar: 'افتح الترخيص' },
  commons: { tr: 'Wikimedia Commons’ta aç', en: 'Open on Wikimedia Commons', ar: 'افتح في ويكيميديا كومنز' },
  drawnFrom: { tr: 'Çizimin yapıldığı fotoğraf', en: 'Photo the drawing is based on', ar: 'الصورة التي رُسم عنها' },
  facts: { tr: 'Konum ve yapım yılı Wikidata’dan (CC0), hikâye genel kaynaklardan derlendi. Henüz bir ilahiyatçı kontrolünden geçmedi.', en: 'Location and dates from Wikidata (CC0); the story was compiled from general sources. Not yet reviewed by a scholar.', ar: 'الموقع والتاريخ من ويكي بيانات (CC0)، والقصة من مصادر عامة. لم يراجعها عالم بعد.' },
  all: { tr: 'Diğer İslam eserleri', en: 'Other Islamic landmarks', ar: 'معالم إسلامية أخرى' },
  allSub: { tr: 'Ülke ülke, size uzaklığıyla', en: 'Country by country, with distance', ar: 'حسب البلد مع المسافة' },
} satisfies Record<string, ML>;

export default function YapiScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { lang: lg } = useI18n();
  const lm = landmarkById(id);
  const { loc } = usePrayerPlace(lg);
  // Yapının bulunduğu yerde gece ise gece fotoğrafıyla açılır
  const [nightThere] = useState(() => (lm ? skyNow(new Date(), lm.lat, lm.lng).sun.alt < NIGHT_ALT : false));
  const [pickNight, setPickNight] = useState<boolean | null>(null);
  const night = !!lm?.night && (pickNight ?? nightThere);
  const away = useMemo(() => (lm ? meters(loc, lm) : 0), [lm, loc]);
  const [failed, setFailed] = useState<string | null>(null);

  if (!lm) {
    return (
      <Screen>
        <Header back title={pick(L.missing, lg)} />
      </Screen>
    );
  }
  const photo = night && lm.night ? lm.night : lm.day;
  const key = `${lm.id}-${night ? 'n' : 'd'}`;
  const source = LANDMARK_ASSETS[key] ?? { uri: photo.url, headers: uaHeaders() };
  const art = LANDMARK_DRAWINGS[lm.id], from = drawingSource(lm);
  const place = `${pick(lm.city, lg)}${lg === 'ar' ? '، ' : ', '}${pick(COUNTRIES[lm.country], lg)}`;

  return (
    <Screen>
      <Header back title={pick(lm.name, lg)} subtitle={place} />
      <GoldFrame ratio={4 / 3}>
        {failed !== key ? (
          <Image source={source} style={{ width: '100%', height: '100%' }} contentFit="cover" cachePolicy="disk" transition={250}
            onError={() => setFailed(key)} accessibilityLabel={pick(lm.name, lg)} />
        ) : art ? (
          <Image source={night || isDark() ? art.night : art.day} style={{ width: '100%', height: '100%' }} contentFit="contain" accessibilityLabel={pick(lm.name, lg)} />
        ) : (
          <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}><Icon name="camera" size={36} color={C.muted} /></View>
        )}
      </GoldFrame>
      {lm.night && (
        <Segmented<'d' | 'n'> value={night ? 'n' : 'd'} onChange={(v) => setPickNight(v === 'n')}
          options={[{ value: 'd', label: pick(L.day, lg) }, { value: 'n', label: pick(L.night, lg) }]} />
      )}

      <Text style={[T.body, { fontSize: fs(16), lineHeight: fs(25) }]}>{pick(lm.story, lg)}</Text>

      <Card>
        {lm.built && <Fact label={pick(L.built, lg)} value={lm.built} />}
        {lm.by && <Fact label={pick(L.by, lg)} value={pick(lm.by, lg)} />}
        <Fact label={pick(L.away, lg)} value={distance(away, lg)} />
      </Card>

      <Btn title={pick(L.route, lg)} icon="nav"
        onPress={() => goTo({ ...(lm.start ?? { lat: lm.lat, lng: lm.lng }), name: pick(lm.name, lg), local: lm.name.ar }, loc)} />

      <Card>
        <Text style={T.section}>{pick(L.photo, lg)}</Text>
        <Text style={T.muted}>{creditText(photo, lg)}</Text>
        {!!photo.licenseUrl && <LinkRow label={pick(L.license, lg)} url={photo.licenseUrl} />}
        <LinkRow label={pick(L.commons, lg)} url={commonsPage(photo.file)} />
        {art && from !== lm.day && <Text style={[T.muted, { marginTop: 4 }]}>{drawingLine(lm, lg)}</Text>}
        {from && from !== lm.day && (
          <>
            <LinkRow label={pick(L.license, lg)} url={from.licenseUrl} />
            <LinkRow label={pick(L.drawnFrom, lg)} url={sourcePage(from)} />
          </>
        )}
        <Text style={[T.small, { marginTop: 4 }]}>{pick(L.facts, lg)}</Text>
      </Card>

      <ListRow title={pick(L.all, lg)} subtitle={pick(L.allSub, lg)} onPress={() => router.push('/yapilar')}
        left={<Icon name="globe" color={C.accent} />} right={<Icon name="chevron" size={16} color={C.muted} />} />
    </Screen>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <View style={{ flexDirection: 'row', gap: 12, alignItems: 'flex-start' }}>
      <Text style={[T.muted, { minWidth: 76 }]}>{label}</Text>
      <Text style={[T.body, { flex: 1, fontWeight: '600' }]}>{value}</Text>
    </View>
  );
}

function LinkRow({ label, url }: { label: string; url: string }) {
  return (
    <Pressable onPress={() => Linking.openURL(url)} accessibilityRole="link" hitSlop={4}
      style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 44, opacity: pressed ? 0.7 : 1 })}>
      <Icon name="external" size={16} color={C.accent} />
      <Text style={{ ...hs(14), color: C.accent }}>{label}</Text>
    </Pressable>
  );
}
