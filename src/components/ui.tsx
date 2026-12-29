import { useState, type ReactNode } from 'react';
import { ActivityIndicator, I18nManager, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput, View, type AccessibilityRole, type AccessibilityState, type StyleProp, type TextInputProps, type TextStyle, type ViewStyle } from 'react-native';
import { SafeAreaView, useSafeAreaInsets } from 'react-native-safe-area-context';

import { C, R, S, fs, fsAr, fsMax, getPhoneScale, getTextScale, hs, onThemeChange, shadow } from '@/constants/theme';
import { useI18n } from '@/i18n';
import { count, duration } from '@/i18n/format';
import type { Key, Lang } from '@/i18n/strings';
import { ariaState } from '@/services/ariaState';
import { goBack } from '@/services/goBack';
import type { ShownStatus } from '@/services/reports';
import { Icon, type IconName } from './Icon';
import { InkLine, InkMark, InkPressable, InkRule, InkSwitch, InkView, Tick } from './ink';

/**
 * Ekran okuyucu için rol ve durum (seçili, işaretli, açık): `<Pressable {...a11y('radio', { selected: on })}>`.
 * Telefonda `accessibilityState`, web'de `aria-*` (services/ariaState.ts); doğrudan `accessibilityState` yazma.
 */
export const a11y = (role: AccessibilityRole | undefined, state: AccessibilityState) =>
  (Platform.OS === 'web' ? { accessibilityRole: role, ...ariaState(role, state) } : { accessibilityRole: role, accessibilityState: state });

export function Screen({ children, scroll = true, pad = true, style }: { children: ReactNode; scroll?: boolean; pad?: boolean; style?: StyleProp<ViewStyle> }) {
  // Alttaki gezinme çubuğu (Android'de üç düğme, 48 px) son satırın üstüne binmesin
  const { bottom } = useSafeAreaInsets();
  const inner = <View style={[pad && { paddingHorizontal: S.lg }, { gap: S.md, paddingBottom: S.xxl + bottom }, style]}>{children}</View>;
  return (
    <SafeAreaView style={{ flex: 1 }} edges={['top', 'left', 'right']}>
      {scroll ? <ScrollView contentContainerStyle={{ flexGrow: 1 }} keyboardShouldPersistTaps="handled">{inner}</ScrollView> : inner}
    </SafeAreaView>
  );
}

/** Yana kayan düğme sırası. Ekranın kenarına kadar uzanır: yarım görünen son düğme devamı olduğunu gösterir. */
export function ChipRow({ children, bleed = S.lg }: { children: ReactNode; /** Kabın yan boşluğu */ bleed?: number }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} keyboardShouldPersistTaps="handled"
      style={{ flexGrow: 0, flexShrink: 0, marginHorizontal: -bleed }} contentContainerStyle={{ gap: 8, paddingHorizontal: bleed, alignItems: 'center' }}>
      {children}
    </ScrollView>
  );
}

export function Header({ title, subtitle, back, right }: { title: string; subtitle?: string; back?: boolean; right?: ReactNode }) {
  const { t, rtl } = useI18n();
  // Arapça bir ad (ör. "الروضة الشريفة") Türkçe başlığın altında öbür kenara kaçmasın: ikisi de arayüzün yönüne yaslanır
  const { textAlign } = textDir(rtl);
  // En uzun kelime satıra sığmıyorsa (çok büyük yazı, dar ekran: "Mümtehine") başlık küçülür; kelime ortadan bölünmesin.
  // Kısa çizgi kelimeyi bölmez: Android "Al-Mumtahana"yı çizgiden değil, sığmadığı harften kırıyor
  const [room, setRoom] = useState(0);
  const head = hs(back ? 20 : 25);
  const longest = Math.max(...title.split(/\s+/).map((x) => x.length));
  const wide = 'fontFamily' in head ? 0.58 : 0.74; // harf başına en, en geniş adlardan ("Muhammad"): kalem hattı, düz kalın yazı
  const k = room ? Math.min(1, room / (longest * head.fontSize * getPhoneScale() * wide)) : 1;
  return (
    <View style={{ gap: S.sm, paddingTop: S.sm }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: S.md }}>
        {back && (
          <IconBtn name="back" label={t('common.back')} onPress={goBack} />
        )}
        <View style={{ flex: 1 }} onLayout={(e) => setRoom(e.nativeEvent.layout.width)}>
          <Text style={[T.h1, { textAlign }, head, k < 1 && { fontSize: head.fontSize * k, lineHeight: head.lineHeight * k }]} accessibilityRole="header">{title}</Text>
          {subtitle ? <Text style={[T.muted, { textAlign }]}>{subtitle}</Text> : null}
        </View>
        {right}
      </View>
      <InkRule />
    </View>
  );
}

/** Yuvarlak simge düğmesi; `tint="transparent"` çerçevesiz */
export function IconBtn({ name, label, onPress, tint = C.card, color = C.ink, size = 44, elevated }: { name: IconName; label: string; onPress?: () => void; tint?: string; color?: string; size?: number; elevated?: boolean }) {
  return (
    <InkPressable accessibilityRole="button" accessibilityLabel={label} onPress={onPress} hitSlop={6} line={tint === 'transparent' ? false : undefined}
      style={({ pressed }) => [{ width: size, height: size, borderRadius: size / 2, backgroundColor: tint, alignItems: 'center', justifyContent: 'center', opacity: pressed ? 0.7 : 1 }, elevated && shadow]}>
      <Icon name={name} color={color} size={20} />
    </InkPressable>
  );
}

export function Btn({ title, onPress, kind = 'primary', icon, style, disabled }: { title: string; onPress?: () => void; kind?: 'primary' | 'secondary' | 'green'; icon?: IconName; style?: StyleProp<ViewStyle>; disabled?: boolean }) {
  // Pasif düğme saydamlaşmaz, solar: yazısı çoğu zaman ne yapılacağını söyler ("Ne gördüğünüzü seçin"), okunmalı
  const bg = disabled ? C.surface : kind === 'primary' ? C.fill : kind === 'green' ? C.green : C.card;
  const fg = disabled ? C.muted : kind === 'secondary' ? C.ink : kind === 'green' ? '#FFFFFF' : C.onAccent;
  return (
    <InkPressable accessibilityRole="button" onPress={onPress} disabled={disabled} line={disabled ? C.lineSoft : kind === 'secondary' ? C.line : undefined}
      style={({ pressed }) => [{ minHeight: 50, borderRadius: 24, paddingHorizontal: 18, paddingVertical: 8, backgroundColor: bg, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8, opacity: pressed ? 0.8 : 1 }, style]}>
      {icon && <Icon name={icon} color={fg} size={19} />}
      <Text style={[hs(15.5), { flexShrink: 1, color: fg, textAlign: 'center' }]}>{title}</Text>
    </InkPressable>
  );
}

/** İkincil küçük eylem: simge ve yazı, çerçevesiz (ör. "Son taşı geri al", "Bu kişiyi sil") */
export function TextBtn({ title, icon, onPress, color = C.ink2, style }: { title: string; icon?: IconName; onPress: () => void; color?: string; style?: StyleProp<ViewStyle> }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" style={({ pressed }) => [{ alignSelf: 'center', minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 12, opacity: pressed ? 0.7 : 1 }, style]}>
      {icon && <Icon name={icon} size={16} color={color} />}
      <Text style={[hs(14.5), { flexShrink: 1, color }]}>{title}</Text>
    </Pressable>
  );
}

/** Seçenek düğmesi: seçiliyken fosforlu kalemle işaretlenir ve halka içine alınır */
export function Chip({ label, active, onPress, dot, tight }: { label: string; active?: boolean; onPress?: () => void; dot?: string; /** Dört düğme tek satıra sığsın diye dar kenar */ tight?: boolean }) {
  return (
    <InkPressable {...a11y('button', { selected: !!active })} onPress={onPress} hitSlop={4} line={active ? false : undefined}
      style={[{ minWidth: 44, maxWidth: '100%', minHeight: 44, paddingHorizontal: tight ? 12 : 16, paddingVertical: 6, borderRadius: 22, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 6 }, !active && { backgroundColor: C.card }]}>
      {active && <InkMark />}
      {dot && <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: dot }} />}
      <Text style={{ flexShrink: 1, fontSize: fs(13.5), fontWeight: active ? '700' : '500', color: C.ink }}>{label}</Text>
    </InkPressable>
  );
}

/**
 * Yazı alanının yazı boyu. iPhone'da Safari 16 pikselden küçük yazılı alana dokununca sayfayı yakınlaştırıp öyle
 * bırakıyor; ekran kayıyordu. Web'de en az 16.
 */
export const inputFs = (n = 15) => (Platform.OS === 'web' ? Math.max(16, fs(n)) : fs(n));

/** Web: tarayıcının dikdörtgen odak çerçevesi yuvarlak kutunun içine düşüyor, odağı kutunun kenar rengi gösterir; imleç paletten */
const webInput = () => (Platform.OS === 'web' ? { outlineStyle: 'none', caretColor: C.accent } : null) as TextStyle | null;
/** Android: imleç, tutamak ve seçim paletten; verilmezse sistemin turkuazı kalır */
const inputTint = () => (Platform.OS === 'android' ? { cursorColor: C.accent, selectionHandleColor: C.accent, selectionColor: C.accentTint } : null);

const BOX = /^(margin|flex|width|minWidth|maxWidth|minHeight|height|alignSelf|border|backgroundColor)/;
/** Yazı alanı (`TextInput` yerine): kutu ve yazı stili birlikte verilir; kutu kalemle çizilir, yazarken çizgisi vurgu renginde */
export function InkInput({ style, onFocus, onBlur, ...rest }: TextInputProps) {
  const [on, setOn] = useState(false);
  const all = Object.entries(StyleSheet.flatten(style) ?? {});
  const box = Object.fromEntries(all.filter(([k]) => BOX.test(k))) as ViewStyle;
  const text = Object.fromEntries(all.filter(([k]) => !BOX.test(k))) as TextStyle;
  return (
    <InkView style={[box, { backgroundColor: C.card, borderWidth: 1.5, borderColor: on ? C.accent : C.line }]}>
      <TextInput {...inputTint()} {...rest} onFocus={(e) => { setOn(true); onFocus?.(e); }} onBlur={(e) => { setOn(false); onBlur?.(e); }}
        style={[{ flexGrow: 1, minHeight: box.minHeight ?? box.height, paddingVertical: 8 }, text, webInput()]} />
    </InkView>
  );
}

/** Arama kutusu: büyüteç, yazı alanı, temizle düğmesi (ya da `busy` iken dönen simge). */
export function SearchBox({ value, onChange, placeholder, label, busy, autoFocus, onSubmit, style }: {
  value: string; onChange: (v: string) => void; placeholder: string; label?: string; busy?: boolean; autoFocus?: boolean; onSubmit?: () => void; style?: StyleProp<ViewStyle>;
}) {
  const { t, rtl } = useI18n();
  const [on, setOn] = useState(false);
  return (
    <InkView style={[{ minHeight: 48, borderRadius: 24, borderWidth: 1.5, borderColor: on ? C.accent : C.line, backgroundColor: C.card, flexDirection: 'row', alignItems: 'center', gap: 8, paddingStart: 14 }, style]}>
      <Icon name="search" size={18} color={C.muted} />
      <TextInput {...inputTint()} value={value} onChangeText={onChange} placeholder={placeholder} placeholderTextColor={C.muted} accessibilityLabel={label ?? placeholder}
        autoFocus={autoFocus} autoCorrect={false} returnKeyType="search" onSubmitEditing={onSubmit} onFocus={() => setOn(true)} onBlur={() => setOn(false)}
        style={[{ flex: 1, minWidth: 0, minHeight: 45, paddingVertical: 8, fontSize: inputFs(), color: C.ink, textAlign: textDir(rtl).textAlign }, webInput()]} />
      {busy ? <ActivityIndicator color={C.muted} style={{ width: 44 }} /> : value ? (
        <Pressable onPress={() => onChange('')} accessibilityRole="button" accessibilityLabel={t('common.clear')} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Icon name="close" size={16} color={C.muted} />
        </Pressable>
      ) : <View style={{ width: 6 }} />}
    </InkView>
  );
}

export function Card({ children, style, tint }: { children: ReactNode; style?: StyleProp<ViewStyle>; tint?: string }) {
  return <InkView style={[{ padding: S.lg, borderRadius: R.lg, backgroundColor: tint ?? C.card, gap: S.sm }, style]}>{children}</InkView>;
}

/**
 * Aç/kapat satırı: satırın her yeri dokunulur, küçük anahtarı tutturmak gerekmez (0.28.0). `sub` açıklama, `left` simge.
 * Anahtar yalnız görüntüdür; dokunuşu ve ekran okuyucuyu satır karşılar.
 */
export function ToggleRow({ title, sub, value, onChange, left, line }: { title: string; sub?: string; value: boolean; onChange: (v: boolean) => void; left?: ReactNode; /** Altında ayırıcı çizgi (listede) */ line?: boolean }) {
  return (
    <Pressable onPress={() => onChange(!value)} accessibilityLabel={sub ? `${title}. ${sub}` : title} {...a11y('switch', { checked: value })}
      style={({ pressed }) => ({ minHeight: line ? 56 : 48, flexDirection: 'row', alignItems: 'center', gap: S.md, paddingVertical: line ? 8 : 4, opacity: pressed ? 0.7 : 1 })}>
      {left}
      <View style={{ flex: 1, gap: 2 }}>
        <Text style={T.label}>{title}</Text>
        {sub ? <Text style={T.small}>{sub}</Text> : null}
      </View>
      <InkSwitch on={value} />
      {line && <InkLine at="bottom" />}
    </Pressable>
  );
}

export function SectionTitle({ children }: { children: ReactNode }) {
  return <Text style={T.section}>{children}</Text>;
}

export function Segmented<V extends string>({ value, options, onChange, floating }: {
  value: V; options: { value: V; label: string }[]; onChange: (v: V) => void; /** Haritanın üstündeki çip satırında: genişliği yazıları kadar, gölgeli */ floating?: boolean;
}) {
  // Normal yazıda gözler eşittir. Büyük yazıda uzun ada daha çok yer verilir ve boy sınırlanır: ad halkanın dışına taşıyordu
  const big = getTextScale() > 1.1;
  const size = floating ? fs(13.5) : fsMax(13.5, options.length > 3 ? 15 : 17);
  return (
    <InkView style={floating ? [{ flexDirection: 'row', borderRadius: 22, backgroundColor: C.bg }, shadow] : { flexDirection: 'row', padding: 4, borderRadius: 18, backgroundColor: C.card }}>
      {options.map((o) => {
        const on = o.value === value;
        return (
          <Pressable key={o.value} {...a11y('button', { selected: on })} onPress={() => onChange(o.value)}
            style={[{ minWidth: 44, minHeight: 44, paddingVertical: 6, alignItems: 'center', justifyContent: 'center' },
              floating ? { paddingHorizontal: 14 } : { flexGrow: 1, flexShrink: 1, flexBasis: big ? 'auto' : 0, paddingHorizontal: big ? 6 : 4 }]}>
            {on && <InkMark out={big && options.length > 3 && !floating ? 4 : 0} />}
            <Text style={{ fontSize: size, fontWeight: on ? '700' : '600', color: on ? C.ink : C.muted, textAlign: 'center' }}>{o.label}</Text>
          </Pressable>
        );
      })}
    </InkView>
  );
}

const statusTone = (): Record<ShownStatus, { fg: string; bg: string; key: Key }> => ({
  open: { fg: C.open, bg: C.openTint, key: 'status.open' },
  closed: { fg: C.closed, bg: C.closedTint, key: 'status.closed' },
  crowded: { fg: C.limited, bg: C.limitedTint, key: 'status.crowded' },
  exitOnly: { fg: C.limited, bg: C.limitedTint, key: 'status.exitOnly' },
  entryOnly: { fg: C.limited, bg: C.limitedTint, key: 'status.entryOnly' },
  women: { fg: C.limited, bg: C.limitedTint, key: 'status.women' },
  noAccess: { fg: C.limited, bg: C.limitedTint, key: 'status.noAccess' },
  unknown: { fg: C.ink2, bg: C.surface, key: 'status.unknown' },
});
export const STATUS_TONE = statusTone();

export function StatusPill({ status }: { status: ShownStatus }) {
  const { t } = useI18n();
  const tone = STATUS_TONE[status];
  return (
    <InkView style={{ paddingHorizontal: 11, paddingVertical: 5, borderRadius: 12, backgroundColor: tone.bg }}>
      <Text style={{ fontSize: fs(12), fontWeight: '700', color: tone.fg }}>{t(tone.key)}</Text>
    </InkView>
  );
}

/** Seçim satırı: başlık + seçili değer; dokununca seçenekler açılır, seçince kapanır (uzun listeleri gizler). */
export function SelectRow<V extends string>({ title, value, options, onChange, left }: { title: string; value: V; options: { value: V; label: string; sub?: string }[]; onChange: (v: V) => void; left?: ReactNode }) {
  const [open, setOpen] = useState(false);
  const cur = options.find((o) => o.value === value);
  return (
    <View>
      <Pressable onPress={() => setOpen((v) => !v)} {...a11y('button', { expanded: open })} accessibilityLabel={`${title}: ${cur?.label ?? value}`}
        style={({ pressed }) => ({ minHeight: 56, flexDirection: 'row', alignItems: 'center', gap: S.md, paddingVertical: S.sm, opacity: pressed ? 0.7 : 1 })}>
        {left}
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={T.label}>{title}</Text>
          <Text style={{ fontSize: fs(13), fontWeight: '600', color: C.accent }}>{cur?.label ?? value}</Text>
        </View>
        <Icon name={open ? 'chevUp' : 'chevDown'} color={C.muted} size={18} />
      </Pressable>
      {open && (
        <InkView style={{ marginBottom: S.sm, borderRadius: R.md, backgroundColor: C.card }}>
          {options.map((o, i) => {
            const on = o.value === value;
            return (
              <Pressable key={o.value} onPress={() => { onChange(o.value); setOpen(false); }} {...a11y('radio', { selected: on })}
                style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: S.sm, paddingVertical: 12, paddingHorizontal: 14, opacity: pressed ? 0.7 : 1 })}>
                {i > 0 && <InkLine style={{ position: 'absolute', top: -2, start: 12, end: 12 }} />}
                <View style={{ flex: 1, gap: 1 }}>
                  <Text style={{ fontSize: fs(14.5), color: on ? C.accent : C.ink, fontWeight: on ? '700' : '500' }}>{o.label}</Text>
                  {o.sub ? <Text style={T.small}>{o.sub}</Text> : null}
                </View>
                {on && <Tick size={20} />}
              </Pressable>
            );
          })}
        </InkView>
      )}
      <InkLine />
    </View>
  );
}

export function ListRow({ title, subtitle, onPress, right, left }: { title: string; subtitle?: string; onPress?: () => void; right?: ReactNode; left?: ReactNode }) {
  return (
    <Pressable onPress={onPress} accessibilityRole={onPress ? 'button' : undefined}
      style={({ pressed }) => [{ minHeight: 56, flexDirection: 'row', alignItems: 'center', gap: S.md, paddingTop: S.sm, paddingBottom: S.sm + 2, opacity: pressed && onPress ? 0.7 : 1 }]}>
      {left}
      <View style={{ flex: 1, gap: 2 }}>
        <Text style={T.label}>{title}</Text>
        {subtitle ? <Text style={T.small}>{subtitle}</Text> : null}
      </View>
      {right ?? (onPress ? <Icon name="chevron" color={C.muted} size={18} /> : null)}
      <InkLine style={{ position: 'absolute', bottom: -1, start: 0, end: 0 }} />
    </Pressable>
  );
}

/** "şimdi", "5 dk önce", "2 sa önce", "3 gün önce" */
export function ago(ms: number | undefined, t: ReturnType<typeof useI18n>['t'], lang: Lang) {
  if (!ms) return '';
  const m = Math.round((Date.now() - ms) / 60000);
  if (m < 1) return t('common.now');
  const h = Math.round(m / 60);
  return t('gates.ago', { t: m < 60 ? duration(m, lang) : h < 24 ? duration(h * 60, lang) : count(Math.round(h / 24), 'day', lang) });
}

/**
 * Metin, arayüzün değil kendi dilinin yönüne yaslanır: Arapça sağa, Türkçe ve İngilizce sola. Android sağdan sola düzende
 * "right" ile "left"i yer değiştirir (Arapça arayüzde âyet ve dualar sola yaslanıyordu, 0.28.0); web değiştirmez.
 */
export const textDir = (rtl: boolean): TextStyle => ({
  textAlign: I18nManager.isRTL ? (rtl ? 'start' : 'end') : rtl ? 'right' : 'left',
  writingDirection: rtl ? 'rtl' : 'ltr',
});

const buildT = () => ({
  // Başlıklar kalem hattıyla (hs); üstlerine fontWeight ya da fontSize yazma, başka boy gerekiyorsa `hs(n)` ver
  h1: { ...hs(25), color: C.ink } as TextStyle,
  h2: { ...hs(18), color: C.ink } as TextStyle,
  h3: { ...hs(16), color: C.ink } as TextStyle,
  /** Liste satırının, düğmenin, anahtarın adı */
  label: { ...hs(15), color: C.ink } as TextStyle,
  body: { fontSize: fs(15), lineHeight: fs(22), color: C.ink2 } as TextStyle,
  muted: { fontSize: fs(13), color: C.muted } as TextStyle,
  small: { fontSize: fs(12), color: C.muted } as TextStyle,
  // Bölüm başlığı cümle düzeninde ve palet renginde: büyük harf dönüşümü Türkçe "i"yi "I" yapıyordu
  section: { ...hs(15.5), color: C.accent, marginTop: S.sm } as TextStyle,
  arabic: { fontSize: fsAr(24), lineHeight: fsAr(40), color: C.ink, ...textDir(true) } as TextStyle,
});
/** Yazı stilleri — tema değişince aynı nesne yeni renklerle güncellenir. */
export const T = buildT();
onThemeChange(() => {
  Object.assign(T, buildT());
  Object.assign(STATUS_TONE, statusTone());
});
