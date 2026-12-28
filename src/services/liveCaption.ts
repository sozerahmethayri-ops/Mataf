// Canlı hutbe çevirisi (0.27.0, proje sahibinin isteği): konuşma tanımanın sonuçlarından satır listesi. Ara sonuç
// altta soluk durur; kesin sonuç listeye yeni satır olur ve çevrilir. Android'in sürekli kipinde her kesin sonuç yeni
// bir bölümdür; aynı kesin sonuç iki kez gelirse bir kez yazılır. Ses ve yazı kaydedilmez (yalnız ekranda, en çok
// MAX_LINES satır). React'sız; scripts/check-logic.ts'te test edilir.

export type CapLang = 'ar' | 'tr' | 'en';
export const CAP_LANGS: CapLang[] = ['ar', 'tr', 'en'];
/** Konuşma tanıma dili (Mescid-i Haram ve Nebevî'de hutbe Arapça) */
export const LOCALE: Record<CapLang, string> = { ar: 'ar-SA', tr: 'tr-TR', en: 'en-US' };
export const MAX_LINES = 300;

export type CapLine = { id: number; text: string; /** satırın kendi dili (dinlerken dil değişebilir) */ lang: CapLang; /** çeviri; yoksa henüz gelmedi ya da gerekmiyor */ tr?: string; at: number };
export type Caption = { lines: CapLine[]; interim: string; next: number };
export const EMPTY_CAPTION: Caption = { lines: [], interim: '', next: 1 };

const clean = (s: string) => s.replace(/\s+/g, ' ').trim();

/** Tanıma sonucu geldi: ara sonuç alttaki satıra, kesin sonuç listeye */
export function onResult(c: Caption, text: string, isFinal: boolean, at: number, lang: CapLang = 'ar'): Caption {
  const t = clean(text);
  if (!isFinal) return t === c.interim ? c : { ...c, interim: t };
  if (!t) return c.interim ? { ...c, interim: '' } : c;
  const last = c.lines[c.lines.length - 1];
  if (last && last.text === t) return { ...c, interim: '' };
  const lines = [...c.lines, { id: c.next, text: t, lang, at }];
  return { lines: lines.length > MAX_LINES ? lines.slice(lines.length - MAX_LINES) : lines, interim: '', next: c.next + 1 };
}

/** Satırın çevirisi geldi */
export function setTranslation(c: Caption, id: number, tr: string): Caption {
  const i = c.lines.findIndex((l) => l.id === id);
  if (i < 0) return c;
  const lines = c.lines.slice();
  lines[i] = { ...lines[i], tr: clean(tr) };
  return { ...c, lines };
}

/** Çeviri gerekir mi (kaynak ve hedef dil farklıysa) */
export const needsTranslation = (src: CapLang, dst: CapLang) => src !== dst;

/** Paylaşmak için düz metin: her satır, altında çevirisi */
export function captionText(c: Caption): string {
  return c.lines.map((l) => (l.tr ? `${l.text}\n${l.tr}` : l.text)).join('\n\n');
}

/** Tanıma hatası ne yapılsın: sessizlik ve zaman aşımı sessizce yeniden başlar; izin ve dil hatası durdurur */
export function errorAction(code: string): 'restart' | 'stop' | 'offline' {
  if (code === 'not-allowed' || code === 'service-not-allowed' || code === 'language-not-supported' || code === 'audio-capture') return 'stop';
  if (code === 'network') return 'offline';
  return 'restart';
}
