import { useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { ActivityIndicator, FlatList, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Btn, Header, T } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { BUKHARI_BOOKS } from '@/data/bukhari';
import { refText } from '@/data/refs';
import { pick, useI18n } from '@/i18n';
import { count } from '@/i18n/format';
import { bukhariSection } from '@/services/hadith';
import { useAsync } from '@/services/useAsync';

export default function BukhariBook() {
  const { kitap } = useLocalSearchParams<{ kitap: string }>();
  const book = BUKHARI_BOOKS.find((b) => b.no === Number(kitap)) ?? BUKHARI_BOOKS[0];
  const { t, lang } = useI18n();
  const [attempt, setAttempt] = useState(0);
  const { data, error } = useAsync(() => bukhariSection(book.no, lang), [book.no, lang, attempt]);

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ paddingHorizontal: 16 }}>
        <Header back title={pick(book.name, lang)} subtitle={`${t('hadith.bukhari')}${data ? ` · ${count(data.length, 'hadith', lang)}` : ''}`} />
      </View>
      {error ? (
        <View style={{ padding: 16, gap: 12 }}>
          <Text style={T.body}>{t('hadith.error')}</Text>
          <Btn title={t('common.retry')} onPress={() => setAttempt((a) => a + 1)} />
        </View>
      ) : !data ? <ActivityIndicator style={{ marginTop: 32 }} color={C.accent} accessibilityLabel={t('hadith.loading')} /> : (
        <FlatList
          data={data}
          keyExtractor={(h, i) => `${h.number}:${i}`}
          contentContainerStyle={{ padding: 16, paddingBottom: 32 }}
          renderItem={({ item: h }) => (
            <View style={{ paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: C.border, gap: 6 }}>
              <Text style={{ fontSize: fs(12.5), fontWeight: '700', color: C.accent }}>{refText(`Buhârî, ${h.number}`, lang)}</Text>
              <Text style={lang === 'ar' ? T.arabic : T.body}>{h.text}</Text>
            </View>
          )}
        />
      )}
    </SafeAreaView>
  );
}
