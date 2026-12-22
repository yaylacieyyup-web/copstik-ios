"""App Store Connect: bekleyen sürümü yayına al, yeni sürümü aç, build bağla, incelemeye gönder."""
import os, sys, time, json, jwt, requests

KEY_ID, ISSUER, P8 = os.environ["KEY_ID"], os.environ["ISSUER_ID"], os.environ["KEY_P8"]
BUNDLE, VER, BUILD = os.environ["BUNDLE"], os.environ["VERSION"], os.environ["BUILD"]
RELEASE_PENDING = os.environ.get("RELEASE_PENDING") == "true"
SUBMIT = os.environ.get("SUBMIT") == "true"
MURL = os.environ.get("MARKETING_URL", "")
WN_TR, WN_EN = os.environ["WHATS_NEW_TR"], os.environ["WHATS_NEW_EN"]
API = "https://api.appstoreconnect.apple.com/v1"

def tok():
    now = int(time.time())
    return jwt.encode({"iss": ISSUER, "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      P8, algorithm="ES256", headers={"kid": KEY_ID, "typ": "JWT"})

def req(m, path, body=None, ok=(200, 201, 204)):
    url = path if path.startswith("http") else API + path
    r = requests.request(m, url, headers={"Authorization": "Bearer " + tok(), "Content-Type": "application/json"},
                         data=json.dumps(body) if body else None, timeout=60)
    if r.status_code not in ok:
        print(f"HATA {m} {path} -> {r.status_code}\n{r.text[:2000]}"); sys.exit(1)
    return r.json() if r.text else {}

app = req("GET", f"/apps?filter[bundleId]={BUNDLE}")["data"][0]; APP = app["id"]
print("Uygulama:", app["attributes"]["name"])

def versions():
    return req("GET", f"/apps/{APP}/appStoreVersions?filter[platform]=IOS&limit=20")["data"]

for v in versions():
    print("  sürüm", v["attributes"]["versionString"], v["attributes"]["appStoreState"])

# 1) Bekleyen sürüm varsa yayına al
for v in versions():
    if v["attributes"]["appStoreState"] == "PENDING_DEVELOPER_RELEASE" and v["attributes"]["versionString"] != VER:
        if not RELEASE_PENDING:
            print("Bekleyen sürüm var ama yayına alma kapalı; duruyorum."); sys.exit(1)
        req("POST", "/appStoreVersionReleaseRequests", {"data": {"type": "appStoreVersionReleaseRequests",
            "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": v["id"]}}}}})
        print("Yayına alındı:", v["attributes"]["versionString"])
        for _ in range(30):
            time.sleep(20)
            st = req("GET", f"/appStoreVersions/{v['id']}")["data"]["attributes"]["appStoreState"]
            print("   durum:", st)
            if st != "PENDING_DEVELOPER_RELEASE": break

# 2) Yeni sürüm
cur = next((v for v in versions() if v["attributes"]["versionString"] == VER), None)
if not cur:
    for i in range(10):
        r = requests.post(API + "/appStoreVersions", headers={"Authorization": "Bearer " + tok(), "Content-Type": "application/json"},
            data=json.dumps({"data": {"type": "appStoreVersions", "attributes": {"platform": "IOS", "versionString": VER, "releaseType": "MANUAL"},
                             "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}}), timeout=60)
        if r.status_code == 201: cur = r.json()["data"]; break
        print("Sürüm açılamadı, bekleniyor:", r.status_code, r.text[:400]); time.sleep(60)
    if not cur: sys.exit(1)
    print("Sürüm açıldı:", VER)
else:
    print("Sürüm zaten var:", VER, cur["attributes"]["appStoreState"])
VID = cur["id"]

# 3) Build
b = None
for _ in range(30):
    d = req("GET", f"/builds?filter[app]={APP}&filter[version]={BUILD}&limit=5")["data"]
    if d and d[0]["attributes"]["processingState"] == "VALID": b = d[0]; break
    print("Build bekleniyor:", d[0]["attributes"]["processingState"] if d else "bulunamadı"); time.sleep(30)
if not b: sys.exit(1)
if b["attributes"].get("usesNonExemptEncryption") is None:
    req("PATCH", f"/builds/{b['id']}", {"data": {"type": "builds", "id": b["id"], "attributes": {"usesNonExemptEncryption": False}}})
req("PATCH", f"/appStoreVersions/{VID}/relationships/build", {"data": {"type": "builds", "id": b["id"]}})
print("Build bağlandı:", BUILD)

# 4) Yenilikler
for loc in req("GET", f"/appStoreVersions/{VID}/appStoreVersionLocalizations")["data"]:
    l = loc["attributes"]["locale"]; wn = WN_TR if l.startswith("tr") else WN_EN
    req("PATCH", f"/appStoreVersionLocalizations/{loc['id']}", {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"], "attributes": {"whatsNew": wn, **({"marketingUrl": MURL} if MURL else {})}}})
    print("Yenilikler yazıldı:", l, "| site:", MURL or "-")

if not SUBMIT:
    print("Gönderim kapalı; hazır bırakıldı."); sys.exit(0)

# 5) İncelemeye gönder
rs = req("POST", "/reviewSubmissions", {"data": {"type": "reviewSubmissions", "attributes": {"platform": "IOS"},
         "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})["data"]
req("POST", "/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems",
     "relationships": {"reviewSubmission": {"data": {"type": "reviewSubmissions", "id": rs["id"]}},
                       "appStoreVersion": {"data": {"type": "appStoreVersions", "id": VID}}}}})
req("PATCH", f"/reviewSubmissions/{rs['id']}", {"data": {"type": "reviewSubmissions", "id": rs["id"], "attributes": {"submitted": True}}})
time.sleep(10)
print("İncelemeye gönderildi. Durum:", req("GET", f"/appStoreVersions/{VID}")["data"]["attributes"]["appStoreState"])
