// Kendi ekranından açılan hatırlatma (hac günleri, hatim, sahur): ezan bildirimleri kapalı olsa da çalışır. Telefon izin
// vermezse ya da yer bilinmiyorsa söyler ve anahtar kapanır. Web'de bildirim yok, hiçbir şey çizilmez.
import { useState } from 'react';
import { Text, View } from 'react-native';

import { C } from '@/constants/theme';
import { pick, useI18n } from '@/i18n';
import { NOTIF_KEY, changeNotif, notificationsSupported } from '@/services/adhanNotify';
import { DEFAULT_NOTIF, type NotifPrefs } from '@/services/adhanPlan';
import { usePersisted } from '@/services/usePersisted';
import { Icon } from './Icon';
import { Card, T, ToggleRow } from './ui';

const L = {
  permission: { tr: 'Bildirim izni verilmedi; telefon ayarlarından açabilirsiniz.', en: 'Notification permission was not granted; you can turn it on in the phone settings.', ar: 'لم يُمنح إذن الإشعارات؛ يمكنك تفعيله من إعدادات الهاتف.' },
  location: { tr: 'Yeriniz bilinmediği için kurulamadı. Ana sayfadan şehrinizi seçin ya da konuma izin verin.', en: 'Could not be set because your place is unknown. Choose your city on the home screen or allow location.', ar: 'تعذّر الضبط لأن مكانك غير معروف. اختر مدينتك من الصفحة الرئيسية أو اسمح بالموقع.' },
};

export function ReminderToggle({ id, title, sub, card }: { id: 'hajj' | 'quran' | 'sahur'; title: string; sub: string; card?: boolean }) {
  const { lang } = useI18n();
  const [prefs] = usePersisted<NotifPrefs>(NOTIF_KEY, DEFAULT_NOTIF);
  const [fail, setFail] = useState<keyof typeof L | null>(null);
  if (!notificationsSupported) return null;
  const change = async (v: boolean) => {
    setFail(null);
    const r = await changeNotif({ [id]: v }, lang, { ask: v }).catch(() => null);
    if (!v || (r?.reason !== 'permission' && r?.reason !== 'location')) return;
    setFail(r.reason);
    changeNotif({ [id]: false }, lang, { ask: false }).catch(() => undefined);
  };
  const Box = card ? Card : View;
  return (
    <Box style={{ gap: 6 }}>
      <ToggleRow title={title} sub={sub} value={prefs[id]} onChange={change} left={<Icon name="bell" size={20} color={C.accent} />} />
      {fail && <Text style={[T.muted, { color: C.limited }]}>{pick(L[fail], lang)}</Text>}
    </Box>
  );
}
