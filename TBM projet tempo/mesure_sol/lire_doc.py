# -*- coding: utf-8 -*-
"""lire_doc.py : lit des pages publiques de la documentation officielle et garde leur texte dans mesure_sol/doc (lecture seule du site)."""
import sys,re,os,urllib.request,concurrent.futures as cf
from html.parser import HTMLParser
D='mesure_sol/doc'; B="https://docs.flightsimulator.com/msfs2024/retail/"; P=sys.argv[1:]
class T(HTMLParser):
    def __init__(s): super().__init__(); s.o=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in("script","style","nav","svg","button"): s.skip+=1
        if t=="br": s.o.append("\n")
        if re.fullmatch("h[1-6]",t): s.o.append("\n"+"#"*int(t[1])+" ")
    def handle_endtag(s,t):
        if t in("script","style","nav","svg","button") and s.skip: s.skip-=1
        if t in("td","th"): s.o.append(" | ")
        if t in("tr","li","p","h1","h2","h3","h4","h5","pre","div"): s.o.append("\n")
    def handle_data(s,d):
        if not s.skip: s.o.append(d)
def un(p):
    try:
        h=urllib.request.urlopen(urllib.request.Request(B+p.strip('/')+"/",headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read().decode("utf-8","replace"); m=re.search(r"<article.*?</article>",h,re.S); t=T(); t.feed(m.group(0) if m else h); x=re.sub(r"[ \t]+"," ","".join(t.o)); x=re.sub(r"\n\s*\n+","\n",x).strip(); f=p.strip('/').replace('/','__')[-90:]+".txt"; open(os.path.join(D,f),"w",encoding="utf-8").write("SOURCE "+B+p.strip('/')+"/\n"+x); return p,len(x)
    except Exception as e: return p,repr(e)[:120]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(un,P): print(*r)
