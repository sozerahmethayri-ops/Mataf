// Yerlerim: bulunduğunuz yeri tek dokunuşla kaydedin (Mina'daki çadır, buluşma noktası, otopark…), sonra haritada
// görün, yürüyüş rotasıyla dönün ya da konumu WhatsApp'la paylaşın. Kayıtlar yalnız bu telefonda.
import { router, useLocalSearchParams } from 'expo-router';
import { useMemo, useState } from 'react';
import { Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Icon, type IconName } from '@/components/Icon';
import { NeedLocation } from '@/components/NeedLocation';
import { OnlineMap } from '@/components/OnlineMap';
import type { PlainPin } from '@/components/PlainMap';
import { Btn, Card, Chip, Header, IconBtn, SectionTitle, T, inputFs, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { dateText, distance, duration } from '@/i18n/format';
import { confirm } from '@/services/dialog';
import { goToPrivate } from '@/services/directions';
import { useLocation } from '@/services/location';
import { useMyPlaces, type MyPlace, type PlaceKind } from '@/services/myPlaces';
import { shareText } from '@/services/share';
import { mapLink, meters } from '@/services/transport';
import { useWalkRoute } from '@/services/useWalkRoute';

const L = {
  title: { tr: 'Yerlerim', en: 'My places', ar: 'أماكني' },
  sub: { tr: 'Çadırınız, buluşma noktanız, otoparkınız', en: 'Your tent, meeting point, parking', ar: 'خيمتك ونقطة اللقاء والموقف' },
  save: { tr: 'Bulunduğum yeri kaydet', en: 'Save where I am', ar: 'احفظ مكاني الحالي' },
  name: { tr: 'Ad (ör. Mina çadırı)', en: 'Name (e.g. Mina tent)', ar: 'الاسم (مثل: خيمة منى)' },
  note: { tr: 'Not (isteğe bağlı): çadır 34/B, kapı 12…', en: 'Note (optional): tent 34/B, gate 12…', ar: 'ملاحظة (اختياري): خيمة 34/B، باب 12…' },
  ok: { tr: 'Kaydet', en: 'Save', ar: 'حفظ' },
  why: { tr: 'Bulunduğunuz yeri kaydetmek için gerekir.', en: 'It is needed to save where you are.', ar: 'يلزم لحفظ مكانك الحالي.' },
  weak: { tr: 'Konum zayıf (±{m}). Açık alanda biraz bekleyip kaydedin.', en: 'Weak location (±{m}). Wait a moment in the open, then save.', ar: 'الموقع ضعيف (±{m}). انتظر قليلًا في مكان مفتوح ثم احفظ.' },
  empty: { tr: 'Henüz kayıtlı yer yok. Çadırınızda, buluşma noktanızda ya da aracınızın yanındayken “Bulunduğum yeri kaydet”e dokunun.', en: 'No places yet. At your tent, meeting point or car, tap “Save where I am”.', ar: 'لا أماكن بعد. اضغط «احفظ مكاني الحالي» عند خيمتك أو نقطة اللقاء أو سيارتك.' },
  walk: { tr: 'yürüyerek', en: 'on foot', ar: 'مشيًا' },
  approx: { tr: 'yaklaşık', en: 'approximate', ar: 'تقريبي' },
  open: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  share: { tr: 'Konumu paylaş', en: 'Share location', ar: 'شارك الموقع' },
  delQ: { tr: '“{n}” silinsin mi?', en: 'Delete “{n}”?', ar: 'حذف «{n}»؟' },
  hotel: { tr: 'Otelim', en: 'My hotel', ar: 'فندقي' },
  hotelSub: { tr: 'Otel, oda ve şoför kartı ayrı ekranda', en: 'Hotel, room and driver card on their own screen', ar: 'الفندق والغرفة وبطاقة السائق في شاشة منفصلة' },
} satisfies Record<string, T3>;

const QUICK: { tr: string; en: string; ar: string }[] = [
  { tr: 'Çadırım', en: 'My tent', ar: 'خيمتي' },
  { tr: 'Buluşma noktası', en: 'Meeting point', ar: 'نقطة اللقاء' },
  { tr: 'Kafile otobüsü', en: 'Group bus', ar: 'حافلة المجموعة' },
  { tr: 'Otopark', en: 'Parking', ar: 'الموقف' },
];
const KIND: Record<PlaceKind, { icon: IconName; color: string }> = {
  tent: { icon: 'home', color: '#C2410C' },
  meet: { icon: 'users', color: '#16A34A' },
  car: { icon: 'bus', color: '#9333EA' },
  pin: { icon: 'pin', color: '#0E7490' },
};

export default function MyPlacesScreen() {
  const { t, lang: lg, rtl } = useI18n();
  const insets = useSafeAreaInsets();
  const { id: focusId } = useLocalSearchParams<{ id?: string }>();
  const { places, add, remove } = useMyPlaces();
  const { fix, denied } = useLocation();
  const here = useMemo(() => (fix ? { lat: fix.lat, lng: fix.lng } : null), [fix]);
  const [sel, setSel] = useState<string | null>(focusId ?? null);
  const [form, setForm] = useState(false);
  const [name, setName] = useState('');
  const [note, setNote] = useState('');

  const selP = places.find((p) => p.id === sel) ?? null;
  const pins: PlainPin[] = places.map((p) => ({ id: p.id, lat: p.lat, lng: p.lng, color: KIND[p.kind].color, label: p.name, big: p.id === sel }));

  // Seçilen yere yürüyüş rotası (sunucuya ulaşılamazsa düz çizgi); çok uzaktaysa yürüme rotası istenmez
  const r = useWalkRoute(here && selP && meters(here, selP) < 50000 ? here : null, selP);

  const doSave = () => {
    if (!fix) return;
    const n = name.trim() || pick(QUICK[0], lg);
    const p = add({ name: n, note, lat: fix.lat, lng: fix.lng });
    setForm(false); setName(''); setNote(''); setSel(p.id);
  };
  const share = (p: MyPlace) => shareText(t, `${p.name}${p.note ? ` (${p.note})` : ''}\n${mapLink(p)}`);
  const del = (p: MyPlace) => confirm(t, pick(L.delQ, lg).replace('{n}', p.name), { yes: t('common.delete'), danger: true, onYes: () => { remove(p.id); if (sel === p.id) setSel(null); } });
  const input = [{ minHeight: 48, borderRadius: 14, borderWidth: 1, borderColor: C.borderStrong, paddingHorizontal: 14, paddingVertical: 8, fontSize: inputFs(), color: C.ink }, textDir(rtl)];

  const weak = fix && (fix.accuracy ?? 0) > 35;
  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ paddingTop: insets.top, paddingHorizontal: 16, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lg)} subtitle={pick(L.sub, lg)} />
      </View>
      <View style={{ height: 260 }}>
        <OnlineMap pins={pins} user={here} selectedId={sel ?? undefined} onPin={(id) => setSel(id === sel ? null : id)} fitUser
          lines={r ? [{ coords: r.coords, color: C.route, width: 6, dashed: r.approximate }] : []}
          fitKey={`${places.length}:${sel ?? ''}`} fitTo={selP && here ? [here, { lat: selP.lat, lng: selP.lng }] : places.length ? places.map((p) => ({ lat: p.lat, lng: p.lng })) : undefined}
          center={here ?? { lat: 21.4225, lng: 39.8262 }} padding={{ top: 30, bottom: 30, left: 30, right: 30 }} />
      </View>
      <ScrollView contentContainerStyle={{ padding: 16, gap: 12, paddingBottom: insets.bottom + 24 }} keyboardShouldPersistTaps="handled">
        {!fix ? <NeedLocation denied={denied} why={pick(L.why, lg)} /> : !form ? (
          <Btn title={pick(L.save, lg)} icon="pin" onPress={() => setForm(true)} />
        ) : (
          <Card style={{ gap: 10 }}>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              {QUICK.map((q) => <Chip key={q.tr} label={pick(q, lg)} active={name === pick(q, lg)} onPress={() => setName(pick(q, lg))} />)}
            </View>
            <TextInput value={name} onChangeText={setName} placeholder={pick(L.name, lg)} accessibilityLabel={pick(L.name, lg)} placeholderTextColor={C.muted} maxLength={60} style={input} />
            <TextInput value={note} onChangeText={setNote} placeholder={pick(L.note, lg)} accessibilityLabel={pick(L.note, lg)} placeholderTextColor={C.muted} maxLength={120} style={input} />
            {weak && <Text style={[T.muted, { color: C.limited }]}>{pick(L.weak, lg).replace('{m}', distance(fix.accuracy ?? 0, lg))}</Text>}
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Btn title={t('common.cancel')} kind="secondary" style={{ flex: 1 }} onPress={() => setForm(false)} />
              <Btn title={pick(L.ok, lg)} icon="check" style={{ flex: 1 }} onPress={doSave} />
            </View>
          </Card>
        )}

        {selP && (
          <Card style={{ gap: 10, borderWidth: 1, borderColor: C.accent }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
              <Icon name={KIND[selP.kind].icon} size={22} color={KIND[selP.kind].color} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: fs(17), fontWeight: '700', color: C.ink }}>{selP.name}</Text>
                {!!selP.note && <Text style={T.small}>{selP.note}</Text>}
              </View>
              <IconBtn name="close" label={t('common.close')} onPress={() => setSel(null)} />
            </View>
            {here && (
              <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.accent }}>
                {r ? `${distance(r.meters, lg)} · ${duration(Math.max(1, r.seconds / 60), lg)} ${pick(L.walk, lg)}${r.approximate ? ` (${pick(L.approx, lg)})` : ''}` : distance(meters(here, selP), lg)}
              </Text>
            )}
            <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
              <Btn title={pick(L.open, lg)} icon="nav" onPress={() => goToPrivate({ lat: selP.lat, lng: selP.lng, name: selP.name })} />
              <Btn title={pick(L.share, lg)} icon="share" kind="secondary" onPress={() => share(selP)} />
              <Btn title={t('common.delete')} icon="trash" kind="secondary" onPress={() => del(selP)} />
            </View>
          </Card>
        )}

        <SectionTitle>{pick(L.title, lg)}</SectionTitle>
        <Pressable onPress={() => router.push('/otel')} accessibilityRole="button"
          style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.border, opacity: pressed ? 0.7 : 1 })}>
          <Icon name="hotel" size={20} color={C.accent} />
          <View style={{ flex: 1 }}>
            <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{pick(L.hotel, lg)}</Text>
            <Text style={T.small}>{pick(L.hotelSub, lg)}</Text>
          </View>
          <Icon name="chevron" size={16} color={C.muted} />
        </Pressable>
        {places.length === 0 && <Text style={[T.body, { paddingVertical: 6 }]}>{pick(L.empty, lg)}</Text>}
        {places.map((p) => (
          <Pressable key={p.id} onPress={() => setSel(p.id)} onLongPress={() => del(p)} accessibilityRole="button"
            style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.border, opacity: pressed ? 0.7 : 1 })}>
            <View style={{ width: 34, height: 34, borderRadius: 17, backgroundColor: C.surface, alignItems: 'center', justifyContent: 'center' }}>
              <Icon name={KIND[p.kind].icon} size={18} color={KIND[p.kind].color} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }} numberOfLines={1}>{p.name}</Text>
              <Text style={T.small} numberOfLines={1}>{[p.note, dateText(p.at, lg, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })].filter(Boolean).join(' · ')}</Text>
            </View>
            {here && <Text style={{ fontSize: fs(13), fontWeight: '700', color: C.ink2 }}>{distance(meters(here, p), lg)}</Text>}
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}
