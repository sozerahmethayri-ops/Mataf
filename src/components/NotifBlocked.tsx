// Bildirim açık seçilmiş ama telefonun izni kapalıysa ezan sessizce gelmez (yeni telefon, kayıtların yedekten dönmesi,
// Android'in uzun süre açılmayan uygulamadan izni geri alması). Önceden yalnız Ezan bildirimleri ekranı söylüyordu; ana
// sayfada, konum izni düğmesi gibi görselin üstünde çıkar: küçük ekranda ve büyük yazıda da kaydırmadan görünür (0.30.0).
// İzin gelince plan hemen kurulur ve satır kalkar.
import { useFocusEffect } from 'expo-router';
import { useCallback, useRef, useState } from 'react';
import { AppState, Pressable, Text, View } from 'react-native';

import { Icon } from './Icon';
import { InkView } from './ink';
import { C, fs, hs } from '@/constants/theme';
import { pick } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { notifBlocked, refreshSchedule, unblockNotif } from '@/services/adhanNotify';
import { usePersisted } from '@/services/usePersisted';

const L = {
  blocked: { tr: 'Telefon bildirimlere izin vermiyor, ezan haber verilemiyor', en: 'The phone is blocking notifications, so the adhan cannot be announced', ar: 'الهاتف يمنع الإشعارات، فلا يمكن التنبيه إلى الأذان' },
  allow: { tr: 'İzin ver', en: 'Allow', ar: 'السماح' },
  hide: { tr: 'Gizle', en: 'Hide', ar: 'إخفاء' },
};

export function NotifBlocked({ lang }: { lang: Lang }) {
  const [blocked, setBlocked] = useState(false);
  // Bildirimi telefondan bilerek kapatan gizler; izin yeniden verilirse sıfırlanır
  const [hide, setHide, ready] = usePersisted('adhan:blockedHint', { hidden: false });
  const was = useRef(false);

  useFocusEffect(useCallback(() => {
    const check = async () => {
      const now = await notifBlocked();
      if (was.current && !now) void refreshSchedule(lang);
      was.current = now;
      setBlocked(now);
      if (!now && hide.hidden) setHide({ hidden: false });
    };
    check().catch(() => undefined);
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') check().catch(() => undefined); });
    return () => sub.remove();
  }, [lang, hide.hidden, setHide]));

  const allow = () => {
    unblockNotif(lang).then((r) => {
      if (r.reason === 'permission') return;
      was.current = false;
      setBlocked(false);
    }).catch(() => undefined);
  };

  if (!blocked || !ready || hide.hidden) return null;
  return (
    <InkView style={{ flexDirection: 'row', alignItems: 'center', paddingStart: 14, paddingEnd: 4, borderRadius: 16, backgroundColor: C.limitedTint }}>
      <Pressable onPress={allow} accessibilityRole="button" style={{ flex: 1, minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10 }}>
        <Icon name="bell" size={20} color={C.limited} />
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={{ fontSize: fs(13.5), fontWeight: '600', color: C.ink }}>{pick(L.blocked, lang)}</Text>
          <Text style={{ ...hs(14.5), color: C.limited }}>{pick(L.allow, lang)} ›</Text>
        </View>
      </Pressable>
      <Pressable onPress={() => setHide({ hidden: true })} accessibilityRole="button" accessibilityLabel={pick(L.hide, lang)} style={{ width: 44, minHeight: 44, alignItems: 'center', justifyContent: 'center' }}>
        <Icon name="close" size={16} color={C.ink} />
      </Pressable>
    </InkView>
  );
}
