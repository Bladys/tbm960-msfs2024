# liste publique de résultats YouTube : id, titre, chaîne, durée, date relative
import re, sys, json, subprocess, urllib.parse, time
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
seen = set()
for q in sys.argv[1:]:
    u = "https://www.youtube.com/results?hl=fr&gl=FR&search_query=" + urllib.parse.quote_plus(q)
    s = subprocess.run(["curl", "-sL", "--max-time", "60", "-A", UA, "-H", "Accept-Language: fr", u], stdin=subprocess.DEVNULL, capture_output=True).stdout.decode("utf-8", "replace")
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", s, re.S)
    print("==", q, len(s), "ok" if m else "sans donnees")
    if not m: continue
    def walk(o):
        if isinstance(o, dict):
            if "videoRenderer" in o: yield o["videoRenderer"]
            for v in o.values(): yield from walk(v)
        elif isinstance(o, list):
            for v in o: yield from walk(v)
    for v in walk(json.loads(m.group(1))):
        i = v.get("videoId")
        if i in seen: continue
        seen.add(i)
        g = lambda k: "".join(r.get("text", "") for r in v.get(k, {}).get("runs", [])) or v.get(k, {}).get("simpleText", "")
        print(i, "|", g("title")[:90], "|", g("ownerText"), "|", g("lengthText"), "|", g("publishedTimeText"))
    time.sleep(3)
