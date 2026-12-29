// Uygulama içi online harita: WebView içinde MapLibre GL JS + OpenFreeMap vektör karoları (OSM verisi, anahtarsız).
// Sayfa, uygulamadan `window.matafSet(durum)` ile noktaları/çizgileri alır; dokunuşları postMessage ile geri yollar.
import type { MapPaint } from '@/services/mapPaint';

export const MAPLIBRE_VERSION = '5.24.1';
/** Arapça yazıyı birleştirip sağdan sola dizen eklenti (gömülü dosyanın içinde, tools/maplibre/build.mjs) */
export const RTL_VERSION = '0.3.0';

export type OnlineMapTheme = {
  dark: boolean;
  /** "Siz" noktası */
  user: string;
  paint: MapPaint;
  /** Haritadaki adların dili (yer adı önce bu dilde yazılır) ve büyütmesi (uygulamanın ve telefonun yazı boyu) */
  lang?: 'tr' | 'en' | 'ar';
  textScale?: number;
  /** Çevrimdışı paket: yerel stil (mataf:// adresli) */
  offline?: { style: object };
  /** Uygulamaya gömülü kütüphane (<style> + <script> parçası, services/mapLib); yoksa CDN'den yüklenir */
  lib?: string | null;
  /** Web: sayfa bir iframe içinde; iletiler üst pencereye bu kimlikle gider */
  frame?: string;
};

export function onlineMapHtml(th: OnlineMapTheme) {
  const cfg = JSON.stringify({
    dark: th.dark,
    paint: th.paint,
    lang: th.lang ?? 'tr',
    text: th.textScale ?? 1,
    pin: Math.round(14 * (th.textScale ?? 1)),
    user: th.user,
    style: th.offline ? th.offline.style : `https://tiles.openfreemap.org/styles/${th.dark ? 'dark' : 'liberty'}`,
    offline: !!th.offline,
    frame: th.frame ?? null,
    cdns: [
      `https://unpkg.com/maplibre-gl@${MAPLIBRE_VERSION}/dist/`,
      `https://cdn.jsdelivr.net/npm/maplibre-gl@${MAPLIBRE_VERSION}/dist/`,
    ],
    rtl: `https://unpkg.com/@mapbox/mapbox-gl-rtl-text@${RTL_VERSION}/dist/mapbox-gl-rtl-text.js`,
  });
  return `<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>html,body,#m{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:${th.paint.ground}}
.maplibregl-ctrl-attrib{font:10px sans-serif}.maplibregl-ctrl.maplibregl-ctrl-attrib{background:${th.paint.card}!important;color:${th.paint.text2}!important}.maplibregl-ctrl-attrib a{color:${th.paint.text2}!important}
.maplibregl-ctrl-attrib-button{background-color:transparent!important${th.dark ? ';filter:invert(1)' : ''}}.maplibregl-ctrl-bottom-left{display:none}</style>${th.lib ?? ''}</head>
<body><div id="m"></div><script>
var CFG=${cfg};
var map=null,ready=false,state=null,lastFit=null,fitSize=null,lastRecenter=0,lastZoom=null,threeD=null,lastLong=0,ruler=null;
function post(o){var s=JSON.stringify(o);try{if(window.ReactNativeWebView){window.ReactNativeWebView.postMessage(s);return}
  if(CFG.frame&&window.parent!==window)window.parent.postMessage({mataf:CFG.frame,d:s},'*')}catch(e){}}
window.onerror=function(m){post({t:'log',m:String(m)})};
function fc(f){return{type:'FeatureCollection',features:f}}
function loadLib(i){
  // Gömülü kütüphane sayfayla geldiyse ağa gerek yok
  if(i===0&&window.maplibregl){post({t:'log',m:'kütüphane: gömülü'});init();return}
  if(i>=CFG.cdns.length){post({t:'error',m:'maplibre yüklenemedi'});return}
  var css=document.createElement('link');css.rel='stylesheet';css.href=CFG.cdns[i]+'maplibre-gl.css';document.head.appendChild(css);
  var s=document.createElement('script');s.src=CFG.cdns[i]+'maplibre-gl.js';
  s.onload=init;s.onerror=function(){css.remove();loadLib(i+1)};document.head.appendChild(s);
}
// Çevrimdışı paket: mataf:// istekleri uygulamaya sorulur (yerel dosya base64), yoksa ağdaki asıl adresten alınır
var pend={},seq=0;
function b64buf(b){var s=atob(b),n=s.length,u=new Uint8Array(n);for(var i=0;i<n;i++)u[i]=s.charCodeAt(i);return u.buffer}
function asType(buf,type){if(type==='json')return JSON.parse(new TextDecoder().decode(buf));if(type==='string')return new TextDecoder().decode(buf);return buf}
window.matafFile=function(id,b64,remote){
  var p=pend[id];if(!p)return;delete pend[id];
  if(b64){try{p.res({data:asType(b64buf(b64),p.type)})}catch(e){p.rej(e)}return}
  if(!remote){p.rej(new Error('yok: '+p.url));return}
  fetch(remote).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.arrayBuffer()})
    .then(function(buf){p.res({data:asType(buf,p.type)})}).catch(function(e){p.rej(e)});
};
// Arapça adlar: eklenti olmadan harfler ayrık ve ters sırada çizilir. Gömülü metin blob adresiyle MapLibre'nin işçisine
// verilir; gömülü dosya okunamadıysa ağdan, ancak Arapça yazıya rastlanınca yüklenir.
function arabic(){
  try{
    if(maplibregl.getRTLTextPluginStatus()!=='unavailable')return;
    var el=document.getElementById('rtl-text');
    var url=el?URL.createObjectURL(new Blob([el.textContent],{type:'text/javascript'})):CFG.rtl;
    maplibregl.setRTLTextPlugin(url,!el).catch(function(e){post({t:'log',m:'arapça yazı: '+(e&&e.message)})});
  }catch(e){post({t:'log',m:'arapça yazı: '+e.message})}
}
// Boya: karo stilinin her katmanı işine göre paletten boyanır (services/mapPaint). Stilin kendi renkleri paletle uyuşmuyor:
// Harem sınırı "park" sayılıp Mekke'yi hakiye, binaların yüzü griye, ana yollar her palette turuncuya boyanıyordu; koyu
// stilde yer ve sokak adları zeminden seçilmiyordu.
function role(l){
  var s=l['source-layer'],id=l.id;
  if(l.type==='background')return 'ground';
  if(s==='water'||s==='waterway'||s==='water_name')return 'water';
  if(s==='building')return 'building';
  if(s==='landcover')return /sand|ice|glacier|rock/.test(id)?'ground':'green';
  if(s==='landuse')return /pitch|track|cemetery|park/.test(id)?'green':'area';
  if(s==='aeroway')return l.type==='fill'?'area':'road';
  if(s==='boundary')return 'border';
  if(s!=='transportation')return null;
  if(/rail|transit/.test(id))return /dashline/.test(id)?'ground':'rail';
  var big=/motorway|trunk|primary|secondary|link|major/.test(id);
  if(/casing/.test(id))return big?'majorLine':'roadLine';
  return /^tunnel/.test(id)?'tunnel':big?'major':'road';
}
// Adların boyu: koyu stil her adı 10 pikselle yazar. En az "min" piksel, üstüne kullanıcının yazı boyu. MapLibre "zoom"
// ifadesini çarpmaya izin vermez: ifadenin içindeki boylar değiştirilir.
function sized(v,min){
  if(typeof v==='number')return Math.round(Math.max(min,v)*CFG.text*10)/10;
  if(Array.isArray(v)&&v[0]==='interpolate')return v.map(function(x,i){return i>3&&i%2===0?sized(x,min):x});
  if(Array.isArray(v)&&v[0]==='step')return v.map(function(x,i){return i>1&&i%2===0?sized(x,min):x});
  return v;
}
// Yer adı uygulamanın dilinde ("Mekke"; stil "Mecca" yazıyor). Arapça tabelayla karşılaştırılsın diye yerel yazısı yanında
// kalır; Arapçada yalnız Arapçası. Yalnız Arapça adı olan yer (name:latin yok) bir kez yazılır.
function named(sep){
  var g=function(k){return['get',k]},has=function(k){return['has',k]},own='name:nonlatin',mine='name:'+CFG.lang,latin='name:latin';
  if(CFG.lang==='ar')return['coalesce',g(mine),g(own),g('name')];
  return['case',['all',has(own),['any',has(mine),has(latin)]],['concat',['coalesce',g(mine),g(latin)],sep,g(own)],
    ['coalesce',g(mine),g(latin),g('name_en'),g('name')]];
}
function painted(l){
  var P=CFG.paint,r=role(l),p=Object.assign({},l.paint),y=l.layout;
  if(l.type==='symbol'){
    // Yol numarası kendi tabelasının üstünde kendi rengiyle kalır
    if(!y||!/"name/.test(JSON.stringify(y['text-field']||'')))return l;
    p['text-color']=r==='water'?P.waterText:l['source-layer']==='place'?P.text:P.text2;
    p['text-halo-color']=P.ground;p['text-halo-width']=1.4;p['text-halo-blur']=0;
    return Object.assign({},l,{paint:p,layout:Object.assign({},y,{'text-field':named(y['symbol-placement']==='line'?' ':'\\n'),
      'text-transform':'none','text-letter-spacing':0,'text-size':sized(y['text-size']||13,/city|town|state|country/.test(l.id)?15:13)})});
  }
  if(!r)return l;
  if(l.type==='background')p['background-color']=P[r];
  else if(l.type==='line')p['line-color']=P[r];
  else if(l.type==='fill'){
    delete p['fill-pattern'];p['fill-color']=P[r];p['fill-opacity']=1;
    if(r==='building')p['fill-outline-color']=P.buildingLine;else delete p['fill-outline-color'];
  }else if(l.type==='fill-extrusion'){p['fill-extrusion-color']=P.building;p['fill-extrusion-opacity']=0.9}
  else return l;
  return Object.assign({},l,{paint:p});
}
function repaint(old,st){
  try{return Object.assign({},st,{light:{anchor:'viewport',color:CFG.paint.light,intensity:0.18},
    layers:st.layers.filter(function(l){return l.type!=='raster'&&l['source-layer']!=='park'}).map(painted)})}
  catch(e){post({t:'log',m:'harita boyası: '+e.message});return st}
}
function init(){
  arabic();
  if(CFG.offline&&maplibregl.addProtocol){
    maplibregl.addProtocol('mataf',function(params){
      return new Promise(function(res,rej){var id=++seq;pend[id]={res:res,rej:rej,type:params.type,url:params.url};post({t:'file',id:id,url:params.url})});
    });
  }
  try{
    map=new maplibregl.Map({container:'m',center:[39.8262,21.4225],zoom:15,maxPitch:65,fadeDuration:0,
      attributionControl:{compact:true},dragRotate:true,pitchWithRotate:true,touchPitch:true});
    map.setStyle(CFG.style,{transformStyle:repaint});
  }catch(e){post({t:'error',m:'webgl: '+e.message});return}
  // Karo/kaynak isteği başarısız olursa (ör. ilk bağlantıda SSL kopması) MapLibre kendisi yeniden denemez:
  // kaynağı birkaç kez artan aralıkla yeniden yükle, yoksa harita boş kalır
  var retries=0,retryT=null;
  map.on('error',function(e){
    var m=(e&&e.error&&e.error.message)||'map error';post({t:'log',m:(e&&e.sourceId?e.sourceId+': ':'')+m});
    // Yalnız stil hiç yüklenemezse ölümcül (simge/yazı tipi eksikliği haritayı durdurmaz; çevrimdışı stil zaten yerelde)
    if(!CFG.offline&&!ready&&!map.isStyleLoaded()&&!(e&&e.sourceId)&&!/sprite|glyph|font|\.pbf|\.png/i.test(m)){post({t:'error',m:m});return}
    if(e&&e.sourceId&&retries<5&&!retryT){
      var id=e.sourceId;
      retryT=setTimeout(function(){retryT=null;retries++;var src=map.getSource(id);
        try{if(src&&src.setUrl&&src.url)src.setUrl(src.url);else if(src&&src.setTiles&&src.tiles)src.setTiles(src.tiles);post({t:'log',m:'yeniden yüklendi: '+id})}catch(x){}
      },1500*(retries+1));
    }
  });
  map.on('load',function(){
    var src=map.getStyle().sources,vec=null;
    for(var k in src){if(src[k].type==='vector'){vec=k;break}}
    if(vec&&!map.getLayer('building-3d')){
      map.addLayer({id:'building-3d',type:'fill-extrusion',source:vec,'source-layer':'building',minzoom:14,
        paint:{'fill-extrusion-color':CFG.paint.building,'fill-extrusion-height':['coalesce',['get','render_height'],6],
          'fill-extrusion-base':['coalesce',['get','render_min_height'],0],'fill-extrusion-opacity':0.85}});
    }
    map.addSource('areas',{type:'geojson',data:fc([])});
    map.addSource('lines',{type:'geojson',data:fc([])});
    map.addSource('pins',{type:'geojson',data:fc([])});
    map.addSource('user',{type:'geojson',data:fc([])});
    var lay={'line-cap':'round','line-join':'round'};
    map.addLayer({id:'areas',type:'fill',source:'areas',paint:{'fill-color':['get','c'],'fill-opacity':['get','o']}});
    map.addLayer({id:'lines-case',type:'line',source:'lines',filter:['!',['get','d']],layout:lay,paint:{'line-color':'#ffffff','line-width':['+',['get','w'],3],'line-opacity':0.85}});
    map.addLayer({id:'lines',type:'line',source:'lines',filter:['!',['get','d']],layout:lay,paint:{'line-color':['get','c'],'line-width':['get','w']}});
    map.addLayer({id:'lines-dash',type:'line',source:'lines',filter:['get','d'],layout:lay,paint:{'line-color':['get','c'],'line-width':['get','w'],'line-dasharray':[0.1,2]}});
    map.addLayer({id:'pins-sel',type:'circle',source:'pins',filter:['get','s'],paint:{'circle-radius':19,'circle-color':['get','c'],'circle-opacity':0.2}});
    map.addLayer({id:'pins',type:'circle',source:'pins',paint:{'circle-radius':['case',['any',['get','b'],['get','s']],9,['has','m'],4.5,6.5],
      'circle-color':['get','c'],'circle-stroke-color':'#ffffff','circle-stroke-width':['case',['has','m'],1.2,2]}});
    // Küçük kapıların numarası yakınlaşınca (z17+)
    map.addLayer({id:'pins-num',type:'symbol',source:'pins',minzoom:17,filter:['has','n'],
      layout:{'text-field':['get','n'],'text-font':['Noto Sans Bold'],'text-size':11,'text-offset':[0,-1.1],'text-anchor':'bottom','text-allow-overlap':false},
      paint:{'text-color':CFG.paint.text,'text-halo-color':CFG.paint.ground,'text-halo-width':1.6}});
    map.addLayer({id:'pins-label',type:'symbol',source:'pins',filter:['all',['has','l'],['any',['get','s'],['get','b']]],
      layout:{'text-field':['get','l'],'text-font':['Noto Sans Bold'],'text-size':CFG.pin,'text-offset':[0,-1.4],'text-anchor':'bottom','text-max-width':12},
      paint:{'text-color':CFG.paint.text,'text-halo-color':CFG.paint.ground,'text-halo-width':1.8}});
    map.addLayer({id:'user-halo',type:'circle',source:'user',paint:{'circle-radius':17,'circle-color':CFG.user,'circle-opacity':0.18}});
    map.addLayer({id:'user',type:'circle',source:'user',paint:{'circle-radius':7,'circle-color':CFG.user,'circle-stroke-color':'#ffffff','circle-stroke-width':2.5}});
    ready=true;post({t:'ready'});if(state)apply(state,true);
    // Sekme sayfası (ViewPager) içinde WebView ilk anda 0 boyutla kurulabiliyor: birkaç kez boyutu yenile
    [250,900,2000].forEach(function(ms){setTimeout(function(){map.resize();map.triggerRepaint()},ms)});
    // Tanı: 4 sn sonra çizim durumu (tuval boyutu, WebGL bağlamı, karolar) günlüğe
    setTimeout(function(){
      var cv=map.getCanvas(),gl=null;try{gl=map.painter&&map.painter.context&&map.painter.context.gl}catch(x){}
      var lost=!!(gl&&gl.isContextLost&&gl.isContextLost());
      post({t:'log',m:'durum '+cv.width+'x'+cv.height+' kayıp='+lost+' karolar='+map.areTilesLoaded()+' öğe='+map.queryRenderedFeatures().length});
      if(lost)post({t:'reload',m:'webgl bağlamı kayıp'});
    },4000);
  });
  map.on('webglcontextlost',function(){post({t:'log',m:'webgl bağlamı kayboldu'})});
  map.on('webglcontextrestored',function(){post({t:'log',m:'webgl bağlamı geri geldi'});map.triggerRepaint()});
  map.on('click',function(e){
    var p=e.point,f=map.queryRenderedFeatures([[p.x-18,p.y-18],[p.x+18,p.y+18]],{layers:['pins']});
    if(f.length)post({t:'pin',id:f[0].properties.id});
  });
  var lt=null,p0=null;
  function clr(){if(lt){clearTimeout(lt);lt=null}}
  function long(ll){var n=Date.now();if(n-lastLong<900)return;lastLong=n;post({t:'long',lat:ll.lat,lng:ll.lng})}
  map.on('touchstart',function(e){clr();if(!e.originalEvent||e.originalEvent.touches.length!==1)return;p0=e.point;var ll=e.lngLat;lt=setTimeout(function(){lt=null;long(ll)},550)});
  map.on('touchmove',function(e){if(p0&&Math.hypot(e.point.x-p0.x,e.point.y-p0.y)>10)clr()});
  map.on('touchend',clr);map.on('touchcancel',clr);
  map.on('contextmenu',function(e){long(e.lngLat)});
}
function apply(st,first){
  state=st;if(!ready)return;
  var rings=(st.areas||[]).filter(function(a){return a.coords.length>2}).map(function(a){var r=a.coords.map(function(p){return[p.lng,p.lat]});r.push(r[0]);return{a:a,r:r}});
  map.getSource('areas').setData(fc(rings.map(function(x){return{type:'Feature',properties:{c:x.a.color,o:x.a.opacity==null?0.15:x.a.opacity},geometry:{type:'Polygon',coordinates:[x.r]}}})));
  var outl=rings.filter(function(x){return x.a.outline!==false}).map(function(x){return{coords:x.r.map(function(q){return{lng:q[0],lat:q[1]}}),color:x.a.color,width:2,dashed:!!x.a.dashed}});
  map.getSource('lines').setData(fc((st.lines||[]).concat(outl).filter(function(l){return l.coords.length>1}).map(function(l){
    return{type:'Feature',properties:{c:l.color,w:l.width||5,d:!!l.dashed},geometry:{type:'LineString',coordinates:l.coords.map(function(p){return[p.lng,p.lat]})}}})));
  map.getSource('pins').setData(fc((st.pins||[]).map(function(p){
    var pr={id:p.id,c:p.color,b:!!p.big,s:p.id===st.selectedId};if(p.label)pr.l=p.label;if(p.minor)pr.m=1;if(p.num)pr.n=p.num;
    return{type:'Feature',properties:pr,geometry:{type:'Point',coordinates:[p.lng,p.lat]}}})));
  map.getSource('user').setData(fc(st.user?[{type:'Feature',properties:{},geometry:{type:'Point',coordinates:[st.user.lng,st.user.lat]}}]:[]));
  var tilt=null,start=threeD===null;
  if(st.threeD!==threeD){tilt={pitch:st.threeD?55:0,bearing:st.threeD?(start?-20:map.getBearing()):0};threeD=st.threeD}
  if(first||st.fitKey!==lastFit){lastFit=st.fitKey;fit(st,!first,tilt)}
  else if(tilt)map.easeTo({pitch:tilt.pitch,bearing:tilt.bearing,duration:600});
  // +/− düğmeleri: toplam adım (zl) değiştikçe fark kadar yakınlaş; ilk durumda yalnız başlangıç alınır
  if(st.zl!=null&&st.zl!==lastZoom){var dz=lastZoom==null?0:st.zl-lastZoom;lastZoom=st.zl;if(dz)map.easeTo({zoom:map.getZoom()+dz,duration:300})}
  if(st.recenter&&st.recenter!==lastRecenter){lastRecenter=st.recenter;if(st.user)map.easeTo({center:[st.user.lng,st.user.lat],zoom:Math.max(map.getZoom(),16.5),padding:padOf(st),duration:600})}
}
// Çerçeveleme payı. Haritaya kalıcı verilir: "konumuma git", +/− ve döndürme görünen alanın (üst çubuk ve alt pencere
// dışında kalan yerin) ortasına göre çalışır.
function padOf(st){
  var p=st.padding||{top:40,bottom:40,left:40,right:40},c=map.getContainer(),w=c.clientWidth,h=c.clientHeight;
  var q={top:p.top,bottom:p.bottom,left:p.left,right:p.right};
  if(q.top+q.bottom>h-60){var k=Math.max(0,h-60)/(q.top+q.bottom);q.top*=k;q.bottom*=k}
  if(q.left+q.right>w-60)q.left=q.right=Math.min(20,w/4);
  return q;
}
// İğnenin ekranda kapladığı yer (px); adı yazılıyorsa adı da sığsın
function room(p,st){
  if(!p.label||!(p.big||p.id===st.selectedId))return{x:12,up:12,dn:12};
  if(!ruler){ruler=document.createElement('canvas').getContext('2d');ruler.font='bold '+CFG.pin+'px sans-serif'}
  var n=ruler.measureText(p.label).width;
  return{x:Math.min(CFG.pin*6.2,n/2+4),up:Math.round(CFG.pin*(n>CFG.pin*11.5?4:2.8)),dn:12};
}
function camera(){return{center:map.getCenter(),zoom:map.getZoom(),pitch:map.getPitch(),bearing:map.getBearing(),padding:map.getPadding()}}
// Bütün noktaları görünen alana sığdırır. Eğik (3D) bakışta yakındaki noktalar büyüyüp kenardan taştığı için düz hesap
// yetmez: önce düz hesapla yerleşir, sonra noktaların ekrandaki yerine bakıp birkaç adımda düzeltir.
function fit(st,anim,tilt){
  var pts=[],pins=st.pins||[],dot={x:12,up:12,dn:12};
  function add(p,r){pts.push({c:[p.lng,p.lat],x:r.x,up:r.up,dn:r.dn})}
  function at(p){var r=dot;pins.forEach(function(q){if(Math.abs(q.lat-p.lat)<1e-6&&Math.abs(q.lng-p.lng)<1e-6){var n=room(q,st);if(n.x>r.x)r=n}});return r}
  if(st.fitTo&&st.fitTo.length)st.fitTo.forEach(function(p){add(p,at(p))});
  else{
    pins.forEach(function(p){add(p,room(p,st))});
    (st.lines||[]).forEach(function(l){l.coords.forEach(function(p){add(p,{x:4,up:4,dn:4})})});
  }
  if(st.user&&(st.fitUser||!pts.length))add(st.user,{x:18,up:18,dn:18});
  if(!pts.length&&st.center)add(st.center,dot);
  if(!pts.length){if(tilt)map.jumpTo(tilt);return}
  var b=new maplibregl.LngLatBounds(pts[0].c,pts[0].c);pts.forEach(function(p){b.extend(p.c)});
  var sw=b.getSouthWest(),ne=b.getNorthEast(),max=Math.abs(ne.lat-sw.lat)<0.002&&Math.abs(ne.lng-sw.lng)<0.002?16.5:17.5;
  var c=map.getContainer(),w=c.clientWidth,h=c.clientHeight,pad=padOf(st),was=camera(),turn=tilt||was;
  fitSize=[w,h];
  map.jumpTo({center:b.getCenter(),zoom:max,pitch:turn.pitch,bearing:turn.bearing,padding:pad});
  if(w<80||h<80)return;
  var cam=map.cameraForBounds(b,{bearing:turn.bearing,maxZoom:max});
  if(cam)map.jumpTo({center:cam.center,zoom:cam.zoom});
  for(var i=0;i<8;i++){
    var x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
    pts.forEach(function(p){var q=map.project(p.c);x0=Math.min(x0,q.x-p.x);x1=Math.max(x1,q.x+p.x);y0=Math.min(y0,q.y-p.up);y1=Math.max(y1,q.y+p.dn)});
    var k=Math.min((w-pad.left-pad.right)/(x1-x0),(h-pad.top-pad.bottom)/(y1-y0));
    map.jumpTo({center:map.unproject([(x0+x1)/2,(y0+y1)/2]),zoom:Math.min(max,map.getZoom()+Math.log(k)/Math.LN2)});
  }
  if(anim){var to=camera();map.jumpTo(was);to.duration=600;map.easeTo(to)}
}
window.matafSet=function(st){var first=state===null;apply(st,first)};
window.matafWake=function(){if(map){map.resize();map.triggerRepaint()}};
window.addEventListener('resize',function(){
  if(!map)return;map.resize();
  // Sayfa daha boyut almadan çerçevelendiyse (sekme geçişinde 0 px) gerçek boyutla yeniden
  if(ready&&state&&fitSize&&(fitSize[0]<80||fitSize[1]<80))fit(state,false);
});
loadLib(0);
</script></body></html>`;
}
