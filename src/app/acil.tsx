// Acil durum: tek dokunuşla arama, konumu gönderme, en yakın hastaneler, Türkiye temsilcilikleri,
// sağlık kartı ve görevliye gösterilecek Arapça/İngilizce cümleler. Hastaneler: telefondaki kayıtlı liste internetsiz de
// görünür, internet varsa Photon'la birleşir (services/hospitals). Numaralar bulunulan ülkeye göre (services/country).
// Numaralar: Suudi Arabistan acil numaraları (911 birleşik hat Mekke, Medine, Riyad ve Doğu Bölgesi'nde) ve
// T.C. Cidde Başkonsolosluğu'nun sitesindeki iletişim bilgileri; Aralık 2026'da kontrol edildi (docs/VERI-KAYNAKLARI.md).
import { useEffect, useMemo, useState } from 'react';
import { ActivityIndicator, Linking, Modal, Platform, Pressable, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Icon, type IconName } from '@/components/Icon';
import { NeedLocation } from '@/components/NeedLocation';
import { OnlineMap } from '@/components/OnlineMap';
import { InkPressable, InkView, PaperView } from '@/components/ink';
import { Btn, Card, Header, IconBtn, InkInput, Screen, SectionTitle, T, a11y, inputFs, textDir } from '@/components/ui';
import { C, fs, hs } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { coords, distance, ltrText } from '@/i18n/format';
import { getJson } from '@/services/cache';
import { countryAt, deviceZone } from '@/services/country';
import { goTo } from '@/services/directions';
import { hajjSoon } from '@/services/hac';
import { mergeHospitals, savedHospitals } from '@/services/hospitals';
import { useLocation } from '@/services/location';
import { callPhone } from '@/services/phone';
import { shareText } from '@/services/share';
import { parsePhoton, type Place } from '@/services/transport';
import { usePersisted } from '@/services/usePersisted';

const L = {
  title: { tr: 'Acil durum', en: 'Emergency', ar: 'الطوارئ' },
  saudi: { tr: 'Suudi Arabistan acil numaraları', en: 'Saudi emergency numbers', ar: 'أرقام الطوارئ في السعودية' },
  turkiye: { tr: 'Türkiye', en: 'Türkiye', ar: 'تركيا' },
  elsewhere: { tr: 'Bulunduğunuz ülke', en: 'Where you are', ar: 'البلد الذي أنت فيه' },
  free: { tr: 'Aramalar ücretsizdir. Türkiye’deyseniz: 112.', en: 'Calls are free. In Türkiye: 112.', ar: 'المكالمات مجانية. في تركيا: 112.' },
  sendLoc: { tr: 'Konumumu gönder', en: 'Send my location', ar: 'أرسل موقعي' },
  whyLoc: { tr: 'Yerinizi göndermek ve en yakın hastaneleri görmek için gerekir.', en: 'It is needed to send your place and to see the nearest hospitals.', ar: 'نحتاجه لإرسال مكانك وعرض أقرب المستشفيات.' },
  whatsapp: { tr: 'WhatsApp ile', en: 'Via WhatsApp', ar: 'عبر واتساب' },
  other: { tr: 'Başka uygulama', en: 'Other app', ar: 'تطبيق آخر' },
  hospitals: { tr: 'En yakın hastaneler', en: 'Nearest hospitals', ar: 'أقرب المستشفيات' },
  noHosp: { tr: 'Yakında hastane bulunamadı ya da internet yok. 997’yi arayın.', en: 'No hospital found nearby or no internet. Call 997.', ar: 'لم يُعثر على مستشفى قريب أو لا يوجد إنترنت. اتصل بالرقم 997.' },
  noHosp112: { tr: 'Yakında hastane bulunamadı ya da internet yok. 112’yi arayın.', en: 'No hospital found nearby or no internet. Call 112.', ar: 'لم يُعثر على مستشفى قريب أو لا يوجد إنترنت. اتصل بالرقم 112.' },
  offline: { tr: 'İnternet yok: telefondaki kayıtlı liste.', en: 'No internet: the list saved on the phone.', ar: 'لا إنترنت: القائمة المحفوظة على الهاتف.' },
  route: { tr: 'Yol tarifi: {p}', en: 'Directions: {p}', ar: 'الاتجاهات: {p}' },
  driver: { tr: 'Şoföre göster: {p}', en: 'Show to the driver: {p}', ar: 'أرِ السائق: {p}' },
  turkey: { tr: 'Türkiye temsilcilikleri', en: 'Turkish missions', ar: 'البعثات التركية' },
  turkeyNote: { tr: 'Kaynak: T.C. Cidde Başkonsolosluğu sitesi (Aralık 2026). Başkonsolosluk Pazar–Perşembe çalışır.', en: 'Source: website of the Turkish Consulate General in Jeddah (December 2026). Open Sunday–Thursday.', ar: 'المصدر: موقع القنصلية التركية في جدة (ديسمبر 2026). تعمل القنصلية من الأحد إلى الخميس.' },
  health: { tr: 'Sağlık kartım', en: 'My medical card', ar: 'بطاقتي الصحية' },
  healthNote: { tr: 'Görevliye ya da sağlık ekibine gösterin. Yalnız bu telefonda saklanır.', en: 'Show it to staff or paramedics. Stored only on this phone.', ar: 'اعرضها على الموظفين أو المسعفين. محفوظة على هاتفك فقط.' },
  show: { tr: 'Tam ekran göster', en: 'Show full screen', ar: 'عرض بملء الشاشة' },
  phrases: { tr: 'Görevliye gösterin', en: 'Show to staff', ar: 'اعرضها على الموظف' },
  phrasesNote: { tr: 'Bir cümleye dokunun; Arapçası büyük yazıyla açılır.', en: 'Tap a phrase to show it large in Arabic.', ar: 'المس العبارة لعرضها بخط كبير.' },
} satisfies Record<string, ML>;

type Num = { n: string; icon: IconName; title: ML; sub: ML; main?: boolean };
const TR112: Num = { n: '112', icon: 'sos', main: true, title: { tr: 'Acil çağrı', en: 'Emergency call', ar: 'نداء الطوارئ' }, sub: { tr: 'Ambulans, polis, itfaiye, jandarma', en: 'Ambulance, police, fire, gendarmerie', ar: 'الإسعاف والشرطة والإطفاء والدرك' } };
/** Suudi Arabistan ve Türkiye dışında: AB'nin ortak numarası; GSM şebekelerinde de çoğunlukla yerel hatta bağlanır (Avrupa Komisyonu) */
const OTHER112: Num = {
  ...TR112,
  sub: {
    tr: 'Avrupa Birliği’nin ortak numarası; başka ülkelerde cep telefonu çoğunlukla yerel acil hatta bağlar',
    en: 'The common number in the European Union; elsewhere a mobile phone usually connects you to the local emergency line',
    ar: 'الرقم الموحد في الاتحاد الأوروبي؛ وفي البلدان الأخرى يوصلك الهاتف المحمول غالبًا بخط الطوارئ المحلي',
  },
};
const NUMBERS: Num[] = [
  { n: '911', icon: 'sos', main: true, title: { tr: 'Birleşik acil hat', en: 'Unified emergency', ar: 'الطوارئ الموحد' }, sub: { tr: 'Polis, ambulans, itfaiye · Mekke, Medine, Riyad', en: 'Police, ambulance, fire · Makkah, Madinah, Riyadh', ar: 'الشرطة والإسعاف والدفاع المدني · مكة والمدينة والرياض' } },
  { n: '997', icon: 'hospital', title: { tr: 'Ambulans (Kızılay)', en: 'Ambulance (Red Crescent)', ar: 'الإسعاف (الهلال الأحمر)' }, sub: { tr: 'Tıbbi acil durum', en: 'Medical emergency', ar: 'حالة طبية طارئة' } },
  { n: '999', icon: 'alert', title: { tr: 'Polis', en: 'Police', ar: 'الشرطة' }, sub: { tr: 'Hırsızlık, kayıp, güvenlik', en: 'Theft, missing person, security', ar: 'سرقة، مفقود، أمن' } },
  { n: '998', icon: 'alert', title: { tr: 'Sivil savunma', en: 'Civil defence', ar: 'الدفاع المدني' }, sub: { tr: 'Yangın, sel, kurtarma', en: 'Fire, flood, rescue', ar: 'حريق، سيول، إنقاذ' } },
  { n: '993', icon: 'car', title: { tr: 'Trafik kazası', en: 'Traffic accident', ar: 'حوادث المرور' }, sub: { tr: 'Trafik polisi', en: 'Traffic police', ar: 'شرطة المرور' } },
];

const MISSIONS: { title: ML; phone: string; show: string; sub: ML }[] = [
  { title: { tr: 'Cidde Başkonsolosluğu · acil hat', en: 'Consulate General Jeddah · emergency line', ar: 'القنصلية التركية في جدة · خط الطوارئ' }, phone: '+966532079651', show: '+966 53 207 96 51', sub: { tr: 'Mesai dışı ve tatillerde acil durumlar için', en: 'For emergencies outside working hours', ar: 'للحالات الطارئة خارج الدوام' } },
  { title: { tr: 'Cidde Başkonsolosluğu · santral', en: 'Consulate General Jeddah · switchboard', ar: 'القنصلية التركية في جدة · المقسم' }, phone: '+966126601607', show: '+966 12 660 16 07', sub: { tr: 'Pazar–Perşembe 09.00–17.00', en: 'Sunday–Thursday 09:00–17:00', ar: 'الأحد–الخميس 09:00–17:00' } },
  { title: { tr: 'Din Hizmetleri Ataşeliği (Mekke)', en: 'Religious Services Attaché (Makkah)', ar: 'ملحقية الشؤون الدينية (مكة)' }, phone: '+966125668273', show: '+966 12 566 82 73', sub: { tr: 'Diyanet İşleri Başkanlığı', en: 'Presidency of Religious Affairs (Diyanet)', ar: 'رئاسة الشؤون الدينية التركية' } },
  { title: { tr: 'Dışişleri Konsolosluk Çağrı Merkezi', en: 'Foreign Ministry consular call centre', ar: 'مركز الاتصال القنصلي لوزارة الخارجية' }, phone: '+903122922929', show: '+90 312 292 29 29', sub: { tr: '7/24, Ankara', en: '24/7, Ankara', ar: 'على مدار الساعة، أنقرة' } },
];

const PHRASES: ML[] = [
  { tr: 'Yardım edin!', en: 'Help me, please!', ar: 'ساعدوني من فضلكم!' },
  { tr: 'Kayboldum.', en: 'I am lost.', ar: 'لقد ضِعتُ.' },
  { tr: 'Grubumu kaybettim.', en: 'I have lost my group.', ar: 'فقدتُ مجموعتي.' },
  { tr: 'Yakınımı kaybettim.', en: 'I have lost a relative.', ar: 'فقدتُ أحد أقاربي.' },
  { tr: 'Lütfen ambulans çağırın.', en: 'Please call an ambulance.', ar: 'من فضلكم اتصلوا بالإسعاف.' },
  { tr: 'Hastaneye gitmem gerekiyor.', en: 'I need to go to the hospital.', ar: 'أحتاج إلى الذهاب إلى المستشفى.' },
  { tr: 'Lütfen polisi çağırın.', en: 'Please call the police.', ar: 'من فضلكم اتصلوا بالشرطة.' },
  { tr: 'Şeker hastasıyım.', en: 'I am diabetic.', ar: 'أنا مريض بالسكري.' },
  { tr: 'Kalp hastasıyım.', en: 'I have a heart condition.', ar: 'أنا مريض بالقلب.' },
  { tr: 'Bu ilaca alerjim var.', en: 'I am allergic to this medicine.', ar: 'عندي حساسية من هذا الدواء.' },
  { tr: 'Türk vatandaşıyım; lütfen Türk konsolosluğunu arayın.', en: 'I am a Turkish citizen; please call the Turkish consulate.', ar: 'أنا مواطن تركي، من فضلكم اتصلوا بالقنصلية التركية.' },
];

type Health = { blood: string; conditions: string; meds: string; allergies: string; contactName: string; contactPhone: string };
const HEALTH_FIELDS: { key: keyof Health; label: ML; phone?: boolean }[] = [
  { key: 'blood', label: { tr: 'Kan grubu', en: 'Blood type', ar: 'فصيلة الدم' } },
  { key: 'conditions', label: { tr: 'Kronik hastalıklar', en: 'Chronic conditions', ar: 'أمراض مزمنة' } },
  { key: 'meds', label: { tr: 'Kullandığım ilaçlar', en: 'Medications', ar: 'الأدوية' } },
  { key: 'allergies', label: { tr: 'Alerjiler', en: 'Allergies', ar: 'الحساسية' } },
  { key: 'contactName', label: { tr: 'Yakınımın adı', en: 'Emergency contact', ar: 'جهة اتصال للطوارئ' } },
  { key: 'contactPhone', label: { tr: 'Yakınımın telefonu', en: 'Contact phone', ar: 'هاتف جهة الاتصال' }, phone: true },
];

const PHOTON = 'https://photon.komoot.io/reverse?radius=6&limit=20&osm_tag=amenity:hospital&osm_tag=amenity:clinic';
const NEED_HOSPITAL = PHRASES[5];

export default function EmergencyScreen() {
  const { t, lang, rtl } = useI18n();
  const { fix, denied } = useLocation();
  const here = useMemo(() => (fix ? { lat: fix.lat, lng: fix.lng } : null), [fix]);
  const [health, setHealth] = usePersisted<Health>('health:card', { blood: '', conditions: '', meds: '', allergies: '', contactName: '', contactPhone: '' });
  const [big, setBig] = useState<ML | null>(null);
  const [cardOpen, setCardOpen] = useState(false);
  const [zone] = useState(deviceZone);
  const country = useMemo(() => countryAt(here, zone), [here, zone]);
  const [hajjDays] = useState(() => !!hajjSoon(new Date(), 3));

  // En yakın hastaneler (Photon, 6 km); konum ~1 km değişince yenilenir
  const areaKey = here ? `${here.lat.toFixed(2)},${here.lng.toFixed(2)}` : '';
  const [found, setFound] = useState<{ key: string; local: Place[]; en: Place[]; failed?: boolean } | null>(null);
  useEffect(() => {
    if (!here) return;
    let alive = true;
    const key = areaKey;
    const url = `${PHOTON}&lat=${here.lat.toFixed(5)}&lon=${here.lng.toFixed(5)}`;
    Promise.all([getJson<{ features?: [] }>(url), lang === 'ar' ? null : getJson<{ features?: [] }>(`${url}&lang=en`)])
      .then(([a, b]) => alive && setFound({ key, local: parsePhoton(a), en: b ? parsePhoton(b) : [] }))
      .catch(() => alive && setFound({ key, local: [], en: [], failed: true }));
    return () => { alive = false; };
  }, [areaKey, lang]); // eslint-disable-line react-hooks/exhaustive-deps
  const hospitals = useMemo(() => (here ? mergeHospitals(here, lang, found?.local ?? [], found?.en ?? [], savedHospitals(here, lang, hajjDays)) : []), [found, here, lang, hajjDays]);
  const [sel, setSel] = useState<string | undefined>(undefined);

  const locMsg = here
    ? `Acil yardıma ihtiyacım var! · أحتاج إلى مساعدة عاجلة · I need urgent help!\nhttps://www.google.com/maps/search/?api=1&query=${here.lat.toFixed(6)},${here.lng.toFixed(6)}${fix?.accuracy ? ` (±${Math.round(fix.accuracy)} m)` : ''}`
    : '';
  const sendWhatsApp = () => {
    const text = encodeURIComponent(locMsg);
    Linking.openURL(Platform.OS === 'web' ? `https://wa.me/?text=${text}` : `whatsapp://send?text=${text}`).catch(() => shareText(t, locMsg));
  };
  const hasHealth = Object.values(health).some((v) => v.trim());
  const numbers = country === 'sa' ? NUMBERS : [country === 'tr' ? TR112 : OTHER112];
  const numberRow = (x: Num) => (
    <InkPressable key={x.n} onPress={() => callPhone(x.n)} accessibilityRole="button" accessibilityLabel={`${pick(x.title, lang)} ${x.n}`}
      style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, padding: x.main ? 16 : 12, borderRadius: 18, backgroundColor: x.main ? C.closed : C.closedTint, opacity: pressed ? 0.85 : 1 })}>
      <Text style={{ fontSize: fs(x.main ? 34 : 26), fontWeight: '900', color: x.main ? C.onStatus : C.closed, minWidth: x.main ? 80 : 64 }}>{x.n}</Text>
      <View style={{ flex: 1 }}>
        <Text style={{ ...hs(16), color: x.main ? C.onStatus : C.ink }}>{pick(x.title, lang)}</Text>
        <Text style={{ fontSize: fs(12.5), color: x.main ? C.onStatus : C.ink2 }}>{pick(x.sub, lang)}</Text>
      </View>
      <Icon name="phone" size={22} color={x.main ? C.onStatus : C.closed} />
    </InkPressable>
  );

  return (
    <>
      <Screen>
        <Header back title={pick(L.title, lang)} />
        <SectionTitle>{pick(country === 'sa' ? L.saudi : country === 'tr' ? L.turkiye : L.elsewhere, lang)}</SectionTitle>
        {numbers.map(numberRow)}
        {country === 'sa' && <Text style={T.small}>{pick(L.free, lang)}</Text>}

        <SectionTitle>{pick(L.sendLoc, lang)}</SectionTitle>
        {here ? (
          <>
            <Text style={T.small}>{coords(here)}{fix?.accuracy ? ` · ±${distance(fix.accuracy, lang)}` : ''}</Text>
            <View style={{ flexDirection: 'row', gap: 10 }}>
              <Btn title={pick(L.whatsapp, lang)} kind="green" icon="send" style={{ flex: 1 }} onPress={sendWhatsApp} />
              <Btn title={pick(L.other, lang)} kind="secondary" icon="share" style={{ flex: 1 }} onPress={() => { shareText(t, locMsg); }} />
            </View>
          </>
        ) : <NeedLocation denied={denied} why={pick(L.whyLoc, lang)} />}

        {here && (
          <>
            <SectionTitle>{pick(L.hospitals, lang)}</SectionTitle>
            <InkView style={{ height: 220, borderRadius: 16, overflow: 'hidden', backgroundColor: C.mapGround }}>
              <OnlineMap pins={hospitals.map((h) => ({ id: h.id, lat: h.lat, lng: h.lng, color: C.closed, label: h.name, big: h.id === sel }))} user={here} fitUser
                selectedId={sel} onPin={setSel} fitKey={`${found?.key ?? ''}:${hospitals.length}`} controls={false} threeD={false} />
            </InkView>
            {found?.failed && hospitals.length > 0 && <Text style={T.small}>{pick(L.offline, lang)}</Text>}
            {hospitals.map((h) => (
              <View key={h.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <Pressable onPress={() => setSel(h.id)} {...a11y('button', { selected: h.id === sel })}
                  style={({ pressed }) => ({ flex: 1, minHeight: 52, flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 6, opacity: pressed ? 0.7 : 1 })}>
                  <Icon name="hospital" size={20} color={C.closed} />
                  <View style={{ flex: 1 }}>
                    <Text style={[T.body, { fontWeight: h.id === sel ? '800' : '600' }]}>{h.name}</Text>
                    <Text style={T.small} numberOfLines={2}>{distance(h.d, lang)}{h.sub ? ` · ${h.sub}` : ''}</Text>
                  </View>
                </Pressable>
                <IconBtn name="nav" label={pick(L.route, lang).replace('{p}', h.name)} onPress={() => goTo({ lat: h.lat, lng: h.lng, name: h.name, local: h.local }, here)} />
                <IconBtn name="taxi" label={pick(L.driver, lang).replace('{p}', h.name)}
                  onPress={() => setBig({ ar: `${NEED_HOSPITAL.ar}\n${h.local}`, en: `${NEED_HOSPITAL.en}\n${h.name}`, tr: NEED_HOSPITAL.tr })} />
              </View>
            ))}
            {!found ? <ActivityIndicator color={C.muted} /> : hospitals.length === 0 ? <Text style={T.body}>{pick(country === 'sa' ? L.noHosp : L.noHosp112, lang)}</Text> : null}
          </>
        )}

        {country !== 'sa' && (
          <>
            <SectionTitle>{pick(L.saudi, lang)}</SectionTitle>
            {NUMBERS.map((x) => numberRow({ ...x, main: false }))}
          </>
        )}
        <SectionTitle>{pick(L.turkey, lang)}</SectionTitle>
        {MISSIONS.map((m) => (
          <Pressable key={m.phone} onPress={() => callPhone(m.phone)} accessibilityRole="button" style={({ pressed }) => ({ minHeight: 52, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 6, opacity: pressed ? 0.7 : 1 })}>
            <InkView style={{ width: 40, height: 40, borderRadius: 20, backgroundColor: C.surface, alignItems: 'center', justifyContent: 'center' }}><Icon name="phone" size={18} color={C.accent} /></InkView>
            <View style={{ flex: 1 }}>
              <Text style={[T.body, { fontWeight: '600' }]}>{pick(m.title, lang)}</Text>
              <Text style={T.small}>{ltrText(m.show)} · {pick(m.sub, lang)}</Text>
            </View>
          </Pressable>
        ))}
        <Text style={T.small}>{pick(L.turkeyNote, lang)}</Text>

        <SectionTitle>{pick(L.health, lang)}</SectionTitle>
        <Text style={T.small}>{pick(L.healthNote, lang)}</Text>
        {HEALTH_FIELDS.map((f) => (
          <View key={f.key} style={{ gap: 4 }}>
            <Text style={T.small}>{pick(f.label, lang)}{lang === 'ar' ? '' : ` · ${f.label.ar}`}</Text>
            <InkInput value={health[f.key]} onChangeText={(v) => setHealth({ [f.key]: v } as Partial<Health>)} keyboardType={f.phone ? 'phone-pad' : 'default'} accessibilityLabel={pick(f.label, lang)}
              style={{ minHeight: 48, borderRadius: 12, backgroundColor: C.surface, paddingHorizontal: 12, paddingVertical: 8, fontSize: inputFs(), color: C.ink, textAlign: textDir(rtl).textAlign }} />
          </View>
        ))}
        {hasHealth && <Btn title={pick(L.show, lang)} kind="secondary" icon="external" onPress={() => setCardOpen(true)} />}

        <SectionTitle>{pick(L.phrases, lang)}</SectionTitle>
        <Text style={T.small}>{pick(L.phrasesNote, lang)}</Text>
        <View style={{ gap: 8 }}>
          {PHRASES.map((p) => (
            <InkPressable key={p.en} onPress={() => setBig(p)} accessibilityRole="button" style={({ pressed }) => ({ padding: 12, borderRadius: 14, backgroundColor: C.surface, gap: 4, opacity: pressed ? 0.75 : 1 })}>
              <Text style={[T.body, { fontWeight: '600' }]}>{pick(p, lang)}</Text>
              {lang !== 'ar' && <Text style={{ fontSize: fs(16), color: C.ink2, ...textDir(true) }}>{p.ar}</Text>}
            </InkPressable>
          ))}
        </View>
      </Screen>

      <Modal visible={!!big} animationType="fade" onRequestClose={() => setBig(null)} supportedOrientations={['portrait', 'landscape']}>
        <PaperView>
        <SafeAreaView style={{ flex: 1 }}>
          <ScrollView contentContainerStyle={{ flexGrow: 1, padding: 24, gap: 20, justifyContent: 'center' }}>
            <Text style={{ fontSize: fs(40), fontWeight: '800', color: C.ink, textAlign: 'center', writingDirection: 'rtl', lineHeight: fs(60) }}>{big?.ar}</Text>
            <Text style={{ fontSize: fs(24), color: C.ink2, textAlign: 'center', writingDirection: 'ltr' }}>{big?.en}</Text>
            {lang === 'tr' && <Text style={{ fontSize: fs(18), color: C.muted, textAlign: 'center' }}>{big?.tr}</Text>}
            <Btn title={t('common.close')} kind="secondary" onPress={() => setBig(null)} />
          </ScrollView>
        </SafeAreaView>
        </PaperView>
      </Modal>

      <Modal visible={cardOpen} animationType="slide" onRequestClose={() => setCardOpen(false)}>
        <PaperView>
        <SafeAreaView style={{ flex: 1 }}>
          <ScrollView contentContainerStyle={{ padding: 24, gap: 14 }}>
            <Text style={{ fontSize: fs(30), fontWeight: '900', color: C.closed, textAlign: 'center' }}>بطاقة طبية · Medical card</Text>
            {HEALTH_FIELDS.filter((f) => health[f.key].trim()).map((f) => (
              <Card key={f.key} style={{ gap: 4 }}>
                <Text style={{ fontSize: fs(16), color: C.ink2, ...textDir(true) }}>{f.label.ar} · {f.label.en}</Text>
                <Text style={{ fontSize: fs(26), fontWeight: '800', color: C.ink }}>{health[f.key]}</Text>
              </Card>
            ))}
            {health.contactPhone.trim() ? <Btn title={health.contactPhone} icon="phone" onPress={() => callPhone(health.contactPhone)} /> : null}
            <Btn title={t('common.close')} kind="secondary" onPress={() => setCardOpen(false)} />
          </ScrollView>
        </SafeAreaView>
        </PaperView>
      </Modal>
    </>
  );
}
