/* Çöpstik · ödüllü reklam köprüsü (AdMob, yalnızca iOS uygulaması).
   Oyun window.ADS.ok() ve window.ADS.show() kullanır; show() ödül kazanıldıysa true döner. */
(function(){
  var C=window.Capacitor,A=C&&C.Plugins&&C.Plugins.AdMob;
  if(!A){window.ADS={ok:function(){return false},show:function(){return Promise.resolve(false)}};return}
  var cfg=window.ADCFG||{},TEST='ca-app-pub-3940256099942544/1712485313';
  var unit=cfg.rewardedId||TEST,testing=!cfg.rewardedId;
  var ready=false,loading=false,inited=false,npa=true,showing=false,old=0; // yüklü reklam ~1 saatte eskir, 50 dakikada bir yenilenir
  function load(){if(!inited||ready||loading)return;loading=true;
    A.prepareRewardVideoAd({adId:unit,isTesting:testing,npa:npa}).then(function(){ready=true;loading=false;clearTimeout(old);old=setTimeout(function(){if(!showing){ready=false;load()}},50*60000);document.dispatchEvent(new Event('adready'))},function(){loading=false;setTimeout(load,30000)})}
  function init(){
    Promise.resolve().then(function(){return A.requestConsentInfo().catch(function(){return null})})
    .then(function(ci){if(ci&&ci.isConsentFormAvailable&&ci.status==='REQUIRED')return A.showConsentForm().catch(function(){})})
    .then(function(){return A.trackingAuthorizationStatus().catch(function(){return null})})
    .then(function(t){if(t&&t.status==='notDetermined')return A.requestTrackingAuthorization().catch(function(){})})
    .then(function(){return A.trackingAuthorizationStatus().catch(function(){return null})})
    .then(function(t){npa=!(t&&t.status==='authorized');return A.initialize({maxAdContentRating:'ParentalGuidance',initializeForTesting:testing})})
    .then(function(){inited=true;load()},function(){inited=true;load()})}
  function show(){if(!ready||showing)return Promise.resolve(false);ready=false;showing=true;
    return new Promise(function(res){var rew=false,fin=false,hs=[];
      function done(v){if(fin)return;fin=true;showing=false;hs.forEach(function(h){try{h.remove()}catch(e){}});setTimeout(load,500);res(v)}
      Promise.all([
        A.addListener('onRewardedVideoAdReward',function(){rew=true}),
        A.addListener('onRewardedVideoAdDismissed',function(){setTimeout(function(){done(rew)},300)}),
        A.addListener('onRewardedVideoAdFailedToShow',function(){done(false)})
      ]).then(function(a){hs=a;return A.showRewardVideoAd().then(function(){rew=true},function(){done(false)})},function(){done(false)})})}
  window.ADS={ok:function(){return ready&&!showing},show:show};
  if(document.readyState==='complete')setTimeout(init,1500);else addEventListener('load',function(){setTimeout(init,1500)});
})();
