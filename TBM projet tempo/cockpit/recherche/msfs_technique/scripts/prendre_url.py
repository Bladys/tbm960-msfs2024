# Enregistre en texte des pages publiques donnees par leur adresse complete
import sys,re,os,time,urllib.request,concurrent.futures as cf
import importlib.util
D=sys.argv[1]; L=sys.argv[2]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"prendre_doc.py"),encoding="utf-8").read()
cls=src[src.index("class T(HTMLParser)"):src.index("def un(p)")]
from html.parser import HTMLParser
exec(cls)
def nom(u): return re.sub(r"[^A-Za-z0-9_.-]+","__",re.sub(r"^https?://","",u)).strip("_")+".txt"
def un(u):
    f=os.path.join(D,nom(u))
    if os.path.exists(f) and os.path.getsize(f)>300: return u,"deja"
    for k in range(2):
        try:
            h=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read().decode("utf-8","replace")
            if u.endswith(".xml"): x=h
            else:
                m=None if ("devsupport" in u or "forums.flight" in u) else (re.search(r"<article.*?</article>",h,re.S) or re.search(r"<main.*?</main>",h,re.S))
                t=T(); t.feed(m.group(0) if m else h)
                x="".join(t.o); x=re.sub(r"[ \t]+"," ",x); x=re.sub(r"\n\s*\n+","\n",x)
                x=x.replace("\x01","").replace("\x02"," ").replace("\x03","\n"); x=re.sub(r"\n[ ]*\n+","\n",x).strip()
            open(f,"w",encoding="utf-8").write("SOURCE "+u+"\n"+x)
            return u,len(x)
        except Exception as e: err=repr(e)[:100]; time.sleep(1)
    return u,err
P=[l.strip() for l in open(L,encoding="utf-8") if l.strip()]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(un,P): print(*r)
