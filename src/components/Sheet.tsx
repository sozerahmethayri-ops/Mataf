// Alttan açılan pencere (Kur'an'da "Git", "Görünüm" ve ayraç): dışına dokununca, çarpıyla ya da geri tuşuyla kapanır.
// Android'de pencere ekranın kenarına kadar çizilir: altı gezinme çubuğunun altında kalmasın diye güvenli alan eklenir.
// Klavye açılınca pencere küçülmez; altta yazı yazılırken (`typing`) pencere üste alınır, yazılan yer görünür kalır.
import type { ReactNode } from 'react';
import { Modal, Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { InkRule, InkView } from './ink';
import { IconBtn, T } from '@/components/ui';
import { C } from '@/constants/theme';
import { useI18n } from '@/i18n';

export function Sheet({ visible, title, onClose, tall, typing, children }: {
  visible: boolean; title: string; onClose: () => void;
  /** Uzun liste: ekranın çoğunu kaplar */
  tall?: boolean;
  typing?: boolean;
  children: ReactNode;
}) {
  const { t } = useI18n();
  const insets = useSafeAreaInsets();
  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onClose}>
      <View style={{ flex: 1, justifyContent: typing ? 'flex-start' : 'flex-end', paddingTop: insets.top + 8 }}>
        <Pressable onPress={onClose} accessibilityRole="button" accessibilityLabel={t('common.close')} style={[StyleSheet.absoluteFill, { backgroundColor: 'rgba(0,0,0,0.4)' }]} />
        <InkView line={C.line} style={[
          { maxHeight: '92%', height: tall ? '84%' : undefined, gap: 12, paddingTop: 8, paddingHorizontal: 16, backgroundColor: C.bg },
          typing ? { marginHorizontal: 8, borderRadius: 22, paddingBottom: 16 } : { borderTopStartRadius: 22, borderTopEndRadius: 22, paddingBottom: Math.max(insets.bottom, 16) },
        ]}>
          <View>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Text style={[T.h2, { flex: 1 }]} accessibilityRole="header">{title}</Text>
              <IconBtn name="close" label={t('common.close')} tint="transparent" color={C.muted} onPress={onClose} />
            </View>
            <InkRule />
          </View>
          {children}
        </InkView>
      </View>
    </Modal>
  );
}
