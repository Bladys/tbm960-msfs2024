# Lecture de pages publiques de la documentation MSFS 2024 (texte brut, pour consultation).
import sys, re, os, urllib.request, concurrent.futures as cf
from html.parser import HTMLParser
D = sys.argv[1]; BASE = "https://docs.flightsimulator.com"
P = open(sys.argv[2], encoding="utf-8").read().split()
class T(HTMLParser):
    def __init__(s): super().__init__(); s.o=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in ("script","style","nav","svg","button"): s.skip+=1
        if t=="br": s.o.append("\n")
        if t in ("h1","h2","h3","h4","h5"): s.o.append("\n"+"#"*int(t[1])+" ")
        d=dict(a)
        if t=="img": s.o.append(" [IMG %s | %s] "%(d.get("src",""),d.get("alt","")))
        if t=="a" and d.get("href","").startswith(("/msfs2024","http")): s.o.append("")
    def handle_endtag(s,t):
        if t in ("script","style","nav","svg","button") and s.skip: s.skip-=1
        if t in ("td","th"): s.o.append(" | ")
        if t in ("tr","li","p","h1","h2","h3","h4","h5","pre","div"): s.o.append("\n")
    def handle_data(s,d):
        if not s.skip: s.o.append(d)
def un(p):
    url = p if p.startswith("http") else BASE + p
    try:
        h=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read().decode("utf-8","replace")
        m=re.search(r"<article.*?</article>",h,re.S); t=T(); t.feed(m.group(0) if m else h)
        x=re.sub(r"[ \t]+"," ","".join(t.o)); x=re.sub(r"\n\s*\n+","\n",x).strip()
        nom=("flighting_" if "/flighting/" in url else "")+url.rstrip("/").split("/")[-1]+".txt"
        open(os.path.join(D,nom),"w",encoding="utf-8").write("SOURCE "+url+"\n"+x)
        return nom,len(x)
    except Exception as e: return p,repr(e)[:120]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(un,P): print(*r)
