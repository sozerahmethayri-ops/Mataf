// Açılış ekranı her palet için kendi kâğıdında: app.json'da verilen her palete (açık ve koyu zemin) bir açılış teması üretir.
// Hangisinin kullanılacağını uygulama çalışırken modules/mataf-splash seçer. Kiremit burada yok: o, expo-splash-screen'in
// kendi teması (app.json). Renkler src/constants/theme.ts ile aynı kalsın diye scripts/check-logic.ts karşılaştırır.
const { AndroidConfig, withAndroidColors, withAndroidColorsNight, withAndroidStyles } = require('expo/config-plugins');

const PREFIX = 'MatafSplash_';

module.exports = function withPaletteSplash(config, papers = {}) {
  const ids = Object.keys(papers);
  const setColors = (tone) => (c) => {
    for (const id of ids) {
      c.modResults = AndroidConfig.Colors.assignColorValue(c.modResults, { name: `splash_${id}`, value: papers[id][tone] });
    }
    return c;
  };
  config = withAndroidColors(config, setColors('light'));
  config = withAndroidColorsNight(config, setColors('dark'));
  return withAndroidStyles(config, (c) => {
    const { resources } = c.modResults;
    resources.style = [
      ...(resources.style ?? []).filter(({ $ }) => !$.name.startsWith(PREFIX)),
      ...ids.map((id) => ({
        $: { name: PREFIX + id, parent: 'Theme.App.SplashScreen' },
        item: [{ $: { name: 'windowSplashScreenBackground' }, _: `@color/splash_${id}` }],
      })),
    ];
    return c;
  });
};
