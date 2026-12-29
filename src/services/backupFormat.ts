// Yedek dosyasının biçimi (saf; testlerde kullanılır).
export type Backup = { app: 'MATAF'; version: string; at: string; data: Record<string, string> };

/** Yedeğe girmeyen anahtarlar: ağ önbelleği, yarım oturumlar, çevrimdışı paket dizini, telefonun son yeri, hata ve güncelleme kaydı, bu telefonun izin uyarısı. */
export const SKIP = (k: string) => ['cache:', 'offline:', 'place:', 'errors:', 'update:', 'widget:'].some((p) => k.startsWith(p)) || ['tawaf:session', 'say:session', 'adhan:blockedHint'].includes(k);

/** Ezan kaydı yedekte yalnız dosya yoluyla durur; başka telefonda o dosya olmadığından yol geri yüklenmez. */
export function forThisPhone(key: string, value: string): string {
  if (key !== 'adhan:prefs') return value;
  try {
    const p = JSON.parse(value) as Record<string, unknown>;
    delete p.lat;
    delete p.lng;
    return JSON.stringify({ ...p, adhanUri: '', adhanName: '' });
  } catch {
    return value;
  }
}

export function parseBackup(text: string): Backup {
  const b = JSON.parse(text) as Partial<Backup>;
  if (b.app !== 'MATAF' || !b.data || typeof b.data !== 'object') throw new Error('MATAF yedeği değil');
  for (const v of Object.values(b.data)) if (typeof v !== 'string') throw new Error('bozuk yedek');
  return b as Backup;
}
