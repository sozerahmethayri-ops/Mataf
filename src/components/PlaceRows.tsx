// Mekke ve Medine rehberlerinin yer satırları (data/cityGuides): adı, bir cümlesi, Harem'e uzaklığı. Dokununca uygulamanın içinde
// açılır: kapı ekranı, yapının hikâyesi, harita ya da yol tarifi.
import { router } from 'expo-router';

import { C } from '@/constants/theme';
import type { PlaceItem } from '@/data/cityGuides';
import { LANDMARKS } from '@/data/landmarks';
import { ANCHORS, type City } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { goTo } from '@/services/directions';
import { useCoarseLocation } from '@/services/location';
import { meters } from '@/services/transport';
import { Icon } from './Icon';
import { ListRow } from './ui';

const FAR = { tr: 'Harem’e ≈ {d}', en: '≈ {d} from the Haram', ar: 'يبعد ≈ {d} عن الحرم' };

export function PlaceRows({ city, items }: { city: City; items: PlaceItem[] }) {
  const { lang } = useI18n();
  const { fix } = useCoarseLocation(false);
  const open = (x: PlaceItem) => {
    if (x.gate) router.push({ pathname: '/kapi/[id]', params: { id: x.gate } });
    else if (x.landmark) router.push({ pathname: '/yapi/[id]', params: { id: x.landmark } });
    else if (x.at) goTo({ ...x.at, name: pick(x.title, lang), local: x.title.ar }, fix);
    else if (x.to) router.push(x.to);
  };
  return items.map((x) => {
    const at = x.at ?? LANDMARKS.find((l) => l.id === x.landmark);
    const far = at ? `\n${pick(FAR, lang).replace('{d}', distance(meters(ANCHORS[city], at), lang))}` : '';
    const opens = !!(x.gate || x.landmark || x.at || x.to);
    return (
      <ListRow key={x.title.tr} title={pick(x.title, lang)} subtitle={pick(x.sub, lang) + far} onPress={opens ? () => open(x) : undefined}
        left={<Icon name={x.icon} size={24} color={C.accent} />} right={opens ? <Icon name={x.at ? 'nav' : 'chevron'} size={16} color={C.muted} /> : undefined} />
    );
  });
}
