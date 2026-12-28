// Aile / grup konumu: grup kur ya da davet koduyla katıl; üyeler haritada ve listede (ne kadar önce, ne kadar
// uzakta), seçilen üyeye yürüyüş rotası, paylaşımı aç/kapat, davet kodunu paylaş, gruptan çık.
// Sunucu yapılandırılmadıysa yalnız bu cihazda çalışan önizleme kullanılabilir.
import { useFocusEffect } from 'expo-router';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Icon } from '@/components/Icon';
import { NeedLocation } from '@/components/NeedLocation';
import { OnlineMap } from '@/components/OnlineMap';
import type { PlainPin } from '@/components/PlainMap';
import { Btn, Card, Header, SectionTitle, T, Toggle, ago, textDir } from '@/components/ui';
import { C, fs } from '@/constants/theme';
import { ANCHORS } from '@/data/sites';
import type { T3 } from '@/data/umre';
import { pick, useI18n } from '@/i18n';
import { capital, distance, duration } from '@/i18n/format';
import { useApp } from '@/services/AppContext';
import { confirm, inform } from '@/services/dialog';
import { goToPrivate } from '@/services/directions';
import { groupBackend } from '@/services/group';
import { useGroup } from '@/services/GroupContext';
import { freshness, inviteText, isValidCode, metersBetween, normalizeCode, sortMembers, type GroupMember } from '@/services/groupLogic';
import { useLocation } from '@/services/location';
import { shareText } from '@/services/share';
import { APK_URL, WEB_URL } from '@/services/shareApp';
import { useWalkRoute } from '@/services/useWalkRoute';

const nowMs = () => Date.now();

const L = {
  title: { tr: 'Aile ve grup konumu', en: 'Family & group location', ar: 'موقع العائلة والمجموعة' },
  sub: { tr: 'Kalabalıkta birbirinizi kaybetmeyin', en: 'Don’t lose each other in the crowd', ar: 'لا تفقدوا بعضكم في الزحام' },
  noServer: { tr: 'Bu bölüm henüz açılmadı: ailenizin konumunu görmek için gereken sunucu bağlanmadı. Nasıl görüneceğine örnek kişilerle bakabilirsiniz; konumunuz telefonunuzdan çıkmaz.', en: 'This part is not open yet: the server needed to see your family’s location is not connected. You can see how it will look with sample people; your location stays on your phone.', ar: 'هذا القسم غير متاح بعد: لم يُربط الخادم اللازم لرؤية موقع عائلتك. يمكنك مشاهدة شكله مع أشخاص افتراضيين، ويبقى موقعك على هاتفك.' },
  create: { tr: 'Grup kur', en: 'Create a group', ar: 'أنشئ مجموعة' },
  join: { tr: 'Gruba katıl', en: 'Join a group', ar: 'انضم إلى مجموعة' },
  groupName: { tr: 'Grup adı (ör. Ailem)', en: 'Group name (e.g. My family)', ar: 'اسم المجموعة (مثل: عائلتي)' },
  myName: { tr: 'Adınız (diğerleri böyle görecek)', en: 'Your name (as others will see it)', ar: 'اسمك (كما سيراه الآخرون)' },
  code: { tr: 'Davet kodu (6 harf ya da rakam)', en: 'Invite code (6 letters or digits)', ar: 'رمز الدعوة (6 أحرف أو أرقام)' },
  preview: { tr: 'Örneğe bak', en: 'See the sample', ar: 'شاهد المثال' },
  previewTag: { tr: 'Örnek: kişiler gerçek değil, yalnız bu telefonda görünür.', en: 'Sample: the people are not real and appear only on this phone.', ar: 'مثال: الأشخاص غير حقيقيين ويظهرون على هذا الهاتف فقط.' },
  sampleGroup: { tr: 'Ailem', en: 'My family', ar: 'عائلتي' },
  invite: { tr: 'Davet kodu', en: 'Invite code', ar: 'رمز الدعوة' },
  shareCode: { tr: 'Kodu paylaş', en: 'Share code', ar: 'شارك الرمز' },
  sharing: { tr: 'Konumumu bu grupla paylaş', en: 'Share my location with this group', ar: 'شارك موقعي مع هذه المجموعة' },
  sharingSub: { tr: 'Uygulama açıkken paylaşılır; geçmiş tutulmaz. Kapatınca son konumunuz da silinir.', en: 'Shared while the app is open; no history is kept. Turning it off also removes your last position.', ar: 'تتم المشاركة أثناء فتح التطبيق فقط ولا يُحفظ سجل. عند الإيقاف يُحذف آخر موقع لك أيضًا.' },
  why: { tr: 'Kimin ne kadar uzakta olduğunu göstermek ve yerinizi grubunuza göndermek için gerekir.', en: 'It is needed to show how far everyone is and to send your place to the group.', ar: 'يلزم لمعرفة بُعد كل شخص ولإرسال موقعك إلى المجموعة.' },
  failed: { tr: 'Konumunuz gönderilemedi. İnternet gelince yeniden denenir.', en: 'Your location could not be sent. It will be retried when you are online.', ar: 'تعذّر إرسال موقعك. ستُعاد المحاولة عند توفّر الإنترنت.' },
  clearing: { tr: 'Son konumunuz henüz silinemedi. İnternet gelince yeniden denenir.', en: 'Your last position is not removed yet. It will be retried when you are online.', ar: 'لم يُحذف آخر موقع لك بعد. ستُعاد المحاولة عند توفّر الإنترنت.' },
  members: { tr: 'Üyeler', en: 'Members', ar: 'الأعضاء' },
  me: { tr: 'Ben', en: 'Me', ar: 'أنا' },
  noPos: { tr: 'konumu henüz gelmedi', en: 'no location yet', ar: 'لم يصل موقعه بعد' },
  off: { tr: 'konumunu paylaşmıyor', en: 'not sharing', ar: 'لا يشارك موقعه' },
  route: { tr: 'yürüyerek', en: 'on foot', ar: 'مشيًا' },
  open: { tr: 'Yol tarifi', en: 'Directions', ar: 'الاتجاهات' },
  leave: { tr: 'Gruptan çık', en: 'Leave group', ar: 'غادر المجموعة' },
  leaveQ: { tr: 'Gruptan çıkılsın mı?', en: 'Leave the group?', ar: 'هل تغادر المجموعة؟' },
  leaveText: { tr: 'Konumunuz artık paylaşılmaz. Yeniden katılmak için davet kodu gerekir.', en: 'Your location will no longer be shared. You will need the invite code to join again.', ar: 'لن يُشارك موقعك بعد الآن، وستحتاج إلى رمز الدعوة للانضمام مجددًا.' },
  leaveErr: { tr: 'Gruptan çıkılamadı. İnternetinizi kontrol edip yeniden deneyin.', en: 'Could not leave the group. Check your internet and try again.', ar: 'تعذّرت مغادرة المجموعة. تحقّق من الإنترنت ثم أعد المحاولة.' },
  errCode: { tr: 'Bu kodla bir grup bulunamadı. Kodu kontrol edin.', en: 'No group has this code. Check the code.', ar: 'لا توجد مجموعة بهذا الرمز. تحقّق من الرمز.' },
  errFull: { tr: 'Grup dolu (en çok 30 kişi).', en: 'The group is full (30 people at most).', ar: 'المجموعة ممتلئة (30 شخصًا كحد أقصى).' },
  errMany: { tr: 'Bugün çok fazla grup kurdunuz. Yarın yeniden deneyin.', en: 'You created too many groups today. Try again tomorrow.', ar: 'أنشأت مجموعات كثيرة اليوم. حاول غدًا.' },
  errNet: { tr: 'Bağlanılamadı. İnternetinizi kontrol edip yeniden deneyin.', en: 'Could not connect. Check your internet and try again.', ar: 'تعذّر الاتصال. تحقّق من الإنترنت ثم أعد المحاولة.' },
  privacy: { tr: 'Konumunuzu yalnız bu gruptakiler görür. Kodu yalnız tanıdıklarınızla paylaşın.', en: 'Only members of this group see your location. Share the code only with people you know.', ar: 'لا يرى موقعك إلا أعضاء هذه المجموعة. شارك الرمز مع من تعرفهم فقط.' },
  sent: { tr: 'Son gönderim: {t}', en: 'Last sent: {t}', ar: 'آخر إرسال: {t}' },
} satisfies Record<string, T3>;

/** Önizlemedeki örnek kişiler (group.ts → DemoGroups) */
const SAMPLE: Record<string, T3> = {
  d1: { tr: 'Annem', en: 'Mum', ar: 'أمي' },
  d2: { tr: 'Ahmet', en: 'Ahmed', ar: 'أحمد' },
  d3: { tr: 'Zeynep', en: 'Zaynab', ar: 'زينب' },
};
/** Sunucunun döndürdüğü hatanın (supabase/schema.sql → create_group, join_group) kullanıcıya söylenecek karşılığı */
const errorOf = (e: unknown): T3 => {
  const m = e instanceof Error ? e.message : '';
  return m.includes('bulunamadı') ? L.errCode : m.includes('Grup dolu') ? L.errFull : m.includes('fazla grup') ? L.errMany : L.errNet;
};

export default function GrupScreen() {
  const { lang } = useI18n();
  const insets = useSafeAreaInsets();
  const grp = useGroup();
  const g = grp.st.group;
  const name = g ? (g.kind === 'demo' ? pick(L.sampleGroup, lang) : g.name) : null;
  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ paddingTop: insets.top, paddingHorizontal: 16, paddingBottom: 8 }}>
        <Header back title={name ?? pick(L.title, lang)} subtitle={pick(name ? L.title : L.sub, lang)} />
      </View>
      {grp.ready && (g ? <GroupView /> : <Setup />)}
    </View>
  );
}

function Setup() {
  const { t, lang, rtl } = useI18n();
  const insets = useSafeAreaInsets();
  const grp = useGroup();
  const [groupName, setGroupName] = useState('');
  const [myName, setMyName] = useState(grp.st.name);
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const run = (fn: () => Promise<void>) => {
    setBusy(true);
    fn().catch((e) => inform(t, pick(errorOf(e), lang))).finally(() => setBusy(false));
  };
  const nameOk = myName.trim().length >= 2;
  const input = [{ minHeight: 48, borderRadius: 12, borderWidth: 1, borderColor: C.borderStrong, paddingHorizontal: 12, paddingVertical: 8, color: C.ink, fontSize: fs(15) }, textDir(rtl)];
  return (
    <ScrollView contentContainerStyle={{ padding: 16, gap: 12, paddingBottom: insets.bottom + 24 }} keyboardShouldPersistTaps="handled">
      {!grp.server ? (
        <Card tint={C.limitedTint} style={{ gap: 10 }}>
          <Text style={T.body}>{pick(L.noServer, lang)}</Text>
          <Btn title={pick(L.preview, lang)} icon="users" disabled={busy} onPress={() => run(() => grp.create(pick(L.sampleGroup, lang), pick(L.me, lang), true))} />
        </Card>
      ) : (
        <>
          <TextInput value={myName} onChangeText={setMyName} placeholder={pick(L.myName, lang)} accessibilityLabel={pick(L.myName, lang)} placeholderTextColor={C.muted} style={input} maxLength={30} />
          <Card style={{ gap: 10 }}>
            <Text style={T.h3}>{pick(L.create, lang)}</Text>
            <TextInput value={groupName} onChangeText={setGroupName} placeholder={pick(L.groupName, lang)} accessibilityLabel={pick(L.groupName, lang)} placeholderTextColor={C.muted} style={input} maxLength={40} />
            <Btn title={pick(L.create, lang)} icon="plus" disabled={busy || !nameOk || groupName.trim().length < 2} onPress={() => run(() => grp.create(groupName, myName))} />
          </Card>
          <Card style={{ gap: 10 }}>
            <Text style={T.h3}>{pick(L.join, lang)}</Text>
            <TextInput value={code} onChangeText={(v) => setCode(normalizeCode(v))} placeholder={pick(L.code, lang)} accessibilityLabel={pick(L.code, lang)} placeholderTextColor={C.muted}
              autoCapitalize="characters" autoCorrect={false} style={[input, code ? { letterSpacing: 4, fontWeight: '700' } : null]} maxLength={6} />
            <Btn title={pick(L.join, lang)} icon="users" disabled={busy || !nameOk || !isValidCode(code)} onPress={() => run(() => grp.join(code, myName))} />
          </Card>
          <Text style={T.muted}>{pick(L.privacy, lang)}</Text>
        </>
      )}
    </ScrollView>
  );
}

function GroupView() {
  const { t, lang } = useI18n();
  const insets = useSafeAreaInsets();
  const { city } = useApp();
  const grp = useGroup();
  const g = grp.st.group!;
  const demo = g.kind === 'demo';
  const { fix, denied } = useLocation();
  const here = useMemo(() => (fix ? { lat: fix.lat, lng: fix.lng } : null), [fix]);
  const [list, setList] = useState<GroupMember[]>([]);
  const [now, setNow] = useState(nowMs);
  const [sel, setSel] = useState<string | null>(null);

  // Ekran öndeyken: canlı abonelik + 20 sn'de bir yenileme (abonelik kaçarsa)
  const reload = useRef<() => void>(() => undefined);
  useFocusEffect(useCallback(() => {
    const be = groupBackend(g.kind);
    let alive = true;
    const load = () => { be.members(g).then((m) => { if (alive) setList(m); }).catch(() => undefined).finally(() => { if (alive) setNow(nowMs()); }); };
    reload.current = load;
    load();
    const unsub = be.subscribe(g, load);
    const id = setInterval(load, 20000);
    return () => { alive = false; reload.current = () => undefined; unsub(); clearInterval(id); };
  }, [g]));
  // Kendi konumum gönderilince listeyi de tazele (kendi satırım "konumu gelmedi" kalmasın)
  useEffect(() => { reload.current(); }, [grp.lastSent]);
  // Önizlemede kendi konumumu hemen göster
  useEffect(() => {
    if (g.kind === 'demo' && here && grp.st.sharing) groupBackend('demo').update(g, here, true).then(() => reload.current()).catch(() => undefined);
  }, [g, here, grp.st.sharing]);

  const sorted = useMemo(() => sortMembers(list, here), [list, here]);
  const nameOf = (m: GroupMember) => (m.me ? pick(L.me, lang) : demo && SAMPLE[m.userId] ? pick(SAMPLE[m.userId], lang) : m.name);
  const others = sorted.filter((m) => !m.me && m.lat != null && m.lng != null);
  const pins: PlainPin[] = others.map((m) => ({ id: m.userId, lat: m.lat!, lng: m.lng!, color: m.color, label: nameOf(m), big: true }));
  const selM = others.find((m) => m.userId === sel) ?? null;
  const selAt = selM ? { lat: selM.lat!, lng: selM.lng! } : null;
  const r = useWalkRoute(here && selAt && metersBetween(here, selAt) < 50000 ? here : null, selAt);
  const status = grp.failed && !demo ? pick(grp.st.sharing ? L.failed : L.clearing, lang) : null;

  return (
    <View style={{ flex: 1 }}>
      <View style={{ height: 300 }}>
        <OnlineMap pins={pins} user={here} selectedId={sel ?? undefined} onPin={(id) => setSel(id)} fitUser
          lines={r ? [{ coords: r.coords, color: C.route, width: 6, dashed: r.approximate }] : []}
          fitKey={`${others.length}:${sel ?? ''}`} fitTo={selAt && here ? [here, selAt] : undefined}
          center={here ?? ANCHORS[city]} padding={{ top: 30, bottom: 30, left: 30, right: 30 }} />
      </View>
      <ScrollView contentContainerStyle={{ padding: 16, gap: 10, paddingBottom: insets.bottom + 24 }}>
        {demo ? <Text style={[T.muted, { fontWeight: '700', color: C.limited }]}>{pick(L.previewTag, lang)}</Text> : (
          <Card style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 12 }}>
            <View style={{ flexGrow: 1 }}>
              <Text style={T.muted}>{pick(L.invite, lang)}</Text>
              <Text style={{ fontSize: fs(24), fontWeight: '800', color: C.ink, letterSpacing: 4 }} selectable>{g.code}</Text>
            </View>
            <Btn title={pick(L.shareCode, lang)} icon="share" onPress={() => shareText(t, `${inviteText(g.code, g.name, lang)}\n\nAndroid: ${APK_URL}\niPhone: ${WEB_URL}`)} />
          </Card>
        )}
        {!here && <NeedLocation denied={denied} why={pick(L.why, lang)} />}
        <Card style={{ gap: 6 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 44 }}>
            <Text style={[T.body, { flex: 1, fontWeight: '600' }]}>{pick(L.sharing, lang)}</Text>
            <Toggle value={grp.st.sharing} onChange={grp.setSharing} label={pick(L.sharing, lang)} />
          </View>
          <Text style={T.muted}>{pick(L.sharingSub, lang)}</Text>
          {!demo && grp.st.sharing && grp.lastSent && <Text style={T.small}>{pick(L.sent, lang).replace('{t}', ago(grp.lastSent, t, lang))}</Text>}
          {status && <Text style={[T.muted, { color: C.closed }]}>{status}</Text>}
        </Card>

        <SectionTitle>{pick(L.members, lang)} · {sorted.length}</SectionTitle>
        {sorted.map((m) => {
          const at = m.lat != null && m.lng != null ? { lat: m.lat, lng: m.lng } : null;
          const fr = freshness(m.updatedAt, now);
          const active = !m.me && sel === m.userId;
          const tappable = !!at && !m.me;
          return (
            <View key={m.userId} style={{ borderRadius: 14, borderWidth: active ? 1.5 : 1, borderColor: active ? C.accent : C.border }}>
              <Pressable onPress={tappable ? () => setSel(active ? null : m.userId) : undefined} accessibilityRole={tappable ? 'button' : undefined} accessibilityState={{ selected: active }}
                style={{ flexDirection: 'row', alignItems: 'center', gap: 12, padding: 12 }}>
                <View style={{ width: 36, height: 36, borderRadius: 18, alignItems: 'center', justifyContent: 'center', backgroundColor: m.color }}>
                  <Text style={{ color: '#FFFFFF', fontWeight: '800', fontSize: 15 }}>{capital(nameOf(m).slice(0, 1), lang)}</Text>
                </View>
                <View style={{ flex: 1, gap: 2 }}>
                  <Text style={{ fontSize: fs(15), fontWeight: '700', color: C.ink }}>{nameOf(m)}</Text>
                  <Text style={[T.muted, { color: fr === 'live' && m.sharing ? C.open : C.muted }]}>
                    {!m.sharing ? pick(L.off, lang) : at ? ago(m.updatedAt ?? undefined, t, lang) : pick(L.noPos, lang)}
                  </Text>
                </View>
                {tappable && here && <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.accent }}>{distance(metersBetween(here, at), lang)}</Text>}
              </Pressable>
              {active && at && (
                <View style={{ paddingHorizontal: 12, paddingBottom: 12, gap: 8 }}>
                  {r && <Text style={T.muted}>{r.approximate ? '≈\u00a0' : ''}{distance(r.meters, lang)} · {duration(Math.max(1, r.seconds / 60), lang)} {pick(L.route, lang)}</Text>}
                  <Btn title={pick(L.open, lang)} icon="nav" onPress={() => goToPrivate({ ...at, name: nameOf(m) })} />
                </View>
              )}
            </View>
          );
        })}
        {!demo && <Text style={T.muted}>{pick(L.privacy, lang)}</Text>}
        <Pressable accessibilityRole="button" style={{ alignSelf: 'center', minHeight: 44, paddingHorizontal: 12, flexDirection: 'row', alignItems: 'center', gap: 6 }}
          onPress={() => (demo ? grp.leave().catch(() => undefined) : confirm(t, pick(L.leaveQ, lang), {
            message: pick(L.leaveText, lang), yes: pick(L.leave, lang), danger: true, onYes: () => { grp.leave().catch(() => inform(t, pick(L.leaveErr, lang))); },
          }))}>
          <Icon name="close" size={16} color={C.closed} />
          <Text style={{ fontSize: fs(14), fontWeight: '700', color: C.closed }}>{demo ? t('common.close') : pick(L.leave, lang)}</Text>
        </Pressable>
      </ScrollView>
    </View>
  );
}
