import { Text, View } from 'react-native';

import { C, fs, fsAr, hs } from '@/constants/theme';
import { refText } from '@/data/refs';
import type { DuaText } from '@/data/tawaf';
import { pick, useI18n } from '@/i18n';
import { count } from '@/i18n/format';
import { reading } from '@/i18n/reading';
import { shareText } from '@/services/share';
import { useSpeech } from '@/services/useSpeech';
import { duaSpeech } from '@/services/voice';
import { InkPressable, InkView } from './ink';
import { Icon } from './Icon';
import { IconBtn, T } from './ui';
import { VoiceNote } from './VoiceNote';

const L = {
  listen: { tr: 'Dinle', en: 'Listen', ar: 'استمع' },
  stop: { tr: 'Durdur', en: 'Stop', ar: 'إيقاف' },
  reciter: { tr: 'Kâri: Mişârî Alafasy', en: 'Reciter: Mishary Alafasy', ar: 'القارئ: مشاري العفاسي' },
  tts: { tr: 'Cihaz sesi (tilavet değildir)', en: 'Device voice (not a recitation)', ar: 'صوت الجهاز (ليس تلاوة)' },
};

/** Arapça metin, okunuş, anlam ve kaynakla tek dua; sesli dinleme ve paylaşma. */
export function DuaBlock({ d, tint = C.accentSoft, compact, right }: { d: DuaText; tint?: string; compact?: boolean; right?: React.ReactNode }) {
  const { t, lang } = useI18n();
  const { playing, failed, toggle } = useSpeech();
  const meaning = pick(d.mean, lang);
  const source = refText(d.ref, lang);
  const latin = reading(d.tr, lang);
  const when = [d.when ? pick(d.when, lang) : '', d.count ? count(d.count, 'time', lang) : ''].filter(Boolean).join(' · ');
  const fg = playing ? C.onAccent : C.accent;
  return (
    <InkView style={{ backgroundColor: tint, borderRadius: 16, padding: compact ? 12 : 14, gap: 8 }}>
      {when ? <Text style={[T.small, { color: C.accent, fontWeight: '700' }]}>{when}</Text> : null}
      <Text style={[T.arabic, compact && { fontSize: fsAr(22), lineHeight: fsAr(40) }]}>{d.ar}</Text>
      {latin ? <Text style={{ fontSize: fs(14), fontStyle: 'italic', color: C.ink2, lineHeight: fs(20) }}>{latin}</Text> : null}
      {meaning ? <Text style={T.body}>{meaning}</Text> : null}
      <Text style={T.small}>{source}</Text>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <InkPressable onPress={() => toggle(duaSpeech(d))} accessibilityRole="button" accessibilityLabel={pick(playing ? L.stop : L.listen, lang)}
          style={{ flexDirection: 'row', alignItems: 'center', gap: 6, minHeight: 44, paddingHorizontal: 14, borderRadius: 22, backgroundColor: playing ? C.accent : C.bg }}>
          <Icon name={playing ? 'stop' : 'play'} size={14} color={fg} fill={fg} />
          <Text style={{ ...hs(14), color: fg }}>{pick(playing ? L.stop : L.listen, lang)}</Text>
        </InkPressable>
        <Text style={[T.small, { flex: 1 }]}>{pick(d.quran ? L.reciter : L.tts, lang)}</Text>
        {right}
        <IconBtn name="share" label={t('common.share')} tint={C.bg} color={C.ink2}
          onPress={() => shareText(t, [d.ar, latin, meaning, `(${source})`].filter(Boolean).join('\n\n'))} />
      </View>
      {failed && <VoiceNote recorded={!!d.quran} />}
    </InkView>
  );
}
