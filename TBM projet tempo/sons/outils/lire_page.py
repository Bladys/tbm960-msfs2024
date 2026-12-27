# Lit une page officielle de documentation (texte seul) et la range dans ce dossier.
import sys, re, os, urllib.request
from html.parser import HTMLParser
class T(HTMLParser):
    def __init__(s): super().__init__(); s.o=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in("script","style","nav","svg","button"): s.skip+=1
        if t=="br": s.o.append("\n")
        if t in("h1","h2","h3","h4","h5"): s.o.append("\n"+"#"*int(t[1])+" ")
    def handle_endtag(s,t):
        if t in("script","style","nav","svg","button") and s.skip: s.skip-=1
        if t in("td","th"): s.o.append(" | ")
        if t in("tr","li","p","h1","h2","h3","h4","h5","pre","div"): s.o.append("\n")
    def handle_data(s,d):
        if not s.skip: s.o.append(d)
url,f=sys.argv[1],sys.argv[2]
h=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read().decode("utf-8","replace")
t=T(); t.feed(h); x=re.sub(r"[ \t]+"," ","".join(t.o)); x=re.sub(r"\n\s*\n+","\n",x).strip()
open(f,"w",encoding="utf-8").write("SOURCE "+url+"\n"+x); print(f,len(x))
