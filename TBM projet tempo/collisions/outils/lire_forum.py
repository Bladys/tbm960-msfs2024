# Lecture de fils publics du forum devsupport (Discourse) en texte, pour consultation.
import sys, re, os, json, html, urllib.request
D = sys.argv[1]
def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    return urllib.request.urlopen(r, timeout=60).read().decode("utf-8", "replace")
def txt(h):
    h = re.sub(r"<img[^>]*?src=\"([^\"]+)\"[^>]*>", r" [IMG \1] ", h)
    h = re.sub(r"<a[^>]*?href=\"([^\"]+)\"[^>]*>", r"[LIEN \1] ", h)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</div>|</h\d>", "\n", h)
    return re.sub(r"\n\s*\n+", "\n", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()
for u in sys.argv[2:]:
    base = re.match(r"(https?://[^/]+)/t/(?:[^/]+/)?(\d+)", u)
    host, tid = base.group(1), base.group(2)
    try:
        j = json.loads(get(f"{host}/t/{tid}.json?print=true"))
    except Exception as e:
        try: j = json.loads(get(f"{host}/t/{tid}.json"))
        except Exception as e2: print(u, repr(e2)[:120]); continue
    o = [f"SOURCE {host}/t/{j.get('slug')}/{tid}", f"TITRE {j.get('title')}", ""]
    for p in j["post_stream"]["posts"]:
        o.append(f"--- #{p['post_number']} {p['created_at'][:10]} auteur={p.get('username')} equipe={p.get('staff')} titre_auteur={p.get('user_title')}")
        o.append(txt(p["cooked"]))
    f = os.path.join(D, f"{tid}.txt")
    open(f, "w", encoding="utf-8").write("\n".join(o))
    print(tid, j.get("title"), len(j["post_stream"]["posts"]), "messages /", j.get("posts_count"))
