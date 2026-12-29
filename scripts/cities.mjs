#!/usr/bin/env node
// Vakit yeri listesi (src/data/cities.ts): Türkiye'nin 81 ili ve ilçeleri, dünyanın büyük şehirleri, üç dilde ad ve saat dilimi.
// Girdi: osm-fetch iş akışının üç sonucu (sorgular scripts/osm-3d.md → "Vakit yeri: iller, ilçeler, şehirler").
// Saat dilimi koordinattan bulunur: npm @photostructure/tz-lookup (CC0) yalnız burada kullanılır, uygulamaya girmez;
// ülkeyle uyuşmayan dilim (sınır şehirleri) aynı ülkenin en yakın şehrininkiyle değiştirilir. Ülke adları Unicode CLDR (Intl).
// Kullanım: node scripts/cities.mjs iller.json dunya.json merkezler.json <tz-lookup/tz.js> > src/data/cities.ts
// Veri © OpenStreetMap katkıcıları, ODbL 1.0.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const [provFile, worldFile, centreFile, tzFile] = process.argv.slice(2);
const load = (f) => JSON.parse(readFileSync(f, 'utf8')).elements;
const tzLookup = createRequire(import.meta.url)(resolve(tzFile));
const note = (...x) => console.error(...x);
const km = (a, b) => {
  const r = Math.PI / 180;
  const h = Math.sin(((b.lat - a.lat) * r) / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(((b.lng - a.lng) * r) / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(h));
};
const clean = (s) => (s ?? '').replace(/[;|`\n\\_]/g, ' ').replace(/'/g, '’').replace(/\s+/g, ' ').trim();
/** Arapça ad harekesiz ve ayraçsız: "سوجو (مدينة)" → "سوجو" */
const arabic = (s) => clean((s ?? '').replace(/[\u064b-\u0652]/g, '').replace(/\s*\([^)]*\)/g, ''));
const LATIN = /^[\u0020-\u02ff\u1e00-\u1eff‘’–]+$/;

// ── Türkiye ──
const provEls = load(provFile);
const centreEls = load(centreFile);
const nodes = new Map();
for (const e of [...provEls, ...centreEls]) if (e.type === 'node' && e.tags) nodes.set(e.id, e);
/** Merkez düğümünün hangi ilde olduğu: il satırından sonra gelen düğüm kimlikleri */
const provinceOf = new Map();
const arOf = new Map();
let cur = null;
for (const e of provEls) {
  if (e.type === 'relation' && e.tags?.admin_level === '4') { cur = e.tags.name; if (e.tags['name:ar']) arOf.set(cur, e.tags['name:ar']); }
  else if (cur && e.type === 'node' && !e.tags) provinceOf.set(e.id, cur);
}
/** Merkezi işaretli olmayan ilçeler: sınırının içindeki yerleşimler (üçüncü sorgu) */
const inside = new Map();
let rel = null;
cur = null;
for (const e of centreEls) {
  if (e.type === 'relation' && !e.tags) { rel = e.id; inside.set(rel, []); }
  else if (e.type === 'il') { cur = e.tags.n; rel = null; }
  else if (e.type === 'node' && e.tags) { if (rel) inside.get(rel).push(e); }
  else if (e.type === 'node' && cur) provinceOf.set(e.id, cur);
}
const plain = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const provinces = new Map();
for (const r of provEls.filter((e) => e.type === 'relation' && e.tags?.admin_level === '6')) {
  const member = (r.members ?? []).filter((m) => m.type === 'node');
  const ref = (member.find((m) => m.role === 'admin_centre') ?? member.find((m) => m.role === 'label'))?.ref;
  const name = r.tags.name.replace(/ Merkez$/, '');
  const node = nodes.get(ref) ?? (inside.get(r.id) ?? []).find((x) => plain(x.tags.name) === plain(name));
  const prov = node && provinceOf.get(node.id);
  if (!prov || !LATIN.test(name)) { if (LATIN.test(name)) note('atlandı:', name); continue; }
  const p = provinces.get(prov) ?? { name: prov, centre: null, towns: [] };
  provinces.set(prov, p);
  const row = { name, lat: node.lat, lng: node.lon, ar: r.tags['name:ar'] || node.tags['name:ar'] || '' };
  if (/ Merkez$/.test(r.tags.name)) p.centre = row; else p.towns.push(row);
}
// Büyükşehirlerde "Merkez" ilçesi yok: ilin kendi adını taşıyan şehir, yoksa merkez ilçe
const CENTRE = { Hatay: 'Antakya', Kocaeli: 'İzmit', Sakarya: 'Adapazarı' };
const worldEls = load(worldFile);
const country = new Map();
cur = null;
for (const e of worldEls) {
  if (e.type === 'k') cur = e.tags.iso;
  else if (e.type === 'node') country.set(e.id, country.has(e.id) ? 'UA' : cur); // iki ülkede görünen: Kırım (BM kararı: Ukrayna)
}
const world = worldEls.filter((e) => e.type === 'c').map((e) => ({ ...e.tags, cc: country.get(e.id) ?? '', lat: e.geometry.coordinates[1], lng: e.geometry.coordinates[0] }));
for (const p of provinces.values()) {
  const own = CENTRE[p.name] ? p.towns.find((x) => x.name === CENTRE[p.name]) : world.find((c) => c.cc === 'TR' && c.pl === 'city' && plain(c.n) === plain(p.name));
  p.centre ??= own;
  if (!p.centre) note('merkezi yok:', p.name);
  p.ar = arOf.get(p.name) || own?.ar || p.centre?.ar || '';
}
const byName = (a, b) => a.name.localeCompare(b.name, 'tr');
const pos = (x) => `${x.lat.toFixed(2)};${x.lng.toFixed(2)}`;
const tr = [];
for (const p of [...provinces.values()].sort(byName)) {
  tr.push([clean(p.name), pos(p.centre), arabic(p.ar)].join(';'));
  for (const d of p.towns.sort(byName)) tr.push(`-${[clean(d.name), pos(d), arabic(d.ar)].join(';')}`);
}
note('il', provinces.size, 'ilçe', tr.length - provinces.size);

// ── Dünya ──
/** Uygulamayı kullananların çok olduğu ülkelerde nüfusu 50 binden çok olan her yer; ötekilerde (FAR) büyük şehirler ve başkentler. Gerisini Photon araması bulur */
const NEAR = new Set(('DE NL FR BE AT GB SE CH DK NO FI IE LU LI IT ES PT GR BG RO MK XK BA AL ME RS HR SI HU CZ SK PL CY MT AZ GE AM KZ UZ TM KG TJ ' +
  'SA AE QA KW BH OM YE IQ SY LB JO PS IL EG LY TN DZ MA SD MR IR AF PK BD MY ID BN MV UA BY MD RU NG SN ML NE TD SO DJ KM GM GN SL CI BF GH TZ KE ET ER UG ZA US CA AU NZ SG').split(' '));
/** Büyük ve uzak ülkelerde küçük yerler listeyi şişirir */
const BIG = { US: 1e5, RU: 1e5, ID: 1.5e5, IR: 1e5, PK: 1e5, BD: 1e5, NG: 1e5, ZA: 1e5, UA: 1e5, GB: 7e4, IT: 7e4, ES: 7e4, PL: 1e5, RO: 7e4, CA: 1e5, EG: 6e4, DZ: 6e4, KZ: 6e4, UZ: 6e4, CI: 1e5, TD: 6e4, NE: 6e4, ML: 6e4 };
const FAR = { CN: 1.5e6, IN: 5e5, BR: 6e5, JP: 5e5, MX: 6e5, KR: 6e5, VE: 6e5, CO: 6e5, PH: 5e5, KP: 1e6, TW: 6e5, AR: 5e5, VN: 5e5 };
const people = (c) => Number(String(c.p).replace(/[^0-9]/g, '')) || 0;
const DROP = new Set(['Beitar Ilit', /* Urumçi'nin semtleri */ 'Shuimogou', 'Toutunhe']);
const kept = world.filter((c) => c.cc !== 'TR' && !DROP.has(c.en)).filter((c) => {
  const n = people(c);
  if (c.cap === 'yes' || c.cap === '2') return true;
  // Doğu Türkistan'ın Türkçe adı olan şehirleri (Kaşgar, Turfan, Hotan) Çin'in büyük şehir sınırına takılmasın
  if (c.cc === 'CN' && c.tr && c.lat > 34 && c.lng < 96) return n >= 3e5;
  if (!NEAR.has(c.cc)) return n >= (FAR[c.cc] ?? 3e5);
  return n >= (BIG[c.cc] ?? 5e4) || (!n && c.pl === 'city' && !BIG[c.cc] && !!c.en);
});
// Kuzey Kıbrıs'ın şehirleri küçük ama Türkiye'den çok gidilir
const CYPRUS = { Girne: 'Kyrenia', Gazimağusa: 'Famagusta', Güzelyurt: 'Morphou', İskele: 'Trikomo', Lefke: 'Lefka' };
for (const e of centreEls) {
  if (e.type !== 'node' || !e.tags || !(e.lat > 35 && e.lat < 35.72 && e.lon > 32.6 && e.lon < 34.65)) continue;
  const en = CYPRUS[e.tags.name];
  if (en && !kept.some((c) => c.n === e.tags.name)) kept.push({ n: e.tags.name, tr: e.tags.name, en, ar: e.tags['name:ar'], p: '30000', cc: 'CY', lat: e.lat, lng: e.lon });
}
/**
 * Saati aynı olan, eski telefonların da bildiği dilim: yeni eklenen adı (Europe/Kyiv) telefon tanımaz; son yıllarda kuralı
 * değişen ülkede (Kazakistan 2024, Suriye ve Ürdün 2022, Meksika 2022, Paraguay 2024) güncellenmemiş telefon bir saat yanılır.
 */
const STABLE = {
  'Europe/Kyiv': 'Europe/Kiev', 'America/Nuuk': 'America/Godthab', 'Asia/Famagusta': 'Asia/Nicosia', 'Africa/Juba': 'Africa/Khartoum',
  'Asia/Damascus': 'Asia/Riyadh', 'Asia/Amman': 'Asia/Riyadh', 'America/Asuncion': 'America/Argentina/Buenos_Aires', 'America/Ciudad_Juarez': 'America/Denver',
  'America/Mexico_City': 'America/Guatemala', 'America/Merida': 'America/Guatemala', 'America/Monterrey': 'America/Guatemala', 'America/Chihuahua': 'America/Guatemala', 'America/Mazatlan': 'America/Phoenix',
  ...Object.fromEntries(['Almaty', 'Qostanay', 'Qyzylorda', 'Aqtobe', 'Aqtau', 'Atyrau', 'Oral'].map((z) => [`Asia/${z}`, 'Asia/Tashkent'])),
  ...Object.fromEntries(['Kirov', 'Volgograd'].map((z) => [`Europe/${z}`, 'Europe/Moscow'])),
  ...Object.fromEntries(['Astrakhan', 'Saratov', 'Ulyanovsk'].map((z) => [`Europe/${z}`, 'Europe/Samara'])),
  ...Object.fromEntries(['Barnaul', 'Tomsk', 'Novokuznetsk', 'Novosibirsk'].map((z) => [`Asia/${z}`, 'Asia/Krasnoyarsk'])),
};
/** Uygulamanın kendi yazımı; eskisi aramada kalır. İran'daki Kuds'un Türkçe adı OSM'de "Kudüs" */
const NAMES = {
  Mecca: [{ en: 'Makkah' }, 'Mecca'], Medina: [{ en: 'Madinah' }, 'Medina'], Qods: [{ tr: 'Kuds' }],
  Marrakesh: [{ tr: 'Marakeş' }, 'Marrakech / Merakeş'], Ulaanbaatar: [{ tr: 'Ulanbator' }, 'Ulan Batur'], Dammam: [{ tr: 'Dammam' }, 'Ad Dammam'], 'Al Ahsa': [{ tr: 'Ahsa' }, 'El Ahsa'],
};
const zoneCountry = new Map();
for (const l of readFileSync('/usr/share/zoneinfo/zone.tab', 'utf8').split('\n')) if (l && !l.startsWith('#')) { const f = l.split('\t'); zoneCountry.set(f[2], f[0]); }
const rows = [];
for (const c of kept.sort((a, b) => people(b) - people(a))) {
  // Fas'ta ad üç yazıyla birlikte yazılır ("Kénitra ⵇⵏⵉⵟⵔⴰ القنيطرة"): Latin ve Arap harfli parçaları ayrılır
  const mixed = clean(c.n);
  const latin = (mixed.match(/[\u0020-\u02ff\u1e00-\u1eff‘’–]+/g) ?? []).map((x) => x.replace(/^[\s/-]+|[\s/-]+$/g, '')).sort((a, b) => b.length - a.length)[0] ?? '';
  const native = LATIN.test(mixed) || !latin ? mixed : latin;
  const simple = LATIN.test(native) ? native.replace(/\s*[/]\s*/g, ' / ') : '';
  const [own, extra] = NAMES[c.en] ?? [];
  const en = own?.en ?? (clean(c.en) || simple);
  const turkish = own?.tr ?? (clean(c.tr) || simple || en);
  if (!en) { note('adı yok:', native, c.cc); continue; }
  const ar = arabic(c.ar) || arabic((mixed.match(/[\u0600-\u06ff\s]+/g) ?? []).sort((a, b) => b.length - a.length)[0]);
  if (rows.some((r) => (r.en === en || r.native === native) && km(r, c) < 25)) continue;
  const zone = tzLookup(c.lat, c.lng);
  // Kudüs ve Batı Sahra'nın ülkesi yazılmaz (statüleri tartışmalı); Batı Şeria ve Gazze OSM'de ülke sınırının dışında kalır
  const cc = c.en === 'Jerusalem' || zone === 'Africa/El_Aaiun' ? '' : c.cc || 'PS';
  rows.push({ cc, lat: c.lat, lng: c.lng, tr: turkish, en, ar, native: extra ?? native, zone: zone === 'Africa/El_Aaiun' ? 'Africa/Casablanca' : zone });
}
let moved = 0;
for (const r of rows) {
  const z = zoneCountry.get(r.zone);
  if (!r.cc || !z || z === r.cc) continue;
  // Ülkenin kendi dilimi olan en yakın şehri; ülkenin hiç dilimi yoksa (Kosova → Belgrad) bulunan kalır
  const near = rows.filter((x) => x.cc === r.cc && zoneCountry.get(x.zone) === r.cc).sort((a, b) => km(a, r) - km(b, r))[0];
  if (near && near.zone !== r.zone) { moved++; r.zone = near.zone; }
}
note('şehir', rows.length, 'dilimi düzeltilen', moved, 'Arapça adı olmayan', rows.filter((r) => !r.ar).length);
const zones = ['Europe/Istanbul', ...new Set(rows.map((r) => STABLE[r.zone] ?? r.zone).filter((z) => z !== 'Europe/Istanbul'))];
const codes = [...new Set(rows.map((r) => r.cc).filter(Boolean))].sort();
const names = ['tr', 'en', 'ar'].map((l) => new Intl.DisplayNames(l, { type: 'region', style: 'short' }));
/** CLDR'nin kısa adı anlaşılmayanlar */
const COUNTRY = { GB: ['Birleşik Krallık', 'UK', 'المملكة المتحدة'], CI: ['Fildişi Sahili', 'Ivory Coast', 'ساحل العاج'] };
const cities = rows.map((r) => {
  const f = [r.cc, zones.indexOf(STABLE[r.zone] ?? r.zone), pos(r), r.tr, r.en === r.tr ? '' : r.en, r.ar, LATIN.test(r.native) && r.native !== r.tr && r.native !== r.en ? r.native : ''];
  return f.join(';').replace(/;+$/, '');
});

process.stdout.write(`// Üretilen dosya, elle değiştirilmez: scripts/cities.mjs (${new Date().toISOString().slice(0, 10)}).
// Yer adları ve konumları © OpenStreetMap katkıcıları, ODbL 1.0; ülke adları Unicode CLDR.

/** Saat dilimleri; şehir satırı buradaki sırasını yazar */
export const CITY_ZONES = '${zones.join('|')}';

/** Ülke satırı: kod;Türkçe;İngilizce;Arapça */
export const CITY_COUNTRIES = \`${codes.map((c) => [c, ...(COUNTRY[c] ?? names.map((n) => clean(n.of(c))))].join(';')).join('\n')}\`;

/** Türkiye: il satırı "ad;enlem;boylam;Arapça adı", altında "-" ile ilçeleri; ikisi de alfabe sırasında */
export const TR_CITIES = \`${tr.map((x) => x.replace(/;+$/, '')).join('\n')}\`;

/** Dünya, nüfusa göre: "ülke;dilim;enlem;boylam;Türkçe;İngilizce (aynıysa boş);Arapça;yerel ad (ikisinden de farklıysa)" */
export const WORLD_CITIES = \`${cities.join('\n')}\`;
`);
