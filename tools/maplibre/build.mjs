// MapLibre GL JS'i ve sağdan sola yazı eklentisini uygulamaya gömülecek tek parçaya (<style> + <script>) çevirir:
// assets/maplibre/maplibre-gl-<sürüm>.html. Harita sayfası bu parçayı satır içi yükler; kütüphane için CDN'e (unpkg,
// jsdelivr) gerek kalmaz. Eklenti (mapbox-gl-rtl-text) Arapça harfleri birleştirir ve sağdan sola dizer; o olmadan
// haritadaki Arapça adlar ayrık ve ters çizilir (0.28.0).
// Kullanım:
//   cd "$(mktemp -d)" && npm pack maplibre-gl@5.24.1 && tar xzf maplibre-gl-5.24.1.tgz && mv package maplibre
//   npm pack @mapbox/mapbox-gl-rtl-text@0.3.0 && tar xzf mapbox-mapbox-gl-rtl-text-0.3.0.tgz && mv package rtl
//   node tools/maplibre/build.mjs <o klasör>/maplibre <o klasör>/rtl
// Sürümler src/components/onlineMapHtml.ts'teki MAPLIBRE_VERSION ve RTL_VERSION ile aynı olmalı.
// Lisans: MapLibre BSD-3-Clause (dosya başında), eklenti BSD-2-Clause + ICU (assets/maplibre/LICENSE-rtl-text.md).
import { copyFileSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [pkg, rtlPkg] = process.argv.slice(2);
if (!pkg || !rtlPkg) {
  console.error('kullanım: node tools/maplibre/build.mjs <maplibre-gl paket klasörü> <mapbox-gl-rtl-text paket klasörü>');
  process.exit(1);
}
const versionOf = (dir) => JSON.parse(readFileSync(join(dir, 'package.json'), 'utf8')).version;
const version = versionOf(pkg);
const js = readFileSync(join(pkg, 'dist', 'maplibre-gl.js'), 'utf8');
const css = readFileSync(join(pkg, 'dist', 'maplibre-gl.css'), 'utf8');
const rtl = readFileSync(join(rtlPkg, 'dist', 'mapbox-gl-rtl-text.js'), 'utf8');
// Satır içi betikte HTML ayrıştırıcısını şaşırtacak diziler olmamalı
for (const [name, text] of [['maplibre-gl.js', js], ['mapbox-gl-rtl-text.js', rtl]]) {
  for (const bad of ['</script', '<!--', '<script']) if (text.toLowerCase().includes(bad)) throw new Error(`${name} içinde ${bad}`);
}
if (css.toLowerCase().includes('</style')) throw new Error('maplibre-gl.css içinde </style');
const dir = join(process.cwd(), 'assets', 'maplibre');
const out = join(dir, `maplibre-gl-${version}.html`);
// Eklenti sayfada çalışmaz, MapLibre'nin işçisine (worker) verilir: bu yüzden düz metin bloğunda durur
const note = `/* mapbox-gl-rtl-text ${versionOf(rtlPkg)} (c) 2017 Mapbox, BSD-2-Clause; ICU (c) Unicode, Inc. */`;
writeFileSync(out, `<style>${css}</style>\n<script>${js}</script>\n<script type="text/plain" id="rtl-text">${note}\n${rtl}</script>\n`);
copyFileSync(join(rtlPkg, 'LICENSE.md'), join(dir, 'LICENSE-rtl-text.md'));
console.log(out, Math.round((js.length + css.length + rtl.length) / 1024), 'KB');
