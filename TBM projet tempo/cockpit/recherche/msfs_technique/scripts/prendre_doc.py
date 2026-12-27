# Enregistre en texte des pages publiques de la documentation officielle MSFS 2024
import sys,re,os,time,urllib.request,concurrent.futures as cf
from html.parser import HTMLParser
D=sys.argv[1]; L=sys.argv[2]
B="https://docs.flightsimulator.com/msfs2024/retail/"
P=[l.strip() for l in open(L,encoding='utf-8') if l.strip()]
class T(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.o=[]; s.skip=0; s.pre=0; s.td=0
    def handle_starttag(s,t,a):
        d=dict(a)
        if t in("script","style","nav","svg","button"): s.skip+=1
        if t=="pre": s.pre+=1; s.o.append("\n```\n")
        if t=="br": s.o.append("\n" if not s.td else " / ")
        if t in("td","th"): s.td+=1
        if t in("h1","h2","h3","h4","h5","h6"): s.o.append("\n"+"#"*int(t[1])+" ")
        if t=="li": s.o.append("\n- " if not s.td else " - ")
        if t=="img" and d.get("src"): s.o.append(" [IMG "+(d.get("alt") or "")+" "+d["src"]+"] ")
    def handle_endtag(s,t):
        if t in("script","style","nav","svg","button") and s.skip: s.skip-=1
        if t=="pre" and s.pre: s.pre-=1; s.o.append("\n```\n")
        if t in("td","th"): s.td=max(0,s.td-1); s.o.append(" | ")
        if t in("tr",): s.o.append("\n")
        if t in("p","h1","h2","h3","h4","h5","h6","div") and not s.td and not s.pre: s.o.append("\n")
        if t=="div" and s.pre: s.o.append("\n")
    def handle_data(s,d):
        if s.skip: return
        if s.pre: s.o.append("\x01"+d.replace(" ","\x02").replace("\t","\x02\x02").replace("\n","\x03")+"\x01")
        else: s.o.append(d.replace("\n"," "))
def un(p):
    f=os.path.join(D,p.replace("/","__")+".txt")
    if os.path.exists(f) and os.path.getsize(f)>300: return p,"deja"
    for k in range(2):
        try:
            h=urllib.request.urlopen(urllib.request.Request(B+p+"/",headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read().decode("utf-8","replace")
            m=re.search(r"<article.*?</article>",h,re.S); t=T(); t.feed(m.group(0) if m else h)
            x="".join(t.o); x=re.sub(r"[ \t]+"," ",x); x=re.sub(r"\n\s*\n+","\n",x)
            x=x.replace("\x01","").replace("\x02"," ").replace("\x03","\n"); x=re.sub(r"\n[ ]*\n+","\n",x).strip()
            open(f,"w",encoding="utf-8").write("SOURCE "+B+p+"/\n"+x)
            return p,len(x)
        except Exception as e: err=repr(e)[:100]; time.sleep(1)
    return p,err
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(un,P): print(*r)
