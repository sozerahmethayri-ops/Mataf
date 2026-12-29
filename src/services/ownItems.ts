// Hazırlık listesine kullanıcının eklediği maddeler (0.30.0, kayıt: trip:own). İşaretleri öbür maddelerle birlikte
// trip:checklist'te durur (own.<id>). React'sız; scripts/check-logic.ts dener.
export type OwnItem = { id: string; text: string };

export const OWN_MAX = 50;
const TEXT_MAX = 80;
const tidy = (s: string) => s.replace(/\s+/g, ' ').trim().slice(0, TEXT_MAX);

/** Kayıttan okunan liste: bozuk ve tekrar eden kayıtlar atlanır */
export function cleanOwn(raw: unknown): OwnItem[] {
  if (!Array.isArray(raw)) return [];
  const out: OwnItem[] = [];
  for (const x of raw as Partial<OwnItem>[]) {
    if (!x || typeof x.id !== 'string' || typeof x.text !== 'string') continue;
    const text = tidy(x.text);
    if (text && !out.some((o) => o.id === x.id)) out.push({ id: x.id, text });
  }
  return out.slice(0, OWN_MAX);
}

/** Yeni madde; boş ya da listede olan yazı eklenmez (liste aynen döner) */
export function addOwn(list: OwnItem[], text: string, now: number): OwnItem[] {
  const t = tidy(text);
  const same = (a: string) => a.toLocaleLowerCase('tr') === t.toLocaleLowerCase('tr');
  if (!t || list.length >= OWN_MAX || list.some((o) => same(o.text))) return list;
  let id = now.toString(36);
  while (list.some((o) => o.id === id)) id += 'x';
  return [...list, { id, text: t }];
}
