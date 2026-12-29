import { Stack, useTheme as useNavTheme } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { Platform } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { AdhanHost } from '@/components/AdhanHost';
import { DialogHost } from '@/components/DialogHost';
import { ErrorScreen } from '@/components/ErrorScreen';
import { WidgetSyncHost } from '@/components/WidgetSyncHost';
import { I18nProvider } from '@/i18n';
import { AppProvider } from '@/services/AppContext';
import { GroupProvider } from '@/services/GroupContext';
import { QuranPrefsProvider } from '@/services/QuranPrefs';
import { ScreenRemount, ThemeProvider, useTheme } from '@/services/ThemeContext';
import { ReportsProvider } from '@/services/ReportsContext';
import { installErrorLog } from '@/services/errorLog';
import { clearSteady } from '@/services/steady';
import '@/services/soundPlayer'; // web: ses ilk dokunuşta açılır, dinleyicisi baştan kurulu olmalı

installErrorLog();
clearSteady();
// Hiçbir ekranın yakalamadığı hatalar için sade hata sayfası
export const ErrorBoundary = ErrorScreen;

export default function RootLayout() {
  return (
    <SafeAreaProvider>
      <I18nProvider>
        <ReportsProvider>
          <AppProvider>
            <QuranPrefsProvider>
              <ThemeProvider>
                <GroupProvider>
                  <AppStack />
                </GroupProvider>
                <WidgetSyncHost />
              </ThemeProvider>
              <AdhanHost />
              {Platform.OS !== 'ios' && <DialogHost />}
            </QuranPrefsProvider>
          </AppProvider>
        </ReportsProvider>
      </I18nProvider>
    </SafeAreaProvider>
  );
}

function AppStack() {
  const { dark } = useTheme();
  // Kök yeniden kurulmaz: `C.bg` burada eski temada kalırdı (bkz. ScreenRemount)
  const { colors } = useNavTheme();
  return (
    <>
      <StatusBar style={dark ? 'light' : 'dark'} />
      <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: colors.background } }}
        screenLayout={({ children }) => <ScreenRemount>{children}</ScreenRemount>}>
        <Stack.Screen name="(tabs)" />
        <Stack.Screen name="bildir" options={{ presentation: 'modal' }} />
        <Stack.Screen name="kuran-ayarlar" options={{ presentation: 'modal' }} />
        <Stack.Screen name="hosgeldin" options={{ presentation: 'fullScreenModal', gestureEnabled: false, animation: 'fade' }} />
      </Stack>
    </>
  );
}
