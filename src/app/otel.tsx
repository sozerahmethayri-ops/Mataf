// Otelime dön: oteli bir kez kaydet, tek dokunuşla yürüyüş tarifi; uzaksa taksi ve şoföre gösterilecek Arapça kart.
import { useEffect, useMemo, useState } from 'react';
import { Linking, Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { DriverCard } from '@/components/DriverCard';
import { Icon } from '@/components/Icon';
import { NeedLocation } from '@/components/NeedLocation';
import { OnlineMap } from '@/components/OnlineMap';
import { Btn, Card, Header, SearchBox, SectionTitle, Segmented, T, inputFs, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { ANCHORS, type City } from '@/data/sites';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { distance, duration } from '@/i18n/format';
import { useApp } from '@/services/AppContext';
import { getJson } from '@/services/cache';
import { confirm } from '@/services/dialog';
import { goToPrivate } from '@/services/directions';
import { useHotel, type Hotel } from '@/services/hotel';
import { kmTo, useLocation } from '@/services/location';
import { callPhone } from '@/services/phone';
import { shareText } from '@/services/share';
import { mapLink, meters, photonPlaces, photonReverseUrl, photonUrl, uberUrl, type Place } from '@/services/transport';
import { useWalkRoute } from '@/services/useWalkRoute';

const L = {
  title: { tr: 'Otelime dön', en: 'Back to my hotel', ar: 'العودة إلى فندقي' },
  setup: { tr: 'Otelinizi kaydedin', en: 'Save your hotel', ar: 'احفظ فندقك' },
  setupText: { tr: 'Bir kez kaydedin; kalabalıkta tek dokunuşla dönüş yolunu görürsünüz. Bilgiler yalnız bu telefonda saklanır.', en: 'Save it once and get the way back with one tap, even in the crowds. It is stored only on this phone.', ar: 'احفظه مرة واحدة لترى طريق العودة بلمسة واحدة في الزحام. تُحفظ البيانات على هاتفك فقط.' },
  hereNow: { tr: 'Şu an otelimdeyim', en: 'I’m at my hotel now', ar: 'أنا في فندقي الآن' },
  why: { tr: 'İzin verirseniz oteldeyken tek dokunuşla kaydedebilirsiniz.', en: 'Allow it to save the hotel with one tap while you are there.', ar: 'اسمح به لتحفظ الفندق بلمسة واحدة وأنت فيه.' },
  whyRoute: { tr: 'Dönüş yolunu gösterebilmek için gerekir.', en: 'It is needed to show the way back.', ar: 'يلزم لعرض طريق العودة.' },
  search: { tr: 'Otel adıyla arayın', en: 'Search by hotel name', ar: 'ابحث باسم الفندق' },
  orMap: { tr: 'Ya da haritada otelinizin üstüne uzun basın.', en: 'Or long-press your hotel on the map.', ar: 'أو اضغط مطولًا على فندقك في الخريطة.' },
  walk: { tr: 'yürüyerek', en: 'on foot', ar: 'مشيًا' },
  approx: { tr: 'Yaklaşık uzaklık: rota sunucusuna ulaşılamadı.', en: 'Approximate distance: the route server could not be reached.', ar: 'المسافة تقريبية: تعذّر الوصول إلى خادم المسارات.' },
  far: { tr: 'Oteliniz uzakta. Taksi daha rahat olabilir; şoföre kartı gösterin.', en: 'Your hotel is far. A taxi may be easier; show the driver the card.', ar: 'فندقك بعيد. قد تكون سيارة الأجرة أسهل؛ اعرض البطاقة على السائق.' },
  go: { tr: 'Yol tarifini başlat', en: 'Start directions', ar: 'ابدأ الاتجاهات' },
  drive: { tr: 'Araçla yol tarifi', en: 'Driving directions', ar: 'اتجاهات القيادة' },
  driver: { tr: 'Şoföre göster', en: 'Show the driver', ar: 'اعرضه على السائق' },
  call: { tr: 'Oteli ara', en: 'Call the hotel', ar: 'اتصل بالفندق' },
  share: { tr: 'Otel konumunu paylaş', en: 'Share hotel location', ar: 'شارك موقع الفندق' },
  taxi: { tr: 'Uber çağır', en: 'Request Uber', ar: 'اطلب أوبر' },
  details: { tr: 'Otel bilgileri', en: 'Hotel details', ar: 'بيانات الفندق' },
  name: { tr: 'Otel adı', en: 'Hotel name', ar: 'اسم الفندق' },
  nameAr: { tr: 'Arapça adı (resepsiyondan isteyin)', en: 'Arabic name (ask reception)', ar: 'الاسم بالعربية' },
  address: { tr: 'Adres ya da yakın nokta', en: 'Address or landmark', ar: 'العنوان أو معلم قريب' },
  room: { tr: 'Oda numarası', en: 'Room number', ar: 'رقم الغرفة' },
  phone: { tr: 'Otel telefonu', en: 'Hotel phone', ar: 'هاتف الفندق' },
  remove: { tr: 'Oteli sil', en: 'Delete hotel', ar: 'احذف الفندق' },
  removeQ: { tr: 'Otel kaydı silinsin mi?', en: 'Delete the saved hotel?', ar: 'هل تحذف الفندق المحفوظ؟' },
  removeText: { tr: 'Yeri, odası ve telefonu silinir. Sonra yeni otelinizi kaydedebilirsiniz.', en: 'Its place, room and phone are deleted. You can then save your new hotel.', ar: 'يُحذف موقعه ورقم الغرفة والهاتف، ثم يمكنك حفظ فندقك الجديد.' },
  move: { tr: 'Otelinizin yeri burası olarak değişsin mi?', en: 'Move your hotel to this place?', ar: 'هل تغيّر موقع فندقك إلى هنا؟' },
  keeps: { tr: 'Adı, oda numarası ve telefonu aynı kalır.', en: 'Its name, room number and phone stay the same.', ar: 'يبقى الاسم ورقم الغرفة والهاتف كما هي.' },
  save: { tr: 'Değiştir', en: 'Move', ar: 'غيّر' },
  myHotel: { tr: 'Otelim', en: 'My hotel', ar: 'فندقي' },
  atHotel: { tr: 'Oteldesiniz', en: 'You are at your hotel', ar: 'أنت في فندقك' },
  roomL: { tr: 'Oda', en: 'Room', ar: 'الغرفة' },
  noResults: { tr: 'Sonuç yok. Haritada otelinizin üstüne uzun basabilirsiniz.', en: 'No results. You can long-press your hotel on the map.', ar: 'لا نتائج. يمكنك الضغط مطولًا على فندقك في الخريطة.' },
  offline: { tr: 'Arama yapılamadı. İnternetinizi kontrol edin.', en: 'Search failed. Check your internet.', ar: 'تعذّر البحث. تحقّق من الإنترنت.' },
} satisfies Record<string, T3>;

export default function HotelScreen() {
  const { t, lang } = useI18n();
  const insets = useSafeAreaInsets();
  const app = useApp();
  const { fix, denied } = useLocation();
  const here = fix ? { lat: fix.lat, lng: fix.lng } : null;
  // Şehir: konum hangi şehre yakınsa o; yoksa uygulamada seçili şehir
  const [cityPick, setCityPick] = useState<City | null>(null);
  const autoCity: City = fix ? (kmTo('makkah', fix) < kmTo('madinah', fix) ? 'makkah' : 'madinah') : app.city;
  const city = cityPick ?? autoCity;
  const { hotel, loaded, save } = useHotel(city);
  const [driver, setDriver] = useState(false);

  // Otel arama (Photon, şehir merkezine yakın)
  const [q, setQ] = useState('');
  const [results, setResults] = useState<Place[] | 'error' | null>(null);
  const [searching, setSearching] = useState(false);
  useEffect(() => {
    const s = q.trim();
    if (s.length < 3) return;
    let alive = true;
    const timer = setTimeout(() => {
      setSearching(true);
      photonPlaces((lg) => photonUrl(s, ANCHORS[city], lg), lang, getJson)
        .then((found) => alive && setResults(found))
        .catch(() => alive && setResults('error'))
        .finally(() => alive && setSearching(false));
    }, 450);
    return () => { alive = false; clearTimeout(timer); };
  }, [q, city, lang]);
  const typing = (v: string) => { setQ(v); if (v.trim().length < 3) { setResults(null); setSearching(false); } };

  /** `nameAr`: arama sonucundaki Arapça ad; şoför kartında büyük yazılır */
  const setNew = (p: { lat: number; lng: number }, name?: string, address?: string, nameAr?: string) => {
    save({ lat: p.lat, lng: p.lng, name, address, nameAr });
    typing('');
    if (name) return;
    // Ad yoksa konumdan bul (Photon ters arama); o arada elle yazılan ad ve oda korunur
    photonPlaces((lg) => photonReverseUrl(p, lg), lang, getJson)
      .then(([r]) => {
        if (r) save((cur) => (cur && cur.lat === p.lat && cur.lng === p.lng ? { ...cur, name: cur.name || r.name, address: cur.address || r.sub, nameAr: cur.nameAr || r.local } : cur));
      })
      .catch(() => undefined);
  };
  const longPress = (p: { lat: number; lng: number }) => {
    if (!hotel) setNew(p);
    else confirm(t, pick(L.move, lang), { message: pick(L.keeps, lang), yes: pick(L.save, lang), onYes: () => save((cur) => (cur ? { ...cur, lat: p.lat, lng: p.lng } : cur)) });
  };
  const update = (patch: Partial<Hotel>) => save((cur) => (cur ? { ...cur, ...patch } : cur));

  const r = useWalkRoute(here, hotel);
  const toKey = hotel ? `${hotel.lat.toFixed(5)},${hotel.lng.toFixed(5)}` : '';
  const straight = here && hotel ? meters(here, hotel) : null;
  const at = straight != null && straight < 40;
  const far = (r?.meters ?? straight ?? 0) > 3000;
  const hotelName = hotel?.name || pick(L.myHotel, lang);
  const pins = useMemo(() => (hotel ? [{ id: 'hotel', lat: hotel.lat, lng: hotel.lng, color: C.accent, label: hotelName, big: true }] : []), [hotel, hotelName]);
  const lines = r && !far ? [{ coords: r.coords, color: C.route, width: 6, dashed: r.approximate }] : [];

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ paddingTop: insets.top, paddingHorizontal: 16, paddingBottom: 8 }}>
        <Header back title={pick(L.title, lang)} />
      </View>
      <ScrollView contentContainerStyle={{ paddingBottom: insets.bottom + 24, gap: 12 }} keyboardShouldPersistTaps="handled">
        <View style={{ paddingHorizontal: 16 }}>
          <Segmented value={city} onChange={(v) => setCityPick(v)} options={[{ value: 'makkah', label: t('city.makkah') }, { value: 'madinah', label: t('city.madinah') }]} />
        </View>

        <View style={{ height: 300, marginHorizontal: 16, borderRadius: 18, overflow: 'hidden', backgroundColor: C.mapGround }}>
          <OnlineMap pins={pins} lines={lines} user={here} center={hotel ?? ANCHORS[city]} fitUser={!far}
            fitKey={`${city}:${toKey}:${r ? 1 : 0}`} onLongPress={longPress} padding={{ top: 30, bottom: 30, left: 30, right: 60 }} />
        </View>

        {loaded && !hotel && (
          <View style={{ paddingHorizontal: 16, gap: 10 }}>
            <Text style={T.h2}>{pick(L.setup, lang)}</Text>
            <Text style={T.body}>{pick(L.setupText, lang)}</Text>
            {here ? <Btn title={pick(L.hereNow, lang)} icon="locate" onPress={() => setNew(here)} /> : <NeedLocation denied={denied} why={pick(L.why, lang)} />}
            <SearchBox value={q} onChange={typing} placeholder={pick(L.search, lang)} busy={searching} />
            {results && !searching && (results === 'error' || !results.length) && <Text style={T.muted}>{pick(results === 'error' ? L.offline : L.noResults, lang)}</Text>}
            {Array.isArray(results) && results.map((p) => (
              <Pressable key={p.id} onPress={() => setNew(p, p.name, p.sub, p.local)} accessibilityRole="button" style={({ pressed }) => ({ flexDirection: 'row', gap: 10, alignItems: 'center', minHeight: 48, paddingVertical: 8, opacity: pressed ? 0.7 : 1 })}>
                <Icon name="hotel" size={18} color={C.accent} />
                <View style={{ flex: 1 }}>
                  <Text style={[T.body, { fontWeight: '600' }]} numberOfLines={2}>{p.name}</Text>
                  {p.sub ? <Text style={T.small} numberOfLines={2}>{p.sub}</Text> : null}
                </View>
              </Pressable>
            ))}
            <Text style={T.muted}>{pick(L.orMap, lang)}</Text>
          </View>
        )}

        {hotel && (
          <View style={{ paddingHorizontal: 16, gap: 10 }}>
            <Card tint={C.accentSoft} style={{ gap: 6 }}>
              <Text style={{ fontSize: fs(18), fontWeight: '800', color: C.ink }}>{hotelName}</Text>
              {hotel.address ? <Text style={T.muted}>{hotel.address}</Text> : null}
              {here && (
                <Text style={{ fontSize: fs(16), fontWeight: '700', color: at ? C.open : C.accent }}>
                  {at ? pick(L.atHotel, lang) : r && !far ? `${distance(r.meters, lang)} · ${duration(Math.max(1, r.seconds / 60), lang)} ${pick(L.walk, lang)}` : distance(r?.meters ?? straight ?? 0, lang)}
                </Text>
              )}
              {r?.approximate && !at && <Text style={T.small}>{pick(L.approx, lang)}</Text>}
            </Card>
            {!here && <NeedLocation denied={denied} why={pick(L.whyRoute, lang)} />}
            {far && <Text style={T.body}>{pick(L.far, lang)}</Text>}
            {far
              ? <Btn title={pick(L.driver, lang)} icon="taxi" onPress={() => setDriver(true)} />
              : <Btn title={pick(L.go, lang)} icon="walk" onPress={() => goToPrivate({ lat: hotel.lat, lng: hotel.lng, name: hotelName })} />}
            <View style={{ flexDirection: 'row', gap: 10 }}>
              {far
                ? <Btn title={pick(L.drive, lang)} kind="secondary" icon="car" style={{ flex: 1 }} onPress={() => goToPrivate({ lat: hotel.lat, lng: hotel.lng, name: hotelName }, 'car')} />
                : <Btn title={pick(L.driver, lang)} kind="secondary" icon="taxi" style={{ flex: 1 }} onPress={() => setDriver(true)} />}
              {hotel.phone ? <Btn title={pick(L.call, lang)} kind="secondary" icon="phone" style={{ flex: 1 }} onPress={() => { void callPhone(hotel.phone!); }} /> : null}
            </View>
            {far && <Btn title={pick(L.taxi, lang)} kind="secondary" icon="external" onPress={() => Linking.openURL(uberUrl(hotel, hotelName)).catch(() => undefined)} />}
            <Btn title={pick(L.share, lang)} kind="secondary" icon="share" onPress={() => shareText(t, [hotelName, hotel.address, mapLink(hotel)].filter(Boolean).join('\n'))} />

            <SectionTitle>{pick(L.details, lang)}</SectionTitle>
            <Field label={pick(L.name, lang)} value={hotel.name} onSave={(v) => update({ name: v })} />
            <Field label={pick(L.nameAr, lang)} value={hotel.nameAr} onSave={(v) => update({ nameAr: v })} arabic />
            <Field label={pick(L.address, lang)} value={hotel.address} onSave={(v) => update({ address: v })} />
            <View style={{ flexDirection: 'row', gap: 10 }}>
              <View style={{ flex: 1 }}><Field label={pick(L.room, lang)} value={hotel.room} onSave={(v) => update({ room: v })} /></View>
              <View style={{ flex: 1.4 }}><Field label={pick(L.phone, lang)} value={hotel.phone} onSave={(v) => update({ phone: v })} phone /></View>
            </View>
            <Pressable onPress={() => confirm(t, pick(L.removeQ, lang), { message: pick(L.removeText, lang), yes: t('common.delete'), danger: true, onYes: () => save(null) })}
              accessibilityRole="button" style={{ alignSelf: 'flex-start', minHeight: 44, justifyContent: 'center' }}>
              <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.closed }}>{pick(L.remove, lang)}</Text>
            </Pressable>
          </View>
        )}
      </ScrollView>

      {hotel && (
        <DriverCard visible={driver} kind="hotel" name={hotelName} local={hotel.nameAr} phone={hotel.phone} at={hotel} onClose={() => setDriver(false)}
          lines={[hotel.address, city === 'makkah' ? 'مكة المكرمة · Makkah' : 'المدينة المنورة · Madinah',
            hotel.room ? `${lang === 'ar' ? '' : `${L.roomL.ar} · `}${pick(L.roomL, lang)}: ${hotel.room}` : undefined]} />
      )}
    </View>
  );
}

/** Düzenlenebilir alan: yazarken yerelde tutulur, klavye kapanınca kaydedilir. */
function Field({ label, value, onSave, arabic, phone }: { label: string; value?: string; onSave: (v: string) => void; arabic?: boolean; phone?: boolean }) {
  const { rtl } = useI18n();
  const [v, setV] = useState(value ?? '');
  const [prev, setPrev] = useState(value);
  if (value !== prev) { setPrev(value); setV(value ?? ''); }
  const done = () => { if (v.trim() !== (value ?? '')) onSave(v.trim()); };
  return (
    <View style={{ gap: 4 }}>
      <Text style={T.small}>{label}</Text>
      <TextInput value={v} onChangeText={setV} onEndEditing={done} onBlur={done} keyboardType={phone ? 'phone-pad' : 'default'} accessibilityLabel={label}
        style={[{ minHeight: 46, borderRadius: 12, borderWidth: 1, borderColor: C.borderStrong, backgroundColor: C.bg, paddingHorizontal: 12, paddingVertical: 8, fontSize: inputFs(), color: C.ink }, textDir(!!arabic || (rtl && !phone))]} />
    </View>
  );
}
