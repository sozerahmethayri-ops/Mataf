import { router } from 'expo-router';

/** Geri. Ekran doğrudan açıldıysa (bildirim, bağlantı, web'de sayfa yenileme) geçmiş yoktur: Ana sayfaya döner. */
export const goBack = () => (router.canGoBack() ? router.back() : router.replace('/'));
