package app.mataf.splash

import android.app.UiModeManager
import android.os.Build
import expo.modules.kotlin.functions.Queues
import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition

// Açılış ekranını uygulama daha yüklenmeden Android çizer: seçilen paleti ve uygulama içinden seçilen koyu temayı ancak
// önceden söylersek bilir (0.30.0). İkisini de sistem saklar. Android 12'den önce karşılığı yok, orada Kiremit rengi kalır.
class MatafSplashModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("MatafSplash")

    AsyncFunction("setSplash") { palette: String, mode: String ->
      if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) return@AsyncFunction false
      val activity = appContext.currentActivity ?: return@AsyncFunction false
      // Bulunmayan ad 0 döner: app.json'daki temaya (Kiremit) geri çevirir
      activity.splashScreen.setSplashScreenTheme(
        activity.resources.getIdentifier("MatafSplash_$palette", "style", activity.packageName)
      )
      // Koyu temanın rengi ve resmi (values-night) telefonun değil uygulamanın kipine göre seçilsin
      activity.getSystemService(UiModeManager::class.java).setApplicationNightMode(
        when (mode) {
          "dark" -> UiModeManager.MODE_NIGHT_YES
          "light" -> UiModeManager.MODE_NIGHT_NO
          else -> UiModeManager.MODE_NIGHT_AUTO
        }
      )
      return@AsyncFunction true
    }.runOnQueue(Queues.MAIN)
  }
}
