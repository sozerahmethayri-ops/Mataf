import { router } from 'expo-router';
import { useMemo, useState } from 'react';
import { Pressable, Text, View, useWindowDimensions } from 'react-native';
import Svg, { Path } from 'react-native-svg';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { HaramScene } from '@/components/HaramScene';
import { OnlineMap } from '@/components/OnlineMap';
import { Icon } from '@/components/Icon';
import { LayersPanel, useMapLayers } from '@/components/MapLayers';
import { InkLine, InkPressable, InkView } from '@/components/ink';
import { Btn, Chip, ChipRow, IconBtn, STATUS_TONE, T, a11y } from '@/components/ui';
import { C, shadow, fs } from '@/constants/theme';
import { ANCHORS, DESTINATIONS, GATES, dist, gateLabel, toLatLng, type City, type Pt } from '@/data/sites';
import { pick, useI18n, useLayoutRtl } from '@/i18n';
import { count, distance, duration } from '@/i18n/format';
import { useApp } from '@/services/AppContext';
import { askLocation } from '@/services/askLocation';
import { goTo } from '@/services/directions';
import { goBack } from '@/services/goBack';
import { cityNear, kmTo, localPosition, useLocation } from '@/services/location';
import { useReports } from '@/services/ReportsContext';
import { shownStatus } from '@/services/reports';
import { useTheme } from '@/services/ThemeContext';
import { planRoute } from '@/services/routing';
import { meters } from '@/services/transport';
import { MADINAH_CORE } from '@/scene/madinah';
import { Cam } from '@/scene/oblique';
import { MAKKAH_CORE } from '@/scene/makkah';
import { NearbyMap } from './NearbyMap';

const L = {
  here: { tr: 'Konumum', en: 'My area', ar: 'موقعي' },
  rawdah: { tr: 'Ravza izni', en: 'Rawdah permit', ar: 'تصريح الروضة' },
  tawaf: { tr: 'Tavaf asistanı', en: 'Tawaf assistant', ar: 'مساعد الطواف' },
  mosque: { tr: 'Cami', en: 'Mosque', ar: 'مسجد' },
  nearest: { tr: 'En yakın cami', en: 'Nearest mosque', ar: 'أقرب مسجد' },
  to2d: { tr: '2D gerçek harita', en: '2D real map', ar: 'خريطة حقيقية 2D' },
  to3d: { tr: '3D görünüm', en: '3D view', ar: 'عرض ثلاثي الأبعاد 3D' },
  layers: { tr: 'Katmanlar', en: 'Layers', ar: 'الطبقات' },
  rotl: { tr: 'Sola döndür', en: 'Rotate left', ar: 'تدوير لليسار' },
  rotr: { tr: 'Sağa döndür', en: 'Rotate right', ar: 'تدوير لليمين' },
  north: { tr: 'Kuzeyi yukarı al', en: 'North up', ar: 'الشمال للأعلى' },
  makkah: { tr: 'Mekke’ye {d} uzaktasınız', en: 'You are {d} from Makkah', ar: 'أنت على بعد {d} من مكة' },
  madinah: { tr: 'Medine’ye {d} uzaktasınız', en: 'You are {d} from Madinah', ar: 'أنت على بعد {d} من المدينة' },
  sample: { tr: 'Örnek', en: 'Sample', ar: 'مثال' },
  sampleRoute: { tr: 'Örnek rota', en: 'Sample route', ar: 'مسار تجريبي' },
  getThere: { tr: 'Nasıl giderim', en: 'Get there', ar: 'كيف أصل' },
};

/** `back`: /harita yığın ekranı olarak açıldıysa arama çubuğunda geri düğmesi; alt sekmedeyken yok. */
export default function MapScreen({ back = false }: { back?: boolean } = {}) {
  const { t, lang } = useI18n();
  const rtl = useLayoutRtl();
  const insets = useSafeAreaInsets();
  const win = useWindowDimensions();
  const { city, setCity, destId, setDestId } = useApp();
  const { summaries, statusOf, backend } = useReports();
  const { fix, denied } = useLocation();
  const [preview, setPreview] = useState(false);
  const [size, setSize] = useState({ w: 390, h: 600 });
  const [zoom, setZoom] = useState(1);
  const [rot, setRot] = useState(-35); // harita dönüşü (°, saat yönü); 0 = kuzey yukarı
  const turn = (d: number) => setRot((r) => normRot(r + d));
  const [recenter, setRecenter] = useState(0);
  const [sheetH, setSheetH] = useState(150);
  const [barH, setBarH] = useState(112);
  const { prefs } = useTheme();
  // 3D: Harem'in kendi çizimimiz; 2D: gerçek OSM haritası (Baki, sokaklar, oteller dahil her ayrıntı)
  const [is3d, setIs3d] = useState(prefs.map3d);

  const [layersOpen, setLayersOpen] = useState(false);
  const [selLayer, setSelLayer] = useState<string | undefined>(undefined); // dokunulan katman noktası (2D)

  // Görünüm: Mekke ya da Medine'deyseniz (30 km) orası, uzaktaysanız "Konumum" (bulunduğunuz yerin haritası);
  // üstteki seçiciyle değiştirilir (0.24.0)
  const [choice, setChoice] = useState<'here' | City | null>(null);
  const view: 'here' | City = choice ?? (fix && !cityNear(fix) ? 'here' : city);
  const pickView = (v: 'here' | City) => { setChoice(v); setSelLayer(undefined); if (v !== 'here') setCity(v); };
  const [zl, setZl] = useState(0); // 2D +/− adımı
  const { pos: user, demo } = localPosition(city, fix);
  const dest = DESTINATIONS.find((d) => d.id === destId && d.city === city) ?? DESTINATIONS.find((d) => d.city === city)!;
  const destName = t(dest.label).split(' · ')[0];
  // Mescitte değilken rota yalnız "Örnek rota" ile (örnek başlangıçtan) gösterilir
  const showRoute = !demo || preview;
  const planned = useMemo(() => planRoute(city, user, dest.id, statusOf), [city, user[0], user[1], dest.id, statusOf]); // eslint-disable-line react-hooks/exhaustive-deps
  const plan = showRoute ? planned : null;
  const away = denied ? t('loc.denied') : fix ? pick(L[city], lang).replace('{d}', distance(kmTo(city, fix) * 1000, lang)) : t('loc.wait');

  const closed = GATES.filter((g) => g.city === city && summaries[g.id]?.status === 'closed')
    .sort((a, b) => dist(a.pos, user) - dist(b.pos, user))[0];
  const nearestGate = GATES.filter((g) => g.city === city).sort((a, b) => dist(a.pos, user) - dist(b.pos, user))[0];
  // Üstteki arama + çipler ve alttaki panel haritayı kaplar; harita kalan alana sığdırılır.
  const topH = insets.top + 8 + barH + 6;
  // Düğmeler yazının bittiği kenarda (Arapçada solda), döndürme başladığı kenarda, ölçek çubuğunun üstünde
  const ctrl = { w: 44, h: 44 + 8 + 44 * 2 + 1 + 8 + 44, bottom: sheetH + 12 };
  const rotBar = { w: 44 * 3 + 8, h: 44, bottom: sheetH + 62 };
  const EDGE = 12;
  const boxAt = (b: { w: number; h: number; bottom: number }, end: boolean) => ({ x: end !== rtl ? size.w - EDGE - b.w : EDGE, y: size.h - b.bottom - b.h, w: b.w, h: b.h });
  const ll = (p: Pt) => { const q = toLatLng(city, p); return { lat: q.latitude, lng: q.longitude }; };
  const me = fix ? { lat: fix.lat, lng: fix.lng } : null;
  const mapUser = showRoute ? (demo ? ll(user) : me) : null;
  // Katman verisi kullanıcının yakınından (şehirdeyse), değilse mescidin çevresinden
  const lyr = useMapLayers(city, me && !demo ? me : ll([0, 0]), lang);
  const sel = is3d ? null : lyr.info(selLayer);
  const basePins = [
    ...GATES.filter((g) => g.city === city).map((g) => {
      const isRoute = g.id === plan?.gate?.id;
      return { id: `g:${g.id}`, ...ll(g.pos), color: isRoute ? C.accent : STATUS_TONE[shownStatus(summaries[g.id])].fg, label: isRoute ? gateLabel(g, lang) : undefined, big: isRoute, minor: !g.main && !isRoute, num: g.main ? undefined : g.no.split('–')[0] };
    }),
    { id: 'dest', ...ll(dest.pos), color: C.route, label: destName, big: true },
  ];
  const pins2d = [...lyr.pins, ...basePins];
  // Çerçeve: kapılar + hedef (katman noktaları çerçeveyi değiştirmez); hac yerleri açılınca onlar da
  const hacFit = city === 'makkah' && lyr.layers.hac;
  const routePts = plan?.points && plan.points.length > 1 ? plan.points.map(ll) : [];
  const fitTo = [...basePins, ...routePts, ...(hacFit ? lyr.pins.filter((p) => p.id.startsWith('L:hac:')) : [])];
  // Bakî seçiliyse mezarlığın batı yarısı da çerçeveye girsin (yalnız giriş kapısı değil)
  // Geniş görünüm (0.22.0): Medine'de Bakî'nin batı yarısı da çerçevede. Mekke'de Saat Kulesi çerçeveden çıktı
  // (0.24.0): açılışta Kâbe ve mescit büyük görünsün, kule uzaklaşınca görünür.
  const wide: Pt[] = city === 'makkah' ? [] : [[340, -70], [340, 130]];
  const fit = [...(city === 'makkah' ? MAKKAH_CORE : MADINAH_CORE), ...wide, ...(plan?.points ?? []), dest.pos];
  // Yığın ekranında altta sekme çubuğu yok: panel telefonun hareket çubuğunun üstünde biter
  const bottomPad = back ? insets.bottom + 12 : 12;

  const here = view === 'here';
  return (
    <View style={{ flex: 1, backgroundColor: C.mapGround }} onLayout={(e) => setSize({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height })}>
      {here ? (
        <NearbyMap fix={fix} denied={denied} top={topH} bottom={bottomPad} />
      ) : is3d ? (
        <HaramScene
          city={city}
          width={size.w}
          height={size.h}
          zoom={zoom}
          fit={fit}
          viewport={{ top: topH, bottom: sheetH, left: 0, right: 0 }}
          avoid={[boxAt(ctrl, true), boxAt(rotBar, false)]}
          recenterKey={recenter}
          rotDeg={rot}
          onTransform={(sc, dr) => { setZoom((z) => Math.min(8, Math.max(0.2, z * sc))); turn(dr); }}
          route={plan?.points}
          user={showRoute ? user : undefined}
          dest={dest.pos}
          destLabel={destName}
          summaries={summaries}
          routeGateId={plan?.gate?.id}
          onGatePress={(id) => router.push({ pathname: '/kapi/[id]', params: { id } })}
        />
      ) : (
        <OnlineMap
          pins={pins2d}
          lines={plan?.points && plan.points.length > 1 ? [{ coords: plan.points.map(ll), color: C.route, width: 6 }] : []}
          user={mapUser}
          center={ll([0, 0])}
          padding={{ top: topH, bottom: sheetH, left: 16, right: 64 }}
          barTop={topH}
          fitKey={`${city}:${dest.id}:${showRoute ? 1 : 0}:${hacFit ? 'hac' : ''}`}
          fitTo={fitTo}
          recenterKey={recenter}
          controls={false}
          threeD={false}
          zoomLevel={zl}
          areas={lyr.areas}
          selectedId={selLayer}
          onPin={(id) => {
            if (id.startsWith('g:')) router.push({ pathname: '/kapi/[id]', params: { id: id.slice(2) } });
            else setSelLayer(id.startsWith('L:') ? id : undefined);
          }}
        />
      )}

      <View onLayout={(e) => setBarH(Math.round(e.nativeEvent.layout.height))} style={{ position: 'absolute', left: 16, right: 16, top: insets.top + 8, gap: 10 }}>
        <InkView style={[{ flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 52, paddingStart: back ? 4 : 16, paddingEnd: 4, borderRadius: 26, backgroundColor: C.bg }, shadow]}>
          {back ? <IconBtn name="back" label={t('common.back')} tint={C.bg} onPress={goBack} /> : <Icon name="search" color={C.muted} />}
          <Pressable style={{ flex: 1, minHeight: 44, justifyContent: 'center' }} onPress={() => router.push('/arama')} accessibilityRole="search">
            <Text style={{ fontSize: Math.min(fs(15), 17), color: C.muted }} numberOfLines={1}>{t('map.search')}</Text>
          </Pressable>
          <InkPressable onPress={() => router.push('/cami')} accessibilityRole="button" accessibilityLabel={pick(L.nearest, lang)}
            style={{ flexDirection: 'row', alignItems: 'center', gap: 5, minHeight: 44, paddingHorizontal: 13, borderRadius: 22, backgroundColor: C.green }}>
            <Icon name="pin" size={16} color="#FFFFFF" />
            <Text style={{ fontSize: Math.min(fs(13), 15.5), fontWeight: '700', color: '#FFFFFF' }}>{pick(L.mosque, lang)}</Text>
          </InkPressable>
          <IconBtn name="settings" label={t('settings.title')} tint={C.accentTint} color={C.accent} onPress={() => router.push('/ayarlar')} />
        </InkView>
        <ChipRow bleed={12}>
          <InkView style={[{ flexDirection: 'row', borderRadius: 22, backgroundColor: C.bg }, shadow]}>
            {(['here', 'makkah', 'madinah'] as const).map((c) => (
              <InkPressable key={c} onPress={() => pickView(c)} {...a11y('button', { selected: view === c })}
                style={{ minHeight: 44, paddingHorizontal: 14, borderRadius: 22, justifyContent: 'center', backgroundColor: view === c ? C.ink : 'transparent' }}>
                <Text style={{ fontSize: fs(13.5), fontWeight: view === c ? '700' : '500', color: view === c ? C.onInk : C.muted }}>{c === 'here' ? pick(L.here, lang) : t(c === 'makkah' ? 'city.makkah' : 'city.madinah')}</Text>
              </InkPressable>
            ))}
          </InkView>
          {!here && <>
          {DESTINATIONS.filter((d) => d.city === city).map((d) => (
            <Chip key={d.id} label={t(d.label).split(' · ')[0]} active={d.id === dest.id} onPress={() => { setSelLayer(undefined); setDestId(d.id); }} />
          ))}
          <Chip label={t('tab.gates')} onPress={() => router.push('/kapilar')} />
          {city === 'makkah' && <Chip label={pick(L.tawaf, lang)} onPress={() => router.push('/tavaf')} />}
          {city === 'madinah' && <Chip label={pick(L.rawdah, lang)} onPress={() => router.push('/ravza')} />}
          <Chip label={t('city.title')} onPress={() => router.push('/sehir')} />
          {city === 'madinah' && <Chip label={t('guide.title')} onPress={() => router.push('/medine-rehber')} />}
          </>}
        </ChipRow>
      </View>
      {!here && <>

      <View style={{ position: 'absolute', end: EDGE, bottom: ctrl.bottom, gap: 8, alignItems: 'center' }}>
        <InkPressable onPress={() => { setIs3d((v) => !v); setLayersOpen(false); }} accessibilityRole="button" accessibilityLabel={pick(is3d ? L.to2d : L.to3d, lang)}
          style={[{ width: 44, height: 44, borderRadius: 22, backgroundColor: C.ink, alignItems: 'center', justifyContent: 'center' }, shadow]}>
          <Text allowFontScaling={false} style={{ fontSize: fs(13), fontWeight: '800', color: C.onInk }}>{is3d ? '2D' : '3D'}</Text>
        </InkPressable>
        <InkView style={[{ width: ctrl.w, borderRadius: ctrl.w / 2, backgroundColor: C.bg, overflow: 'hidden' }, shadow]}>
          <IconBtn name="plus" label={t('map.zoomIn')} tint={C.bg} onPress={() => (is3d ? setZoom((z) => Math.min(8, z * 1.4)) : setZl((n) => n + 1))} />
          <InkLine style={{ marginHorizontal: 8, marginVertical: -2 }} />
          <IconBtn name="minus" label={t('map.zoomOut')} tint={C.bg} onPress={() => (is3d ? setZoom((z) => Math.max(0.2, z / 1.4)) : setZl((n) => n - 1))} />
        </InkView>
        {!is3d && (
          <IconBtn name="layers" label={pick(L.layers, lang)} tint={layersOpen ? C.ink : C.bg} color={layersOpen ? C.onInk : C.ink} elevated onPress={() => setLayersOpen((v) => !v)} />
        )}
        <IconBtn name="locate" label={t('map.recenter')} tint={C.bg} color={C.user} elevated onPress={() => { setZoom(1); setRecenter((n) => n + 1); }} />
      </View>
      {is3d && (
        <InkView style={[{ position: 'absolute', start: EDGE, bottom: rotBar.bottom, flexDirection: 'row', alignItems: 'center', gap: 4, borderRadius: 22, backgroundColor: C.bg, direction: 'ltr' }, shadow]}>
          <IconBtn name="rotl" label={pick(L.rotl, lang)} tint={C.bg} onPress={() => turn(-45)} />
          <CompassBtn rot={rot} label={pick(L.north, lang)} onPress={() => setRot((r) => (Math.abs(normRot(r)) < 1 ? -35 : 0))} />
          <IconBtn name="rotr" label={pick(L.rotr, lang)} tint={C.bg} onPress={() => turn(45)} />
        </InkView>
      )}
      {!is3d && layersOpen && (
        <View style={{ position: 'absolute', end: EDGE + ctrl.w + 8, bottom: ctrl.bottom }}>
          <LayersPanel layers={lyr.layers} onChange={lyr.setLayers} available={lyr.available} notes={lyr.notes} width={Math.min(290, win.width - ctrl.w - 3 * EDGE)}
            maxHeight={Math.max(200, size.h - ctrl.bottom - topH - 8)} onClose={() => setLayersOpen(false)} />
        </View>
      )}

      <InkView onLayout={(e) => setSheetH(Math.round(e.nativeEvent.layout.height))}
        style={[{ position: 'absolute', left: 0, right: 0, bottom: 0, backgroundColor: C.bg, borderTopLeftRadius: 22, borderTopRightRadius: 22, paddingHorizontal: 16, paddingTop: 8, paddingBottom: bottomPad, gap: 10 }, shadow]}>
        <View style={{ alignSelf: 'center', width: 36, height: 4, borderRadius: 2, backgroundColor: C.borderStrong }} />
        {sel ? (
          <>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <View style={{ flex: 1, gap: 2 }}>
                <Text style={T.h2}>{sel.name}</Text>
                <Text style={T.muted}>{[sel.kind === sel.name ? '' : sel.kind, me ? distance(meters(me, sel), lang) : ''].filter(Boolean).join(' · ')}</Text>
              </View>
              <IconBtn name="close" label={t('common.close')} onPress={() => setSelLayer(undefined)} />
            </View>
            <Btn title={sel.action} icon="nav" onPress={() => sel.go(me)} />
          </>
        ) : (
          <>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
              <View style={{ flex: 1, gap: 2 }}>
                <Text style={T.h2}>{t(dest.label)}</Text>
                <Text style={T.muted} numberOfLines={2}>{!showRoute ? away : [demo ? pick(L.sample, lang) : '', plan?.gate ? t('map.via', { gate: gateLabel(plan.gate, lang) }) : ''].filter(Boolean).join(' · ')}</Text>
              </View>
              {plan && (
                <View style={{ alignItems: 'flex-end' }}>
                  <Text style={{ fontSize: fs(20), fontWeight: '700', color: C.accent }}>{duration(plan.minutes, lang)}</Text>
                  <Text style={T.small}>{distance(plan.lengthM, lang)}</Text>
                </View>
              )}
            </View>
            {closed && (
              <InkPressable onPress={() => router.push({ pathname: '/kapi/[id]', params: { id: closed.id } })} accessibilityRole="button"
                style={{ flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 44, paddingHorizontal: 10, paddingVertical: 6, borderRadius: 12, backgroundColor: C.closedTint }}>
                <Icon name="alert" color={C.closed} size={18} />
                <Text style={{ flex: 1, fontSize: fs(13), fontWeight: '700', color: C.closed }}>{t('map.closedAlert', { gate: gateLabel(closed, lang) })}</Text>
                <Text style={T.small}>{backend === 'local' ? t('gates.mine') : count(summaries[closed.id]?.confirmations ?? 0, 'confirm', lang)}</Text>
                <Icon name="chevron" color={C.muted} size={16} />
              </InkPressable>
            )}
            {/* Sığmayan düğme (büyük yazı, dar ekran) alt satıra iner */}
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
              {!showRoute ? (
                <>
                  <Btn title={pick(L.sampleRoute, lang)} icon="nav" kind="secondary" style={{ flexGrow: 1 }} onPress={() => setPreview(true)} />
                  {denied
                    ? <Btn title={t('loc.allow')} icon="locate" style={{ flexGrow: 1 }} onPress={() => { askLocation(t, lang).catch(() => undefined); }} />
                    : <Btn title={pick(L.getThere, lang)} icon="bus" style={{ flexGrow: 1 }} onPress={() => { const a = ANCHORS[city]; goTo({ lat: a.lat, lng: a.lng, name: pick(a.name, lang), local: a.name.ar }, me); }} />}
                </>
              ) : (
                <>
                  <Btn title={t('map.start')} icon="nav" style={{ flexGrow: 1 }} onPress={() => router.push('/navigasyon')} disabled={!plan} />
                  {demo
                    ? <Btn title={t('common.close')} kind="secondary" onPress={() => setPreview(false)} />
                    : <Btn title={t('map.report')} kind="secondary" onPress={() => router.push({ pathname: '/bildir', params: { gate: nearestGate.id } })} />}
                </>
              )}
            </View>
          </>
        )}
      </InkView>
      </>}
    </View>
  );
}

/** Dönüşü -180…180 aralığına getirir (sahne önbelleği aynı açıyı tek anahtarla tutsun) */
const normRot = (r: number) => ((((Math.round(r) + 180) % 360) + 360) % 360) - 180;

/** Pusula: iğne haritadaki kuzeyi gösterir; dokununca kuzey yukarı / eğik görünüm arasında geçer. */
function CompassBtn({ rot, label, onPress }: { rot: number; label: string; onPress: () => void }) {
  // Kuzeyin ekrandaki yönü: plan rot° döner, eğik izdüşüm derinliği SA kadar basar
  const c = new Cam(1, 0, 0, rot);
  const [x0, y0] = c.P(0, 0);
  const [x1, y1] = c.P(0, -100);
  const deg = (Math.atan2(x1 - x0, -(y1 - y0)) * 180) / Math.PI;
  return (
    <InkPressable onPress={onPress} accessibilityRole="button" accessibilityLabel={label}
      style={[{ width: 44, height: 44, borderRadius: 22, backgroundColor: C.bg, alignItems: 'center', justifyContent: 'center' }, shadow]}>
      <View style={{ transform: [{ rotate: `${Math.round(deg)}deg` }], alignItems: 'center' }}>
        <Svg width={16} height={30} viewBox="0 0 16 30">
          <Path d="M8 1 L14 15 L2 15 Z" fill={C.closed} />
          <Path d="M8 29 L14 15 L2 15 Z" fill={C.muted} />
        </Svg>
      </View>
    </InkPressable>
  );
}
