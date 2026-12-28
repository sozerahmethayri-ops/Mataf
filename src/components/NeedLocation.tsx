// Konum yokken gösterilen kart: izin kapalıysa neden gerektiği ve "Konuma izin ver" düğmesi, izin varsa bekleme satırı.
// Önceden ekranların çoğu izin verilmeyince sonsuza dek "konum bekleniyor" diyordu (0.28.0).
import { ActivityIndicator, Text, View } from 'react-native';

import { C } from '@/constants/theme';
import { useI18n } from '@/i18n';
import { askLocation } from '@/services/askLocation';
import { Btn, Card, T } from './ui';

/** `why`: konumun bu ekranda ne işe yaradığı (bir cümle) */
export function NeedLocation({ denied, why }: { denied: boolean; why?: string }) {
  const { t, lang } = useI18n();
  if (!denied) {
    return (
      <View style={{ flexDirection: 'row', gap: 10, alignItems: 'center', minHeight: 44 }}>
        <ActivityIndicator color={C.muted} />
        <Text style={[T.muted, { flex: 1 }]}>{t('loc.wait')}</Text>
      </View>
    );
  }
  return (
    <Card tint={C.limitedTint}>
      <Text style={T.body}>{t('loc.denied')}{why ? ` ${why}` : ''}</Text>
      <Btn title={t('loc.allow')} icon="locate" onPress={() => { askLocation(t, lang).catch(() => undefined); }} />
    </Card>
  );
}
