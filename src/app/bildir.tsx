import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Pressable, ScrollView, Text, TextInput, View } from 'react-native';

import { Icon } from '@/components/Icon';
import { Btn, Chip, Header, Screen, Segmented, SectionTitle, T, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { GATES, dist, gateLabel, toLocal, type ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import type { Key } from '@/i18n/strings';
import { useApp } from '@/services/AppContext';
import { inform } from '@/services/dialog';
import { goBack } from '@/services/goBack';
import { kmTo, useLocation } from '@/services/location';
import type { Floor, GateStatus } from '@/services/reports';
import { useReports } from '@/services/ReportsContext';

const OPTIONS: { v: GateStatus; k: Key }[] = [
  { v: 'closed', k: 'status.closed' }, { v: 'open', k: 'status.open' }, { v: 'crowded', k: 'status.crowded' }, { v: 'women', k: 'status.women' },
  { v: 'exitOnly', k: 'status.exitOnly' }, { v: 'entryOnly', k: 'status.entryOnly' }, { v: 'noAccess', k: 'status.noAccess' },
];
const NEAREST = 12; // Mekke'de 129 kapı var: en yakınlar gösterilir, kalanı kapı listesinden seçilir
const MAX_M = 150; // docs/MIMARI.md, kapı durumu kuralları

const L = {
  allGates: { tr: 'Tüm kapılar', en: 'All gates', ar: 'كل الأبواب' },
  localRule: {
    tr: 'Bildiriminiz yalnız bu telefonda görünür. Kapalı dediğiniz kapıyı mescit içi yol tarifi 2 saat kullanmaz.',
    en: 'Your report is visible on this phone only. For 2 hours, the route inside the mosque avoids a gate you mark closed.',
    ar: 'يظهر بلاغك على هذا الهاتف فقط. ولمدة ساعتين يتجنب المسار داخل المسجد الباب الذي تحدده مغلقًا.',
  },
  saved: { tr: 'Kaydedildi', en: 'Saved', ar: 'تم الحفظ' },
  pickGate: { tr: 'Önce kapıyı seçin', en: 'Choose the gate first', ar: 'اختر الباب أولًا' },
  pickStatus: { tr: 'Ne gördüğünüzü seçin', en: 'Choose what you saw', ar: 'اختر ما رأيته' },
  failed: {
    tr: 'Gönderilemedi. İnternetinizi denetleyip biraz sonra yeniden deneyin.',
    en: 'Could not send. Check your internet and try again shortly.',
    ar: 'تعذّر الإرسال. تحقّق من الإنترنت وحاول بعد قليل.',
  },
} satisfies Record<string, ML>;

export default function ReportScreen() {
  const params = useLocalSearchParams<{ gate?: string; status?: string }>();
  const { t, lang, rtl } = useI18n();
  const { city: chosenCity } = useApp();
  const { add, backend } = useReports();
  const shared = backend === 'supabase';
  const { fix } = useLocation();
  const asked = GATES.find((g) => g.id === params.gate);
  const nearCity = fix ? (['makkah', 'madinah'] as const).find((c) => kmTo(c, fix) < 30) : undefined;
  const city = asked?.city ?? nearCity ?? chosenCity;
  // İstenen kapı hep en başta; konum biliniyorsa en yakınlar, yoksa ana kapılar önce
  const here = fix && nearCity === city ? toLocal(city, fix.lat, fix.lng) : null;
  const cityGates = GATES.filter((g) => g.city === city)
    .sort((a, b) => Number(b === asked) - Number(a === asked) || (here ? dist(a.pos, here) - dist(b.pos, here) : Number(!!b.main) - Number(!!a.main)));
  const [picked, setPicked] = useState<string>();
  // Yanlış kapı ya da durum bildirilmesin: ikisi de bilinmiyorsa (konum yok, kapıdan gelinmedi) kullanıcı seçer
  const gate = cityGates.find((g) => g.id === picked) ?? (asked || here ? cityGates[0] : undefined);
  const [status, setStatus] = useState<GateStatus | undefined>(() => OPTIONS.find((o) => o.v === params.status)?.v);
  const [floor, setFloor] = useState<Floor>('ground');
  const [comment, setComment] = useState('');
  const [busy, setBusy] = useState(false);

  const d = here && gate ? Math.round(dist(here, gate.pos)) : null;
  const tooFar = shared && d != null && d > MAX_M;

  const submit = async () => {
    if (!gate || !status) return;
    if (tooFar) { inform(t, t('report.title'), t('report.tooFar', { m: d ?? 0 })); return; }
    setBusy(true);
    try {
      await add({ gateId: gate.id, kind: 'report', status, floor, comment: comment.trim() || undefined, lang, verified: d != null && d <= MAX_M });
      goBack();
      inform(t, shared ? t('report.sent') : pick(L.saved, lang));
    } catch {
      inform(t, pick(L.failed, lang));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Screen>
      <Header back title={t('report.title')} subtitle={shared ? t('report.subtitle') : undefined} />
      <SectionTitle>{t('report.gate')}</SectionTitle>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
        {cityGates.slice(0, NEAREST).map((g) => <Chip key={g.id} label={gateLabel(g, lang)} active={g.id === gate?.id} onPress={() => setPicked(g.id)} />)}
        <Chip label={`${pick(L.allGates, lang)}…`} onPress={() => router.push('/kapilar')} />
      </ScrollView>
      {shared && gate && (
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
          <Icon name={d == null || tooFar ? 'alert' : 'check'} size={16} color={d == null ? C.limited : tooFar ? C.closed : C.open} />
          <Text style={{ flex: 1, fontSize: fs(13), color: d == null ? C.limited : tooFar ? C.closed : C.open, fontWeight: '600' }}>
            {d == null ? t('report.unverified') : t(tooFar ? 'report.tooFar' : 'report.verified', { m: d })}
          </Text>
        </View>
      )}

      <SectionTitle>{t('report.what')}</SectionTitle>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        {OPTIONS.map((o) => {
          const on = o.v === status;
          return (
            <Pressable key={o.v} onPress={() => setStatus(o.v)} accessibilityRole="radio" accessibilityState={{ checked: on }}
              style={{ width: '48%', flexGrow: 1, minHeight: 52, borderRadius: 14, paddingHorizontal: 10, paddingVertical: 8, alignItems: 'center', justifyContent: 'center', flexDirection: 'row', gap: 6, borderWidth: on ? 2 : 1, borderColor: on ? C.accent : C.borderStrong, backgroundColor: on ? C.accentTint : C.bg }}>
              {on && <Icon name="check" size={16} color={C.accent} width={2.6} />}
              <Text style={{ flexShrink: 1, textAlign: 'center', fontSize: fs(15), fontWeight: on ? '700' : '500', color: on ? C.accent : C.ink }}>{t(o.k)}</Text>
            </Pressable>
          );
        })}
      </View>

      <SectionTitle>{t('report.floor')}</SectionTitle>
      <Segmented<Floor> value={floor} onChange={setFloor} options={[
        { value: 'basement', label: t('floor.basement') }, { value: 'ground', label: t('floor.ground') },
        { value: 'first', label: t('floor.first') }, { value: 'roof', label: t('floor.roof') },
      ]} />

      <SectionTitle>{t('report.comment')}</SectionTitle>
      <TextInput value={comment} onChangeText={setComment} multiline maxLength={500} placeholder={t('detail.write')} accessibilityLabel={t('report.comment')} placeholderTextColor={C.muted}
        style={{ minHeight: 88, borderWidth: 1, borderColor: C.borderStrong, borderRadius: 14, padding: 12, fontSize: fs(15), color: C.ink, textAlign: textDir(rtl).textAlign, textAlignVertical: 'top' }} />

      <Btn title={!gate ? pick(L.pickGate, lang) : !status ? pick(L.pickStatus, lang) : t('report.send')} onPress={submit} disabled={busy || !gate || !status} style={{ marginTop: 8 }} />
      <Text style={[T.small, { textAlign: 'center' }]}>{shared ? t('report.rule') : pick(L.localRule, lang)}</Text>
    </Screen>
  );
}
