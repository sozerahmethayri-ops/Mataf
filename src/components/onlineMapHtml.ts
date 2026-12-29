// Uygulama içi online harita: WebView içinde MapLibre GL JS + OpenFreeMap vektör karoları (OSM verisi, anahtarsız).
// Sayfa, uygulamadan `window.matafSet(durum)` ile noktaları/çizgileri alır; dokunuşları postMessage ile geri yollar.
export const MAPLIBRE_VERSION = '5.24.1';
/** Arapça yazıyı birleştirip sağdan sola dizen eklenti (gömülü dosyanın içinde, tools/maplibre/build.mjs) */
export const RTL_VERSION = '0.3.0';

export type OnlineMapTheme = {
  dark: boolean; bg: string; ink: string; user: string; building: string;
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
    ink: th.ink,
    halo: th.bg,
    user: th.user,
    building: th.building,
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
<style>html,body,#m{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:${th.bg}}
.maplibregl-ctrl-attrib{font:10px sans-serif}.maplibregl-ctrl-bottom-left{display:none}</style>${th.lib ?? ''}</head>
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
// Kâğıt tonu: karo stilinin zemin, su, yol ve bina renkleri paletin harita zeminine (CFG.halo = C.mapGround) çekilir;
// harita sayfanın devamı gibi durur. Yazılar, iğneler, rota ve konum noktası kendi renginde kalır.
// Açık stilin zemini #F8F4F0'dır, çarpılır; koyu stilinki neredeyse siyahtır (12,12,12), toplanarak kaldırılır.
var PAPER=(function(){
  var g=[1,3,5].map(function(i){return parseInt(CFG.halo.slice(i,i+2),16)}),base=[248,244,240],mean=(g[0]+g[1]+g[2])/3;
  if(!CFG.dark)return g.map(function(v,i){return Math.min(1.04,v/base[i])}).concat([0,0,0]);
  var m=g.map(function(v){return 0.75+0.25*v/mean});
  return m.concat(g.map(function(v,i){return v-12*m[i]}));
})();
function paperColor(s){
  var m,r,g,b,a=1;
  if((m=/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(s))){var h=m[1].length===3?m[1].replace(/./g,'$&$&'):m[1];r=parseInt(h.slice(0,2),16);g=parseInt(h.slice(2,4),16);b=parseInt(h.slice(4,6),16)}
  else if((m=/^rgba?\\(([^)]+)\\)$/i.exec(s))){var p=m[1].split(/[\\s,/]+/).map(parseFloat);r=p[0];g=p[1];b=p[2];if(p.length>3)a=p[3]}
  else if((m=/^hsla?\\(([^)]+)\\)$/i.exec(s))){
    var q=m[1].split(/[\\s,/]+/).map(parseFloat),H=((q[0]%360)+360)%360/30,S=q[1]/100,L=q[2]/100,A=S*Math.min(L,1-L);if(q.length>3)a=q[3];
    var f=function(n){var k=(n+H)%12;return 255*(L-A*Math.max(-1,Math.min(k-3,9-k,1)))};r=f(0);g=f(8);b=f(4)}
  else return s;
  if(!isFinite(r+g+b+a))return s;
  var c=function(v,i){return Math.round(Math.max(0,Math.min(255,v*PAPER[i]+PAPER[i+3])))};
  return 'rgba('+c(r,0)+','+c(g,1)+','+c(b,2)+','+a+')';
}
function paperDeep(v){
  if(typeof v==='string')return paperColor(v);
  if(Array.isArray(v))return v.map(paperDeep);
  if(v&&typeof v==='object'){var o={};for(var k in v)o[k]=paperDeep(v[k]);return o}
  return v;
}
function onPaper(old,st){
  try{return Object.assign({},st,{layers:st.layers.map(function(l){
    if(!l.paint||l.type==='symbol')return l;
    var p={};for(var k in l.paint)p[k]=/-color$/.test(k)?paperDeep(l.paint[k]):l.paint[k];
    return Object.assign({},l,{paint:p})})})}
  catch(e){post({t:'log',m:'kâğıt tonu: '+e.message});return st}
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
    map.setStyle(CFG.style,{transformStyle:onPaper});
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
        paint:{'fill-extrusion-color':CFG.building,'fill-extrusion-height':['coalesce',['get','render_height'],6],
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
      paint:{'text-color':CFG.ink,'text-halo-color':CFG.halo,'text-halo-width':1.6}});
    map.addLayer({id:'pins-label',type:'symbol',source:'pins',filter:['all',['has','l'],['any',['get','s'],['get','b']]],
      layout:{'text-field':['get','l'],'text-font':['Noto Sans Bold'],'text-size':13,'text-offset':[0,-1.4],'text-anchor':'bottom','text-max-width':12},
      paint:{'text-color':CFG.ink,'text-halo-color':CFG.halo,'text-halo-width':1.8}});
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
  if(!ruler){ruler=document.createElement('canvas').getContext('2d');ruler.font='bold 13px sans-serif'}
  var n=ruler.measureText(p.label).width;
  return{x:Math.min(80,n/2+4),up:n>150?52:36,dn:12};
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
