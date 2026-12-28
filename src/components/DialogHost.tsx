// Web'de onay ve bilgi penceresi (telefonda yerel Alert kullanılır; services/dialog). Kökte bir kez durur.
import { useEffect, useState } from 'react';
import { Modal, Pressable, Text, View } from 'react-native';

import { C, fs } from '@/constants/theme';
import { setDialogHost, type DialogRequest } from '@/services/dialog';

export function DialogHost() {
  const [d, setD] = useState<DialogRequest | null>(null);
  useEffect(() => {
    setDialogHost(setD);
    return () => setDialogHost(null);
  }, []);
  if (!d) return null;
  const close = () => setD(null);
  return (
    <Modal visible transparent animationType="fade" onRequestClose={close}>
      <Pressable onPress={close} style={{ flex: 1, backgroundColor: 'rgba(0,0,0,0.45)', alignItems: 'center', justifyContent: 'center', padding: 24 }}>
        <Pressable onPress={() => undefined} accessibilityRole="alert"
          style={{ width: '100%', maxWidth: 380, borderRadius: 22, backgroundColor: C.bg, padding: 20, gap: 12, cursor: 'auto' }}>
          <Text style={{ fontSize: fs(18), fontWeight: '700', color: C.ink }}>{d.title}</Text>
          {d.message ? <Text style={{ fontSize: fs(15), lineHeight: fs(22), color: C.ink2 }}>{d.message}</Text> : null}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10, marginTop: 6 }}>
            {d.buttons.map((b, i) => {
              const main = b.style !== 'cancel' || d.buttons.length === 1;
              return (
                <Pressable key={i} onPress={() => { close(); b.onPress?.(); }} accessibilityRole="button"
                  style={({ pressed }) => ({ flexGrow: 1, flexBasis: 120, minHeight: 48, paddingHorizontal: 16, paddingVertical: 10, borderRadius: 24, alignItems: 'center', justifyContent: 'center', backgroundColor: b.style === 'destructive' ? C.closed : main ? C.accent : C.bg, borderWidth: main ? 0 : 1.5, borderColor: C.borderStrong, opacity: pressed ? 0.8 : 1 })}>
                  <Text style={{ fontSize: fs(15), fontWeight: '700', textAlign: 'center', color: b.style === 'destructive' ? C.onStatus : main ? C.onAccent : C.ink }}>{b.text}</Text>
                </Pressable>
              );
            })}
          </View>
        </Pressable>
      </Pressable>
    </Modal>
  );
}
