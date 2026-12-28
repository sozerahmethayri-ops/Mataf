// Mescitte ara: mescit içi hedefler (Mataf, Safa, Ravza, Bakî), kapılar ve Harem çevresindeki tuvalet, abdest yeri,
// asansör, sağlık ve yardım noktaları (OpenStreetMap). Mescidin yakınındaysanız en yakından uzağa sıralanır; değilseniz
// uzaklık yazılmaz (0.28.0; önceden örnek noktalar ve örnek konuma göre uydurma uzaklıklar vardı). Otel ve adresler
// Ulaşım'ın aramasında aranır.
import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Icon, type IconName } from '@/components/Icon';
import { Btn, IconBtn, SearchBox, Segmented, StatusPill, T } from '@/components/ui';
import { C, fs, tone } from '@/constants/theme';
import { toLatLng, type ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import type { Key } from '@/i18n/strings';
import { useApp } from '@/services/AppContext';
import { goTo } from '@/services/directions';
import { goBack } from '@/services/goBack';
import { localPosition, useLocation } from '@/services/location';
import { setPendingSearch } from '@/services/navStore';
import { catsOf, findPlaces, type FindCat, type Found } from '@/services/placeSearch';
import { shownStatus } from '@/services/reports';
import { useReports } from '@/services/ReportsContext';

const L = {
  go: { tr: 'Gidilecek yerler', en: 'Destinations', ar: 'الوجهات' },
  online: { tr: '“{q}” için otel, adres ve başka yerlerde ara', en: 'Search hotels, addresses and other places for “{q}”', ar: 'ابحث عن «{q}» في الفنادق والعناوين والأماكن الأخرى' },
  allGates: { tr: 'Tüm kapılar', en: 'All gates', ar: 'كل الأبواب' },
  source: {
    tr: 'Hizmet noktalarının yerleri © OpenStreetMap katkıcıları. Tadilat ve yoğunlukta değişebilir; bulamazsanız bir görevliye sorun.',
    en: 'Service points © OpenStreetMap contributors. They can change during works and peak times; if you cannot find one, ask a member of staff.',
    ar: 'مواقع نقاط الخدمة © مساهمو OpenStreetMap. قد تتغير أثناء الأعمال والازدحام؛ وإن لم تجدها فاسأل أحد الموظفين.',
  },
} satisfies Record<string, ML>;

// Renkler çizim anında okunur (tema değişince güncel kalsın diye fonksiyon)
const looks = (): Record<Found['cat'], { key?: Key; icon: IconName; fg: string; bg: string }> => ({
  dest: { icon: 'flag', fg: C.accent, bg: C.accentTint },
  gate: { key: 'cat.gate', icon: 'gate', ...tone('#7C2D12', '#FBEADD') },
  wc: { key: 'cat.wc', icon: 'wc', ...tone('#334155', '#E9EEF4') },
  zamzam: { key: 'cat.zamzam', icon: 'water', ...tone('#0E7490', '#E0F2F7') },
  lift: { key: 'cat.lift', icon: 'lift', ...tone('#6D28D9', '#EFE9FD') },
  aid: { key: 'cat.aid', icon: 'aid', fg: C.closed, bg: C.closedTint },
  help: { key: 'cat.help', icon: 'lost', fg: C.limited, bg: C.limitedTint },
});
/** Listede en çok bu kadar satır çizilir (Mekke'de 143 kayıt var) */
const MAX = 40;
const NEAR = 15;

export default function Search() {
  const { t, lang } = useI18n();
  const { city, setCity, setDestId } = useApp();
  const { summaries } = useReports();
  const { fix } = useLocation();
  const { pos, demo } = localPosition(city, fix);
  const [q, setQ] = useState('');
  const [cat, setCat] = useState<FindCat | null>(null);
  const look = looks();
  const cats = catsOf(city);
  const active = cat && cats.includes(cat) ? cat : null;

  const all = findPlaces(city, lang, q, active, demo ? null : pos, (d) => {
    const [name, detail = ''] = t(d.label).split(' · ');
    return { name, detail };
  });
  const dests = all.filter((x) => x.dest);
  const rest = all.filter((x) => !x.dest);
  const idle = !q.trim() && !active;
  // Boş aramada: yakındaysanız çevrenizdekiler, uzaktaysanız ana kapılar
  const list = idle ? (demo ? rest.filter((x) => x.gate?.main) : rest.slice(0, NEAR)) : rest;
  const title = active ? t(look[active].key!) : q.trim() ? t('search.results') : demo ? t('cat.gate') : t('search.nearby');

  const open = (p: Found) => {
    if (p.gate) { router.push({ pathname: '/kapi/[id]', params: { id: p.gate.id } }); return; }
    if (p.dest && !demo) { setDestId(p.dest.id); router.push('/navigasyon'); return; }
    const ll = toLatLng(city, p.pos);
    goTo({ lat: ll.latitude, lng: ll.longitude, name: p.name, local: p.service?.name.ar }, demo ? null : fix);
  };
  const row = (p: Found) => {
    const c = look[p.cat];
    const st = p.gate ? shownStatus(summaries[p.gate.id]) : 'unknown';
    return (
      <Pressable key={p.id} onPress={() => open(p)} accessibilityRole="button"
        style={({ pressed }) => ({ minHeight: 60, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: C.border, opacity: pressed ? 0.7 : 1 })}>
        <View style={{ width: 40, height: 40, borderRadius: 12, backgroundColor: c.bg, alignItems: 'center', justifyContent: 'center' }}><Icon name={c.icon} color={c.fg} size={18} /></View>
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{p.name}</Text>
          {p.detail ? <Text style={T.small}>{p.detail}</Text> : null}
        </View>
        <View style={{ alignItems: 'flex-end', gap: 4 }}>
          {st !== 'unknown' && <StatusPill status={st} />}
          {!demo && <Text style={[T.small, { fontWeight: '700', color: C.ink2 }]}>{distance(p.m, lang)}</Text>}
        </View>
      </Pressable>
    );
  };

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right']}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 16, paddingTop: 8, paddingBottom: 10 }}>
        <IconBtn name="back" label={t('common.back')} onPress={goBack} />
        <SearchBox value={q} onChange={setQ} placeholder={t('search.placeholder')} label={t('map.search')} autoFocus style={{ flex: 1 }} />
      </View>
      <ScrollView contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 32, gap: 14 }} keyboardShouldPersistTaps="handled">
        <Segmented value={city} onChange={setCity} options={[{ value: 'makkah', label: t('city.makkah') }, { value: 'madinah', label: t('city.madinah') }]} />
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {cats.map((id) => {
            const c = look[id];
            const on = active === id;
            return (
              <Pressable key={id} onPress={() => setCat(on ? null : id)} accessibilityRole="button" accessibilityState={{ selected: on }}
                style={{ flexGrow: 1, flexBasis: '30%', minHeight: 76, borderRadius: 16, alignItems: 'center', justifyContent: 'center', gap: 6, padding: 6, borderWidth: on ? 2 : 1, borderColor: on ? c.fg : C.border, backgroundColor: on ? c.bg : C.bg }}>
                <View style={{ width: 36, height: 36, borderRadius: 12, backgroundColor: c.bg, alignItems: 'center', justifyContent: 'center' }}><Icon name={c.icon} color={c.fg} /></View>
                <Text style={{ fontSize: fs(12.5), fontWeight: '600', textAlign: 'center', color: C.ink }}>{t(c.key!)}</Text>
              </Pressable>
            );
          })}
        </View>
        {dests.length > 0 && (
          <View>
            <Text style={T.section}>{pick(L.go, lang)}</Text>
            {dests.map(row)}
          </View>
        )}
        {list.length > 0 && (
          <View>
            <Text style={T.section}>{title}</Text>
            {list.slice(0, MAX).map(row)}
          </View>
        )}
        {all.length === 0 && <Text style={T.body}>{t('search.empty')}</Text>}
        {((idle && demo) || list.length > MAX) && <Btn title={pick(L.allGates, lang)} icon="gate" kind="secondary" onPress={() => router.push('/kapilar')} />}
        {q.trim().length > 2 && (
          <Btn title={pick(L.online, lang).replace('{q}', q.trim())} icon="search" kind="secondary" onPress={() => { setPendingSearch(q.trim()); router.push('/ulasim'); }} />
        )}
        <Text style={T.small}>{pick(L.source, lang)}</Text>
      </ScrollView>
    </SafeAreaView>
  );
}
