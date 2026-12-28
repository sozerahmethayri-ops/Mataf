// Mescit içinde adım adım yönlendirme: kapıya, sonra Mataf, Safa ya da Ravza'ya. Mescitte değilken aynı yol örnek olarak
// gösterilir ve "Önizleme" ile yürünür. Sesli yönlendirme sıradaki adımı cihazın metin okuma sesiyle söyler.
import { router } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { HaramScene } from '@/components/HaramScene';
import { Icon, type IconName } from '@/components/Icon';
import { InkPressable, InkView } from '@/components/ink';
import { Btn, Header, IconBtn, Screen, T, a11y } from '@/components/ui';
import { C, shadow, fs } from '@/constants/theme';
import { DESTINATIONS, GATES, dist, gateLabel, type Pt } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance, distanceWords, duration } from '@/i18n/format';
import { useApp } from '@/services/AppContext';
import { askLocation } from '@/services/askLocation';
import { goBack } from '@/services/goBack';
import { localPosition, useLocation } from '@/services/location';
import { useReports } from '@/services/ReportsContext';
import { nextStep, planRoute, pointAlong } from '@/services/routing';
import { playSequence, stopVoice } from '@/services/voice';
import { useAwake } from '@/services/useAwake';

const L = {
  title: { tr: 'Mescitte yol tarifi', en: 'Directions in the mosque', ar: 'الاتجاهات داخل المسجد' },
  sample: { tr: 'Örnek rota: mescitte değilsiniz', en: 'Sample route: you are not at the mosque', ar: 'مسار تجريبي: لست في المسجد' },
  waiting: { tr: 'Örnek rota: konumunuz bulunuyor…', en: 'Sample route: finding your location…', ar: 'مسار تجريبي: جارٍ تحديد موقعك…' },
  denied: { tr: 'Örnek rota: konum izni kapalı', en: 'Sample route: location permission is off', ar: 'مسار تجريبي: إذن الموقع مغلق' },
  preview: { tr: 'Önizleme', en: 'Preview', ar: 'معاينة' },
  pause: { tr: 'Duraklat', en: 'Pause', ar: 'إيقاف مؤقت' },
  soon: { tr: '{d} sonra: {x}', en: 'In {d}: {x}', ar: 'بعد {d}: {x}' },
  allClosed: { tr: 'Açık kapı görünmüyor. Kapılar ekranından son bildirimlere bakın ya da görevlilere sorun.', en: 'No open gate is shown. Check the latest reports on the Gates screen or ask the staff.', ar: 'لا يظهر باب مفتوح. راجع آخر البلاغات في شاشة الأبواب أو اسأل المشرفين.' },
};
const BLOCKED = ['closed', 'exitOnly'];

export default function Navigation() {
  useAwake();
  const { t, lang } = useI18n();
  const insets = useSafeAreaInsets();
  const { city, destId } = useApp();
  const { summaries, statusOf } = useReports();
  const { fix, denied } = useLocation();
  const [size, setSize] = useState({ w: 390, h: 800 });
  const [topH, setTopH] = useState(92);
  const [botH, setBotH] = useState(100);
  const [voice, setVoice] = useState(true);
  const [walked, setWalked] = useState(0);
  const [dismissed, setDismissed] = useState<string | null>(null);
  const [walking, setWalking] = useState(false); // önizleme yürüyüşü yalnız düğmeyle
  const live = localPosition(city, fix);
  const demo = live.demo;
  const dest = DESTINATIONS.find((d) => d.id === destId && d.city === city) ?? DESTINATIONS.find((d) => d.city === city)!;

  // Rota başlangıçta canlı konumdan (ya da demo başlangıcından) planlanır; durum değişince yeniden planlanır.
  const [start] = useState<Pt>(() => live.pos);
  const basePlan = useMemo(() => planRoute(city, start, dest.id, statusOf), [city, start, dest.id, statusOf]);
  const pos: Pt = demo && basePlan ? pointAlong(basePlan.points, walked) : live.pos;
  const plan = useMemo(() => (demo ? basePlan : planRoute(city, pos, dest.id, statusOf)), [demo, basePlan, city, pos[0], pos[1], dest.id, statusOf]); // eslint-disable-line react-hooks/exhaustive-deps
  const atEnd = !!basePlan && walked >= basePlan.lengthM;

  // Önizleme: mescitte değilken rota boyunca yürüyüş yalnız kullanıcı başlatırsa
  useEffect(() => {
    if (!demo || !basePlan || !walking || atEnd) return;
    const id = setInterval(() => setWalked((w) => Math.min(basePlan.lengthM, w + 1.3 * 3)), 1000);
    return () => clearInterval(id);
  }, [demo, basePlan, walking, atEnd]);

  // Uyarı yalnız kapanan kapı bu rotayı değiştirdiyse çıkar (önceden şehirde herhangi bir kapı kapalıyken çıkıyordu)
  const anyBlocked = GATES.some((g) => g.city === city && BLOCKED.includes(statusOf(g.id)));
  const ideal = useMemo(() => (anyBlocked ? planRoute(city, demo ? start : pos, dest.id, () => 'open') : null), [anyBlocked, demo, start, city, pos[0], pos[1], dest.id]); // eslint-disable-line react-hooks/exhaustive-deps
  const avoided = ideal?.gate && plan && ideal.gate.id !== plan.gate?.id ? ideal.gate : null;
  const banner = avoided && dismissed !== avoided.id ? t('nav.rerouted', { gate: gateLabel(avoided, lang) }) : null;

  const step = plan ? nextStep(plan, pos) : null;
  const arrived = dist(pos, dest.pos) < 8;
  const instruction = !step ? '' : arrived ? t('nav.arrive') : step.atGate ? t('nav.enter', { gate: gateLabel(step.atGate, lang) })
    : step.turn === 'left' ? t('nav.left') : step.turn === 'right' ? t('nav.right') : t('nav.straight');

  // Ses: talimat her değiştiğinde bir kez (canlı yolda ya da önizleme yürürken)
  const speaking = voice && !!step && (!demo || walking);
  const said = speaking ? `${step.segment}|${instruction}` : '';
  useEffect(() => {
    if (!said || !step) return;
    const text = arrived || step.distM < 12 ? instruction : pick(L.soon, lang).replace('{d}', distanceWords(step.distM, lang)).replace('{x}', instruction);
    playSequence([{ kind: 'speak', text, lang }]).catch(() => undefined);
  }, [said]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => { stopVoice(); }, []);

  if (!plan || !step) {
    return (
      <Screen>
        <Header back title={pick(L.title, lang)} />
        <Text style={T.body}>{pick(L.allClosed, lang)}</Text>
        <Btn title={t('tab.gates')} icon="gate" onPress={() => router.replace('/kapilar')} />
      </Screen>
    );
  }
  const remaining = demo ? Math.max(0, plan.lengthM - walked) : plan.lengthM;
  const icon: IconName = arrived ? 'check' : step.turn === 'left' ? 'left' : step.turn === 'right' ? 'right' : 'up';
  const traveled = demo && basePlan ? [...basePlan.points.slice(0, step.segment + 1), pos] : undefined;
  const ahead = [pos, ...plan.points.slice(step.segment + 1)];

  return (
    <View style={{ flex: 1, backgroundColor: C.mapGround }} onLayout={(e) => setSize({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height })}>
      <HaramScene city={city} width={size.w} height={size.h} zoom={1.9} focus={pos} focusAt={[0.45, 0.62]}
        viewport={{ top: insets.top + 8 + topH, bottom: insets.bottom + 16 + botH, left: 0, right: 0 }}
        route={ahead} traveled={traveled} user={pos} dest={dest.pos} summaries={summaries} routeGateId={plan.gate?.id} labels={false} pannable={false}
        onGatePress={(id) => router.push({ pathname: '/kapi/[id]', params: { id } })} />

      <View onLayout={(e) => setTopH(Math.round(e.nativeEvent.layout.height))} pointerEvents="box-none" style={{ position: 'absolute', left: 12, right: 12, top: insets.top + 8, gap: 8 }}>
        <InkView accessibilityLiveRegion="polite" style={[{ minHeight: 76, borderRadius: 20, backgroundColor: C.ink, padding: 10, flexDirection: 'row', alignItems: 'center', gap: 12 }, shadow]}>
          <InkView style={{ width: 56, height: 56, borderRadius: 14, backgroundColor: C.onInk, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name={icon} size={30} color={C.accent} width={2.6} />
          </InkView>
          <View style={{ flex: 1 }}>
            {!arrived && <Text style={{ color: C.onInk, fontSize: fs(26), fontWeight: '700' }}>{distance(step.distM, lang)}</Text>}
            <Text style={{ color: C.onInk, fontSize: fs(arrived ? 20 : 15), fontWeight: arrived ? '700' : '500' }}>{instruction}</Text>
          </View>
        </InkView>

        {banner && (
          <InkView style={[{ borderRadius: 16, backgroundColor: C.bg, paddingVertical: 6, paddingStart: 12, paddingEnd: 6, flexDirection: 'row', alignItems: 'center', gap: 10 }, shadow]}>
            <Icon name="alert" color={C.closed} />
            <Text style={{ flex: 1, fontSize: fs(13.5), fontWeight: '700', color: C.ink }}>{banner}</Text>
            <IconBtn name="close" label={t('common.close')} tint={C.bg} onPress={() => setDismissed(avoided!.id)} />
          </InkView>
        )}

        {demo && (
          <InkView style={[{ borderRadius: 16, backgroundColor: C.bg, paddingVertical: 6, paddingStart: 12, paddingEnd: 6, flexDirection: 'row', alignItems: 'center', gap: 8 }, shadow]}>
            <Text style={{ flex: 1, fontSize: fs(13), fontWeight: '600', color: C.ink2 }}>{pick(denied ? L.denied : fix ? L.sample : L.waiting, lang)}</Text>
            {denied && <IconBtn name="locate" label={t('loc.allow')} tint={C.userTint} color={C.user} onPress={() => { askLocation(t, lang).catch(() => undefined); }} />}
            <InkPressable onPress={() => { if (atEnd) setWalked(0); setWalking(atEnd || !walking); }} accessibilityRole="button"
              style={{ minHeight: 44, paddingHorizontal: 14, borderRadius: 22, flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: C.accentTint }}>
              <Icon name={walking && !atEnd ? 'pause' : 'play'} size={14} color={C.accent} fill={C.accent} />
              <Text style={{ fontSize: fs(13), fontWeight: '700', color: C.accent }}>{pick(walking && !atEnd ? L.pause : L.preview, lang)}</Text>
            </InkPressable>
          </InkView>
        )}
      </View>

      <InkView onLayout={(e) => setBotH(Math.round(e.nativeEvent.layout.height))}
        style={[{ position: 'absolute', left: 12, right: 12, bottom: insets.bottom + 16, minHeight: 84, borderRadius: 24, backgroundColor: C.bg, padding: 12, flexDirection: 'row', alignItems: 'center', gap: 12 }, shadow]}>
        <IconBtn name="close" label={t('nav.end')} tint={C.closedTint} color={C.closed} onPress={goBack} />
        <View style={{ flex: 1 }}>
          <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.ink }}>{t(dest.label).split(' · ')[0]} · <Text style={{ color: C.accent }}>{duration(Math.max(1, remaining / 60), lang)}</Text></Text>
          <Text style={T.small}>{[distance(remaining, lang), plan.gate ? gateLabel(plan.gate, lang) : ''].filter(Boolean).join(' · ')}</Text>
        </View>
        <InkPressable onPress={() => { if (voice) stopVoice(); setVoice(!voice); }} {...a11y('switch', { checked: voice })} accessibilityLabel={t('nav.voice')}
          style={{ width: 44, height: 44, borderRadius: 22, alignItems: 'center', justifyContent: 'center', backgroundColor: voice ? C.accentTint : C.surface }}>
          <Icon name={voice ? 'speaker' : 'mute'} color={voice ? C.accent : C.muted} />
        </InkPressable>
      </InkView>
    </View>
  );
}
