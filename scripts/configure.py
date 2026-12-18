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
print('iOS ayarları uygulandı · Google girişi:', 'açık' if cid else 'kapalı (iosClientId boş)')
