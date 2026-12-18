#!/usr/bin/env python3
"""CI icin gecici App Store imzasi.

setup  : App Store Connect API ile gecici bir dagitim sertifikasi ve App Store
         profili olusturur, gecici anahtarliga kurar, App hedefinin Release
         ayarlarini elle imzaya cevirir ve ExportOptions.plist'i yazar.
cleanup: Olusturulan profili siler ve sertifikayi iptal eder. Magazaya ya da
         TestFlight'a yuklenmis surumler bundan etkilenmez.

Gereken ortam degiskenleri: KEY_ID, ISSUER_ID, TEAM_ID, KEY_PATH, RUNNER_TEMP
"""
import base64, json, os, plistlib, re, subprocess, sys, time
import jwt, requests

API = 'https://api.appstoreconnect.apple.com/v1'
BUNDLE = 'com.yaylacigames.copstik'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.environ.get('RUNNER_TEMP', '/tmp')
STATE = os.path.join(TMP, 'asc_sign_state.json')
KC = os.path.join(TMP, 'ci-sign.keychain-db')
KCPW = 'ci-temp-pass'


def tok():
    key = open(os.environ['KEY_PATH']).read()
    now = int(time.time())
    return jwt.encode({'iss': os.environ['ISSUER_ID'], 'iat': now, 'exp': now + 900,
                       'aud': 'appstoreconnect-v1'}, key, algorithm='ES256',
                      headers={'kid': os.environ['KEY_ID']})


def api(method, path, body=None, ok=(200, 201, 204)):
    r = requests.request(method, API + path, json=body,
                         headers={'Authorization': 'Bearer ' + tok()})
    if r.status_code not in ok:
        print(method, path, r.status_code, r.text[:800])
        sys.exit(1)
    return r.json() if r.text else {}


def sh(*a, **k):
    return subprocess.run(a, check=True, **k)


def setup():
    run = os.environ.get('GITHUB_RUN_ID', str(int(time.time())))
    st = {}
    # 1) anahtar + CSR
    keyp, csrp = os.path.join(TMP, 'dist.key'), os.path.join(TMP, 'dist.csr')
    sh('openssl', 'genrsa', '-out', keyp, '2048')
    sh('openssl', 'req', '-new', '-key', keyp, '-out', csrp, '-subj', '/CN=CI Distribution/C=TR')
    csr = open(csrp).read()
    # 2) sertifika
    c = api('POST', '/certificates', {'data': {'type': 'certificates', 'attributes': {
        'certificateType': 'DISTRIBUTION', 'csrContent': csr}}})['data']
    st['cert'] = c['id']
    json.dump(st, open(STATE, 'w'))
    cer = os.path.join(TMP, 'dist.cer')
    open(cer, 'wb').write(base64.b64decode(c['attributes']['certificateContent']))
    print('Sertifika olusturuldu:', c['attributes'].get('name'), c['attributes'].get('expirationDate'))
    # 3) p12 + gecici anahtarlik
    pem = os.path.join(TMP, 'dist.pem')
    sh('openssl', 'x509', '-inform', 'DER', '-in', cer, '-out', pem)
    p12 = os.path.join(TMP, 'dist.p12')
    base = ['openssl', 'pkcs12', '-export', '-inkey', keyp, '-in', pem, '-out', p12, '-passout', 'pass:' + KCPW]
    if subprocess.run(base[:3] + ['-legacy'] + base[3:], capture_output=True).returncode != 0:
        sh(*base)
    subprocess.run(['security', 'delete-keychain', KC], capture_output=True)
    sh('security', 'create-keychain', '-p', KCPW, KC)
    sh('security', 'set-keychain-settings', '-lut', '21600', KC)
    sh('security', 'unlock-keychain', '-p', KCPW, KC)
    sh('security', 'import', p12, '-P', KCPW, '-A', '-t', 'cert', '-f', 'pkcs12', '-k', KC)
    sh('security', 'set-key-partition-list', '-S', 'apple-tool:,apple:,codesign:', '-s', '-k', KCPW, KC,
       stdout=subprocess.DEVNULL)
    cur = subprocess.run(['security', 'list-keychains', '-d', 'user'], capture_output=True, text=True).stdout
    kcs = [x.strip().strip('"') for x in cur.split() if x.strip()]
    sh('security', 'list-keychains', '-d', 'user', '-s', KC, *kcs)
    for f in (keyp, p12):
        os.remove(f)
    # 4) profil
    b = api('GET', '/bundleIds?filter[identifier]=' + BUNDLE)['data']
    b = [x for x in b if x['attributes']['identifier'] == BUNDLE][0]
    name = 'Copstik CI AppStore ' + run
    p = api('POST', '/profiles', {'data': {'type': 'profiles', 'attributes': {
        'name': name, 'profileType': 'IOS_APP_STORE'}, 'relationships': {
        'bundleId': {'data': {'type': 'bundleIds', 'id': b['id']}},
        'certificates': {'data': [{'type': 'certificates', 'id': c['id']}]}}}})['data']
    st['profile'] = p['id']
    json.dump(st, open(STATE, 'w'))
    content = base64.b64decode(p['attributes']['profileContent'])
    uuid = p['attributes']['uuid']
    for d in ('~/Library/MobileDevice/Provisioning Profiles',
              '~/Library/Developer/Xcode/UserData/Provisioning Profiles'):
        d = os.path.expanduser(d)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, uuid + '.mobileprovision'), 'wb').write(content)
    print('Profil olusturuldu:', name)
    # 5) yalnizca App hedefinin Release ayarlari
    pb = os.path.join(ROOT, 'ios', 'App', 'App.xcodeproj', 'project.pbxproj')
    s = open(pb).read()
    team = os.environ['TEAM_ID']

    def fix(m):
        blk = m.group(0)
        if 'PRODUCT_BUNDLE_IDENTIFIER = %s;' % BUNDLE not in blk or 'name = Release;' not in blk:
            return blk
        blk = re.sub(r'\s*(CODE_SIGN_STYLE|CODE_SIGN_IDENTITY|"CODE_SIGN_IDENTITY\[sdk=iphoneos\*\]"|'
                     r'PROVISIONING_PROFILE_SPECIFIER|DEVELOPMENT_TEAM) = [^;]*;', '', blk)
        add = ('\n\t\t\t\tCODE_SIGN_STYLE = Manual;\n\t\t\t\tCODE_SIGN_IDENTITY = "Apple Distribution";'
               '\n\t\t\t\tDEVELOPMENT_TEAM = %s;\n\t\t\t\tPROVISIONING_PROFILE_SPECIFIER = "%s";' % (team, name))
        return blk.replace('buildSettings = {', 'buildSettings = {' + add, 1)

    s2, n = re.subn(r'\{\s*isa = XCBuildConfiguration;.*?name = \w+;\s*\}', fix, s, flags=re.S)
    if s2 == s:
        print('App Release ayari bulunamadi')
        sys.exit(1)
    open(pb, 'w').write(s2)
    # 6) ExportOptions
    eo = os.path.join(ROOT, 'ExportOptions.plist')
    d = plistlib.load(open(eo, 'rb'))
    d.update({'signingStyle': 'manual', 'teamID': team, 'signingCertificate': 'Apple Distribution',
              'provisioningProfiles': {BUNDLE: name}})
    plistlib.dump(d, open(eo, 'wb'))
    gh = os.environ.get('GITHUB_ENV')
    if gh:
        open(gh, 'a').write('SIGN_KEYCHAIN=%s\n' % KC)


def cleanup():
    if not os.path.exists(STATE):
        print('Temizlenecek bir sey yok')
        return
    st = json.load(open(STATE))
    if st.get('profile'):
        api('DELETE', '/profiles/' + st['profile'], ok=(204, 404))
        print('Profil silindi')
    if st.get('cert'):
        api('DELETE', '/certificates/' + st['cert'], ok=(204, 404))
        print('Gecici sertifika iptal edildi')
    subprocess.run(['security', 'delete-keychain', KC], capture_output=True)
    os.remove(STATE)


if __name__ == '__main__':
    {'setup': setup, 'cleanup': cleanup}[sys.argv[1]]()
