// Telefonun kendi yazı boyutu ayarını (Android "Yazı tipi boyutu", iPhone "Metin Puntosu") web dışa aktarmasında taklit eder.
// Telefonda React Native bu ayarı uygulamanın yazı boyuyla çarpar; web'de karşılığı yok, bu yüzden taşmalar görünmez.
//
// Kullanım: dışa aktarılmış klasörün kopyasını yazar, sonra kopya her zamanki gibi taranır ya da çekilir.
//   node tools/web-shots/phone-font.mjs /tmp/web /tmp/web-buyuk 1.3
//   node tools/web-shots/crawl.mjs /tmp/web-buyuk tr 360
import fs from 'node:fs';
import path from 'node:path';

const [WEB, OUT, SCALE = '1.3'] = process.argv.slice(2);
if (!OUT || !(Number(SCALE) > 0)) throw new Error('Kullanım: phone-font.mjs <web klasörü> <çıktı klasörü> [çarpan=1.3]');

/** Paketin başına eklenir: yazının ve satırın boyunu çarpar (`allowFontScaling`, `maxFontSizeMultiplier` telefondaki gibi) */
const HEAD = `globalThis.__yazi=(p)=>{const f=(s)=>Array.isArray(s)?Object.assign({},...s.map(f)):s||{},s=f(p.style);if(p.allowFontScaling===false)return p.style;const k=Math.min(${SCALE},p.maxFontSizeMultiplier||9);return[p.style,s.fontSize&&{fontSize:s.fontSize*k},s.lineHeight&&{lineHeight:s.lineHeight*k}]};`;

fs.cpSync(WEB, OUT, { recursive: true });
let hits = 0;
for (const f of fs.readdirSync(OUT, { recursive: true }).map(String).filter((x) => x.endsWith('.js') && x.includes('_expo'))) {
  const file = path.join(OUT, f), js = fs.readFileSync(file, 'utf8');
  const next = js.replace(/\bfontScale:1\b/g, () => { hits += 1; return `fontScale:${SCALE}`; })
    .replace(/(\.(?:textMultiLine|placeholder),)(\w+)\.style,/g, (_, a, p) => { hits += 1; return `${a}__yazi(${p}),`; });
  if (next !== js) fs.writeFileSync(file, HEAD + next);
}
// react-native-web güncellenince kalıp değişmiş olabilir: Dimensions'ta 4, Text ve TextInput'ta 1'er yer
if (hits !== 6) throw new Error(`6 yer beklenirken ${hits} yer değişti; kalıpları react-native-web'in yeni kodundan güncelleyin`);
console.log(`${OUT}: telefon yazısı × ${SCALE}`);
