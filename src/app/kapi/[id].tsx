import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { KeyboardAvoidingView, Linking, Platform, Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Icon } from '@/components/Icon';
import { Btn, Header, IconBtn, STATUS_TONE, Screen, T, ago, inputFs, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { GATES, dist, gateLabel, toLatLng, type ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { count } from '@/i18n/format';
import { inform } from '@/services/dialog';
import { shownStatus, type GateStatus, type Report } from '@/services/reports';
import { VISITOR, useReports } from '@/services/ReportsContext';
import { MINOR_GATE_PENALTY_M } from '@/services/routing';

const L = {
  notFound: { tr: 'Kapı bulunamadı', en: 'Gate not found', ar: 'لم يُعثر على الباب' },
  all: { tr: 'Tüm kapılar', en: 'All gates', ar: 'كل الأبواب' },
  directions: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  visitor: { tr: 'Ziyaretçi', en: 'Visitor', ar: 'زائر' },
  you: { tr: 'Siz', en: 'You', ar: 'أنت' },
  send: { tr: 'Gönder', en: 'Send', ar: 'إرسال' },
  failed: {
    tr: 'Gönderilemedi. İnternetinizi denetleyip biraz sonra yeniden deneyin.',
    en: 'Could not send. Check your internet and try again shortly.',
    ar: 'تعذّر الإرسال. تحقّق من الإنترنت وحاول بعد قليل.',
  },
} satisfies Record<string, ML>;

export default function GateDetail() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { t, lang, rtl } = useI18n();
  const { summaries, reports, add, userId, statusOf, backend } = useReports();
  const [draft, setDraft] = useState('');
  const gate = GATES.find((g) => g.id === id);
  if (!gate) {
    return (
      <Screen>
        <Header back title={pick(L.notFound, lang)} />
        <Btn title={pick(L.all, lang)} icon="gate" onPress={() => router.replace('/kapilar')} />
      </Screen>
    );
  }

  const s = summaries[gate.id];
  const status = shownStatus(s);
  const tone = STATUS_TONE[status];
  const here = reports.filter((r) => r.gateId === gate.id);
  const comments = here.filter((r) => r.comment).sort((a, b) => b.createdAt - a.createdAt);
  const official = here.filter((r) => r.official).sort((a, b) => b.createdAt - a.createdAt)[0];
  // Ana kapılar tabelalı ve bulunması kolay: rota seçimindeki gibi öne geçer
  const cost = (g: (typeof GATES)[number]) => dist(g.pos, gate.pos) + (g.main ? 0 : MINOR_GATE_PENALTY_M);
  const alt = GATES.filter((g) => g.city === gate.city && g.id !== gate.id && statusOf(g.id) === 'open').sort((a, b) => cost(a) - cost(b))[0];
  const by = s?.source === 'official' ? t('detail.official') : backend === 'local' ? t('gates.mine') : count(s?.confirmations ?? 0, 'confirm', lang);
  const nameOf = (r: Report) => (r.userId && r.userId === userId ? pick(L.you, lang) : r.userName === VISITOR ? pick(L.visitor, lang) : r.userName);

  const report = (v: GateStatus) => router.push({ pathname: '/bildir', params: { gate: gate.id, status: v } });
  const directions = () => {
    const p = toLatLng(gate.city, gate.out);
    router.push({ pathname: '/ulasim', params: { to: `${p.latitude.toFixed(6)},${p.longitude.toFixed(6)}`, name: gateLabel(gate, lang) } });
  };
  const send = async () => {
    const text = draft.trim();
    if (!text) return;
    setDraft('');
    try {
      await add({ gateId: gate.id, kind: 'comment', comment: text, lang });
    } catch {
      setDraft(text); // yazdığı kaybolmasın
      inform(t, pick(L.failed, lang));
    }
  };

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right', 'bottom']}>
      <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
        <ScrollView contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24, gap: 14 }} keyboardShouldPersistTaps="handled">
          <Header back title={gateLabel(gate, lang)} subtitle={pick(gate.side, lang)} />
          <View style={{ padding: 16, borderRadius: 18, backgroundColor: tone.bg, gap: 4 }}>
            <Text style={{ fontSize: fs(20), fontWeight: '700', color: tone.fg }}>{t(tone.key)}</Text>
            {status === 'unknown'
              ? <Text style={T.body}>{t(s?.lastAt ? 'gates.pending' : 'gates.noReports')}</Text>
              : <Text style={T.body}>{[by, ago(s?.lastAt, t, lang)].filter(Boolean).join(' · ')}</Text>}
            {s?.source === 'official' && official?.comment ? <Text style={T.body}>{official.comment}</Text> : null}
          </View>

          {status !== 'open' && status !== 'unknown' && alt && (
            <Pressable onPress={() => router.push({ pathname: '/kapi/[id]', params: { id: alt.id } })} accessibilityRole="button"
              style={({ pressed }) => ({ minHeight: 64, flexDirection: 'row', alignItems: 'center', gap: 12, padding: 12, borderRadius: 18, borderWidth: 1.5, borderColor: C.accentTint, backgroundColor: C.accentSoft, opacity: pressed ? 0.8 : 1 })}>
              <View style={{ flex: 1, gap: 2 }}>
                <Text style={{ fontSize: fs(13), fontWeight: '700', color: C.accent }}>{t('detail.nearestOpen')}</Text>
                <Text style={{ fontSize: fs(16), fontWeight: '700', color: C.ink }}>{gateLabel(alt, lang)}</Text>
              </View>
              <Icon name="chevron" color={C.accent} size={18} />
            </Pressable>
          )}

          <Btn title={pick(L.directions, lang)} icon="nav" onPress={directions} />

          <Text style={[T.h3, { marginTop: 4 }]}>{t('detail.question')}</Text>
          <View style={{ flexDirection: 'row', gap: 10 }}>
            <Btn kind="secondary" title={t('status.open')} onPress={() => report('open')} style={{ flex: 1 }} />
            <Btn kind="secondary" title={t('status.closed')} onPress={() => report('closed')} style={{ flex: 1 }} />
          </View>
          {backend === 'local' && <Text style={T.small}>{t('gates.local')}</Text>}

          {comments.length > 0 && <Text style={[T.h2, { marginTop: 4 }]}>{t('detail.comments')}</Text>}
          {comments.map((c) => (
            <View key={c.id} style={{ gap: 4, paddingBottom: 12, borderBottomWidth: 1, borderBottomColor: C.border }}>
              <Text style={T.muted}>
                <Text style={{ color: C.ink, fontWeight: '700' }}>{nameOf(c)}</Text>
                {c.country ? ` · ${c.country}` : ''} · {ago(c.createdAt, t, lang)}{c.official ? ` · ${t('detail.official')}` : ''}
              </Text>
              <Text style={T.body}>{c.comment}</Text>
              {c.lang && c.lang !== lang ? (
                <Pressable onPress={() => Linking.openURL(`https://translate.google.com/?sl=auto&tl=${lang}&text=${encodeURIComponent(c.comment ?? '')}`)} accessibilityRole="link"
                  style={{ minHeight: 44, justifyContent: 'center', alignSelf: 'flex-start' }}>
                  <Text style={{ fontSize: fs(13), fontWeight: '700', color: C.accent }}>{t('detail.translate')} ↗</Text>
                </Pressable>
              ) : null}
            </View>
          ))}
        </ScrollView>
        {/* Yorum başkaları içindir: sunucu bağlı değilken kutu gösterilmez */}
        {backend === 'supabase' && (
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, padding: 12, borderTopWidth: 1, borderTopColor: C.border }}>
            <TextInput value={draft} onChangeText={setDraft} placeholder={t('detail.write')} accessibilityLabel={t('detail.write')} placeholderTextColor={C.muted} maxLength={500} onSubmitEditing={send} returnKeyType="send"
              style={{ flex: 1, minWidth: 0, minHeight: 48, borderWidth: 1, borderColor: C.borderStrong, borderRadius: 24, paddingHorizontal: 16, paddingVertical: 8, fontSize: inputFs(), color: C.ink, textAlign: textDir(rtl).textAlign }} />
            <IconBtn name="send" label={pick(L.send, lang)} size={48} tint={C.accent} color={C.onAccent} onPress={send} />
          </View>
        )}
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}
