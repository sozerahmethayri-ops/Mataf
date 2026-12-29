// Temel Arapça ifadeler: büyük yazı, okunuş ve anlam. "Göster" tam ekran açar (karşınızdakine gösterin),
// "Dinlet" cihazın Arapça sesiyle okur (kayıt değil; bazı telefonlarda Arapça ses paketi gerekir).
import { useState } from 'react';
import { Modal, Pressable, ScrollView, Text, View } from 'react-native';

import { Icon, type IconName } from '@/components/Icon';
import { InkPressable, InkView, PaperView } from '@/components/ink';
import { Header, Screen, SectionTitle, T } from '@/components/ui';
import { VoiceNote } from '@/components/VoiceNote';
import { C, fs, fsAr, hs } from '@/constants/theme';
import { PHRASES, type Phrase } from '@/data/phrases';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { useSpeech } from '@/services/useSpeech';

const L = {
  title: { tr: 'Arapça ifadeler', en: 'Arabic phrases', ar: 'عبارات عربية' },
  sub: { tr: 'Karşınızdakine gösterin ya da dinletin', en: 'Show them or play them aloud', ar: 'اعرضها أو استمع إليها' },
  show: { tr: 'Göster', en: 'Show', ar: 'اعرض' },
  play: { tr: 'Dinlet', en: 'Play', ar: 'استمع' },
  stop: { tr: 'Durdur', en: 'Stop', ar: 'إيقاف' },
  close: { tr: 'Kapatmak için dokunun', en: 'Tap to close', ar: 'اضغط للإغلاق' },
  note: { tr: 'Ses telefonunuzun Arapça sesidir. Ses çıkmazsa telefonun ayarlarından Arapça ses paketini indirin.', en: 'The voice is your phone’s Arabic voice. If nothing plays, download the Arabic voice in your phone settings.', ar: 'الصوت هو صوت هاتفك العربي. إن لم يعمل فنزّل حزمة الصوت العربية من إعدادات الهاتف.' },
} satisfies Record<string, ML>;

export default function Arapca() {
  const { lang } = useI18n();
  const [show, setShow] = useState<Phrase | null>(null);
  return (
    <Screen>
      <Header back title={pick(L.title, lang)} subtitle={pick(L.sub, lang)} />
      {PHRASES.map((g) => (
        <View key={g.id} style={{ gap: 8 }}>
          <SectionTitle>{pick(g.title, lang)}</SectionTitle>
          {g.items.map((p) => <PhraseCard key={p.id} p={p} onShow={() => setShow(p)} />)}
        </View>
      ))}
      <Text style={T.muted}>{pick(L.note, lang)}</Text>
      <Modal visible={!!show} animationType="fade" onRequestClose={() => setShow(null)}>
        <PaperView>
          <ScrollView contentContainerStyle={{ flexGrow: 1 }}>
            <Pressable onPress={() => setShow(null)} accessibilityRole="button" accessibilityLabel={pick(L.close, lang)}
              style={{ flex: 1, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 24, paddingVertical: 48, gap: 24 }}>
              <Text style={{ fontSize: fsAr(46), lineHeight: fsAr(74), color: C.ink, textAlign: 'center', writingDirection: 'rtl' }}>{show?.ar}</Text>
              {lang !== 'ar' && show ? <Text style={{ fontSize: fs(19), color: C.ink2, textAlign: 'center' }}>{pick(show.mean, lang)}</Text> : null}
              <Text style={T.muted}>{pick(L.close, lang)}</Text>
            </Pressable>
          </ScrollView>
        </PaperView>
      </Modal>
    </Screen>
  );
}

function PhraseCard({ p, onShow }: { p: Phrase; onShow: () => void }) {
  const { lang } = useI18n();
  const { playing, failed, toggle } = useSpeech();
  return (
    <InkView style={{ borderWidth: 1, borderColor: C.border, borderRadius: 18, padding: 14, gap: 6 }}>
      <Text style={[T.arabic, { fontSize: fsAr(26), lineHeight: fsAr(42) }]}>{p.ar}</Text>
      {lang !== 'ar' && <Text style={{ fontSize: fs(15), fontStyle: 'italic', color: C.ink2 }}>{p[lang]}</Text>}
      {lang !== 'ar' && <Text style={T.body}>{pick(p.mean, lang)}</Text>}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 2 }}>
        <Small icon="text" label={pick(L.show, lang)} onPress={onShow} />
        <Small icon={playing ? 'stop' : 'speaker'} label={pick(playing ? L.stop : L.play, lang)} onPress={() => toggle([{ kind: 'speak', text: p.ar, lang: 'ar', rate: 0.85 }])} />
      </View>
      {failed && <VoiceNote />}
    </InkView>
  );
}

function Small({ icon, label, onPress }: { icon: IconName; label: string; onPress: () => void }) {
  return (
    <InkPressable onPress={onPress} accessibilityRole="button"
      style={({ pressed }) => ({ minHeight: 44, paddingHorizontal: 14, borderRadius: 22, backgroundColor: C.surface, flexDirection: 'row', alignItems: 'center', gap: 6, opacity: pressed ? 0.7 : 1 })}>
      <Icon name={icon} size={16} color={C.accent} />
      <Text style={{ ...hs(14.5), color: C.ink }}>{label}</Text>
    </InkPressable>
  );
}
