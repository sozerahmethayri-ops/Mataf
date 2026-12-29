// Vakit yeri: konum izni vermeyen ya da başka bir yerin vaktine bakmak isteyen, şehrini listeden ya da arayarak seçer
// (0.30.0). 81 il, ilçeler ve dünyanın büyük şehirleri telefonda durur (services/cities); listede olmayan yer Photon'da
// aranır. `?bildirim=1` (Ezan bildirimleri ekranından): ezan bildirimleri de bu şehre göre kurulur.
import { useLocalSearchParams } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { FlatList, Pressable, Text, View } from 'react-native';
import { SafeAreaView, useSafeAreaInsets } from 'react-native-safe-area-context';

import { Icon } from '@/components/Icon';
import { InkLine, Tick } from '@/components/ink';
import { Header, SearchBox, SectionTitle, T, a11y } from '@/components/ui';
import { C, fs, hs } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { NOTIF_KEY } from '@/services/adhanNotify';
import { DEFAULT_NOTIF, type NotifPrefs } from '@/services/adhanPlan';
import { getJson } from '@/services/cache';
import { bigCities, cityFromPlace, cityIndex, findCities, provinces, sameCity, type City } from '@/services/cities';
import { deviceZone } from '@/services/country';
import { goBack } from '@/services/goBack';
import { cityNear } from '@/services/location';
import { useSavedPlace } from '@/services/prayerPlace';
import { photonCityUrl, photonPlaces } from '@/services/transport';
import { patchPersisted } from '@/services/usePersisted';

const L = {
  title: { tr: 'Şehir seç', en: 'Choose a city', ar: 'اختر المدينة' },
  sub: { tr: 'Namaz vakitleri seçtiğiniz yere göre gösterilir.', en: 'Prayer times are shown for the place you choose.', ar: 'تُعرض مواقيت الصلاة حسب المكان الذي تختاره.' },
  search: { tr: 'İl, ilçe ya da şehir', en: 'City or town', ar: 'مدينة أو بلدة' },
  near: { tr: 'Büyük şehirler', en: 'Large cities', ar: 'المدن الكبرى' },
  provinces: { tr: 'Türkiye’nin illeri', en: 'Provinces of Türkiye', ar: 'محافظات تركيا' },
  centre: { tr: 'İl merkezi', en: 'City centre', ar: 'مركز المحافظة' },
  none: { tr: '“{q}” bulunamadı. Yazımına bakın ya da bağlı olduğu ilin adını yazın.', en: 'No match for “{q}”. Check the spelling or type the nearest large city.', ar: 'لم يُعثر على «{q}». تحقّق من الكتابة أو اكتب أقرب مدينة كبيرة.' },
  offline: { tr: '“{q}” telefondaki listede yok, internetten de aranamadı. Yazımına bakın ya da bağlı olduğu ilin adını yazın.', en: '“{q}” is not in the list on this phone and could not be searched online. Check the spelling or type the nearest large city.', ar: '«{q}» ليس في القائمة المحفوظة على الهاتف، وتعذّر البحث عنه عبر الإنترنت. تحقّق من الكتابة أو اكتب أقرب مدينة كبيرة.' },
  osm: { tr: 'Yer adları © OpenStreetMap katkıcıları', en: 'Place names © OpenStreetMap contributors', ar: 'أسماء الأماكن © مساهمو OpenStreetMap' },
};

type Row = { key: string; title: string; sub?: string; city?: City; open?: boolean; inner?: boolean; head?: boolean };

/** Listede üçten az sonuç varsa internette de aranır */
const ENOUGH = 3;

export default function ChooseCity() {
  const { lang } = useI18n();
  const { bottom } = useSafeAreaInsets();
  const { bildirim } = useLocalSearchParams<{ bildirim?: string }>();
  const { place, city, setPlace, setCity } = useSavedPlace();
  const [q, setQ] = useState('');
  const [open, setOpen] = useState('');
  const [online, setOnline] = useState<{ q: string; list: City[]; failed?: boolean }>({ q: '', list: [] });
  const query = q.trim();
  const found = useMemo(() => findCities(query, lang), [query, lang]);
  const ask = query.length >= 3 && found.length < ENOUGH;
  const waiting = ask && online.q !== query;

  useEffect(() => {
    const id = setTimeout(cityIndex, 300);
    return () => clearTimeout(id);
  }, []);

  useEffect(() => {
    if (!waiting) return;
    let alive = true;
    const id = setTimeout(() => {
      photonPlaces((x) => photonCityUrl(query, x), lang, getJson)
        .then((r) => ({ list: r.map((p) => cityFromPlace(p, lang)) }))
        .catch(() => ({ list: [], failed: true })) // çevrimdışı: yalnız telefondaki liste
        .then((r) => { if (alive) setOnline({ q: query, ...r }); });
    }, 600);
    return () => { alive = false; clearTimeout(id); };
  }, [waiting, query, lang]);

  // Sıralama yalnız dil değişince: Android'de her karşılaştırma Java'ya gider
  const byName = useMemo(() => { const { compare } = new Intl.Collator(lang); return (a: City, b: City) => compare(a.name[lang], b.name[lang]); }, [lang]);
  const il = useMemo(() => [...provinces()].sort((a, b) => byName(a.city, b.city)), [byName]);

  const rows = useMemo((): Row[] => {
    const row = (c: City, i: number): Row => ({ key: `${i}:${c.lat},${c.lng}`, title: c.name[lang], sub: c.region?.[lang], city: c });
    if (query) {
      const more = ask && online.q === query ? online.list.filter((o) => !found.some((c) => Math.abs(c.lat - o.lat) + Math.abs(c.lng - o.lng) < 0.1)) : [];
      return [...found, ...more].map(row);
    }
    const zone = deviceZone();
    const big = bigCities(zone);
    const turkish = zone === 'Europe/Istanbul' || lang === 'tr' ? il : [];
    return [
      ...(big.length ? [{ key: 'near', title: pick(L.near, lang), head: true }, ...big.map(row)] : []),
      ...(turkish.length ? [{ key: 'il', title: pick(L.provinces, lang), head: true }] : []),
      ...turkish.flatMap((p) => {
        const key = p.city.name.tr;
        const on = key === open;
        return [
          { key, title: p.city.name[lang], open: on },
          ...(on ? [{ key: `${key}:0`, title: `${p.city.name[lang]} · ${pick(L.centre, lang)}`, city: p.city, inner: true }] : []),
          ...(on ? [...p.towns].sort(byName).map((c) => ({ key: `${key}:${c.name.tr}`, title: c.name[lang], city: c, inner: true })) : []),
        ];
      }),
    ];
  }, [query, found, ask, online, lang, open, il, byName]);

  const choose = (c: City) => {
    const holy = cityNear(c); // Mekke ve Medine'nin kendi seçeneği var
    if (holy) setPlace(holy); else setCity(c);
    if (bildirim === '1') patchPersisted<NotifPrefs>(NOTIF_KEY, DEFAULT_NOTIF, { place: holy ?? 'city', zone: deviceZone() }).catch(() => undefined);
    goBack();
  };

  return (
    <SafeAreaView style={{ flex: 1 }} edges={['top', 'left', 'right']}>
      <View style={{ paddingHorizontal: 16, gap: 12, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
        <SearchBox value={q} onChange={setQ} placeholder={pick(L.search, lang)} busy={waiting} />
      </View>
      <FlatList data={rows} keyExtractor={(r) => r.key} keyboardShouldPersistTaps="handled" initialNumToRender={14}
        contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24 + bottom }}
        ListEmptyComponent={query && !waiting ? <Text style={[T.body, { paddingVertical: 12 }]}>{pick(ask && online.failed ? L.offline : L.none, lang).replace('{q}', query)}</Text> : undefined}
        ListFooterComponent={rows.length ? <Text style={[T.small, { paddingTop: 16 }]}>{pick(L.osm, lang)}</Text> : undefined}
        renderItem={({ item: r }) => {
          if (r.head) return <View style={{ paddingBottom: 2 }}><SectionTitle>{r.title}</SectionTitle></View>;
          const on = place === 'city' && sameCity(r.city, city);
          return (
            <Pressable onPress={() => (r.city ? choose(r.city) : setOpen(r.open ? '' : r.key))}
              {...(r.city ? a11y('button', { selected: on }) : a11y('button', { expanded: !!r.open }))}
              style={({ pressed }) => ({ minHeight: 52, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 8, paddingStart: r.inner ? 18 : 0, opacity: pressed ? 0.7 : 1 })}>
              <View style={{ flex: 1, gap: 1 }}>
                <Text style={{ ...hs(r.inner ? 15 : 16), color: r.open ? C.accent : C.ink }}>{r.title}</Text>
                {!!r.sub && <Text style={{ fontSize: fs(13), color: C.muted }}>{r.sub}</Text>}
              </View>
              {on ? <Tick size={20} /> : r.city ? null : <Icon name={r.open ? 'chevUp' : 'chevDown'} size={18} color={C.muted} />}
              <InkLine at="bottom" />
            </Pressable>
          );
        }} />
    </SafeAreaView>
  );
}
