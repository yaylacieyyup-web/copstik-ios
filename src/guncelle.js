/* Yeni sürüm penceresi (yalnızca iOS uygulaması).
   App Store'daki sürüm uygulamadakinden yeniyse açılışta bir kez sorar. Oyunun ortasında asla çıkmaz:
   oyuncu ekrana dokunduysa sonuç saklanır, bir sonraki açılışta gösterilir.
   __SURUM__ ve __APPID__ değerlerini scripts/configure.py doldurur. */
(function(){
  var SURUM='__SURUM__',ID='__APPID__',RENK='__RENK__',C=window.Capacitor;
  if(!C||!C.isNativePlatform||!C.isNativePlatform())return;
  try{if(sessionStorage.getItem('gnc'))return;sessionStorage.setItem('gnc','1')}catch(e){}
  var K='guncelle-1',GUN=864e5,st={};
  try{st=JSON.parse(localStorage.getItem(K))||{}}catch(e){}
  function yaz(){try{localStorage.setItem(K,JSON.stringify(st))}catch(e){}}
  function yeni(a,b){a=String(a).split('.');b=String(b).split('.');
    for(var i=0;i<Math.max(a.length,b.length);i++){var d=(parseInt(a[i],10)||0)-(parseInt(b[i],10)||0);if(d)return d>0}return false}
  var dokundu=false,acik=false,ev=['pointerdown','touchstart'];
  function iz(){dokundu=true}
  ev.forEach(function(t){addEventListener(t,iz,{capture:true,passive:true})});
  // mağazada en az 1 gündür duruyorsa sor: ilk saatlerde App Store'da "Güncelle" düğmesi çıkmayabiliyor
  function gerek(){return !acik&&!dokundu&&/^\d+(\.\d+)*$/.test(st.v||'')&&yeni(st.v,SURUM)&&Date.now()-st.t>GUN&&!(st.sonra===st.v&&Date.now()-st.sz<3*GUN)}
  function goster(){if(!gerek())return;acik=true;
    var en=/^en/i.test(document.documentElement.lang||''),
        M=en?['New version is ready','Get the latest improvements from the App Store. Your progress is kept.','Update','Later']
            :['Yeni sürüm hazır','Yenilikleri App Store’dan alabilirsin. Kaydın silinmez.','Güncelle','Sonra'];
    function el(t,css,yazi){var x=document.createElement(t);x.style.cssText=css;if(yazi)x.textContent=yazi;return x}
    var F='font-family:inherit;letter-spacing:normal;text-transform:none;text-align:center;',
        o=el('div','position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;padding:24px;background:rgba(10,8,16,.62);touch-action:none;'+F),
        k=el('div','box-sizing:border-box;width:100%;max-width:310px;padding:24px 20px 14px;border-radius:20px;background:#fff;color:#1d1a26;box-shadow:0 18px 50px rgba(0,0,0,.4)'),
        b=el('h2','margin:0 0 8px;font-size:20px;line-height:1.25;font-weight:700;color:#1d1a26;'+F,M[0]),
        p=el('p','margin:0 0 18px;font-size:15px;line-height:1.45;font-weight:400;color:#55505f;'+F,M[1]),
        D='display:block;box-sizing:border-box;width:100%;min-height:48px;margin:0;border:0;border-radius:14px;font-size:16px;font-weight:700;cursor:pointer;'+F,
        g=el('button',D+'background:'+RENK+';color:#fff',M[2]),s=el('button',D+'margin-top:4px;background:transparent;color:#55505f',M[3]);
    o.setAttribute('role','dialog');o.setAttribute('aria-modal','true');o.setAttribute('aria-label',M[0]);g.type=s.type='button';
    ['pointerdown','pointerup','pointermove','touchstart','touchmove','touchend','mousedown','mouseup','click','keydown','keyup'].forEach(function(t){o.addEventListener(t,function(e){e.stopPropagation()})});
    function kapat(){st.sonra=st.v;st.sz=Date.now();yaz();o.remove()}
    s.onclick=kapat;g.onclick=function(){kapat();window.open('https://apps.apple.com/app/id'+ID,'_blank')};
    k.append(b,p,g,s);o.appendChild(k);document.body.appendChild(o)}
  function sor(ulke){return fetch('https://itunes.apple.com/lookup?id='+ID+'&country='+ulke,{cache:'no-store',credentials:'omit'}).then(function(r){return r.json()}).then(function(j){return j.results&&j.results[0]})}
  function basla(){goster();
    sor('tr').then(function(x){return x||sor('us')}).then(function(x){if(!x)return;st.v=String(x.version);st.t=Date.parse(x.currentVersionReleaseDate)||Date.now();yaz();goster()}).catch(function(){})}
  if(document.readyState==='complete')setTimeout(basla,900);else addEventListener('load',function(){setTimeout(basla,900)});
})();
