# Lit le texte des pages publiques de la documentation MSFS 2024 (aucune donnee du projet n'est envoyee)
import sys, re, os, urllib.request, concurrent.futures as cf
from html.parser import HTMLParser
D = sys.argv[1]
B = "https://docs.flightsimulator.com/msfs2024/retail/"
P = sys.argv[2:]
class T(HTMLParser):
    def __init__(s): super().__init__(); s.o=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in("script","style","nav","svg","button"): s.skip+=1
        if t=="br": s.o.append("\n")
        if t=="img":
            h=dict(a); s.o.append(" [IMG %s | %s] " % (h.get("src",""), h.get("alt","")))
        if t in("h1","h2","h3","h4","h5"): s.o.append("\n"+"#"*int(t[1])+" ")
    def handle_endtag(s,t):
        if t in("script","style","nav","svg","button") and s.skip: s.skip-=1
        if t in("td","th"): s.o.append(" | ")
        if t in("tr","li","p","h1","h2","h3","h4","h5","pre","div"): s.o.append("\n")
    def handle_data(s,d):
        if not s.skip: s.o.append(d)
def un(p):
    try:
        r=urllib.request.Request(B+p+"/",headers={"User-Agent":"Mozilla/5.0"})
        h=urllib.request.urlopen(r,timeout=60).read().decode("utf-8","replace")
        m=re.search(r"<article.*?</article>",h,re.S)
        t=T(); t.feed(m.group(0) if m else h)
        x=re.sub(r"[ \t]+"," ","".join(t.o)); x=re.sub(r"\n\s*\n+","\n",x).strip()
        f=p.strip("/").split("/")[-1]+".txt"
        open(os.path.join(D,f),"w",encoding="utf-8").write("SOURCE "+B+p+"/\n"+x)
        return f,len(x)
    except Exception as e: return p,repr(e)[:120]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(un,P): print(*r)
