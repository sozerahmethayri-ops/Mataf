import { useState, type ReactNode } from 'react';
import { ActivityIndicator, I18nManager, Platform, Pressable, ScrollView, Switch, Text, TextInput, View, type AccessibilityRole, type AccessibilityState, type StyleProp, type TextStyle, type ViewStyle } from 'react-native';
import { SafeAreaView, useSafeAreaInsets } from 'react-native-safe-area-context';

import { C, R, S, fs, fsAr, onThemeChange, shadow } from '@/constants/theme';
import { useI18n } from '@/i18n';
import { count, duration } from '@/i18n/format';
import type { Key, Lang } from '@/i18n/strings';
import { ariaState } from '@/services/ariaState';
import { goBack } from '@/services/goBack';
import type { ShownStatus } from '@/services/reports';
import { Icon, type IconName } from './Icon';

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
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }} edges={['top', 'left', 'right']}>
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
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: S.md, paddingTop: S.sm }}>
      {back && (
        <IconBtn name="back" label={t('common.back')} onPress={goBack} />
      )}
      <View style={{ flex: 1 }}>
        <Text style={[T.h1, { textAlign }, back && { fontSize: fs(20) }]} accessibilityRole="header">{title}</Text>
        {subtitle ? <Text style={[T.muted, { textAlign }]}>{subtitle}</Text> : null}
      </View>
      {right}
    </View>
  );
}

export function IconBtn({ name, label, onPress, tint = C.surface, color = C.ink, size = 44, elevated }: { name: IconName; label: string; onPress?: () => void; tint?: string; color?: string; size?: number; elevated?: boolean }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={label} onPress={onPress} hitSlop={6}
      style={({ pressed }) => [{ width: size, height: size, borderRadius: size / 2, backgroundColor: tint, alignItems: 'center', justifyContent: 'center', opacity: pressed ? 0.7 : 1 }, elevated && shadow]}>
      <Icon name={name} color={color} size={20} />
    </Pressable>
  );
}

export function Btn({ title, onPress, kind = 'primary', icon, style, disabled }: { title: string; onPress?: () => void; kind?: 'primary' | 'secondary' | 'green'; icon?: IconName; style?: StyleProp<ViewStyle>; disabled?: boolean }) {
  const bg = kind === 'primary' ? C.accent : kind === 'green' ? C.green : C.bg;
  const fg = kind === 'secondary' ? C.ink : kind === 'green' ? '#FFFFFF' : C.onAccent;
  return (
    <Pressable accessibilityRole="button" onPress={onPress} disabled={disabled}
      style={({ pressed }) => [{ minHeight: 48, borderRadius: 24, paddingHorizontal: 18, paddingVertical: 8, backgroundColor: bg, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8, opacity: disabled ? 0.5 : pressed ? 0.8 : 1 }, kind === 'secondary' && { borderWidth: 1.5, borderColor: C.borderStrong }, style]}>
      {icon && <Icon name={icon} color={fg} size={18} />}
      <Text style={{ flexShrink: 1, color: fg, fontSize: fs(15), fontWeight: '700', textAlign: 'center' }}>{title}</Text>
    </Pressable>
  );
}

/** İkincil küçük eylem: simge ve yazı, çerçevesiz (ör. "Son taşı geri al", "Bu kişiyi sil") */
export function TextBtn({ title, icon, onPress, color = C.ink2, style }: { title: string; icon?: IconName; onPress: () => void; color?: string; style?: StyleProp<ViewStyle> }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" style={({ pressed }) => [{ alignSelf: 'center', minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8, paddingHorizontal: 12, opacity: pressed ? 0.7 : 1 }, style]}>
      {icon && <Icon name={icon} size={16} color={color} />}
      <Text style={{ flexShrink: 1, fontSize: fs(14), fontWeight: '700', color }}>{title}</Text>
    </Pressable>
  );
}

export function Chip({ label, active, onPress, dot }: { label: string; active?: boolean; onPress?: () => void; dot?: string }) {
  return (
    <Pressable {...a11y('button', { selected: !!active })} onPress={onPress} hitSlop={4}
      style={[{ minHeight: 44, paddingHorizontal: 16, paddingVertical: 6, borderRadius: 22, flexDirection: 'row', alignItems: 'center', gap: 6 }, active ? { backgroundColor: C.accent } : { backgroundColor: C.bg, borderWidth: 1, borderColor: C.borderStrong }]}>
      {dot && <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: active ? C.onAccent : dot }} />}
      <Text style={{ flexShrink: 1, fontSize: fs(13.5), fontWeight: active ? '700' : '500', color: active ? C.onAccent : C.ink }}>{label}</Text>
    </Pressable>
  );
}

/** Tarayıcının dikdörtgen odak çerçevesi yuvarlak kutuların içine düşüyordu; odak kutunun kenar rengiyle gösterilir. */
/**
 * Yazı alanının yazı boyu. iPhone'da Safari 16 pikselden küçük yazılı alana dokununca sayfayı yakınlaştırıp öyle
 * bırakıyor; ekran kayıyordu. Web'de en az 16.
 */
export const inputFs = (n = 15) => (Platform.OS === 'web' ? Math.max(16, fs(n)) : fs(n));

export const NO_OUTLINE = (Platform.OS === 'web' ? { outlineStyle: 'none' } : null) as TextStyle | null;

/** Arama kutusu: büyüteç, yazı alanı, temizle düğmesi (ya da `busy` iken dönen simge). */
export function SearchBox({ value, onChange, placeholder, label, busy, autoFocus, onSubmit, style }: {
  value: string; onChange: (v: string) => void; placeholder: string; label?: string; busy?: boolean; autoFocus?: boolean; onSubmit?: () => void; style?: StyleProp<ViewStyle>;
}) {
  const { t, rtl } = useI18n();
  const [on, setOn] = useState(false);
  return (
    <View style={[{ minHeight: 48, borderRadius: 24, borderWidth: 1.5, borderColor: on ? C.accent : C.borderStrong, backgroundColor: C.bg, flexDirection: 'row', alignItems: 'center', gap: 8, paddingStart: 14 }, style]}>
      <Icon name="search" size={18} color={C.muted} />
      <TextInput value={value} onChangeText={onChange} placeholder={placeholder} placeholderTextColor={C.muted} accessibilityLabel={label ?? placeholder}
        autoFocus={autoFocus} autoCorrect={false} returnKeyType="search" onSubmitEditing={onSubmit} onFocus={() => setOn(true)} onBlur={() => setOn(false)}
        style={[{ flex: 1, minWidth: 0, minHeight: 45, paddingVertical: 8, fontSize: inputFs(), color: C.ink, textAlign: textDir(rtl).textAlign }, NO_OUTLINE]} />
      {busy ? <ActivityIndicator color={C.muted} style={{ width: 44 }} /> : value ? (
        <Pressable onPress={() => onChange('')} accessibilityRole="button" accessibilityLabel={t('common.clear')} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Icon name="close" size={16} color={C.muted} />
        </Pressable>
      ) : <View style={{ width: 6 }} />}
    </View>
  );
}

export function Card({ children, style, tint }: { children: ReactNode; style?: StyleProp<ViewStyle>; tint?: string }) {
  return <View style={[{ padding: S.lg, borderRadius: R.lg, backgroundColor: tint ?? C.bg, borderWidth: tint ? 0 : 1, borderColor: C.border, gap: S.sm }, style]}>{children}</View>;
}

/**
 * Aç/kapat satırı: satırın her yeri dokunulur, küçük anahtarı tutturmak gerekmez (0.28.0). `sub` açıklama, `left` simge.
 * Anahtar yalnız görüntüdür; dokunuşu ve ekran okuyucuyu satır karşılar.
 */
export function ToggleRow({ title, sub, value, onChange, left, style }: { title: string; sub?: string; value: boolean; onChange: (v: boolean) => void; left?: ReactNode; style?: StyleProp<ViewStyle> }) {
  const web = Platform.OS === 'web' ? ({ activeThumbColor: '#FFFFFF', activeTrackColor: C.accent } as object) : {};
  return (
    <Pressable onPress={() => onChange(!value)} accessibilityLabel={sub ? `${title}. ${sub}` : title} {...a11y('switch', { checked: value })}
      style={({ pressed }) => [{ minHeight: 48, flexDirection: 'row', alignItems: 'center', gap: S.md, paddingVertical: 4, opacity: pressed ? 0.7 : 1 }, style]}>
      {left}
      <View style={{ flex: 1, gap: 2 }}>
        <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{title}</Text>
        {sub ? <Text style={T.small}>{sub}</Text> : null}
      </View>
      <View style={{ pointerEvents: 'none' }} aria-hidden {...(Platform.OS === 'web' ? { inert: true } : null)}>
        <Switch value={value} trackColor={{ true: C.accent, false: C.borderStrong }} thumbColor="#FFFFFF" ios_backgroundColor={C.borderStrong} {...web} />
      </View>
    </Pressable>
  );
}

export function SectionTitle({ children }: { children: ReactNode }) {
  return <Text style={T.section}>{children}</Text>;
}

export function Segmented<V extends string>({ value, options, onChange }: { value: V; options: { value: V; label: string }[]; onChange: (v: V) => void }) {
  return (
    <View style={{ flexDirection: 'row', padding: 4, borderRadius: 14, backgroundColor: C.surface }}>
      {options.map((o) => {
        const on = o.value === value;
        return (
          <Pressable key={o.value} {...a11y('button', { selected: on })} onPress={() => onChange(o.value)}
            style={[{ flex: 1, minHeight: 44, borderRadius: 10, paddingHorizontal: 4, paddingVertical: 6, alignItems: 'center', justifyContent: 'center' }, on && { backgroundColor: C.bg, ...shadow, shadowOpacity: 0.08, elevation: 1 }]}>
            <Text style={{ fontSize: fs(13.5), fontWeight: on ? '700' : '600', color: on ? C.accent : C.muted, textAlign: 'center' }}>{o.label}</Text>
          </Pressable>
        );
      })}
    </View>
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
    <View style={{ paddingHorizontal: 10, paddingVertical: 5, borderRadius: 12, backgroundColor: tone.bg }}>
      <Text style={{ fontSize: fs(12), fontWeight: '700', color: tone.fg }}>{t(tone.key)}</Text>
    </View>
  );
}

/** Seçim satırı: başlık + seçili değer; dokununca seçenekler açılır, seçince kapanır (uzun listeleri gizler). */
export function SelectRow<V extends string>({ title, value, options, onChange, left }: { title: string; value: V; options: { value: V; label: string; sub?: string }[]; onChange: (v: V) => void; left?: ReactNode }) {
  const [open, setOpen] = useState(false);
  const cur = options.find((o) => o.value === value);
  return (
    <View style={{ borderBottomWidth: 1, borderBottomColor: C.border }}>
      <Pressable onPress={() => setOpen((v) => !v)} {...a11y('button', { expanded: open })} accessibilityLabel={`${title}: ${cur?.label ?? value}`}
        style={({ pressed }) => ({ minHeight: 56, flexDirection: 'row', alignItems: 'center', gap: S.md, paddingVertical: S.sm, opacity: pressed ? 0.7 : 1 })}>
        {left}
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{title}</Text>
          <Text style={{ fontSize: fs(13), fontWeight: '600', color: C.accent }}>{cur?.label ?? value}</Text>
        </View>
        <Icon name={open ? 'chevUp' : 'chevDown'} color={C.muted} size={18} />
      </Pressable>
      {open && (
        <View style={{ marginBottom: S.sm, borderRadius: R.md, backgroundColor: C.surface, overflow: 'hidden' }}>
          {options.map((o, i) => {
            const on = o.value === value;
            return (
              <Pressable key={o.value} onPress={() => { onChange(o.value); setOpen(false); }} {...a11y('radio', { selected: on })}
                style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: S.sm, paddingVertical: 12, paddingHorizontal: 14, borderTopWidth: i ? 1 : 0, borderTopColor: C.border, opacity: pressed ? 0.7 : 1 })}>
                <View style={{ flex: 1, gap: 1 }}>
                  <Text style={{ fontSize: fs(14.5), color: on ? C.accent : C.ink, fontWeight: on ? '700' : '500' }}>{o.label}</Text>
                  {o.sub ? <Text style={T.small}>{o.sub}</Text> : null}
                </View>
                {on && <Icon name="check" size={16} color={C.accent} />}
              </Pressable>
            );
          })}
        </View>
      )}
    </View>
  );
}

export function ListRow({ title, subtitle, onPress, right, left }: { title: string; subtitle?: string; onPress?: () => void; right?: ReactNode; left?: ReactNode }) {
  return (
    <Pressable onPress={onPress} accessibilityRole={onPress ? 'button' : undefined}
      style={({ pressed }) => [{ minHeight: 56, flexDirection: 'row', alignItems: 'center', gap: S.md, borderBottomWidth: 1, borderBottomColor: C.border, paddingVertical: S.sm, opacity: pressed && onPress ? 0.7 : 1 }]}>
      {left}
      <View style={{ flex: 1, gap: 2 }}>
        <Text style={{ fontSize: fs(15), fontWeight: '600', color: C.ink }}>{title}</Text>
        {subtitle ? <Text style={T.small}>{subtitle}</Text> : null}
      </View>
      {right ?? (onPress ? <Icon name="chevron" color={C.muted} size={18} /> : null)}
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
  h1: { fontSize: fs(26), fontWeight: '700', color: C.ink, letterSpacing: -0.3 } as TextStyle,
  h2: { fontSize: fs(18), fontWeight: '700', color: C.ink } as TextStyle,
  h3: { fontSize: fs(16), fontWeight: '700', color: C.ink, lineHeight: fs(22) } as TextStyle,
  body: { fontSize: fs(15), lineHeight: fs(22), color: C.ink2 } as TextStyle,
  muted: { fontSize: fs(13), color: C.muted } as TextStyle,
  small: { fontSize: fs(12), color: C.muted } as TextStyle,
  // Bölüm başlığı cümle düzeninde ve palet renginde: büyük harf dönüşümü Türkçe "i"yi "I" yapıyordu
  section: { fontSize: fs(14), fontWeight: '700', color: C.accent, marginTop: S.sm } as TextStyle,
  arabic: { fontSize: fsAr(24), lineHeight: fsAr(40), color: C.ink, ...textDir(true) } as TextStyle,
});
/** Yazı stilleri — tema değişince aynı nesne yeni renklerle güncellenir. */
export const T = buildT();
onThemeChange(() => {
  Object.assign(T, buildT());
  Object.assign(STATUS_TONE, statusTone());
});
