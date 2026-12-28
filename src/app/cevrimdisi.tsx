// Çevrimdışı paket: Kur'an + meal, dua sesleri ve Mekke/Medine haritası telefona indirilir. İndirme ekrandan bağımsız
// sürer (services/offlineJob). Web'de paket yok; uygulamanın kendisi internetsiz açılır (public/sw.js).
import { useState, type ReactNode } from 'react';
import { Pressable, Text, View } from 'react-native';

import { Icon, type IconName } from '@/components/Icon';
import { Btn, Card, Header, IconBtn, Screen, T } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { TRANSLIT } from '@/data/quranEditions';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { dateText, num, percent } from '@/i18n/format';
import type { Lang } from '@/i18n/strings';
import { confirm, inform } from '@/services/dialog';
import { OFFLINE_SUPPORTED, duaAyahs, freeSpace } from '@/services/offline';
import { removeOffline, startOffline, stopOffline, useOfflineJob, type Part } from '@/services/offlineJob';
import { AREAS, tilesFor } from '@/services/offlineMath';
import { useQuranPrefs } from '@/services/QuranPrefs';

const L = {
  title: { tr: 'Çevrimdışı paket', en: 'Offline pack', ar: 'الحزمة دون اتصال' },
  sub: { tr: 'Wi-Fi’dayken indirin, internetsiz kullanın', en: 'Download on Wi-Fi, use without internet', ar: 'نزّلها عبر Wi-Fi واستخدمها دون إنترنت' },
  intro: { tr: 'Mekke ve Medine’de kalabalıkta mobil internet kesilebilir. Burada indirdikleriniz internetsiz çalışır.', en: 'Mobile internet can fail in the crowds of Makkah and Madinah. What you download here works without internet.', ar: 'قد ينقطع إنترنت الهاتف في زحام مكة والمدينة. ما تنزّله هنا يعمل دون إنترنت.' },
  already: { tr: 'İndirmeden de internetsiz çalışanlar: namaz vakitleri, kıble, Harem’in 3D haritası, dualar, tavaf ve sa’y sayaçları, hac ve umre rehberi, zikirmatik, kaza takibi ve acil numaralar.', en: 'These work offline without any download: prayer times, qibla, the 3D map of the Haram, du‘as, tawaf and sa‘y counters, the Hajj and Umrah guides, dhikr counter, missed prayers and emergency numbers.', ar: 'يعمل دون إنترنت ودون تنزيل: المواقيت، والقبلة، وخريطة الحرم ثلاثية الأبعاد، والأدعية، وعدّادا الطواف والسعي، ودليلا الحج والعمرة، والمسبحة، وقضاء الفوائت، وأرقام الطوارئ.' },
  all: { tr: 'Hepsini indir (≈\u00a0{n})', en: 'Download all (≈\u00a0{n})', ar: 'تنزيل الكل (≈\u00a0{n})' },
  quran: { tr: 'Kur’an-ı Kerîm', en: 'The Quran', ar: 'القرآن الكريم' },
  quranSub: { tr: 'Arapça metin, tecvidli metin ve okuma ayarlarınızda seçili meal.', en: 'Arabic text, tajweed text and the translation chosen in your reading settings.', ar: 'النص العربي ونص التجويد والترجمة المختارة في إعدادات القراءة.' },
  stale: { tr: 'Yeni seçtiğiniz meal henüz inmedi', en: 'The translation you chose is not downloaded yet', ar: 'الترجمة التي اخترتها لم تُنزَّل بعد' },
  audio: { tr: 'Dua âyetlerinin sesi', en: 'Recitation of the du‘a verses', ar: 'تلاوة آيات الأدعية' },
  audioSub: { tr: 'Tavaf, sa’y ve dualar bölümündeki âyetler, Mişârî el-Afâsî’nin sesiyle. Diğer duaları telefonun sesi okur, o zaten internetsizdir.', en: 'The verses used in tawaf, sa‘y and the du‘a pages, recited by Mishary Alafasy. Other du‘as are read by the phone’s own voice, which already works offline.', ar: 'الآيات الواردة في الطواف والسعي وصفحات الأدعية بصوت مشاري العفاسي. أما بقية الأدعية فيقرؤها صوت الهاتف وهو يعمل دون إنترنت.' },
  maps: { tr: 'Mekke ve Medine haritası', en: 'Map of Makkah and Madinah', ar: 'خريطة مكة والمدينة' },
  mapsSub: { tr: 'Şehir, ulaşım, otel ve cami haritaları internetsiz açılır. Seçtiğiniz bölgelerin dışında internet gerekir.', en: 'City, transport, hotel and mosque maps open offline. Outside the areas you choose, internet is needed.', ar: 'تُفتح خرائط المدينة والتنقل والفندق والمساجد دون إنترنت. وخارج المناطق المختارة يلزم الإنترنت.' },
  approx: { tr: 'yaklaşık {n}', en: 'about {n}', ar: 'نحو {n}' },
  have: { tr: 'İndirildi, {n} ({d})', en: 'Downloaded, {n} ({d})', ar: 'تم التنزيل، {n} ({d})' },
  loading: { tr: 'İniyor…', en: 'Downloading…', ar: 'جارٍ التنزيل…' },
  waiting: { tr: 'Sırada', en: 'Next in line', ar: 'في الانتظار' },
  keep: { tr: 'Bu ekrandan çıkabilirsiniz; uygulama açık kaldıkça indirme sürer.', en: 'You can leave this screen; the download continues while the app stays open.', ar: 'يمكنك مغادرة هذه الشاشة، ويستمر التنزيل ما دام التطبيق مفتوحًا.' },
  download: { tr: 'İndir', en: 'Download', ar: 'تنزيل' },
  update: { tr: 'Güncelle', en: 'Update', ar: 'تحديث' },
  del: { tr: 'Sil', en: 'Delete', ar: 'حذف' },
  stop: { tr: 'Durdur', en: 'Stop', ar: 'إيقاف' },
  failed: { tr: 'İnemedi. İnternet bağlantınızı denetleyip yeniden deneyin; inen kısım kalır.', en: 'The download failed. Check your internet connection and try again; what was downloaded is kept.', ar: 'تعذّر التنزيل. تحقق من اتصالك بالإنترنت وأعد المحاولة؛ ويبقى ما نُزّل.' },
  noSpace: { tr: 'Telefonda yer yok', en: 'Not enough space', ar: 'لا توجد مساحة كافية' },
  noSpaceSub: { tr: 'Bu indirme için yaklaşık {n} boş yer gerekir. Yer açıp yeniden deneyin.', en: 'This download needs about {n} of free space. Free up some space and try again.', ar: 'يحتاج هذا التنزيل إلى نحو {n} من المساحة الخالية. أفرغ بعض المساحة ثم أعد المحاولة.' },
  delAsk: { tr: 'Bu paket telefondan silinsin mi?', en: 'Delete this pack from the phone?', ar: 'هل تُحذف هذه الحزمة من الهاتف؟' },
  web: { tr: 'Paket indirme yalnız Android uygulamasında var. Bu sürüm bir kez açıldıktan sonra internetsiz de açılır; daha önce okuduğunuz sûreler de görünür.', en: 'Downloading packs is only in the Android app. Once opened, this version also opens without internet, including the surahs you have already read.', ar: 'تنزيل الحزم متاح في تطبيق أندرويد فقط. وبعد فتح هذه النسخة مرة واحدة تُفتح أيضًا دون إنترنت، مع السور التي قرأتها من قبل.' },
} satisfies Record<string, T3>;

const MB = 1048576;
const size = (mb: number, lang: Lang) => `${num(mb < 10 ? Math.max(0.1, Math.round(mb * 10) / 10) : Math.round(mb), lang)} ${lang === 'ar' ? 'م.ب' : 'MB'}`;

export default function OfflineScreen() {
  const { t, lang } = useI18n();
  const { prefs } = useQuranPrefs();
  const job = useOfflineJob();
  const idx = job.index;
  const [areas, setAreas] = useState<Record<'makkah' | 'madinah', boolean>>({ makkah: true, madinah: true });

  // Tecvidli baskı da indirilir (renkli Kur'an internetsiz açılsın)
  const editions = [prefs.translation, prefs.translit ? TRANSLIT[lang === 'en' ? 'en' : 'tr'] : null, 'quran-tajweed'].filter(Boolean) as string[];
  const picked = AREAS.filter((a) => areas[a.id]);
  const tileCount = picked.reduce((n, a) => n + tilesFor(a).length, 0);
  const need: Record<Part, number> = { quran: 3 + 2 * editions.length, audio: Math.max(1, Math.round(duaAyahs().length * 0.2)), maps: picked.length ? Math.round(tileCount * 0.15 + 3) : 0 };
  const stale = !!idx.quran && !editions.every((e) => idx.quran?.editions.includes(e));
  const fresh: Record<Part, boolean> = { quran: !!idx.quran && !stale, audio: !!idx.audio, maps: !!idx.maps && picked.every((a) => idx.maps?.areas.includes(a.id)) };
  const missing = (['quran', 'audio', 'maps'] as const).filter((p) => !fresh[p] && (p !== 'maps' || picked.length));
  const total = missing.reduce((n, p) => n + need[p], 0);

  const start = (parts: Part[]) => {
    const mb = parts.reduce((n, p) => n + need[p], 0);
    if (freeSpace() < mb * MB * 1.2) { inform(t, pick(L.noSpace, lang), pick(L.noSpaceSub, lang).replace('{n}', size(mb, lang))); return; }
    void startOffline(parts, { editions, areas: picked.map((a) => a.id) });
  };
  const remove = (part: Part) => confirm(t, pick(L[part], lang), { message: pick(L.delAsk, lang), yes: pick(L.del, lang), danger: true, onYes: () => { void removeOffline(part); } });

  const block = (part: Part, icon: IconName, sub: T3, extra?: ReactNode) => {
    const info = idx[part];
    const mine = job.part === part;
    const line = mine ? `${pick(L.loading, lang)} ${percent(job.pct, lang)}`
      : job.left.includes(part) ? pick(L.waiting, lang)
      : part === 'quran' && stale ? pick(L.stale, lang)
      : info ? pick(L.have, lang).replace('{n}', size(info.bytes / MB, lang)).replace('{d}', dateText(info.at, lang, { day: 'numeric', month: 'long' }))
      : need[part] ? pick(L.approx, lang).replace('{n}', size(need[part], lang)) : '';
    return (
      <Card style={{ gap: 10, borderWidth: 1, borderColor: fresh[part] ? C.open : C.border }}>
        <View style={{ flexDirection: 'row', gap: 10, alignItems: 'center' }}>
          <Icon name={fresh[part] ? 'check' : icon} size={22} color={fresh[part] ? C.open : C.accent} />
          <View style={{ flex: 1 }}>
            <Text style={T.h3} accessibilityRole="header">{pick(L[part], lang)}</Text>
            {!!line && <Text style={[T.muted, part === 'quran' && stale && !mine ? { color: C.limited } : null]}>{line}</Text>}
          </View>
          {info && !mine && <IconBtn name="trash" label={`${pick(L.del, lang)}: ${pick(L[part], lang)}`} tint="transparent" color={C.muted} onPress={() => remove(part)} />}
        </View>
        <Text style={T.body}>{pick(sub, lang)}</Text>
        {extra}
        {mine ? (
          <>
            <View style={{ height: 8, borderRadius: 4, backgroundColor: C.border, overflow: 'hidden' }}>
              <View style={{ width: `${job.pct}%`, height: 8, backgroundColor: C.accent }} />
            </View>
            <Text style={T.muted}>{pick(L.keep, lang)}</Text>
            <Btn title={pick(L.stop, lang)} kind="secondary" icon="stop" onPress={stopOffline} />
          </>
        ) : (
          <Btn title={pick(fresh[part] ? L.update : L.download, lang)} kind="secondary" icon={fresh[part] ? 'refresh' : 'data'} disabled={!!job.part || (part === 'maps' && !picked.length)} onPress={() => start([part])} />
        )}
        {job.failed === part && <Text accessibilityRole="alert" style={{ fontSize: fs(14), color: C.closed }}>{pick(L.failed, lang)}</Text>}
      </Card>
    );
  };

  return (
    <Screen>
      <Header back title={pick(L.title, lang)} subtitle={OFFLINE_SUPPORTED ? pick(L.sub, lang) : undefined} />
      {OFFLINE_SUPPORTED ? (
        <>
          <Text style={T.body}>{pick(L.intro, lang)}</Text>
          {missing.length > 1 && <Btn title={pick(L.all, lang).replace('{n}', size(total, lang))} icon="data" disabled={!!job.part} onPress={() => start([...missing])} />}
          {block('quran', 'book', L.quranSub)}
          {block('audio', 'speaker', L.audioSub)}
          {block('maps', 'map', L.mapsSub, (
            <View>
              {AREAS.map((a) => (
                <Pressable key={a.id} disabled={!!job.part} onPress={() => setAreas((s) => ({ ...s, [a.id]: !s[a.id] }))} accessibilityRole="checkbox" accessibilityState={{ checked: areas[a.id], disabled: !!job.part }}
                  style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 44, paddingVertical: 4 }}>
                  <View style={{ width: 24, height: 24, borderRadius: 6, borderWidth: 2, borderColor: areas[a.id] ? C.accent : C.borderStrong, backgroundColor: areas[a.id] ? C.accent : 'transparent', alignItems: 'center', justifyContent: 'center' }}>
                    {areas[a.id] && <Icon name="check" size={14} color={C.onAccent} width={3} />}
                  </View>
                  <Text style={[T.body, { flex: 1 }]}>{pick(a.name, lang)}</Text>
                </Pressable>
              ))}
            </View>
          ))}
        </>
      ) : <Card tint={C.surface}><Text style={T.body}>{pick(L.web, lang)}</Text></Card>}
      <Text style={T.muted}>{pick(L.already, lang)}</Text>
    </Screen>
  );
}
