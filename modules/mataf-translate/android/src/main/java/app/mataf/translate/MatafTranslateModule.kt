package app.mataf.translate

import com.google.mlkit.common.model.DownloadConditions
import com.google.mlkit.common.model.RemoteModelManager
import com.google.mlkit.nl.translate.TranslateLanguage
import com.google.mlkit.nl.translate.TranslateRemoteModel
import com.google.mlkit.nl.translate.Translation
import com.google.mlkit.nl.translate.Translator
import com.google.mlkit.nl.translate.TranslatorOptions
import expo.modules.kotlin.Promise
import expo.modules.kotlin.exception.CodedException
import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition

// Telefonda çeviri (0.27.0, canlı hutbe çevirisi): Google ML Kit Translate. Her dilin modeli (~30 MB) bir kez indirilir,
// sonra çeviri internetsiz çalışır; metin telefondan çıkmaz. İngilizce modeli telefonda hazırdır.
class MatafTranslateModule : Module() {
  private val translators = mutableMapOf<String, Translator>()

  private fun lang(code: String): String =
    TranslateLanguage.fromLanguageTag(code) ?: throw CodedException("ERR_LANG", "Desteklenmeyen dil: $code", null)

  private fun translator(from: String, to: String): Translator =
    translators.getOrPut("$from>$to") {
      Translation.getClient(TranslatorOptions.Builder().setSourceLanguage(lang(from)).setTargetLanguage(lang(to)).build())
    }

  override fun definition() = ModuleDefinition {
    Name("MatafTranslate")

    // İki dilin modeli de telefonda mı
    AsyncFunction("isReady") { from: String, to: String, promise: Promise ->
      val need = listOf(lang(from), lang(to)).filter { it != TranslateLanguage.ENGLISH }
      RemoteModelManager.getInstance().getDownloadedModels(TranslateRemoteModel::class.java)
        .addOnSuccessListener { models ->
          val have = models.map { it.language }.toSet()
          promise.resolve(need.all { it in have })
        }
        .addOnFailureListener { e -> promise.reject(CodedException("ERR_MODELS", e.message ?: "models", e)) }
    }

    // Eksik modeli indir (wifiOnly: yalnız Wi-Fi'da)
    AsyncFunction("prepare") { from: String, to: String, wifiOnly: Boolean, promise: Promise ->
      val cond = DownloadConditions.Builder().apply { if (wifiOnly) requireWifi() }.build()
      translator(from, to).downloadModelIfNeeded(cond)
        .addOnSuccessListener { promise.resolve(true) }
        .addOnFailureListener { e -> promise.reject(CodedException("ERR_DOWNLOAD", e.message ?: "download", e)) }
    }

    AsyncFunction("translate") { text: String, from: String, to: String, promise: Promise ->
      translator(from, to).translate(text)
        .addOnSuccessListener { out -> promise.resolve(out) }
        .addOnFailureListener { e -> promise.reject(CodedException("ERR_TRANSLATE", e.message ?: "translate", e)) }
    }

    OnDestroy {
      translators.values.forEach { it.close() }
      translators.clear()
    }
  }
}
