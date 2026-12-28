/* Çöpstik · ödüllü reklam köprüsü (AdMob, yalnızca iOS uygulaması).
   Oyun window.ADS'i kullanır: ok() reklam hazır mı · wait(ms) hazır olana kadar en çok ms bekler, true/false döner ·
   show() ödül kazanıldıysa true, oyuncu yarıda kapattıysa false, reklam hiç açılamadıysa null döner. */
(function(){
  var C=window.Capacitor,A=C&&C.Plugins&&C.Plugins.AdMob;
  if(!A){window.ADS={ok:function(){return false},wait:function(){return Promise.resolve(false)},show:function(){return Promise.resolve(false)}};return}
  var cfg=window.ADCFG||{},TEST='ca-app-pub-3940256099942544/1712485313';
  var unit=cfg.rewardedId||TEST,testing=!cfg.rewardedId;
  var ready=false,loading=false,inited=false,npa=true,showing=false,old=0,tekrar=0,bekci=0; // yüklü reklam ~1 saatte eskir, 50 dakikada bir yenilenir
  // tanı: adımlar ve hatalar; yalnızca deneme derlemesinde (ios-config.json adTani) ekrana yazılır
  var t0=Date.now(),iz=[],istek=0,hata='yok';
  function not(x){iz.push(((Date.now()-t0)/1000).toFixed(1)+' sn · '+x);if(iz.length>14)iz.splice(6,1)}
  function neden(e){return e?[e.code,e.message||e.errorMessage].filter(Boolean).join(' · ')||String(e):'bilinmiyor'}
  // yanıt vermeyen bir adım reklamları tamamen durdurmasın
  function sureli(p,ms,ad){return new Promise(function(res){var z=setTimeout(function(){not(ad+': yanıt yok');res(null)},ms);
    Promise.resolve().then(p).then(function(v){clearTimeout(z);not(ad+': '+(v&&v.status||'tamam'));res(v)},function(e){clearTimeout(z);not(ad+': HATA '+neden(e));res(null)})})}
  function load(){if(!inited||ready||loading)return;loading=true;clearTimeout(tekrar);clearTimeout(bekci);
    istek++;bekci=setTimeout(function(){hata='istek yanıtsız kaldı';not(hata);loading=false;load()},60000); // yanıt hiç gelmezse takılı kalma
    A.prepareRewardVideoAd({adId:unit,isTesting:testing,npa:npa}).then(function(){ready=true;hata='yok';not('reklam yüklendi');loading=false;clearTimeout(bekci);clearTimeout(tekrar);clearTimeout(old);old=setTimeout(function(){if(!showing){ready=false;load()}},50*60000);document.dispatchEvent(new Event('adready'))},function(e){hata=neden(e);not('istek '+istek+': HATA '+hata);loading=false;clearTimeout(bekci);clearTimeout(tekrar);tekrar=setTimeout(load,30000)})}
  function init(){
    sureli(function(){return A.requestConsentInfo()},8000,'onay bilgisi')
    .then(function(ci){if(ci&&ci.isConsentFormAvailable&&ci.status==='REQUIRED')return A.showConsentForm().catch(function(){})})
    .then(function(){return sureli(function(){return A.trackingAuthorizationStatus()},4000,'izleme izni')})
    .then(function(t){if(t&&t.status==='notDetermined')return A.requestTrackingAuthorization().catch(function(){}).then(function(){return sureli(function(){return A.trackingAuthorizationStatus()},4000,'izleme izni')});return t})
    .then(function(t){npa=!(t&&t.status==='authorized');return sureli(function(){return A.initialize({maxAdContentRating:'ParentalGuidance',initializeForTesting:testing})},12000,'AdMob başlatma')})
    .then(function(){inited=true;load()},function(){inited=true;load()})}
  function show(){if(!ready||showing)return Promise.resolve(false);ready=false;showing=true;
    return new Promise(function(res){var rew=false,fin=false,hs=[];
      function done(v){if(fin)return;fin=true;showing=false;hs.forEach(function(h){try{h.remove()}catch(e){}});setTimeout(load,500);res(v)}
      Promise.all([
        A.addListener('onRewardedVideoAdReward',function(){rew=true}),
        A.addListener('onRewardedVideoAdDismissed',function(){setTimeout(function(){done(rew)},300)}),
        A.addListener('onRewardedVideoAdFailedToShow',function(){done(rew||null)})
      ]).then(function(a){hs=a;return A.showRewardVideoAd({adId:unit}).then(function(){rew=true},function(e){done(/CANCEL/.test(String(e&&e.code))?false:null)})},function(){done(null)})})}
  function wait(ms){load();return new Promise(function(res){if(ready&&!showing)return res(true);
    function gel(){bit(true)}function bit(v){clearTimeout(z);document.removeEventListener('adready',gel);res(v)}
    var z=setTimeout(function(){bit(ready&&!showing)},ms);document.addEventListener('adready',gel)})}
  var kutu=null;
  function tani(){if(!cfg.tani||kutu)return;var test='deneniyor…';
    kutu=document.createElement('div');kutu.style.cssText='position:fixed;left:10px;right:10px;top:max(54px,env(safe-area-inset-top));z-index:2147483000;background:#fff;color:#1d1a26;border-radius:14px;padding:14px;font:500 13px/1.45 -apple-system,sans-serif;text-align:left;box-shadow:0 12px 40px rgba(0,0,0,.5);max-height:70vh;overflow:auto';
    var b=document.createElement('b'),p=document.createElement('pre'),x=document.createElement('button');b.textContent='Reklam tanısı (ekran görüntüsünü al)';
    p.style.cssText='white-space:pre-wrap;overflow-wrap:anywhere;margin:8px 0;font:500 12px/1.45 ui-monospace,Menlo,monospace';x.textContent='Kapat';x.style.cssText='width:100%;min-height:44px;border:0;border-radius:10px;background:#1d1a26;color:#fff;font:700 15px -apple-system,sans-serif';
    function yaz(){p.textContent='Sürüm: '+(cfg.surum||'?')+' · internet: '+(navigator.onLine?'var':'yok')+'\nReklam birimi: …'+unit.slice(-10)+'\nGönderilen istek: '+istek+'\nSon hata: '+hata+'\nGoogle deneme reklamı: '+test+'\n\n'+iz.join('\n')}
    ['pointerdown','touchstart','touchend','mousedown','click'].forEach(function(t){kutu.addEventListener(t,function(e){e.stopPropagation()})});
    x.onclick=function(){kutu.remove();kutu=null};kutu.append(b,p,x);document.body.appendChild(kutu);yaz();
    // aynı uygulama Google'ın herkese açık deneme reklamını alabiliyor mu: alıyorsa sorun hesapta ya da reklam biriminde
    sureli(function(){return A.prepareRewardVideoAd({adId:TEST,isTesting:true}).then(function(){test='GELDİ'},function(e){test='GELMEDİ · '+neden(e)})},20000,'deneme reklamı').then(function(){if(test==='deneniyor…')test='yanıt yok';if(kutu)yaz()})}
  window.ADS={app:true,tani:tani,ok:function(){return ready&&!showing},wait:wait,show:show};
  if(document.readyState==='complete')setTimeout(init,1500);else addEventListener('load',function(){setTimeout(init,1500)});
})();
