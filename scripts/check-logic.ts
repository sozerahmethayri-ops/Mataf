// Hızlı mantık kontrolü: npx tsx scripts/check-logic.ts
import { isInsideBuilding, planRoute, walkPath } from '../src/services/routing';
import { shownStatus, summarize, type Report, type GateStatus } from '../src/services/reports';
import { DEMO_START, DESTINATIONS, GATES, gateLabel } from '../src/data/sites';
import { fitCamera, keepInside, overlaps, placeLabels } from '../src/scene/layout';
import { MAKKAH_CORE, buildMakkah } from '../src/scene/makkah';
import { CORNERS, KAABA_POLY, adjustLap, bearingOf, feedSource, initialLap, pointAt, startManual, stepLap, zoneOf, type Fix, type LapState } from '../src/services/tawaf';
import { ayahAudioUrl, globalAyah, surahLength } from '../src/services/quranIndex';
import { fold, juzStartPage, parseQuranQuery } from '../src/services/quranNav';
import { MAPLIBRE_VERSION, RTL_VERSION, onlineMapHtml } from '../src/components/onlineMapHtml';
import { MECCAN_COUNT, NUZUL_EPISODES, NUZUL_ORDER, nuzulRank } from '../src/data/nuzul';
import { MODES, isPageMode } from '../src/data/quranModes';
import { normTabs, resolveTabPath, routeFor, setSlot } from '../src/services/tabs';
import { bearing, legText, offRoute, progress, spokenText, stepText } from '../src/services/navigation';
import { COUNTRIES, LANDMARKS } from '../src/data/landmarks';
import { EMPTY_CAPTION, LOCALE, MAX_LINES, captionText, errorAction, needsTranslation, onResult, setTranslation } from '../src/services/liveCaption';
import { DRAWN_FROM } from '../src/data/landmarkDrawings';
import { NEAR_KM, byDistance, creditText, drawingCredit, drawingLine, drawingSource, groupByCountry, landmarkFor, shotFor, sourcePage, thumbUrl } from '../src/services/landmarks';
import { DUA_LIB, isQuranRef } from '../src/data/duas';
import { AFTER, COUNT_NOTE, FREE_NOTE, NIYET_NOTE, PREP, TAWAF_DHIKR, TAWAF_TYPES, ZONES, type DuaText } from '../src/data/tawaf';
import { OVERPASS_ENDPOINTS, bearingDeg, distanceM, findMosques, parseOverpass, parsePhotonMosques, pickMosques, type El, type Fetcher } from '../src/services/mosques';
import { mapPaint } from '../src/services/mapPaint';
import { PALETTES, applyHeadFont, applyTheme, colorsFor, contrast, headFont, hs, type PaletteId } from '../src/constants/theme';
import { CROSS, LINES, TICK, framePath, hash, inkStroke, markPath, parsePath, ringPath, roughPath, samplePath, washPath } from '../src/services/ink';
import { cleanHadith, dailyHadith } from '../src/services/hadith';
import { DAILY_HADITHS } from '../src/data/hadiths';
import { WIDGET_DAYS, buildLogWidgetProps, buildWidgetProps, noticeCells, noticeHead, widgetMode, widgetNext, withAlpha, widgetPlace, widgetTicks } from '../src/services/widgetProps';
import { ariaState } from '../src/services/ariaState';
import { hijriText } from '../src/services/hijri';
import { ARAFAT_AREA, HAC_PLACES, HARAM_BOUNDARY, NAMIRA_MOSQUE } from '../src/data/osm/hacSites';
import { MEMBER_COLORS, colorFor, freshness, inviteText, isValidCode, makeCode, normalizeCode, shouldSend, sortMembers, type GroupMember } from '../src/services/groupLogic';
import { AREFE_DUA, CEMRE_TEKBIR, HAC_NOTE, HAC_PILLARS, HAC_SOURCES, HAC_STEPS, HAC_TYPES, MESAR_AYAH, TESRIK_TEKBIR } from '../src/data/hac';
import { CEMRE_IDS, arafatCheck, dayThrown, eidDayAt, emptyCount, hajjCalendar, hajjPhase, hajjSoon, haramCheck, insidePoly, pebblesTotal, throwPebble, throwWindow, undoPebble, windowState, type ThrowResult } from '../src/services/hac';
import { CalculationMethod, Coordinates, PrayerTimes } from 'adhan';
import { DEFAULT_NOTIF, OWN_CHANNEL, SOUNDS, channelId, isTesrik, notifText, ownChannelId, planExtras, planNotifications, renewReminder } from '../src/services/adhanPlan';
import type { PrayerKey } from '../src/services/prayer';
import { Cam } from '../src/scene/oblique';
import { buildModel, convexPieces, decodeOsm3d, drawModel, findTowers, mergePrims, signedArea } from '../src/scene/osm3d';
import { HARAM_3D } from '../src/data/osm/haram3d';
import { NABAWI_3D } from '../src/data/osm/nabawi3d';
import { buildKaaba } from '../src/scene/kaaba';
import { buildTawafView } from '../src/scene/tawafScene';
import { buildMadinah } from '../src/scene/madinah';
import { MARWA, MASA_LENGTH, SAFA, adjustSay, initialSay, masaDistance, nearMasa, pointOnMasa, project, startSayManual, stepSay, type SayState } from '../src/services/say';
import { IHRAM_RULES, RULES_NOTE, SPECIAL_CASES, UMRE_STEPS } from '../src/data/umre';
import { zikirStats } from '../src/services/zikirStats';
import { steadyOver } from '../src/services/steady.types';
import { FULL_DAY, countDay, countDays, dayKey, isDone, lastDays as logDays, prune, sanitize, streak, toggle } from '../src/services/prayerLog';
import { dailyIndex, dayNumber } from '../src/services/daily';
import { stripBasmala } from '../src/services/basmala';
import { PRAYED_ACTION, prayedFromResponse } from '../src/services/prayedTask.types';
import { DICTS } from '../src/i18n/strings';
import { JUZ_STARTS, TOTAL_AYAH, cleanPlan, fromGlobal, hatimToday, juzOf, juzPos, readAtJuz, readFromMark, targetRead } from '../src/services/hatim';
import { PAGE_START, fromGlobalAyah, pageAyahs, pageGlobalRange, pageOf } from '../src/data/quranPages';
import { pendingZikir, settleZikir, withPending, zikirToday } from '../src/services/zikirStats';
import { DHIKRS, TESBIHAT_REF, TESBIHAT_TOTAL, tesbihatAt } from '../src/data/zikir';
import { CHECKLIST } from '../src/data/checklist';
import { PHRASES } from '../src/data/phrases';
import { dropWords, parseTajweed, plainOf, stripTajweedBasmala } from '../src/services/tajweed';
import { SAJDAH, SAJDAH_NOTE, isSajdah, stripSajdahSign } from '../src/data/sajdah';
import { OTHER_RULES, TAJWEED_RULES } from '../src/data/tajweed';
import { QURAN_FONTS, ayahMark, lineFor, quranFont } from '../src/data/quranFonts';
// Node tür tanımları projede yok; dosya varlığına bakmak için düz require
const { existsSync, readFileSync } = require('fs') as { existsSync: (path: string) => boolean; readFileSync: (path: string, encoding: string) => string };
import { allTextDuas } from '../src/data/duas';
import { altitudeText, directionText, moonLitPath, moonPhaseName, skyDay, skyNow, skyPhase } from '../src/services/sky';
import { newer } from '../src/services/version';
import { guessKind } from '../src/services/myPlaces';
import { reading } from '../src/i18n/reading';
import { cleanTafsir } from '../src/services/tafsir';
import { capital, clockText, coords, count, dateText, distance, distanceWords, duration, fromTo, inDays, latinDigits, ltrText, num, percent, rtlText } from '../src/i18n/format';
import { HHR_STATIONS } from '../src/data/train';
import { civilDay, clockStale, countryMethod, dayStart, fmtTime, methodAt, nextPrayer, shownDay, times as prayerTimes } from '../src/services/prayer';
import { bigCities, cityFromPlace, cityLabel, findCities, placeOutdated, provinces } from '../src/services/cities';
import { CITY_COUNTRIES, CITY_ZONES, WORLD_CITIES } from '../src/data/cities';
import { FEED_PLACES, prayerFeed } from '../src/services/prayerFeed';
import { bodyPos, horizonGlow, sceneKind, scenePalette, textZone } from '../src/services/skyScene';
import istanbulRail from '../src/data/istanbulRail.json';
import makkahBus from '../src/data/makkahBus.json';
import { covers, inIstanbul, planRail, railNetwork, sails, shore, textOn, type RailData } from '../src/services/railRouter';
import { alightText, boardText, tidyName, walkText } from '../src/services/transitText';
import { nextSpecial, toHijri, upcomingSpecials } from '../src/services/hijri';
import { fastWord, isRamadan, marksOn, minutesToIftar, nextDays, ramadanDays } from '../src/services/ramadan';
import { haramWait, kerahatNow, kerahatTimes, tawafPrayerWait } from '../src/services/kerahat';
import { OWN_MAX, addOwn, cleanOwn } from '../src/services/ownItems';
import { FARD, FUNERAL_DUA, FUNERAL_LINKS, FUNERAL_STEPS, KERAHAT_LINKS, TAWAF_WAIT, TRAVEL_LINKS } from '../src/data/travelPrayer';
import { AGAIN_LINKS, AGAIN_POINTS, IHRAM_PLACES, MADINAH_FACTS, MADINAH_MOSQUE, MADINAH_VISITS, MAKKAH_VISITS, TRIP_POINTS } from '../src/data/cityGuides';
import { HOME_WAY, addHomeWay, hasRecords } from '../src/services/addHome';
import { SKIP, forThisPhone, parseBackup } from '../src/services/backupFormat';
import { AREAS, GLYPH_RANGES, fontStacks, lat2tile, lon2tile, resolveMataf, rewriteStyle, spriteRoot, tilesFor } from '../src/services/offlineMath';
import { daysToFinish, initialKaza, lastDays, markKaza, prayersLeft, remaining, setOwedDays, toDays } from '../src/services/kaza';
import { saveWith, stampOf, type Backend as Store } from '../src/services/storageCore';
import { SURAH_AR, SURAH_EN, SURAH_TR, isMedinan, surahName } from '../src/data/surahs';
import { BUKHARI_BOOKS } from '../src/data/bukhari';
import { RAWDAH, SOURCES } from '../src/data/content';
import { SERVICES } from '../src/data/services';
import { catsOf, findPlaces } from '../src/services/placeSearch';
import { countryAt, placeStillHere } from '../src/services/country';
import { nextTrack, trackAt, type ReciteMode, type ReciteTrack } from '../src/services/recite';
import { takeSound } from '../src/services/oneSound';
import { makeGuide } from '../src/services/guideVoice';
import { mergeHospitals, savedHospitals } from '../src/services/hospitals';
import { refText } from '../src/data/refs';
import { RECITERS } from '../src/data/quranEditions';
import { ACCESS_CARDS, ACCESS_NOTE } from '../src/data/access';
import { githubFile } from '../src/services/cache';
import { addressLine, decodePolyline, legKind, mapLink, osrmUrl, otherScript, parseMotis, parseOsrm, parsePhoton, photonCityUrl, photonPlaces, photonReverseUrl, planTransit, roughRoute, transitUserAgent, uberUrl, meters } from '../src/services/transport';

const now = Date.now();
const r = (gateId: string, status: GateStatus, user: string, minsAgo: number, official = false): Report =>
  ({ id: `${gateId}-${user}-${minsAgo}`, gateId, kind: 'report', status, userId: user, userName: user, official, createdAt: now - minsAgo * 60000 });

let fails = 0;
const ok = (cond: boolean, msg: string) => { console.log(`${cond ? 'OK  ' : 'FAIL'} ${msg}`); if (!cond) fails++; };

// Bildirim kuralları
ok(summarize([r('g', 'closed', 'a', 5), r('g', 'closed', 'b', 5)], 'g').status === 'open', '2 kişi yetmez → varsayılan açık');
ok(summarize([r('g', 'closed', 'a', 5), r('g', 'closed', 'b', 5), r('g', 'closed', 'c', 5)], 'g').status === 'closed', '3 farklı kişi → kapalı');
ok(summarize([r('g', 'closed', 'a', 5), r('g', 'closed', 'a', 6), r('g', 'closed', 'a', 7)], 'g').status === 'open', 'aynı kişi 3 kez → sayılmaz');
ok(summarize([r('g', 'closed', 'a', 130), r('g', 'closed', 'b', 130), r('g', 'closed', 'c', 130)], 'g').status === 'open', '2 saatten eski → düşer');
ok(summarize([r('g', 'closed', 'off', 60, true)], 'g').status === 'closed', 'resmî kapalı → kapalı');
ok(summarize([r('g', 'closed', 'off', 60, true), r('g', 'open', 'a', 1), r('g', 'open', 'b', 1), r('g', 'open', 'c', 1)], 'g').status === 'open', 'resmî kapalı + 3 kişi açıldı → açık');

// Rota: gerçek dış hatlar çevresinden; batıdan Mataf'a en yakın kapı Umre Kapısı (62), kapalıysa başka kapı
const all = () => 'open' as GateStatus;
const p1 = planRoute('makkah', DEMO_START.makkah, 'mataf', all)!;
ok(p1.gate?.id === 'mk-62', `batıdan Mataf'a en kısa kapı 62 (seçilen: ${p1.gate?.id}, ${Math.round(p1.lengthM)} m)`);
{
  // Kapılar: ana kapılar + OSM'den gelenler (0.23.0)
  const ids = new Set(GATES.map((g) => g.id));
  ok(ids.size === GATES.length, `kapı kimlikleri tekil (${GATES.length} kapı)`);
  const mk = GATES.filter((g) => g.city === 'makkah');
  const md = GATES.filter((g) => g.city === 'madinah');
  ok(mk.length >= 120 && md.length >= 20, `Mekke ${mk.length}, Medine ${md.length} kapı`);
  ok(['1', '45', '62', '79', '100'].every((n) => mk.some((g) => g.no === n && g.main)), 'Mekke ana kapıları 1, 45, 62, 79, 100 (Genel Kurum)');
  const good = GATES.filter((g) => !isInsideBuilding(g.city, g.out) && isInsideBuilding(g.city, g.inner)).length;
  ok(good / GATES.length > 0.9, `kapıların dış noktası dışarıda, iç noktası içeride (${good}/${GATES.length})`);
  ok(md.some((g) => g.women) && md.filter((g) => g.women).every((g) => g.side.tr.includes('kadınlar')), 'Medine kadınlar girişleri işaretli');
}
const p2 = planRoute('makkah', DEMO_START.makkah, 'mataf', (id) => (id === 'mk-62' ? 'closed' : 'open'))!;
ok(!!p2.gate && p2.gate.id !== 'mk-62', `62 kapalı → yeni kapı ${p2.gate?.id} (${Math.round(p2.lengthM)} m)`);
{
  // Kapıya kadarki yürüyüş hiçbir binanın içinden geçmez (her kapı için, dört yönden)
  let through = 0;
  const starts: Record<string, [number, number][]> = { makkah: [[-420, 0], [150, -450], [300, 0], [0, 600]], madinah: [[-420, -120], [0, -450], [300, -120], [0, 150]] };
  for (const g of GATES) for (const from of starts[g.city]) {
    const pts = walkPath(g.city, from, g.out);
    for (let i = 1; i < pts.length; i++) for (let t = 0.05; t < 1; t += 0.05) {
      const q: [number, number] = [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * t, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * t];
      if (isInsideBuilding(g.city, q)) through++;
    }
  }
  ok(through === 0, `yürüme yolları bina içinden geçmez (${through} örnek içeride)`);
  const gateOk = GATES.every((g) => isInsideBuilding(g.city, g.inner) && !isInsideBuilding(g.city, g.out));
  ok(gateOk, 'her kapının iç noktası binada, dış noktası meydanda');
  ok(DESTINATIONS.every((d) => isInsideBuilding(d.city, d.pos) === d.inside), 'hedefler: Mataf, Safâ ve Ravza bina içinde; Bakî dışarıda');
  const around = planRoute('makkah', [150, -450], 'mataf', all)!;
  ok(around.gate?.id === 'mk-45' || around.gate?.id === 'mk-100', `kuzeyden gelen kuzey kapısına yönlenir (${around.gate?.id}, ${Math.round(around.lengthM)} m)`);
}
{
  // Yürürken her konumda yeniden hesaplanır; kapı başına ağın baştan taranması telefonu saniyelerce kilitliyordu (0.29.0)
  const t0 = performance.now();
  for (let i = 0; i < 5; i++) planRoute('makkah', [-300 + 3 * i, 420], 'mataf', all);
  const ms = (performance.now() - t0) / 5;
  ok(ms < 150, `Mekke rotası yürürken hızlı yenilenir (konum başına ${Math.round(ms)} ms)`);
}
const p3 = planRoute('madinah', DEMO_START.madinah, 'rawdah', all)!;
ok(p3.lengthM > 300 && p3.lengthM < 1500, `Medine kuzeyden Ravza girişine ${Math.round(p3.lengthM)} m`);

// Harita yerleşimi: çekirdek alan + rota, üst/alt arayüz arasında kalan bölgeye sığmalı
const vp = { top: 160, bottom: 200, left: 0, right: 0 };
const pts = [...MAKKAH_CORE, ...p1.points];
const cam = fitCamera(pts, 390, 844, vp, { headroom: 28 });
const inView = pts.every((q) => { const [x, y] = cam.P(q[0], q[1]); return x >= 0 && x <= 390 && y >= vp.top && y <= 844 - vp.bottom; });
ok(inView, `Mekke çekirdeği ve rota görünür alanda (ölçek ${cam.k.toFixed(2)} px/m)`);
const lab = placeLabels(
  [{ id: 'a', ax: 200, ay: 400, w: 80, h: 18 }, { id: 'b', ax: 205, ay: 402, w: 80, h: 18 }, { id: 'c', ax: 200, ay: 401, w: 80, h: 18, required: true }],
  [{ x: 230, y: 360, w: 28, h: 38 }], 390, 844, vp,
);
const pin = { x: 230, y: 360, w: 28, h: 38 };
ok(!!lab.a && !!lab.b && !overlaps(lab.a, lab.b, 0) && !overlaps(lab.a, pin, 0) && !overlaps(lab.b, pin, 0), 'etiketler birbirine ve kapı işaretine binmiyor');
ok(!!lab.c, 'zorunlu etiket (hedef) yer olmasa da gösteriliyor');

// ── Tavaf şavt sayacı: gürültülü GPS benzetimleri ──
function rng(seed: number) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function gauss(r: () => number) { return Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(2 * Math.PI * r()); }
type Sim = { radius: number; sigma: number; acc: number; fromDeg: number; toDeg: number; outliers?: number; speed?: number; seed?: number; dir?: 1 | -1; linger?: { atDeg: number; seconds: number } };
const simulateAcc = (o: Sim) => simulate(o);
function simulate(o: Sim, st0: LapState = initialLap()) {
  const r = rng(o.seed ?? 7);
  const v = o.speed ?? 0.8; // m/s
  const step = ((v / o.radius) * 180) / Math.PI; // °/s
  let st = st0; let t = 0; const events: string[] = []; const lapAt: number[] = [];
  const feed = (deg: number) => {
    let p = pointAt(deg, o.radius);
    let acc = o.acc;
    if (o.outliers && r() < o.outliers) { p = [(r() - 0.5) * 300, (r() - 0.5) * 300]; acc = o.acc; }
    else p = [p[0] + gauss(r) * o.sigma, p[1] + gauss(r) * o.sigma];
    const f: Fix = { p, acc, t: (t += 1000) };
    const res = stepLap(st, f); st = res.st;
    for (const e of res.events) { events.push(e.type); if (e.type !== 'start') lapAt.push(deg); }
  };
  const dir = o.dir ?? 1;
  for (let deg = o.fromDeg; dir > 0 ? deg <= o.toDeg : deg >= o.toDeg; deg += step * dir) {
    feed(deg);
    if (o.linger && Math.abs(deg - o.linger.atDeg) < step / 2) for (let i = 0; i < o.linger.seconds; i++) feed(deg);
  }
  return { st, events, lapAt };
}
{
  const a = simulate({ radius: 25, sigma: 0, acc: 5, fromDeg: -25, toDeg: 7 * 360 + 40 });
  ok(a.st.laps === 7 && a.events.filter((e) => e === 'start').length === 1 && a.events.at(-1) === 'done', `tavaf: temiz iz → 7 şavt (${a.st.laps})`);
  const b = simulate({ radius: 25, sigma: 6, acc: 8, fromDeg: -25, toDeg: 7 * 360 + 40, seed: 3 });
  const early = b.lapAt.some((deg, i) => deg < 360 * (i + 1));
  ok(b.st.laps === 7 && !early, `tavaf: σ=6 m gürültü → 7 şavt, erken sayım yok (${b.st.laps}; ${b.lapAt.map((d) => Math.round(d)).join(',')})`);
  const c = simulate({ radius: 30, sigma: 5, acc: 8, fromDeg: -25, toDeg: 7 * 360 + 40, outliers: 0.06, seed: 11 });
  ok(c.st.laps === 7, `tavaf: %6 sıçrayan ölçüm → yine 7 şavt (${c.st.laps})`);
  const d = simulate({ radius: 25, sigma: 6, acc: 8, fromDeg: -25, toDeg: 3 * 360 - 40, linger: { atDeg: 360, seconds: 120 }, seed: 5 });
  ok(d.st.laps === 2, `tavaf: başlangıç çizgisinde 2 dk bekleme fazladan saymıyor (${d.st.laps}/2)`);
  const e = simulate({ radius: 25, sigma: 3, acc: 6, fromDeg: 2 * 360, toDeg: 0, dir: -1 }, startManual(initialLap()));
  ok(e.st.laps === 0, `tavaf: ters yönde (Kâbe sağda) yürüyüş sayılmıyor (${e.st.laps})`);
  const f = simulate({ radius: 20, sigma: 25, acc: 50, fromDeg: -25, toDeg: 2 * 360 });
  ok(f.st.laps === 0 && f.st.quality !== 'good', `tavaf: GPS zayıfken otomatik sayım yapılmıyor (${f.st.quality})`);
  const g = simulate({ radius: 95, sigma: 10, acc: 12, fromDeg: -10, toDeg: 7 * 360 + 40, seed: 9, speed: 1.1 });
  ok(g.st.laps === 7, `tavaf: çatı katı (r=95 m) → 7 şavt (${g.st.laps})`);
  // Rastgele izler: doğruluk ≈ 1,5σ. Kural: hiçbir koşulda fazla ya da çizgiden önce sayma.
  let over = 0, earlyN = 0, runs = 0;
  for (const radius of [12, 15, 20, 25, 35, 50, 75]) for (const sigma of [3, 5, 8, 10]) for (let seed = 1; seed <= 6; seed++) {
    runs++;
    const x = simulateAcc({ radius, sigma, acc: sigma * 1.5, fromDeg: -25, toDeg: 7 * 360 + 90, outliers: 0.03, seed: seed * 31 + radius });
    if (x.st.laps > 7) over++;
    if (x.lapAt.some((deg, i) => deg < 360 * (i + 1))) { earlyN++; if (process.env.DEBUG) console.log('early', radius, sigma, seed, x.lapAt.map((d, i) => (((d - 360 * (i + 1)) * Math.PI) / 180 * radius).toFixed(1)).join(',')); }
  }
  ok(over === 0 && earlyN === 0, `tavaf: ${runs} rastgele iz (r 12–75 m, σ 3–10 m) → fazla sayım ${over}, erken sayım ${earlyN}`);
  const h = adjustLap(adjustLap(startManual(initialLap()), 1), 1);
  ok(h.laps === 2 && adjustLap(h, -1).laps === 1, 'tavaf: elle +1/−1 düzeltme');
}

// ── Sa'y sayacı: Safâ–Merve gidiş gelişleri, gürültülü GPS ──
{
  // Gidiş geliş izi: Safâ (s=0) ile Merve (s=L) arası; uçlarda dönüş için birkaç saniye bekleme
  const walkSay = (o: { legs: number; sigma: number; acc: number; seed: number; speed?: number; startAt?: 'safa' | 'marwa'; lateral?: number; outliers?: number; linger?: number }, st0: SayState = initialSay()) => {
    const rr = rng(o.seed); const v = o.speed ?? 1.1;
    let st = st0; let t = 0; const ev: string[] = []; const lapS: number[] = [];
    const feed = (s: number) => {
      let p = pointOnMasa(s);
      const side = (o.lateral ?? 0) * (rr() - 0.5);
      p = [p[0] + side + gauss(rr) * o.sigma, p[1] + gauss(rr) * o.sigma];
      if (o.outliers && rr() < o.outliers) p = [p[0] + (rr() - 0.5) * 400, p[1] + (rr() - 0.5) * 400];
      const res = stepSay(st, { p, acc: o.acc, t: (t += 1000) }); st = res.st;
      for (const e of res.events) { ev.push(e.type); if (e.type === 'lap' || e.type === 'done') lapS.push(s); }
    };
    let fromSafa = (o.startAt ?? 'safa') === 'safa';
    for (let i = 0; i < 10; i++) feed(fromSafa ? 3 : MASA_LENGTH - 3);
    for (let leg = 0; leg < o.legs; leg++) {
      for (let x = 3; x <= MASA_LENGTH - 3; x += v) feed(fromSafa ? x : MASA_LENGTH - x);
      for (let i = 0; i < (o.linger ?? 15); i++) feed(fromSafa ? MASA_LENGTH - 3 : 3);
      fromSafa = !fromSafa;
    }
    return { st, ev, lapS };
  };
  ok(Math.abs(MASA_LENGTH - 390) < 15, `sa'y: Safâ–Merve ekseni ≈390 m (${Math.round(MASA_LENGTH)})`);
  ok(nearMasa(pointOnMasa(200)) && !nearMasa([0, 0]) && project(pointOnMasa(100)).lat < 0.01, "sa'y: Mes'a içinde/dışında; izdüşüm");
  const a = walkSay({ legs: 7, sigma: 0, acc: 5, seed: 1 });
  ok(a.st.laps === 7 && a.ev[0] === 'start' && a.ev.at(-1) === 'done', `sa'y: temiz iz → 7 şavt, Merve'de biter (${a.st.laps}; ${a.ev.join(',')})`);
  const b = walkSay({ legs: 7, sigma: 8, acc: 12, seed: 4, lateral: 20 });
  const bEarly = b.lapS.some((s, i) => (i % 2 === 0 ? s < MASA_LENGTH - 60 : s > 60));
  ok(b.st.laps === 7 && !bEarly, `sa'y: σ=8 m gürültü, şerit değiştirme → 7 şavt, uca varmadan sayım yok (${b.st.laps}; ${b.lapS.map((s) => Math.round(s)).join(',')})`);
  const c = walkSay({ legs: 7, sigma: 6, acc: 10, seed: 9, outliers: 0.05 });
  ok(c.st.laps === 7, `sa'y: %5 sıçrayan ölçüm → yine 7 şavt (${c.st.laps})`);
  const d = walkSay({ legs: 3, sigma: 6, acc: 10, seed: 2, linger: 240 });
  ok(d.st.laps === 3, `sa'y: uçta 4 dk bekleme fazladan saymıyor (${d.st.laps}/3)`);
  const e = walkSay({ legs: 1, sigma: 4, acc: 8, seed: 5, startAt: 'marwa' });
  ok(e.st.laps === 0 && !e.st.started && e.ev.includes('wrongStart'), `sa'y: Merve'den başlanan ilk yol sayılmaz, uyarı verilir (${e.ev.join(',')})`);
  const e2 = walkSay({ legs: 2, sigma: 4, acc: 8, seed: 6, startAt: 'marwa' });
  ok(e2.st.laps === 1 && e2.st.started, `sa'y: Merve → Safâ (sayılmaz) sonra Safâ → Merve = 1 şavt (${e2.st.laps})`);
  const f = walkSay({ legs: 4, sigma: 30, acc: 55, seed: 3 });
  ok(f.st.laps === 0 && f.st.quality !== 'good', `sa'y: GPS zayıfken otomatik sayım yok (${f.st.quality})`);
  const g = walkSay({ legs: 7, sigma: 5, acc: 8, seed: 8, speed: 3.5 });
  ok(g.st.laps === 7, `sa'y: tekerlekli sandalye/araba hızı (3,5 m/sn) → 7 şavt (${g.st.laps})`);
  let over = 0, earlyN = 0, runs = 0;
  for (const sigma of [3, 6, 10, 15]) for (let seed = 1; seed <= 10; seed++) {
    runs++;
    const x = walkSay({ legs: 8, sigma, acc: sigma * 1.5, seed: seed * 17 + sigma, lateral: 25, outliers: 0.03 });
    if (x.st.laps > 7) over++;
    if (x.lapS.some((s, i) => (i % 2 === 0 ? s < MASA_LENGTH - 70 : s > 70))) earlyN++;
  }
  ok(over === 0 && earlyN === 0, `sa'y: ${runs} rastgele iz (σ 3–15 m) → fazla sayım ${over}, erken sayım ${earlyN}`);
  const h = adjustSay(adjustSay(startSayManual(initialSay()), 1), 1);
  ok(h.laps === 2 && h.toward === 'marwa' && adjustSay(h, -1).toward === 'safa', "sa'y: elle +1/−1 ve yön");
}

// ── Kaza takibi ──
{
  ok(toDays(1, 2, 3) === 365 + 60 + 3 && toDays(0.5, 0, 0) === 183, 'kaza: yıl/ay/gün → gün (yukarı yuvarlama)');
  let k = setOwedDays(initialKaza(), 400, 30, false);
  ok(prayersLeft(k) === 400 * 6 && remaining(k, 'oruc') === 30, `kaza: 400 gün → 2400 namaz (vitir dahil), 30 oruç (${prayersLeft(k)})`);
  ok(prayersLeft({ ...k, vitir: false }) === 2000, 'kaza: vitir kapalıyken 5 vakit');
  const d1 = new Date(2026, 10, 25, 10);
  k = markKaza(markKaza(markKaza(k, 'sabah', 1, d1), 'ogle', 1, d1), 'sabah', 1, new Date(2026, 10, 24, 9));
  ok(k.done.sabah === 2 && k.done.ogle === 1 && prayersLeft(k) === 2397, 'kaza: kıldım → kalan düşer');
  const w = lastDays(k, 7, d1);
  ok(w.length === 7 && w[6].count === 2 && w[5].count === 1 && w[0].count === 0, `kaza: son 7 gün (${w.map((x) => x.count).join(',')})`);
  k = markKaza(k, 'ogle', -1, d1);
  ok(k.done.ogle === 0 && (k.days['2026-11-25'].ogle ?? 0) === 0, 'kaza: geri al');
  const z = markKaza(setOwedDays(initialKaza(), 1, 0, false), 'yatsi', 1, d1);
  ok(markKaza(z, 'yatsi', 1, d1) === z, 'kaza: borçtan fazla ödenemez');
  ok(daysToFinish(setOwedDays(initialKaza(), 365, 0, false)) === 365 && daysToFinish({ ...setOwedDays(initialKaza(), 365, 0, false), dailyGoal: 2 }) === 183, 'kaza: bitiş süresi günlük hedefe göre');
  const add = setOwedDays(setOwedDays(initialKaza(), 10, 5, false), 5, 2, true);
  ok(add.owed.ogle === 15 && add.owed.oruc === 7, 'kaza: mevcut borca ekleme');
  const one = setOwedDays(add, 0, 0, true, { sabah: 2 });
  ok(one.owed.sabah === add.owed.sabah + 2 && one.owed.ogle === add.owed.ogle, 'kaza: tek tek kaçan vakit yalnız o vakte eklenir');
  ok(setOwedDays(initialKaza(), 99999, Number.NaN, false).owed.ogle === 36500 && setOwedDays(initialKaza(), 1, Number.NaN, false).owed.oruc === 0, 'kaza: yazım yanlışı sayılar sınırlanır');
}

// ── Zikir istatistikleri ──
{
  const now = new Date(2026, 10, 25, 20);
  const at = (daysAgo: number, h = 9) => new Date(2026, 10, 25 - daysAgo, h).getTime();
  const items = [
    { at: at(0), name: 'Sübhânallah', count: 33 }, { at: at(0, 21), name: 'Elhamdülillah', count: 33 },
    { at: at(1), name: 'Sübhânallah', count: 100 }, { at: at(2), name: 'Salavat', count: 10 },
    { at: at(4), name: 'Salavat', count: 5 }, { at: at(30), name: 'Sübhânallah', count: 1000 },
  ];
  const z = zikirStats(items, now);
  ok(z.today === 66 && z.week.length === 7 && z.week[6].value === 66 && z.week[5].value === 100 && z.week[2].value === 5, `zikir: bugün ve son 7 gün (${z.week.map((x) => x.value).join(',')})`);
  ok(z.streak === 3 && z.weekTotal === 181 && z.month === 181 && z.all === 1181, `zikir: seri ${z.streak}, hafta ${z.weekTotal}, ay ${z.month}, toplam ${z.all}`);
  ok(z.top[0].name === 'Sübhânallah' && z.top[0].count === 1133, 'zikir: en çok çekilen');
  ok(zikirStats(items.filter((i) => i.at < at(0)), now).streak === 2, 'zikir: bugün kayıt yoksa seri dünden sayılır');
  ok(zikirStats([], now).streak === 0 && zikirStats([], now).all === 0, 'zikir: boş defter');
}

// ── Yedek dosyası ──
{
  ok(SKIP('cache:poi:x') && SKIP('tawaf:session') && !SKIP('zikir:log') && !SKIP('kaza:state'), 'yedek: önbellek ve yarım oturumlar yedeğe girmez');
  const b = parseBackup(JSON.stringify({ app: 'MATAF', version: '0.8.0', at: '2026-11-25T20:00:00Z', data: { 'zikir:log': '{"items":[]}' } }));
  ok(b.data['zikir:log'] === '{"items":[]}', 'yedek: geçerli dosya okunur');
  let bad = 0;
  for (const t of ['{}', '{"app":"X","data":{}}', '{"app":"MATAF","data":{"a":1}}', 'yok']) { try { parseBackup(t); } catch { bad++; } }
  ok(bad === 4, `yedek: yanlış ya da bozuk dosya reddedilir (${bad}/4)`);
}

// ── Çevrimdışı harita paketi ──
{
  ok(lon2tile(39.8262, 14) === 10004 && lat2tile(21.4225, 14) === 7193, `çevrimdışı: Kâbe karosu z14 (${lon2tile(39.8262, 14)}/${lat2tile(21.4225, 14)})`);
  const mk = tilesFor(AREAS[0]);
  const md = tilesFor(AREAS[1]);
  const z14 = mk.filter((t) => t.z === 14);
  const kaaba = z14.some((t) => t.x === 10004 && t.y === 7193);
  const arafat = z14.some((t) => t.x === lon2tile(39.984, 14) && t.y === lat2tile(21.355, 14));
  ok(kaaba && arafat && mk.length > 60 && mk.length < 400 && md.length > 40 && md.length < 300, `çevrimdışı: Mekke ${mk.length} karo (Kâbe ve Arafat dahil), Medine ${md.length}`);
  ok(new Set(mk.map((t) => `${t.z}/${t.x}/${t.y}`)).size === mk.length, 'çevrimdışı: karolar tekrar etmiyor');
  const style = {
    version: 8, sprite: 'https://tiles.openfreemap.org/sprites/ofm_f384/ofm', glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
    sources: { ne2_shaded: { type: 'raster', tiles: ['x'] }, openmaptiles: { type: 'vector', url: 'https://tiles.openfreemap.org/planet' } },
    layers: [{ id: 'bg' }, { id: 'ne', source: 'ne2_shaded' }, { id: 'road', source: 'openmaptiles', layout: { 'text-font': ['Noto Sans Regular'] } }, { id: 'poi', source: 'openmaptiles', layout: { 'text-font': ['Noto Sans Bold'] } }],
  };
  const rs = rewriteStyle(style, 'OSM');
  ok(!rs.sources.ne2_shaded && rs.sources.openmaptiles.tiles?.[0] === 'mataf://tiles/{z}/{x}/{y}' && rs.layers.length === 3 && rs.sprite === 'mataf://sprites/ofm_f384~ofm' && rs.glyphs?.startsWith('mataf://fonts/'), 'çevrimdışı: stil yerel adreslere çevrildi, raster katman çıktı');
  ok(fontStacks(style).join('|') === 'Noto Sans Regular|Noto Sans Bold' && GLYPH_RANGES.includes('1536-1791'), 'çevrimdışı: yazı tipleri ve Arapça dilimi');
  const remote = { tiles: 'https://t/planet/v1/{z}/{x}/{y}.pbf', glyphs: 'https://t/fonts/{fontstack}/{range}.pbf', spriteRoot: spriteRoot('https://t/sprites/ofm_f384/ofm') };
  const a = resolveMataf('mataf://tiles/14/10004/7144', remote);
  const b = resolveMataf('mataf://fonts/Noto%20Sans%20Regular/0-255.pbf', remote);
  const c = resolveMataf('mataf://sprites/ofm_f384~ofm@2x.png', remote);
  ok(a?.path === 'tiles/14/10004/7144.pbf' && a.remote === 'https://t/planet/v1/14/10004/7144.pbf' && b?.path === 'fonts/Noto Sans Regular/0-255.pbf' && b.remote === 'https://t/fonts/Noto%20Sans%20Regular/0-255.pbf' && c?.remote === 'https://t/sprites/ofm_f384/ofm@2x.png' && resolveMataf('mataf://x', remote) === null,
    'çevrimdışı: yerel adres → dosya yolu ve ağ adresi');
}

// ── Ana ekran küçük uygulaması (Android) ──
{
  const mk = (d: Date) => {
    const p = new PrayerTimes(new Coordinates(21.4225, 39.8262), d, CalculationMethod.UmmAlQura());
    return { fajr: p.fajr, sunrise: p.sunrise, dhuhr: p.dhuhr, asr: p.asr, maghrib: p.maghrib, isha: p.isha };
  };
  const hm = (d: Date) => `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  const wp = buildWidgetProps({ start: new Date(2026, 10, 25, 9, 0), timesFor: mk, fmt: hm, dayLabel: (d) => String(d.getDate()), place: widgetPlace('makkah', 'tr'), names: ['İmsak', 'Güneş', 'Öğle', 'İkindi', 'Akşam', 'Yatsı'], lang: 'tr', palette: 'kabe', mode: 'system' });
  const wd = wp.days ?? [];
  ok(wd.length === WIDGET_DAYS && wd.every((d) => d.t.length === 6 && d.a.length === 6) && wp.place === 'Mekke' && wp.names?.length === 6, 'küçük uygulama: 30 gün × 6 vakit, yer adı');
  ok(JSON.stringify(wp).length < 12000, `küçük uygulama: veri küçük (${JSON.stringify(wp).length} bayt)`);
  ok(wd.every((d, i) => d.a.every((x, j) => (j === 0 ? i === 0 || Number(x) > Number(wd[i - 1].a[5]) : Number(x) > Number(d.a[j - 1])))), 'küçük uygulama: vakitler sıralı');
  const t1 = Number(wd[0].a[2]) - 60e3;
  const t2 = Number(wd[0].a[5]) + 60e3;
  // yatsı ile ertesi imsak arası; gün sınırı cihazın saat dilimine göre (Türkiye ve Suudi Arabistan aynı)
  const t3 = Math.round((Number(wd[0].a[5]) + Number(wd[1].a[0])) / 2);
  const n1 = widgetNext(wp, t1);
  const n2 = widgetNext(wp, t2);
  const n3 = widgetNext(wp, t3);
  ok(n1?.day === 0 && n1.prayer === 2 && !n1.tomorrow, 'küçük uygulama: öğleden önce → öğle');
  ok(n2?.day === 1 && n2.prayer === 0 && n2.tomorrow === Number(wd[1].s) > t2, 'küçük uygulama: yatsıdan sonra → (yarın) imsak');
  ok(n3?.day === 1 && n3.prayer === 0 && n3.tomorrow === Number(wd[1].s) > t3, 'küçük uygulama: gece → imsak, "yarın" etiketi gün sınırına göre');
  ok(widgetNext(wp, Number(wd[29].a[5]) + 1) === null, 'küçük uygulama: veri bitince güncelleme istenir');
  ok(wp.light?.accent === PALETTES.kabe.light.accent && wp.dark?.accent === PALETTES.kabe.dark.accent && wp.dark?.bg !== wp.light?.bg, 'küçük uygulama: tema renkleri');
}

// ── Küçük uygulama görünümü (0.22.0: palet tonları, şeffaflık, geri sayım, hicrî tarih) ──
{
  const base = { start: new Date(2026, 10, 27, 9, 0), timesFor: (d: Date) => prayerTimes(21.4225, 39.8262, 'UmmAlQura', d), fmt: (d: Date) => `${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`,
    dayLabel: (d: Date) => String(d.getDate()), place: 'Mekke', names: ['İmsak', 'Güneş', 'Öğle', 'İkindi', 'Akşam', 'Yatsı'], lang: 'tr' as const, palette: 'kabe' as PaletteId, mode: 'system' as const };
  const g = buildWidgetProps({ ...base, hijriLabel: (d) => hijriText(d, 'tr') });
  const kd = colorsFor(true, 'kabe');
  ok(g.mode === 'dark' && g.dark?.bg === kd.bg + '99' && g.dark.fill === kd.accent && g.dark.onFill === kd.onAccent,
    `kutu görünümü: varsayılan koyu, %40 şeffaf zemin (${g.dark?.bg}), dolu hap paletin vurgusu`);
  ok(withAlpha('#17120E', 1) === '#17120EFF' && withAlpha('#FBF7F1', 0.2) === '#FBF7F133' && withAlpha('#123456', 0) === '#12345600', 'kutu görünümü: saydamlık #RRGGBBAA');
  const z = buildWidgetProps({ ...base, palette: 'zumrut', style: 'light', clear: 0 });
  ok(z.mode === 'light' && z.light?.bg === colorsFor(false, 'zumrut').bg + 'FF' && z.light.accent === colorsFor(false, 'zumrut').accent && z.dark?.bg !== g.dark?.bg,
    'kutu görünümü: açık seçimi, opak zemin, palet tonları');
  ok(g.left === '{p} vaktine kalan' && g.remain === 'kaldı' && (g.days ?? []).every((d) => /^\d{1,2} \S.* \d{4}$/.test(d.h ?? '')), `kutu görünümü: geri sayım yazıları ve her günde hicrî tarih (${g.days?.[0]?.h})`);
  ok(JSON.stringify(g).length < 14000, `kutu görünümü: veri küçük kalır (${JSON.stringify(g).length} bayt)`);
  ok(widgetMode(undefined, 'dark') === 'dark' && widgetMode('theme', 'light') === 'light' && widgetMode('theme', 'system') === 'system' && widgetMode('light', 'dark') === 'light',
    'kutu görünümü: seçim → çizim kipi');
  ok(buildLogWidgetProps({ title: '', names: [], allDone: '', empty: '', palette: 'gul', mode: 'dark', style: 'theme', clear: 60, log: {}, today: new Date() }).dark?.bg === colorsFor(true, 'gul').bg + '66',
    'kutu görünümü: takip kutusunda tema ve şeffaflık');
  const weak: string[] = [];
  for (const dark of [false, true]) for (const pid of Object.keys(PALETTES) as PaletteId[]) {
    const c = colorsFor(dark, pid);
    if (contrast(c.fill, c.onAccent) < 4.5) weak.push(`${pid}/${dark ? 'koyu' : 'açık'}`);
  }
  ok(weak.length === 0, `kutu görünümü: her palette dolu hap yazısı AA (zayıf: ${weak.join(', ') || 'yok'})`);
}

// ── Hac modu ──
{
  const ymd = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const cal = hajjCalendar(new Date(2026, 10, 26, 9));
  ok(!!cal && ymd(cal.arefe) === '2027-05-15' && ymd(cal.days[0].date) === '2027-05-14' && ymd(cal.days[5].date) === '2027-05-19', `hac: 1448 Arefe 15 Mayıs 2027 (${cal && ymd(cal.arefe)})`);
  const calIn = hajjCalendar(new Date(2027, 4, 16, 20));
  ok(!!calIn && ymd(calIn.days[0].date) === '2027-05-14', 'hac: bayram günündeyken bu yılın takvimi');
  if (cal) {
    const p1 = hajjPhase(new Date(2027, 4, 15, 14), cal);
    const p2 = hajjPhase(new Date(2027, 4, 10, 9), cal);
    const p3 = hajjPhase(new Date(2027, 4, 21, 9), cal);
    ok(p1.kind === 'during' && p1.dh === 9 && p2.kind === 'before' && p2.days === 5 && p3.kind === 'after', 'hac: gün evresi (Arefe, 5 gün kala, sonra)');
    const fajr = (d: number, h = 4, m = 20) => new Date(2027, 4, d, h, m);
    ok(eidDayAt(new Date(2027, 4, 17, 3, 0), cal, fajr(17)) === 1 && eidDayAt(new Date(2027, 4, 17, 10, 0), cal, fajr(17)) === 2 && eidDayAt(new Date(2027, 4, 15, 10, 0), cal, fajr(15)) === null, 'hac: imsaktan önce önceki günün atışı sürer');
  }
  const s1 = hajjSoon(new Date(2027, 4, 10, 9));
  const s2 = hajjSoon(new Date(2027, 4, 15, 9));
  ok(!hajjSoon(new Date(2026, 10, 26, 9)) && s1?.phase.kind === 'before' && s1.phase.days === 5 && s2?.phase.kind === 'during' && !hajjSoon(new Date(2027, 4, 21, 9)), 'hac: ana sayfa kartı yalnız hac günlerine yakınken');
  const rahme = HAC_PLACES.find((x) => x.id === 'rahme')!;
  const kabe = { lat: 21.4225, lng: 39.8262 };
  ok(arafatCheck(rahme).state === 'inside' && arafatCheck(kabe).state === 'outside', 'hac: Cebel-i Rahme Arafat içinde, Kâbe dışında');
  ok(haramCheck(kabe).state === 'inside' && haramCheck(rahme).state === 'outside', 'hac: Kâbe Harem içinde, Arafat Harem dışında');
  const mina = HAC_PLACES.find((x) => x.id === 'mina')!;
  ok(haramCheck(mina).state === 'inside', 'hac: Mina Harem sınırları içinde');
  // Arafat batı sınırındaki bir işaretten 40 m ve 400 m dışarı (batıya)
  const edge = { lat: 21.3501, lng: 39.96094 };
  const west = (m: number) => ({ lat: edge.lat, lng: edge.lng - m / (111320 * Math.cos((edge.lat * Math.PI) / 180)) });
  ok(arafatCheck(west(40)).state === 'near' && arafatCheck(west(400)).state === 'outside', 'hac: sınıra yakınken "tabelaya bakın"');
  ok(arafatCheck(rahme, 2000).state === 'near', 'hac: GPS hatası büyükse kesin söylenmez');
  const nam = NAMIRA_MOSQUE.map(([lat, lng]) => insidePoly({ lat, lng }, ARAFAT_AREA));
  ok(nam.some((x) => x) && nam.some((x) => !x), 'hac: Nemire Mescidi sınırın üzerinde (bir kısmı dışarıda)');

  let c = emptyCount();
  let r = throwPebble(c, 1, 'kucuk');
  ok(r.event === 'not-today', 'cemre: 1. gün küçük cemre yok');
  for (let i = 0; i < 7; i++) { r = throwPebble(c, 1, 'akabe'); c = r.counts; }
  ok(r.event === 'day-done' && throwPebble(c, 1, 'akabe').event === 'full', 'cemre: 1. gün Akabe 7 taş');
  c = emptyCount();
  r = throwPebble(c, 2, 'orta');
  ok(r.orderWarn && r.event === 'ok', 'cemre: sıra uyarısı (Hanefî: sünnet, engellemez)');
  c = emptyCount();
  let last: ThrowResult = r;
  for (const id of CEMRE_IDS) for (let i = 0; i < 7; i++) { last = throwPebble(c, 2, id); c = last.counts; if (i === 6 && id !== 'akabe') ok(last.event === 'cemre-done', `cemre: ${id} bitti`); }
  ok(last.event === 'day-done' && dayThrown(c, 2) === 21 && !last.orderWarn, 'cemre: 2. gün 21 taş');
  ok(undoPebble(c, 'akabe').akabe === 6 && undoPebble(emptyCount(), 'akabe').akabe === 0, 'cemre: geri al');
  ok(pebblesTotal(true) === 70 && pebblesTotal(false) === 49, 'cemre: toplam 70 / 49');
  const t = (d: number) => ({ fajr: new Date(2027, 4, d, 4, 20), sunrise: new Date(2027, 4, d, 5, 40), dhuhr: new Date(2027, 4, d, 12, 20), maghrib: new Date(2027, 4, d, 19, 0) });
  const w1 = throwWindow(1, t(16), t(17));
  const w2 = throwWindow(2, t(17), t(18));
  const w4 = throwWindow(4, t(19), t(20));
  ok(windowState(new Date(2027, 4, 16, 3, 0), w1) === 'before' && windowState(new Date(2027, 4, 16, 23, 0), w1) === 'open' && windowState(new Date(2027, 4, 17, 4, 30), w1) === 'after', 'cemre: 1. gün imsaktan ertesi imsaka');
  ok(windowState(new Date(2027, 4, 17, 11, 0), w2) === 'before' && windowState(new Date(2027, 4, 17, 13, 0), w2) === 'open', 'cemre: 2. gün öğleden önce olmaz');
  ok(windowState(new Date(2027, 4, 19, 9, 0), w4) === 'early' && windowState(new Date(2027, 4, 19, 19, 30), w4) === 'after', 'cemre: 4. gün (Ebû Hanîfe: öğleden önce caiz), gün batımında biter');
}

// ── Dini içerik: her dua ve adımın dayanağı var ──
{
  const texts = [...DUA_LIB.flatMap((c) => c.items.filter((d): d is DuaText => 'ar' in d)), ...TAWAF_DHIKR, TESRIK_TEKBIR, CEMRE_TEKBIR, MESAR_AYAH, AREFE_DUA];
  const noRef = texts.filter((d) => !d.ref || d.ref.trim().length < 4).map((d) => d.id);
  ok(noRef.length === 0, `kaynak: her duada kaynak var (${texts.length} dua${noRef.length ? '; eksik: ' + noRef.join(',') : ''})`);
  const noSrc = HAC_STEPS.filter((s) => s.src.length === 0).map((s) => s.id);
  ok(noSrc.length === 0 && HAC_STEPS.length === 9, 'kaynak: her hac adımında dayanak var');
  const types = (['temettu', 'kiran', 'ifrad'] as const).map((ty) => HAC_STEPS.filter((s) => !s.types || s.types.includes(ty)).map((s) => s.id));
  ok(types.every((l) => l.includes('arafat') && l.includes('ziyaret') && l.length === 8) && types[0].includes('umre') && !types[2].includes('umre'), 'hac: her türde 8 adım (temettu umreyle, ifrad/kıran kudümle)');
  const arOk = texts.every((d) => /[\u0600-\u06FF]/.test(d.ar));
  ok(arOk, 'kaynak: her duanın Arapça metni var');
}

// ── Aile / grup konumu ──
{
  ok(normalizeCode(' ab-c2 3x9 ') === 'ABC23X' && isValidCode('ABC23X') && !isValidCode('ABC10X') && !isValidCode('ABC23'), 'grup: davet kodu biçimi (karışan harf yok)');
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const codes = Array.from({ length: 200 }, () => makeCode(rnd));
  ok(codes.every(isValidCode) && new Set(codes).size > 195, 'grup: üretilen kodlar geçerli ve çeşitli');
  ok(colorFor('Ahmet') === colorFor('Ahmet') && MEMBER_COLORS.includes(colorFor('Zeynep')), 'grup: ada göre kararlı renk');
  ok(MEMBER_COLORS.every((c) => contrast('#FFFFFF', c) >= 4.5), 'grup: üye renklerinin üstünde beyaz baş harf okunur');
  const now = 1_800_000_000_000;
  ok(freshness(now - 30e3, now) === 'live' && freshness(now - 10 * 60e3, now) === 'recent' && freshness(now - 60 * 60e3, now) === 'stale' && freshness(null, now) === 'none', 'grup: konum tazeliği');
  const me = { lat: 21.4225, lng: 39.8262 };
  const list: GroupMember[] = [
    { userId: 'z', name: 'Uzak', color: '#000000', sharing: true, lat: 21.43, lng: 39.83 },
    { userId: 'y', name: 'Konumsuz', color: '#000000', sharing: true },
    { userId: 'x', name: 'Yakın', color: '#000000', sharing: true, lat: 21.4228, lng: 39.8265 },
    { userId: 'm', name: 'Ben', color: '#000000', sharing: true, me: true },
  ];
  ok(sortMembers(list, me).map((m) => m.userId).join('') === 'mxzy', 'grup: ben, yakın, uzak, konumsuz sırası');
  const t0 = now;
  const last = { at: t0, lat: 21.4225, lng: 39.8262 };
  ok(shouldSend(null, me, t0) && !shouldSend(last, { lat: 21.4228, lng: 39.8262 }, t0 + 10e3) && shouldSend(last, { lat: 21.4228, lng: 39.8262 }, t0 + 20e3)
    && !shouldSend(last, { lat: 21.42252, lng: 39.8262 }, t0 + 60e3) && shouldSend(last, me, t0 + 121e3), 'grup: konum gönderme sıklığı (25 m / 2 dk)');
  ok(inviteText('ABC23X', 'Ailem', 'tr').includes('ABC23X') && inviteText('ABC23X', 'Ailem', 'en').includes('Ailem'), 'grup: davet metni');
}

// ── Umre rehberi içeriği ──
{
  const ids = UMRE_STEPS.map((x) => x.id);
  ok(new Set(ids).size === ids.length && ids[0] === 'mikat' && ids.at(-1) === 'tiras', `umre: adımlar sırayla ve tekil (${ids.join(' → ')})`);
  ok(UMRE_STEPS.every((x) => x.title.tr && x.title.en && x.todo.length > 0 && x.todo.every((t) => t.tr && t.en)), 'umre: her adımda TR/EN başlık ve yapılacaklar');
  ok(IHRAM_RULES.length >= 6 && IHRAM_RULES.every((x) => x.rule.tr && x.penalty.tr && x.rule.en && x.penalty.en), 'umre: ihram yasakları ve cezaları dolu');
  ok(UMRE_STEPS.find((x) => x.id === 'tavaf')?.action?.to === '/tavaf' && UMRE_STEPS.find((x) => x.id === 'say')?.action?.to === '/say', 'umre: tavaf ve sa’y adımları asistanlara bağlı');
}

// ── Kâbe geometrisi ve bölgeler ──
{
  const b = (k: keyof typeof CORNERS) => Math.round(bearingOf(CORNERS[k]));
  const side = (i: number) => Math.hypot(KAABA_POLY[i][0] - KAABA_POLY[(i + 1) % 4][0], KAABA_POLY[i][1] - KAABA_POLY[(i + 1) % 4][1]);
  ok(b('aswad') > 95 && b('aswad') < 125 && b('iraqi') < 25 && b('yamani') > 180 && b('yamani') < 200 && Math.abs(side(0) - 12.86) < 0.01 && Math.abs(side(1) - 11.03) < 0.01,
    `Kâbe: Hacerü'l-Esved ${b('aswad')}°, Irâkî ${b('iraqi')}°, Şâmî ${b('shami')}°, Yemânî ${b('yamani')}°; duvarlar 12,86 / 11,03 m`);
  const order = [2, 50, 99, 140, 180, 230, 279, 320].map(zoneOf).join('>');
  ok(order === 'start>door>iraqi>hijr>shami>west>yamani>rabbana', `tavaf bölgeleri sırası (${order})`);
}
// ── Kur'an numaralandırması ve dua kütüphanesi ──
{
  let total = 0; for (let i = 1; i <= 114; i++) total += surahLength(i);
  ok(total === 6236 && globalAyah(2, 201) === 208 && globalAyah(36, 1) === 3706, `Mushaf: 6236 ayet; Bakara 201 → 208 (API ile aynı)`);
  const refs = DUA_LIB.flatMap((c) => c.items).filter(isQuranRef);
  const bad = refs.filter((r) => { const [s, a, to = a] = r.quran; return s < 1 || s > 114 || a < 1 || to < a || to > surahLength(s); });
  const texts = DUA_LIB.flatMap((c) => c.items).filter((d) => !isQuranRef(d)) as { ar: string; tr: string; ref: string }[];
  ok(bad.length === 0 && texts.every((d) => d.ar && d.tr && d.ref), `dua kütüphanesi: ${DUA_LIB.length} kategori, ${refs.length} ayet + ${texts.length} metin kaydı; geçersiz ayet referansı ${bad.length}`);
}

// ── En yakın cami (Overpass yanıtı benzetimi) ──
async function mosqueChecks() {
  const o = { lat: 41.0082, lng: 28.9784 }; // İstanbul, Sultanahmet
  const at = (dn: number, de: number) => ({ lat: o.lat + dn / 111320, lon: o.lng + de / (111320 * Math.cos((o.lat * Math.PI) / 180)) });
  const sample: { elements: El[] } = { elements: [
    { type: 'node', id: 1, ...at(300, 0), tags: { amenity: 'place_of_worship', religion: 'muslim', name: 'Sultan Ahmet Camii', 'name:en': 'Blue Mosque', wheelchair: 'yes' } },
    { type: 'way', id: 2, center: at(320, 15), tags: { building: 'mosque', name: 'Sultan Ahmet Camii' } },
    { type: 'node', id: 3, ...at(0, 800), tags: { amenity: 'place_of_worship', religion: 'muslim', place_of_worship: 'musalla' } },
    { type: 'node', id: 4, ...at(-1200, 0), tags: { amenity: 'place_of_worship', religion: 'multifaith', name: 'Prayer room' } },
    { type: 'way', id: 5, center: at(100, 100), tags: { building: 'mosque', religion: 'christian', name: 'Eski cami (kilise)' } },
    { type: 'node', id: 6, ...at(50, 50), tags: { amenity: 'place_of_worship', religion: 'muslim', disused: 'yes', name: 'Kapalı' } },
    { type: 'relation', id: 7, tags: { amenity: 'place_of_worship', religion: 'muslim' } },
  ] };
  const list = parseOverpass(sample, o, 'en');
  ok(list.length === 3 && list[0].name === 'Blue Mosque' && list[0].wheelchair === true && list[1].kind === 'musalla' && list[2].kind === 'multifaith' && Math.abs(list[0].dist - 300) < 5,
    `cami listesi: ${list.map((m) => `${m.name || '(isimsiz)'}/${m.kind}/${Math.round(m.dist)}m`).join(', ')} (kilise, kapalı ve konumsuz kayıt elendi, bina+nokta birleşti)`);

  // Yarıçap büyütme ve yedek sunucu
  const calls: string[] = [];
  const fetcher: Fetcher = async (url0, init) => {
    if (url0.includes('photon')) throw new Error('photon down');
    const url = url0.split('?')[0];
    const radius = Number(/around:(\d+)/.exec(decodeURIComponent(init.body ?? url0))![1]);
    calls.push(`${OVERPASS_ENDPOINTS.indexOf(url)}:${radius}`);
    if (url === OVERPASS_ENDPOINTS[0]) return { ok: false, status: 504, json: async () => ({}) };
    return { ok: true, status: 200, json: async () => (radius >= 10000 ? sample : { elements: [] }) };
  };
  const r = await findMosques(o, 'tr', { fetcher, minCount: 3 });
  ok(r.radius === 10000 && r.mosques.length === 3 && calls.join(' ') === '0:1500 1:1500 0:4000 1:4000 0:10000 1:10000',
    `Photon yoksa Overpass: 1,5 → 4 → 10 km büyüdü, çöken sunucudan aynaya geçti (${calls.join(' ')})`);

  // Photon: kilise elenir; çoğunluğu cami olan bölgede adsız ibadet yerleri de alınır; uzaktaki adlı sonuç yarıçap dışında
  const pf = (name: string, dx: number, dy: number, id: number) => ({ geometry: { coordinates: [at(dx, dy).lon, at(dx, dy).lat] as [number, number] }, properties: { name, osm_type: 'N', osm_id: id, osm_key: 'amenity', osm_value: 'place_of_worship' } });
  const near = parsePhotonMosques({ features: [pf('Fatih Camii', 200, 0, 1), pf('St. Mary Church', 100, 0, 2), pf('', 0, 400, 3), pf('Ayasofya', -300, 0, 4), pf('Süleymaniye Camii', 0, -700, 5)] }, o);
  const far = parsePhotonMosques({ features: [pf('Moschee Berlin', 90000, 0, 9), pf('Fatih Camii', 200, 0, 1)] }, o);
  const picked = pickMosques(near, far, 1500);
  ok(picked.length === 4 && picked[0].name === 'Fatih Camii' && !picked.some((m) => /Church|Berlin/.test(m.name)), `Photon cami seçimi: ${picked.map((m) => m.name || '(adsız)').join(', ')}`);
  const nonMuslim = pickMosques(parsePhotonMosques({ features: [pf('Dom', 100, 0, 1), pf('Kapelle', 200, 0, 2), pf('', 300, 0, 3), pf('Al-Nur Moschee', 900, 0, 4)] }, o), [], 1500);
  ok(nonMuslim.length === 1 && nonMuslim[0].name === 'Al-Nur Moschee', 'Müslüman olmayan bölgede yalnız adı cami olanlar');

  // İnternet yok: son sonuç gösterilir, mesafeler yeni konuma göre
  let stored = '';
  const cache = { get: async () => stored || null, set: async (v: string) => { stored = v; } };
  await findMosques(o, 'tr', { fetcher: async (u) => { if (u.includes('photon')) throw new Error('x'); return { ok: true, status: 200, json: async () => sample }; }, cache });
  const moved = { lat: o.lat + 300 / 111320, lng: o.lng };
  const off = await findMosques(moved, 'tr', { fetcher: async () => { throw new Error('offline'); }, cache });
  ok(!!off.offline && off.mosques[0].dist < 30, `internet yokken son arama gösteriliyor, mesafe yeni konuma göre (${Math.round(off.mosques[0].dist)} m)`);
  let threw = false;
  try { await findMosques(o, 'tr', { fetcher: async () => { throw new Error('offline'); } }); } catch { threw = true; }
  ok(threw, 'internet ve kayıt yoksa hata gösteriliyor (sessizce boş liste değil)');

  const kaaba = { lat: 21.42252, lng: 39.82621 };
  const b = bearingDeg(o, kaaba);
  const d = distanceM(o, kaaba) / 1000;
  ok(b > 150 && b < 153 && d > 2350 && d < 2450, `yön/mesafe: İstanbul → Kâbe ${b.toFixed(1)}° (kıble), ${Math.round(d)} km`);
}


// ── Tema: her palet açık/koyu kipte WCAG AA (4.5:1) kontrastı sağlamalı ──
for (const dark of [false, true]) for (const p of Object.keys(PALETTES) as PaletteId[]) {
  const c = colorsFor(dark, p);
  const pairs: [string, number][] = [
    ['onAccent/fill', contrast(c.onAccent, c.fill)], ['accent/bg', contrast(c.accent, c.bg)],
    ['accent/accentSoft', contrast(c.accent, c.accentSoft)], ['accent/accentTint', contrast(c.accent, c.accentTint)],
    ['ink/surface', contrast(c.ink, c.surface)], ['muted/bg', contrast(c.muted, c.bg)], ['muted/surface', contrast(c.muted, c.surface)],
    ['accent/surface', contrast(c.accent, c.surface)], ['ink2/surface', contrast(c.ink2, c.surface)],
    ['onInk/ink', contrast(c.onInk, c.ink)], ['closed/closedTint', contrast(c.closed, c.closedTint)], ['open/openTint', contrast(c.open, c.openTint)],
    ['limited/limitedTint', contrast(c.limited, c.limitedTint)], ['user/userTint', contrast(c.user, c.userTint)],
    ['greenText/bg', contrast(c.greenText, c.bg)], ['greenText/surface', contrast(c.greenText, c.surface)], ['greenText/greenTint', contrast(c.greenText, c.greenTint)],
    ['onAlarm/alarm', contrast(c.onAlarm, c.alarm)], ['ink/accentTint', contrast(c.ink, c.accentTint)], ['ink2/accentTint', contrast(c.ink2, c.accentTint)],
    ['onStatus/closed', contrast(c.onStatus, c.closed)], ['onStatus/open', contrast(c.onStatus, c.open)],
    ['onStatus/limited', contrast(c.onStatus, c.limited)], ['onStatus/user', contrast(c.onStatus, c.user)],
    ['white/green', contrast('#FFFFFF', c.green)], ['ink/limitedFill', contrast('#17181C', c.limitedFill)],
    ...(dark ? [] : [['green/bg', contrast(c.green, c.bg)] as [string, number]]),
  ];
  // Kalem takımı (0.29.0): yazılar kâğıtta (bg), yaprakta (card) ve fosforlu lekede (mark); çizgi ve halkalar ≥ 3
  for (const on of ['bg', 'card', 'surface'] as const) for (const k of ['ink', 'ink2', 'muted', 'accent', 'closed', 'limited', 'open', 'greenText'] as const) pairs.push([`${k}/${on}`, contrast(c[k], c[on])]);
  pairs.push(['ink/mark', contrast(c.ink, c.mark)], ['ink2/mark', contrast(c.ink2, c.mark)]);
  const lines: [string, number][] = (['bg', 'card'] as const).flatMap((on) => (['line', 'ring', 'gold', 'user', 'alarm', ...(dark || p !== 'altin' ? ['fill' as const] : [])] as const).map((k): [string, number] => [`${k}/${on}`, contrast(c[k], c[on])]));
  lines.push(['ring/mark', contrast(c.ring, c.mark)]);
  const bad = [...pairs.filter(([, v]) => v < 4.5), ...lines.filter(([, v]) => v < 3)];
  ok(!bad.length, `kontrast ${dark ? 'koyu' : 'açık'}/${p}${bad.length ? ': ' + bad.map(([k, v]) => `${k}=${v.toFixed(2)}`).join(' ') : ''}`);
}

// ── Açılış ekranı: app.json'daki zeminler paletlerin kâğıdıyla aynı (yoksa açılışta başka renk parlar) ──
{
  type Paper = { light: string; dark: string };
  const plugins = (JSON.parse(readFileSync('app.json', 'utf8')) as { expo: { plugins: (string | [string, unknown])[] } }).expo.plugins;
  const options = <T,>(name: string) => (plugins.find((p) => Array.isArray(p) && p[0] === name)?.[1] ?? {}) as T;
  const base = options<{ backgroundColor?: string; dark?: { backgroundColor?: string } }>('expo-splash-screen');
  const papers = { ...options<Partial<Record<PaletteId, Paper>>>('./plugins/withPaletteSplash'), kabe: { light: base.backgroundColor, dark: base.dark?.backgroundColor } };
  const wrong = (Object.keys(PALETTES) as PaletteId[]).filter((p) => papers[p]?.light !== colorsFor(false, p).bg || papers[p]?.dark !== colorsFor(true, p).bg);
  ok(!wrong.length, `açılış ekranı: beş paletin kâğıdı app.json'da${wrong.length ? ' değil: ' + wrong.join(', ') : ''}`);
  const kt = readFileSync('modules/mataf-splash/android/src/main/java/app/mataf/splash/MatafSplashModule.kt', 'utf8');
  ok(/PREFIX = '(\w+)'/.exec(readFileSync('plugins/withPaletteSplash.js', 'utf8'))?.[1] === /"(\w+)\$palette"/.exec(kt)?.[1], 'açılış ekranı: eklentinin ürettiği tema adını yerel kod arıyor');
}

// ── Telefonun kendi yedeği: internetsiz paket dışarıda kalmazsa 25 MB sınırı aşılır, namaz kayıtları da yedeklenmez ──
{
  const pack = /new Directory\(Paths\.document, '(\w+)'\)/.exec(readFileSync('src/services/offline.ts', 'utf8'))?.[1];
  ok(!!pack && readFileSync('plugins/withBackupRules.js', 'utf8').includes(`<exclude domain="file" path="${pack}"/>`) && readFileSync('app.json', 'utf8').includes('"./plugins/withBackupRules"'),
    'telefonun yedeği: internetsiz paketin klasörü yedeğe girmiyor');
}

// ── Harita döndürme: derinlik sırası ekrandaki konumla aynı olmalı, sahne her açıda kurulmalı ──
{
  const rnd = rng(7);
  let mism = 0;
  for (const rot of [-35, 0, 45, 90, 180, 270, 333]) {
    const cam = new Cam(1.3, 200, 300, rot);
    for (let i = 0; i < 200; i++) {
      const a: [number, number] = [rnd() * 600 - 300, rnd() * 600 - 300];
      const b: [number, number] = [rnd() * 600 - 300, rnd() * 600 - 300];
      const dd = cam.depthOf(a[0], a[1]) - cam.depthOf(b[0], b[1]);
      const dy = cam.P(a[0], a[1])[1] - cam.P(b[0], b[1])[1];
      if (Math.abs(dd) > 1e-6 && Math.sign(dd) !== Math.sign(dy)) mism++;
    }
  }
  ok(mism === 0, `dönen kamerada önde olan nokta ekranda aşağıda (${mism} uyumsuz)`);
  const lens = [0, 90, 180, 270].map((rot) => { const m = buildMakkah(new Cam(1, 0, 0, rot)); return m.below.length + m.above.length + m.ghost.length; });
  // Arka yüzler gizlendiği için parça sayısı açıya göre birkaç adet oynar
  ok(lens.every((n) => Math.abs(n - lens[0]) <= lens[0] * 0.05 && n > 20), `Mekke sahnesi her açıda kurulur (${lens.join(',')})`);
  const md = [0, 135, 225].map((rot) => { const m = buildMadinah(new Cam(1, 0, 0, rot)); return Object.values(m).flat().length; });
  // Birleştirme (aynı renkli, örtüşmeyen şekiller tek yol) açıya göre farklı sayıda öğe verir
  ok(md.every((n) => n > 60), `Medine sahnesi her açıda kurulur (${md.join(',')})`);
  // Kuzey oku: ana yönlerde dönüş açısıyla aynı; ara açılarda eğik izdüşüm nedeniyle yatıklaşır
  const needle = (rot: number) => { const c = new Cam(1, 0, 0, rot); const [x0, y0] = c.P(0, 0); const [x1, y1] = c.P(0, -100); return (Math.atan2(x1 - x0, -(y1 - y0)) * 180) / Math.PI; };
  ok([0, 90, 180, -90].every((r) => Math.abs(((needle(r) - r + 540) % 360) - 180) < 0.01), 'pusula: 0/90/180/-90° dönüşte iğne aynı açıda');
  ok(needle(-35) < -35 && needle(-35) > -90, `pusula: varsayılan eğik görünümde kuzey sola yatık (${needle(-35).toFixed(1)}°)`);
}

// ── Beytullah modeli: her açıdan sağlam çizim, ayrıntı ölçeğe göre ──
{
  let bad = 0, minParts = Infinity, maxParts = 0;
  for (let rot = 0; rot < 360; rot += 15) for (const k of [1, 4, 10, 16]) {
    const kb = buildKaaba(new Cam(k, 300, 300, rot));
    const txt = JSON.stringify([...kb.under, ...kb.body]);
    if (/NaN|Infinity/.test(txt)) bad++;
    if (k === 10) { minParts = Math.min(minParts, kb.body.length); maxParts = Math.max(maxParts, kb.body.length); }
  }
  ok(bad === 0, `Kâbe modeli 24 açı × 4 ölçekte geçersiz koordinat üretmez (${bad})`);
  ok(minParts > 60, `yakın planda ayrıntılı (en az ${minParts}, en çok ${maxParts} parça)`);
  ok(buildKaaba(new Cam(1, 0, 0, 0)).body.length < buildKaaba(new Cam(10, 0, 0, 0)).body.length / 2, 'uzak ölçekte ayrıntı azalır (harita hızlı kalır)');
  // Altın ve örtü koyu temada gerçek rengini korur
  ok(buildKaaba(new Cam(10, 0, 0, 0)).body.filter((p) => p.keep).length > 40, 'örtü/altın/gümüş koyu temada korunur');
  // Tavaf görünümü: Kâbe büyük (uzaktaki izleyiciyi sığdırmak için en az %25), izleyici ekranda
  for (const [r, bearing] of [[6, 110], [24, 20], [45, 250]] as const) {
    const v = buildTawafView({ width: 390, height: 360, viewerBearing: bearing, radius: r });
    const w = v.kaabaBox.w + 8;
    const front = v.cam.P(Math.sin((bearing * Math.PI) / 180) * r, -Math.cos((bearing * Math.PI) / 180) * r);
    ok(w / 390 > (r > 30 ? 0.25 : 0.38) && w / 390 < 0.6 && front[1] < 360 && front[1] > 0, `tavaf görünümü r=${r} m: Kâbe %${Math.round((w / 390) * 100)} genişlik, izleyici ekranda (y=${Math.round(front[1])})`);
  }
  // Zemin paletin kâğıdı; siyah Kâbe, halka ve yön okları her palette seçilir
  const poor: string[] = [];
  for (const dark of [false, true]) for (const pid of Object.keys(PALETTES) as PaletteId[]) {
    applyTheme(dark, pid);
    const { prims } = buildTawafView({ width: 390, height: 360, viewerBearing: 110, radius: 24, dark });
    const ground = prims[0].t === 'poly' && prims[0].keep ? prims[0].fill ?? '#FF0000' : '#FF0000', lines = prims.filter((x) => x.t === 'path' && x.keep && x.sw === 1.8);
    const arrow = lines[0]?.t === 'path' ? lines[0].stroke ?? ground : ground;
    if (lines.length !== 9 || contrast(ground, arrow) < 4 || contrast(ground, '#1A1A1A') < 1.6 || (dark ? contrast(ground, '#FFFFFF') < 5 : contrast(ground, '#000000') < 15)) poor.push(`${pid}/${dark}`);
  }
  applyTheme(false, 'kabe');
  ok(!poor.length, `tavaf görünümü: zemin paletin kâğıdı, Kâbe ve yön okları seçilir (zayıf: ${poor.join(', ') || 'yok'})`);
}

// ── Tavaf sahnesinde kullanıcı noktası: üst katta ve kamera başka yandan bakarken de ekranda, Kâbe'ye göre yönü aynı ──
{
  let bad = 0;
  for (const [w, h] of [[393, 340], [320, 300]]) for (const r of [12, 40, 60, 90, 180]) for (let b = 0; b < 360; b += 15) for (const seen of [b, 130]) {
    const { cam } = buildTawafView({ width: w, height: h, viewerBearing: seen, radius: r });
    const c = cam.P(0, 0);
    const p = cam.P(Math.sin((b * Math.PI) / 180) * r, -Math.cos((b * Math.PI) / 180) * r);
    const [x, y] = keepInside(p, c, w, h, 16);
    const turn = Math.abs(Math.atan2(y - c[1], x - c[0]) - Math.atan2(p[1] - c[1], p[0] - c[0]));
    if (x < 15.9 || y < 15.9 || x > w - 15.9 || y > h - 15.9 || Math.min(turn, 2 * Math.PI - turn) > 0.01) bad++;
  }
  ok(bad === 0, `tavaf görünümü: kullanıcı noktası her uzaklık ve yönde ekranda (${bad} dışarıda)`);
}

// ── Mescid-i Haram silüeti: her açı ve ölçekte geçerli çizim, ayrıntı düzeyi, gece ışıkları ──
{
  let bad = 0;
  for (let rot = 0; rot < 360; rot += 30) for (const k of [0.4, 0.8, 1.6, 4]) {
    const m = buildMakkah(new Cam(k, 200, 300, rot));
    if (/NaN|Infinity/.test(JSON.stringify(m))) bad++;
  }
  ok(bad === 0, `Haram sahnesi 12 açı × 4 ölçekte geçersiz koordinat üretmez (${bad})`);
  const near = buildMakkah(new Cam(1.6, 200, 300, -35));
  const all = [...near.below, ...near.above, ...near.ghost];
  ok(all.filter((p) => p.nfill).length >= 8, 'gece temasında pencereler ve kapılar aydınlık');
  // OSM'nin ~820 parçası birleştirmeden sonra; Saat Kulesi yarı saydam katmanda
  ok(all.length < 900, `yakın görünümde şekil sayısı makul (${all.length}; yarı saydam ${near.ghost.length})`);
  const md = buildMadinah(new Cam(1.6, 200, 300, -35));
  ok(!/NaN|Infinity/.test(JSON.stringify(md)), 'Nebevî sahnesi geçerli');
}

// ── Gerçek 3D veri (OpenStreetMap): çözme, minareler, dışbükey bölme, çizim sırası, birleştirme ──
{
  const mk = decodeOsm3d(HARAM_3D);
  const md = decodeOsm3d(NABAWI_3D);
  ok(mk.parts.length === 823 && mk.outer.length === 3 && mk.inner.length === 1, `Haram verisi: ${mk.parts.length} parça, ${mk.outer.length} dış hat, ${mk.inner.length} avlu`);
  ok(md.marks.length === 10 && md.marks.filter((m) => m[2] > 100).length === 6, `Nebevî: 10 minare (6 × 104 m, 4 × 70 m)`);
  ok(mk.parts.every((p) => p.h1 > p.h0 || p.h1 === p.h0) && Math.max(...mk.parts.map((p) => p.h1)) === 601, 'Saat Kulesi alemi 601 m; ters yükseklik kalmadı');
  const { towers } = findTowers(mk.parts);
  ok(towers.length === 13 && towers.filter((t) => t.top > 130).length === 4, `Haram'da 13 minare bulundu (${towers.length}; 4'ü genişlemede ${towers.filter((t) => t.top > 130).map((t) => t.top).join('/')} m)`);
  const ring = mk.parts.find((p) => p.h0 === 0 && p.h1 === 9.5)!;
  const pcs = convexPieces(ring.pts);
  const areaSum = pcs.reduce((a, q) => a + Math.abs(signedArea(q.pts)), 0);
  ok(pcs.length > 1 && Math.abs(areaSum - Math.abs(signedArea(ring.pts))) < 1 && pcs.every((q) => q.pts.length >= 3), `Mataf halkası ${pcs.length} dışbükey parçaya bölündü (alan korunur)`);
  // İki kutu: önde (güneyde) olan sonra çizilir; dönünce sıra değişir
  const box = (y: number, c: string) => `0 100 F 0 - ${c} ${c} p 0 ${y} 100 0 0 100 -100 0`;
  const data = decodeOsm3d(`pal #ff0000 #0000ff\n${box(0, '0')}\n${box(300, '1')}`);
  const mdl = buildModel({ data, paint: (p) => ({ wall: p.wall!, roof: p.roof === 'F' ? p.wall! : '#000000' }) });
  const firstFill = (rot: number) => {
    const f0 = (drawModel(new Cam(1, 0, 0, rot), mdl).below[0] as { fill: string }).fill;
    return parseInt(f0.slice(1, 3), 16) > parseInt(f0.slice(5, 7), 16) ? 'red' : 'blue';
  };
  ok(firstFill(0) === 'red' && firstFill(180) === 'blue', 'ressam sırası: güneydeki kutu güneyden bakınca sonra, kuzeyden bakınca önce çizilir');
  // Birleştirme: araya giren farklı renkli örtüşen şekil sırayı korur
  const sq = (x: number, fill: string) => ({ t: 'poly' as const, pts: `${x},0 ${x + 10},0 ${x + 10},10 ${x},10`, fill });
  const merged = mergePrims([sq(0, '#ff0000'), sq(5, '#0000ff'), sq(9, '#ff0000'), sq(100, '#ff0000')]);
  ok(merged.length === 3 && merged[0].t === 'poly' && (merged[2] as { d?: string }).d?.split('M').length === 3, `birleştirme sırayı korur (${merged.length} öğe)`);
}

// ── Ezan bildirimleri planı ──
{
  // Sahte vakitler: her gün 05:00, 06:20, 12:10, 15:30, 18:00, 19:30 (yerel)
  const fake = (d: Date): Record<PrayerKey, Date> => {
    const at = (h: number, m: number) => new Date(d.getFullYear(), d.getMonth(), d.getDate(), h, m);
    return { fajr: at(5, 0), sunrise: at(6, 20), dhuhr: at(12, 10), asr: at(15, 30), maghrib: at(18, 0), isha: at(19, 30) };
  };
  const now0 = new Date(2026, 10, 24, 12, 5); // 12:05 — öğleye 5 dk var
  const on = { ...DEFAULT_NOTIF, enabled: true };
  ok(planNotifications(fake, now0, DEFAULT_NOTIF).length === 0, 'bildirim kapalıyken plan boş');
  const p = planNotifications(fake, now0, on);
  ok(p.length === 60, `iOS sınırı: en çok 60 bildirim (${p.length})`);
  ok(p.every((x, i) => i === 0 || x.at >= p[i - 1].at), 'plan zamana göre sıralı');
  ok(p.every((x) => x.at.getTime() > now0.getTime()), 'geçmiş zamana bildirim kurulmaz');
  ok(p[0].prayer === 'dhuhr' && p[0].kind === 'at', `11:55'teki "10 dk önce" geçti; ilk bildirim öğle vakti (${p[0].prayer}/${p[0].kind})`);
  ok(new Set(p.map((x) => x.id)).size === p.length, 'kimlikler benzersiz');
  ok(!p.some((x) => x.prayer === 'sunrise'), 'güneş varsayılan kapalı');
  const sun = planNotifications(fake, now0, { ...on, prayers: { ...on.prayers, sunrise: true } });
  ok(sun.some((x) => x.prayer === 'sunrise' && x.kind === 'before') && !sun.some((x) => x.prayer === 'sunrise' && x.kind === 'at'), 'güneş için yalnız "önce" uyarısı');
  const b = p.find((x) => x.kind === 'before')!;
  ok(b.prayerAt.getTime() - b.at.getTime() === 10 * 60000, '"10 dk önce" doğru zamanda');
  const only = planNotifications(fake, now0, { ...on, before: 0, prayers: { fajr: true, sunrise: false, dhuhr: false, asr: false, maghrib: false, isha: false } }, { days: 3 });
  ok(only.length === 2 && only.every((x) => x.prayer === 'fajr' && x.kind === 'at'), `yalnız sabah, vaktinde: bugünkü geçti → 3 günde 2 bildirim (${only.length})`);
  const nan = planNotifications((d) => ({ ...fake(d), isha: new Date(NaN) }), now0, on, { days: 2 });
  ok(!nan.some((x) => x.prayer === 'isha'), 'hesaplanamayan vakit (kutup) atlanır');
  const tx = notifText(b, 'tr', '15:30', 10);
  ok(/10\sdk/.test(tx.title) && /15:30/.test(tx.body), `bildirim metni: "${tx.title}" / "${tx.body}"`);
  const fx = notifText({ ...p[0], prayer: 'fajr', kind: 'at' }, 'en', '05:00', 0);
  ok(/better than sleep/.test(fx.body), 'sabah ezanı metni');
}

// ── Ulaşım: yer arama, yürüme/araç, toplu taşıma ayrıştırma ──
{
  const ph = parsePhoton({ features: [
    { geometry: { coordinates: [39.8262, 21.4225] }, properties: { osm_type: 'W', osm_id: 1, name: 'المسجد الحرام', city: 'مكة', country: 'السعودية', osm_value: 'mosque' } },
    { geometry: { coordinates: [29.0, 41.0] }, properties: { osm_type: 'N', osm_id: 2, street: 'İstiklal Caddesi', housenumber: '12', city: 'İstanbul', country: 'Türkiye' } },
  ] });
  ok(ph.length === 2 && ph[0].lat === 21.4225 && ph[0].lng === 39.8262 && ph[0].sub === 'مكة, السعودية', 'Photon: ad, alt satır, koordinat sırası (lon,lat)');
  ok(ph[1].name === 'İstiklal Caddesi 12' && ph[1].sub === 'İstanbul, Türkiye', `Photon: adı olmayan adres sokak+numara (${ph[1].name})`);
  const os = parseOsrm({ routes: [{ distance: 1234, duration: 900, geometry: { coordinates: [[39.82, 21.42], [39.83, 21.43]] } }] });
  ok(!!os && os.meters === 1234 && os.coords[1].lat === 21.43, 'OSRM: mesafe/süre/geometri');
  ok(parseOsrm({ routes: [] }) === null, 'OSRM: rota yoksa null');
  const rr = roughRoute({ lat: 21.4225, lng: 39.8262 }, { lat: 21.4325, lng: 39.8262 }, 'foot');
  ok(rr.approximate && Math.abs(rr.meters - 1.3 * 1112) < 15, `yedek tahmin: kuş uçuşu×1.3 (${Math.round(rr.meters)} m)`);
  ok(Math.abs(meters({ lat: 41.0082, lng: 28.9784 }, { lat: 21.4225, lng: 39.8262 }) - distanceM({ lat: 41.0082, lng: 28.9784 }, { lat: 21.4225, lng: 39.8262 })) < 1, 'iki mesafe fonksiyonu aynı sonucu verir');
  // Google kodlama örneği (precision 5): "_p~iF~ps|U_ulLnnqC_mqNvxq`@" → (38.5,-120.2),(40.7,-120.95),(43.252,-126.453)
  const dp = decodePolyline('_p~iF~ps|U_ulLnnqC_mqNvxq`@', 5);
  ok(dp.length === 3 && Math.abs(dp[0].lat - 38.5) < 1e-9 && Math.abs(dp[2].lng + 126.453) < 1e-9, 'çoklu çizgi çözücü (Google örneği)');
  ok(legKind('SUBWAY') === 'metro' && legKind('BUS') === 'bus' && legKind('HIGHSPEED_RAIL') === 'train' && legKind('WALK') === 'walk' && legKind('FERRY') === 'ferry' && legKind('AIRPLANE') === 'other', 'ulaşım türü sınıflandırma');
  const motis = {
    itineraries: [{
      duration: 1980, startTime: '2026-11-24T10:00:00Z', endTime: '2026-11-24T10:33:00Z', transfers: 1,
      legs: [
        { mode: 'WALK', startTime: '2026-11-24T10:00:00Z', endTime: '2026-11-24T10:05:00Z', duration: 300, distance: 380, from: { name: 'START', lat: 41, lon: 29 }, to: { name: 'Taksim', lat: 41.01, lon: 29 } },
        { mode: 'SUBWAY', routeShortName: 'M2', headsign: 'Yenikapı', agencyName: 'Metro İstanbul', routeColor: '009845', routeTextColor: 'FFFFFF', startTime: '2026-11-24T10:05:00Z', endTime: '2026-11-24T10:20:00Z', duration: 900, intermediateStops: [{}, {}, {}], from: { name: 'Taksim', lat: 41.01, lon: 29 }, to: { name: 'Vezneciler', lat: 41.0, lon: 28.96 }, legGeometry: { points: '_p~iF~ps|U_ulLnnqC', precision: 5 } },
        { mode: 'BUS', displayName: '28', startTime: '2026-11-24T10:22:00Z', endTime: '2026-11-24T10:33:00Z', duration: 660, routeColor: 'nope', from: { name: 'Vezneciler', lat: 41.0, lon: 28.96 }, to: { name: 'END', lat: 41.02, lon: 28.94 } },
      ],
    }],
  };
  const it = parseMotis(motis);
  ok(it.length === 1 && it[0].minutes === 33 && it[0].transfers === 1, 'MOTIS: süre ve aktarma');
  const [w, m2, bus] = it[0].legs;
  ok(w.kind === 'walk' && w.minutes === 5 && w.meters === 380, 'MOTIS: yürüme bacağı');
  ok(m2.kind === 'metro' && m2.line === 'M2' && m2.color === '#009845' && m2.stops === 3 && m2.coords.length === 2, 'MOTIS: metro hattı, renk, durak, geometri');
  ok(bus.kind === 'bus' && bus.line === '28' && bus.color === undefined && bus.coords.length === 2, 'MOTIS: geçersiz renk yok sayılır, geometri yoksa iki uç');
  ok(parseMotis({}).length === 0, 'MOTIS: boş yanıt');
  ok(transitUserAgent('0.4.0', 'mail@example.org') === 'MATAF/0.4.0 (mail@example.org)', 'Transitous User-Agent biçimi');
  ok(mapLink({ lat: 21.4225, lng: 39.8262 }) === 'https://www.google.com/maps/search/?api=1&query=21.422500,39.826200', 'paylaşılan konum bağlantısı');
  ok(photonReverseUrl({ lat: 21.4, lng: 39.8 }, 'en').endsWith('&lang=en') && !photonReverseUrl({ lat: 21.4, lng: 39.8 }, 'ar').includes('lang='), 'adres: İngilizcede İngilizce ad, Türkçe ve Arapçada yerel ad (Photon bu dilleri bilmez)');
  ok(uberUrl({ lat: 21.4, lng: 39.8 }, 'Mescid-i Haram').includes('dropoff[nickname]=Mescid-i%20Haram'), 'Uber bağlantısı');
}

/** Adres araması: kullanıcı adı okuyabildiği yazıyla görür, yerel yazıdaki ad şoför kartına kalır */
async function addressChecks() {
  const f = (id: number, name: string, city: string, cc: string) => ({ geometry: { coordinates: [39.8, 21.4] as [number, number] }, properties: { osm_type: 'N', osm_id: id, name, city, countrycode: cc } });
  type Answers = Record<'local' | 'en', ReturnType<typeof f>[]>;
  const sa: Answers = { local: [f(1, 'فندق ساعة مكة', 'مكة', 'SA'), f(2, 'Hilton Suites', 'مكة', 'SA'), f(3, 'فندق النور', 'مكة', 'SA')], en: [f(2, 'Hilton Suites', 'Makkah', 'SA'), f(1, 'Makkah Clock Hotel', 'Makkah', 'SA'), f(3, 'فندق النور', 'Makkah', 'SA')] };
  const tr: Answers = { local: [f(4, 'Süleymaniye Camii', 'İstanbul', 'TR')], en: [f(4, 'Suleymaniye Mosque', 'Istanbul', 'TR')] };
  const ask = async (data: Answers, lang: string, failSecond = false) => {
    const calls: string[] = [];
    const list = await photonPlaces((l) => (l === 'en' ? 'en' : 'local'), lang, async (u) => {
      calls.push(u);
      if (failSecond && calls.length > 1) throw new Error('ağ yok');
      return { features: data[u as keyof Answers] };
    });
    return { list, calls: calls.join() };
  };
  const a = await ask(sa, 'tr');
  ok(a.calls === 'local,en' && a.list[0].name === 'Makkah Clock Hotel' && a.list[0].local === 'فندق ساعة مكة' && a.list[0].sub === 'Makkah', 'adres: Mekke’de Türkçe kullanıcı oteli Latin harfleriyle görür, Arapça adı şoför kartına kalır');
  ok(a.list[1].name === 'Hilton Suites' && !a.list[1].local && a.list[1].sub === 'Makkah' && a.list[2].name === 'فندق النور' && !a.list[2].local, 'adres: Latin ad yinelenmez; İngilizcesi olmayan ad yerel yazıyla kalır');
  const b = await ask(tr, 'tr');
  const c = await ask(tr, 'en');
  ok(b.calls === 'local' && b.list[0].name === 'Süleymaniye Camii' && c.calls === 'en' && c.list[0].name === 'Suleymaniye Mosque', 'adres: Türkiye’de tek istek, ad arayüzün dilinde');
  const d = await ask(sa, 'en');
  const e = await ask(sa, 'ar');
  ok(d.calls === 'en,local' && d.list[1].name === 'Makkah Clock Hotel' && d.list[1].local === 'فندق ساعة مكة' && e.calls === 'local' && e.list[0].name === 'فندق ساعة مكة' && !e.list[0].local, 'adres: İngilizcede de Arapça ad saklanır, Arapçada tek istek');
  const g = await ask(sa, 'tr', true);
  ok(g.list.length === 3 && g.list[0].name === 'فندق ساعة مكة' && !g.list[0].local, 'adres: ikinci istek gelmezse ilk sonuçlar yine görünür');
  ok(otherScript('مكة') && otherScript('Москва') && otherScript('Αθήνα') && !otherScript('Şanlıurfa · Ğ ñ ü ’ “”') && !otherScript('Al-‘Aziziyyah'), 'yazı: Arap, Kiril ve Yunan harfleri ayrılır; Türkçe ve noktalama Latin sayılır');
  // Kalıcı bildirimdeki vakit hücreleri
  const narrow = noticeCells(320, 1);
  ok(noticeCells(360, 1).cols === 6 && noticeCells(411, 1).cols === 6 && narrow.cols === 3 && narrow.cell * 3 <= 220 && noticeCells(411, 1.3).cols === 3, 'kalıcı bildirim: dar ekranda ve büyük yazıda vakitler iki satır');
  // Üst satır: sayaç hiçbir ekranda ve yazı boyunda kesilmez; yer olan telefonda yazı tam kalır
  const headOf = (names: string[], left: string, tomorrow: string) => (w: number, k = 1) => noticeHead({ names, left, tomorrow }, w, k);
  const trHead = headOf(['İmsak', 'Güneş', 'Öğle', 'İkindi', 'Akşam', 'Yatsı'], '{p} vaktine kalan', 'yarın');
  const enHead = headOf(['Fajr', 'Sunrise', 'Dhuhr', 'Asr', 'Maghrib', 'Isha'], 'Time until {p}', 'tomorrow');
  const arHead = headOf(['الفجر', 'الشروق', 'الظهر', 'العصر', 'المغرب', 'العشاء'], 'المتبقي على {p}', 'غدًا');
  const heads = [trHead, enHead, arHead];
  ok(heads.every((h) => h(411).head === 2 && h(411).size === 24 && h(384).headOpen === 2 && h(360).head >= 1), 'kalıcı bildirim: normal telefonda "… vaktine kalan" ve büyük sayaç');
  ok(heads.every((h) => h(320).head === 0 && h(320).size === 24 && h(320).headOpen >= 1), 'kalıcı bildirim: dar ekranda kapalıyken yalnız ad ve saat, sayaç tam');
  ok(heads.every((h) => [320, 360, 384, 411].every((w) => [1, 1.15, 1.3, 1.5].every((k) => {
    const x = h(w, k);
    const least = (side: number, size: number) => (side ? 96 : 42) * k + size * 4 * k + 8;
    return least(x.head, x.size) <= w - 138 && least(x.headOpen, x.sizeOpen) <= w - 101 && x.headOpen >= x.head;
  }))), 'kalıcı bildirim: büyük yazıda da ad, saat ve saatli sayaç yan yana sığar');
  ok(hijriText(new Date(2026, 11, 28), 'en').endsWith(' AH') && /\d{4}$/.test(hijriText(new Date(2026, 11, 28), 'en', false)) && /\d{4}$/.test(hijriText(new Date(2026, 11, 28), 'ar', false)), 'kutu: hicrî yılın eki yazılmaz, tarih "1448…" diye kesilmez');
  // Ekran okuyucu: web'de (iPhone) seçili, işaretli ve açık durumu aria-* ile gider
  const aria = (role: Parameters<typeof ariaState>[0], s: Parameters<typeof ariaState>[1]) => JSON.stringify(ariaState(role, s));
  ok(aria('button', { selected: true }) === '{"aria-pressed":true}' && aria('button', { expanded: false }) === '{"aria-expanded":false}' && aria('tab', { selected: false }) === '{"aria-selected":false}'
    && aria('radio', { selected: true }) === '{"aria-checked":true}' && aria('switch', { checked: false }) === '{"aria-checked":false}' && aria('checkbox', { checked: true, disabled: true }) === '{"aria-checked":true,"aria-disabled":true}'
    && aria(undefined, { selected: true }) === '{}', 'ekran okuyucu: web karşılığı role göre');
}

async function transitChecks() {
  let seen: { url: string; ua?: string } | null = null;
  const f = async (url: string, init?: { headers?: Record<string, string> }) => {
    seen = { url, ua: init?.headers?.['User-Agent'] };
    return { ok: true, status: 200, json: async () => ({ itineraries: [] }) };
  };
  const r1 = await planTransit({ lat: 41, lng: 29 }, { lat: 41.02, lng: 28.94 }, { lang: 'tr', contact: 'a@b.c', version: '0.4.0', fetcher: f, time: new Date('2026-11-24T10:00:00Z') });
  const s1 = seen as { url: string; ua?: string } | null;
  ok(r1.length === 0 && !!s1 && s1.url.includes('/api/v5/plan?fromPlace=41.000000,29.000000') && s1.url.includes('time=2026-11-24T10%3A00%3A00.000Z') && s1.ua === 'MATAF/0.4.0 (a@b.c)', 'Transitous isteği: uç nokta, zaman, User-Agent');
  let threw = false;
  try { await planTransit({ lat: 0, lng: 0 }, { lat: 1, lng: 1 }, { lang: 'en', contact: 'x', version: '1', fetcher: async () => ({ ok: false, status: 429, json: async () => ({}) }) }); } catch { threw = true; }
  ok(threw, 'Transitous hata kodu (429) yakalanır');
}

// ── Gökyüzü: güneş ve ayın yeri ──
{
  ok(moonPhaseName(0, 'tr') === 'Yeni ay' && moonPhaseName(0.5, 'tr') === 'Dolunay' && moonPhaseName(0.25, 'tr') === 'İlk dördün' && moonPhaseName(0.75, 'tr') === 'Son dördün', 'ay: dört ana evrenin adı');
  ok(moonPhaseName(0.1, 'tr') === 'Hilal (büyüyen)' && moonPhaseName(0.9, 'tr') === 'Hilal (küçülen)' && moonPhaseName(0.99, 'en') === 'New moon', 'ay: hilal büyüyen/küçülen, sona yakın yeni ay');
  ok(directionText(0, 'tr') === 'kuzeyde' && directionText(180, 'tr') === 'güneyde' && directionText(225, 'tr') === 'güneybatıda' && directionText(359, 'tr') === 'kuzeyde' && directionText(-90, 'tr') === 'batıda', 'yön: sekiz yön, 360 ve eksi açı');
  ok(altitudeText(43.4, 'tr') === 'ufkun 43° üstünde' && altitudeText(-12.6, 'tr') === 'ufkun 13° altında', 'yükseklik yazısı');
  ok(moonLitPath(0, 0, 10, 0.005, true) === '', 'ay: yeni ayda aydınlık kısım çizilmez');
  ok(moonLitPath(0, 0, 10, 0.25, true).includes('A 10 10 0 0 1') && moonLitPath(0, 0, 10, 0.25, true).includes('A 5 10 0 0 0'), 'ay: büyüyen hilal sağda, uçbirleşim çizgisi sağa yakın');
  ok(moonLitPath(0, 0, 10, 0.75, true).includes('A 5 10 0 0 1'), 'ay: büyüyen şişkin ay, uçbirleşim sola taşar');
  ok(moonLitPath(0, 0, 10, 0.25, false).includes('A 10 10 0 0 0') && moonLitPath(0, 0, 10, 0.25, false).includes('A 5 10 0 0 1'), 'ay: küçülen hilal solda');
  ok(skyPhase(20) === 'day' && skyPhase(-3) === 'twilight' && skyPhase(-20) === 'night', 'gökyüzü rengi: gündüz/alacakaranlık/gece');
  // Mekke, 26 Kasım 2026 öğle: güneşin en yüksek açısı ≈ 90 − 21,42 − 21,1 ≈ 47,5°
  const MK = { lat: 21.4225, lng: 39.8262 };
  const noon = skyDay(new Date('2026-11-26T09:00:00Z'), MK.lat, MK.lng, 'UmmAlQura');
  ok(Math.abs(noon.sunMax - 47.5) < 1.2, `güneş: Mekke'de kasım sonu öğle yüksekliği (${noon.sunMax.toFixed(1)}°)`);
  ok(noon.sun.length === 145 && noon.end - noon.start === 24 * 3600e3, 'gökyüzü penceresi 24 saat, 10 dakikada bir örnek');
  // Sıradaki vakit pencerede her zaman var (Mekke ve İstanbul, günün her iki saatinde)
  let allIn = true;
  for (const P of [MK, { lat: 41.0369, lng: 28.985 }]) {
    for (let h = 0; h < 24; h += 2) {
      const now = new Date(Date.UTC(2026, 10, 26, h, 7));
      const d = skyDay(now, P.lat, P.lng, 'Turkey');
      const nx = nextPrayer(P.lat, P.lng, 'Turkey', now);
      const sorted = d.marks.every((m, i) => i === 0 || d.marks[i - 1].at.getTime() <= m.at.getTime());
      if (!sorted || !d.marks.some((m) => m.key === nx.key && Math.abs(m.at.getTime() - nx.at.getTime()) < 60e3) || now.getTime() < d.start || now.getTime() > d.end) allIn = false;
    }
  }
  ok(allIn, 'gökyüzü: şu an ve sıradaki vakit her saatte pencerenin içinde, işaretler sıralı');
  // Yatsıdan sonra ekranda yarının vakitleri: vurgulanan imsak geri sayımın saatiyle aynı
  {
    const before = new Date('2026-11-26T12:00:00Z');
    const after = new Date('2026-11-26T16:30:00Z');
    const a = shownDay(MK.lat, MK.lng, 'UmmAlQura', before);
    const b = shownDay(MK.lat, MK.lng, 'UmmAlQura', after);
    const nb = nextPrayer(MK.lat, MK.lng, 'UmmAlQura', after);
    ok(!a.tomorrow && a.t.isha > before, 'vakit kartı: yatsıdan önce bugünün vakitleri');
    ok(b.tomorrow && nb.key === 'fajr' && b.t.fajr.getTime() === nb.at.getTime(), 'vakit kartı: yatsıdan sonra yarının vakitleri, imsak geri sayımla aynı');
  }
  // 24 Kasım 2026 dolunay, 9 Aralık 2026 yeni ay
  ok(skyNow(new Date('2026-11-24T15:00:00Z'), MK.lat, MK.lng).moon.fraction > 0.98, 'ay: 24 Kasım 2026 dolunay');
  ok(skyNow(new Date('2026-12-09T03:00:00Z'), MK.lat, MK.lng).moon.fraction < 0.03, 'ay: 9 Aralık 2026 yeni ay');
}

// ── Güncelleme uyarısı: sürüm karşılaştırma ──
ok(newer('0.10.0', '0.9.0') && !newer('0.9.0', '0.9.0') && !newer('0.9.1', '0.10.0') && newer('1.0', '0.99.9'), 'güncelleme: sürüm karşılaştırma (0.10 > 0.9)');

// ── Yerlerim ──
ok(guessKind('Çadırım') === 'tent' && guessKind('Mina çadırı 34/B') === 'tent' && guessKind('Buluşma noktası') === 'meet' && guessKind('Kafile otobüsü') === 'car' && guessKind('Otopark') === 'car' && guessKind('Zemzem musluğu') === 'pin', 'yerlerim: türü addan tahmin (çadır, buluşma, araç, diğer)');

// ── Haremeyn treni ──
{
  const st = (id: string) => HHR_STATIONS.find((x) => x.id === id)!;
  const dMk = meters(st('makkah'), { lat: 21.4225, lng: 39.8262 });
  const dMd = meters(st('madinah'), { lat: 24.4672, lng: 39.6111 });
  ok(HHR_STATIONS.length === 5 && dMk > 3000 && dMk < 5500 && dMd > 7000 && dMd < 11000, `tren: istasyonlar yerinde (Mekke–Harem ${Math.round(dMk)} m, Medine–Mescid ${Math.round(dMd)} m)`);
  ok(HHR_STATIONS.every((x, i) => i === 0 || x.lat >= HHR_STATIONS[i - 1].lat - 0.01), 'tren: istasyonlar hat sırasında (güneyden kuzeye)');
}

// ── Teşrik tekbiri, mübarek gün ve hac hatırlatmaları ──
{
  const MK = { lat: 21.4225, lng: 39.8262 };
  let n = 0;
  for (let d = 14; d <= 20; d++) {
    const t = prayerTimes(MK.lat, MK.lng, 'UmmAlQura', new Date(2027, 4, d, 12));
    for (const k of ['fajr', 'dhuhr', 'asr', 'maghrib', 'isha'] as const) if (isTesrik(k, t[k])) n++;
    if (isTesrik('sunrise', t.sunrise)) n += 100;
  }
  ok(n === 23, `teşrik tekbiri: Arefe sabahından bayramın 4. günü ikindisine 23 vakit (${n})`);
  const t15 = prayerTimes(MK.lat, MK.lng, 'UmmAlQura', new Date(2027, 4, 15, 12));
  const t19 = prayerTimes(MK.lat, MK.lng, 'UmmAlQura', new Date(2027, 4, 19, 12));
  ok(isTesrik('fajr', t15.fajr) && isTesrik('asr', t19.asr) && !isTesrik('maghrib', t19.maghrib), 'teşrik: ilk vakit Arefe sabahı, son vakit 13 Zilhicce ikindi');

  const tf = (day: Date) => prayerTimes(41.0369, 28.985, 'Turkey', day);
  const at = (lat: number, lng: number, day: Date) => prayerTimes(lat, lng, 'UmmAlQura', day);
  const ex = planExtras({ now: new Date(2026, 11, 8, 9), days: 7, lang: 'tr', special: true, hajj: false, timesFor: tf, timesAt: at });
  const titles = ex.map((x) => x.title);
  ok(titles.includes('Yarın Üç Ayların Başlangıcı') && titles.includes('Bu gece Regaib Kandili'), `mübarek gün: üç aylar ve Regaib hatırlatması (${titles.join(' | ')})`);
  const reg = ex.find((x) => x.title === 'Bu gece Regaib Kandili');
  ok(!!reg && reg.at.getDate() === 10 && reg.at.getMonth() === 11, 'Regaib: 10 Aralık 2026 perşembe akşamı (Diyanet ile aynı)');
  const nx = nextSpecial(new Date(2027, 0, 1, 9));
  ok(!!nx && nx.s.name.tr === 'Mîrac Kandili' && nx.date.getDate() === 4 && nx.date.getMonth() === 0, 'Miraç Kandili: 4 Ocak 2027 pazartesi akşamı (Diyanet ile aynı; 27 Recep’in gecesi)');
  const hx = planExtras({ now: new Date(2027, 4, 13, 9), days: 7, lang: 'tr', special: false, hajj: true, timesFor: tf, timesAt: at });
  const ids = hx.map((x) => x.id.split('-').slice(0, 2).join('-'));
  ok(['hac-8', 'hac-9a', 'hac-9b', 'hac-10', 'hac-11', 'hac-12', 'hac-12b', 'hac-13'].every((k) => ids.includes(k)) && hx.length === 8, `hac hatırlatmaları: 8 an (${ids.join(',')})`);
  const arafat = hx.find((x) => x.id.startsWith('hac-9a'))!;
  const ar = at(21.3549, 39.9841, new Date(2027, 4, 15, 12));
  ok(arafat.at.getTime() === ar.dhuhr.getTime(), 'hac: Arafat vakfesi bildirimi Arafat’ta öğle vaktinde');
  ok(planExtras({ now: new Date(2027, 4, 13, 9), days: 7, lang: 'tr', special: false, hajj: false, timesFor: tf, timesAt: at }).length === 0, 'hatırlatmalar kapalıyken bildirim yok');
  const fx = planExtras({ now: new Date(2026, 10, 26, 9), days: 7, lang: 'tr', special: false, hajj: false, friday: true, timesFor: tf, timesAt: at });
  const cuma = fx.filter((x) => x.id.startsWith('cuma-'));
  ok(cuma.length === 1 && cuma[0].at.getDay() === 5 && cuma[0].at > tf(cuma[0].at).sunrise && cuma[0].url === '/kuran/18', `cuma hatırlatması: haftada bir, cuma sabahı, Kehf açılır (${cuma.map((x) => x.at.toString().slice(0, 21)).join()})`);
  const qx = planExtras({ now: new Date(2026, 10, 26, 9), days: 7, lang: 'tr', special: false, hajj: false, quran: true, timesFor: tf, timesAt: at });
  ok(qx.length >= 7 && qx.every((x) => x.id.startsWith('hatim-') && x.url === '/hatim' && x.at > tf(x.at).isha), `hatim hatırlatması: her gün yatsıdan sonra (${qx.length})`);
}

// ── Resimli gökyüzü sahnesi ──
{
  const hex = /^#[0-9a-f]{6}$/i;
  const keys = ['skyTop', 'skyMid', 'skyLow', 'glow', 'sun', 'far', 'far2', 'wall', 'shade', 'ground', 'cloud', 'cloudShade'] as const;
  let badHex = 0, badText = 0, jump = 0, prev: ReturnType<typeof scenePalette> | null = null;
  const ch = (a: string, b: string) => Math.max(...[1, 3, 5].map((i) => Math.abs(parseInt(a.slice(i, i + 2), 16) - parseInt(b.slice(i, i + 2), 16))));
  for (const morning of [true, false]) {
    prev = null;
    for (let alt = -40; alt <= 90; alt += 0.5) {
      const p = scenePalette(alt, morning);
      if (keys.some((k) => !hex.test(p[k]))) badHex++;
      if (contrast(p.text, textZone(p)) < 3) badText++;
      if (prev && keys.some((k) => ch(p[k], prev![k]) > 14)) jump++;
      prev = p;
    }
  }
  ok(!badHex, `sahne: her yükseklikte geçerli renkler (${badHex} hata)`);
  ok(!badText, `sahne: üstteki çiplerin yazısı gökyüzü üstünde okunur, kontrast ≥ 3 (${badText} hata)`);
  ok(!jump, `sahne: renkler yarım derecede sıçramıyor, akıcı geçiş (${jump} sıçrama)`);
  const n = scenePalette(-30, true), d = scenePalette(40, false);
  ok(n.stars === 1 && n.lights === 1 && d.stars === 0 && d.lights === 0, 'sahne: gece yıldızlar ve ışıklar yanar, gündüz söner');
  const e = bodyPos(0, 90), w = bodyPos(0, 270), s = bodyPos(45, 180), z = bodyPos(90, 30);
  ok(e.x < 0.1 && w.x > 0.9 && Math.abs(s.x - 0.5) < 1e-9 && Math.abs(z.x - 0.5) < 1e-6 && Math.abs(z.h - 1) < 1e-9 && Math.abs(e.h) < 1e-9, 'sahne: doğu solda, batı sağda, güney ortada, tepe noktası en üstte');
  ok(horizonGlow(0) > 0.95 && horizonGlow(30) < 0.01 && horizonGlow(-25) < 0.01, 'sahne: ufuk kızıllığı yalnız güneş ufka yakınken');
  ok(sceneKind(21.4225, 39.8262) === 'makkah' && sceneKind(21.39, 39.86) === 'makkah' && sceneKind(21.54, 39.17) === 'mosque' && sceneKind(24.4672, 39.6111) === 'madinah' && sceneKind(41.0369, 28.985) === 'mosque', 'sahne: Mekke, Medine ve başka yer ayrımı');
}

// ── İstanbul raylı sistem tarifi (çevrimdışı) ve gündelik dille adımlar ──
{
  const data = istanbulRail as unknown as RailData;
  const refs = data.l.map((l) => l.r);
  ok(['M1A', 'M1B', 'M2', 'M4', 'M5', 'M11', 'T1', 'B1'].every((r) => refs.includes(r)), `raylı ağ: ana hatlar var (${refs.join(' ')})`);
  const net = railNetwork(data);
  const r1 = planRail(net, { lat: 41.0045, lng: 28.952 }, { lat: 41.0397, lng: 28.8567 }, new Date(2026, 10, 27, 9));
  const best = r1.itineraries[0];
  const ride = best?.legs.filter((g) => g.kind !== 'walk') ?? [];
  ok(!!best && ride.length === 1 && ride[0].line === 'M1B' && ride[0].headsign === 'Kirazlı' && ride[0].to.name === 'Bağcılar Meydan', `tarif: Yenikapı → Bağcılar Meydan = M1B (Kirazlı yönü), ${best?.minutes} dk`);
  ok(!!best && best.minutes > 20 && best.minutes < 60 && best.approx === true, 'tarif: süre makul ve "yaklaşık" işaretli');
  const r2 = planRail(net, { lat: 41.0369, lng: 28.985 }, { lat: 40.991, lng: 29.026 });
  const lines2 = r2.itineraries[0]?.legs.filter((g) => g.kind !== 'walk').map((g) => g.line) ?? [];
  const byRail = r2.itineraries.some((x) => x.legs.some((g) => ['B1', 'M4', 'M5'].includes(g.line)));
  ok(lines2.length > 0 && byRail, `tarif: Taksim → Kadıköy kıta geçişi; raylı yol da listede (${lines2.join(' → ')})`);
  // Vapurlar: iskeleden iskeleye, yol denizden (çizilmiş yol), durak adı iskele diye
  const EMI = { lat: 41.0176, lng: 28.9735 }, KAD = { lat: 40.9915, lng: 29.0235 };
  const v = planRail(net, EMI, KAD).itineraries.find((x) => x.legs.some((g) => g.kind === 'ferry'));
  const vg = v?.legs.find((g) => g.kind === 'ferry');
  ok(!!v && !!vg && v.transfers === 0 && vg.from.name === 'Eminönü' && boardText(vg, 'tr').head === 'Kadıköy vapuruna binin' && boardText(vg, 'tr').dir === '' && boardText(vg, 'en').head === 'Take the Kadıköy ferry' && alightText(vg, 'tr') === 'Kadıköy iskelesinde inin',
    `vapur: Eminönü → Kadıköy doğrudan, ≈${v?.minutes} dk (${v?.legs.map((g) => g.line || g.kind).join(' → ')})`);
  const sail = (g?: { coords: { lat: number; lng: number }[] }) => (g?.coords ?? []).reduce((m, p, i, all) => (i ? m + distanceM(all[i - 1], p) : 0), 0);
  const back = planRail(net, KAD, EMI).itineraries.flatMap((x) => x.legs).find((g) => g.kind === 'ferry');
  ok(sail(vg) > 5800 && Math.abs(sail(vg) - sail(back)) < 1 && back?.line === 'Eminönü', `vapur: yol Sarayburnu'nun çevresinden (${Math.round(sail(vg))} m), dönüşte aynı yol ters`);
  const b3 = planRail(net, { lat: 41.0425, lng: 29.0075 }, { lat: 41.0268, lng: 29.0155 }).itineraries[0];
  ok(b3?.legs.some((g) => g.kind === 'ferry' && g.from.name === 'Beşiktaş' && g.to.name === 'Üsküdar') === true && b3.minutes < 30, `vapur: Beşiktaş → Üsküdar motoru (≈${b3?.minutes} dk)`);
  const EU = [[41.0176, 28.9735], [41.0425, 29.0075], [41.0473, 29.0257], [41.0763, 29.0445], [41.0881, 29.0569], [41.1133, 29.0612], [41.1217, 29.0712], [41.1663, 29.0576], [41.1816, 29.0752], [40.9733, 28.8784], [41.0036, 28.9824]];
  const AS = [[41.0281, 29.0156], [41.037, 29.0296], [41.045, 29.0446], [41.051, 29.0514], [41.0746, 29.0581], [41.0832, 29.0666], [41.1003, 29.0652], [41.1074, 29.0805], [41.1343, 29.0902], [41.1734, 29.0879], [40.9925, 29.0222], [40.9518, 29.0929], [40.8761, 29.1278]];
  ok(EU.every(([lat, lng]) => shore({ lat, lng }) === 'europe') && AS.every(([lat, lng]) => shore({ lat, lng }) === 'asia') && shore({ lat: 21.4225, lng: 39.8262 }) === '', 'tarif: iskeleler doğru yakada (Avrupa 11, Anadolu 13)');
  const over = (x: { legs: { kind: string; coords: { lat: number; lng: number }[] }[] }) => x.legs.some((g) => g.kind === 'walk' && shore(g.coords[0]) !== shore(g.coords[g.coords.length - 1]));
  const spots = [...EU, ...AS].map(([lat, lng]) => ({ lat, lng }));
  const plans = spots.flatMap((a) => spots.map((b) => planRail(net, a, b)));
  ok(plans.some((r) => r.itineraries.length) && !plans.some((r) => r.itineraries.some(over)) && planRail(net, spots[3], spots[15]).walkOnly === Infinity, 'tarif: yürüme bacağı Boğaz’ı geçmez, Bebek → Kandilli için "yürüyün" denmez');
  const dry = planRail(net, { lat: 41.0345, lng: 28.9925 }, KAD).itineraries;
  ok(dry.some(sails) && !dry.every(sails), `vapur: yanında vapursuz yol da var (Kabataş → Kadıköy: ${dry.map((x) => x.legs.filter((g) => g.kind !== 'walk').map((g) => g.line).join('+') + ' ' + x.minutes).join(', ')} dk)`);
  const ferries = data.l.filter((l) => l.m === 'ferry');
  ok(ferries.length === 7 && ferries.every((l) => l.w?.length === l.p[0].length - 1 && l.w.every((w, i) => {
    const [a, b] = [data.s[l.p[0][i]], data.s[l.p[0][i + 1]]];
    return a[1] === w[0][0] && a[2] === w[0][1] && b[1] === w[w.length - 1][0] && b[2] === w[w.length - 1][1];
  })), `vapur: ${ferries.length} hattın yolu iskelelerinde başlar ve biter`);
  const r3 = planRail(net, { lat: 41.0054, lng: 28.9768 }, { lat: 41.0078, lng: 28.9800 });
  ok(r3.itineraries.length === 0 && r3.walkOnly < 10, 'tarif: kısa mesafede yürümek önerilir (toplu taşıma yok)');
  ok(!inIstanbul({ lat: 21.4225, lng: 39.8262 }) && inIstanbul({ lat: 41.0369, lng: 28.985 }), 'tarif: İstanbul sınırı (Mekke dışarıda)');
  ok(textOn('#f0e514') === '#1D1D1F' && textOn('#004f7d') === '#FFFFFF', 'hat rozeti: açık renkte koyu, koyu renkte beyaz yazı');
  const m1b = ride[0];
  if (m1b) {
    const b = boardText(m1b, 'tr');
    ok(b.head === 'M1B metrosuna binin' && b.dir === 'Kirazlı yönü' && alightText(m1b, 'tr') === 'Bağcılar Meydan istasyonunda inin', `dil: "${b.head} (${b.dir}) · ${alightText(m1b, 'tr')}"`);
    ok(boardText(m1b, 'en').head === 'Take metro M1B' && alightText(m1b, 'en') === 'Get off at Bağcılar Meydan', 'dil: İngilizce adımlar');
    ok(walkText(m1b, 'Yenikapı', 'tr') === 'Yenikapı istasyonuna yürüyün' && walkText(undefined, '', 'tr') === 'Varış noktasına yürüyün', 'dil: yürüme adımları');
  }
  const bus = { ...m1b!, kind: 'bus' as const, line: '129T', headsign: 'BOSTANCI PERONLAR', to: { name: 'KISIKLI', time: '' } };
  ok(boardText(bus, 'tr').head === '129T otobüsüne binin' && boardText(bus, 'tr').dir === 'Bostancı Peronlar yönü' && alightText(bus, 'tr') === 'Kısıklı durağında inin', 'dil: otobüs (büyük harfli İETT adları düzeltilir)');
  ok(count(1, 'stop', 'en') === '1 stop' && count(4, 'stop', 'en') === '4 stops' && count(1, 'stop', 'tr') === '1 durak' && count(2, 'stop', 'ar') === 'محطتان' && count(5, 'stop', 'ar') === '5 محطات' && count(12, 'stop', 'ar') === '12 محطة', 'dil: durak sayısı (İngilizce tekil, Arapça sayı kuralı)');
  ok(tidyName('GÜMÜŞSUYU PERON', 'tr') === 'Gümüşsuyu Peron' && tidyName('Bağcılar Meydan', 'tr') === 'Bağcılar Meydan', 'dil: büyük harfli durak adı');
  const marm = { ...m1b!, kind: 'train' as const, line: 'B1' };
  ok(boardText(marm, 'tr').head === 'Marmaray trenine binin', 'dil: Marmaray');
}

// ── Mekke otobüsleri (Makkah Bus, çevrimdışı) ──
{
  const data = makkahBus as unknown as RailData;
  const refs = data.l.map((l) => l.r);
  const withEn = data.s.filter((x) => !!x[3]).length;
  ok(refs.length >= 12 && ['1', '2', '4', '5', '6', '7A', '10', '12'].every((r) => refs.includes(r)) && data.s.length > 300 && withEn / data.s.length > 0.97 && data.l.every((l) => l.m === 'bus'),
    `otobüs ağı: ${refs.length} hat, ${data.s.length} durak, %${Math.round((withEn / data.s.length) * 100)} İngilizce adlı`);
  const KAABA = { lat: 21.4225, lng: 39.8262 };
  const TRAIN = { lat: 21.4164, lng: 39.7896 }; // Haremeyn treni Mekke istasyonu
  const AISHA = { lat: 21.4676, lng: 39.8007 }; // Ten'im, Ayşe Camii (umre mîkatı)
  ok(covers(data, KAABA) && covers(data, TRAIN) && !covers(data, { lat: 41.0369, lng: 28.985 }) && !covers(data, { lat: 21.5433, lng: 39.1728 }) && covers(istanbulRail as unknown as RailData, { lat: 41.0369, lng: 28.985 }),
    'otobüs ağı: kapsama (Mekke içi evet; İstanbul ve Cidde hayır)');
  const net = railNetwork(data);
  const now = new Date('2026-11-26T10:00:00Z');
  const t1 = planRail(net, TRAIN, KAABA, now, 'tr').itineraries[0];
  const b1 = t1?.legs.filter((g) => g.kind !== 'walk') ?? [];
  ok(!!t1 && b1.length === 1 && b1[0].line === '7A' && b1[0].kind === 'bus' && t1.minutes < 45 && boardText(b1[0], 'tr').head === '7A otobüsüne binin' && boardText(b1[0], 'tr').dir === 'Al-Shabeka 439 yönü',
    `otobüs: tren istasyonu → Harem = 7A (${b1[0] ? boardText(b1[0], 'tr').dir : '-'}), ≈${t1?.minutes} dk`);
  const a1 = planRail(net, TRAIN, KAABA, now, 'ar').itineraries[0]?.legs.find((g) => g.kind === 'bus');
  ok(!!a1 && a1.headsign === 'الشبيكة 439' && alightText(a1, 'ar') === 'انزل في موقف الشبيكة 439', 'otobüs: Arapça arayüzde durak adları Arapça');
  const t2 = planRail(net, KAABA, AISHA, now, 'en').itineraries[0];
  const b2 = t2?.legs.filter((g) => g.kind !== 'walk') ?? [];
  ok(!!t2 && b2.length === 1 && /Ayesha Mosque/.test(b2[0].to.name) && t2.minutes < 60 && planRail(net, KAABA, AISHA, now).walkOnly > t2.minutes,
    `otobüs: Harem → Ten'im (Ayşe Camii) tek otobüs (${b2.map((g) => g.line).join(' → ')}, ${b2[0]?.to.name}), ≈${t2?.minutes} dk`);
}

// ── Küçük uygulama yenileme anları ──
{
  const props = buildWidgetProps({
    start: new Date(2026, 10, 26), timesFor: (d) => prayerTimes(41.0369, 28.985, 'Turkey', d), fmt: (d) => `${d.getHours()}:${d.getMinutes()}`,
    dayLabel: (d) => String(d.getDate()), place: 'İstanbul', names: ['İmsak', 'Güneş', 'Öğle', 'İkindi', 'Akşam', 'Yatsı'], lang: 'tr', palette: 'kabe', mode: 'system', days: 5,
  });
  const now = new Date(2026, 10, 26, 13, 0).getTime();
  const ticks = widgetTicks(props, now);
  const lastIsha = Number(props.days!.at(-1)!.a[5]);
  ok(ticks.length >= 30 && ticks.at(-1) === lastIsha && ticks.every((t, i) => t > now && (i === 0 || t > ticks[i - 1])), `küçük uygulama: verinin sonuna kadar ${ticks.length} yenileme anı, ileri ve sıralı (ilki ${new Date(ticks[0]).toTimeString().slice(0, 5)})`);
  ok(props.after === 'Sonra', 'küçük uygulama: "Sonra" etiketi');
}

// ── Namaz takibi ──
{
  const today = new Date(2026, 10, 27, 15, 0);
  const d0 = dayKey(today);
  ok(d0 === '2026-11-27' && dayKey(new Date(2026, 0, 5, 23, 59)) === '2026-01-05', 'namaz takibi: gün anahtarı yerel tarih, sıfır dolgulu');
  let log = toggle({}, d0, 'fajr');
  log = toggle(log, d0, 'asr');
  ok(isDone(log, d0, 'fajr') && isDone(log, d0, 'asr') && !isDone(log, d0, 'dhuhr') && countDay(log, d0) === 2, 'namaz takibi: işaretle, say (2 vakit)');
  log = toggle(toggle(log, d0, 'fajr'), d0, 'asr');
  ok(!(d0 in log), 'namaz takibi: iki işaret de kalkınca gün kayıttan silinir');
  const days = logDays(today, 7);
  ok(days.length === 7 && days[6] === d0 && days[0] === '2026-11-21', 'namaz takibi: son 7 gün eskiden yeniye, bugün sonda');
  const full: Record<string, number> = {};
  for (const k of logDays(today, 4).slice(0, 3)) full[k] = FULL_DAY; // 3 tam gün (dün dahil), bugün eksik
  ok(streak(full, today) === 3, `namaz takibi: bugün bitmeden seri bozulmaz (3 = ${streak(full, today)})`);
  ok(streak({ ...full, [d0]: FULL_DAY }, today) === 4, 'namaz takibi: bugün de tamamsa seri 4');
  ok(streak({ ...full, [days[5]]: 15 }, today) === 0, 'namaz takibi: dün eksikse seri sıfır (dün 4 vakit)');
  ok(countDays({ ...full, [d0]: 3 }, days) === 17, 'namaz takibi: son 7 günde 3×5 + 2 = 17 vakit');
  const old = { '2025-01-01': 31, [d0]: 1 };
  ok(Object.keys(prune(old, today)).join() === d0, 'namaz takibi: 400 günden eski kayıt atılır');
  const clean = sanitize({ [d0]: 5, 'x': 3, '2026-11-26': 99, '2026-11-25': 1.5, '2026-11-24': 0, '2026-11-23': '7' });
  ok(Object.keys(clean).join() === d0 && clean[d0] === 5 && Object.keys(sanitize(null)).length === 0, 'namaz takibi: bozuk kayıt temizlenir');
}

// ── Günün duası ──
{
  const a = new Date(2026, 10, 27, 0, 5);
  const b = new Date(2026, 10, 27, 23, 55);
  const c = new Date(2026, 10, 28, 0, 5);
  ok(dayNumber(a) === dayNumber(b) && dayNumber(c) === dayNumber(a) + 1, 'günün duası: gün numarası saatten bağımsız, ertesi gün +1');
  const n = allTextDuas().filter((x) => x.d.ar.length <= 200).length;
  const i = dailyIndex(a, n);
  ok(n >= 30 && i >= 0 && i < n && dailyIndex(b, n) === i && dailyIndex(c, n) === (i + 1) % n && dailyIndex(a, 0) === -1,
    `günün duası: ${n} kısa dua; aynı gün aynı, ertesi gün sıradaki`);
  ok(allTextDuas().every((x) => !!x.d.ref), 'günün duası: her duanın kaynağı yazılı');
  const H = DAILY_HADITHS;
  // Yalnız harekeli Arapça ve noktalama: kopyada yön işareti, Latin harf ya da tırnak kalmasın
  const arabicOnly = (s: string) => /^[\u0621-\u064a\u064b-\u0652\u0670 ،؟:.«»]+$/.test(s) && /[\u064b-\u0652]/.test(s);
  ok(H.length === 40 && new Set(H.map((h) => h.ref)).size === 40 && H.every((h) => arabicOnly(h.ar) && h.ar.length <= 240 && h.tr.length > 10 && h.en.length > 10 && /^(Buhârî|Müslim), \d+$/.test(h.ref) && !/[âîûşığ]/.test(refText(h.ref, 'en') + refText(h.ref, 'ar'))),
    'günün hadisi: kırk hadis, hepsi harekeli, anlamlı ve kaynaklı');
  ok(dailyHadith(a) === dailyHadith(b) && dailyHadith(c) === H[(dailyIndex(a, 40) + 1) % 40], 'günün hadisi: gece yarısı değişir, sırayla gelir');
}

// ── Hatim planı ──
{
  ok(JUZ_STARTS.length === 30 && JUZ_STARTS.every(([a, b], i) => i === 0 || readFromMark(a, b) > readFromMark(...JUZ_STARTS[i - 1])), 'hatim: 30 cüz başı, sıralı');
  ok(juzPos(0) === 0 && juzPos(readFromMark(2, 142)) === 1 && juzPos(readFromMark(78, 1)) === 29 && juzPos(TOTAL_AYAH) === 30, 'hatim: cüz konumu (Bakara 142 = 1, Nebe 1 = 29, son = 30)');
  ok(fromGlobal(1).join() === '1,1' && fromGlobal(8).join() === '2,1' && fromGlobal(TOTAL_AYAH).join() === '114,6' && fromGlobal(readFromMark(18, 45) + 1).join() === '18,45', 'hatim: Mushaf sırası → sûre ve âyet');
  const plan = { start: '2026-11-27', days: 30, from: 0 };
  const d0 = new Date(2026, 10, 27, 20);
  const t0 = hatimToday(plan, 0, d0);
  ok(t0.day === 1 && t0.left === readFromMark(2, 142) && Math.abs(t0.juzLeft - 1) < 0.01 && t0.pagesLeft === 21 && t0.pageFrom === 1 && t0.pageTo === 21 && t0.from.join() === '1,1' && t0.to.join() === '2,141', `hatim: 30 günlük planda ilk gün ≈ 1 cüz (${t0.juzLeft.toFixed(2)} cüz, ${t0.pagesLeft} sayfa)`);
  ok([0, 1, 7.5, 15, 29.25].every((j) => Math.abs(juzPos(readAtJuz(j)) - j) < 0.02), 'hatim: cüz konumu ↔ âyet sayısı karşılıklı');
  ok(targetRead(plan, new Date(2026, 11, 26, 12)) === TOTAL_AYAH && targetRead(plan, new Date(2027, 0, 30)) === TOTAL_AYAH, 'hatim: son gün ve sonrasında hedef Mushaf sonu');
  const done = hatimToday(plan, t0.target + 10, d0);
  ok(done.left === 0 && !done.finished && hatimToday(plan, TOTAL_AYAH, d0).finished, 'hatim: bugünkü bölüm bitince kalan 0; son âyette hatim tamam');
  ok(hatimToday(plan, 100, new Date(2027, 0, 10)).overdue && !hatimToday(plan, 100, d0).overdue, 'hatim: süre dolunca "süre doldu"');
  const late = hatimToday({ start: '2026-11-27', days: 60, from: readFromMark(18, 45) }, readFromMark(18, 45), d0);
  ok(late.from.join() === '18,45' && late.left > 0, 'hatim: kaldığı yerden başlayan plan ayraçtan başlar');
  ok(cleanPlan({ start: '2026-11-27', days: 30, from: 0 }) !== null && cleanPlan({ start: 'x', days: 30, from: 0 }) === null && cleanPlan({ start: '2026-11-27', days: 0, from: 0 }) === null && cleanPlan(null) === null, 'hatim: bozuk plan kaydı yok sayılır');
}

// ── Zikir, hazırlık listesi, Arapça ifadeler ──
{
  const now = new Date(2026, 10, 27, 15);
  const items = [{ at: new Date(2026, 10, 27, 8).getTime(), name: 'a', count: 33 }, { at: new Date(2026, 10, 26, 22).getTime(), name: 'b', count: 99 }];
  ok(zikirToday(items, { counts: { a: 10, b: 0 } }, now) === 43, 'zikir: bugünkü toplam = bugün kaydedilen + sayaçta bekleyen (33 + 10)');
  {
    const eve = new Date(2026, 10, 26, 21).getTime();
    const nm = (id: string) => id;
    const st = { counts: { a: 40, tesbihat: 20 }, at: eve };
    ok(zikirToday(items, st, now) === 33, 'zikir: dünden sayaçta kalan bugünün toplamına girmez');
    const s = settleZikir(st, now, nm, 'tesbihat')!;
    ok(s.items.length === 2 && s.items.every((i) => i.at === eve) && s.items[0].count === 40 && s.state.counts.a === 40 && s.state.counts.tesbihat === 0, 'zikir: gün değişince dünkü sayı dünün tarihiyle deftere geçer, sayaç sürer, yarım tesbihat sıfırlanır');
    ok(settleZikir(s.state, now, nm, 'tesbihat') === null, 'zikir: deftere geçen sayı ikinci kez yazılmaz');
    const more = { counts: { ...s.state.counts, a: 45 }, logged: s.state.logged, at: now.getTime() };
    ok(zikirToday(items, more, now) === 33 + 5 && pendingZikir(more).length === 1 && pendingZikir(more)[0][1] === 5, 'zikir: dünden süren sayaçta yalnız bugün eklenen sayılır');
    ok(settleZikir({ counts: { a: 5 } }, now, nm, 'tesbihat') === null && zikirToday([], { counts: { a: 5 } }, now) === 5, 'zikir: tarihsiz eski kayıt bugünün sayılır');
    ok(zikirStats(withPending(items, more, now, nm), now).today === 38, 'zikir: istatistikte bekleyenler de var');
    const seq = Array.from({ length: TESBIHAT_TOTAL }, (_, i) => tesbihatAt(i).step);
    ok(seq.filter((x) => x === 0).length === 33 && seq.filter((x) => x === 1).length === 33 && seq.filter((x) => x === 2).length === 33 && seq.filter((x) => x === 3).length === 1 && tesbihatAt(99).dhikr === null && tesbihatAt(40).count === 7, 'tesbihat: 33-33-33 ve yüzüncüde kelime-i tevhid');
    ok(DHIKRS.every((d) => d.ar && d.name.tr && d.name.en && d.name.ar && !/[A-Za-z]/.test(d.name.ar) && d.mean.tr && d.mean.en), 'zikir: hazır zikirler üç dilde');
  }
  const ids = CHECKLIST.flatMap((g) => g.items.map((i) => `${g.id}.${i.id}`));
  ok(new Set(ids).size === ids.length && CHECKLIST.every((g) => g.items.every((i) => i.text.tr && i.text.en && i.text.ar)), `hazırlık listesi: ${ids.length} madde, kimlikler tekil, üç dilde`);
  const ph = PHRASES.flatMap((g) => g.items);
  ok(new Set(ph.map((p) => p.id)).size === ph.length && ph.every((p) => /[\u0600-\u06FF]/.test(p.ar) && p.tr && p.mean.tr && p.mean.en), `Arapça ifadeler: ${ph.length} ifade, Arapça metin, okunuş ve anlam`);
}

// ── Tecvid ve secde âyetleri ──
{
  const b = parseTajweed('بِسْمِ [h:1[ٱ]للَّهِ [h:2[ٱ][l[ل]رَّحْمَ[n[ـٰ]نِ');
  ok(plainOf(b) === 'بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ' && b.filter((x) => x.r).map((x) => x.r).join('') === 'hhln', `tecvid: işaretleme parçalanır (${b.map((x) => x.r ?? '-').join('')})`);
  // Servisin gerçek yanıtından (1:1, quran-tajweed; 28.12.2026)
  const real = parseTajweed('بِسْمِ [h:1[ٱ]للَّهِ [h:2[ٱ][l[ل]رَّحْمَ[n[ـٰ]نِ [h:3[ٱ][l[ل]رَّح[p[ِي]مِ');
  ok(plainOf(real) === 'بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ' && real.filter((x) => x.r).map((x) => x.r).join('') === 'hhlnhlp', 'tecvid: servisin gerçek metni eksiksiz okunur, yedi işaret renklenir');
  const bad = parseTajweed('قُلْ [z[هُوَ] ٱللَّهُ [h[ٱ');
  ok(!/[[\]]/.test(plainOf(bad)) && bad.every((x) => !x.r) && plainOf(bad).includes('هُوَ'), 'tecvid: tanınmayan ya da yarım işaret metne karışmaz');
  ok(plainOf(dropWords(parseTajweed('بِسْمِ [h[ٱ]للَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ [q[ٱ]لْحَمْدُ'), 4)) === 'ٱلْحَمْدُ', 'tecvid: baştaki dört kelime atılır, işaret korunur');
  ok(plainOf(stripTajweedBasmala(2, 1, parseTajweed('بِسْمِ [h[ٱ]للَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ الٓمٓ'))) === 'الٓمٓ' && plainOf(stripTajweedBasmala(1, 1, parseTajweed('بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ'))).startsWith('بِسْمِ'), 'tecvid: besmele 1. âyetten ayrılır (Fâtiha hariç)');
  ok(TAJWEED_RULES.length === 17 && TAJWEED_RULES.every((r) => parseTajweed(r.example).some((x) => x.r === r.id)) && OTHER_RULES.every((r) => !/\[/.test(r.example)),
    'tecvid: 17 renkli kural, her örnekte kendi rengi');
  const badColor: string[] = [];
  for (const dark of [false, true]) for (const p of Object.keys(PALETTES) as PaletteId[]) {
    const bg = colorsFor(dark, p).bg;
    for (const r of TAJWEED_RULES) if (contrast(dark ? r.dark : r.light, bg) < 3) badColor.push(`${r.id}/${p}/${dark ? 'koyu' : 'açık'}`);
  }
  ok(!badColor.length, `tecvid renkleri her palette okunur, kontrast ≥ 3${badColor.length ? ': ' + badColor.join(' ') : ''}`);
  ok(SAJDAH.length === 14 && SAJDAH.every(([s2, a2]) => a2 >= 1 && a2 <= surahLength(s2)) && isSajdah(32, 15) && isSajdah(96, 19) && !isSajdah(22, 77),
    'secde âyetleri: Hanefî 14 yer (Hac 77 yok), numaralar geçerli');
  ok(stripSajdahSign('كَلَّا لَا تُطِعْهُ وَٱسْجُدْ وَٱقْتَرِب ۩') === 'كَلَّا لَا تُطِعْهُ وَٱسْجُدْ وَٱقْتَرِب' && stripSajdahSign('قَالَ') === 'قَالَ', 'secde âyetleri: kaynak metindeki işaret ayrılır (çift görünmez)');
}

// ── Kur'an hatları ──
{
  const ids = QURAN_FONTS.map((f) => f.id);
  const pkg: Record<string, string> = { AmiriQuran: 'amiri-quran', ScheherazadeNew: 'scheherazade-new', NotoNaskhArabic: 'noto-naskh-arabic', Lateef: 'lateef' };
  const files = QURAN_FONTS.filter((f) => f.family).map((f) => (f.family === 'MatafMadina' ? 'assets/fonts/MatafMadina.ttf' : `node_modules/@expo-google-fonts/${pkg[f.family as string]}/400Regular/${f.family}_400Regular.ttf`));
  ok(new Set(ids).size === ids.length && ids[0] === 'system' && files.length === 5 && files.every((p2) => existsSync(p2)) && existsSync('assets/fonts/MatafMadina-OFL.txt'),
    `Kur’an hatları: ${ids.length} seçenek, yazı dosyaları ve lisans yerinde`);
  ok(quranFont(undefined).id === 'madina' && quranFont('yok').id === 'madina' && quranFont('system').id === 'system', 'Kur’an hatları: seçilmediyse Medine Mushafı, cihaz yazısı yalnız seçilince');
  ok(ayahMark(quranFont('madina'), 286) === '\u06DD٢٨٦' && ayahMark(quranFont('amiri'), 7) === '\uFD3F٧\uFD3E', 'Kur’an hatları: âyet sonu Medine hattında ۝, diğerlerinde ﴿﴾');
  ok(lineFor(quranFont('amiri'), 24, 40) === 60 && lineFor(quranFont('system'), 24, 40) === 40 && QURAN_FONTS.every((f) => f.id === 'system' || f.minLine >= 1.45),
    'Kur’an hatları: satır yüksekliği yazının doğal yüksekliğinden kısa olmaz');
}

// ── Mushaf sayfaları ──
{
  ok(PAGE_START.length === 604 && PAGE_START[0] === 1 && PAGE_START.every((x, i) => i === 0 || x > PAGE_START[i - 1]) && PAGE_START[603] <= 6236, 'sayfalar: 604 sayfa başı, sıralı');
  ok(pageOf(1, 1) === 1 && pageOf(2, 1) === 2 && pageOf(2, 142) === 22 && pageOf(18, 45) === 298 && pageOf(78, 1) === 582 && pageOf(112, 1) === 604 && pageOf(114, 6) === 604,
    'sayfalar: bilinen sayfalar (Bakara 1 = 2, Bakara 142 = 22, Nebe 1 = 582, Nâs = 604)');
  ok(JUZ_STARTS.map(([s2, a2]) => pageOf(s2, a2)).join() === '1,22,42,62,82,102,121,142,162,182,201,222,242,262,282,302,322,342,362,382,402,422,442,462,482,502,522,542,562,582',
    'sayfalar: cüz başlarının sayfaları Medine düzeninde');
  ok(juzOf(2, 141) === 1 && juzOf(2, 142) === 2 && juzOf(114, 6) === 30 && juzOf(1, 1) === 1, 'sayfalar: âyetin cüzü');
}

// ── Namaz takibi küçük uygulaması ──
{
  const lp = buildLogWidgetProps({ title: 'Bugünkü namazlarım', names: ['Sabah', 'Öğle', 'İkindi', 'Akşam', 'Yatsı'], allDone: 'Beş vakit tamam', empty: '-', palette: 'zumrut', mode: 'system',
    log: { '2026-11-27': 3, '2026-11-26': 31, '2026-11-01': 31 }, today: new Date(2026, 10, 27, 9) });
  ok(lp.days?.map((d) => `${d.k}:${d.m}`).join() === '2026-11-27:3,2026-11-26:31,2026-11-25:0' && lp.names?.length === 5 && !!lp.light?.accent && lp.dark?.bg !== lp.light?.bg,
    'takip kutusu: son üç gün, beş ad, palet renkleri');
}

// ── Bildirimdeki "Kıldım" (uygulama içi dinleyici ve Android arka plan görevi) ──
{
  const req = (content: object) => ({ actionIdentifier: PRAYED_ACTION, notification: { date: 1, request: { identifier: 'at-maghrib-1', content } } });
  const fg = prayedFromResponse(req({ data: { kind: 'adhan', type: 'at', prayer: 'maghrib', day: '2026-11-27' } }));
  ok(fg?.id === 'at-maghrib-1' && fg.day === '2026-11-27' && fg.prayer === 'maghrib', 'kıldım: dinleyici yanıtı (content.data) okunur');
  const bg = prayedFromResponse(req({ dataString: JSON.stringify({ kind: 'adhan', prayer: 'fajr', day: '2026-11-28' }) }));
  ok(bg?.prayer === 'fajr' && bg.day === '2026-11-28', 'kıldım: arka plan yanıtı (content.dataString) okunur');
  const bgEmpty = prayedFromResponse(req({ data: {}, dataString: JSON.stringify({ prayer: 'isha', day: '2026-11-28' }) }));
  ok(bgEmpty?.prayer === 'isha', 'kıldım: boş data yerine dataString');
  const test = prayedFromResponse(req({ data: { kind: 'adhan', type: 'at', test: true } }));
  ok(test?.id === 'at-maghrib-1' && test.day === null && test.prayer === null, 'kıldım: deneme bildirimi yalnız kapatılır');
  ok(prayedFromResponse(req({ data: { prayer: 'sunrise', day: '2026-11-27' } }))?.prayer === null, 'kıldım: güneş vakti işlenmez');
  ok(prayedFromResponse(req({ data: { prayer: 'asr', day: '27.11.2026' } }))?.day === null, 'kıldım: bozuk gün işlenmez');
  ok(prayedFromResponse(req({ dataString: '{bozuk' }))?.prayer === null, 'kıldım: bozuk JSON çökertmez');
  ok(prayedFromResponse({ ...req({ data: {} }), actionIdentifier: 'expo.modules.notifications.actions.DEFAULT' }) === null
    && prayedFromResponse(null) === null && prayedFromResponse({ actionIdentifier: PRAYED_ACTION, notification: null }) === null,
    'kıldım: başka düğme ve eksik yanıt yok sayılır');
}

// ── Ortak metinler: her anahtarın üç dilde karşılığı var (eksik Arapça anahtar İngilizceye düşüyordu) ──
{
  const trKeys = Object.keys(DICTS.tr);
  const miss = (l: 'en' | 'ar') => trKeys.filter((k) => !(DICTS[l] as Record<string, string | undefined>)[k]?.trim());
  ok(miss('en').length === 0 && miss('ar').length === 0, `sözlük: en ve ar eksiksiz (eksik: ${[...miss('en'), ...miss('ar')].slice(0, 5).join(', ') || 'yok'})`);
  const vars = (x?: string) => (x?.match(/\{\w+\}/g) ?? []).sort().join();
  const bad = trKeys.filter((k) => vars(DICTS.tr[k as keyof typeof DICTS.tr]) !== vars(DICTS.ar[k as keyof typeof DICTS.ar]) || vars(DICTS.tr[k as keyof typeof DICTS.tr]) !== vars(DICTS.en[k as keyof typeof DICTS.en]));
  ok(bad.length === 0, `sözlük: {değişken}ler üç dilde aynı (farklı: ${bad.slice(0, 5).join(', ') || 'yok'})`);
}

// ── Mushaf sayfaları (sayfa sayfa okuma) ──
{
  const key = (x: [number, number]) => x.join(':');
  const p1 = pageAyahs(1);
  const p2 = pageAyahs(2);
  const p604 = pageAyahs(604);
  ok(p1.length === 7 && key(p1[0]) === '1:1' && key(p1[6]) === '1:7', 'mushaf: 1. sayfa Fâtiha 1–7');
  ok(key(p2[0]) === '2:1' && key(p2[p2.length - 1]) === '2:5', `mushaf: 2. sayfa Bakara 1–5 (${key(p2[p2.length - 1])})`);
  ok(key(p604[0]) === '112:1' && key(p604[p604.length - 1]) === '114:6' && p604.length === 15, 'mushaf: 604. sayfa İhlâs, Felak, Nâs');
  let total = 0;
  let order = true;
  let prev = 0;
  for (let p = 1; p <= 604; p++) {
    const [g0, g1] = pageGlobalRange(p);
    if (g0 !== prev + 1 || g1 < g0) order = false;
    prev = g1;
    total += pageAyahs(p).length;
  }
  ok(order && prev === 6236 && total === 6236, 'mushaf: 604 sayfa boşluksuz, 6236 âyet');
  ok(key(fromGlobalAyah(8)) === '2:1' && key(fromGlobalAyah(6236)) === '114:6' && pageAyahs(pageOf(18, 10)).some((x) => key(x) === '18:10'),
    'mushaf: genel numara → sûre:âyet; âyetin sayfası onu içerir');
}

// ── Besmele ayırma (sûre ve sayfa uçları; hareke sırasından bağımsız) ──
{
  const alm = 'الٓمٓ';
  const b1 = 'بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ';
  // Aynı besmele: şedde ile fetha ters sırada, tatvilli rahmân ve başta BOM
  const b2 = '\uFEFFبِسْمِ ٱللَّهِ ٱلر\u064E\u0651حْمَـٰنِ ٱلر\u064E\u0651حِيمِ';
  ok(stripBasmala(2, 1, `${b1} ${alm}`) === alm && stripBasmala(2, 1, `${b2}  ${alm}`) === alm, 'besmele: 1. âyetin başındaki besmele ayrılır (hareke sırası, tatvil, BOM fark etmez)');
  ok(stripBasmala(1, 1, b1) === b1 && stripBasmala(9, 1, 'بَرَآءَةٌ مِّنَ ٱللَّهِ') === 'بَرَآءَةٌ مِّنَ ٱللَّهِ' && stripBasmala(2, 2, `${b1} ${alm}`) === `${b1} ${alm}`,
    'besmele: Fâtiha, Tevbe ve 2. âyet dokunulmaz');
  const neml30 = 'إِنَّهُۥ مِن سُلَيْمَٰنَ وَإِنَّهُۥ بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ';
  ok(stripBasmala(27, 30, neml30) === neml30, 'besmele: Neml 30 (âyet içindeki besmele) bozulmaz');
}

mosqueChecks().then(transitChecks).then(addressChecks).then(storageChecks).then(guideVoiceChecks).then(() => process.exit(fails ? 1 : 0));

{
  // Kur'an'da gezinme: arama kutusu (0.23.0)
  const names = [['Fâtiha', 'Bakara', 'Âl-i İmrân'], ['Al-Faatiha', 'Al-Baqara', 'Aal-i-Imraan']];
  const q = (x: string) => JSON.stringify(parseQuranQuery(x, names));
  ok(q('2:255') === '{"kind":"ayah","s":2,"a":255}' && q('2 255') === q('2:255'), 'arama: 2:255 ve 2 255 → Bakara 255');
  ok(q('bakara 255') === q('2:255') && q('al-baqara 255') === q('2:255') && q('BAKARA') === '{"kind":"ayah","s":2,"a":1}', 'arama: sûre adıyla (Türkçe, İngilizce, büyük harf)');
  ok(q('ali imran 7') === '{"kind":"ayah","s":3,"a":7}', 'arama: şapkasız ve kesmesiz ad');
  ok(q('s 300') === '{"kind":"page","p":300}' && q('sayfa 604') === '{"kind":"page","p":604}' && q('s 605') === 'null', 'arama: sayfa (1–604)');
  ok(q('c 15') === '{"kind":"juz","j":15}' && q('cüz 30') === '{"kind":"juz","j":30}' && q('c 31') === 'null', 'arama: cüz (1–30)');
  ok(q('2:287') === 'null' && q('115:1') === 'null' && q('xyz') === 'null', 'arama: olmayan âyet ve sûre null');
  ok(juzStartPage(1) === 1 && juzStartPage(2) === 22 && juzStartPage(30) === 582, `cüz başı sayfaları (2 → ${juzStartPage(2)}, 30 → ${juzStartPage(30)})`);
}


{
  // Gömülü MapLibre (0.24.0): harita sayfası CDN'siz açılabilsin, web'de iframe köprüsü
  const fsMod = require('fs') as { readFileSync: (p: string, e: string) => string; existsSync: (p: string) => boolean };
  const asset = `assets/maplibre/maplibre-gl-${MAPLIBRE_VERSION}.html`;
  const frag = fsMod.existsSync(asset) ? fsMod.readFileSync(asset, 'utf8') : '';
  ok(frag.length > 500000 && frag.split('</script>').length === 3 && frag.startsWith('<style>'), `gömülü kütüphane ${asset} (${Math.round(frag.length / 1024)} KB)`);
  ok(frag.includes('<script type="text/plain" id="rtl-text">') && frag.split('id="rtl-text">')[1].length > 100000, `gömülü kütüphanede Arapça yazı eklentisi (${RTL_VERSION})`);
  const th = { dark: false, user: '#2563EB', paint: mapPaint(colorsFor(false, 'kabe'), false) };
  const inl = onlineMapHtml({ ...th, lib: '<script>window.maplibregl={x:1}</script>' });
  ok(inl.includes('window.maplibregl={x:1}') && inl.includes('if(i===0&&window.maplibregl)'), 'harita sayfası: gömülü kütüphane satır içi, CDN atlanır');
  ok(onlineMapHtml(th).includes('unpkg.com/maplibre-gl@') && !onlineMapHtml(th).includes('window.maplibregl={'), 'harita sayfası: kütüphane yoksa CDN yedeği');
  ok(inl.includes('setRTLTextPlugin') && onlineMapHtml(th).includes(`mapbox-gl-rtl-text@${RTL_VERSION}`), 'harita sayfası: Arapça adlar bitişik ve sağdan sola yazılır (eklenti)');
  ok(onlineMapHtml({ ...th, frame: 'm7' }).includes('"frame":"m7"') && onlineMapHtml(th).includes('"frame":null'), 'harita sayfası: web iframe kimliği');

  // Çerçeveleme (0.28.0): sayfanın kendi `fit` işlevi, eğik bakışı da olan sahte bir kamerayla. İğneler ve yazılan adları
  // görünen alandan (üst çubuk, alt pencere, düğmeler dışında kalan yer) taşmaz.
  type LL = [number, number];
  type Pad = { top: number; bottom: number; left: number; right: number };
  type Cam = { center?: LL; zoom?: number; pitch?: number; bearing?: number; padding?: Pad };
  const page = onlineMapHtml(th);
  const code = page.slice(page.indexOf('// Çerçeveleme payı.'), page.indexOf('window.matafSet='));
  const camera = (W: number, H: number) => {
    const v = { center: [39.8, 21.4] as LL, zoom: 15, pitch: 0, bearing: 0, padding: { top: 0, bottom: 0, left: 0, right: 0 } as Pad };
    const rad = Math.PI / 180;
    const D = 1.5 * H;
    const px = () => (512 * 2 ** v.zoom) / 360;
    const ky = 1 / Math.cos(21.4 * rad);
    const mid = () => [(W + v.padding.left - v.padding.right) / 2, (H + v.padding.top - v.padding.bottom) / 2];
    const map = {
      getContainer: () => ({ clientWidth: W, clientHeight: H }),
      getCenter: () => v.center, getZoom: () => v.zoom, getPitch: () => v.pitch, getBearing: () => v.bearing, getPadding: () => v.padding,
      jumpTo: (o: Cam) => { Object.assign(v, JSON.parse(JSON.stringify(o))); },
      easeTo: (o: Cam) => map.jumpTo(o),
      project: ([lng, lat]: LL) => {
        const [dx, dy] = [(lng - v.center[0]) * px(), (lat - v.center[1]) * px() * ky];
        const [s, c] = [Math.sin(v.bearing * rad), Math.cos(v.bearing * rad)];
        const [x, y] = [dx * c - dy * s, dx * s + dy * c];
        const k = D / (D + y * Math.sin(v.pitch * rad));
        return { x: mid()[0] + x * k, y: mid()[1] - y * Math.cos(v.pitch * rad) * k };
      },
      unproject: ([sx, sy]: LL): LL => {
        const [a, b] = [sx - mid()[0], mid()[1] - sy];
        const y = (b * D) / (D * Math.cos(v.pitch * rad) - b * Math.sin(v.pitch * rad));
        const x = (a * (D + y * Math.sin(v.pitch * rad))) / D;
        const [s, c] = [Math.sin(v.bearing * rad), Math.cos(v.bearing * rad)];
        return [v.center[0] + (x * c + y * s) / px(), v.center[1] + (y * c - x * s) / px() / ky];
      },
      // Gerçeği gibi yalnız düz haritaya göre hesaplar
      cameraForBounds: (b: { lo: LL; hi: LL }, o: { maxZoom: number }) => {
        const w = Math.max(1e-9, (b.hi[0] - b.lo[0]) * 512), h = Math.max(1e-9, (b.hi[1] - b.lo[1]) * 512 * ky);
        const z = Math.log2(360 * Math.min((W - v.padding.left - v.padding.right) / w, (H - v.padding.top - v.padding.bottom) / h));
        return { center: [(b.lo[0] + b.hi[0]) / 2, (b.lo[1] + b.hi[1]) / 2] as LL, zoom: Math.min(o.maxZoom, z) };
      },
    };
    return map;
  };
  class Bounds {
    lo: LL; hi: LL;
    constructor(a: LL, b: LL) { this.lo = [...a]; this.hi = [...b]; }
    extend(p: LL) { this.lo = [Math.min(this.lo[0], p[0]), Math.min(this.lo[1], p[1])]; this.hi = [Math.max(this.hi[0], p[0]), Math.max(this.hi[1], p[1])]; }
    getCenter(): LL { return [(this.lo[0] + this.hi[0]) / 2, (this.lo[1] + this.hi[1]) / 2]; }
    getSouthWest() { return { lng: this.lo[0], lat: this.lo[1] }; }
    getNorthEast() { return { lng: this.hi[0], lat: this.hi[1] }; }
  }
  type St = { pins: { id: string; lat: number; lng: number; label?: string; big?: boolean }[]; user?: { lat: number; lng: number }; fitUser?: boolean; padding: Pad };
  // `pin`: iğne adının boyu (14 = normal, 19 = "Çok büyük" yazı)
  const over = (W: number, H: number, sts: St[], tilt: Cam | null, pin = 14) => {
    const map = camera(W, H);
    const doc = { createElement: () => ({ getContext: () => ({ font: '', measureText: (t: string) => ({ width: t.length * 0.56 * pin }) }) }) };
    const page = new Function('map', 'maplibregl', 'document', `var CFG={pin:${pin}},ruler=null,fitSize=null;${code};return {fit:fit,room:room}`)(map, { LngLatBounds: Bounds }, doc) as
      { fit: (st: St, anim: boolean, tilt: Cam | null) => void; room: (p: St['pins'][0], st: St) => { x: number; up: number; dn: number } };
    sts.forEach((st, i) => page.fit(st, i > 0, i ? null : tilt));
    const st = sts[sts.length - 1];
    const boxes = [...st.pins.map((p) => ({ p, r: page.room(p, st) })), ...(st.user ? [{ p: st.user, r: { x: 18, up: 18, dn: 18 } }] : [])].map(({ p, r }) => {
      const q = map.project([p.lng, p.lat]);
      return [st.padding.left - (q.x - r.x), q.x + r.x - (W - st.padding.right), st.padding.top - (q.y - r.up), q.y + r.dn - (H - st.padding.bottom)];
    });
    return Math.max(...boxes.flat());
  };
  const tilt3d = { pitch: 55, bearing: -20 };
  const near: St = { pins: [{ id: 'h', lat: 21.4185, lng: 39.8205, label: 'Hilton Suites Makkah', big: true }], user: { lat: 21.42295, lng: 39.82625 }, fitUser: true, padding: { top: 30, bottom: 30, left: 30, right: 64 } };
  const far: St = { pins: [{ id: 'd', lat: 21.4225, lng: 39.8262, label: 'Mescid-i Haram', big: true }], user: { lat: 21.4164, lng: 39.7896 }, fitUser: true, padding: { top: 126, bottom: 131, left: 16, right: 64 } };
  ok([14, 19].every((pin) => over(358, 300, [near], tilt3d, pin) < 2 && over(358, 300, [near], null, pin) < 2), 'harita çerçevesi: 3D eğik bakışta ve 2D’de iğne ve adı görünen alana sığar');
  ok([14, 19].every((pin) => over(390, 844, [far], tilt3d, pin) < 2 && over(320, 640, [far], tilt3d, pin) < 2), 'harita çerçevesi: üst çubuk ve alt pencere iğneleri örtmez');
  const one: St = { pins: [{ id: 'x', lat: 21.4225, lng: 39.8262 }], padding: far.padding };
  ok(over(390, 844, [one, far], tilt3d) < 2, 'harita çerçevesi: art arda çerçevelemede pay birikmez');
}

{
  // Nüzul sırası ve okuma biçimleri (0.25.0)
  ok(NUZUL_ORDER.length === 114 && new Set(NUZUL_ORDER).size === 114 && NUZUL_ORDER.every((s) => s >= 1 && s <= 114), 'nüzul: 114 sûre, her biri bir kez');
  ok(NUZUL_ORDER[0] === 96 && NUZUL_ORDER[4] === 1 && NUZUL_ORDER[86] === 2 && NUZUL_ORDER[113] === 110, 'nüzul: ilk Alak, 5. Fâtiha, 87. Bakara, son Nasr');
  ok(MECCAN_COUNT === 86 && nuzulRank(96) === 1 && nuzulRank(110) === 114, 'nüzul: Mekke 86, sıra numarası');
  ok(NUZUL_EPISODES.every((e) => e.from >= 1 && e.to <= surahLength(e.s) && e.key === `${e.s}:${e.from}-${e.to}` && !!e.sources), 'nüzul kartları: anahtar âyet aralığıyla aynı, kaynak yazılı');
  ok(MODES.length === 6 && new Set(MODES.map((m) => m.v)).size === 6 && MODES.filter((m) => m.page).every((m) => isPageMode(m.v)) && !isPageMode('tefsir'), 'okuma biçimleri: 6 biçim, sayfa biçimleri mushafta');
}

{
  // Alt sekmeler (0.25.0): yuvalar, değiştirme ve yönlendirme
  ok(normTabs(undefined).join() === 'harita,kuran,ulasim' && normTabs(['harita', 'harita', 'kuran']).join() === 'harita,kuran,ulasim' && normTabs(['x', 'kuran', 'ulasim']).join() === 'harita,kuran,ulasim', 'sekmeler: bozuk kayıt varsayılana döner');
  ok(setSlot(undefined, 0, 'hac').join() === 'hac,kuran,ulasim', 'sekmeler: Harita yerine Hac-Umre');
  ok(setSlot(['harita', 'kuran', 'ulasim'], 0, 'ulasim').join() === 'ulasim,kuran,harita', 'sekmeler: başka yuvadaki bölüm seçilince yer değiştirir');
  ok(routeFor('kuran', ['hac', 'kuran', 'ulasim']) === '/s2' && routeFor('harita', ['hac', 'kuran', 'ulasim']) === '/harita', 'sekmeler: bölüm sekmedeyse sekmeye, değilse kendi ekranına');
  ok(resolveTabPath('/ulasim?to=1,2', ['hac', 'kuran', 'ulasim']) === '/s4?to=1,2' && resolveTabPath('/harita', ['hac', 'kuran', 'ulasim']) === '/harita' && resolveTabPath('/umre', null) === '/umre', 'sekmeler: eski yollar bugünkü yere');
}

{
  // Canlı hutbe çevirisi (0.27.0): satırlar, ara sonuç, çeviri, hata
  let c = onResult(EMPTY_CAPTION, 'الحمد  لله', false, 1);
  ok(c.interim === 'الحمد لله' && c.lines.length === 0, 'hutbe: ara sonuç altta, boşluk sadeleşir');
  c = onResult(c, 'الحمد لله رب العالمين', true, 2);
  c = onResult(c, 'الحمد لله رب العالمين', true, 3);
  ok(c.lines.length === 1 && c.interim === '' && c.lines[0].id === 1 && c.next === 2, 'hutbe: kesin sonuç satır olur, aynısı iki kez yazılmaz');
  c = setTranslation(onResult(c, '', true, 4), 1, ' Hamd, âlemlerin Rabbi Allah’adır. ');
  ok(c.lines[0].tr === 'Hamd, âlemlerin Rabbi Allah’adır.' && captionText(c) === 'الحمد لله رب العالمين\nHamd, âlemlerin Rabbi Allah’adır.', 'hutbe: çeviri satıra yazılır, paylaşma metni');
  let big = EMPTY_CAPTION;
  for (let i = 0; i < MAX_LINES + 20; i++) big = onResult(big, `satır ${i}`, true, i);
  ok(big.lines.length === MAX_LINES && big.lines[0].text === 'satır 20', `hutbe: en çok ${MAX_LINES} satır tutulur`);
  ok(c.lines[0].lang === 'ar' && onResult(c, 'Sayın hacılar', true, 5, 'tr').lines[1].lang === 'tr', 'hutbe: her satır kendi dilini taşır');
  ok(LOCALE.ar === 'ar-SA' && needsTranslation('ar', 'tr') && !needsTranslation('tr', 'tr'), 'hutbe: dil ve çeviri gereği');
  ok(errorAction('not-allowed') === 'stop' && errorAction('network') === 'offline' && errorAction('no-speech') === 'restart' && errorAction('client') === 'restart', 'hutbe: hata türüne göre dur, internetsiz dene ya da yeniden başla');
}

{
  // İslam eserleri (0.26.0): veri, ana sayfada yakındaki yapı, gece fotoğrafı, atıf
  const ids = new Set(LANDMARKS.map((l) => l.id));
  const full = (m?: { tr: string; en: string; ar: string }) => !!m && !!m.tr.trim() && !!m.en.trim() && !!m.ar.trim();
  const arabic = (s: string) => /[\u0600-\u06FF]/.test(s);
  ok(ids.size === LANDMARKS.length && LANDMARKS.length >= 30, `İslam eserleri: ${LANDMARKS.length} yapı, kimlikler tekil`);
  ok(LANDMARKS.every((l) => full(l.name) && full(l.city) && full(l.story) && (!l.by || full(l.by)) && !!COUNTRIES[l.country]), 'İslam eserleri: ad, şehir, hikâye ve mimar üç dilde, ülke tanımlı');
  ok(LANDMARKS.every((l) => arabic(l.name.ar) && arabic(l.story.ar) && !arabic(l.story.tr) && !arabic(l.story.en)), 'İslam eserleri: Arapça metin Arapça harfle, diğerleri değil');
  ok(LANDMARKS.every((l) => Math.abs(l.lat) <= 90 && Math.abs(l.lng) <= 180 && /^Q\d+$/.test(l.qid)), 'İslam eserleri: konum ve Wikidata kimliği geçerli');
  const photos = LANDMARKS.flatMap((l) => (l.night ? [l.day, l.night] : [l.day]));
  const LIC = /^(CC BY(-SA)? [1-4]\.0( [a-z]{2})?|CC BY(-SA)? 2\.5|CC0|Public domain|FAL)$/;
  ok(photos.every((p) => p.url.startsWith('https://upload.wikimedia.org/wikipedia/commons/thumb/') && p.url.includes('/960px-') && LIC.test(p.license) && (p.artist !== '' || /^Public domain$/.test(p.license))),
    `İslam eserleri: ${photos.length} fotoğraf Commons'un 960 px kopyası, serbest lisanslı (GFDL yok), çekeni yazılı`);
  ok(photos.every((p) => thumbUrl(p).includes('/250px-')), 'İslam eserleri: listede 250 px küçük resim');
  const fatih = { lat: 41.0122, lng: 28.9760 };
  const nearIst = byDistance(fatih).filter((x) => x.km <= NEAR_KM).map((x) => x.lm.id);
  const days = Array.from({ length: 10 }, (_, i) => landmarkFor(fatih, new Date(2026, 10, 20 + i)).id);
  ok(days.every((id) => nearIst.includes(id)) && new Set(days).size >= 3 && landmarkFor(fatih, new Date(2026, 10, 20, 8)).id === landmarkFor(fatih, new Date(2026, 10, 20, 22)).id,
    `İslam eserleri: İstanbul'da yakındaki yapılar günden güne değişir, gün içinde sabit (${[...new Set(days)].join(', ')})`);
  const mk = { lat: 21.4225, lng: 39.8262 };
  ok(Array.from({ length: 6 }, (_, i) => landmarkFor(mk, new Date(2026, 10, 20 + i), true).id).every((id) => id === 'haram') && new Set(Array.from({ length: 6 }, (_, i) => landmarkFor(mk, new Date(2026, 10, 20 + i)).id)).size === 2,
    'İslam eserleri: Mekke\'de gündüz Harem ve Nur Dağı sırayla, gece hep Mescid-i Haram (gece fotoğrafı olan)');
  ok(['haram', 'nur'].includes(landmarkFor({ lat: 21.4225, lng: 39.8262 }, new Date(2026, 10, 28)).id) && ['nebevi', 'kuba', 'kibleteyn'].includes(landmarkFor({ lat: 24.4672, lng: 39.6111 }, new Date(2026, 10, 28)).id),
    'İslam eserleri: Mekke ve Medine kendi yapılarını gösterir');
  const izmir = { lat: 38.4237, lng: 27.1428 };
  const reg = byDistance(izmir).slice(0, 6).map((x) => x.lm.id);
  ok(reg.includes(landmarkFor(izmir, new Date(2026, 10, 28)).id) && byDistance(izmir)[0].km > NEAR_KM, 'İslam eserleri: yakında yapı yoksa en yakın altı yapıdan biri');
  const ay = LANDMARKS.find((l) => l.id === 'ayasofya')!, kb = LANDMARKS.find((l) => l.id === 'kuba')!;
  const dn = shotFor(ay, -10), dd = shotFor(ay, 20), kn = shotFor(kb, -10);
  ok(dn.key === 'ayasofya-n' && !dn.dim && dd.key === 'ayasofya-d' && !dd.night && kn.key === 'kuba-d' && kn.dim && kn.night, 'İslam eserleri: güneş batınca gece fotoğrafı, yoksa gündüz fotoğrafı karartılır');
  ok(creditText(ay.day, 'tr') === `Foto: ${ay.day.artist} · ${ay.day.license}` && creditText({ ...ay.day, artist: '', license: 'Public domain' }, 'tr') === 'Foto: Wikimedia Commons · kamu malı', 'İslam eserleri: fotoğraf atfı');
  const gr = groupByCountry(fatih);
  ok(gr[0].country === 'TR' && gr.reduce((n, g) => n + g.items.length, 0) === LANDMARKS.length && new Set(gr.map((g) => g.country)).size === gr.length, 'İslam eserleri: ülke ülke liste, en yakın ülke önce');
}

{
  // Uygulama içi navigasyon (0.25.0): OSRM adımları, ilerleme, talimat
  const A = { lat: 21.4200, lng: 39.8200 }, B = { lat: 21.4200, lng: 39.8230 }, Cc = { lat: 21.4230, lng: 39.8230 };
  const osrm = {
    routes: [{ distance: 640, duration: 512, geometry: { coordinates: [[A.lng, A.lat], [B.lng, B.lat], [Cc.lng, Cc.lat]] as [number, number][] },
      legs: [{ steps: [
        { distance: 311, name: 'Ecyad', maneuver: { type: 'depart', location: [A.lng, A.lat] as [number, number] } },
        { distance: 333, name: 'İbrahim Halil', maneuver: { type: 'turn', modifier: 'left', location: [B.lng, B.lat] as [number, number] } },
        { distance: 0, name: '', maneuver: { type: 'arrive', location: [Cc.lng, Cc.lat] as [number, number] } },
      ] }] }],
  };
  const rt = parseOsrm(osrm)!;
  ok(osrmUrl(A, B, 'foot').includes('steps=true') && rt.steps?.length === 3 && rt.steps[1].idx === 1 && rt.steps[2].idx === 2, 'navigasyon: OSRM adımları rotaya bağlanır');
  const mid = { lat: 21.4200, lng: 39.8215 };
  const pg = progress(rt, mid);
  ok(pg.next?.type === 'turn' && Math.abs(pg.toNext - 155) < 15 && pg.off < 3 && !pg.arrived, `navigasyon: yolun ortasında sıradaki manevra sola dönüş, ≈155 m (${Math.round(pg.toNext)})`);
  ok(progress(rt, Cc).arrived && progress(rt, { lat: 21.4209, lng: 39.8215 }).off > 90, 'navigasyon: varış ve rotadan uzaklık');
  ok(offRoute(60, 'walk', 8) && !offRoute(30, 'walk', 8) && !offRoute(60, 'car', 8), 'navigasyon: rotadan çıkma eşiği (yürüme 40 m, araç 70 m)');
  ok(stepText(rt.steps![1], 'tr') === 'Sola dönün · İbrahim Halil' && stepText(rt.steps![2], 'en') === 'You have arrived' && spokenText(rt.steps![1], 150, 'tr') === '150 metre sonra sola dönün', 'navigasyon: talimat ve sesli cümle');
  ok(Math.round(bearing(A, B)) === 90 && Math.round(bearing(B, Cc)) === 0 && Math.round(bearing(B, A)) === 270, 'navigasyon: hedefin yönü (doğu 90°, kuzey 0°, batı 270°)');
  const leg = { kind: 'bus' as const, mode: 'BUS', line: '7A', headsign: 'Harem', from: { name: 'Ecyad', time: '2026-11-28T10:05:00+03:00' }, to: { name: 'Harem', time: '2026-11-28T10:20:00+03:00' }, minutes: 15, stops: 4, coords: [A, B] };
  const walkLeg = { ...leg, kind: 'walk' as const, mode: 'WALK', line: '', from: { name: 'START', time: '' }, to: { name: 'Ecyad', time: '' }, minutes: 4, meters: 310 };
  const lt = legText([walkLeg, leg], 1, 'tr', () => '10:20');
  const lw = legText([walkLeg, leg], 0, 'tr', () => '');
  ok(lw.head === 'Ecyad durağına yürüyün' && lw.sub === '310\u00a0m · ≈\u00a04\u00a0dk', `navigasyon: durağa yürüme (${lw.head}, ${lw.sub})`);
  const le = legText([leg, { ...walkLeg, to: { name: 'END', time: '' } }], 1, 'tr', () => '');
  ok(le.head === 'Varış noktasına yürüyün', `navigasyon: son yürüme, MOTIS'in END adı yazılmaz (${le.head})`);
  ok(lt.head === 'Ecyad: 7A otobüsüne binin (Harem yönü)' && lt.sub === '5 durak · Harem durağında inin (10:20)', 'navigasyon: toplu taşıma talimatı');
}

// ── 0.28.0: üç dilde sayı, süre, uzaklık, tarih ──
{
  ok(count(3, 'day', 'tr') === '3 gün' && count(1, 'day', 'en') === '1 day' && count(2, 'day', 'en') === '2 days', 'yazım: Türkçe ve İngilizce sayılan ad');
  const ar = [1, 2, 3, 10, 11, 99, 100, 102, 103, 111].map((n) => count(n, 'day', 'ar'));
  ok(ar.join('|') === 'يوم واحد|يومان|3 أيام|10 أيام|11 يومًا|99 يومًا|100 يوم|102 يوم|103 أيام|111 يومًا', `yazım: Arapça sayı kuralı (${ar.join(', ')})`);
  ok(distance(3, 'tr') === '5\u00a0m' && distance(846, 'tr') === '850\u00a0m' && distance(1310, 'tr') === '1,3\u00a0km' && distance(1310, 'en') === '1.3\u00a0km' && distance(1310, 'ar') === '1.3\u00a0كم' && distance(2407400, 'tr') === '2.407\u00a0km' && distance(998, 'en') === '1\u00a0km',
    'yazım: uzaklık (yakında 5 m, sonra 10 m, 1 km üstünde ondalık; ayırıcı dile göre)');
  ok(distanceWords(152, 'tr') === '150 metre' && distanceWords(1300, 'en') === '1.3 kilometres' && distanceWords(1000, 'ar') === 'كيلومتر واحد', 'yazım: sesli uzaklık');
  ok(duration(12, 'tr') === '12\u00a0dk' && duration(65, 'tr') === '1\u00a0sa 5\u00a0dk' && duration(120, 'en') === '2\u00a0h' && duration(65, 'ar') === 'ساعة و5\u00a0دقائق', `yazım: süre (${duration(65, 'ar')})`);
  ok(percent(49.6, 'tr') === '%50' && percent(12, 'en') === '12%' && percent(12, 'ar') === '12٪' && num(1240, 'tr') === '1.240' && num(1240, 'ar') === '1,240', 'yazım: yüzde ve binlik');
  ok(inDays(0, 'tr') === 'bugün' && inDays(1, 'ar') === 'غدًا' && inDays(2, 'ar') === 'بعد يومين' && inDays(5, 'en') === 'in 5 days', 'yazım: kaç gün sonra');
  const d = new Date(2026, 11, 8, 14, 5);
  const day = dateText(d, 'ar', { day: 'numeric', month: 'long', year: 'numeric' });
  ok(clockText(d) === '14:05' && /2026/.test(day) && /8/.test(day) && !/[٠-٩]/.test(day), `yazım: saat her dilde 24'lük; Arapça tarih miladî ve Batı rakamlı (${day})`);
  ok(rtlText('GPS جيد') === '\u200FGPS جيد' && rtlText('OpenStreetMap') === 'OpenStreetMap' && rtlText('جيد GPS') === 'جيد GPS' && rtlText('28 ديسمبر') === '28 ديسمبر' && rtlText('') === '',
    'yazım: Latin harfle başlayan Arapça satır sağdan sola dizilir');
  ok(ltrText('−1') === '\u2066−1\u2069' && coords({ lat: 21.4225, lng: 39.8262 }) === '\u206621.42250, 39.82620\u2069' && fold(rtlText('GPS جيد')) === fold('GPS جيد'),
    'yazım: koordinat ve eksi sayı Arapça satırda ters dizilmez; yön işareti aramayı etkilemez');
  ok(latinDigits('٠٥٣٢ ۱۲۳') === '0532 123' && latinDigits('+90 (532)') === '+90 (532)', 'yazım: Arap ve Fars klavyesinin rakamları okunur');
  ok(capital('ilk', 'tr') === 'İlk' && capital('ilk', 'en') === 'Ilk', 'yazım: cümle başı Türkçe i/İ kuralıyla');
}

// ── 0.28.0: kayıt güvenliği (yer dolunca) ──
async function storageChecks() {
  /** `room` baytlık sahte depo; dolunca AsyncStorage gibi hata verir */
  const make = (room: number, seed: Record<string, string> = {}) => {
    const m = new Map(Object.entries(seed));
    const size = () => [...m].reduce((n, [k, v]) => n + k.length + v.length, 0);
    const store: Store = {
      getAllKeys: async () => [...m.keys()],
      multiGet: async (keys) => keys.map((k) => [k, m.get(k) ?? null] as const),
      setItem: async (k, v) => {
        if (size() - (m.has(k) ? k.length + m.get(k)!.length : 0) + k.length + v.length > room) throw new Error('database or disk is full');
        m.set(k, v);
      },
      multiRemove: async (keys) => { for (const k of keys) m.delete(k); },
    };
    return { m, store };
  };
  const cached = (at: number) => JSON.stringify({ data: 'x'.repeat(60), at });
  ok(stampOf(cached(1790000000000)) === 1790000000000 && stampOf('{bozuk') === 0 && stampOf(null) === 0, 'kayıt: önbellek kaydının yaşı sonundan okunur');
  const seed = { 'prayer:log': '{"a":1}', 'cache:eski': cached(100), 'cache:yeni': cached(200) };
  const a = make(220, seed);
  const saved = await saveWith(a.store, 'quran:marks', 'y'.repeat(60));
  ok(saved && a.m.has('prayer:log') && !a.m.has('cache:eski') && a.m.has('cache:yeni') && a.m.get('quran:marks')?.length === 60, 'kayıt: yer yoksa önce en eski önbellek silinir, ayraç yazılır, kişisel kayıt durur');
  const b = make(200, seed);
  ok((await saveWith(b.store, 'quran:marks', 'y'.repeat(120))) && ![...b.m.keys()].some((k) => k.startsWith('cache:')) && b.m.has('prayer:log'), 'kayıt: yarısı yetmezse bütün önbellek boşalır');
  const c = make(40, { 'prayer:log': '{"a":1}' });
  ok(!(await saveWith(c.store, 'quran:marks', 'y'.repeat(120))) && c.m.get('prayer:log') === '{"a":1}', 'kayıt: hiç yer açılamazsa hata vermez, yazılamadığını söyler');
}

// ── 0.28.0: vakit hesabının özel durumları ──
{
  const MK = { lat: 21.4225, lng: 39.8262 };
  const gap = (d: Date, m: 'UmmAlQura' | 'Turkey') => { const t = prayerTimes(MK.lat, MK.lng, m, d); return Math.round((t.isha.getTime() - t.maghrib.getTime()) / 60e3); };
  ok(gap(new Date(2027, 0, 15, 12), 'UmmAlQura') === 90 && gap(new Date(2027, 1, 15, 12), 'UmmAlQura') === 120 && gap(new Date(2027, 2, 12, 12), 'UmmAlQura') === 90 && gap(new Date(2027, 1, 15, 12), 'Turkey') < 100,
    'vakit: Ümmü’l-Kurâ’da yatsı akşamdan 90 dk, Ramazan’da 120 dk sonra (yalnız bu yöntemde)');
  const bad: string[] = [];
  for (const [name, lat, lng] of [['Tromsø', 69.65, 18.96], ['Murmansk', 68.97, 33.08], ['Reykjavik', 64.15, -21.94], ['Longyearbyen', 78.22, 15.65]] as const) {
    for (const d of [new Date(2026, 11, 21, 12), new Date(2027, 5, 21, 12), new Date(2027, 2, 21, 12)]) {
      const t = prayerTimes(lat, lng, 'MuslimWorldLeague', d);
      const v = [t.fajr, t.sunrise, t.dhuhr, t.asr, t.maghrib, t.isha].map((x) => x.getTime());
      if (v.some(Number.isNaN) || v.some((x, i) => i > 0 && x < v[i - 1])) bad.push(`${name} ${d.getMonth() + 1}/${d.getDate()}`);
    }
  }
  ok(bad.length === 0, `vakit: güneşin doğmadığı ya da batmadığı yerlerde altı vakit de var ve sırada${bad.length ? ` (bozuk: ${bad.join(', ')})` : ''}`);
  ok(methodAt(21.42, 39.83, 'Turkey') === 'UmmAlQura' && methodAt(24.47, 39.61, 'Turkey') === 'UmmAlQura' && methodAt(41.01, 28.98, 'Turkey') === 'Turkey', 'vakit: Harem çevresinde her zaman Ümmü’l-Kurâ, başka yerde seçilen yöntem');

  // Telefon başka saat dilimindeyken Mekke'ye bakmak (Sidney, Los Angeles, Berlin)
  fmtTime(d0()); toHijri(d0()); // saklanan biçimleyiciler önce bu ortamın diliminde kurulsun
  const home = process.env.TZ;
  const far: string[] = [];
  for (const tz of ['Australia/Sydney', 'America/Los_Angeles', 'Europe/Berlin', 'Asia/Riyadh']) {
    process.env.TZ = tz;
    for (let h = 0; h < 48; h += 1) {
      const now = new Date(Date.UTC(2026, 11, 28, h, 30));
      const n = nextPrayer(MK.lat, MK.lng, 'UmmAlQura', now);
      const wait = (n.at.getTime() - now.getTime()) / 36e5;
      const s2 = shownDay(MK.lat, MK.lng, 'UmmAlQura', now, 'Asia/Riyadh');
      // Beklenen: Mekke'nin takviminde yatsı geçtiyse yarın, geçmediyse bugün
      const mk = civilDay(now, 'Asia/Riyadh');
      const isha = prayerTimes(MK.lat, MK.lng, 'UmmAlQura', new Date(Number(mk.slice(0, 4)), Number(mk.slice(5, 7)) - 1, Number(mk.slice(8)), 12)).isha;
      if (!(wait > 0 && wait < 11) || n.prev > now || s2.tomorrow !== isha <= now || !(s2.t.isha > now)) far.push(`${tz} ${h}:30Z`);
      const st = dayStart(new Date(Number(mk.slice(0, 4)), Number(mk.slice(5, 7)) - 1, Number(mk.slice(8))), 'Asia/Riyadh');
      if (!(st <= now.getTime() && now.getTime() - st < 864e5) || fmtTime(new Date(st), 'Asia/Riyadh') !== '00:00') far.push(`${tz} gün başı ${h}`);
    }
  }
  // Yaz saati geçiş günü (Berlin, 28.03.2027): gece yarısı kaymaz
  if (fmtTime(new Date(dayStart(new Date(2027, 2, 28), 'Europe/Berlin')), 'Europe/Berlin') !== '00:00' || fmtTime(new Date(dayStart(new Date(2027, 2, 29), 'Europe/Berlin')), 'Europe/Berlin') !== '00:00') far.push('yaz saati');
  // Uygulama açıkken telefonun dilimi değişmiş: saat tutmuyorsa yeniden açılır, aynı saatli dilimde (İstanbul, Riyad) açılmaz
  const noon = new Date(Date.UTC(2026, 11, 29, 9));
  const stale = (app: string, phone: string) => { process.env.TZ = app; return clockStale(noon, phone); };
  ok(stale('Europe/Berlin', 'Asia/Riyadh') && stale('Asia/Tokyo', 'America/Los_Angeles') && !stale('Europe/Istanbul', 'Asia/Riyadh') && !stale('Europe/Berlin', 'Europe/Berlin') && !stale('Europe/Berlin', ''),
    'vakit: açık uygulama yolculukta eskiyen saatini fark eder; Türkiye ile Suudi Arabistan arasında yeniden açılmaz');
  if (home === undefined) delete process.env.TZ; else process.env.TZ = home;
  ok(far.length === 0, `vakit: telefon hangi saat diliminde olursa olsun Mekke’nin sıradaki vakti ve günü doğru${far.length ? ` (yanlış: ${far.slice(0, 4).join(', ')})` : ''}`);
}
function d0() { return new Date(2026, 11, 1, 12); }

// ── 0.30.0: iPhone için vakit takvimi (abone olunan .ics) ──
{
  const from = new Date(2027, 1, 1, 12);
  const feeds = FEED_PLACES.flatMap((p) => (['tr', 'en', 'ar'] as const).map((l) => ({ p, l, s: prayerFeed(p, l, from, 60) })));
  const field = (s: string, name: string) => [...s.matchAll(new RegExp(`^${name}:(.*)\r$`, 'gm'))].map((m) => m[1]);
  const stamp = (d: Date) => `${d.toISOString().slice(0, 19).replace(/[-:]/g, '')}Z`;
  ok(feeds.every(({ s }) => s.endsWith('END:VCALENDAR\r\n') && !/[^\r]\n/.test(s) && s.split('\r\n').every((x) => new TextEncoder().encode(x).length <= 75)
    && ['VEVENT', 'VALARM'].every((k) => s.split(`BEGIN:${k}`).length === 301 && s.split(`END:${k}`).length === 301)
    && new Set(field(s, 'UID')).size === 300 && field(s, 'DTSTART').every((x, i) => x < field(s, 'DTEND')[i]) && !/undefined|NaN/.test(s)), 'takvim: dosya kurallara uygun, 60 günde 300 vakit, hepsi uyarılı');
  const t = [0, 1, 2, 3, 4].map((i) => prayerTimes(24.4672, 39.6111, 'UmmAlQura', new Date(2027, 1, 1 + i, 12)));
  const med = feeds.find((f) => f.p === 'madinah' && f.l === 'tr')!.s;
  const want = t.flatMap((x) => [x.fajr, x.dhuhr, x.asr, x.maghrib, x.isha].map(stamp));
  ok(want.every((x, i) => field(med, 'DTSTART')[i] === x), 'takvim: saatler ekrandaki vakitlerle aynı');
  const names = (l: string) => field(feeds.find((f) => f.p === 'makkah' && f.l === l)!.s, 'SUMMARY').slice(0, 25);
  ok(names('tr')[0] === 'Sabah ezanı · Mekke' && names('tr')[21] === 'Cuma ezanı · Mekke' && names('en')[21] === 'Jumu‘ah adhan · Makkah' && names('ar').every((x) => !/[a-z]/i.test(x)), 'takvim: adlar üç dilde, cuma günü öğlenin adı Cuma');
}

// ── 0.28.0: mübarek günlerin takvimi ve hatırlatmalar ──
{
  const up = upcomingSpecials(new Date(2027, 0, 1, 9), 9);
  const got = up.map((u) => `${u.s.name.tr} ${u.date.getDate()}.${u.date.getMonth() + 1}`);
  ok(got.join('|') === 'Mîrac Kandili 4.1|Berat Kandili 22.1|Ramazan Başlangıcı 8.2|Kadir Gecesi 5.3|Ramazan Bayramı 9.3|Arefe Günü 15.5|Kurban Bayramı 16.5|Hicrî Yılbaşı 6.6|Âşûrâ Günü 15.6',
    `mübarek günler: 2027 tarihleri Diyanet takvimiyle aynı (${got.join(', ')})`);
  const tf = (day: Date) => prayerTimes(41.0369, 28.985, 'Turkey', day);
  const at = (lat: number, lng: number, day: Date) => prayerTimes(lat, lng, 'UmmAlQura', day);
  const plan = planNotifications(tf, new Date(2026, 11, 28, 9), { ...DEFAULT_NOTIF, enabled: true }, { days: 14, max: 220 });
  const fri = plan.find((p) => p.prayer === 'dhuhr' && p.kind === 'at' && p.prayerAt.getDay() === 5)!;
  const thu = plan.find((p) => p.prayer === 'dhuhr' && p.kind === 'at' && p.prayerAt.getDay() === 4)!;
  ok(notifText(fri, 'tr', '13:10', 0).title === 'Cuma ezanı vakti' && notifText(fri, 'ar', '13:10', 0).title === 'حان وقت أذان الجمعة' && notifText(thu, 'tr', '13:10', 0).title === 'Öğle ezanı vakti', 'bildirim: cuma günü öğlenin adı Cuma');
  ok(ownChannelId('file:///data/user/0/app/files/adhan/ezan-1735467890.mp3') === `${OWN_CHANNEL}ezan-1735467890-mp3` && SOUNDS.every((s) => !channelId(s.id).startsWith(OWN_CHANNEL))
    && readFileSync('modules/mataf-adhan/android/src/main/java/app/mataf/adhan/MatafAdhanModule.kt', 'utf8').includes(`OWN_CHANNEL = "${OWN_CHANNEL}"`), 'ezan kaydı: her kaydın kanalı ayrı, yerel kod aynı ön eki arar');
  const rn = renewReminder(plan, 'tr')!;
  const last = plan.at(-1)!.at;
  ok(!!rn && rn.at < last && last.getTime() - rn.at.getTime() < 12 * 36e5 && rn.at.getHours() >= 8 && rn.at.getHours() <= 21 && renewReminder([], 'tr') === null, `bildirim: plan bitmeden gündüz bir hatırlatma (${rn.at.toString().slice(0, 21)})`);
  const all = (['tr', 'en', 'ar'] as const).map((lang) => planExtras({ now: new Date(2027, 1, 1, 9), days: 40, lang, special: true, hajj: false, timesFor: tf, timesAt: at }));
  const noted = all.map((x) => x.filter((e) => /Ümmü’l-Kurâ|Umm al-Qura|أم القرى/.test(e.body)).length);
  ok(noted.every((n) => n === 2) && all.every((x) => x.every((e) => !e.title.includes('{') && !e.body.includes('{'))), `bildirim: Ramazan ve bayram hatırlatması tarihin bir gün oynayabileceğini söyler (${noted.join('/')})`);
}

// ── 0.28.0: üç dilin tamlığı (rehberler, dualar, kaynaklar) ──
{
  type ML = { tr: string; en: string; ar: string };
  const found: [string, ML][] = [];
  /** Verinin içindeki bütün {tr,en,ar} üçlüleri */
  const walk = (name: string, v: unknown) => {
    if (!v || typeof v !== 'object') return;
    const o = v as Record<string, unknown>;
    if (typeof o.tr === 'string' && typeof o.en === 'string' && typeof o.ar === 'string') { found.push([name, o as ML]); return; }
    for (const [k, x] of Object.entries(o)) walk(`${name}.${k}`, x);
  };
  const data = { UMRE_STEPS, IHRAM_RULES, RULES_NOTE, SPECIAL_CASES, HAC_STEPS, HAC_TYPES, HAC_PILLARS, HAC_NOTE, ZONES, AFTER, PREP, COUNT_NOTE, FREE_NOTE, NIYET_NOTE, TAWAF_TYPES, ACCESS_CARDS, ACCESS_NOTE, CHECKLIST, SAJDAH_NOTE, TAJWEED_RULES, OTHER_RULES, NUZUL_EPISODES, RAWDAH, SOURCES, SERVICES, MODES, HHR_STATIONS, BUKHARI_BOOKS, LANDMARKS, RECITERS, GATES, DESTINATIONS, MAKKAH_VISITS, IHRAM_PLACES, AGAIN_POINTS, TRIP_POINTS, AGAIN_LINKS, MADINAH_MOSQUE, MADINAH_FACTS, MADINAH_VISITS };
  for (const [k, v] of Object.entries(data)) walk(k, v);
  const NAMES = /MATAF|Charm|Cadson Demak|SIL Open Font License|GPS|PDF|Word|sunnah\.com|OpenStreetMap|OpenFreeMap|OpenMapTiles|Photon|OSRM|Transitous|alquran\.cloud|Tanzil|spa5k\/tafsir_api|fawazahmed0\/hadith-api|Wikimedia Commons|Wikidata|CC0|Nusuk|Uber|Careem|Wi-?Fi|SIM|eSIM|WhatsApp|SOS|USB/g;
  const latin = found.filter(([, m]) => /[A-Za-zğışçöüĞİŞÇÖÜ]/.test(m.ar.replace(NAMES, ''))).map(([k, m]) => `${k}: ${m.ar.slice(0, 40)}`);
  // Duanın anlamı Arapçada boştur: metnin kendisi Arapça
  const empty = found.filter(([k, m]) => !m.tr.trim() || !m.en.trim() || (!m.ar.trim() && !k.endsWith('.mean'))).map(([k]) => k);
  const east = found.filter(([, m]) => /[٠-٩۰-۹]/.test(m.ar)).map(([k]) => k);
  // Tecvid ve secde notu Arap harfini ve işaretini gösterir
  const wrong = found.filter(([k, m]) => /[\u0600-\u06FF]/.test(m.tr + m.en) && !/^(TAJWEED|OTHER|SAJDAH)/.test(k)).map(([k]) => k);
  const turkish = found.filter(([k, m]) => /[ğışŞİĞ]/.test(m.en) && !/LANDMARKS|HHR/.test(k)).map(([k, m]) => `${k}: ${m.en.slice(0, 40)}`);
  ok(found.length > 900 && !empty.length, `üç dil: ${found.length} yazının üç dili de dolu${empty.length ? ` (boş: ${empty.slice(0, 4).join(', ')})` : ''}`);
  ok(!latin.length, `üç dil: Arapça yazılarda Latin harfli söz yok${latin.length ? ` (${latin.length}: ${latin.slice(0, 6).join(' | ')})` : ''}`);
  ok(!east.length, `üç dil: Arapça arayüzde rakamlar Batı rakamı${east.length ? ` (${east.slice(0, 5).join(', ')})` : ''}`);
  ok(!wrong.length && !turkish.length, `üç dil: Türkçe ve İngilizce yazıya başka dil karışmamış${wrong.length + turkish.length ? ` (${[...wrong, ...turkish].slice(0, 6).join(' | ')})` : ''}`);

  const refs = [...DUA_LIB.flatMap((c) => c.items.map((d) => ('ref' in d ? d.ref : ''))), ...TAWAF_DHIKR.map((d) => d.ref), TESRIK_TEKBIR.ref, CEMRE_TEKBIR.ref, MESAR_AYAH.ref, AREFE_DUA.ref, TESBIHAT_REF,
    ...Object.values(ZONES).flatMap((z) => [z.ref ?? '', z.dua?.ref ?? '']), ...AFTER.map((a) => a.dua?.ref ?? ''), FUNERAL_DUA.ref, ...HAC_STEPS.flatMap((x) => x.src), ...HAC_SOURCES.map((x) => (typeof x === 'string' ? x : Object.values(x).filter((y) => typeof y === 'string' && !/^https?:/.test(y)).join(' ')))].filter((x) => typeof x === 'string' && x);
  const badEn = [...new Set(refs.map((x) => refText(x, 'en')).filter((x) => /[ğışçöĞİŞÇÖâîûÂÎÛ]/.test(x)))];
  const badAr = [...new Set(refs.map((x) => refText(x, 'ar')).filter((x) => /[A-Za-zğışçöüâîû]/.test(x.replace(NAMES, ''))))];
  ok(refs.length > 80 && !badEn.length && !badAr.length, `kaynak adları: ${new Set(refs).size} kaynak İngilizce ve Arapça da yazılır${badEn.length + badAr.length ? ` (kalan: ${[...badEn, ...badAr].slice(0, 6).join(' | ')})` : ''}`);
  ok(refText('Buhârî, 1751; Müslim, 1218', 'ar') === 'البخاري، 1751؛ مسلم، 1218' && refText('Buhârî, 1751', 'tr') === 'Buhârî, 1751', 'kaynak adları: Arapçada Arapça noktalama');
}

// ── 0.28.0: Kur'an listesi, kâriler, Buhârî bölümleri ──
{
  ok([SURAH_TR, SURAH_EN, SURAH_AR].every((l) => l.length === 114 && new Set(l).size === 114) && SURAH_AR.every((n) => /^[\u0621-\u064A\s]+$/.test(n)), 'sûre adları: üç dilde 114 ad, Arapçalar harekesiz');
  const med = NUZUL_ORDER.slice(MECCAN_COUNT);
  ok(med.length === 28 && med.every(isMedinan) && Array.from({ length: 114 }, (_, i) => i + 1).filter(isMedinan).length === 28, 'sûre adları: indiği yer nüzul sırasıyla tutarlı (28 Medenî)');
  ok(surahName(18, 'tr') === 'Kehf' && surahName(18, 'ar') === 'الكهف' && surahName(0, 'tr') === '', 'sûre adları: numaradan ad');
  const names = [SURAH_TR, SURAH_EN, SURAH_AR];
  const q = (x: string) => JSON.stringify(parseQuranQuery(x, names));
  ok(q('البقرة ٢٥٥') === q('2:255') && q('سورة الكهف') === '{"kind":"ayah","s":18,"a":1}' && q('٢:٢٥٥') === q('2:255') && q('ج ١٥') === '{"kind":"juz","j":15}' && q('ص ٣٠٠') === '{"kind":"page","p":300}' && q('ص') === '{"kind":"ayah","s":38,"a":1}',
    'arama: Arapça ad, Arap rakamı, cüz (ج) ve sayfa (ص)');
  ok(RECITERS.every((r) => r.id.startsWith('ar.') && r.name.tr && r.name.en && /^[\u0600-\u06FF\s()]+$/.test(r.name.ar)), `kâriler: ${RECITERS.length} ad üç dilde`);
  ok(ayahAudioUrl(262, 'ar.abdulbasitmurattal').includes('/64/') && ayahAudioUrl(1).endsWith('/128/ar.alafasy/1.mp3'), 'kâriler: 128 kbps kaydı olmayanlarda 64 istenir');
  ok(BUKHARI_BOOKS.length === 97 && BUKHARI_BOOKS.every((b, i) => b.no === i + 1), 'Buhârî: 97 bölüm sırayla');
  ok(githubFile('a/b', '1', 'c.json').join('|') === 'https://cdn.jsdelivr.net/gh/a/b@1/c.json|https://raw.githubusercontent.com/a/b/1/c.json', 'açık veri: jsDelivr açılmazsa GitHub');
}

// ── 0.28.0: kapı durumu, hizmet noktaları, arama, hastaneler ──
{
  ok(shownStatus(undefined) === 'unknown' && shownStatus(summarize([], 'g')) === 'unknown' && shownStatus(summarize([r('g', 'closed', 'off', 5, true)], 'g')) === 'closed', 'kapı: bilgi yoksa "Bilgi yok", "Açık" değil');
  ok(summarize([r('g', 'closed', 'a', 30), r('g', 'open', 'a', 5), r('g', 'closed', 'b', 30), r('g', 'closed', 'c', 30)], 'g').source === 'default', 'kapı: kişinin yalnız son bildirimi sayılır ("açıldı" diyen artık "kapalı"yı desteklemez)');
  ok(summarize([r('g', 'closed', 'ben', 5)], 'g', now, 1).status === 'closed', 'kapı: sunucu yokken kendi bildirimi yeter');
  const g1 = GATES.find((g) => g.city === 'makkah' && g.no === '1')!;
  ok(/\(1\)$/.test(gateLabel(g1, 'tr')) && /\(1\)$/.test(gateLabel(g1, 'ar')) && GATES.every((g) => /\d/.test(gateLabel(g, 'en'))), `kapı: adında numara yoksa yanına yazılır (${gateLabel(g1, 'tr')})`);

  const kinds = (c: string) => new Set(SERVICES.filter((x) => x.city === c).map((x) => x.kind));
  ok(SERVICES.length > 100 && SERVICES.every((x) => Math.hypot(...x.pos) < 1500) && kinds('makkah').has('wc') && kinds('madinah').has('zamzam'), `hizmet noktaları: OSM'den ${SERVICES.length} nokta, hepsi mescidin çevresinde`);
  const dn = (d: { id: string }) => ({ name: d.id, detail: '' });
  const find = (city: 'makkah' | 'madinah', text: string, lang: 'tr' | 'ar' = 'tr') => findPlaces(city, lang, text, null, null, dn);
  ok(find('makkah', '79')[0]?.gate?.no === '79' && !!find('makkah', 'king fahd')[0]?.gate && !!find('makkah', 'باب الملك فهد', 'ar')[0]?.gate && find('madinah', 'zemzem').some((x) => x.cat === 'zamzam') && find('makkah', 'kâbe').some((x) => x.cat === 'dest'),
    'arama: kapı numarası, üç dilde kapı adı, zemzem, Kâbe');
  ok(!catsOf('makkah').includes('zamzam') && catsOf('madinah').includes('zamzam') && find('makkah', 'olmayan bir yer').length === 0, 'arama: kaydı olmayan bölüm gösterilmez');
  const near = findPlaces('makkah', 'tr', '', 'wc', [0, 0], dn);
  ok(near.length > 5 && near.every((x, i) => i === 0 || x.m >= near[i - 1].m), 'arama: yakından uzağa');

  const haram = { lat: 21.4225, lng: 39.8262 };
  const sv = savedHospitals(haram, 'tr', false);
  ok(sv.length >= 2 && sv.every((h, i) => h.name && /[\u0600-\u06FF]/.test(h.local) && (i === 0 || h.d >= sv[i - 1].d)) && savedHospitals(haram, 'tr', true).length > sv.length && savedHospitals({ lat: 41, lng: 29 }, 'tr', true).length === 0,
    `acil: internetsiz ${sv.length} sağlık noktası (hac günlerinde ${savedHospitals(haram, 'tr', true).length}); Mekke'de değilken boş`);
  const pl = (id: string, name: string, lat: number, lng: number) => ({ id, name, sub: '', lat, lng });
  const mg = mergeHospitals(haram, 'tr', [pl('a', sv[0].local, sv[0].lat, sv[0].lng), pl('b', 'مستشفى النور', 21.39, 39.85)], [pl('b', 'Al Noor Hospital', 21.39, 39.85)], sv, 10);
  ok(mg.length === sv.length + 1 && mg.some((h) => h.name === 'Al Noor Hospital' && h.local === 'مستشفى النور') && mergeHospitals(haram, 'ar', [pl('b', 'مستشفى النور', 21.39, 39.85)], [pl('b', 'Al Noor Hospital', 21.39, 39.85)], []).at(0)?.name === 'مستشفى النور',
    'acil: aynı hastane iki kez yazılmaz; ad okunur harfle, şoföre Arapça');

  // Ülke konumdan: [enlem, boylam, beklenen]; telefonun saati İstanbul'da kalmış olsa da Mekke Suudi Arabistan'dır
  const spots: Record<string, [number, number, string]> = {
    Mekke: [21.4225, 39.8262, 'sa'], Medine: [24.4672, 39.6111, 'sa'], 'Cidde sahili': [21.6, 39.1, 'sa'], 'Cidde Havalimanı': [21.68, 39.156, 'sa'], Riyad: [24.71, 46.67, 'sa'],
    Dammam: [26.43, 50.1, 'sa'], Tebük: [28.38, 36.57, 'sa'], Cizan: [16.89, 42.55, 'sa'], Arar: [30.98, 41.02, 'sa'], Yenbu: [24.09, 38.06, 'sa'],
    İstanbul: [41.01, 28.98, 'tr'], Ankara: [39.93, 32.86, 'tr'], Hatay: [36.2, 36.16, 'tr'], Edirne: [41.68, 26.56, 'tr'], Van: [38.5, 43.38, 'tr'], İzmir: [38.42, 27.14, 'tr'],
    Berlin: [52.52, 13.4, 'other'], Dubai: [25.2, 55.27, 'other'], Doha: [25.29, 51.53, 'other'], Kuveyt: [29.37, 47.98, 'other'], Manama: [26.22, 50.58, 'other'],
    Amman: [31.95, 35.93, 'other'], Akabe: [29.53, 35, 'other'], Kahire: [30.04, 31.24, 'other'], "San'a": [15.35, 44.2, 'other'], Bağdat: [33.31, 44.37, 'other'],
  };
  const wrong = Object.entries(spots).filter(([, [lat, lng, c]]) => countryAt({ lat, lng }, 'Europe/Istanbul') !== c).map(([n]) => n);
  ok(!wrong.length, `acil: numaraların ülkesi konumdan (${Object.keys(spots).length} şehir)${wrong.length ? ` — yanlış: ${wrong.join(', ')}` : ''}`);
  const ist = { lat: 41.02, lng: 29.01 };
  ok(placeStillHere({ ...ist, zone: 'Europe/Istanbul' }, 'Europe/Istanbul') && !placeStillHere({ ...ist, zone: 'Europe/Istanbul' }, 'Asia/Riyadh') && placeStillHere(ist, 'Europe/Istanbul') && !placeStillHere(ist, 'Asia/Riyadh') &&
    placeStillHere({ lat: 52.5, lng: 13.4 }, 'Europe/Berlin') && placeStillHere({ lat: 41.67, lng: 26.56 }, 'Europe/Athens') && placeStillHere(ist, ''), 'kayıtlı konum: telefon başka saat dilimine geçince sayılmaz (konum izni kapalı umreci evindeki ezanı duymasın)');
  ok(countryAt(null, 'Europe/Istanbul') === 'tr' && countryAt(null, 'Asia/Riyadh') === 'sa' && countryAt(null, 'Europe/Berlin') === 'other' && countryAt({ lat: 36.2, lng: 37.16 }, 'Asia/Damascus') === 'other',
    'acil: konum yoksa telefonun saat dilimi; komşu ülkenin saatinde Türkiye denmez');
}

// ── 0.28.0: konum akışı, yedek ──
{
  ok(feedSource(null, false, 0) === 'wait' && feedSource(10, true, 0) === 'gps' && feedSource(10, false, 400) === 'away' && feedSource(300, false, 120) === 'weak' && feedSource(300, false, 5000) === 'away', 'tavaf: konum yok, iyi, uzakta ve kaba ölçüm ayrılır');
  const beyond: [number, number] = [MARWA[0] + ((MARWA[0] - SAFA[0]) / MASA_LENGTH) * 30, MARWA[1] + ((MARWA[1] - SAFA[1]) / MASA_LENGTH) * 30];
  ok(masaDistance(pointOnMasa(200)) < 0.01 && Math.abs(masaDistance(beyond) - 30) < 0.01, "sa'y: Mes'a'ya uzaklık (içinde 0, Merve'nin 30 m ötesinde 30)");
  // Ekran kapalıyken sayan hizmet kendiliğinden ne zaman kapanır (steady.android.ts)
  const T0 = 1e12;
  const min = 60e3;
  const over = (c: { awaySince?: number; endBy?: number }, now: number) => steadyOver({ since: T0, awaySince: 0, endBy: 0, ...c }, now);
  ok(!over({}, T0 + 239 * min) && over({}, T0 + 240 * min), 'ekran kapalı sayım: en çok 4 saat sürer');
  ok(!over({ awaySince: T0 + 10 * min }, T0 + 24 * min) && over({ awaySince: T0 + 10 * min }, T0 + 25 * min), 'ekran kapalı sayım: sayaç yerinden 15 dakika uzak kalınca kapanır');
  ok(!over({ endBy: T0 + 5 * min }, T0 + 4 * min) && over({ endBy: T0 + 5 * min }, T0 + 5 * min), 'ekran kapalı sayım: bitince son sözler için verilen süre dolunca kapanır');
  const kept = JSON.parse(forThisPhone('adhan:prefs', JSON.stringify({ enabled: true, lat: 41, lng: 29, adhanUri: 'file:///x.mp3', adhanName: 'x' }))) as Record<string, unknown>;
  ok(kept.enabled === true && kept.adhanUri === '' && !('lat' in kept) && forThisPhone('zikir:log', 'x') === 'x' && forThisPhone('adhan:prefs', '{bozuk') === '{bozuk', 'yedek: başka telefonda olmayan ezan dosyası ve eski konum geri yüklenmez');
  ok(['place:last', 'errors:log', 'update:seen', 'widget:logCtx', 'offline:index', 'say:session', 'adhan:blockedHint'].every(SKIP) && !SKIP('prayer:place') && !SKIP('prayer:log') && !SKIP('mataf.hotel.makkah'), 'yedek: telefona özel kayıtlar yedeğe girmez, kişisel kayıtlar girer');
}

// ── 0.28.0: İngilizce arayüzde dua okunuşu ──
{
  ok(reading('Rabbenâ âtinâ fi’d-dünyâ haseneten ve fi’l-âhirati haseneten', 'en') === 'Rabbana atina fi’d-dunya hasanatan wa fi’l-ahirati hasanatan' && reading('Eûzü billâhi mine’ş-şeytâni’r-racîm', 'en') === 'Auzu billahi mina’sh-shaytani’r-rajim', 'okunuş: İngilizce arayüzde İngilizce yazımla');
  ok(reading('Bismillâh (3 kez)', 'en') === 'Bismillah (3 times)' && reading('Hapşıran: El-hamdü lillâh · Duyan: Yerhamükallâh', 'en') === 'One who sneezes: Al-hamdu lillah · One who hears: Yarhamukallah', 'okunuş: içindeki Türkçe açıklama çevrilir, harfleri değiştirilmez');
  ok(reading('Bismillâh', 'tr') === 'Bismillâh' && reading('Bismillâh', 'ar') === '' && reading(undefined, 'en') === '', 'okunuş: Türkçede olduğu gibi, Arapçada gösterilmez');
  const latin = allTextDuas().map((x) => reading(x.d.tr, 'en')).filter(Boolean);
  ok(latin.length > 40 && latin.every((x) => /^[A-Za-z0-9 ’‘,.;:·()—-]+$/.test(x)) && !latin.some((x) => /\b(kez|kaz)\b/.test(x)), `okunuş: ${latin.length} duanın İngilizce yazımında Türkçe harf kalmaz`);
  ok(cleanTafsir('the Messenger of Allah\nﷺ\nsaid,<br/>x&nbsp;y') === 'the Messenger of Allah ﷺ said,\nx y', 'tefsir: tek başına satıra düşen ﷺ cümlesine döner');
}

// ── 0.28.0: Kur'an dinleme sırası, aynı anda tek ses ──
{
  const run = (mode: ReciteMode, repeat: number, total: number, max = 20) => {
    const out: string[] = [];
    for (let x: ReciteTrack | null = trackAt(0, mode); x && out.length < max; x = nextTrack(x, { mode, repeat, total })) out.push(`${x.idx + 1}${x.phase === 'ar' ? 'a' : 'm'}`);
    return out.join(' ');
  };
  ok(run('ar', 1, 3) === '1a 2a 3a' && run('meal', 1, 2) === '1m 2m' && run('ar+meal', 1, 2) === '1a 1m 2a 2m', 'dinleme: âyetler sırayla, seçiliyse her âyetin ardından meali; sûre bitince durur');
  ok(run('ar', 3, 2) === '1a 1a 1a 2a 2a 2a' && run('ar+meal', 2, 1) === '1a 1m 1a 1m' && run('ar', 0, 7, 5) === '1a 1a 1a 1a 1a', 'dinleme: ezber tekrarı mealiyle birlikte sayılır, "sürekli" aynı âyette kalır');
  const paused: string[] = [];
  const src = (name: string) => ({ pause: () => { paused.push(name); } });
  const [quran, dua, adhan] = [src('kur\'an'), src('dua'), { pause: () => { throw new Error('çalar kapanmış'); } }];
  takeSound(quran); takeSound(quran); takeSound(dua); takeSound(adhan); takeSound(quran);
  ok(paused.join() === "kur'an,dua", 'ses: yeni ses başlayınca çalan durur; aynı çalar kendini durdurmaz, kapanmış çalar hata vermez');
}

// ── 0.28.0: telefonun verdiği adres, çizim metinleri ──
{
  const ab = { name: '4256', street: 'King Abdul Aziz - 38 Road', streetNumber: '4256', district: 'Al Haram', city: 'Makkah', country: 'Saudi Arabia' };
  ok(addressLine(ab) === 'King Abdul Aziz - 38 Road 4256, Al Haram, Makkah, Saudi Arabia' && addressLine({ ...ab, name: '4256 King Abdul Aziz - 38 Road' }) === addressLine(ab), 'adres: kapı numarası iki kez yazılmaz');
  ok(addressLine({ name: 'CRFG+5FQ', city: 'Makkah', district: 'Makkah', country: 'Saudi Arabia' }) === 'Makkah, Saudi Arabia' && addressLine({ name: 'Süleymaniye Camii', street: 'Prof. Sıddık Sami Onar Cd.', streetNumber: '1', city: 'İstanbul' }) === 'Süleymaniye Camii, Prof. Sıddık Sami Onar Cd. 1, İstanbul' && addressLine({}) === '', 'adres: artı kodu yazılmaz, yerin adı kalır');
}

// ── 0.29.0: kalem çizimi ──
{
  // Yoldaki bütün noktalar (denetim noktaları dahil; yalnız büyük harfli M, L, Q, Z üretilir)
  const pts = (d: string) => parsePath(d).flatMap(({ a }) => Array.from({ length: a.length / 2 }, (_, i) => [a[i * 2], a[i * 2 + 1]]));
  const boxes = [[320, 48, 24], [88, 44, 22], [44, 44, 22], [30, 30, 15], [358, 620, 18], [120, 14, 7], [12, 12, 6]];
  const out: string[] = [];
  for (const [w, h, r] of boxes) for (let seed = 1; seed <= 40; seed++) {
    for (const [name, d, pad] of [['çerçeve', framePath(w, h, r, seed), 1], ['halka', ringPath(w, h, seed), 2.5], ['leke', markPath(w, h, seed), 1], ['boya', washPath(w, h, r, seed), 1]] as const) {
      const p = pts(d);
      if (p.length < 6 || !/^M[^M]*Z$/.test(d) || p.some(([x, y]) => !Number.isFinite(x) || !Number.isFinite(y) || x < -pad || y < -pad || x > w + pad || y > h + pad)) out.push(`${name} ${w}×${h} #${seed}`);
    }
  }
  ok(!out.length, `kalem: çerçeve, halka, leke ve boya kapalı ve kutunun içinde (${boxes.length * 40 * 4} şekil)${out.length ? `: ${out.slice(0, 5).join(', ')}` : ''}`);
  ok(framePath(200, 60, 18, 7) === framePath(200, 60, 18, 7) && framePath(200, 60, 18, 7) !== framePath(200, 60, 18, 8) && hash('Kıble') === hash('Kıble') && hash('a') !== hash('b'), 'kalem: aynı tohum aynı çizgi, ekran yenilenince çizgi oynamaz');
  ok(LINES.length === 4 && LINES.every((d) => pts(d).every(([x, y]) => x >= -2 && x <= 302 && y >= 0 && y <= 4)) && [TICK, CROSS].every((d) => pts(d).every(([x, y]) => x >= 0 && x <= 24 && y >= 0 && y <= 24)), 'kalem: ayırıcı çizgi, tik ve çarpı kendi kutusunda');
  ok(inkStroke([[0, 0]], 2) === '' && inkStroke([[0, 0], [40, 0]], 2, 3).startsWith('M'), 'kalem: tek noktadan çizgi çıkmaz');
  const arc = parsePath('M4 20a2 2 0 0 0 1.7 3h17').map((x) => x.c + x.a.join(' ')).join('|');
  ok(arc === 'M4 20|a2 2 0 0 0 1.7 3|h17' && parsePath('M1-2L.5.5').length === 2, 'kalem: sıkışık yazılmış SVG yolu okunur');
  // Bütün simgeler: titreyen yol asıl çizginin yakınında kalır
  const icons = [...readFileSync('src/components/Icon.tsx', 'utf8').matchAll(/'([Mm][\d.\s,a-zA-Z-]+)'/g)].map((m) => m[1]);
  const far = icons.filter((d) => {
    const a = samplePath(d, 0.5).flatMap((s) => s.pts), b = samplePath(roughPath(d, 0.32, hash(d)), 0.5).flatMap((s) => s.pts);
    return !b.length || b.some(([x, y]) => Math.min(...a.map(([u, v]) => Math.hypot(u - x, v - y))) > 0.9);
  });
  ok(icons.length > 60 && !far.length, `kalem: ${icons.length} simge yolu çizilir, biçimi bozulmaz${far.length ? ` (${far.slice(0, 3).join(' | ')})` : ''}`);

  // Başlık hattı: yüklenmeden kalın sistem yazısı, yüklenince yapay kalınlaştırma yok
  const before = headFont();
  applyHeadFont(null);
  const plain = hs(18);
  applyHeadFont({ family: 'MatafKalem', k: 1.2, lh: 1.4 });
  const pen = hs(18);
  applyHeadFont(before);
  ok(plain.fontWeight === '700' && !('fontFamily' in plain) && pen.fontWeight === '400' && 'fontFamily' in pen && pen.fontSize > plain.fontSize && pen.lineHeight >= pen.fontSize * 1.35, 'başlık hattı: yüklenene dek sistem yazısı, sonra kalem yazısı');

  // Çizimi olan yapı öne geçer; çizim yoksa yine yakındaki yapı
  const fatih = { lat: 41.0186, lng: 28.9497 }, only = (id: string) => id === 'suleymaniye';
  ok(Array.from({ length: 8 }, (_, i) => landmarkFor(fatih, new Date(2026, 11, 1 + i), false, only).id).every((id) => id === 'suleymaniye')
    && landmarkFor(fatih, new Date(2026, 11, 1), false, () => false).id === landmarkFor(fatih, new Date(2026, 11, 1)).id, 'ana sayfa çizimi: çizimi olan yakın yapı seçilir, yoksa yakındaki yapı');
  ok(Array.from({ length: 12 }, (_, i) => new Date(2026, 11, 1 + i)).every((d) => landmarkFor(fatih, d, true, (id) => id in DRAWN_FROM).id === landmarkFor(fatih, d, false, (id) => id in DRAWN_FROM).id),
    'ana sayfa çizimi: gece de aynı yapı (her çizimin gecesi var)');
  const drawnIds = Object.keys(DRAWN_FROM);
  ok(drawnIds.length === LANDMARKS.length && LANDMARKS.every((l) => l.id in DRAWN_FROM), `ana sayfa çizimi: ${drawnIds.length} yapının hepsinin çizimi var`);
  const assets = readFileSync('src/data/landmarkAssets.ts', 'utf8');
  ok(drawnIds.every((id) => ['d', 'n', 'cizgi'].every((k) => existsSync(`assets/cizim/${id}-${k}.webp`) && assets.includes(`assets/cizim/${id}-${k}.webp'`))), 'ana sayfa çizimi: her çizimin gündüzü, gecesi ve çizgileri pakette');
  const sources = LANDMARKS.map(drawingSource).filter((x) => !!x);
  ok(sources.every((x) => /^(CC BY(-SA)? [234]\.0|CC0|Public domain)$/.test(x.license) && (x.licenseUrl.startsWith('http') || x.license === 'Public domain') && !!x.artist && /^https:\/\/(commons\.wikimedia\.org\/wiki\/File:.+|www\.flickr\.com\/photos\/.+)/.test(sourcePage(x))),
    'ana sayfa çizimi: her kaynağın çekeni, serbest lisansı ve sayfası yazılı');
  ok(LANDMARKS.every((l) => (['tr', 'en', 'ar'] as const).every((g) => !!drawingLine(l, g))) && LANDMARKS.filter((l) => !drawingSource(l)).map((l) => l.id).join() === 'selimiye' && drawingLine(LANDMARKS.find((l) => l.id === 'selimiye')!, 'tr')!.includes('ölçülerinden'),
    'ana sayfa çizimi: her çizimin altında kaynağı yazar; kendi modelimizden çizilen (Edirne Selimiye) bunu söyler');
  const kb = LANDMARKS.find((l) => l.id === 'kuba')!.day;
  ok((['tr', 'en', 'ar'] as const).every((l) => drawingCredit(kb, l).includes(kb.artist) && drawingCredit(kb, l).includes(kb.license)), 'ana sayfa çizimi: altında fotoğrafı çeken ve lisans yazar');

  // Kaynağın web sayfasından kalan düğme yazısı hadis metnine karışmaz
  ok(cleanHadith('Ameller niyetlere göredir. İZAHI İÇİN BURAYA TIKLA') === 'Ameller niyetlere göredir.' && cleanHadith('Bu hadisin izahı için bk. 54') === 'Bu hadisin izahı için bk. 54', 'hadis: web sayfasından kalan "buraya tıkla" yazısı çıkarılır');
}

// ── 0.30.0: harita işine göre paletten boyanır ──
{
  // İki stilin gerçek katman adları (OpenFreeMap "liberty" ve "dark"): adı boyanın tanımadığı bir işe düşen katman kalmasın
  const FILL = 'landuse_residential:landuse landcover_wood:landcover landcover_grass:landcover landcover_ice:landcover landcover_wetland:landcover landuse_pitch:landuse landuse_cemetery:landuse landuse_hospital:landuse water:water landcover_sand:landcover aeroway_fill:aeroway road_area_pattern:transportation building:building landcover_glacier:landcover landuse_park:landuse road_area_pier:transportation';
  const LINE = 'waterway_river:waterway aeroway_runway:aeroway tunnel_motorway_casing:transportation tunnel_minor:transportation road_minor_casing:transportation road_trunk_primary_casing:transportation road_motorway:transportation road_secondary_tertiary:transportation road_path_pedestrian:transportation road_service_track:transportation road_major_rail:transportation bridge_street:transportation boundary_3:boundary road_pier:transportation highway_path:transportation highway_minor:transportation highway_major_casing:transportation highway_major_inner:transportation highway_motorway_subtle:transportation railway:transportation railway_dashline:transportation railway_transit:transportation';
  const SYM = 'water_name:water_name poi_r1:poi highway-name-major:transportation_name label_other:place label_city:place place_suburb:place';
  const split = (x: string, type: string) => x.split(' ').map((q) => { const [id, src] = q.split(':'); return { id, type, src }; });
  type Lay = { id: string; type: string; paint: Record<string, unknown>; layout?: Record<string, unknown> };
  const st = { version: 8, layers: [
    { id: 'background', type: 'background', paint: { 'background-color': '#f8f4f0' } },
    { id: 'natural_earth', type: 'raster', source: 'ne2_shaded' },
    { id: 'park', type: 'fill', 'source-layer': 'park', paint: { 'fill-color': '#d8e8c8', 'fill-outline-color': 'rgba(95,208,100,1)' } },
    { id: 'park_outline', type: 'line', 'source-layer': 'park', paint: { 'line-color': 'rgba(228,241,215,1)' } },
    ...split(FILL, 'fill').map((l) => ({ id: l.id, type: l.type, 'source-layer': l.src, paint: { 'fill-color': 'hsla(0,3%,85%,0.84)', 'fill-pattern': 'wood-pattern', 'fill-opacity': 0.4 } })),
    ...split(LINE, 'line').map((l) => ({ id: l.id, type: l.type, 'source-layer': l.src, paint: { 'line-color': '#fc8', 'line-width': 2, 'line-opacity': ['interpolate', ['linear'], ['zoom'], 12, 0, 12.5, 1] } })),
    { id: 'building-3d', type: 'fill-extrusion', 'source-layer': 'building', paint: { 'fill-extrusion-color': 'hsl(35,8%,85%)', 'fill-extrusion-height': ['get', 'render_height'] } },
    ...split(SYM, 'symbol').map((l) => ({ id: l.id, type: l.type, 'source-layer': l.src, paint: { 'text-color': 'rgb(101,101,101)' },
      layout: { 'text-field': ['case', ['has', 'name:nonlatin'], ['concat', ['get', 'name:latin'], '\n', ['get', 'name:nonlatin']], ['get', 'name']], 'text-transform': 'uppercase', 'text-letter-spacing': 0.2,
        'text-size': l.id === 'label_city' ? ['interpolate', ['exponential', 1.2], ['zoom'], 4, 11, 7, 13, 11, 18] : 10, ...(l.src === 'transportation_name' ? { 'symbol-placement': 'line' } : {}) } })),
    { id: 'highway-shield-non-us', type: 'symbol', 'source-layer': 'transportation_name', paint: { 'text-color': '#111' }, layout: { 'text-field': ['to-string', ['get', 'ref']], 'text-size': 10 } },
    { id: 'road_oneway', type: 'symbol', 'source-layer': 'transportation', layout: { 'icon-image': 'oneway' } },
  ] };
  const keep = JSON.stringify(st);
  const lum = (hex: string) => [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16) / 255).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  // OKLab uzaklığı: 0,02 "yan yana fark edilir", 0,1 "başka renk"
  const lab = (hex: string) => {
    const [r, g, b] = lum(hex);
    const [l, m, q] = [0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b, 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b, 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b].map(Math.cbrt);
    return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * q, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * q, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * q];
  };
  const far = (a: string, b: string) => { const [x, y] = [lab(a), lab(b)]; return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]); };
  const run = (dark: boolean, pid: PaletteId, lang: 'tr' | 'en' | 'ar', textScale: number, style: unknown) => {
    const c = colorsFor(dark, pid), paint = mapPaint(c, dark), logs: unknown[] = [];
    const src = onlineMapHtml({ dark, user: c.user, paint, lang, textScale });
    const cfg = JSON.parse(/^var CFG=(.*);$/m.exec(src)![1]) as object;
    const make = new Function('CFG', 'post', `${src.slice(src.indexOf('function role(l){'), src.indexOf('function init(){'))};return repaint;`) as (cfg: object, post: (m: unknown) => void) => (old: unknown, st: unknown) => { layers: Lay[]; light?: { color: string } };
    const res = make(cfg, (m) => logs.push(m))(null, style);
    return { c, paint, logs, res, at: (id: string) => res.layers.find((l) => l.id === id)! };
  };
  const looks = ([false, true] as const).flatMap((dark) => (Object.keys(PALETTES) as PaletteId[]).map((pid) => [dark, pid] as const));
  ok(looks.length === 10 && looks.every(([dark, pid]) => {
    const { paint, logs, res, at } = run(dark, pid, 'tr', 1, st);
    const own = new Set(Object.values(paint));
    const colors = res.layers.filter((l) => l.type !== 'symbol').map((l) => String(l.paint[`${l.type}-color`]));
    return !logs.length && !at('park') && !at('park_outline') && !at('natural_earth') && colors.length === st.layers.length - 3 - 8 && colors.every((x) => own.has(x))
      && res.layers.every((l) => !l.paint?.['fill-pattern'] && (l.type !== 'fill' || l.paint['fill-opacity'] === 1))
      && at('background').paint['background-color'] === paint.ground && at('road_motorway').paint['line-color'] === paint.major && at('highway_minor').paint['line-color'] === paint.road
      && at('railway').paint['line-color'] === paint.rail && at('railway_dashline').paint['line-color'] === paint.ground && at('landuse_cemetery').paint['fill-color'] === paint.green
      && at('landcover_sand').paint['fill-color'] === paint.ground && JSON.stringify(at('road_minor_casing').paint['line-opacity']) === JSON.stringify(['interpolate', ['linear'], ['zoom'], 12, 0, 12.5, 1]) && at('road_motorway').paint['line-width'] === 2;
  }) && JSON.stringify(st) === keep, 'harita boyası: iki stilin her katmanı on görünümde işine göre paletten boyanır; Harem sınırı yeşil park olmaz; kalınlık ve görünme sınırı aynı');
  const weak = looks.flatMap(([dark, pid]) => {
    const c = colorsFor(dark, pid), q = mapPaint(c, dark), n = `${dark ? 'koyu' : 'açık'} ${pid}`;
    const all: [string, boolean][] = [
      ['yer adı', contrast(q.text, q.ground) >= 4.5 && contrast(q.text, q.building) >= 4.5 && contrast(q.text, q.green) >= 4.5], ['sokak adı', contrast(q.text2, q.ground) >= 4.5 && contrast(q.text2, q.card) >= 4.5],
      ['su adı', contrast(q.waterText, q.ground) >= 4.5 && contrast(q.waterText, q.water) >= 4.5],
      ['rota ana yoldan', far(c.route, q.major) >= 0.12], ['siz sudan', far(c.user, q.water) >= 0.2], ['su zeminden', far(q.water, q.ground) >= 0.06], ['yeşil zeminden', far(q.green, q.ground) >= 0.03],
      ['bina zeminden', far(q.building, q.ground) >= 0.02], ['yol zeminden', far(q.road, q.ground) >= 0.02], ['ana yol yoldan', far(q.major, q.road) >= 0.02],
    ];
    return all.filter(([, good]) => !good).map(([w]) => `${n}: ${w}`);
  });
  ok(!weak.length, `harita boyası: yazılar okunur (AA); rota, "siz", su, yeşil alan, bina ve yollar birbirinden ayrılır${weak.length ? ` — ${weak.join('; ')}` : ''}`);
  const tr = run(false, 'kabe', 'tr', 1.35, st), ar = run(true, 'gece', 'ar', 1, st);
  // MapLibre ifadesinin burada geçen işleçleri: etiketin karodaki adlardan ne yazdığını görmek için
  const label = (r: typeof tr, id: string, names: Record<string, string>) => {
    const val = (e: unknown): unknown => {
      if (!Array.isArray(e)) return e;
      const [op, ...a] = e as [string, ...unknown[]];
      if (op === 'get') return names[a[0] as string] ?? null;
      if (op === 'has') return (a[0] as string) in names;
      if (op === 'all') return a.every((x) => val(x));
      if (op === 'any') return a.some((x) => val(x));
      if (op === 'coalesce') return a.map(val).find((x) => x !== null) ?? null;
      if (op === 'concat') return a.map((x) => val(x) ?? '').join('');
      if (op === 'case') { for (let k = 0; k + 1 < a.length; k += 2) if (val(a[k])) return val(a[k + 1]); return val(a[a.length - 1]); }
      throw new Error(`bilinmeyen işleç ${op}`);
    };
    return val(r.at(id).layout?.['text-field']);
  };
  const mecca = { name: 'مكة المكرمة', name_en: 'Mecca', 'name:latin': 'Mecca', 'name:nonlatin': 'مكة المكرمة', 'name:tr': 'Mekke', 'name:ar': 'مكة المكرمة' };
  const alley = { name: 'شارع أجياد', name_en: 'شارع أجياد', 'name:nonlatin': 'شارع أجياد' }, moda = { name: 'Kadıköy', name_en: 'Kadıköy', 'name:latin': 'Kadıköy' };
  ok(label(tr, 'label_city', mecca) === 'Mekke\nمكة المكرمة' && label(run(false, 'kabe', 'en', 1, st), 'label_city', mecca) === 'Mecca\nمكة المكرمة' && label(ar, 'label_city', mecca) === 'مكة المكرمة'
    && label(tr, 'highway-name-major', mecca) === 'Mekke مكة المكرمة' && [tr, ar].every((r) => label(r, 'highway-name-major', alley) === 'شارع أجياد' && label(r, 'place_suburb', moda) === 'Kadıköy')
    && JSON.stringify(tr.at('highway-shield-non-us').layout?.['text-field']) === '["to-string",["get","ref"]]',
  'harita adları: önce uygulamanın dilinde ("Mekke"), yanında Arapçası; Arapçada yalnız Arapça; tek adı olan bir kez yazılır; yol numarası olduğu gibi');
  ok(tr.at('place_suburb').layout?.['text-size'] === 17.6 && ar.at('place_suburb').layout?.['text-size'] === 13 && JSON.stringify(ar.at('label_city').layout?.['text-size']) === JSON.stringify(['interpolate', ['exponential', 1.2], ['zoom'], 4, 15, 7, 15, 11, 18])
    && tr.at('place_suburb').layout?.['text-transform'] === 'none', 'harita adları: en az 13 piksel, kullanıcının yazı boyuyla büyür, büyük harfe çevrilmez');
  const broken = run(false, 'kabe', 'tr', 1, { layers: [null] });
  ok(broken.logs.length === 1 && broken.res.layers.length === 1, 'harita boyası: beklenmeyen stilde harita kendi renkleriyle açılır');
}

// ── 0.30.0: vakit yeri olarak elle seçilen şehir ──
{
  const il = provinces();
  const ilce = il.flatMap((p) => p.towns);
  const inTr = (c: { lat: number; lng: number }) => c.lat > 35.8 && c.lat < 42.2 && c.lng > 25.6 && c.lng < 44.9;
  // 973 ilçenin 51'i büyükşehir olmayan illerin merkezi: onlar ilin kendisi
  ok(il.length === 81 && ilce.length === 922 && [...il.map((p) => p.city), ...ilce].every((c) => inTr(c) && c.name.tr && c.name.ar), `şehir: 81 il, ${ilce.length} ilçe, hepsi Türkiye'de`);
  ok(il.every((p) => p.towns.every((t) => meters(p.city, t) < 200e3)), 'şehir: her ilçe kendi ilinin yakınında');
  const zones = CITY_ZONES.split('|');
  const rows = WORLD_CITIES.split('\n').map((l) => l.split(';'));
  const codes = new Set(CITY_COUNTRIES.split('\n').map((l) => l.split(';')[0]));
  ok(zones.every((z) => { try { return !!new Intl.DateTimeFormat('en', { timeZone: z }); } catch { return false; } }) && rows.every((r) => Number(r[1]) < zones.length && (!r[0] || codes.has(r[0]))),
    'şehir: bütün saat dilimleri telefonun tanıdığı adlar, ülke kodları tabloda');
  ok(rows.length > 3500 && rows.every((r) => r[4] && !/[_|`']/.test(r.join('')) && Math.abs(Number(r[2])) <= 90 && Math.abs(Number(r[3])) <= 180), `şehir: ${rows.length} dünya şehri, adı boş ya da bozuk olan yok`);
  const first = (q: string, l: 'tr' | 'en' | 'ar' = 'tr') => { const c = findCities(q, l)[0]; return c ? cityLabel(c, l) : ''; };
  ok(first('istanbul') === 'İstanbul' && first('kadıköy') === 'Kadıköy, İstanbul' && first('KADIKOY') === 'Kadıköy, İstanbul' && first('uskudar') === 'Üsküdar, İstanbul' && first('edremit van') === 'Edremit, Van' && first('hatay') === 'Hatay',
    'şehir araması: il ve ilçe, büyük harf ve Türkçe harfsiz yazınca da; aynı adlı ilçe iliyle ayrılır');
  ok(first('köln') === 'Köln, Almanya' && first('cologne') === 'Köln, Almanya' && first('cologne', 'en') === 'Cologne, Germany' && first('makkah', 'en') === 'Makkah, Saudi Arabia' && first('mecca', 'en') === 'Makkah, Saudi Arabia' && first('مكة', 'ar').startsWith('مكة'),
    'şehir araması: üç dilde ve yerel adıyla');
  ok(findCities('istanbul', 'tr', 60).length === 40 && findCities('almanya', 'tr').every((c) => c.cc === 'DE') && findCities('zzqx', 'tr').length === 0 && findCities('  ', 'tr').length === 0, 'şehir araması: il ya da ülke yazınca içindekiler, bulunmayanda boş');
  // Android'de bu çağrı Java'ya gider: ad başına yapılınca ilk arama 12 sn donuyordu, harf başına bir kez yapılır
  const { normalize } = String.prototype;
  let calls = 0;
  // eslint-disable-next-line no-extend-native
  String.prototype.normalize = function count(this: string, form?: string) { calls++; return normalize.call(this, form); };
  WORLD_CITIES.split('\n').forEach(fold);
  // eslint-disable-next-line no-extend-native
  String.prototype.normalize = normalize;
  ok(calls < 300, `şehir araması: ${rows.length} satır sadeleştirilirken ${calls} harf çevrildi`);
  ok(countryMethod('TR') === 'Turkey' && countryMethod('CY') === 'Turkey' && countryMethod('SA') === 'UmmAlQura' && countryMethod('US') === 'NorthAmerica' && countryMethod('DE') === 'MuslimWorldLeague', 'şehir: hesap yöntemi ülkesinden');
  const berlin = findCities('berlin', 'tr')[0];
  const riyad = bigCities('Asia/Riyadh');
  ok(bigCities('Europe/Berlin')[0].name.tr === 'Berlin' && riyad.length > 5 && riyad.every((c) => c.cc === 'SA') && bigCities('Europe/Istanbul').length === 0 && bigCities('Olmayan/Yer').length === 0, 'şehir: arama yazılmadan telefonun diliminin büyük şehirleri');
  // Berlin'in vakti Berlin saatiyle yazılır (telefon İstanbul saatindeyken de)
  const june = prayerTimes(berlin.lat, berlin.lng, countryMethod(berlin.cc), new Date(2027, 5, 21, 12));
  ok(berlin.tz === 'Europe/Berlin' && /^13:/.test(fmtTime(june.dhuhr, berlin.tz)), `şehir: vakitler şehrin kendi saatiyle (Berlin öğle ${fmtTime(june.dhuhr, berlin.tz)})`);
  const [photon] = parsePhoton({ features: [{ geometry: { coordinates: [8.2275, 49.8988] }, properties: { osm_type: 'N', osm_id: 1, name: 'Nieder-Olm', county: 'Mainz-Bingen', state: 'Rheinland-Pfalz', country: 'Deutschland', countrycode: 'DE' } }] });
  const village = cityFromPlace(photon, 'tr');
  ok(village.tz === 'Europe/Berlin' && village.cc === 'DE' && cityLabel(village, 'tr') === 'Nieder-Olm, Rheinland-Pfalz, Deutschland', 'şehir: listede olmayan yer Photon’dan gelir, saat dilimi aynı ülkenin en yakın şehrinden');
  ok(first('marakeş') === 'Marakeş, Fas' && first('merakeş') === 'Marakeş, Fas' && first('kaşgar') === 'Kaşgar, Çin' && first('ulan batur') === 'Ulanbator, Moğolistan', 'şehir araması: Türkçede iki türlü yazılan adlar');
  ok(placeOutdated('Europe/Istanbul', 'Europe/Istanbul', 'Asia/Riyadh') && placeOutdated('Asia/Riyadh', 'Asia/Riyadh', 'Europe/Istanbul') && !placeOutdated('Europe/Istanbul', 'Asia/Riyadh', 'Asia/Riyadh') && !placeOutdated('Europe/Berlin', 'Europe/Istanbul', 'Europe/Berlin') && !placeOutdated(undefined, 'Europe/Istanbul', 'Asia/Riyadh'),
    'şehir: elle seçilen yer yolculukta eskiyince sorulur; varılan yerse ya da uzaktaki şehir bilerek seçildiyse sorulmaz');
  ok(photonCityUrl('Bad Ems', 'tr') === 'https://photon.komoot.io/api/?q=Bad%20Ems&limit=8&layer=city&layer=district&layer=locality', 'şehir: internet araması yalnız yerleşim yerlerinde, konum gönderilmez');
}

// ── 0.30.0: Ramazan imsakiyesi, iftar ve sahur sözü, sahur bildirimi ──
{
  const day = (y: number, m: number, d: number) => new Date(y, m - 1, d, 12);
  const span = (from: Date) => { const l = ramadanDays(from); return `${l[0].toDateString()} - ${l[l.length - 1].toDateString()} (${l.length})`; };
  const r27 = 'Mon Feb 08 2027 - Mon Mar 08 2027 (29)';
  // Diyanet'in 2027 takvimiyle aynı: 8 Şubat ilk oruç, 9 Mart bayram
  ok(span(day(2026, 12, 29)) === r27 && span(day(2027, 2, 8)) === r27 && span(day(2027, 3, 8)) === r27 && span(day(2027, 2, 7)) === r27, `imsakiye: sıradaki ya da içinde bulunulan Ramazan (${span(day(2026, 12, 29))})`);
  ok(span(day(2027, 3, 9)) === 'Fri Jan 28 2028 - Fri Feb 25 2028 (29)', `imsakiye: bayramda gelecek yılın Ramazan'ı (${span(day(2027, 3, 9))})`);
  ok(Array.from({ length: 800 }, (_, i) => ramadanDays(new Date(2026, 0, 1 + i, 12))).every((l) => (l.length === 29 || l.length === 30) && toHijri(l[0]).d === 1 && l.every(isRamadan)), 'imsakiye: yılın hangi günü bakılırsa bakılsın Ramazan 29 ya da 30 gün, birinden başlar');
  const marks = marksOn(ramadanDays(day(2027, 2, 8)));
  ok([...marks.keys()].join() === 'Mon Feb 08 2027,Fri Mar 05 2027' && marks.get('Fri Mar 05 2027')?.[0].tr === 'Kadir Gecesi', 'imsakiye: Kadir Gecesi, gecesinin başladığı günde işaretli (5 Mart Cuma)');
  ok(nextDays(day(2026, 12, 29), 30).length === 30 && nextDays(day(2026, 12, 29), 30)[29].toDateString() === 'Wed Jan 27 2027', 'çizelge: 30 gün');
  ok(fastWord('maghrib', day(2027, 2, 8)) === 'iftar' && fastWord('fajr', day(2027, 2, 8)) === 'suhoor' && fastWord('fajr', day(2027, 3, 9)) === null && fastWord('dhuhr', day(2027, 2, 8)) === null && fastWord('maghrib', day(2027, 2, 7)) === null,
    'Ramazan sözü: akşama iftar, imsaka sahur; bayram sabahı ve Ramazan dışında yazılmaz');
  const ist = (d: Date) => prayerTimes(41.0082, 28.9784, 'Turkey', d);
  const t8 = ist(day(2027, 2, 8));
  const at = (k: 'fajr' | 'dhuhr' | 'asr' | 'maghrib', min: number) => new Date(t8[k].getTime() + min * 60e3);
  ok(minutesToIftar(at('dhuhr', 0), day(2027, 2, 8), t8) === Math.round((t8.maghrib.getTime() - t8.dhuhr.getTime()) / 60e3) && minutesToIftar(at('fajr', -5), day(2027, 2, 8), t8) === null && minutesToIftar(at('asr', 1), day(2027, 2, 8), t8) === null && minutesToIftar(at('dhuhr', 0), day(2027, 2, 7), ist(day(2027, 2, 7))) === null,
    'iftara kalan: imsaktan ikindiye kadar yazar; sonrasında sayaç zaten iftara sayar');
  const plan = (now: Date, days = ramadanDays(now)) => planExtras({ now, days: 14, lang: 'tr', special: false, hajj: false, sahur: { days, clock: (d) => fmtTime(d, 'Europe/Istanbul') }, timesFor: ist, timesAt: () => ({}) as never });
  const all = plan(day(2027, 1, 20));
  ok(all.length === 29 && all.every((x, i) => x.wake && x.at.getTime() === ist(ramadanDays(day(2027, 1, 20))[i]).fajr.getTime() - 3600e3) && all[0].body === `Sahurun bitmesine 1 saat var. İmsak: ${fmtTime(t8.fajr, 'Europe/Istanbul')}.`,
    `sahur bildirimi: Ramazan'ın 29 günü için imsaktan 1 saat önce, önceden kurulur ("${all[0]?.body}")`);
  ok(plan(day(2027, 2, 20)).length === 16 && plan(day(2027, 2, 20))[0].id === 'sahur-20270221', 'sahur bildirimi: Ramazan içinde kalan günler');
  ok(DEFAULT_NOTIF.sahur === false, 'sahur bildirimi: istenmeden açılmaz');
}

// ── 0.30.0: kerahat vakitleri, tavaf namazının vakti, yolculukta namaz, hazırlık listesinde kendi maddesi ──
{
  const d = new Date(2026, 11, 29, 12);
  const t = prayerTimes(41.0082, 28.9784, 'Turkey', d);
  const hm = (x: Date) => fmtTime(x, 'Europe/Istanbul');
  const mins = (a: Date, b: Date) => Math.round((b.getTime() - a.getTime()) / 60e3);
  const k = kerahatTimes(t);
  ok(k.map((x) => x.id).join() === 'sunrise,noon,sunset' && k.map((x) => mins(x.from, x.to)).join() === '45,10,45' && +k[0].from === +t.sunrise && +k[1].to === +t.dhuhr && +k[2].to === +t.maghrib,
    `kerahat: güneş doğunca 45 dk, öğleden önce 10 dk, akşamdan önce 45 dk (${k.map((x) => fromTo(hm(x.from), hm(x.to), 'tr')).join(', ')})`);
  const at = (key: 'fajr' | 'sunrise' | 'dhuhr' | 'asr' | 'maghrib' | 'isha', min: number) => new Date(t[key].getTime() + min * 60e3);
  ok(kerahatNow(t, at('sunrise', 0))?.id === 'sunrise' && kerahatNow(t, at('sunrise', 45)) === null && kerahatNow(t, at('dhuhr', -1))?.id === 'noon' && kerahatNow(t, at('dhuhr', 0)) === null && kerahatNow(t, at('maghrib', -1))?.id === 'sunset'
    && kerahatNow(t, at('maghrib', 0)) === null && kerahatNow(t, at('asr', 5)) === null, 'kerahat: şu an yalnız üç aralığın içinde');
  const w = (x: Date) => { const r = tawafPrayerWait(t, x); return r ? `${r.when} ${hm(r.until)}` : '-'; };
  const morning = `morning ${hm(at('sunrise', 45))}`, evening = `afternoon ${hm(t.maghrib)}`;
  ok([w(at('fajr', -1)), w(at('fajr', 30)), w(at('sunrise', 10)), w(at('sunrise', 46)), w(at('dhuhr', -5)), w(at('dhuhr', 5)), w(at('asr', 1)), w(at('maghrib', -5)), w(at('maghrib', 1)), w(at('isha', 60))].join('|')
    === ['-', morning, morning, '-', `noon ${hm(t.dhuhr)}`, '-', evening, evening, '-', '-'].join('|'), 'tavaf namazı: sabahtan sonra kerahat çıkınca, öğleden önce öğlede, ikindiden sonra akşamda');
  // Mekke, 29.12.2026: imsak 05:36, güneş 06:57 dolayında
  const h = haramWait(new Date('2026-12-29T03:10:00Z'));
  ok(h?.when === 'morning' && /^07:4\d$/.test(fmtTime(h.until, 'Asia/Riyadh')) && haramWait(new Date('2026-12-29T07:00:00Z')) === null && haramWait(new Date('2026-12-28T23:30:00Z')) === null,
    `tavaf namazı: Mekke'de 06:10'da bitirene ${h ? fmtTime(h.until, 'Asia/Riyadh') : '?'} yazılır, 10:00'da ve gece bir şey yazılmaz`);
  ok(Object.values(TAWAF_WAIT).every((x) => [x.tr, x.en, x.ar].every((y) => y.includes('{t}'))), 'tavaf namazı: her yazıda saat var');
  ok(FARD.map((x) => x.n).join('') === '22232' && FARD.filter((x) => x.cut).map((x) => x.key).join() === 'dhuhr,asr,isha', 'seferîlik: öğle, ikindi, yatsı iki; sabah iki, akşam üç');
  ok(FUNERAL_STEPS.filter((x) => x.dua).length === 1 && FUNERAL_STEPS.findIndex((x) => x.dua) === 3 && /^[\u0621-\u064a\u064b-\u0652 ]+$/.test(FUNERAL_DUA.ar), 'cenaze namazı: dua üçüncü tekbirin altında, metin yalnız Arapça harf ve hareke');
  ok([...TRAVEL_LINKS, ...FUNERAL_LINKS, ...KERAHAT_LINKS].every((x) => /^https:\/\/kurul\.diyanet\.gov\.tr\/tr\/fetva\/[a-z0-9-]+\/[0-9a-f-]{36}$/.test(x.url)), 'yolculukta namaz: kaynaklar Diyanet Din İşleri Yüksek Kurulu');
  ok(fromTo('02:00', '05:12', 'tr') === '02:00 – 05:12' && fromTo('02:00', '05:12', 'ar') === 'من 02:00 إلى 05:12', 'saat aralığı: Arapçada "من … إلى …"');

  const a1 = addOwn([], '  Annemin   ilacı ', 1000);
  const a2 = addOwn(a1, 'Seccade', 1000);
  ok(a1.length === 1 && a1[0].text === 'Annemin ilacı' && a2.length === 2 && a2[0].id !== a2[1].id && addOwn(a2, 'SECCADE', 5) === a2 && addOwn(a2, '   ', 5) === a2, 'hazırlık listesi: kendi maddesi eklenir, boş ve tekrar eden eklenmez');
  ok(addOwn(Array.from({ length: OWN_MAX }, (_, i) => ({ id: `${i}`, text: `${i}` })), 'fazla', 1).length === OWN_MAX && JSON.stringify(cleanOwn([{ id: 'a', text: ' x ' }, { id: 'a', text: 'y' }, { id: 3, text: 'z' }, null, { id: 'b', text: '' }])) === '[{"id":"a","text":"x"}]'
    && cleanOwn({}).length === 0, 'hazırlık listesi: sınır ve bozuk kayıt');
}

// ── 0.30.0: iPhone'da ana ekrana ekleme ──
{
  const ios = (version: string) => `Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) ${version} Mobile/15E148 Safari/604.1`;
  const mac = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.0 Safari/605.1.15';
  ok(addHomeWay(ios('Version/18.5'), 5) === 'share' && addHomeWay(ios('Version/26.1'), 5) === 'dots' && addHomeWay(ios('Version/27.3'), 5) === 'page' && addHomeWay(ios('CriOS/143.0'), 5) === 'share',
    'ana ekrana ekleme: tarif Safari sürümüne göre (18: Paylaş, 26: •••, 27: adres çubuğundaki simge)');
  ok(addHomeWay(mac, 5) === 'share' && addHomeWay(mac, 0) === null && addHomeWay('Mozilla/5.0 (Linux; Android 14; SM-A155F) Chrome/143.0 Mobile Safari/537.36', 5) === 'android'
    && addHomeWay('Mozilla/5.0 (X11; Linux x86_64) Chrome/143.0 Safari/537.36', 0) === null && HOME_WAY === null, 'ana ekrana ekleme: iPad ayrılır, bilgisayarda ve uygulamada tarif yok');
  ok(hasRecords(['theme:prefs', 'mataf.hotel.makkah']) && hasRecords(['kaza:state']) && !hasRecords(['theme:prefs', 'mataf.lang', 'cache:quran:1', 'onboard:v1', 'prayer:place']), 'ana ekrana ekleme: uyarı yalnız silinecek kaydı olana');
}

// ── 0.30.0: Mekke ve Medine rehberleri ──
{
  const kaaba = { lat: 21.4225165, lng: 39.826182 }, nabawi = { lat: 24.4675, lng: 39.6114 };
  const km = (a: { lat: number; lng: number }, b: { lat: number; lng: number }) => meters(a, b) / 1000;
  const out = IHRAM_PLACES.filter((x) => x.at && !insidePoly(x.at, HARAM_BOUNDARY));
  ok(out.length === 3 && IHRAM_PLACES.length === 3 && km(kaaba, IHRAM_PLACES[0].at!) < Math.min(...IHRAM_PLACES.slice(1).map((x) => km(kaaba, x.at!))), 'Mekke rehberi: ihrama girilen üç yer de Harem sınırının dışında, Ten’îm en yakını');
  const visits = MAKKAH_VISITS.filter((x) => x.at);
  ok(visits.length === 4 && visits.every((x) => insidePoly(x.at!, HARAM_BOUNDARY) && km(kaaba, x.at!) < 6) && MADINAH_VISITS.filter((x) => x.at).every((x) => km(nabawi, x.at!) < 5), 'şehir rehberleri: ziyaret yerlerinin konumu şehrin içinde');
  const all = [...MAKKAH_VISITS, ...IHRAM_PLACES, ...MADINAH_MOSQUE, ...MADINAH_VISITS];
  ok(all.every((x) => [x.gate, x.landmark, x.at, x.to].filter(Boolean).length === 1 && (!x.gate || GATES.some((g) => g.id === x.gate)) && (!x.landmark || LANDMARKS.some((l) => l.id === x.landmark))) && MADINAH_FACTS.every((x) => !x.gate && !x.landmark && !x.at && !x.to),
    `şehir rehberleri: ${all.length} satırın her biri tek bir yeri açar, kapı ve yapı kimlikleri geçerli`);
  ok(AGAIN_LINKS.every((x) => /^https:\/\/(kurul\.diyanet\.gov\.tr\/tr\/fetva\/[a-z0-9-]+\/[0-9a-f-]{36}|islamansiklopedisi\.org\.tr\/[a-z-]+|sorularlaislamiyet\.com\/node\/\d+)$/.test(x.url)) && new Set(AGAIN_LINKS.map((x) => x.url)).size === AGAIN_LINKS.length, 'Mekke rehberi: her kaynağın bağlantısı var, tekil');
  const nur = LANDMARKS.find((l) => l.id === 'nur')!;
  ok(!!nur.start && km(nur.start, nur) < 1.5 && LANDMARKS.every((l) => !l.start || km(l.start, l) < 3), 'İslam eserleri: dağda yol tarifi eteğine, çıkış yolunun başına götürür');
}

// ── 0.28.0: sesli rehberde şavt duyurusu kesilmez ──
async function guideVoiceChecks() {
  // Deneme okuyucusu: okuma `end()` denince biter; araya yenisi girince eskisi hemen biter (voice.ts gibi)
  let n = 0;
  let finish: () => void = () => undefined;
  const heard: string[] = [];
  const play = (items: string[]) => { finish(); n++; heard.push(items.join('+')); return new Promise<void>((res) => { finish = res; }); };
  const end = async () => { finish(); await new Promise((r) => setTimeout(r, 0)); };
  const g = makeGuide<string>(play, () => n);
  g.sayNext(['Rükn-i Yemânî']);
  g.sayFirst(['2. şavt', 'tekbir']); // yönlendirmeyi keser
  g.sayNext(['kapı']); g.sayNext(['Rükn-i Irâkî']); // duyuru sürüyor: bekler, yalnız sonuncusu
  const during = heard.join(' | ');
  await end();
  ok(during === 'Rükn-i Yemânî | 2. şavt+tekbir' && heard.at(-1) === 'Rükn-i Irâkî' && heard.length === 3, 'rehber sesi: şavt duyurusu kesilmez, bekleyen yönlendirmenin sonuncusu ardından okunur');
  await end();
  g.sayNext(['Hatîm']);
  ok(heard.at(-1) === 'Hatîm', 'rehber sesi: duyuru yokken yönlendirme beklemez');
  g.sayFirst(['3. şavt']); g.sayNext(['kapı']); n++; await end(); // ekrandan çıkıldı (stopVoice)
  ok(heard.at(-1) === '3. şavt', 'rehber sesi: durdurulunca bekleyen yönlendirme okunmaz');
}
