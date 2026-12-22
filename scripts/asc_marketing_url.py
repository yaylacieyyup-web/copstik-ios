"""App Store Connect: yayındaki sürümün Marketing URL alanını yazar. Sürüm açmaz, göndermez."""
import os, sys, time, jwt, requests
URL = os.environ["MARKETING_URL"]
API = "https://api.appstoreconnect.apple.com/v1"
now = int(time.time())
T = jwt.encode({"iss": os.environ["ISSUER_ID"], "iat": now, "exp": now + 900, "aud": "appstoreconnect-v1"},
               os.environ["KEY_P8"], algorithm="ES256", headers={"kid": os.environ["KEY_ID"], "typ": "JWT"})
def req(m, p, body=None):
    return requests.request(m, API + p, headers={"Authorization": "Bearer " + T}, json=body, timeout=60)
def get(p):
    r = req("GET", p)
    if r.status_code != 200: print("HATA", p, r.status_code, r.text[:1500]); sys.exit(1)
    return r.json()["data"]
app = get(f"/apps?filter[bundleId]={os.environ['BUNDLE']}")[0]["id"]
vs = get(f"/apps/{app}/appStoreVersions?filter[platform]=IOS&limit=20")
for v in vs: print("sürüm", v["attributes"]["versionString"], v["attributes"]["appStoreState"])
live = next((v for v in vs if v["attributes"]["appStoreState"] == "READY_FOR_SALE"), None)
if not live: print("Yayında sürüm yok"); sys.exit(1)
print("Hedef:", live["attributes"]["versionString"])
bad = 0
for l in get(f"/appStoreVersions/{live['id']}/appStoreVersionLocalizations"):
    a = l["attributes"]; print(a["locale"], "önce:", a["marketingUrl"], "| destek:", a["supportUrl"])
    r = req("PATCH", f"/appStoreVersionLocalizations/{l['id']}", {"data": {"type": "appStoreVersionLocalizations",
            "id": l["id"], "attributes": {"marketingUrl": URL}}})
    if r.status_code == 200: print("  sonra:", r.json()["data"]["attributes"]["marketingUrl"])
    else: bad = 1; print("  REDDEDİLDİ", r.status_code, r.text[:1500])
sys.exit(bad)
