package app.mataf.adhan

import android.app.Application
import android.app.NotificationManager
import android.content.Context
import android.os.Build
import expo.modules.core.interfaces.ApplicationLifecycleListener
import expo.modules.core.interfaces.Package

/** Bildirim alarmı uygulamayı görünmeden kaldırır: sesin okuma izni o anda, bildirim gösterilmeden yenilenir. */
class MatafAdhanPackage : Package {
  override fun createApplicationLifecycleListeners(context: Context?): List<ApplicationLifecycleListener> =
    listOf(object : ApplicationLifecycleListener {
      override fun onCreate(application: Application?) {
        if (application == null || Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        application.getSystemService(NotificationManager::class.java)?.notificationChannels
          ?.filter { it.id.startsWith(OWN_CHANNEL) }
          ?.forEach { letSystemRead(application, it.sound) }
      }
    })
}
