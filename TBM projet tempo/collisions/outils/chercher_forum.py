# Recherche publique sur devsupport (Discourse search.json) : titres, numeros, extraits.
import sys, json, urllib.request, urllib.parse, time, re, html
for q in sys.argv[1:]:
    u = "https://devsupport.flightsimulator.com/search.json?" + urllib.parse.urlencode({"q": q})
    try:
        j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}), timeout=60).read().decode("utf-8", "replace"))
    except Exception as e:
        print("##", q, repr(e)[:150]); time.sleep(3); continue
    t = {x["id"]: x for x in j.get("topics", [])}
    print("##", q, len(j.get("posts", [])))
    for p in j.get("posts", []):
        x = t.get(p["topic_id"], {})
        b = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p.get("blurb", ""))))
        print(f"  {p['topic_id']} #{p['post_number']} {p['created_at'][:10]} {p['username']} | {x.get('title')} | {b[:260]}")
    time.sleep(2.5)
