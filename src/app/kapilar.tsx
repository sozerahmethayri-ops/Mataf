import { router } from 'expo-router';
import { useState } from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';

import { Btn, Chip, Header, IconBtn, Screen, STATUS_TONE, SearchBox, Segmented, StatusPill, T, ago } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { GATES, sideIndex, sideName, type Gate, type ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { count } from '@/i18n/format';
import type { Key } from '@/i18n/strings';
import { useApp } from '@/services/AppContext';
import { fold } from '@/services/quranNav';
import { shownStatus, type GateSummary } from '@/services/reports';
import { useReports } from '@/services/ReportsContext';

type Filter = 'closed' | 'limited' | 'open';
const FILTERS: { id: Filter; key: Key }[] = [{ id: 'closed', key: 'gates.closed' }, { id: 'limited', key: 'gates.limited' }, { id: 'open', key: 'gates.open' }];

const L = {
  search: { tr: 'Kapı numarası ya da adı', en: 'Gate number or name', ar: 'رقم الباب أو اسمه' },
  others: { tr: 'Diğer kapılar', en: 'Other gates', ar: 'الأبواب الأخرى' },
  women: { tr: 'kadın', en: 'women', ar: 'نساء' },
  quiet: { tr: 'Şu an bildirilmiş kapalı ya da kısıtlı kapı yok.', en: 'No closed or restricted gates reported right now.', ar: 'لا بلاغات الآن عن أبواب مغلقة أو مقيّدة.' },
  none: { tr: 'Bu aramaya uyan kapı yok', en: 'No gate matches this search', ar: 'لا باب يطابق هذا البحث' },
  note: {
    tr: 'Ana kapıların numaraları Genel Kurum’un duyurusundan, diğerleri OpenStreetMap’teki tabela kayıtlarından. Numara tabelayla uyuşmazsa tabelayı esas alın.',
    en: 'Main gate numbers follow the General Authority’s announcements; the others come from signage recorded on OpenStreetMap. If a number differs from the sign, follow the sign.',
    ar: 'أرقام الأبواب الرئيسية من إعلانات الهيئة العامة، والبقية من اللوحات المسجلة في خريطة الشارع المفتوحة. إذا اختلف الرقم عن اللوحة فاعتمد اللوحة.',
  },
} satisfies Record<string, ML>;

const groupOf = (s?: GateSummary): Filter | 'unknown' => {
  const st = shownStatus(s);
  return st === 'open' || st === 'closed' || st === 'unknown' ? st : 'limited';
};
const ORDER = { closed: 0, limited: 1, open: 2, unknown: 3 };
const openGate = (g: Gate) => router.push({ pathname: '/kapi/[id]', params: { id: g.id } });

export default function GatesScreen() {
  const { t, lang } = useI18n();
  const { city, setCity } = useApp();
  const { summaries, reports, backend } = useReports();
  const [filter, setFilter] = useState<Filter | null>(null);
  const [q, setQ] = useState('');

  const gates = GATES.filter((g) => g.city === city);
  const group = (g: Gate) => groupOf(summaries[g.id]);
  const total = (f: Filter) => gates.filter((g) => group(g) === f).length;
  // Süzgeç yalnız durumu bilinen kapı varken; seçili grup boşalırsa hepsi gösterilir
  const filters = FILTERS.filter((f) => total(f.id));
  const active = filters.some((f) => f.id === filter) ? filter : null;
  const needle = fold(q);
  const hit = (g: Gate) => !needle || g.no.split('–').some((n) => n.startsWith(needle)) || fold(pick(g.name, lang)).includes(needle);
  const list = gates.filter((g) => (!active || group(g) === active) && hit(g)).sort((a, b) => ORDER[group(a)] - ORDER[group(b)]);
  const mains = list.filter((g) => g.main);
  // Diğer kapılar yöne göre (kuzeyden saat yönünde) ve numara sırasıyla
  const bySide = Array.from({ length: 8 }, (_, i) => list.filter((g) => !g.main && sideIndex(g.city, g.pos) === i).sort((a, b) => parseInt(a.no, 10) - parseInt(b.no, 10)))
    .map((gs, i) => ({ i, gs })).filter((x) => x.gs.length);

  return (
    <Screen>
      <Header back title={t('tab.gates')} right={<IconBtn name="data" label={t('data.title')} color={C.muted} onPress={() => router.push('/veriler')} />} />
      {/* "Canlı" yalnız sunucu bağlıyken; yoksa bildirimler bu telefonda kalır */}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: backend === 'supabase' ? C.open : C.muted }} />
        <Text style={[T.muted, { flex: 1 }]}>{t(backend === 'supabase' ? 'gates.live' : 'gates.local')}</Text>
      </View>
      <Segmented value={city} onChange={setCity} options={[{ value: 'makkah', label: t('city.makkah') }, { value: 'madinah', label: t('city.madinah') }]} />
      {filters.length > 0 ? (
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
          <Chip label={`${t('gates.all')} ${gates.length}`} active={!active} onPress={() => setFilter(null)} />
          {filters.map((f) => <Chip key={f.id} label={`${t(f.key)} ${total(f.id)}`} active={active === f.id} onPress={() => setFilter(f.id)} />)}
        </ScrollView>
      ) : <Text style={T.body}>{pick(L.quiet, lang)}</Text>}
      <SearchBox value={q} onChange={setQ} placeholder={pick(L.search, lang)} />
      {list.length === 0 ? <Text style={T.body}>{pick(L.none, lang)}</Text> : null}
      {mains.map((g) => {
        const s = summaries[g.id];
        const st = shownStatus(s);
        const tone = STATUS_TONE[st];
        const last = reports.filter((r) => r.gateId === g.id && r.comment).sort((a, b) => b.createdAt - a.createdAt)[0];
        // Alt satır: kaynak, onay sayısı, son bildirim; durum bilinmiyorsa çizilmez
        const by = s?.source === 'official' ? t('detail.official') : backend === 'local' ? t('gates.mine') : count(s?.confirmations ?? 0, 'confirm', lang);
        const meta = st === 'unknown' ? '' : [by, ago(s?.lastAt, t, lang)].filter(Boolean).join(' · ');
        return (
          <Pressable key={g.id} onPress={() => openGate(g)} accessibilityRole="button"
            style={({ pressed }) => [{ borderWidth: 1, borderColor: C.border, borderRadius: 18, padding: 14, gap: 10, opacity: pressed ? 0.8 : 1 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
              <View style={{ minWidth: 48, minHeight: 48, paddingHorizontal: 6, borderRadius: 12, backgroundColor: tone.bg, alignItems: 'center', justifyContent: 'center' }}>
                <Text style={{ fontSize: fs(17), fontWeight: '700', color: tone.fg }}>{g.no}</Text>
              </View>
              <View style={{ flex: 1, gap: 2 }}>
                <Text style={{ fontSize: fs(16), fontWeight: '700', color: C.ink }}>{pick(g.name, lang)}</Text>
                <Text style={T.muted}>{pick(g.side, lang)}</Text>
              </View>
              {st !== 'unknown' && <StatusPill status={st} />}
            </View>
            {last?.comment ? <Text style={T.body} numberOfLines={2}>{last.comment}</Text> : null}
            {meta ? <Text style={T.small}>{meta}</Text> : null}
          </Pressable>
        );
      })}
      {bySide.length > 0 && <Text style={[T.section, { marginTop: 6 }]}>{pick(L.others, lang)}</Text>}
      {bySide.map(({ i, gs }) => (
        <View key={i} style={{ gap: 8 }}>
          <Text style={T.muted}>{pick(sideName(i), lang)} · {count(gs.length, 'gate', lang)}</Text>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            {gs.map((g) => {
              const st = shownStatus(summaries[g.id]);
              const tone = STATUS_TONE[st];
              return (
                <Pressable key={g.id} onPress={() => openGate(g)} accessibilityRole="button"
                  accessibilityLabel={`${pick(g.name, lang)}, ${pick(g.side, lang)}${st === 'unknown' ? '' : `, ${t(tone.key)}`}`}
                  style={({ pressed }) => ({ minWidth: 58, minHeight: 48, paddingHorizontal: 8, paddingVertical: 4, borderRadius: 12, backgroundColor: tone.bg, alignItems: 'center', justifyContent: 'center', opacity: pressed ? 0.8 : 1 })}>
                  <Text style={{ fontSize: fs(16), fontWeight: '700', color: tone.fg }}>{g.no}</Text>
                  {g.women ? <Text style={{ fontSize: fs(12), color: tone.fg }}>{pick(L.women, lang)}</Text> : null}
                </Pressable>
              );
            })}
          </View>
        </View>
      ))}
      <Text style={T.small}>{pick(L.note, lang)}</Text>
      <Btn title={t('map.report')} icon="plus" onPress={() => router.push('/bildir')} />
    </Screen>
  );
}
