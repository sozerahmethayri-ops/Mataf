// Cihaz kaydının (AsyncStorage, SQLite) üst sınırı. Varsayılan 6 MB: mushafı internetten baştan sona okumak bile
// dolduruyordu; dolunca yeni ayraç, namaz kaydı ve ayarlar da yazılamıyordu. android/ her derlemede yeniden
// üretildiği için ayar prebuild sırasında gradle.properties'e yazılır (async-storage/android/config.gradle okur).
const { withGradleProperties } = require('expo/config-plugins');

module.exports = function withAsyncStorageSize(config, props = {}) {
  return withGradleProperties(config, (c) => {
    const item = { type: 'property', key: 'AsyncStorage_db_size_in_MB', value: String(props.megabytes || 64) };
    c.modResults = c.modResults.filter((p) => !(p.type === 'property' && p.key === item.key));
    c.modResults.push(item);
    return c;
  });
};
