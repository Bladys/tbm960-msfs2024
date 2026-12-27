# Lit des fils publics du forum des developpeurs (Discourse) et les ecrit en texte.
# Usage : prendre_forum.py <dossier> fil <id> [<id>...]   |   prendre_forum.py <dossier> cherche "mots"
import sys, json, re, html, time, urllib.request, urllib.parse, pathlib
BASE = "https://devsupport.flightsimulator.com"
UA = {"User-Agent": "Mozilla/5.0 (compatible; doc-reader)", "Accept": "application/json"}

def prendre(url):
    for essai in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            err = e
            time.sleep(2 + 3 * essai)
    raise err

def texte(h):
    h = re.sub(r"<aside class=\"quote.*?</aside>", lambda m: "\n[citation] " + re.sub(r"<[^>]+>", " ", m.group(0))[:600] + "\n", h, flags=re.S)
    h = re.sub(r"<(br|/p|/li|/h\d|/pre|/div)[^>]*>", "\n", h)
    h = re.sub(r"<[^>]+>", "", h)
    return re.sub(r"\n{3,}", "\n\n", html.unescape(h)).strip()

def fil(dossier, tid):
    j = prendre(f"{BASE}/t/{tid}.json")
    posts = j["post_stream"]["posts"]
    vus = {p["id"] for p in posts}
    reste = [i for i in j["post_stream"].get("stream", []) if i not in vus]
    while reste:
        lot, reste = reste[:20], reste[20:]
        q = "&".join(f"post_ids[]={i}" for i in lot)
        posts += prendre(f"{BASE}/t/{tid}/posts.json?{q}")["post_stream"]["posts"]
        time.sleep(0.6)
    l = [f"SOURCE {BASE}/t/{j['slug']}/{tid}", f"TITRE {j['title']}", f"DATE {j['created_at'][:10]}"]
    for p in posts:
        r = ("EQUIPE " if (p.get("staff") or p.get("admin") or p.get("moderator")) else "")
        l.append(f"\n--- #{p['post_number']} {r}{p['username']} [{p.get('user_title') or ''}] {p['created_at'][:10]}")
        l.append(texte(p["cooked"]))
    f = pathlib.Path(dossier) / f"fil_{tid}.txt"
    f.write_text("\n".join(l), encoding="utf-8")
    print(f"{tid}: {len(posts)} messages, {f.stat().st_size} o, {j['title']}")

def cherche(mots):
    j = prendre(f"{BASE}/search.json?q=" + urllib.parse.quote(mots))
    titres = {t["id"]: t["title"] for t in j.get("topics", [])}
    for p in j.get("posts", [])[:50]:
        print(p["topic_id"], "|", titres.get(p["topic_id"], ""), "|", p["username"], p["created_at"][:10], "|", re.sub(r"\s+", " ", p.get("blurb", ""))[:230])

if __name__ == "__main__":
    d, mode = sys.argv[1], sys.argv[2]
    if mode == "fil":
        for t in sys.argv[3:]:
            try: fil(d, t)
            except Exception as e: print(t, "ECHEC", repr(e)[:200])
            time.sleep(4)
    else:
        for m in sys.argv[3:]:
            print("###", m)
            try: cherche(m)
            except Exception as e: print("ECHEC", repr(e)[:200])
            time.sleep(6)
