# que sont les morceaux restants ? texte entier (entre deux zeros) qui contient l'adresse, et texte juste avant dans le meme bloc
import os,re,json,sys,time,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import blends2 as Q
from concurrent.futures import ProcessPoolExecutor
X=re.compile(rb"[^\0]*(?:(?i:TBM 980[\\/])|422729026642|(?i:H--TBM-980))[^\0]*")
def va(r):
    b,z=Q.lit(Q.B+"/"+r); c=Q.Z.sub(lambda m:b"\0"*len(m.group(0)),b); K=collections.Counter()
    fait=-1
    for m0 in Q.V.finditer(c):
        if m0.start()<fait: continue
        d0=c.rfind(b"\0",0,m0.start())+1; fait=c.find(b"\0",m0.start()); s=c[d0:fait]
        class m: start=staticmethod(lambda d0=d0:d0)
        t=s[:60].decode("latin1"); avant=c[max(0,m.start()-1025):m.start()-1].split(b"\0")[-1][-60:] if c[max(0,m.start()-1):m.start()]==b"\0" else b""
        genre="queue apres //" if avant.startswith(b"//") or b"//" in avant[:4] else ("actif //" if s.startswith(b"//") else ("queue" if re.match(rb"^[A-Za-z0-9_\\/. -]{0,45}(?:claude)?[\\/s]*",s) and len(avant)>1 else "autre"))
        K[(genre,re.sub(r"[^ -~]","?",t)[:44] if genre in("autre","actif //") else "", re.sub(r"[^ -~]","?",avant.decode("latin1"))[:40] if genre in("autre",) else "")]+=1
    return r,[[*k,v] for k,v in K.items()]
if __name__=="__main__":
    t=time.time(); F=[y[0] for y in json.load(open(Q.H+"/blends_prevu.json",encoding="utf-8"))]
    with ProcessPoolExecutor(7) as x: L=list(x.map(va,F,chunksize=4))
    T=collections.Counter(); E={}
    for r,k in L:
        for g,a,b,v in k: T[g]+=v; E.setdefault((g,a[:30]),[0,r[-60:],a,b]); E[(g,a[:30])][0]+=v
    print(dict(T),int(time.time()-t),"s"); json.dump(L,open(Q.H+"/blends3.json","w"))
    for k,v in sorted(E.items(),key=lambda x:-x[1][0])[:60]: print(k[0],v)
