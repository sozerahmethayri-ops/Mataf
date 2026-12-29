// Tavaf ve sa'y sayaçlarının ortak parçaları: başlık (ses ve kilit düğmeleri), konum durumu etiketi, önizleme düğmesi,
// sesli rehber seçimi, otomatik/elle sayım anahtarı ve cepte taşırken kullanılan kilit ekranı.
import { useEffect, useRef, type ReactNode, type RefObject } from 'react';
import { Pressable, Text, View, type StyleProp, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { C, colorsFor, fs, hs, shadow } from '@/constants/theme';
import type { ML } from '@/data/sites';
import { pick, useI18n } from '@/i18n';
import { distance } from '@/i18n/format';
import { confirm } from '@/services/dialog';
import type { FeedSource } from '@/services/tawaf';
import { useTheme } from '@/services/ThemeContext';
import { stopVoice } from '@/services/voice';
import { InkPressable, InkView, Tick } from './ink';
import { Icon } from './Icon';
import { Btn, Header, IconBtn, SectionTitle, Segmented, T, ToggleRow } from './ui';

const L = {
  demo: { tr: 'Önizleme · örnek yürüyüş', en: 'Preview · simulated walk', ar: 'معاينة · مشي تجريبي' },
  preview: { tr: 'Önizleme', en: 'Preview', ar: 'معاينة' },
  previewOff: { tr: 'Önizlemeyi kapat', en: 'Stop preview', ar: 'إيقاف المعاينة' },
  good: { tr: 'GPS iyi', en: 'GPS good', ar: 'GPS جيد' },
  weak: { tr: 'GPS zayıf · elle sayın', en: 'Weak GPS · count manually', ar: 'GPS ضعيف · عُدّ يدويًا' },
  wait: { tr: 'Konum bekleniyor', en: 'Waiting for location', ar: 'في انتظار الموقع' },
  denied: { tr: 'Konum izni yok · elle sayın', en: 'No location permission · count manually', ar: 'لا إذن للموقع · عُدّ يدويًا' },
  voiceOn: { tr: 'Sesli rehber açık', en: 'Voice guide on', ar: 'الدليل الصوتي مفعّل' },
  voiceOff: { tr: 'Sesli rehber kapalı', en: 'Voice guide off', ar: 'الدليل الصوتي متوقف' },
  lock: { tr: 'Ekranı kilitle', en: 'Lock screen', ar: 'قفل الشاشة' },
  locked: { tr: 'Ekran kilitli: açmak için basılı tutun', en: 'Screen locked: press and hold to unlock', ar: 'الشاشة مقفلة: اضغط مطولًا لفتحها' },
  keepOn: { tr: 'Güç tuşuna basmayın: ekran kapanınca sayım durur.', en: 'Don’t press the power button: counting stops when the screen turns off.', ar: 'لا تضغط زر التشغيل: يتوقف العدّ عند انطفاء الشاشة.' },
  canOff: { tr: 'Güç tuşuyla ekranı kapatabilirsiniz; sayım sürer.', en: 'You can turn the screen off with the power button; counting goes on.', ar: 'يمكنك إطفاء الشاشة بزر التشغيل؛ يستمر العدّ.' },
  pocket: { tr: 'Ekranı kapatıp telefonu cebinize koyabilirsiniz; sayım ve sesli rehber sürer.', en: 'You can turn the screen off and pocket the phone; counting and the voice guide go on.', ar: 'يمكنك إطفاء الشاشة ووضع الهاتف في جيبك؛ يستمر العدّ والدليل الصوتي.' },
  pocketLock: { tr: 'Telefonu cebinize koymadan önce üstteki kilide basın; ekran kapanırsa sayım durur.', en: 'Tap the lock at the top before you pocket the phone; counting stops if the screen turns off.', ar: 'اضغط القفل في الأعلى قبل وضع الهاتف في جيبك؛ يتوقف العدّ إذا انطفأت الشاشة.' },
  auto: { tr: 'Şavtları GPS ile kendiliğinden say', en: 'Count automatically with GPS', ar: 'عدّ الأشواط تلقائيًا بنظام GPS' },
  minus: { tr: 'Bir şavt azalt', en: 'One less', ar: 'إنقاص شوط' },
  twice: { tr: '{n}. şavt zaten sayıldı', en: 'Already counted: {n} of 7', ar: 'الشوط {n} محسوب بالفعل' },
  twiceHelp: { tr: 'Az önce konumunuza göre kendiliğinden sayıldı. Bir şavt daha eklensin mi?', en: 'It was counted from your location a moment ago. Add one more?', ar: 'حُسب تلقائيًا قبل قليل حسب موقعك. هل تضيف شوطًا آخر؟' },
  twiceYes: { tr: 'Bir şavt daha ekle', en: 'Add one more', ar: 'أضف شوطًا آخر' },
  guide: { tr: 'Sesli rehber', en: 'Voice guide', ar: 'الدليل الصوتي' },
  gOff: { tr: 'Kapalı', en: 'Off', ar: 'مغلق' },
  gShort: { tr: 'Kısa', en: 'Short', ar: 'مختصر' },
  gFull: { tr: 'Ayrıntılı', en: 'Detailed', ar: 'مفصّل' },
  gOffSub: { tr: 'Ses yok; şavt bitince telefon titrer.', en: 'No voice; the phone vibrates when a round ends.', ar: 'بلا صوت؛ يهتز الهاتف عند انتهاء كل شوط.' },
} satisfies Record<string, ML>;

export function CounterHeader({ title, sub, voice, onVoice, onLock }: { title: string; sub: string; voice: boolean; onVoice: (on: boolean) => void; onLock: () => void }) {
  const { lang } = useI18n();
  const insets = useSafeAreaInsets();
  return (
    <View style={{ paddingTop: insets.top, paddingHorizontal: 16, paddingBottom: 8 }}>
      <Header back title={title} subtitle={sub} right={(
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <IconBtn name={voice ? 'speaker' : 'mute'} label={pick(voice ? L.voiceOn : L.voiceOff, lang)} tint={voice ? C.accentTint : C.surface} color={voice ? C.accent : C.muted}
            onPress={() => { if (voice) stopVoice(); onVoice(!voice); }} />
          <IconBtn name="lock" label={pick(L.lock, lang)} onPress={onLock} />
        </View>
      )} />
    </View>
  );
}

/** Konum durumu. `quality`: sayacın son ölçümü değerlendirmesi; `away`: "… değilsiniz" yazısı */
export function FeedPill({ source, denied, quality, acc, away, style }: { source: FeedSource; denied: boolean; quality: 'good' | 'weak' | 'none'; acc?: number; away: string; style?: StyleProp<ViewStyle> }) {
  const { lang } = useI18n();
  const weak = source === 'weak' || (source === 'gps' && (quality === 'weak' || (acc ?? 0) > 45));
  const [text, bg, fg] = source === 'demo' ? [pick(L.demo, lang), C.accentTint, C.accent]
    : denied ? [pick(L.denied, lang), C.surface, C.ink2]
      : source === 'away' ? [away, C.surface, C.ink2]
        : source === 'wait' ? [pick(L.wait, lang), C.surface, C.ink2]
          : weak ? [pick(L.weak, lang), C.limitedTint, C.limited]
            : [`${pick(L.good, lang)}${acc ? ` · ±${distance(acc, lang)}` : ''}`, C.openTint, C.open];
  return (
    <InkView style={[{ flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: 10, paddingVertical: 5, borderRadius: 14, backgroundColor: bg }, style]}>
      <View style={{ width: 7, height: 7, borderRadius: 4, backgroundColor: fg }} />
      <Text style={{ flexShrink: 1, fontSize: fs(12), fontWeight: '700', color: fg }}>{text}</Text>
    </InkView>
  );
}

export function PreviewBtn({ on, onPress, style }: { on: boolean; onPress: () => void; style?: StyleProp<ViewStyle> }) {
  const { lang } = useI18n();
  const fg = on ? C.onAccent : C.accent;
  return (
    <InkPressable onPress={onPress} accessibilityRole="button"
      style={[{ minHeight: 44, paddingHorizontal: 14, borderRadius: 22, flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: on ? C.fill : C.bg }, shadow, style]}>
      <Icon name={on ? 'stop' : 'play'} size={14} color={fg} fill={fg} />
      <Text style={{ fontSize: fs(13), fontWeight: '700', color: fg }}>{pick(on ? L.previewOff : L.preview, lang)}</Text>
    </InkPressable>
  );
}

export type GuidePrefs = { voice: boolean; guide: 'short' | 'full' };
export function VoiceGuide({ prefs, onChange, shortSub, fullSub }: { prefs: GuidePrefs; onChange: (p: Partial<GuidePrefs>) => void; shortSub: string; fullSub: string }) {
  const { lang } = useI18n();
  const value = prefs.voice ? prefs.guide : 'off';
  return (
    <>
      <SectionTitle>{pick(L.guide, lang)}</SectionTitle>
      <Segmented<'off' | 'short' | 'full'> value={value}
        onChange={(v) => { if (v === 'off') { stopVoice(); onChange({ voice: false }); } else onChange({ voice: true, guide: v }); }}
        options={[{ value: 'off', label: pick(L.gOff, lang) }, { value: 'short', label: pick(L.gShort, lang) }, { value: 'full', label: pick(L.gFull, lang) }]} />
      <Text style={T.muted}>{value === 'off' ? pick(L.gOffSub, lang) : value === 'full' ? fullSub : shortSub}</Text>
    </>
  );
}

/** Sayım başlamadan şavt adının yerinde */
export const READY: ML = { tr: 'Hazır', en: 'Ready', ar: 'جاهز' };

/** Titreyen elle çift dokunuş iki şavt saymasın (bir şavt zaten dakikalar sürer), ms */
const TAP_GAP = 1000;
/** Konumla sayılan şavttan sonra bu süre içindeki +1 büyük olasılıkla aynı şavttır, ms */
const SAME_LAP = 90000;

/**
 * "−1" ve "+1 · Şavtı tamamladım". Sayacın hemen altında durur: elle sayan (konum zayıf ya da izin yok) her şavtta duaların
 * altına inmesin. `main`: ana eylem bu. `autoAt`: konumla sayılan son şavtın anı; hemen ardından basılırsa sorulur, çünkü
 * şavtı bitiren kişi sayıldığını görmeden düğmeye basıyor ve aynı şavt iki kez sayılıyordu.
 */
export function CountRow({ label, main, laps, autoAt, onBump }: { label: string; main: boolean; laps: number; autoAt: RefObject<number>; onBump: (d: 1 | -1) => void }) {
  const { lang, t } = useI18n();
  const last = useRef(0);
  // Satır "Hizadayım, başlat"a basınca gelir: ikinci dokunuş onun yerine çıkan +1'e denk gelmesin
  useEffect(() => { last.current = Date.now(); }, []);
  const plus = () => {
    if (Date.now() - last.current < TAP_GAP) return;
    last.current = Date.now();
    if (Date.now() - autoAt.current > SAME_LAP) { onBump(1); return; }
    confirm(t, pick(L.twice, lang).replace('{n}', `${laps}`), { message: pick(L.twiceHelp, lang), yes: pick(L.twiceYes, lang), onYes: () => onBump(1) });
  };
  return (
    <View style={{ flexDirection: 'row', gap: 10, alignItems: 'center' }}>
      <IconBtn name="minus" label={pick(L.minus, lang)} size={48} onPress={() => onBump(-1)} />
      <Btn title={`+1 · ${label}`} kind={main ? 'primary' : 'secondary'} style={{ flex: 1 }} onPress={plus} />
    </View>
  );
}

export function AutoCount({ value, onChange }: { value: boolean; onChange: (v: boolean) => void }) {
  const { lang } = useI18n();
  return <ToggleRow title={pick(L.auto, lang)} value={value} onChange={onChange} />;
}

/** Telefon cebe nasıl konur. `steady`: sayım ekran kapalıyken de sürüyor (Android, `services/steady`) */
export function PocketHint({ steady }: { steady: boolean }) {
  const { lang } = useI18n();
  return (
    <View style={{ flexDirection: 'row', gap: 8, alignItems: 'center' }}>
      <Icon name="lock" size={16} color={C.accent} />
      <Text style={[T.muted, { flex: 1 }]}>{pick(steady ? L.pocket : L.pocketLock, lang)}</Text>
    </View>
  );
}

/** Onay işaretli madde (hazırlık ve sıradaki adımlar) */
export function CheckLine({ children }: { children: ReactNode }) {
  return (
    <View style={{ flexDirection: 'row', gap: 10, alignItems: 'flex-start' }}>
      <Tick size={22} />
      <Text style={[T.body, { flex: 1 }]}>{children}</Text>
    </View>
  );
}

/** Kilit ekranı: dokunuşlar sayacı değiştirmesin; basılı tutunca açılır. Açık temada da paletin koyusundadır (karanlıkta göz almaz). */
export function LockScreen({ big, line, steady, onUnlock }: { big: string; line: string; steady: boolean; onUnlock: () => void }) {
  const { lang } = useI18n();
  const N = colorsFor(true, useTheme().prefs.palette);
  return (
    <Pressable onLongPress={onUnlock} delayLongPress={1200} accessibilityRole="button" accessibilityLabel={pick(L.locked, lang)}
      style={{ position: 'absolute', start: 0, end: 0, top: 0, bottom: 0, backgroundColor: `${N.bg}F2`, alignItems: 'center', justifyContent: 'center', gap: 14, padding: 24 }}>
      <Text style={{ color: N.ink, fontSize: fs(64), fontWeight: '800' }}>{big}</Text>
      <Text style={{ ...hs(18), color: N.ink, textAlign: 'center' }}>{line}</Text>
      <Icon name="lock" size={22} color={N.accent} />
      <Text style={{ color: N.ink2, fontSize: fs(15), textAlign: 'center' }}>{pick(L.locked, lang)}</Text>
      <Text style={{ color: N.ink2, fontSize: fs(15), textAlign: 'center' }}>{pick(steady ? L.canOff : L.keepOn, lang)}</Text>
    </Pressable>
  );
}
