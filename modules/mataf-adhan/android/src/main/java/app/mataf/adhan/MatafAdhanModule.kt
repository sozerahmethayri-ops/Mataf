package app.mataf.adhan

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.ContentResolver
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.net.Uri
import android.os.Build
import expo.modules.kotlin.exception.Exceptions
import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition

/** Kullanıcının kaydını çalan kanalların ortak ön eki (src/services/adhanPlan.ts, OWN_CHANNEL) */
internal const val OWN_CHANNEL = "ezan-kendi-"

/**
 * Bildirim sesini uygulama değil sistemin arayüzü (com.android.systemui) çalar: dosyayı okuyabilmesi için izin verilir.
 * İzin telefon yeniden başlayınca düşer; MatafAdhanPackage uygulama her kalktığında yeniler.
 */
internal fun letSystemRead(context: Context, sound: Uri?) {
  if (sound?.scheme != ContentResolver.SCHEME_CONTENT) return
  runCatching { context.grantUriPermission("com.android.systemui", sound, Intent.FLAG_GRANT_READ_URI_PERMISSION) }
}

// Uygulama kapalıyken ezanın tamamı (0.30.0). expo-notifications kanal sesini yalnız uygulamaya gömülü dosyadan
// seçebiliyor; kullanıcının seçtiği kayıt için kanalı burada kuruyoruz. Android bildirim sesini sonuna kadar çalar,
// bildirime dokununca ya da bildirim kaldırılınca keser; ön plan servisi gerekmez.
class MatafAdhanModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("MatafAdhan")

    AsyncFunction("createChannel") { id: String, name: String, sound: Uri ->
      if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return@AsyncFunction false
      val context = appContext.reactContext ?: throw Exceptions.ReactContextLost()
      val manager = context.getSystemService(NotificationManager::class.java)
      letSystemRead(context, sound)
      manager.createNotificationChannel(
        NotificationChannel(id, name, NotificationManager.IMPORTANCE_HIGH).apply {
          setSound(
            sound,
            AudioAttributes.Builder()
              .setUsage(AudioAttributes.USAGE_NOTIFICATION)
              .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
              .build()
          )
          enableVibration(true)
          vibrationPattern = longArrayOf(0, 400, 250, 400)
          lockscreenVisibility = Notification.VISIBILITY_PUBLIC
        }
      )
      return@AsyncFunction manager.getNotificationChannel(id)?.sound == sound
    }
  }
}
