// Web'de onay ve bilgi penceresi (telefonda yerel Alert kullanılır; services/dialog). Kökte bir kez durur.
import { useEffect, useState } from 'react';
import { Modal, Pressable, Text, View } from 'react-native';

import { InkPressable } from './ink';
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
      <Pressable onPress={close} style={{ flex: 1, backgroundColor: 'rgba(0,0,0,0.45)', alignItems: 'center', justifyContent: 'center', padding: 24 }}>
        <InkPressable onPress={() => undefined} accessibilityRole="alert" line={C.line}
          style={{ width: '100%', maxWidth: 380, borderRadius: 22, backgroundColor: C.card, padding: 20, gap: 12, cursor: 'auto' }}>
          <Text style={[hs(18), { color: C.ink }]}>{d.title}</Text>
          {d.message ? <Text style={{ fontSize: fs(15), lineHeight: fs(22), color: C.ink2 }}>{d.message}</Text> : null}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10, marginTop: 6 }}>
            {d.buttons.map((b, i) => {
              const main = b.style !== 'cancel' || d.buttons.length === 1;
              return (
                <InkPressable key={i} onPress={() => { close(); b.onPress?.(); }} accessibilityRole="button" line={main ? undefined : C.line}
                  style={({ pressed }) => ({ flexGrow: 1, flexBasis: 120, minHeight: 50, paddingHorizontal: 16, paddingVertical: 8, borderRadius: 24, alignItems: 'center', justifyContent: 'center', backgroundColor: b.style === 'destructive' ? C.closed : main ? C.accent : C.card, opacity: pressed ? 0.8 : 1 })}>
                  <Text style={[hs(15.5), { textAlign: 'center', color: b.style === 'destructive' ? C.onStatus : main ? C.onAccent : C.ink }]}>{b.text}</Text>
                </InkPressable>
              );
            })}
          </View>
        </InkPressable>
      </Pressable>
    </Modal>
  );
}
