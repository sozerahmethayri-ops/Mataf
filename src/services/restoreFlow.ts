// Yedekten geri yükleme: dosya seçilir, sonucu söylenir, uygulama yeniden açılır. Ayarlar ve (iPhone'da ana ekrandan ilk
// açılışta) karşılama ekranı kullanır.
import { pick } from '@/i18n';
import { count, dateText } from '@/i18n/format';
import type { Key, Lang } from '@/i18n/strings';
import { importBackup } from './backup';
import { inform, showDialog } from './dialog';
import { restartApp } from './restart';

const L = {
  restore: { tr: 'Yedekten geri yükle', en: 'Restore from backup', ar: 'استعادة' },
  restored: { tr: '{d} tarihli yedekten {n} geri yüklendi. Görünmesi için uygulama yeniden başlayacak.', en: 'Restored {n} from the backup of {d}. The app will restart to show them.', ar: 'تمت استعادة {n} من نسخة {d}. سيُعاد تشغيل التطبيق لعرضها.' },
  restart: { tr: 'Yeniden başlat', en: 'Restart', ar: 'إعادة التشغيل' },
  failed: { tr: 'İşlem yapılamadı', en: 'Could not complete', ar: 'تعذّر الإتمام' },
  noRoom: { tr: 'Telefonda yer kalmadığı için {n} geri yüklenemedi. Yer açıp yeniden deneyin.', en: '{n} could not be restored because the phone is full. Free up some space and try again.', ar: 'تعذّرت استعادة {n} لامتلاء ذاكرة الهاتف. أفرغ بعض المساحة ثم أعد المحاولة.' },
  badFile: { tr: 'Bu dosya bir MATAF yedeği değil ya da bozuk. “mataf-yedek” ile başlayan dosyayı seçin.', en: 'This file is not a MATAF backup or it is damaged. Pick the file whose name starts with “mataf-yedek”.', ar: 'هذا الملف ليس نسخة MATAF أو أنه تالف. اختر الملف الذي يبدأ اسمه بـ «mataf-yedek».' },
};

export function restoreFromFile(t: (key: Key) => string, lang: Lang, restart = restartApp) {
  importBackup()
    .then((r) => {
      if (!r) return;
      const day = dateText(new Date(r.at), lang, { day: 'numeric', month: 'long', year: 'numeric' });
      const lost = r.lost ? `\n\n${pick(L.noRoom, lang).replace('{n}', count(r.lost, 'record', lang))}` : '';
      showDialog(pick(L.restore, lang), pick(L.restored, lang).replace('{n}', count(r.count, 'record', lang)).replace('{d}', day) + lost, [{ text: pick(L.restart, lang), onPress: restart }]);
    })
    .catch(() => inform(t, pick(L.failed, lang), pick(L.badFile, lang)));
}
