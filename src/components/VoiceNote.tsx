// "Dinle" okuyamayınca nedeni ve çaresi. Android'de dokununca sistemin ses ayarları açılır (Arapça ses oradan iner).
import { Linking, Platform, Text } from 'react-native';

import { C, fs } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { InkPressable } from './ink';
import { Icon } from './Icon';

const L = {
  net: { tr: 'Ses kaydı açılamadı. İnternete bağlanıp yeniden dokunun.', en: 'The recording could not be played. Connect to the internet and tap again.', ar: 'تعذّر تشغيل التسجيل. اتصل بالإنترنت ثم اضغط مجددًا.' },
  voice: { tr: 'Telefonda Arapça ses yok. Dokunup ses ayarlarından Arapçayı indirin.', en: 'Your phone has no Arabic voice. Tap to open the voice settings and download Arabic.', ar: 'لا يوجد صوت عربي على الهاتف. اضغط لفتح إعدادات الصوت ونزّل العربية.' },
  web: { tr: 'Cihazın Arapça sesi açılamadı. Yeniden dokunun.', en: 'The device’s Arabic voice did not start. Tap again.', ar: 'لم يبدأ الصوت العربي للجهاز. اضغط مجددًا.' },
} satisfies Record<string, ML>;

/** `recorded`: okunan, internetten gelen kâri kaydıydı */
export function VoiceNote({ recorded }: { recorded?: boolean }) {
  const { lang } = useI18n();
  const text = { fontSize: fs(13), lineHeight: fs(19), color: C.limited, fontWeight: '600' } as const;
  if (recorded || Platform.OS !== 'android') return <Text accessibilityLiveRegion="polite" style={text}>{pick(recorded ? L.net : L.web, lang)}</Text>;
  return (
    <InkPressable onPress={() => { Linking.sendIntent('com.android.settings.TTS_SETTINGS').catch(() => Linking.openSettings()).catch(() => undefined); }} accessibilityRole="button"
      style={{ minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8, borderRadius: 12, paddingHorizontal: 12, paddingVertical: 8, backgroundColor: C.limitedTint }}>
      <Icon name="settings" size={16} color={C.limited} />
      <Text accessibilityLiveRegion="polite" style={[text, { flex: 1 }]}>{pick(L.voice, lang)}</Text>
    </InkPressable>
  );
}
