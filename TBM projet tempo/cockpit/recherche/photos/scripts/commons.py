# interroge l'interface publique de Wikimedia Commons (une requête à la fois, lentement)
import sys, json, time, urllib.request, urllib.parse
UA = {"User-Agent": "reference-photo-lookup/1.0 (generic client)"}
def api(**k):
    k.update(format="json", action="query")
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(k)
    for t in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception as e:
            print("attente", e); time.sleep(15)
    return {}
for q in sys.argv[1:]:
    j = api(generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=60, prop="imageinfo", iiprop="url|size|extmetadata")
    ps = (j.get("query") or {}).get("pages", {})
    print("==", q, len(ps))
    for p in sorted(ps.values(), key=lambda p: p["title"]):
        ii = p["imageinfo"][0]; em = ii.get("extmetadata", {})
        print(p["title"], ii["width"], "x", ii["height"], ii["url"], "|", em.get("LicenseShortName", {}).get("value"), "|", (em.get("DateTimeOriginal", {}).get("value") or "")[:20])
    time.sleep(3)
