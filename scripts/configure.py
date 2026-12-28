#!/usr/bin/env python3
"""iOS projesini ayarlar: Info.plist, Apple ile Giriş izni, Google URL şeması, ikon.
`npx cap sync ios` sonrasında (yerelde ve GitHub Actions'ta) çalıştırılır. Tekrar çalıştırmak güvenlidir."""
import json, os, plistlib, re, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(R, 'ios-config.json')))
app = os.path.join(R, 'ios', 'App', 'App')

p = os.path.join(app, 'Info.plist')
d = plistlib.load(open(p, 'rb'))
d['CFBundleDisplayName'] = 'Çöpstik'
d['CFBundleDevelopmentRegion'] = 'tr'
d['CFBundleLocalizations'] = ['tr', 'en']
d['ITSAppUsesNonExemptEncryption'] = False
d['UIRequiredDeviceCapabilities'] = ['arm64']
d['UIStatusBarHidden'] = True
d['UIViewControllerBasedStatusBarAppearance'] = False
d['LSApplicationCategoryType'] = 'public.app-category.casual-games'
d['UISupportedInterfaceOrientations'] = ['UIInterfaceOrientationPortrait', 'UIInterfaceOrientationLandscapeLeft', 'UIInterfaceOrientationLandscapeRight']
cid = (cfg.get('iosClientId') or '').strip()
if cid:
    assert re.fullmatch(r'[0-9]+-[a-z0-9]+\.apps\.googleusercontent\.com', cid), 'iosClientId biçimi yanlış'
    rev = '.'.join(reversed(cid.split('.')))
    d['GIDClientID'] = cid
    d['CFBundleURLTypes'] = [{'CFBundleURLName': 'google', 'CFBundleURLSchemes': [rev]}]
else:
    d.pop('GIDClientID', None); d.pop('CFBundleURLTypes', None)
# Ödüllü reklam (AdMob): uygulama kimliği yoksa Google'ın test kimliği kullanılır
aid = (cfg.get('admobAppId') or '').strip() or 'ca-app-pub-3940256099942544~1458002511'
assert re.fullmatch(r'ca-app-pub-[0-9]{16}~[0-9]{10}', aid), 'admobAppId biçimi yanlış'
d['GADApplicationIdentifier'] = aid
d['NSUserTrackingUsageDescription'] = 'Sana daha uygun reklamlar göstermek için kullanılır. / Used to show you more relevant ads.'
SKAN = ['cstr6suwn9','4fzdc2evr5','2fnua5tdw4','ydx93a7ass','p78axxw29g','v72qych5uu','ludvb6z3bs','cp8zw746q7','3sh42y64q3','c6k4g5qg8m',
        's39g8k73mm','wg4vff78zm','3qy4746246','f38h382jlk','hs6bdukanm','mlmmfzh3r3','v4nxqhlyqp','wzmmz9fp6w','su67r6k2v3','yclnxrl5pm',
        't38b2kh725','7ug5zh24hu','gta9lk7p23','vutu7akeur','y5ghdn5j9k','v9wttpbfk9','n38lu8286q','47vhws6wlr','kbd757ywx3','9t245vhmpl',
        'a2p9lx4jpn','22mmun2rn5','44jx6755aq','k674qkevps','4468km3ulz','2u9pt9hc89','8s468mfl3y','klf5c3l5u5','ppxm28t8ap','kbmxgpxpgc',
        'uw77j35x4d','578prtvx9j','4dzt52r2t5','tl55sbb4fm','c3frkrj4fj','e5fvkxwrpn','8c4e2ghe7u','3rd42ekr43','97r2b46745','3qcr597p9d']
d['SKAdNetworkItems'] = [{'SKAdNetworkIdentifier': k + '.skadnetwork'} for k in SKAN]
plistlib.dump(d, open(p, 'wb'))

ent = {'com.apple.developer.applesignin': ['Default']}
plistlib.dump(ent, open(os.path.join(app, 'App.entitlements'), 'wb'))

pb = os.path.join(R, 'ios', 'App', 'App.xcodeproj', 'project.pbxproj')
s = open(pb).read()
if 'CODE_SIGN_ENTITLEMENTS' not in s:
    s, n = re.subn(r'(\n(\s*)CODE_SIGN_STYLE = Automatic;)', r'\n\2CODE_SIGN_ENTITLEMENTS = App/App.entitlements;\1', s)
    assert n == 2, n
s = re.sub(r'PRODUCT_BUNDLE_IDENTIFIER = [^;]+;', 'PRODUCT_BUNDLE_IDENTIFIER = %s;' % cfg['bundleId'], s)
s = re.sub(r'MARKETING_VERSION = [^;]+;', 'MARKETING_VERSION = %s;' % cfg.get('version', '1.0'), s)
s = re.sub(r'IPHONEOS_DEPLOYMENT_TARGET = [^;]+;', 'IPHONEOS_DEPLOYMENT_TARGET = 15.0;', s)
open(pb, 'w').write(s)

ic = os.path.join(app, 'Assets.xcassets', 'AppIcon.appiconset')
shutil.copy(os.path.join(R, 'res', 'icon-1024.png'), os.path.join(ic, 'AppIcon-512@2x.png'))
sp = os.path.join(app, 'Assets.xcassets', 'Splash.imageset')
for f in os.listdir(sp):
    if f.endswith('.png'):
        shutil.copy(os.path.join(R, 'res', 'splash-2732.png'), os.path.join(sp, f))
# Yeni sürüm penceresi: sürüm ve App Store kimliğiyle doldurulup her sayfanın sonuna eklenir
pub = os.path.join(app, 'public')
assert re.fullmatch(r'\d+(\.\d+)*', cfg['version']) and re.fullmatch(r'\d+', cfg['appStoreId']) and re.fullmatch(r'#[0-9a-f]{6}', cfg['guncelleRenk'])
if os.path.isdir(pub):
    # deneme derlemesi: reklam gelmezse nedenini ekrana yazar. Mağazaya giden derlemede adTani false olmalı
    ip = os.path.join(pub, 'index.html')
    h = open(ip, encoding='utf-8').read()
    if cfg.get('adTani') and 'ADCFG.tani' not in h:
        t = '<script src="ads.js"></script>'
        assert h.count(t) == 1
        open(ip, 'w', encoding='utf-8').write(h.replace(t, "<script>ADCFG.tani=true;ADCFG.surum='%s'</script>\n%s" % (cfg['version'], t)))
        print('DİKKAT: reklam tanısı açık, bu derleme mağazaya gönderilmez')
    g = open(os.path.join(R, 'src', 'guncelle.js'), encoding='utf-8').read()
    for a, b in (("'__SURUM__'", cfg['version']), ("'__APPID__'", cfg['appStoreId']), ("'__RENK__'", cfg['guncelleRenk'])):
        assert g.count(a) == 1, a
        g = g.replace(a, "'%s'" % b)
    open(os.path.join(pub, 'guncelle.js'), 'w', encoding='utf-8').write(g)
    for f in os.listdir(pub):
        if f.endswith('.html'):
            h = open(os.path.join(pub, f), encoding='utf-8').read()
            if 'src="guncelle.js"' not in h:
                i = h.rfind('</body>'); assert i > 0, f
                h = h[:i] + '<script src="guncelle.js"></script>\n' + h[i:]
                open(os.path.join(pub, f), 'w', encoding='utf-8').write(h)
    print('Yeni sürüm penceresi eklendi ·', cfg['version'])
print('iOS ayarları uygulandı · Google girişi:', 'açık' if cid else 'kapalı (iosClientId boş)', '· AdMob:', 'test' if aid.startswith('ca-app-pub-3940256099942544') else 'gerçek')
