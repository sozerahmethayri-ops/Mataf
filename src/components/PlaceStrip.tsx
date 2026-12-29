// Ana sayfanın üstünde, vakitlerin yeriyle ilgili soru: bir satır yazı, ana düğme ve ikinci seçenek (0.30.0).
// `PlaceOutdated`: yer elle seçildikten sonra telefon başka saat dilimine geçtiyse sorar. Vakitlerin ve ezan bildiriminin
// yeri ayrı seçilebilir; umrede bildirimi "Mekke"ye alan eve dönünce ezanı Mekke'ye göre duymasın (Ramazan'da erken iftar).
import { useEffect } from 'react';
import { Text, View } from 'react-native';

import { Icon, type IconName } from './Icon';
import { InkPressable } from './ink';
import { C, fs, hs } from '@/constants/theme';
import { pick } from '@/i18n';
import type { Lang } from '@/i18n/strings';
import { NOTIF_KEY, changeNotif, notificationsSupported } from '@/services/adhanNotify';
import { DEFAULT_NOTIF } from '@/services/adhanPlan';
import { placeOutdated } from '@/services/cities';
import { deviceZone } from '@/services/country';
import { PLACES } from '@/services/prayer';
import { usePhoneZone, useSavedPlace, type PlaceId } from '@/services/prayerPlace';
import { usePersisted } from '@/services/usePersisted';

const L = {
  times: { tr: 'Saat diliminiz değişti. Vakitler hâlâ {p} için.', en: 'Your time zone has changed. Times are still for {p}.', ar: 'تغيّرت منطقتك الزمنية. المواقيت ما زالت على توقيت {p}.' },
  adhan: { tr: 'Saat diliminiz değişti. Ezan bildirimleri hâlâ {p} için.', en: 'Your time zone has changed. Adhan notifications are still for {p}.', ar: 'تغيّرت منطقتك الزمنية. إشعارات الأذان ما زالت على توقيت {p}.' },
  toHere: { tr: 'Konumuma geç', en: 'Use my location', ar: 'استخدم موقعي' },
  keep: { tr: 'Böyle kalsın', en: 'Keep as it is', ar: 'اتركها كما هي' },
  makkah: { tr: 'Mekke', en: 'Makkah', ar: 'مكة' },
  madinah: { tr: 'Medine', en: 'Madinah', ar: 'المدينة' },
};

const btn = { maxWidth: '100%', minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 16, paddingVertical: 6, borderRadius: 22 } as const;
type Action = { label: string; onPress: () => void; icon?: IconName; disabled?: boolean };

export function PlaceStrip({ text, main, other }: { text: string; main: Action; other: Action }) {
  return (
    <View style={{ gap: 8 }}>
      <Text style={{ fontSize: fs(13.5), fontWeight: '600', color: C.ink2 }}>{text}</Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        <InkPressable onPress={main.onPress} disabled={main.disabled} accessibilityRole="button" style={{ ...btn, backgroundColor: C.fill }}>
          {main.icon && <Icon name={main.icon} size={15} color={C.onAccent} />}
          <Text style={{ ...hs(14.5), flexShrink: 1, color: C.onAccent }}>{main.label}</Text>
        </InkPressable>
        <InkPressable onPress={other.onPress} accessibilityRole="button" line={C.line} style={{ ...btn, backgroundColor: C.card }}>
          {other.icon && <Icon name={other.icon} size={15} color={C.accent} />}
          <Text style={{ ...hs(14.5), flexShrink: 1, color: C.ink }}>{other.label}</Text>
        </InkPressable>
      </View>
    </View>
  );
}

export function PlaceOutdated({ lang }: { lang: Lang }) {
  const { place, city, zone, ready, setPlace, keepPlace } = useSavedPlace();
  const [notif, setNotif, notifReady] = usePersisted(NOTIF_KEY, DEFAULT_NOTIF);
  const phone = usePhoneZone();
  const adhanPlace: PlaceId = notif.place === 'here' ? 'auto' : notif.place;
  const old = (p: PlaceId, since?: string) => p !== 'auto' && placeOutdated(since, (p === 'city' && city ? city : PLACES.makkah).tz, phone);
  const times = ready && old(place, zone);
  const adhan = notificationsSupported && notifReady && notif.enabled && old(adhanPlace, notif.zone);

  // 0.30.0'dan önce seçilen yerin saat dilimi kayıtlı değil: şimdiki yazılır, sonraki yolculukta sorulabilsin
  const seedPlace = ready && place !== 'auto' && !zone;
  const seedNotif = notifReady && adhanPlace !== 'auto' && !notif.zone;
  useEffect(() => { if (seedPlace) keepPlace(); }, [seedPlace, keepPlace]);
  useEffect(() => { if (seedNotif) setNotif({ zone: deviceZone() }); }, [seedNotif, setNotif]);

  if (!times && !adhan) return null;
  const at = times ? place : adhanPlace;
  const name = at === 'city' && city ? city.name[lang] : pick(at === 'madinah' ? L.madinah : L.makkah, lang);
  const toHere = () => {
    if (times) setPlace('auto');
    if (adhan) changeNotif({ place: 'here', zone: phone }, lang, { ask: false }).catch(() => undefined);
  };
  const keep = () => {
    if (times) keepPlace();
    if (adhan) setNotif({ zone: phone });
  };
  return (
    <PlaceStrip text={pick(times ? L.times : L.adhan, lang).replace('{p}', name)}
      main={{ label: pick(L.toHere, lang), icon: 'locate', onPress: toHere }} other={{ label: pick(L.keep, lang), onPress: keep }} />
  );
}
