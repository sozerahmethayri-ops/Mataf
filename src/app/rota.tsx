// Uygulama içi navigasyon (0.25.0, proje sahibinin isteği: Google Haritalar'a/Yandex'e yönlendirme yok).
// Yürüme ve araç: OSRM rotası adımlarıyla; üstte sıradaki manevra ("120 m · Sağa dönün"), haritada rota ve canlı konum,
// altta kalan yol ve varış saati; rotadan çıkınca yeniden hesaplanır; sesli yönlendirme açılıp kapanır. Rota sunucusuna
// ulaşılamazsa hedefin yönünü ve uzaklığını gösteren ok kalır, rota yarım dakikada bir yeniden denenir (0.28.0).
// Toplu taşıma: Ulaşım'da seçilen tarifin bacakları (hangi hatta binilir, kaç durak, nerede ve saat kaçta inilir);
// konuma göre şu anki bacak öne çıkar. Parametreler: to=enlem,boylam · name · mode=walk|car|transit; kişisel hedef
// (otel, kayıtlı yer, aile üyesi) adres satırına yazılmaz, navStore'dan gelir.
import { router, useLocalSearchParams } from 'expo-router';
import { useEffect, useMemo, useRef, useState } from 'react';
import { ActivityIndicator, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Icon, type IconName } from '@/components/Icon';
import { NeedLocation } from '@/components/NeedLocation';
import { OnlineMap } from '@/components/OnlineMap';
import { InkView } from '@/components/ink';
import { Btn, Header, IconBtn, Screen, T } from '@/components/ui';
import { C, fs, shadow } from '@/constants/theme';
import { sideName, type ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { clockText, distance, duration } from '@/i18n/format';
import { getJson } from '@/services/cache';
import { goBack } from '@/services/goBack';
import { useHeading, useLocation } from '@/services/location';
import { bearing, cumulative, currentLeg, legText, offRoute, progress, spokenText, stepText } from '@/services/navigation';
import { getNavItinerary, getNavTarget } from '@/services/navStore';
import { osrmUrl, parseOsrm, roughRoute, type LatLng, type NavStep, type StreetRoute } from '@/services/transport';
import { playSequence, stopVoice } from '@/services/voice';
import { useAwake } from '@/services/useAwake';

type Mode = 'walk' | 'car' | 'transit';
const RETRY_MS = 30e3; // kuş uçuşu gösterilirken rota bu aralıkla yeniden istenir
const TOO_FAR_M = 25e3; // bundan uzağa yürüme süresi yazılmaz (kayıtlı yer başka şehirdeyken "535 sa" çıkıyordu)
const REROUTE_MS = 20e3; // rotadan çıkınca en sık bu aralıkla yeniden hesaplanır
const L = {
  title: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  why: { tr: 'Yol tarifi için gerekir.', en: 'It is needed for directions.', ar: 'يلزم لإظهار الاتجاهات.' },
  noDest: { tr: 'Hedef seçilmedi. Ulaşım ekranından bir yer seçin.', en: 'No destination yet. Choose a place on the Getting around screen.', ar: 'لم تُحدَّد وجهة. اختر مكانًا من شاشة التنقل.' },
  choose: { tr: 'Hedef seç', en: 'Choose a destination', ar: 'اختر وجهة' },
  routing: { tr: 'Rota hesaplanıyor…', en: 'Finding the route…', ar: 'جارٍ حساب المسار…' },
  rerouting: { tr: 'Rotadan çıktınız, yeniden hesaplanıyor…', en: 'Off route, recalculating…', ar: 'خرجت عن المسار، جارٍ إعادة الحساب…' },
  towards: { tr: 'Hedefin yönü: {x}', en: 'Direction: {x}', ar: 'اتجاه الوجهة: {x}' },
  approx: { tr: 'Rota alınamadı; ok hedefi düz çizgiyle gösteriyor. İnternet gelince rota çizilir.', en: 'No route yet; the arrow points straight to the destination. The route appears once you are online.', ar: 'تعذّر جلب المسار؛ السهم يشير إلى الوجهة مباشرة. يظهر المسار عند توفّر الإنترنت.' },
  left: { tr: 'Kalan', en: 'Remaining', ar: 'المتبقي' },
  eta: { tr: 'Varış', en: 'Arrival', ar: 'الوصول' },
  end: { tr: 'Bitir', en: 'End', ar: 'إنهاء' },
  voiceOn: { tr: 'Sesli yönlendirme açık', en: 'Voice guidance on', ar: 'التوجيه الصوتي مفعّل' },
  voiceOff: { tr: 'Sesli yönlendirme kapalı', en: 'Voice guidance off', ar: 'التوجيه الصوتي متوقف' },
  steps: { tr: 'Adımlar', en: 'Steps', ar: 'الخطوات' },
  noTransit: { tr: 'Toplu taşıma tarifi seçilmedi. Ulaşım ekranından bir tarif seçin.', en: 'No transit plan chosen. Choose one on the Getting around screen.', ar: 'لم تُختر خطة نقل عام. اختر واحدة من شاشة التنقل.' },
  approxTimes: { tr: 'Saatler yaklaşık (sefer saati yok).', en: 'Times are approximate (no timetable).', ar: 'الأوقات تقريبية (دون جداول).' },
  arrived: { tr: 'Hedefe vardınız', en: 'You have arrived', ar: 'وصلت إلى وجهتك' },
  tooFar: { tr: 'Yürümek için çok uzak. Araçla ya da toplu taşımayla gidin.', en: 'Too far to walk. Go by car or public transport.', ar: 'المسافة بعيدة للمشي. اذهب بالسيارة أو بالنقل العام.' },
  byCar: { tr: 'Araçla git', en: 'Go by car', ar: 'بالسيارة' },
  other: { tr: 'Toplu taşıma', en: 'Transit', ar: 'النقل العام' },
} satisfies Record<string, ML>;

/** Manevranın simgesi */
const turnIcon = (s: NavStep | null): IconName => {
  if (!s) return 'up';
  if (s.type === 'arrive') return 'flag';
  if (s.type.includes('roundabout') || s.type.includes('rotary')) return 'refresh';
  if (s.modifier === 'uturn') return 'back';
  if (s.modifier?.includes('left')) return 'left';
  if (s.modifier?.includes('right')) return 'right';
  return 'up';
};
const legIcon = (kind: string): IconName => (kind === 'walk' ? 'walk' : kind === 'train' || kind === 'metro' || kind === 'tram' ? 'train' : kind === 'ferry' ? 'water' : 'bus');

export default function RouteNav() {
  const params = useLocalSearchParams<{ to?: string; name?: string; mode?: Mode }>();
  const { lang } = useI18n();
  const mode: Mode = params.mode === 'car' || params.mode === 'transit' ? params.mode : 'walk';
  const [stored] = useState(getNavTarget);
  const [la, ln] = (typeof params.to === 'string' ? params.to : '').split(',').map(Number);
  const linked = params.to && Number.isFinite(la) && Number.isFinite(ln);
  const dest: LatLng | null = useMemo(() => (linked ? { lat: la, lng: ln } : stored ? { lat: stored.lat, lng: stored.lng } : null), [linked, la, ln, stored]);
  const destName = (linked ? (typeof params.name === 'string' ? params.name : '') : stored?.name) || pick(L.title, lang);
  const [itin] = useState(() => (mode === 'transit' ? getNavItinerary() : null));

  if (!dest || (mode === 'transit' && !itin)) {
    return (
      <Screen>
        <Header back title={pick(L.title, lang)} />
        <Text style={T.body}>{pick(dest ? L.noTransit : L.noDest, lang)}</Text>
        <Btn title={pick(L.choose, lang)} icon="search" onPress={() => router.replace(linked ? { pathname: '/ulasim', params: { to: params.to!, name: destName } } : '/ulasim')} />
      </Screen>
    );
  }
  const other = linked ? () => router.replace({ pathname: '/ulasim', params: { to: params.to!, name: destName } }) : undefined;
  const byCar = () => router.replace({ pathname: '/rota', params: linked ? { to: params.to!, name: destName, mode: 'car' } : { mode: 'car' } });
  return <Guide key={`${dest.lat},${dest.lng},${mode}`} dest={dest} destName={destName} mode={mode} itin={itin} byCar={byCar} other={other} />;
}

function Guide({ dest, destName, mode, itin, byCar, other }: {
  dest: LatLng; destName: string; mode: Mode; itin: ReturnType<typeof getNavItinerary>; byCar: () => void; other?: () => void;
}) {
  useAwake();
  const { lang } = useI18n();
  const clock = (iso: string) => clockText(new Date(iso), lang);
  const { fix, denied } = useLocation();

  // ── Yürüme / araç rotası (OSRM, adımlarıyla); rotadan çıkınca yeniden, alınamadıysa yarım dakikada bir yeniden ──
  const [route, setRoute] = useState<StreetRoute | null>(null);
  const [rerouting, setRerouting] = useState(false);
  const busy = useRef(false);
  const lastAt = useRef(0);
  const fetchRoute = (from: LatLng) => {
    if (busy.current || mode === 'transit') return;
    busy.current = true;
    lastAt.current = Date.now();
    const profile = mode === 'car' ? 'car' : 'foot';
    getJson<Parameters<typeof parseOsrm>[0]>(osrmUrl(from, dest, profile)).then(parseOsrm).catch(() => null)
      // Ağ yoksa eldeki gerçek rota kalır; hiç yoksa kuş uçuşu
      .then((r) => setRoute((cur) => r ?? (cur && !cur.approximate ? cur : roughRoute(from, dest, profile))))
      .finally(() => { busy.current = false; setRerouting(false); });
  };
  const cum = useMemo(() => (route ? cumulative(route.coords) : []), [route]);
  const prog = route && fix ? progress(route, fix, cum) : null;
  useEffect(() => {
    if (!fix || busy.current || mode === 'transit') return;
    const since = Date.now() - lastAt.current;
    if (!route) { if (!lastAt.current || since > RETRY_MS) fetchRoute(fix); return; }
    if (route.approximate) { if (since > RETRY_MS) fetchRoute(fix); return; }
    if (prog && offRoute(prog.off, mode === 'car' ? 'car' : 'walk', fix.accuracy) && since > REROUTE_MS) {
      setTimeout(() => setRerouting(true), 0);
      fetchRoute(fix);
    }
  });

  // Rota yokken hedefin yönü: pusula varsa ok telefonun baktığı yere göre döner, yoksa kuzey yukarı
  const straight = !!route?.approximate && !prog?.arrived;
  const heading = useHeading(straight);
  const brg = fix ? bearing(fix, dest) : 0;

  // ── Sesli yönlendirme: manevraya yaklaşınca bir kez uzakken, bir kez yanındayken ──
  const [voice, setVoice] = useState(true);
  const said = useRef('');
  useEffect(() => {
    if (!voice || !prog || mode === 'transit') return;
    const near = mode === 'car' ? 60 : 20;
    const band = prog.arrived ? 'arr' : !prog.next ? '' : prog.toNext < near ? 'near' : prog.toNext < (mode === 'car' ? 300 : 60) ? 'far' : '';
    const key = prog.arrived ? band : `${prog.next?.idx}:${band}`;
    if (!band || said.current === key) return;
    said.current = key;
    const text = prog.arrived || !prog.next ? pick(L.arrived, lang) : spokenText(prog.next, band === 'near' ? 0 : prog.toNext, lang);
    playSequence([{ kind: 'speak', text, lang }]).catch(() => undefined);
  });
  useEffect(() => () => { stopVoice().catch(() => undefined); }, []);

  // ── Toplu taşıma: konuma en yakın bacak ──
  const legI = useMemo(() => (itin && fix ? currentLeg(itin.legs, fix) : 0), [itin, fix]);
  const leg = itin ? legText(itin.legs, legI, lang, clock) : null;

  const user = fix ? { lat: fix.lat, lng: fix.lng } : null;
  const lines = itin
    ? itin.legs.map((g, i) => ({ coords: g.coords, color: g.kind === 'walk' ? C.muted : g.color ?? C.route, width: i === legI ? 7 : 5, dashed: g.kind === 'walk' }))
    : route ? [{ coords: route.approximate && user ? [user, dest] : route.coords, color: C.route, width: 7, dashed: route.approximate }] : [];
  const [follow, setFollow] = useState(0);
  // Harita konumu izlesin: her 25 m'de bir konuma ortalanır
  const lastFollow = useRef<LatLng | null>(null);
  useEffect(() => {
    if (!user) return;
    const lf = lastFollow.current;
    if (!lf || Math.hypot(lf.lat - user.lat, lf.lng - user.lng) * 111000 > 25) {
      lastFollow.current = user;
      setTimeout(() => setFollow((n) => n + 1), 0);
    }
  });

  // Varış saati konumun alındığı andan (çizimde Date.now() yok)
  const eta = prog && fix?.at ? new Date(fix.at + prog.leftS * 1000) : itin ? new Date(itin.end) : null;
  const next = prog?.next ?? null;
  const tooFar = mode === 'walk' && !!prog && prog.leftM > TOO_FAR_M;
  const [showSteps, setShowSteps] = useState(false);
  const big = { color: C.onInk, fontSize: fs(24), fontWeight: '800' } as const;
  const under = { color: C.onInk, opacity: 0.9, fontSize: fs(15), fontWeight: '600' } as const;

  return (
    <SafeAreaView style={{ flex: 1 }} edges={['top', 'left', 'right', 'bottom']}>
      {/* Üstte sıradaki talimat */}
      <InkView accessibilityLiveRegion="polite" style={[{ margin: 12, marginBottom: 8, padding: 12, borderRadius: 20, backgroundColor: C.ink, flexDirection: 'row', alignItems: 'center', gap: 12 }, shadow]}>
        <IconBtn name="back" label={pick(L.end, lang)} tint="rgba(127,127,127,0.25)" color={C.onInk} onPress={goBack} />
        {leg ? (
          <View style={{ flex: 1 }}>
            <Text style={{ color: C.onInk, fontSize: fs(18), fontWeight: '800' }}>{leg.head}</Text>
            <Text style={[under, { fontSize: fs(14), marginTop: 2 }]}>{leg.sub}</Text>
          </View>
        ) : !fix ? (
          <Text style={{ flex: 1, color: C.onInk, fontSize: fs(16), fontWeight: '700' }}>{destName}</Text>
        ) : !route ? (
          <View style={{ flex: 1, flexDirection: 'row', alignItems: 'center', gap: 10 }}>
            <ActivityIndicator color={C.onInk} />
            <Text style={{ flex: 1, color: C.onInk, fontSize: fs(16), fontWeight: '700' }}>{pick(L.routing, lang)}</Text>
          </View>
        ) : (
          <>
            <InkView style={{ width: 52, height: 52, borderRadius: 26, backgroundColor: C.onInk, alignItems: 'center', justifyContent: 'center', transform: straight ? [{ rotate: `${Math.round(brg - (heading ?? 0))}deg` }] : undefined }}>
              <Icon name={prog?.arrived ? 'flag' : turnIcon(next)} size={28} color={C.accent} width={2.6} />
            </InkView>
            <View style={{ flex: 1 }}>
              {prog?.arrived ? <Text style={[big, { fontSize: fs(20) }]}>{pick(L.arrived, lang)}</Text> : (
                <>
                  <Text style={big}>{distance(prog?.toNext ?? route.meters, lang)}</Text>
                  <Text style={under}>{straight ? pick(L.towards, lang).replace('{x}', pick(sideName(Math.round(brg / 45) % 8), lang)) : next ? stepText(next, lang) : destName}</Text>
                </>
              )}
            </View>
          </>
        )}
      </InkView>
      {(rerouting || straight) && <Text style={[T.muted, { textAlign: 'center', marginHorizontal: 16, marginBottom: 6 }]}>{pick(rerouting ? L.rerouting : L.approx, lang)}</Text>}

      <View style={{ flex: 1 }}>
        <OnlineMap
          pins={[{ id: 'dest', lat: dest.lat, lng: dest.lng, color: C.accent, label: destName, big: true }]}
          lines={lines}
          user={user}
          center={user ?? dest}
          fitTo={[...(user ? [user] : []), dest]}
          fitKey={`${route ? route.coords.length : 0}:${itin ? 1 : 0}`}
          recenterKey={follow}
          threeD={false}
          padding={{ top: 8, bottom: 8, left: 16, right: 16 }}
        />
      </View>

      {/* Altta kalan yol, varış saati, ses ve adımlar */}
      <InkView style={[{ backgroundColor: C.bg, borderTopLeftRadius: 22, borderTopRightRadius: 22, padding: 14, gap: 10 }, shadow]}>
        {!fix && <NeedLocation denied={denied} why={pick(L.why, lang)} />}
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
          <View style={{ flex: 1 }}>
            <Text style={{ fontSize: fs(22), fontWeight: '800', color: C.ink }}>
              {tooFar ? distance(prog.leftM, lang) : prog ? `${route?.approximate ? '≈\u00a0' : ''}${duration(Math.max(1, prog.leftS / 60), lang)}` : itin ? `${itin.approx ? '≈\u00a0' : ''}${duration(itin.minutes, lang)}` : '—'}
            </Text>
            <Text style={T.muted}>
              {tooFar ? pick(L.tooFar, lang) : [prog ? `${pick(L.left, lang)} ${distance(prog.leftM, lang)}` : '', eta ? `${pick(L.eta, lang)} ${clockText(eta, lang)}` : ''].filter(Boolean).join(' · ')}
            </Text>
          </View>
          {mode !== 'transit' && !tooFar && (
            <IconBtn name={voice ? 'speaker' : 'mute'} label={pick(voice ? L.voiceOn : L.voiceOff, lang)} size={48} tint={voice ? C.accentTint : C.surface} color={voice ? C.accent : C.muted}
              onPress={() => { setVoice(!voice); if (voice) stopVoice().catch(() => undefined); }} />
          )}
          {(itin || route?.steps) && <IconBtn name="list" label={pick(L.steps, lang)} size={48} tint={showSteps ? C.ink : C.surface} color={showSteps ? C.onInk : C.ink} onPress={() => setShowSteps((v) => !v)} />}
          <Btn title={pick(L.end, lang)} kind="secondary" onPress={goBack} />
        </View>
        {tooFar && (
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Btn title={pick(L.byCar, lang)} icon="car" style={{ flex: 1 }} onPress={byCar} />
            {other && <Btn title={pick(L.other, lang)} icon="bus" kind="secondary" style={{ flex: 1 }} onPress={other} />}
          </View>
        )}
        {showSteps && (
          <ScrollView style={{ maxHeight: 260 }} contentContainerStyle={{ gap: 2 }}>
            {itin
              ? itin.legs.map((g, i) => {
                const tx = legText(itin.legs, i, lang, clock);
                return (
                  <View key={i} style={{ flexDirection: 'row', gap: 10, paddingVertical: 8, opacity: i < legI ? 0.5 : 1 }}>
                    <Icon name={legIcon(g.kind)} size={18} color={i === legI ? C.accent : C.muted} />
                    <View style={{ flex: 1 }}>
                      <Text style={{ fontSize: fs(14), fontWeight: i === legI ? '800' : '600', color: C.ink }}>{tx.head}</Text>
                      <Text style={T.muted}>{itin.approx ? '' : `${clock(g.from.time)} · `}{tx.sub}</Text>
                    </View>
                  </View>
                );
              })
              : (route?.steps ?? []).filter((s) => s.type !== 'depart').map((s, i) => (
                <View key={i} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingVertical: 8, opacity: prog && i < prog.step ? 0.5 : 1 }}>
                  <Icon name={turnIcon(s)} size={18} color={C.accent} />
                  <Text style={{ flex: 1, fontSize: fs(14), color: C.ink }}>{stepText(s, lang)}</Text>
                  {s.distance > 0 && <Text style={T.muted}>{distance(s.distance, lang)}</Text>}
                </View>
              ))}
            {itin?.approx ? <Text style={T.small}>{pick(L.approxTimes, lang)}</Text> : null}
          </ScrollView>
        )}
      </InkView>
    </SafeAreaView>
  );
}
