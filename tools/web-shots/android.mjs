// Android'e özgü parçaları (bildirim ayarları, kendi ezan kaydı, ana ekran kutusu satırları, çevrimdışı paket) gösteren
// bir web kopyası dışa aktarır: her zamanki web sürümünde bunlar hiç çizilmez, tarama da görmez. Yalnız görünüm içindir;
// bildirim, kutu ve indirme çalışmaz.
//
// Kullanım (~30 sn): proje kopyalanır, kopyada anahtarlar açılır; asıl dosyalara dokunulmaz.
//   node tools/web-shots/android.mjs /tmp/kopya /tmp/web-android
//   node tools/web-shots/crawl.mjs /tmp/web-android tr 320 1.35 8780 '^/(bildirimler|ayarlar|namaz-takibi|hatim|cevrimdisi|hac|hosgeldin|vakitler)$'
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.join(import.meta.dirname, '../..');
const [COPY, OUT] = process.argv.slice(2).map((p) => path.resolve(p));
if (!OUT) throw new Error('Kullanım: android.mjs <kopyanın klasörü> <çıktı klasörü>');
if (fs.existsSync(COPY)) throw new Error(`${COPY} zaten var: boş bir ad verin`);

/** dosya → [aranan, yerine] ; aranan bulunamazsa kod değişmiştir, burası da güncellenir */
const SWITCHES = {
  'src/services/adhanNotify.ts': [
    ["notificationsSupported = Platform.OS !== 'web'", 'notificationsSupported = true'],
    ['{ ask = false } = {}): Promise<ApplyResult> {', '{ ask = false } = {}): Promise<ApplyResult> {\n  if (NOTIF_KEY) return Promise.resolve({ ok: true, count: 140, first: new Date(Date.now() + 36e5) });'],
    ['export async function exactAlarmGranted(): Promise<boolean> {', 'export async function exactAlarmGranted(): Promise<boolean> {\n  return false;'],
  ],
  'src/services/adhanPlan.ts': [
    ['  enabled: false,', '  enabled: true,'],
    ["  adhanUri: '',\n  adhanName: '',", "  adhanUri: 'file:///ezan.mp3',\n  adhanName: 'ezan-mescid-i-haram-tam-kayit-2024.mp3',"],
  ],
  'src/services/ownAdhan.ts': [['ownAdhanSupported = false', 'ownAdhanSupported = true']],
  'src/services/widgetSync.ts': [['widgetPinSupported = () => false', 'widgetPinSupported = () => true'], ['widgetCount = () => 0', 'widgetCount = () => 2']],
  'src/services/offline.web.ts': [
    ['OFFLINE_SUPPORTED = false', 'OFFLINE_SUPPORTED = true'],
    ['EMPTY: OfflineIndex = {}', "EMPTY: OfflineIndex = { quran: { editions: ['tr.diyanet'], at: 1798000000000, bytes: 9e6 }, maps: { areas: ['makkah'], at: 1798000000000, bytes: 4e7, tiles: 900, remote: {} as Remote } }"],
  ],
  // Bildirim dinleyicisi tarayıcıda yok, çağrılınca hata verir
  'src/components/AdhanHost.tsx': [[/if \(!notificationsSupported\) return;/g, 'if (notificationsSupported) return;']],
  'src/components/WidgetPinRow.tsx': [['[open, setOpen] = useState(false)', '[open, setOpen] = useState(true)']],
  'src/app/bildirimler.tsx': [[/\{Platform\.OS === 'android' && \(/g, '{true && (']],
  'src/app/ayarlar.tsx': [["{Platform.OS === 'android' && (", '{true && (']],
  'src/app/hatim.tsx': [["{Platform.OS !== 'web' && (", '{true && (']],
};

fs.mkdirSync(COPY, { recursive: true });
for (const name of fs.readdirSync(ROOT)) {
  if (['node_modules', '.git', 'dist', '.expo', 'android', 'ios'].includes(name)) continue;
  fs.cpSync(path.join(ROOT, name), path.join(COPY, name), { recursive: true });
}
// Paketler sabit bağla gelir: yer kaplamaz, saniyeler sürer
execFileSync('cp', ['-al', path.join(ROOT, 'node_modules'), path.join(COPY, 'node_modules')]);
for (const [file, list] of Object.entries(SWITCHES)) {
  let code = fs.readFileSync(path.join(COPY, file), 'utf8');
  for (const [from, to] of list) {
    const next = code.replace(from, to);
    if (next === code) throw new Error(`${file}: bulunamadı: ${from}`);
    code = next;
  }
  fs.writeFileSync(path.join(COPY, file), code);
}
execFileSync('npx', ['expo', 'export', '-p', 'web', '--output-dir', OUT], { cwd: COPY, stdio: ['ignore', 'ignore', 'inherit'] });
console.log(`Android parçaları açık web kopyası: ${OUT}`);
