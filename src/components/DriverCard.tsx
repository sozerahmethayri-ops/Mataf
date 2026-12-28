// Şoföre ya da görevliye gösterilen kart: Arapça, Urduca ve İngilizce rica; yerin adı büyük yazıyla, Arapçası varsa en
// büyük. Otelim ve Ulaşım ekranları açar. Gösterirken ekran kararmaz.
import { Modal, ScrollView, Text } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { C, fs } from '@/constants/theme';
import { useI18n } from '@/i18n';
import { coords } from '@/i18n/format';
import { useAwake } from '@/services/useAwake';
import { PaperView } from './ink';
import { Btn } from './ui';

const ASK = {
  hotel: { ar: 'من فضلك، أوصلني إلى هذا الفندق', ur: 'براہ کرم مجھے اس ہوٹل لے چلیں', en: 'Please take me to this hotel' },
  place: { ar: 'من فضلك، أوصلني إلى هنا', ur: 'براہ کرم مجھے یہاں لے چلیں', en: 'Please take me here' },
};
type Props = {
  kind: keyof typeof ASK;
  name: string;
  /** Yerin Arapça adı */
  local?: string;
  /** Adres, şehir, oda gibi ek satırlar */
  lines?: (string | undefined)[];
  phone?: string;
  at: { lat: number; lng: number };
  onClose: () => void;
};

export function DriverCard({ visible, ...p }: Props & { visible: boolean }) {
  return (
    <Modal visible={visible} animationType="slide" onRequestClose={p.onClose} supportedOrientations={['portrait', 'landscape']}>
      {visible && <Body {...p} />}
    </Modal>
  );
}

function Body({ kind, name, local, lines = [], phone, at, onClose }: Props) {
  useAwake();
  const { t } = useI18n();
  const ask = ASK[kind];
  const center = { textAlign: 'center' } as const;
  const rtl = { textAlign: 'center', writingDirection: 'rtl' } as const;
  return (
    <PaperView>
    <SafeAreaView style={{ flex: 1 }}>
      <ScrollView contentContainerStyle={{ padding: 24, gap: 16, flexGrow: 1, justifyContent: 'center' }}>
        <Text style={{ fontSize: fs(24), color: C.ink2, ...rtl }}>{ask.ar}</Text>
        <Text style={{ fontSize: fs(20), color: C.ink2, ...rtl }}>{ask.ur}</Text>
        <Text style={{ fontSize: fs(18), color: C.ink2, ...center }}>{ask.en}</Text>
        {local ? <Text style={{ fontSize: fs(38), fontWeight: '800', color: C.ink, ...rtl }}>{local}</Text> : null}
        {name && name !== local ? <Text style={{ fontSize: fs(local ? 26 : 34), fontWeight: '800', color: C.ink, ...center }}>{name}</Text> : null}
        {lines.filter(Boolean).map((x) => <Text key={x} style={{ fontSize: fs(19), color: C.ink, ...center }}>{x}</Text>)}
        {phone ? <Text style={{ fontSize: fs(22), fontWeight: '700', color: C.ink, ...center }}>☎ {phone}</Text> : null}
        <Text style={{ fontSize: fs(15), color: C.muted, ...center }}>{coords(at)}</Text>
        <Btn title={t('common.close')} kind="secondary" onPress={onClose} />
      </ScrollView>
    </SafeAreaView>
    </PaperView>
  );
}
