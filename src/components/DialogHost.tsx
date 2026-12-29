// Onay ve bilgi penceresi (services/dialog): Android'de ve web'de kökte bir kez durur.
import { useEffect, useState } from 'react';
import { Modal, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { InkPressable, InkView } from './ink';
import { C, fs, hs } from '@/constants/theme';
import { setDialogHost, type DialogRequest } from '@/services/dialog';

export function DialogHost() {
  const [d, setD] = useState<DialogRequest | null>(null);
  useEffect(() => {
    setDialogHost(setD);
    return () => setDialogHost(null);
  }, []);
  return d ? <DialogCard d={d} close={() => setD(null)} /> : null;
}

/** Her açılışta yeniden kurulur: bu dosya ekranların dışında durur, renkler açıldığı andaki temadan okunsun */
function DialogCard({ d, close }: { d: DialogRequest; close: () => void }) {
  return (
    <Modal visible transparent animationType="fade" onRequestClose={close}>
      <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', padding: 24 }}>
        {/* Dışına dokununca kapanır; ekran okuyucu düğmeleri kullanır */}
        <Pressable onPress={close} focusable={false} aria-hidden style={[StyleSheet.absoluteFill, { backgroundColor: 'rgba(0,0,0,0.45)' }]} />
        <InkView accessibilityRole="alert" line={C.line}
          style={{ width: '100%', maxWidth: 380, maxHeight: '100%', borderRadius: 22, backgroundColor: C.card, padding: 20, gap: 12 }}>
          <Text accessibilityRole="header" style={[hs(18), { color: C.ink }]}>{d.title}</Text>
          {d.message ? (
            <ScrollView style={{ flexGrow: 0, flexShrink: 1 }}>
              <Text style={{ fontSize: fs(15), lineHeight: fs(22), color: C.ink2 }}>{d.message}</Text>
            </ScrollView>
          ) : null}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10, marginTop: 6 }}>
            {d.buttons.map((b, i) => {
              const main = b.style !== 'cancel' || d.buttons.length === 1;
              return (
                <InkPressable key={i} onPress={() => { close(); b.onPress?.(); }} accessibilityRole="button" line={main ? undefined : C.line}
                  style={({ pressed }) => ({ flexGrow: 1, flexBasis: 120, minHeight: 50, paddingHorizontal: 16, paddingVertical: 8, borderRadius: 24, alignItems: 'center', justifyContent: 'center', backgroundColor: b.style === 'destructive' ? C.alarm : main ? C.fill : C.card, opacity: pressed ? 0.8 : 1 })}>
                  <Text style={[hs(15.5), { textAlign: 'center', color: b.style === 'destructive' ? C.onAlarm : main ? C.onAccent : C.ink }]}>{b.text}</Text>
                </InkPressable>
              );
            })}
          </View>
        </InkView>
      </View>
    </Modal>
  );
}
