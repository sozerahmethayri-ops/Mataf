// Android'in kendi yedeği (telefonun Google yedeklemesi): uygulamanın verisi 25 MB'ı aşınca sistem hiç yedeklemez. İnternetsiz
// paket tek başına ~57 MB'dı; paketi indirenin namaz takibi, kazası, hatmi ve ayarları yeni telefona geçmiyordu (0.30.0).
// Paket yeniden indirilebildiği için bulut yedeğine girmez, sınırı olmayan telefondan telefona aktarımda taşınır. Harita
// sayfasının tarayıcı verisi ikisine de girmez. Dosya biçimi: https://developer.android.com/identity/data/autobackup
// Paketin klasörü services/offline.ts ile aynı kalsın diye scripts/check-logic.ts karşılaştırır.
const fs = require('fs');
const path = require('path');
const { AndroidConfig, withAndroidManifest, withDangerousMod } = require('expo/config-plugins');

const PACK = '<exclude domain="file" path="offline"/>';
const WEB = '<exclude domain="root" path="app_webview"/>';
const xml = (body) => `<?xml version="1.0" encoding="utf-8"?>\n${body}\n`;
const FILES = {
  // Android 12 ve sonrası
  mataf_extraction_rules: xml(`<data-extraction-rules>
  <cloud-backup>
    ${PACK}
    ${WEB}
  </cloud-backup>
  <device-transfer>
    ${WEB}
  </device-transfer>
</data-extraction-rules>`),
  // Android 11 ve öncesi
  mataf_backup_rules: xml(`<full-backup-content>
  ${PACK}
  ${WEB}
</full-backup-content>`),
};

module.exports = function withBackupRules(config) {
  config = withAndroidManifest(config, (c) => {
    const app = AndroidConfig.Manifest.getMainApplicationOrThrow(c.modResults);
    app.$['android:dataExtractionRules'] = '@xml/mataf_extraction_rules';
    app.$['android:fullBackupContent'] = '@xml/mataf_backup_rules';
    return c;
  });
  return withDangerousMod(config, ['android', (c) => {
    const dir = path.join(c.modRequest.platformProjectRoot, 'app/src/main/res/xml');
    fs.mkdirSync(dir, { recursive: true });
    for (const [name, body] of Object.entries(FILES)) fs.writeFileSync(path.join(dir, `${name}.xml`), body);
    return c;
  }]);
};
