// Seçili, işaretli ve açık durumunun web karşılığı. react-native-web `accessibilityState`'i yok sayar: iPhone'da
// VoiceOver hangi sekmenin, şıkkın ya da günün seçili olduğunu söylemiyordu (0.28.0). Ekranlar bunu `a11y` ile
// kullanır (components/ui). React'sız; scripts/check-logic.ts dener.
import type { AccessibilityRole, AccessibilityState } from 'react-native';

export function ariaState(role: AccessibilityRole | undefined, s: AccessibilityState): Record<string, boolean> {
  const out: Record<string, boolean> = {};
  if (role === 'radio' || role === 'checkbox' || role === 'switch') out['aria-checked'] = !!(s.checked ?? s.selected);
  else if (role === 'tab') out['aria-selected'] = !!s.selected;
  else if (role === 'button' && s.selected != null) out['aria-pressed'] = s.selected;
  if (s.expanded != null) out['aria-expanded'] = s.expanded;
  if (s.disabled) out['aria-disabled'] = true;
  return out;
}
