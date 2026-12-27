# titre, chaîne, durée, date, description et chapitres d'une page YouTube enregistrée
import re, sys, json, html
for f in sys.argv[1:]:
    s = open(f, encoding="utf-8", errors="replace").read()
    m = re.search(r'ytInitialPlayerResponse\s*=\s*(\{.+?\});(?:var|</script>)', s)
    print("=====", f, len(s))
    if m:
        try:
            j = json.loads(m.group(1)); v = j.get("videoDetails", {}); mf = j.get("microformat", {}).get("playerMicroformatRenderer", {})
            print("titre :", v.get("title")); print("chaîne :", v.get("author")); print("durée s :", v.get("lengthSeconds")); print("date :", mf.get("publishDate"), "vues :", v.get("viewCount"))
            print("jouable :", j.get("playabilityStatus", {}).get("status"), j.get("playabilityStatus", {}).get("reason"))
            print("description :", (v.get("shortDescription") or "")[:2500])
            fm = j.get("streamingData", {}).get("adaptiveFormats", [])
            print("définitions :", sorted({(x.get("height") or 0, x.get("width") or 0, x.get("fps") or 0) for x in fm if x.get("height")}, reverse=True)[:4])
        except Exception as e: print("json", e)
    else: print("pas de réponse lecteur")
