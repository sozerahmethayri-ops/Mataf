// Web (iPhone ve bilgisayar): telefondaki gibi gerçek harita (MapLibre GL + OpenFreeMap), bir iframe içinde ve aynı
// sayfa koduyla (onlineMapHtml). Kütüphane uygulamayla gelir (assets/maplibre), CDN gerekmez. Harita açılamazsa
// (WebGL ya da internet yok) sade harita (PlainMap) gösterilir; 20 sn'de açılmazsa (kütüphanenin inmesi dahil) arada
// sade harita durur.
import { createElement, useEffect, useMemo, useRef, useState } from 'react';
import { ActivityIndicator, View } from 'react-native';

import { C, colorsFor, getTextScale } from '@/constants/theme';
import { pick, useI18n, useLayoutRtl } from '@/i18n';
import { loadMapLib, mapLibNow } from '@/services/mapLib';
import { mapPaint } from '@/services/mapPaint';
import { useTheme } from '@/services/ThemeContext';
import { fitPadding, MapControls, MapNotice } from './MapControls';
import { onlineMapHtml } from './onlineMapHtml';
import { PlainMap } from './PlainMap';
import type { OnlineMapProps } from './OnlineMap.types';

export type { OnlineMapProps };

const TITLE = { tr: 'Harita', en: 'Map', ar: 'خريطة' };
let seq = 0;
type Frame = { contentWindow: (Window & { matafSet?: (st: unknown) => void }) | null };

export function OnlineMap(props: OnlineMapProps) {
  const { pins, lines = [], areas = [], fitTo, user, selectedId, onPin, onLongPress, center, fitUser, controls = true, zoomLevel = 0, barTop = 0 } = props;
  const rtl = useLayoutRtl();
  const [height, setHeight] = useState(0);
  const padding = fitPadding(props.padding, { controls, height, rtl });
  const { dark, prefs } = useTheme();
  const { lang } = useI18n();
  const [id] = useState(() => `m${++seq}`);
  const ref = useRef<Frame | null>(null);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [slow, setSlow] = useState(false);
  const [own3d, setOwn3d] = useState(prefs.map3d);
  const [recenter, setRecenter] = useState(0);
  const [ownZoom, setOwnZoom] = useState(0);
  const threeD = props.threeD ?? own3d;
  const [lib, setLib] = useState<string | null | undefined>(() => mapLibNow());
  useEffect(() => {
    if (lib !== undefined) return;
    let alive = true;
    loadMapLib().then((t) => { if (alive) setLib(t); }).catch(() => { if (alive) setLib(null); });
    return () => { alive = false; };
  }, [lib]);
  const html = useMemo(
    () => (lib === undefined ? '' : onlineMapHtml({ dark, user: C.user, paint: mapPaint(colorsFor(dark, prefs.palette), dark), lang, textScale: getTextScale(), lib, frame: id })),
    [dark, prefs.palette, lang, lib, id],
  );
  const autoKey = `${pins.length}:${pins[0]?.id ?? ''}:${pins[pins.length - 1]?.id ?? ''}:${lines.map((l) => `${l.coords.length}`).join(',')}`;
  const state = JSON.stringify({
    pins, lines, areas, fitTo, user: user ?? null, selectedId, center, padding, fitUser, threeD, zl: zoomLevel + ownZoom,
    fitKey: props.fitKey ?? autoKey,
    recenter: (props.recenterKey ?? 0) * 1000 + recenter,
  });
  const stateRef = useRef(state);
  useEffect(() => { stateRef.current = state; });
  const handlers = useRef({ onPin, onLongPress });
  useEffect(() => { handlers.current = { onPin, onLongPress }; });
  useEffect(() => {
    if (ready) ref.current?.contentWindow?.matafSet?.(JSON.parse(state));
  }, [state, ready]);
  // Sayfadan gelen iletiler (yalnız bu iframe'in kimliğiyle)
  useEffect(() => {
    const on = (e: MessageEvent) => {
      const d = e.data as { mataf?: string; d?: string } | null;
      if (!d || d.mataf !== id || typeof d.d !== 'string') return;
      let m: { t: string; id?: string | number; lat?: number; lng?: number; m?: string };
      try { m = JSON.parse(d.d); } catch { return; }
      if (m.t === 'ready') {
        ref.current?.contentWindow?.matafSet?.(JSON.parse(stateRef.current));
        setReady(true);
        setSlow(false);
      } else if (m.t === 'error') {
        console.warn('[harita] açılamadı:', m.m);
        setFailed(true);
      } else if (m.t === 'log') console.log('[harita]', m.m);
      else if (m.t === 'pin' && m.id != null) handlers.current.onPin?.(String(m.id));
      else if (m.t === 'long' && m.lat != null && m.lng != null) handlers.current.onLongPress?.({ lat: m.lat, lng: m.lng });
    };
    window.addEventListener('message', on);
    return () => window.removeEventListener('message', on);
  }, [id]);
  useEffect(() => {
    if (ready || failed) return;
    const t = setTimeout(() => setSlow(true), 20000);
    return () => clearTimeout(t);
  }, [ready, failed, attempt]);

  const plain = (
    <PlainMap key={`p${props.recenterKey ?? 0}:${recenter}`} pins={pins} lines={lines} areas={areas} user={user} selectedId={selectedId}
      onPin={onPin} onLongPress={onLongPress} center={center} padding={padding} zoomLevel={zoomLevel} buttons={controls} />
  );
  if (failed) {
    return (
      <View style={{ flex: 1 }}>
        {plain}
        <MapNotice top={barTop} onRetry={() => { setFailed(false); setReady(false); setSlow(false); setLib(mapLibNow()); setAttempt((n) => n + 1); }} />
      </View>
    );
  }

  return (
    <View onLayout={(e) => setHeight(Math.round(e.nativeEvent.layout.height))} style={{ flex: 1, backgroundColor: C.mapGround }}>
      {createElement('iframe', {
        // Kütüphane gelince yeni öğe: aynı öğenin sayfasını değiştirmek geri düğmesine boş bir adım ekler
        key: html ? attempt : -1,
        ref,
        srcDoc: html || undefined,
        title: pick(TITLE, lang),
        style: { border: 0, width: '100%', height: '100%', display: 'block', backgroundColor: C.mapGround },
      })}
      {!ready && !slow && <ActivityIndicator style={{ position: 'absolute', top: '45%', alignSelf: 'center' }} color={C.accent} />}
      {!ready && slow && (
        <View style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }}>
          {plain}
          <MapNotice top={barTop} />
        </View>
      )}
      {controls && ready && (
        <MapControls threeD={threeD} on3d={props.threeD === undefined ? () => setOwn3d((v) => !v) : undefined} onMe={user ? () => setRecenter((n) => n + 1) : undefined} onZoom={(n) => setOwnZoom((z) => z + n)}
          top={barTop} height={height} />
      )}
    </View>
  );
}
