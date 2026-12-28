"""App Store Connect: sürümlerin ve incelemelerin durumunu yalnızca okur, hiçbir şeyi değiştirmez."""
import os, time, jwt, requests
API = "https://api.appstoreconnect.apple.com/v1"
now = int(time.time())
T = jwt.encode({"iss": os.environ["ISSUER_ID"], "iat": now, "exp": now + 600, "aud": "appstoreconnect-v1"},
               os.environ["KEY_P8"], algorithm="ES256", headers={"kid": os.environ["KEY_ID"], "typ": "JWT"})
def get(p):
    r = requests.get(API + p, headers={"Authorization": "Bearer " + T}, timeout=60)
    if r.status_code != 200: print("HATA", p, r.status_code, r.text[:500]); raise SystemExit(1)
    return r.json()
APP = get(f"/apps?filter[bundleId]={os.environ['BUNDLE']}")["data"][0]["id"]
for v in get(f"/apps/{APP}/appStoreVersions?filter[platform]=IOS&limit=20")["data"]:
    a = v["attributes"]; print("SÜRÜM", a["versionString"], a["appStoreState"], a.get("releaseType"), a.get("createdDate"))
for s in get(f"/reviewSubmissions?filter[app]={APP}&filter[platform]=IOS&limit=10")["data"]:
    a = s["attributes"]; print("GÖNDERİM", a.get("state"), a.get("submittedDate"))
for b in get(f"/builds?filter[app]={APP}&sort=-uploadedDate&limit=4")["data"]:
    a = b["attributes"]; print("BUILD", a["version"], a["processingState"], a["uploadedDate"], "süresi dolmuş:", a["expired"])
