# Lit des pages publiques de la documentation du SDK MSFS 2024 et garde le texte de l'article.
# usage : doc_sdk.py <dossier de sortie> page1 page2 ...   (chemins apres /msfs2024/retail/)
import sys, re, os, time, urllib.request
from html.parser import HTMLParser
D = sys.argv[1]
B = "https://docs.flightsimulator.com/msfs2024/retail/"
class T(HTMLParser):
    def __init__(s):
        super().__init__(); s.o = []; s.skip = 0
    def handle_starttag(s, t, a):
        if t in ("script", "style", "nav", "svg", "button"): s.skip += 1
        if t == "br": s.o.append(" ; ")
        if t in ("h1", "h2", "h3", "h4", "h5"): s.o.append("\n" + "#" * int(t[1]) + " ")
    def handle_endtag(s, t):
        if t in ("script", "style", "nav", "svg", "button") and s.skip: s.skip -= 1
        if t in ("td", "th"): s.o.append(" | ")
        if t in ("tr", "li", "p", "h1", "h2", "h3", "h4", "h5", "pre", "div"): s.o.append("\n")
    def handle_data(s, d):
        if not s.skip: s.o.append(d)
for p in sys.argv[2:]:
    try:
        r = urllib.request.Request(B + p + "/", headers={"User-Agent": "Mozilla/5.0"})
        h = urllib.request.urlopen(r, timeout=90).read().decode("utf-8", "replace")
        m = re.search(r"<article.*?</article>", h, re.S)
        t = T(); t.feed(m.group(0) if m else h)
        x = re.sub(r"[ \t]+", " ", "".join(t.o)); x = re.sub(r"\n\s*\n+", "\n", x).strip()
        f = p.split("/")[-1] + ".txt"
        open(os.path.join(D, f), "w", encoding="utf-8").write("SOURCE " + B + p + "/\n" + x)
        print(f, len(x), "article" if m else "page entiere")
    except Exception as e:
        print(p, "ECHEC", repr(e)[:120])
    time.sleep(0.5)
